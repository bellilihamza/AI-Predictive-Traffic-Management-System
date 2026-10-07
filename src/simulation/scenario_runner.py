"""Run one controller on one scenario and record reproducible results.

Usage:
    python -m src.simulation.scenario_runner --controller adaptive --scenario morning_peak --seed 42
    python -m src.simulation.scenario_runner --controller fixed --scenario normal --gui

Closed loop per simulation step:
    SUMO -> TrafficState -> controller.decide -> SafetyLayer -> TraCI -> SUMO
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import secrets
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence

from src.config import PROJECT_ROOT, AppConfig, load_config, load_scenarios
from src.control.adaptive import AdaptiveController
from src.control.base import TrafficController
from src.control.fixed import FixedTimeController
from src.control.safety import SafetyLayer
from src.control.webster import average_window_demand, critical_lane_flows, webster_plan
from src.errors import ConfigurationError
from src.evaluation.metrics import parse_tripinfo, trip_metrics
from src.logging_config import setup_logging
from src.simulation.sumo_client import SumoClient
from src.simulation.traci_adapter import TraciAdapter
from src.traffic.metrics import StepMetricsCollector
from src.traffic.state import PhaseGroup

logger = logging.getLogger(__name__)

CONTROLLERS = ("fixed", "fixed_tuned", "adaptive")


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


def build_controller(name: str, cfg: AppConfig,
                     demand_schedule: Sequence[tuple[float, Mapping[str, float]]] | None = None) -> TrafficController:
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
    raise ConfigurationError(f"Unknown controller {name!r}; choose from {CONTROLLERS}")


def new_experiment_id() -> str:
    return f"EXP-{datetime.now():%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"


@dataclass
class RunResult:
    experiment_id: str
    output_dir: Path
    metrics: dict[str, Any]


def run_experiment(
    controller_name: str,
    scenario: str,
    *,
    seed: int = 42,
    duration: float | None = None,
    drain_limit: float = 1800.0,
    gui: bool = False,
    gui_delay_ms: int = 100,
    cfg: AppConfig | None = None,
    output_root: Path | None = None,
    experiment_id: str | None = None,
) -> RunResult:
    """Run a closed-loop simulation and write config, logs and metrics to disk.

    The demand period is ``duration`` seconds (default: scenario duration). The
    simulation then keeps running, without new arrivals, until every vehicle
    has left or ``drain_limit`` seconds have passed.
    """
    cfg = cfg or load_config()
    scenarios = load_scenarios()
    if scenario not in scenarios["scenarios"]:
        raise ConfigurationError(f"Unknown scenario {scenario!r}; available: {sorted(scenarios['scenarios'])}")
    sumocfg = PROJECT_ROOT / "sumo" / "configurations" / f"{scenario}.sumocfg"
    if not sumocfg.is_file():
        raise ConfigurationError(f"{sumocfg} missing; run `python scripts/generate_scenarios.py`")
    duration = float(duration or scenarios["scenarios"][scenario].get("duration")
                     or scenarios.get("defaults", {}).get("duration", 3600))

    windows = scenarios["scenarios"][scenario]["windows"]
    controller = build_controller(controller_name, cfg, [(0.0, average_window_demand(windows, 0.0, duration))])
    experiment_id = experiment_id or new_experiment_id()
    out_dir = (output_root or cfg.paths.experiments_dir) / controller_name / experiment_id
    out_dir.mkdir(parents=True, exist_ok=True)
    tripinfo = out_dir / "tripinfo.xml"

    run_config = {
        "experiment_id": experiment_id,
        "controller": controller_name,
        "scenario": scenario,
        "seed": seed,
        "duration_seconds": duration,
        "drain_limit_seconds": drain_limit,
        "prediction_model": None,
        "data_label": "synthetic/simulated",
        "parameters": cfg.to_dict(),
    }
    (out_dir / "config.json").write_text(json.dumps(run_config, indent=2), encoding="utf-8")

    sumo_args = [
        "-c", str(sumocfg),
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
    actions: list[dict[str, Any]] = []
    safety = SafetyLayer(cfg.signal)
    controller.reset()
    wall_start = time.perf_counter()
    unfinished = 0
    blocked = 0  # vehicles generated after the demand period and never inserted

    logger.info("Experiment started", extra={"experiment_id": experiment_id, "controller": controller_name,
                                              "scenario": scenario, "seed": seed})
    with SumoClient(sumo_args, gui=gui, sumo_home=cfg.sumo.home, port=cfg.sumo.port,
                    backend=cfg.sumo.backend) as client:
        adapter = TraciAdapter(client, cfg.intersection)
        adapter.initialise()
        adapter.apply_signal(safety.phase)
        while True:
            client.step()
            now = adapter.sim_time()
            state = adapter.get_traffic_state()
            if now <= duration:
                collector.record(state)
            decision = controller.decide(state)
            update = safety.update(now, decision)
            if update.changed:
                adapter.apply_signal(update.phase)
                actions.append({
                    "sim_time": now,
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
    _write_csv(out_dir / "timeseries.csv", collector.rows)
    _write_csv(out_dir / "signal_actions.csv", actions)
    (out_dir / "metrics.json").write_text(json.dumps({**run_config, "metrics": metrics}, indent=2), encoding="utf-8")
    logger.info("Experiment completed", extra={"experiment_id": experiment_id,
                                                "avg_wait": metrics["avg_waiting_time"],
                                                "avg_queue": metrics["avg_queue_length"],
                                                "output": out_dir})
    return RunResult(experiment_id, out_dir, metrics)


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
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    setup_logging(cfg.log_level)
    result = run_experiment(args.controller, args.scenario, seed=args.seed, duration=args.duration,
                            drain_limit=args.drain_limit, gui=args.gui,
                            gui_delay_ms=args.gui_delay, cfg=cfg)
    print(json.dumps({"experiment_id": result.experiment_id,
                      "output_dir": str(result.output_dir), "metrics": result.metrics}, indent=2))


if __name__ == "__main__":
    main()
