"""Live simulation service: one SimulationSession in a background thread.

All SUMO calls happen in that thread (libsumo is single-threaded per process);
the API only reads snapshots and posts requests (stop, speed, controller swap)
that the thread applies between steps.

A run uses one network (the single intersection or e.g. the 2x2 grid). The
snapshot's top-level intersection fields describe the first junction (as on
the single intersection); ``intersections`` holds every junction.
"""

from __future__ import annotations

import asyncio
import logging
import threading
import time
from collections import deque
from concurrent.futures import Future
from datetime import date, datetime, time as dtime, timedelta
from typing import Any, Callable

from src.config import AppConfig
from src.control.explain import explain_action, explain_decision
from src.control.fixed import FixedTimeController
from src.emergency.manager import EmergencyPriorityManager
from src.simulation.history import GENERATED_DIR, prepare_any_day
from src.simulation.scenario_runner import build_controllers, load_predictor, new_experiment_id, scenario_spec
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


def default_predictors(cfg: AppConfig) -> Any:
    """One online forecaster (single intersection) or one per junction (network)."""
    if len(cfg.net.ids) > 1:
        return {i: load_predictor(cfg, None, i) for i in cfg.net.ids}
    return load_predictor(cfg)


class LiveSimulationService:
    def __init__(self, cfg: AppConfig, controller_factory: Callable[..., Any] = build_controllers,
                 predictor_factory: Callable[[AppConfig], Any] | None = None) -> None:
        self.cfg = cfg
        self.run_cfg = cfg   # cfg of the current run's network
        self._controller_factory = controller_factory   # (name, cfg, spec) -> controller(s)
        self._predictor_factory = predictor_factory or default_predictors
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
        self.emergency: EmergencyPriorityManager | None = None
        self._commands: list[tuple[Callable[[SimulationSession], Any], Future]] = []
        self._dispatched = 0

    # ------------------------------------------------------------- commands
    def start(self, request: Any) -> dict[str, Any]:
        self.stop()
        network = getattr(request, "network", "single") or "single"
        self.run_cfg = self.cfg.with_network(network)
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
                       "source": source, "seed": request.seed, "speed": self.speed, "network": network,
                       "emergency_priority": bool(getattr(request, "emergency_priority", True))}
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

    def dispatch_emergency(self, vehicle_type: str, origin: str, destination: str,
                           vehicle_id: str | None = None, timeout: float = 10.0) -> dict[str, Any]:
        """Insert an emergency vehicle into the running simulation (applied by the simulation thread)."""
        from src.simulation.emergency_source import dispatch, entry_points

        if self.status.get("status") not in ("running", "starting"):
            raise RuntimeError("no simulation is running")
        points = entry_points(self.run_cfg.net)
        if origin not in points or destination not in points or origin == destination:
            raise ValueError(f"origin and destination must be two different of {sorted(points)}")
        self._dispatched += 1
        vid = vehicle_id or f"{vehicle_type}_live_{self._dispatched:02d}"
        future: Future = Future()
        self._commands.append((lambda session: dispatch(session.client.connection, vid, vehicle_type,
                                                        points[origin][0], points[destination][1]), future))
        edges = future.result(timeout=timeout)
        return {"vehicle_id": vid, "type": vehicle_type, "origin": origin, "destination": destination, "edges": edges}

    def _run_commands(self, session: SimulationSession) -> None:
        while self._commands:
            command, future = self._commands.pop(0)
            try:
                future.set_result(command(session))
            except Exception as exc:   # reported to the API caller
                future.set_exception(exc)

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
        cfg = self.run_cfg
        if request.scenario:
            return scenario_spec(request.scenario, request.duration, cfg), 0.0
        day = date.fromisoformat(request.day)
        _, spec = prepare_any_day(day, 2026, cfg, out_dir=GENERATED_DIR / "live" / cfg.net.name / request.day)
        begin = 0.0
        if request.start_time:
            hh, mm = (int(x) for x in request.start_time.split(":"))
            begin = (datetime.combine(day, dtime(hh, mm)) - spec.sim_epoch).total_seconds()
            if not 0 <= begin < spec.duration:
                raise ValueError(f"start_time {request.start_time} is outside the simulated day")
        return spec, begin

    def _run(self, request: Any, run_id: str) -> None:
        session = None
        cfg = self.run_cfg
        try:
            spec, begin = self._build_spec(request)
            self._spec = spec
            controller = self._controller_factory(request.controller, cfg, spec)
            try:
                predictor = self._predictor_factory(cfg)
            except FileNotFoundError:
                predictor = None   # dashboard still works without a trained forecaster
            controllers = controller.values() if isinstance(controller, dict) else [controller]
            if any(getattr(c, "needs_prediction", False) for c in controllers) and predictor is None:
                raise RuntimeError(f"{request.controller} needs a trained prediction model")
            self.emergency = EmergencyPriorityManager(cfg.emergency, cfg.signal,
                                                      act=bool(getattr(request, "emergency_priority", True)))
            session = SimulationSession(spec, controller, request.controller, cfg, seed=request.seed,
                                        predictor=predictor, gui=request.gui, begin=begin,
                                        drain_limit=600.0, emergency=self.emergency)
            session.start()
            first_predictor = next(iter(predictor.values())) if isinstance(predictor, dict) else predictor
            self.status.update(status="running", prediction_model=getattr(first_predictor, "model_version", None))
            last_publish = 0.0
            wall_start, sim_start = time.perf_counter(), session.sim_time
            while not self._stop.is_set():
                if self._reanchor:
                    self._reanchor = False
                    wall_start, sim_start = time.perf_counter(), session.sim_time
                if self._pending_controller:
                    name, self._pending_controller = self._pending_controller, None
                    session.set_controller(self._controller_factory(name, cfg, spec), name)
                    self.status["controller"] = name
                    wall_start, sim_start = time.perf_counter(), session.sim_time
                self._run_commands(session)
                n_actions = len(session.actions)
                rec = session.step()
                for action in session.actions[n_actions:]:
                    self.recent_actions.appendleft({**action, "explanation": explain_action(action).to_dict()})
                snapshot = self._snapshot(session, rec, run_id)
                self.latest = snapshot
                self.history.append(self._history_point(rec, len(session.nodes) > 1))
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
            for _, future in self._commands:     # nobody will run them any more
                future.set_exception(RuntimeError("simulation ended"))
            self._commands.clear()
            self._publish({"type": "status", "status": dict(self.status)})

    # ------------------------------------------------------------- payloads
    def _junction(self, node: Any, rec: StepRecord) -> dict[str, Any]:
        """Live state of one junction: approaches, signal, last decision, forecast and alerts."""
        cfg = self.run_cfg
        inter = rec.state.intersection(node.id)
        phase = inter.signal_phase
        signal: dict[str, Any] = {
            "phase": phase.value, "time_in_phase": round(inter.time_in_phase, 1),
            "min_green": cfg.signal.min_green, "max_green": cfg.signal.max_green,
            "yellow": cfg.signal.yellow, "all_red": cfg.signal.all_red,
            "time_remaining": None,
        }
        if phase.is_green and isinstance(node.controller, FixedTimeController):
            target = node.controller.plan_at(rec.state.sim_time)[phase.group]
            signal["time_remaining"] = round(max(0.0, target - inter.time_in_phase), 1)
        elif phase.is_yellow:
            signal["time_remaining"] = round(max(0.0, cfg.signal.yellow - inter.time_in_phase), 1)
        prediction = rec.predictions.get(node.id, rec.prediction if len(rec.predictions) <= 1 else None)
        prediction = prediction if isinstance(prediction, TrafficPrediction) else None
        decision = rec.decisions.get(node.id, rec.decision)
        return {
            "intersection_id": inter.intersection_id,
            "controller": node.controller_name,
            "directions": {d.value: inter[d].to_dict() for d in Direction},
            "signal": signal,
            "decision": explain_decision(decision.reason, phase.value).to_dict(),
            "prediction": prediction_to_dict(prediction),
            "alerts": [a.to_dict() for a in congestion_alerts(prediction, cfg.dashboard.alerts)],
            "emergency_status": self.emergency.junction_status(node.id) if self.emergency is not None else None,
        }

    def _snapshot(self, session: SimulationSession, rec: StepRecord, run_id: str) -> dict[str, Any]:
        junctions = {node_id: self._junction(node, rec) for node_id, node in session.nodes.items()}
        first = next(iter(junctions.values()))
        if rec.state.sim_time % 30 == 0 or rec.done:   # O(n) over the run, so not every second
            self._summary = session.queue_summary()
        return {
            "type": "snapshot",
            "run_id": run_id,
            "network": self.run_cfg.net.name,
            "controller": session.controller_name,
            "sim_time": rec.state.sim_time,
            "timestamp": rec.state.timestamp,
            "done": rec.done,
            **{k: v for k, v in first.items() if k != "controller"},
            "intersections": junctions,
            "recent_actions": list(self.recent_actions)[:8 * len(junctions)],
            "emergency": self._emergency_payload(rec),
            "metrics": self._summary,
            "data_label": "synthetic/simulated",
        }

    def _emergency_payload(self, rec: StepRecord) -> dict[str, Any] | None:
        """Active emergency vehicles, their corridors and the event log, with clock times for display."""
        if self.emergency is None:
            return None
        snap = self.emergency.snapshot(rec.state.sim_time)
        now = datetime.fromisoformat(rec.state.timestamp)
        clock = lambda t: (now - timedelta(seconds=rec.state.sim_time - t)).isoformat()  # noqa: E731
        for e in snap["events"]:
            e["timestamp"] = clock(e["t"])
        return {**snap, "priority_enabled": self.emergency.act}

    @staticmethod
    def _history_point(rec: StepRecord, network: bool = False) -> dict[str, Any]:
        """Per-second chart point; on a network every key is prefixed with the junction id ("A.north_queue")."""
        point: dict[str, Any] = {"sim_time": rec.state.sim_time, "timestamp": rec.state.timestamp,
                                 "phase": rec.state.intersection(next(iter(rec.state.intersections))).signal_phase.value}
        total = 0
        for inter_id, inter in rec.state.intersections.items():
            prefix = f"{inter_id}." if network else ""
            for d in Direction:
                point[f"{prefix}{d.value}_queue"] = inter[d].queue_length
                point[f"{prefix}{d.value}_wait"] = round(inter[d].waiting_time, 1)
                point[f"{prefix}{d.value}_vehicles"] = inter[d].vehicle_count
            queue = sum(inter[d].queue_length for d in Direction)
            if network:
                point[f"{prefix}total_queue"] = queue
            total += queue
        point["total_queue"] = total
        return point


def _put_latest(queue: asyncio.Queue, message: dict[str, Any] | None) -> None:
    """Keep only the freshest messages for slow clients."""
    while queue.full():
        try:
            queue.get_nowait()
        except asyncio.QueueEmpty:
            break
    queue.put_nowait(message)
