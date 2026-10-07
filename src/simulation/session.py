"""A steppable closed-loop simulation: SUMO -> TrafficState -> [predictor] -> controller -> SafetyLayer -> SUMO.

Used by the batch runner (:func:`src.simulation.scenario_runner.run_simulation`)
and by the live dashboard backend, which advances it one second at a time and
may swap the controller while it runs.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.config import AppConfig
from src.control.base import ControlDecision, TrafficController
from src.control.safety import SafetyLayer, SignalUpdate
from src.simulation.sumo_client import SumoClient
from src.simulation.traci_adapter import TraciAdapter
from src.traffic.aggregation import MinuteAggregator
from src.traffic.metrics import StepMetricsCollector
from src.traffic.state import TrafficState

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class StepRecord:
    """What happened in one simulated second."""

    state: TrafficState
    decision: ControlDecision
    update: SignalUpdate
    prediction: Any | None
    new_prediction: bool
    done: bool


class SimulationSession:
    """One SUMO run driven step by step.

    ``spec`` is a :class:`src.simulation.scenario_runner.SimulationSpec`. After
    the demand period (``spec.duration``) new arrivals are blocked and the run
    ends when the network is empty or ``drain_limit`` seconds have passed.
    """

    def __init__(self, spec: Any, controller: TrafficController, controller_name: str, cfg: AppConfig, *,
                 seed: int = 42, drain_limit: float = 1800.0, predictor: Any | None = None,
                 tripinfo: Path | None = None, gui: bool = False, gui_delay_ms: int = 100,
                 run_until_drained: bool = True, begin: float = 0.0) -> None:
        self.spec = spec
        self.cfg = cfg
        self.controller = controller
        self.controller_name = controller_name
        self.predictor = predictor
        self.seed = seed
        self.drain_limit = drain_limit
        self.tripinfo = tripinfo
        self.gui = gui
        self.gui_delay_ms = gui_delay_ms
        self.run_until_drained = run_until_drained
        self.begin = float(begin)  # start mid-way through the demand period (seconds since spec start)

        self.collector = StepMetricsCollector()
        self.aggregator = MinuteAggregator(cfg.intersection.id, cfg.sumo.step_length)
        self.minute_rows: list[dict[str, Any]] = []
        self.actions: list[dict[str, Any]] = []
        self.predictions: list[dict[str, Any]] = []
        self.safety = SafetyLayer(cfg.signal, start_time=float(begin))
        self.prediction: Any | None = None
        self.unfinished = 0
        self.blocked = 0
        self.done = False
        self.client: SumoClient | None = None
        self.adapter: TraciAdapter | None = None

    # -------------------------------------------------------------- lifecycle
    def sumo_args(self) -> list[str]:
        args = [
            "-c", str(self.spec.sumocfg),
            "--seed", str(self.seed),
            "--end", str(self.spec.duration + self.drain_limit),
            "--step-length", str(self.cfg.sumo.step_length),
            "--no-step-log", "true",
            "--no-warnings", "true",
            *self.cfg.sumo.extra_args,
        ]
        if self.begin > 0:
            args += ["--begin", str(self.begin)]
        if self.tripinfo is not None:
            args += ["--tripinfo-output", str(self.tripinfo), "--device.emissions.probability", "1"]
        if self.gui:
            args += ["--start", "true", "--quit-on-end", "true", "--delay", str(self.gui_delay_ms)]
        return args

    def start(self) -> "SimulationSession":
        self.controller.reset()
        if self.predictor is not None:
            self.predictor.reset()
        self.client = SumoClient(self.sumo_args(), gui=self.gui, sumo_home=self.cfg.sumo.home,
                                 port=self.cfg.sumo.port, backend=self.cfg.sumo.backend).start()
        self.adapter = TraciAdapter(self.client, self.cfg.intersection, sim_epoch=self.spec.sim_epoch)
        self.adapter.initialise()
        self.adapter.apply_signal(self.safety.phase)
        return self

    def close(self) -> None:
        if self.client is not None:
            self.client.close()
        self.client = None
        if self.aggregator is not None:
            self.minute_rows.extend(r for r in self.aggregator.flush() if r["samples"] >= 30)
            self.aggregator = None

    def __enter__(self) -> "SimulationSession":
        return self.start()

    def __exit__(self, *exc_info) -> None:
        self.close()

    @property
    def sim_time(self) -> float:
        if self.adapter is None:
            raise RuntimeError("session not started")
        return self.adapter.sim_time()

    # ------------------------------------------------------------------ steps
    def set_controller(self, controller: TrafficController, name: str) -> None:
        """Swap the controller while running.

        The SafetyLayer (and so the current phase and its timers) is kept, so a
        swap can never produce an illegal or too-short signal phase.
        """
        controller.reset()
        self.controller = controller
        self.controller_name = name
        logger.info("Controller swapped", extra={"controller": name, "sim_time": self.sim_time})

    def step(self) -> StepRecord:
        if self.done:
            raise RuntimeError("simulation already finished")
        if self.adapter is None:
            raise RuntimeError("session not started")
        self.client.step()
        adapter = self.adapter
        duration = self.spec.duration
        now = adapter.sim_time()
        state = adapter.get_traffic_state()
        if now <= duration:
            self.collector.record(state)
            self.minute_rows.extend(self.aggregator.add(state))

        new_prediction = False
        if self.predictor is not None:
            p = self.predictor.update(state)
            if p is not None:
                self.prediction = p
                new_prediction = True
                self.predictions.extend(_prediction_rows(p, self.cfg.intersection.id, self.predictor.model_version))

        decision = self.controller.decide(state, self.prediction)
        update = self.safety.update(now, decision)
        if update.changed:
            adapter.apply_signal(update.phase)
            self.actions.append({
                "sim_time": now,
                "timestamp": state.timestamp,
                "intersection_id": self.cfg.intersection.id,
                "phase": update.phase.value,
                "previous_phase": update.previous_phase.value if update.previous_phase else "",
                "previous_duration": update.previous_duration,
                "action": update.trigger,
                "controller_type": self.controller_name,
                "reason": json.dumps(update.reason, sort_keys=True),
            })

        if now >= duration and self.run_until_drained:
            self.blocked += adapter.block_new_arrivals()
            remaining = adapter.running_vehicles()
            if remaining == 0:
                self.done = True
            elif now >= duration + self.drain_limit:
                self.unfinished = remaining
                logger.warning("Drain limit reached", extra={"unfinished_vehicles": remaining})
                self.done = True
        elif now >= duration:
            self.done = True
        return StepRecord(state, decision, update, self.prediction, new_prediction, self.done)


def _prediction_rows(prediction: Any, intersection_id: str, model_version: str) -> list[dict[str, Any]]:
    """Flatten a prediction object that provides ``to_rows()``."""
    rows = prediction.to_rows() if hasattr(prediction, "to_rows") else []
    for r in rows:
        r.setdefault("intersection_id", intersection_id)
        r.setdefault("model_version", model_version)
    return rows
