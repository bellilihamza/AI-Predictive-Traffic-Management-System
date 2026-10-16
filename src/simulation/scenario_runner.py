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

from src.config import PROJECT_ROOT, AppConfig, load_config, load_emergency_scenarios, load_scenarios
from src.control.adaptive import AdaptiveController
from src.control.base import TrafficController
from src.control.fixed import FixedTimeController
from src.control.predictive import PredictiveController
from src.control.webster import average_window_demand, critical_lane_flows, webster_plan
from src.emergency.manager import EmergencyPriorityManager
from src.errors import ConfigurationError
from src.evaluation.emergency import emergency_metrics, split_trips
from src.evaluation.metrics import parse_tripinfo, trip_metrics
from src.logging_config import setup_logging
from src.simulation.session import SimulationSession
from src.simulation.traci_adapter import SIM_EPOCH
from src.traffic.state import PhaseGroup, TrafficState

logger = logging.getLogger(__name__)

CONTROLLERS = ("fixed", "fixed_tuned", "fixed_coordinated", "adaptive", "predictive", "rl", "rl_pred", "marl")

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
    if name == "marl":
        raise ConfigurationError("marl (one shared RL policy per junction) needs a multi-intersection network")
    raise ConfigurationError(f"Unknown controller {name!r}; choose from {CONTROLLERS}")


def marl_controllers(cfg: AppConfig) -> dict[str, TrafficController]:
    """One RLController per junction, all around one loaded copy of the shared ``ppo_grid`` policy."""
    from stable_baselines3 import PPO  # optional: needs requirements-rl.txt

    from src.control.rl.agent import VARIANTS, RLController, resolve_policy_path

    path = resolve_policy_path(cfg.rl.models_dir, VARIANTS["marl"], cfg.controllers.rl.model_grid)
    meta = json.loads((path / "metadata.json").read_text(encoding="utf-8"))
    if meta.get("network") != cfg.net.name:
        raise ConfigurationError(f"Policy {meta['model_id']} was trained on network {meta.get('network')!r}, "
                                 f"not {cfg.net.name!r}")
    policy = PPO.load(path / "model.zip", device="cpu")
    return {i: RLController.from_policy(cfg, policy, meta, path, "marl") for i in cfg.net.ids}


def load_predictor(cfg: AppConfig, model_id: str | None = None, intersection_id: str | None = None) -> Predictor:
    """Online predictor for the configured (or given) trained model and one intersection."""
    from src.prediction.inference import TrafficPredictor  # optional dependency: scikit-learn

    default = cfg.net.prediction_model if len(cfg.net.ids) > 1 else cfg.controllers.predictive.model
    return TrafficPredictor.from_registry(cfg.prediction.models_dir, model_id or default,
                                          intersection_id or cfg.intersection.id, network=cfg.net)


def build_controllers(name: str, cfg: AppConfig, spec: "SimulationSpec") -> TrafficController | dict[str, TrafficController]:
    """One controller (single intersection) or one independent controller per network intersection.

    ``spec.demand_schedule`` is either one schedule or a mapping intersection id -> schedule.
    """
    schedules = spec.demand_schedule
    if name == "fixed_coordinated":
        from src.control.coordination import CoordinatedFixedController, coordinated_plans

        per_junction = schedules if isinstance(schedules, Mapping) else {cfg.intersection.id: schedules}
        if not per_junction or not all(per_junction.get(i) for i in cfg.net.ids):
            raise ConfigurationError("fixed_coordinated needs the expected demand of every junction")
        c = cfg.controllers.fixed_coordinated
        plans = coordinated_plans(cfg.net, per_junction, cfg.signal, cfg.controllers.fixed_tuned,
                                  c.speed_ms, c.extra_offset_s)
        controllers = {i: CoordinatedFixedController(plans[i]) for i in cfg.net.ids}
        return controllers if len(cfg.net.ids) > 1 else controllers[cfg.intersection.id]
    if len(cfg.net.ids) == 1:
        schedule = schedules[cfg.intersection.id] if isinstance(schedules, Mapping) else schedules
        return build_controller(name, cfg, schedule)
    if name == "marl":
        return marl_controllers(cfg)
    out = {}
    for inter_id in cfg.net.ids:
        schedule = schedules.get(inter_id) if isinstance(schedules, Mapping) else schedules
        out[inter_id] = build_controller(name, cfg, schedule)
    return out


def load_predictors(cfg: AppConfig, controllers: Any, model_id: str | None = None) -> Any | None:
    """Predictor(s) for controllers that need forecasts; None when none of them does."""
    many = isinstance(controllers, Mapping)
    needs = any(getattr(c, "needs_prediction", False) for c in (controllers.values() if many else [controllers]))
    if not needs:
        return None
    if not many:
        return load_predictor(cfg, model_id)
    return {i: load_predictor(cfg, model_id, i) for i in controllers}


def new_experiment_id() -> str:
    return f"EXP-{datetime.now():%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"


@dataclass
class SimulationSpec:
    """What to simulate, independent of the controller."""

    scenario: str
    sumocfg: Path
    duration: float                       # demand period, seconds
    demand_schedule: DemandSchedule | Mapping[str, DemandSchedule]  # expected demand (per junction on a network)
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
    emergency: dict[str, Any] | None = None     # emergency vehicles, corridors, events, windows, metrics


def scenario_spec(scenario: str, duration: float | None = None, cfg: AppConfig | None = None) -> SimulationSpec:
    """Spec for a named scenario: configs/scenarios.yaml, or the active network's own scenarios."""
    cfg = cfg or load_config()
    sumocfg = PROJECT_ROOT / "sumo" / "configurations" / f"{scenario}.sumocfg"
    emergency = load_emergency_scenarios()
    if scenario in emergency:   # base demand scenario + emergency vehicles (configs/emergency.yaml)
        em = emergency[scenario]
        if em["network"] != cfg.net.name:
            raise ConfigurationError(f"Scenario {scenario} runs on network {em['network']!r}; use --network {em['network']}")
        if not sumocfg.is_file():
            raise ConfigurationError(f"{sumocfg} missing; run `python scripts/generate_scenarios.py --emergency`")
        base = scenario_spec(em["base"], duration or em.get("duration"), cfg)
        return SimulationSpec(scenario, sumocfg, base.duration, base.demand_schedule)
    if len(cfg.net.ids) > 1:
        from src.simulation.network_demand import network_demand_config, od_pairs, schedule_from_windows

        scenarios = network_demand_config(cfg.net).get("scenarios", {})
        if scenario not in scenarios:
            raise ConfigurationError(f"Unknown scenario {scenario!r} for network {cfg.net.name}; "
                                     f"available: {sorted(scenarios)}")
        if not sumocfg.is_file():
            raise ConfigurationError(f"{sumocfg} missing; run `python scripts/generate_scenarios.py --network "
                                     f"{cfg.net.name}`")
        windows = scenarios[scenario]["windows"]
        duration = float(duration or max(w["end"] for w in windows))
        schedules = schedule_from_windows(windows, od_pairs(cfg.net), duration, duration)
        return SimulationSpec(scenario, sumocfg, duration, schedules)
    scenarios = load_scenarios()
    if scenario not in scenarios["scenarios"]:
        raise ConfigurationError(f"Unknown scenario {scenario!r}; available: {sorted(scenarios['scenarios'])}")
    if not sumocfg.is_file():
        raise ConfigurationError(f"{sumocfg} missing; run `python scripts/generate_scenarios.py`")
    duration = float(duration or scenarios["scenarios"][scenario].get("duration")
                     or scenarios.get("defaults", {}).get("duration", 3600))
    windows = scenarios["scenarios"][scenario]["windows"]
    return SimulationSpec(scenario, sumocfg, duration, [(0.0, average_window_demand(windows, 0.0, duration))])


def run_experiment(controller_name: str, scenario: str, *, duration: float | None = None, **kwargs: Any) -> RunResult:
    """Run a named scenario. See :func:`run_simulation` for the keyword arguments."""
    return run_simulation(controller_name, scenario_spec(scenario, duration, kwargs.get("cfg")), **kwargs)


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
    emergency: bool | None = None,
) -> RunResult:
    """Run a closed-loop simulation and write config, logs and metrics to disk.

    The demand period is ``spec.duration`` seconds. The simulation then keeps
    running, without new arrivals, until every vehicle has left or
    ``drain_limit`` seconds have passed. ``controller`` overrides the
    controller built from ``controller_name`` (the name is still recorded).
    """
    cfg = cfg or load_config()
    duration = spec.duration
    controller = controller or build_controllers(controller_name, cfg, spec)
    if predictor is None:
        predictor = load_predictors(cfg, controller)
    emergency_on = cfg.emergency.enabled if emergency is None else bool(emergency)
    manager = EmergencyPriorityManager(cfg.emergency, cfg.signal, act=emergency_on)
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
        "network": cfg.net.name,
        "prediction_model": _model_version(predictor),
        "emergency_priority": emergency_on,
        "data_label": "synthetic/simulated",
        "parameters": cfg.to_dict(),
    }
    (out_dir / "config.json").write_text(json.dumps(run_config, indent=2), encoding="utf-8")

    session = SimulationSession(spec, controller, controller_name, cfg, seed=seed, drain_limit=drain_limit,
                                predictor=predictor, tripinfo=tripinfo, gui=gui, gui_delay_ms=gui_delay_ms,
                                emergency=manager)
    wall_start = time.perf_counter()
    logger.info("Experiment started", extra={"experiment_id": experiment_id, "controller": controller_name,
                                              "scenario": spec.scenario, "seed": seed})
    with session:
        while not session.step().done:
            pass
        end_time = session.sim_time
    actions, predictions = session.actions, session.predictions
    minute_rows = session.minute_rows
    unfinished, blocked = session.unfinished, session.blocked

    normal_trips, ev_trips = split_trips(parse_tripinfo(tripinfo), set(manager.vehicles), cfg.emergency.vtype_prefixes)
    metrics: dict[str, Any] = {
        **session.queue_summary(),
        **trip_metrics(normal_trips, trip_groups(cfg), duration),   # normal traffic only
        "unfinished_vehicles": unfinished,
        "blocked_after_period": blocked,
        "teleports": session.teleports,
        "colliding_vehicles": session.colliding_vehicles,
        "emergency_stops": session.emergency_stops,
        "simulated_seconds": end_time,
        "signal_changes": len(actions),
        "green_phases": sum(1 for a in actions if a["phase"].endswith("GREEN")),
        "wall_clock_seconds": round(time.perf_counter() - wall_start, 2),
    }
    emergency_record = None
    if manager.vehicles or ev_trips:
        ev = emergency_metrics(ev_trips, manager.summary())
        metrics.update({k: v for k, v in ev.items() if k != "ev_vehicles"})
        emergency_record = {**manager.summary(), "metrics": ev, "priority_enabled": emergency_on}
        (out_dir / "emergency.json").write_text(json.dumps(emergency_record, indent=2, default=str), encoding="utf-8")
        _write_csv(out_dir / "emergency_events.csv",
                   [{**e, "detail": json.dumps(e["detail"], default=str)} for e in emergency_record["events"]])
    if not keep_tripinfo:
        tripinfo.unlink(missing_ok=True)
    if write_timeseries:
        if len(session.nodes) == 1:
            series = session.collector.rows
        else:
            series = [{"intersection_id": i, **r} for i, n in session.nodes.items() for r in n.collector.rows]
        _write_csv(out_dir / "timeseries.csv", series)
    _write_csv(out_dir / "signal_actions.csv", actions)
    if predictions:
        _write_csv(out_dir / "predictions.csv", predictions)
    (out_dir / "metrics.json").write_text(json.dumps({**run_config, "metrics": metrics}, indent=2), encoding="utf-8")
    logger.info("Experiment completed", extra={"experiment_id": experiment_id,
                                                "avg_wait": metrics["avg_waiting_time"],
                                                "avg_queue": metrics["avg_queue_length"],
                                                "output": out_dir})
    return RunResult(experiment_id, out_dir, metrics, run_config, minute_rows, actions, predictions,
                     emergency_record)


def trip_groups(cfg: AppConfig) -> Mapping[str, str]:
    """Departure edge per group for per-group waits and fairness.

    Single intersection: the four approaches. Network: the external entries
    (every trip starts on an entry edge).
    """
    if len(cfg.net.ids) == 1:
        return cfg.intersection.approaches
    return {name: entry.in_edge for name, entry in cfg.net.entries.items()}


def _model_version(predictor: Any) -> str | None:
    if predictor is None:
        return None
    if isinstance(predictor, Mapping):
        versions = {getattr(p, "model_version", None) for p in predictor.values()}
        return next(iter(versions)) if len(versions) == 1 else ",".join(sorted(map(str, versions)))
    return getattr(predictor, "model_version", None)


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
    parser.add_argument("--network", default="single", help="single or a network in configs/networks/")
    parser.add_argument("--model", default=None, help="prediction model id for --controller predictive")
    parser.add_argument("--emergency", action=argparse.BooleanOptionalAction, default=None,
                        help="emergency priority layer on/off (default: emergency.enabled in the config)")
    args = parser.parse_args(argv)

    cfg = load_config(args.config).with_network(args.network)
    setup_logging(cfg.log_level)
    controller = build_controllers(args.controller, cfg, scenario_spec(args.scenario, args.duration, cfg))
    predictor = load_predictors(cfg, controller, args.model)
    result = run_experiment(args.controller, args.scenario, seed=args.seed, duration=args.duration,
                            drain_limit=args.drain_limit, gui=args.gui,
                            gui_delay_ms=args.gui_delay, cfg=cfg, predictor=predictor, controller=controller,
                            emergency=args.emergency)
    print(json.dumps({"experiment_id": result.experiment_id,
                      "output_dir": str(result.output_dir), "metrics": result.metrics}, indent=2))


if __name__ == "__main__":
    main()
