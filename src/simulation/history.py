"""Simulate synthetic days and store them in the historical database."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from src.config import PROJECT_ROOT, AppConfig, load_scenarios
from src.database.repository import TrafficRepository
from src.simulation.demand import DayDemand, generate_day, hourly_expected_demand, load_demand_config
from src.simulation.routes import build_route_file, build_sumocfg
from src.simulation.scenario_runner import RunResult, SimulationSpec

GENERATED_DIR = PROJECT_ROOT / "datasets" / "generated"
TLS_FILE = PROJECT_ROOT / "sumo" / "traffic_lights" / "signal_program.add.xml"


def day_seed(base_seed: int, day: date) -> int:
    """Deterministic SUMO seed per (base seed, date)."""
    return (base_seed * 100_003 + day.toordinal()) % 2_147_483_647


def prepare_day(day: date, demand_seed: int, cfg: AppConfig, out_dir: Path | None = None,
                demand_config: dict | None = None) -> tuple[DayDemand, SimulationSpec]:
    """Generate the day's demand and write its route file and sumocfg."""
    demand = generate_day(day, demand_seed, demand_config or load_demand_config())
    out_dir = out_dir or GENERATED_DIR / day.isoformat()
    out_dir.mkdir(parents=True, exist_ok=True)
    turning = load_scenarios().get("defaults", {}).get("turning", {"left": 0.15, "straight": 0.7, "right": 0.15})
    comments = [f"SYNTHETIC / SIMULATED demand for {day.isoformat()} ({demand.day_type}), demand seed {demand_seed}.",
                f"Simulation second 0 = {demand.start.isoformat()}. Incidents: "
                + ("; ".join(f"{i.direction.value} x{i.multiplier} {i.start_s:.0f}-{i.end_s:.0f}s" for i in demand.incidents)
                   or "none")]
    route_file = out_dir / "day.rou.xml"
    route_file.write_text(build_route_file(day.isoformat(), demand.windows, turning, cfg.intersection.approaches,
                                           comments), encoding="utf-8")
    sumocfg = out_dir / "day.sumocfg"
    sumocfg.write_text(build_sumocfg(route_file, cfg.paths.network, TLS_FILE, demand.duration_s, out_dir,
                                     generator="src/simulation/history.py"), encoding="utf-8")
    spec = SimulationSpec(
        scenario=f"day_{day.isoformat()}",
        sumocfg=sumocfg,
        duration=float(demand.duration_s),
        demand_schedule=hourly_expected_demand(demand, cfg.controllers.fixed_tuned.plan_interval),
        sim_epoch=demand.start,
        day_type=demand.day_type,
    )
    return demand, spec


def run_record(result: RunResult, spec: SimulationSpec, purpose: str, seed: int,
               model_version: str | None = None) -> dict[str, Any]:
    return {
        "id": result.experiment_id,
        "purpose": purpose,
        "scenario": spec.scenario,
        "day_type": spec.day_type,
        "start_time": spec.sim_epoch.replace(tzinfo=None),
        "duration_s": spec.duration,
        "controller": result.run_config["controller"],
        "seed": seed,
        "model_version": model_version,
        "source": "SUMO",
        "is_synthetic": True,
        "metrics": {k: v for k, v in result.metrics.items() if isinstance(v, (int, float)) or v is None},
    }


def store_result(repo: TrafficRepository, result: RunResult, spec: SimulationSpec, purpose: str, seed: int,
                 demand: DayDemand | None = None, model_version: str | None = None, replace: bool = False) -> None:
    """Persist a finished run: run row, minute observations, signal actions, predictions, events."""
    run_id = result.experiment_id
    repo.save_run(run_record(result, spec, purpose, seed, model_version), replace=replace)
    repo.add_observations({**r, "run_id": run_id, "source": "SUMO"} for r in result.minute_rows)
    repo.add_signal_actions({
        "run_id": run_id,
        "timestamp": datetime.fromisoformat(a["timestamp"]).replace(tzinfo=None),
        "intersection_id": a["intersection_id"],
        "phase": a["phase"],
        "action": a["action"],
        "green_duration": a["previous_duration"],
        "reason": a["reason"],
        "controller_type": a["controller_type"],
    } for a in result.actions)
    repo.add_predictions({**p, "run_id": run_id} for p in result.predictions)
    if demand is not None:
        repo.add_events({
            "run_id": run_id,
            "intersection_id": result.run_config["parameters"]["intersection"]["id"],
            "direction": inc.direction.value,
            "kind": "demand_surge",
            "start": demand.start + timedelta(seconds=inc.start_s),
            "end": demand.start + timedelta(seconds=inc.end_s),
            "magnitude": inc.multiplier,
        } for inc in demand.incidents)
