"""SUMO -> TrafficState -> Controller -> SafetyLayer -> TraCI -> SUMO -> Metrics."""

import csv
import json

import pytest

from src.control.safety import validate_sequence
from src.errors import ConfigurationError
from src.simulation.scenario_runner import run_experiment
from src.traffic.state import SignalPhase

pytestmark = pytest.mark.sumo


@pytest.mark.parametrize("controller", ["fixed", "adaptive"])
def test_closed_loop_run(controller, tmp_path):
    result = run_experiment(controller, "normal", seed=3, duration=300, drain_limit=300,
                            output_root=tmp_path, experiment_id="EXP-TEST")
    out = result.output_dir
    for name in ("config.json", "metrics.json", "timeseries.csv", "signal_actions.csv", "tripinfo.xml"):
        assert (out / name).is_file(), name

    m = result.metrics
    assert m["completed_trips"] > 0
    assert m["avg_waiting_time"] >= 0
    assert m["unfinished_vehicles"] == 0
    assert 0 < m["fairness_jain_wait"] <= 1

    record = json.loads((out / "metrics.json").read_text())
    assert record["controller"] == controller and record["seed"] == 3
    assert record["data_label"] == "synthetic/simulated"

    with (out / "signal_actions.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert rows, "controller never changed the signal"
    phases = [SignalPhase.NS_GREEN] + [SignalPhase(r["phase"]) for r in rows]
    validate_sequence(phases)  # GREEN -> YELLOW -> ALL_RED -> GREEN only
    for r in rows:
        if r["previous_phase"].endswith("GREEN"):
            assert 10 <= float(r["previous_duration"]) <= 60
        if r["previous_phase"].endswith("YELLOW"):
            assert float(r["previous_duration"]) == 3


def test_fixed_controller_cycle_is_exact(tmp_path):
    result = run_experiment("fixed", "normal", seed=1, duration=200, drain_limit=300,
                            output_root=tmp_path, experiment_id="EXP-FIXED")
    with (result.output_dir / "signal_actions.csv").open() as f:
        greens = [float(r["previous_duration"]) for r in csv.DictReader(f) if r["previous_phase"].endswith("GREEN")]
    assert greens and all(g == 30 for g in greens)


def test_same_seed_is_reproducible(tmp_path):
    a = run_experiment("adaptive", "morning_peak", seed=5, duration=300, drain_limit=300,
                       output_root=tmp_path / "a", experiment_id="EXP-A")
    b = run_experiment("adaptive", "morning_peak", seed=5, duration=300, drain_limit=300,
                       output_root=tmp_path / "b", experiment_id="EXP-B")
    ignore = {"wall_clock_seconds"}
    assert {k: v for k, v in a.metrics.items() if k not in ignore} == \
           {k: v for k, v in b.metrics.items() if k not in ignore}


def test_unknown_scenario_rejected(tmp_path):
    with pytest.raises(ConfigurationError):
        run_experiment("fixed", "rush_hour_on_mars", output_root=tmp_path)


def test_history_day_is_simulated_and_stored(tmp_path):
    """A short synthetic day: prepare files, simulate, store in a fresh database."""
    from datetime import date

    from src.config import load_config
    from src.database.database import get_engine, init_db
    from src.database.repository import TrafficRepository
    from src.simulation.demand import load_demand_config
    from src.simulation.history import prepare_day, store_result
    from src.simulation.scenario_runner import run_simulation

    cfg = load_config(env={})
    demand_cfg = load_demand_config()
    demand_cfg["simulation"] = {**demand_cfg["simulation"], "start": "07:20", "end": "07:30"}
    demand_cfg["incidents"] = {**demand_cfg["incidents"], "probability_per_day": 1.0,
                               "earliest": "07:21", "latest": "07:22"}
    demand, spec = prepare_day(date(2026, 3, 3), 1, cfg, out_dir=tmp_path / "day", demand_config=demand_cfg)
    assert spec.duration == 600 and spec.sim_epoch.hour == 7

    result = run_simulation("fixed_tuned", spec, seed=4, cfg=cfg, output_root=tmp_path, experiment_id="HIST-T")
    assert len(result.minute_rows) == 10 * 4
    assert result.minute_rows[0]["timestamp"].strftime("%H:%M") == "07:20"

    engine = get_engine(f"sqlite:///{tmp_path / 'h.db'}")
    init_db(engine)
    repo = TrafficRepository(engine)
    store_result(repo, result, spec, "history", 4, demand=demand)
    obs = repo.observations("history")
    assert len(obs) == 40 and obs.arrivals.sum() > 0
    assert len(repo.events()) == 1
    assert repo.runs().controller.tolist() == ["fixed_tuned"]
