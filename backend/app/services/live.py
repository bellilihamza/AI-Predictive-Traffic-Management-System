"""Live simulation service: one SimulationSession in a background thread.

All SUMO calls happen in that thread (libsumo is single-threaded per process);
the API only reads snapshots and posts requests (stop, speed, controller swap)
that the thread applies between steps.
"""

from __future__ import annotations

import asyncio
import logging
import threading
import time
from collections import deque
from datetime import date, datetime, time as dtime
from typing import Any, Callable

from src.config import AppConfig
from src.control.explain import explain_action, explain_decision
from src.control.fixed import FixedTimeController
from src.simulation.history import GENERATED_DIR, prepare_day
from src.simulation.scenario_runner import build_controller, load_predictor, new_experiment_id, scenario_spec
from src.simulation.session import SimulationSession, StepRecord
from src.traffic.alerts import congestion_alerts
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction

logger = logging.getLogger(__name__)


def prediction_to_dict(p: TrafficPrediction | None) -> dict[str, Any] | None:
    if p is None:
        return None
    return {
        "created_at": p.created_at.isoformat(),
        "model_version": p.model_version,
        "warmup": p.warmup,
        "horizons": {str(h): {d.value: {k: round(float(v), 2) for k, v in vals.items()}
                              for d, vals in per_dir.items()}
                     for h, per_dir in p.values.items()},
    }


class LiveSimulationService:
    def __init__(self, cfg: AppConfig, controller_factory: Callable[..., Any] = build_controller,
                 predictor_factory: Callable[[AppConfig], Any] | None = None) -> None:
        self.cfg = cfg
        self._controller_factory = controller_factory
        self._predictor_factory = predictor_factory or (lambda c: load_predictor(c))
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()
        self._pending_controller: str | None = None
        self._reanchor = False
        self._summary: dict[str, Any] = {}
        self._subscribers: list[tuple[asyncio.AbstractEventLoop, asyncio.Queue]] = []
        self.status: dict[str, Any] = {"status": "idle"}
        self.latest: dict[str, Any] | None = None
        self.history: deque[dict[str, Any]] = deque(maxlen=cfg.dashboard.history_seconds)
        self.recent_actions: deque[dict[str, Any]] = deque(maxlen=50)
        self.speed = 10.0
        self._spec = None

    # ------------------------------------------------------------- commands
    def start(self, request: Any) -> dict[str, Any]:
        self.stop()
        self.speed = float(request.speed)
        self.history.clear()
        self.recent_actions.clear()
        self.latest = None
        self._summary = {}
        self._stop.clear()
        self._pending_controller = None
        run_id = new_experiment_id().replace("EXP", "LIVE")
        source = request.scenario or f"day {request.day}" + (f" from {request.start_time}" if request.start_time else "")
        self.status = {"status": "starting", "run_id": run_id, "controller": request.controller,
                       "source": source, "seed": request.seed, "speed": self.speed}
        self._thread = threading.Thread(target=self._run, args=(request, run_id), name="live-sim", daemon=True)
        self._thread.start()
        return dict(self.status)

    def stop(self) -> None:
        thread = self._thread
        if thread is not None and thread.is_alive():
            self._stop.set()
            thread.join(timeout=30)
        self._thread = None

    def set_speed(self, speed: float) -> None:
        self.speed = float(speed)
        self.status["speed"] = self.speed
        self._reanchor = True   # the thread restarts its pacing clock

    def activate_controller(self, name: str) -> None:
        if self.status.get("status") not in ("running", "starting"):
            raise RuntimeError("no simulation is running")
        self._pending_controller = name

    # ------------------------------------------------------------ streaming
    def subscribe(self) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue(maxsize=4)
        with self._lock:
            self._subscribers.append((asyncio.get_running_loop(), queue))
        return queue

    def close_subscribers(self) -> None:
        """Ask every WebSocket handler to finish (used on shutdown)."""
        with self._lock:
            subscribers = list(self._subscribers)
        for loop, queue in subscribers:
            try:
                loop.call_soon_threadsafe(_put_latest, queue, None)
            except RuntimeError:
                pass

    @property
    def subscriber_count(self) -> int:
        with self._lock:
            return len(self._subscribers)

    def unsubscribe(self, queue: asyncio.Queue) -> None:
        with self._lock:
            self._subscribers = [(lp, q) for lp, q in self._subscribers if q is not queue]

    def _publish(self, message: dict[str, Any]) -> None:
        with self._lock:
            subscribers = list(self._subscribers)
        for loop, queue in subscribers:
            try:
                loop.call_soon_threadsafe(_put_latest, queue, message)
            except RuntimeError:  # loop closed
                self.unsubscribe(queue)

    # ---------------------------------------------------------------- thread
    def _build_spec(self, request: Any):
        if request.scenario:
            return scenario_spec(request.scenario, request.duration), 0.0
        day = date.fromisoformat(request.day)
        _, spec = prepare_day(day, 2026, self.cfg, out_dir=GENERATED_DIR / "live" / request.day)
        begin = 0.0
        if request.start_time:
            hh, mm = (int(x) for x in request.start_time.split(":"))
            begin = (datetime.combine(day, dtime(hh, mm)) - spec.sim_epoch).total_seconds()
            if not 0 <= begin < spec.duration:
                raise ValueError(f"start_time {request.start_time} is outside the simulated day")
        return spec, begin

    def _run(self, request: Any, run_id: str) -> None:
        session = None
        try:
            spec, begin = self._build_spec(request)
            self._spec = spec
            controller = self._controller_factory(request.controller, self.cfg, spec.demand_schedule)
            try:
                predictor = self._predictor_factory(self.cfg)
            except FileNotFoundError:
                predictor = None   # dashboard still works without a trained forecaster
            if getattr(controller, "needs_prediction", False) and predictor is None:
                raise RuntimeError(f"{request.controller} needs a trained prediction model")
            session = SimulationSession(spec, controller, request.controller, self.cfg, seed=request.seed,
                                        predictor=predictor, gui=request.gui, begin=begin,
                                        drain_limit=600.0)
            session.start()
            self.status.update(status="running", prediction_model=getattr(predictor, "model_version", None))
            last_publish = 0.0
            wall_start, sim_start = time.perf_counter(), session.sim_time
            while not self._stop.is_set():
                if self._reanchor:
                    self._reanchor = False
                    wall_start, sim_start = time.perf_counter(), session.sim_time
                if self._pending_controller:
                    name, self._pending_controller = self._pending_controller, None
                    session.set_controller(self._controller_factory(name, self.cfg, spec.demand_schedule), name)
                    self.status["controller"] = name
                    wall_start, sim_start = time.perf_counter(), session.sim_time
                n_actions = len(session.actions)
                rec = session.step()
                for action in session.actions[n_actions:]:
                    self.recent_actions.appendleft({**action, "explanation": explain_action(action).to_dict()})
                snapshot = self._snapshot(session, rec, run_id)
                self.latest = snapshot
                self.history.append(self._history_point(rec))
                self.status.update(sim_time=rec.state.sim_time, timestamp=rec.state.timestamp)
                now = time.perf_counter()
                if now - last_publish >= 1.0 / self.cfg.dashboard.max_messages_per_second or rec.done:
                    self._publish(snapshot)
                    last_publish = now
                if rec.done:
                    self.status["status"] = "finished"
                    break
                if self.speed > 0:   # pace: simulated seconds per wall second
                    ahead = (session.sim_time - sim_start) / self.speed - (time.perf_counter() - wall_start)
                    if ahead > 0:
                        self._stop.wait(ahead)
            else:
                self.status["status"] = "stopped"
        except Exception as exc:  # reported to the client, never swallowed silently
            logger.exception("Live simulation failed")
            self.status.update(status="error", error=f"{type(exc).__name__}: {exc}")
        finally:
            if session is not None:
                session.close()
            self._publish({"type": "status", "status": dict(self.status)})

    # ------------------------------------------------------------- payloads
    def _snapshot(self, session: SimulationSession, rec: StepRecord, run_id: str) -> dict[str, Any]:
        inter = rec.state.intersection()
        phase = inter.signal_phase
        signal: dict[str, Any] = {
            "phase": phase.value, "time_in_phase": round(inter.time_in_phase, 1),
            "min_green": self.cfg.signal.min_green, "max_green": self.cfg.signal.max_green,
            "yellow": self.cfg.signal.yellow, "all_red": self.cfg.signal.all_red,
            "time_remaining": None,
        }
        controller = session.controller
        if phase.is_green and isinstance(controller, FixedTimeController):
            target = controller.plan_at(rec.state.sim_time)[phase.group]
            signal["time_remaining"] = round(max(0.0, target - inter.time_in_phase), 1)
        elif phase.is_yellow:
            signal["time_remaining"] = round(max(0.0, self.cfg.signal.yellow - inter.time_in_phase), 1)
        prediction = rec.prediction if isinstance(rec.prediction, TrafficPrediction) else None
        if rec.state.sim_time % 30 == 0 or rec.done:   # O(n) over the run, so not every second
            self._summary = session.collector.summary()
        return {
            "type": "snapshot",
            "run_id": run_id,
            "controller": session.controller_name,
            "sim_time": rec.state.sim_time,
            "timestamp": rec.state.timestamp,
            "done": rec.done,
            "intersection_id": inter.intersection_id,
            "directions": {d.value: inter[d].to_dict() for d in Direction},
            "signal": signal,
            "decision": explain_decision(rec.decision.reason, phase.value).to_dict(),
            "recent_actions": list(self.recent_actions)[:8],
            "prediction": prediction_to_dict(prediction),
            "alerts": [a.to_dict() for a in congestion_alerts(prediction, self.cfg.dashboard.alerts)],
            "metrics": self._summary,
            "data_label": "synthetic/simulated",
        }

    @staticmethod
    def _history_point(rec: StepRecord) -> dict[str, Any]:
        inter = rec.state.intersection()
        point: dict[str, Any] = {"sim_time": rec.state.sim_time, "timestamp": rec.state.timestamp,
                                 "phase": inter.signal_phase.value}
        for d in Direction:
            point[f"{d.value}_queue"] = inter[d].queue_length
            point[f"{d.value}_wait"] = round(inter[d].waiting_time, 1)
            point[f"{d.value}_vehicles"] = inter[d].vehicle_count
        point["total_queue"] = sum(inter[d].queue_length for d in Direction)
        return point


def _put_latest(queue: asyncio.Queue, message: dict[str, Any] | None) -> None:
    """Keep only the freshest messages for slow clients."""
    while queue.full():
        try:
            queue.get_nowait()
        except asyncio.QueueEmpty:
            break
    queue.put_nowait(message)
