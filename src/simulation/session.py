"""A steppable closed-loop simulation: SUMO -> TrafficState -> [predictor] -> controller -> SafetyLayer -> SUMO.

Used by the batch runner (:func:`src.simulation.scenario_runner.run_simulation`)
and by the live dashboard backend, which advances it one second at a time and
may swap controllers while it runs.

A session drives every signalised intersection of the configured network
(``cfg.net``): one adapter, safety layer, controller and minute aggregator per
intersection, all on one SUMO process. Each controller only sees its own
intersection (``TrafficState.for_intersection``), so controllers are unchanged
between the single intersection and a network. Predictors see the whole
network state, so they can use neighbouring intersections.

With an ``EmergencyPriorityManager`` (milestone 6) every controller decision
passes through ``manager.arbitrate`` before the SafetyLayer:

    controller.decide -> [emergency arbitrate] -> SafetyLayer.update -> SUMO
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from src.config import AppConfig, IntersectionConfig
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
    """What happened in one simulated second.

    ``state`` holds every intersection. ``decision``/``update``/``prediction``
    are those of the first intersection (the only one on the single-intersection
    network); the per-intersection values are in the ``*_by_id`` mappings.
    """

    state: TrafficState
    decision: ControlDecision
    update: SignalUpdate
    prediction: Any | None
    new_prediction: bool
    done: bool
    decisions: Mapping[str, ControlDecision] = field(default_factory=dict)
    updates: Mapping[str, SignalUpdate] = field(default_factory=dict)
    predictions: Mapping[str, Any] = field(default_factory=dict)


class _Node:
    """Everything that belongs to one signalised intersection."""

    def __init__(self, inter: IntersectionConfig, controller: TrafficController, controller_name: str,
                 predictor: Any | None, cfg: AppConfig, begin: float) -> None:
        self.cfg = inter
        self.id = inter.id
        self.controller = controller
        self.controller_name = controller_name
        self.predictor = predictor
        self.prediction: Any | None = None
        self.safety = SafetyLayer(cfg.signal, start_time=float(begin))
        self.aggregator: MinuteAggregator | None = MinuteAggregator(inter.id, cfg.sumo.step_length)
        self.collector = StepMetricsCollector()
        self.adapter: TraciAdapter | None = None


def _per_intersection(value: Any, ids: list[str], what: str) -> dict[str, Any]:
    """Accept one object (single intersection) or a mapping id -> object."""
    if isinstance(value, Mapping):
        missing = set(ids) - set(value)
        if missing:
            raise ValueError(f"No {what} for intersections {sorted(missing)}")
        return {i: value[i] for i in ids}
    if len(ids) != 1:
        raise ValueError(f"A network with {len(ids)} intersections needs one {what} per intersection "
                         f"(a mapping intersection id -> {what})")
    return {ids[0]: value}


class SimulationSession:
    """One SUMO run driven step by step.

    ``spec`` is a :class:`src.simulation.scenario_runner.SimulationSpec`. After
    the demand period (``spec.duration``) new arrivals are blocked and the run
    ends when the network is empty or ``drain_limit`` seconds have passed.
    ``controller`` and ``predictor`` are single objects on the single-intersection
    network, or mappings intersection id -> object on a multi-intersection network.
    """

    def __init__(self, spec: Any, controller: TrafficController | Mapping[str, TrafficController],
                 controller_name: str, cfg: AppConfig, *, seed: int = 42, drain_limit: float = 1800.0,
                 predictor: Any | Mapping[str, Any] | None = None, tripinfo: Path | None = None,
                 gui: bool = False, gui_delay_ms: int = 100, run_until_drained: bool = True,
                 begin: float = 0.0, emergency: Any | None = None) -> None:
        self.spec = spec
        self.cfg = cfg
        self.seed = seed
        self.drain_limit = drain_limit
        self.tripinfo = tripinfo
        self.gui = gui
        self.gui_delay_ms = gui_delay_ms
        self.run_until_drained = run_until_drained
        self.begin = float(begin)  # start mid-way through the demand period (seconds since spec start)
        self.emergency = emergency  # EmergencyPriorityManager or None
        self.emergency_source: Any | None = None

        ids = cfg.net.ids
        controllers = _per_intersection(controller, ids, "controller")
        predictors = (_per_intersection(predictor, ids, "predictor") if predictor is not None
                      else {i: None for i in ids})
        self.nodes: dict[str, _Node] = {
            inter.id: _Node(inter, controllers[inter.id], controller_name, predictors[inter.id], cfg, self.begin)
            for inter in cfg.net.intersections
        }
        self.minute_rows: list[dict[str, Any]] = []
        self.actions: list[dict[str, Any]] = []
        self.predictions: list[dict[str, Any]] = []
        self.unfinished = 0
        self.blocked = 0
        # SUMO's own safety counters (read-only; reading them does not change the simulation):
        # vehicles teleported after being stuck (time-to-teleport), vehicles in a collision (SUMO's
        # default checks: on lanes, not inside junctions) and vehicles braking harder than they can.
        self.teleports = 0
        self.colliding_vehicles = 0
        self.emergency_stops = 0
        self.done = False
        self.client: SumoClient | None = None
        self.decorator = None   # sumo-gui display only (src/simulation/gui_view.py)

    # ------------------------------------------------ single-intersection view
    @property
    def _first(self) -> _Node:
        return next(iter(self.nodes.values()))

    @property
    def controller(self) -> TrafficController:
        return self._first.controller

    @property
    def controller_name(self) -> str:
        return self._first.controller_name

    @property
    def safety(self) -> SafetyLayer:
        return self._first.safety

    @property
    def collector(self) -> StepMetricsCollector:
        return self._first.collector

    @property
    def adapter(self) -> TraciAdapter | None:
        return self._first.adapter

    @property
    def predictor(self) -> Any | None:
        return self._first.predictor

    @property
    def prediction(self) -> Any | None:
        return self._first.prediction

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
            from src.simulation.gui_view import GUI_SETTINGS

            args += ["--start", "true", "--quit-on-end", "true", "--delay", str(self.gui_delay_ms)]
            if GUI_SETTINGS.is_file():   # display only (car shapes, lane arrows); no effect on results
                args += ["--gui-settings-file", str(GUI_SETTINGS)]
        return args

    def start(self) -> "SimulationSession":
        for node in self.nodes.values():
            node.controller.reset()
            if node.predictor is not None:
                node.predictor.reset()
        self.client = SumoClient(self.sumo_args(), gui=self.gui, sumo_home=self.cfg.sumo.home,
                                 port=self.cfg.sumo.port, backend=self.cfg.sumo.backend).start()
        for node in self.nodes.values():
            node.adapter = TraciAdapter(self.client, node.cfg, sim_epoch=self.spec.sim_epoch)
            node.adapter.initialise()
            node.adapter.apply_signal(node.safety.phase)
        if self.gui:
            from src.simulation.gui_view import GuiDecorator

            self.decorator = GuiDecorator(self.client.connection, [n.cfg.tls_id for n in self.nodes.values()])
            self.decorator.setup()
        if self.emergency is not None:
            from src.simulation.emergency_source import SumoEmergencySource

            self.emergency_source = SumoEmergencySource(self.client, self.cfg.net, self.cfg.emergency)
        return self

    def close(self) -> None:
        if self.client is not None:
            self.client.close()
        self.client = None
        for node in self.nodes.values():
            if node.aggregator is not None:
                self.minute_rows.extend(r for r in node.aggregator.flush() if r["samples"] >= 30)
                node.aggregator = None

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
    def set_controller(self, controller: TrafficController | Mapping[str, TrafficController], name: str) -> None:
        """Swap controllers while running.

        The SafetyLayers (and so the current phases and their timers) are kept,
        so a swap can never produce an illegal or too-short signal phase.
        """
        controllers = _per_intersection(controller, list(self.nodes), "controller")
        for node_id, c in controllers.items():
            c.reset()
            self.nodes[node_id].controller = c
            self.nodes[node_id].controller_name = name
        logger.info("Controller swapped", extra={"controller": name, "sim_time": self.sim_time})

    def step(self) -> StepRecord:
        if self.done:
            raise RuntimeError("simulation already finished")
        if self.adapter is None:
            raise RuntimeError("session not started")
        self.client.step()
        sim = self.client.connection.simulation
        self.teleports += sim.getStartingTeleportNumber()
        self.colliding_vehicles += sim.getCollidingVehiclesNumber()
        self.emergency_stops += sim.getEmergencyStoppingVehiclesNumber()
        if self.decorator is not None:
            self.decorator.step()
        duration = self.spec.duration
        now = self.adapter.sim_time()

        local: dict[str, TrafficState] = {}
        for node in self.nodes.values():
            state = node.adapter.get_traffic_state()
            local[node.id] = state
            if now <= duration:
                node.collector.record(state)
                self.minute_rows.extend(node.aggregator.add(state))
        if len(local) == 1:
            network_state = next(iter(local.values()))
        else:
            first = next(iter(local.values()))
            network_state = TrafficState(timestamp=first.timestamp, sim_time=first.sim_time, source=first.source,
                                         intersections={i: s.intersection(i) for i, s in local.items()})

        if self.emergency is not None:
            self.emergency.update(now, self.emergency_source.observations(now))

        new_prediction = False
        decisions: dict[str, ControlDecision] = {}
        updates: dict[str, SignalUpdate] = {}
        for node in self.nodes.values():
            if node.predictor is not None:
                p = node.predictor.update(network_state)
                if p is not None:
                    node.prediction = p
                    new_prediction = True
                    self.predictions.extend(_prediction_rows(p, node.id, node.predictor.model_version))

            state = local[node.id]
            decision = node.controller.decide(state, node.prediction)
            if self.emergency is not None:
                decision = self.emergency.arbitrate(node.id, state, decision, now)
            update = node.safety.update(now, decision)
            decisions[node.id], updates[node.id] = decision, update
            if update.changed:
                node.adapter.apply_signal(update.phase)
                self.actions.append({
                    "sim_time": now,
                    "timestamp": state.timestamp,
                    "intersection_id": node.id,
                    "phase": update.phase.value,
                    "previous_phase": update.previous_phase.value if update.previous_phase else "",
                    "previous_duration": update.previous_duration,
                    "action": update.trigger,
                    "controller_type": node.controller_name,
                    "reason": json.dumps(update.reason, sort_keys=True),
                })

        adapter = self.adapter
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
        first = self._first
        return StepRecord(network_state, decisions[first.id], updates[first.id], first.prediction, new_prediction,
                          self.done, decisions, updates, {i: n.prediction for i, n in self.nodes.items()})

    # ---------------------------------------------------------------- metrics
    def queue_summary(self) -> dict[str, Any]:
        """Queue statistics; on a network, intersection totals are summed and maxima taken over junctions."""
        if len(self.nodes) == 1:
            return self.collector.summary()
        per = {i: n.collector.summary() for i, n in self.nodes.items()}
        out: dict[str, Any] = {
            "avg_queue_length": sum(s["avg_queue_length"] for s in per.values()),
            "max_queue_length": max(s["max_queue_length"] for s in per.values()),
            "max_total_queue": max(s["max_total_queue"] for s in per.values()),
        }
        for i, s in per.items():
            out[f"avg_queue_{i}"] = s["avg_queue_length"]
            out[f"max_queue_{i}"] = s["max_queue_length"]
        return out


def _prediction_rows(prediction: Any, intersection_id: str, model_version: str) -> list[dict[str, Any]]:
    """Flatten a prediction object that provides ``to_rows()``."""
    rows = prediction.to_rows() if hasattr(prediction, "to_rows") else []
    for r in rows:
        r.setdefault("intersection_id", intersection_id)
        r.setdefault("model_version", model_version)
    return rows
