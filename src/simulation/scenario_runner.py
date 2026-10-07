"""Run one controller on one scenario (or one synthetic day) and record reproducible results.

Usage:
    python -m src.simulation.scenario_runner --controller adaptive --scenario morning_peak --seed 42
    python -m src.simulation.scenario_runner --controller fixed --scenario normal --gui

Closed loop per simulation step:
    SUMO -> TrafficState -> [predictor] -> controller.decide -> SafetyLayer -> TraCI -> SUMO
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import secrets
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Protocol, Sequence

from src.config import PROJECT_ROOT, AppConfig, load_config, load_scenarios
from src.control.adaptive import AdaptiveController
from src.control.base import TrafficController
from src.control.fixed import FixedTimeController
from src.control.predictive import PredictiveController
from src.control.safety import SafetyLayer
from src.control.webster import average_window_demand, critical_lane_flows, webster_plan
from src.errors import ConfigurationError
from src.evaluation.metrics import parse_tripinfo, trip_metrics
from src.logging_config import setup_logging
from src.simulation.sumo_client import SumoClient
from src.simulation.traci_adapter import SIM_EPOCH, TraciAdapter
from src.traffic.aggregation import MinuteAggregator
from src.traffic.metrics import StepMetricsCollector
from src.traffic.state import PhaseGroup, TrafficState

logger = logging.getLogger(__name__)

CONTROLLERS = ("fixed", "fixed_tuned", "adaptive", "predictive", "rl", "rl_pred")

DemandSchedule = Sequence[tuple[float, Mapping[str, float]]]


class Predictor(Protocol):
    """Anything that turns the TrafficState stream into forecasts (see src/prediction/inference.py)."""

    model_version: str

    def reset(self) -> None: ...

    def update(self, state: TrafficState) -> Any | None: ...


def tuned_plan(cfg: AppConfig, approach_vph: Mapping[str, float]) -> dict[PhaseGroup, float]:
    """Webster green times for the given expected demand."""
    t = cfg.controllers.fixed_tuned
    plan = webster_plan(
        critical_lane_flows(approach_vph, t.lanes_per_approach),
        saturation_flow=t.saturation_flow_per_lane,
        lost_time_per_phase=cfg.signal.yellow + cfg.signal.all_red,
        min_green=cfg.signal.min_green,
        max_green=cfg.signal.max_green,
        min_cycle=t.min_cycle,
        max_cycle=t.max_cycle,
        max_flow_ratio=t.max_flow_ratio,
    )
    return plan.greens


def build_controller(name: str, cfg: AppConfig, demand_schedule: DemandSchedule | None = None) -> TrafficController:
    """Create a controller by name.

    ``demand_schedule`` = [(start_sim_time, expected veh/h per approach), ...]
    is only used by ``fixed_tuned``, which turns it into Webster plans.
    """
    if name == "fixed":
        return FixedTimeController(cfg.controllers.fixed, cfg.signal)
    if name == "fixed_tuned":
        if not demand_schedule:
            raise ConfigurationError("fixed_tuned needs the expected demand of the scenario")
        schedule = [(start, tuned_plan(cfg, vph)) for start, vph in demand_schedule]
        return FixedTimeController(cfg.controllers.fixed, cfg.signal, schedule=schedule, name="fixed_tuned")
    if name == "adaptive":
        return AdaptiveController(cfg.controllers.adaptive, cfg.signal)
    if name == "predictive":
        return PredictiveController(cfg.controllers.adaptive, cfg.controllers.predictive, cfg.signal)
    if name in ("rl", "rl_pred"):
        from src.control.rl.agent import RLController  # optional: needs requirements-rl.txt

        model_id = cfg.controllers.rl.model if name == "rl" else cfg.controllers.rl.model_pred
        return RLController.from_registry(cfg, name, model_id)
    raise ConfigurationError(f"Unknown controller {name!r}; choose from {CONTROLLERS}")


def load_predictor(cfg: AppConfig, model_id: str | None = None) -> Predictor:
    """Online predictor for the configured (or given) trained model."""
    from src.prediction.inference import TrafficPredictor  # optional dependency: scikit-learn

    return TrafficPredictor.from_registry(cfg.prediction.models_dir, model_id or cfg.controllers.predictive.model,
                                          cfg.intersection.id)


def new_experiment_id() -> str:
    return f"EXP-{datetime.now():%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"


@dataclass
class SimulationSpec:
    """What to simulate, independent of the controller."""

    scenario: str
    sumocfg: Path
    duration: float                       # demand period, seconds
    demand_schedule: DemandSchedule       # expected demand, for fixed_tuned
    sim_epoch: datetime = SIM_EPOCH       # clock time of simulation second 0
    day_type: str | None = None


@dataclass
class RunResult:
    experiment_id: str
    output_dir: Path
    metrics: dict[str, Any]
    run_config: dict[str, Any] = field(default_factory=dict)
    minute_rows: list[dict[str, Any]] = field(default_factory=list)
    actions: list[dict[str, Any]] = field(default_factory=list)
    predictions: list[dict[str, Any]] = field(default_factory=list)


def scenario_spec(scenario: str, duration: float | None = None) -> SimulationSpec:
    """Spec for one of the named scenarios in configs/scenarios.yaml."""
    scenarios = load_scenarios()
    if scenario not in scenarios["scenarios"]:
        raise ConfigurationError(f"Unknown scenario {scenario!r}; available: {sorted(scenarios['scenarios'])}")
    sumocfg = PROJECT_ROOT / "sumo" / "configurations" / f"{scenario}.sumocfg"
    if not sumocfg.is_file():
        raise ConfigurationError(f"{sumocfg} missing; run `python scripts/generate_scenarios.py`")
    duration = float(duration or scenarios["scenarios"][scenario].get("duration")
                     or scenarios.get("defaults", {}).get("duration", 3600))
    windows = scenarios["scenarios"][scenario]["windows"]
    return SimulationSpec(scenario, sumocfg, duration, [(0.0, average_window_demand(windows, 0.0, duration))])


def run_experiment(controller_name: str, scenario: str, *, duration: float | None = None, **kwargs: Any) -> RunResult:
    """Run a named scenario. See :func:`run_simulation` for the keyword arguments."""
    return run_simulation(controller_name, scenario_spec(scenario, duration), **kwargs)


def run_simulation(
    controller_name: str,
    spec: SimulationSpec,
    *,
    seed: int = 42,
    drain_limit: float = 1800.0,
    gui: bool = False,
    gui_delay_ms: int = 100,
    cfg: AppConfig | None = None,
    output_root: Path | None = None,
    experiment_id: str | None = None,
    predictor: Predictor | None = None,
    controller: TrafficController | None = None,
    keep_tripinfo: bool = True,
    write_timeseries: bool = True,
) -> RunResult:
    """Run a closed-loop simulation and write config, logs and metrics to disk.

    The demand period is ``spec.duration`` seconds. The simulation then keeps
    running, without new arrivals, until every vehicle has left or
    ``drain_limit`` seconds have passed. ``controller`` overrides the
    controller built from ``controller_name`` (the name is still recorded).
    """
    cfg = cfg or load_config()
    duration = spec.duration
    controller = controller or build_controller(controller_name, cfg, spec.demand_schedule)
    if getattr(controller, "needs_prediction", False) and predictor is None:
        predictor = load_predictor(cfg)
    experiment_id = experiment_id or new_experiment_id()
    out_dir = (output_root or cfg.paths.experiments_dir) / controller_name / experiment_id
    out_dir.mkdir(parents=True, exist_ok=True)
    tripinfo = out_dir / "tripinfo.xml"

    run_config = {
        "experiment_id": experiment_id,
        "controller": controller_name,
        "scenario": spec.scenario,
        "day_type": spec.day_type,
        "start_time": spec.sim_epoch.isoformat(),
        "seed": seed,
        "duration_seconds": duration,
        "drain_limit_seconds": drain_limit,
        "prediction_model": predictor.model_version if predictor else None,
        "data_label": "synthetic/simulated",
        "parameters": cfg.to_dict(),
    }
    (out_dir / "config.json").write_text(json.dumps(run_config, indent=2), encoding="utf-8")

    sumo_args = [
        "-c", str(spec.sumocfg),
        "--seed", str(seed),
        "--end", str(duration + drain_limit),
        "--step-length", str(cfg.sumo.step_length),
        "--tripinfo-output", str(tripinfo),
        "--device.emissions.probability", "1",
        "--no-step-log", "true",
        "--no-warnings", "true",
        *cfg.sumo.extra_args,
    ]
    if gui:
        sumo_args += ["--start", "true", "--quit-on-end", "true", "--delay", str(gui_delay_ms)]

    collector = StepMetricsCollector()
    aggregator = MinuteAggregator(cfg.intersection.id, cfg.sumo.step_length)
    minute_rows: list[dict[str, Any]] = []
    actions: list[dict[str, Any]] = []
    predictions: list[dict[str, Any]] = []
    safety = SafetyLayer(cfg.signal)
    controller.reset()
    if predictor:
        predictor.reset()
    wall_start = time.perf_counter()
    unfinished = 0
    blocked = 0  # vehicles generated after the demand period and never inserted

    logger.info("Experiment started", extra={"experiment_id": experiment_id, "controller": controller_name,
                                              "scenario": spec.scenario, "seed": seed})
    with SumoClient(sumo_args, gui=gui, sumo_home=cfg.sumo.home, port=cfg.sumo.port,
                    backend=cfg.sumo.backend) as client:
        adapter = TraciAdapter(client, cfg.intersection, sim_epoch=spec.sim_epoch)
        adapter.initialise()
        adapter.apply_signal(safety.phase)
        prediction = None
        while True:
            client.step()
            now = adapter.sim_time()
            state = adapter.get_traffic_state()
            if now <= duration:
                collector.record(state)
                minute_rows.extend(aggregator.add(state))
            if predictor:
                new_prediction = predictor.update(state)
                if new_prediction is not None:
                    prediction = new_prediction
                    predictions.extend(_prediction_rows(new_prediction, cfg.intersection.id, predictor.model_version))
            decision = controller.decide(state, prediction)
            update = safety.update(now, decision)
            if update.changed:
                adapter.apply_signal(update.phase)
                actions.append({
                    "sim_time": now,
                    "timestamp": state.timestamp,
                    "intersection_id": cfg.intersection.id,
                    "phase": update.phase.value,
                    "previous_phase": update.previous_phase.value if update.previous_phase else "",
                    "previous_duration": update.previous_duration,
                    "action": update.trigger,
                    "controller_type": controller_name,
                    "reason": json.dumps(update.reason, sort_keys=True),
                })
                if update.previous_phase is not None and update.previous_phase.is_green:
                    logger.debug("Controller decision", extra={"t": now, "green": update.previous_phase.value,
                                                               "green_duration": update.previous_duration,
                                                               "trigger": update.trigger})
            if now >= duration:
                blocked += adapter.block_new_arrivals()
                remaining = adapter.running_vehicles()
                if remaining == 0:
                    break
                if now >= duration + drain_limit:
                    unfinished = remaining
                    logger.warning("Drain limit reached", extra={"unfinished_vehicles": unfinished})
                    break
        end_time = adapter.sim_time()
    minute_rows.extend(r for r in aggregator.flush() if r["samples"] >= 30)

    metrics: dict[str, Any] = {
        **collector.summary(),
        **trip_metrics(parse_tripinfo(tripinfo), cfg.intersection.approaches, duration),
        "unfinished_vehicles": unfinished,
        "blocked_after_period": blocked,
        "simulated_seconds": end_time,
        "signal_changes": len(actions),
        "green_phases": sum(1 for a in actions if a["phase"].endswith("GREEN")),
        "wall_clock_seconds": round(time.perf_counter() - wall_start, 2),
    }
    if not keep_tripinfo:
        tripinfo.unlink(missing_ok=True)
    if write_timeseries:
        _write_csv(out_dir / "timeseries.csv", collector.rows)
    _write_csv(out_dir / "signal_actions.csv", actions)
    if predictions:
        _write_csv(out_dir / "predictions.csv", predictions)
    (out_dir / "metrics.json").write_text(json.dumps({**run_config, "metrics": metrics}, indent=2), encoding="utf-8")
    logger.info("Experiment completed", extra={"experiment_id": experiment_id,
                                                "avg_wait": metrics["avg_waiting_time"],
                                                "avg_queue": metrics["avg_queue_length"],
                                                "output": out_dir})
    return RunResult(experiment_id, out_dir, metrics, run_config, minute_rows, actions, predictions)


def _prediction_rows(prediction: Any, intersection_id: str, model_version: str) -> list[dict[str, Any]]:
    """Flatten a prediction object that provides ``to_rows()``."""
    rows = prediction.to_rows() if hasattr(prediction, "to_rows") else []
    for r in rows:
        r.setdefault("intersection_id", intersection_id)
        r.setdefault("model_version", model_version)
    return rows


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--controller", choices=CONTROLLERS, required=True)
    parser.add_argument("--scenario", default="normal")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--duration", type=float, default=None, help="demand period in seconds")
    parser.add_argument("--drain-limit", type=float, default=1800.0)
    parser.add_argument("--gui", action="store_true", help="open sumo-gui")
    parser.add_argument("--gui-delay", type=int, default=100, help="sumo-gui delay per step in ms")
    parser.add_argument("--config", default=None, help="alternative YAML config")
    parser.add_argument("--model", default=None, help="prediction model id for --controller predictive")
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    setup_logging(cfg.log_level)
    controller = build_controller(args.controller, cfg, scenario_spec(args.scenario, args.duration).demand_schedule)
    predictor = load_predictor(cfg, args.model) if getattr(controller, "needs_prediction", False) else None
    result = run_experiment(args.controller, args.scenario, seed=args.seed, duration=args.duration,
                            drain_limit=args.drain_limit, gui=args.gui,
                            gui_delay_ms=args.gui_delay, cfg=cfg, predictor=predictor, controller=controller)
    print(json.dumps({"experiment_id": result.experiment_id,
                      "output_dir": str(result.output_dir), "metrics": result.metrics}, indent=2))


if __name__ == "__main__":
    main()
