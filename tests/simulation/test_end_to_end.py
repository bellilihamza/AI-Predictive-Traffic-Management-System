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
    # SUMO's safety counters are recorded (docs/evidence.md); light demand: nothing stuck or colliding
    assert m["teleports"] == 0 and m["colliding_vehicles"] == 0
    assert isinstance(m["emergency_stops"], int) and m["emergency_stops"] >= 0
    assert 0 <= m["p95_waiting_time"] <= m["max_waiting_time"]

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


def test_predictive_closed_loop_with_tiny_model(tmp_path):
    """Predictor + PredictiveController inside the SUMO loop, with a model trained on synthetic minutes."""
    from src.config import load_config
    from src.prediction.features import FEATURE_COLUMNS, build_features, complete_rows, target_columns
    from src.prediction.inference import TrafficPredictor
    from src.prediction.models.baseline import HistoricalAverageModel, make_models
    from tests.unit.test_prediction import synthetic_obs

    cfg = load_config(env={})
    targets = target_columns(cfg.prediction.horizons)
    data = complete_rows(build_features(synthetic_obs(days=3), cfg.prediction.horizons), FEATURE_COLUMNS + targets)
    model = make_models()[2].fit(data[FEATURE_COLUMNS], data[targets])
    fallback = HistoricalAverageModel().fit(data[FEATURE_COLUMNS], data[targets])
    predictor = TrafficPredictor(model, "ridge_test", cfg.prediction.horizons, 15, fallback, cfg.intersection.id)

    result = run_experiment("predictive", "morning_peak", seed=2, duration=1500, drain_limit=600,
                            output_root=tmp_path, experiment_id="EXP-PRED", predictor=predictor, cfg=cfg)
    assert result.run_config["prediction_model"] == "ridge_test"
    # One forecast per completed minute (demand period and drain), 4 approaches x 2 horizons each.
    minutes = int(result.metrics["simulated_seconds"] // 60)
    assert len(result.predictions) == minutes * 4 * len(cfg.prediction.horizons)
    with (result.output_dir / "signal_actions.csv").open() as f:
        rows = list(csv.DictReader(f))
    validate_sequence([SignalPhase.NS_GREEN] + [SignalPhase(r["phase"]) for r in rows])
    reasons = [json.loads(r["reason"]) for r in rows if r["reason"] not in ("", "{}")]
    assert any(r.get("served_prediction_warmup") is True for r in reasons)    # first 15 minutes
    assert any(r.get("served_prediction_warmup") is False for r in reasons)   # model forecasts afterwards


def test_session_controller_swap_keeps_signal_safe(tmp_path):
    """Swapping controllers mid-run must never produce an illegal or too-short phase."""
    from src.config import load_config
    from src.simulation.scenario_runner import build_controller, scenario_spec
    from src.simulation.session import SimulationSession

    cfg = load_config(env={})
    spec = scenario_spec("morning_peak", 600)
    names = ["fixed", "adaptive", "fixed_tuned", "adaptive"]
    session = SimulationSession(spec, build_controller("fixed", cfg), "fixed", cfg, seed=2, drain_limit=300)
    with session:
        t = 0
        while not session.step().done:
            t += 1
            if t % 97 == 0:   # swap at odd moments, including mid-green and mid-transition
                name = names[(t // 97) % len(names)]
                session.set_controller(build_controller(name, cfg, spec.demand_schedule), name)
    phases = [SignalPhase.NS_GREEN] + [SignalPhase(a["phase"]) for a in session.actions]
    validate_sequence(phases)
    for a in session.actions:
        if a["previous_phase"].endswith("GREEN"):
            assert 10 <= a["previous_duration"] <= 60
    assert len({a["controller_type"] for a in session.actions}) >= 2


def test_grid_network_closed_loop(tmp_path):
    """Four junctions, one controller each, legal signal sequences everywhere, swap across the network."""
    from src.config import load_config
    from src.simulation.scenario_runner import build_controllers, run_experiment, scenario_spec
    from src.simulation.session import SimulationSession

    cfg = load_config(env={}).with_network("grid")
    result = run_experiment("adaptive", "grid_corridor_surge", seed=2, duration=900, drain_limit=600, cfg=cfg,
                            output_root=tmp_path, experiment_id="EXP-GRID")
    assert result.run_config["network"] == "grid"
    assert result.metrics["completed_trips"] > 0 and result.metrics["unfinished_vehicles"] == 0
    assert {a["intersection_id"] for a in result.actions} == {"A", "B", "C", "D"}
    assert {r["intersection_id"] for r in result.minute_rows} == {"A", "B", "C", "D"}
    assert {"avg_queue_A", "avg_queue_D", "avg_wait_nA", "avg_wait_sD"} <= set(result.metrics)
    for j in "ABCD":
        rows = [a for a in result.actions if a["intersection_id"] == j]
        validate_sequence([SignalPhase.NS_GREEN] + [SignalPhase(a["phase"]) for a in rows])

    spec = scenario_spec("grid_normal", 600, cfg)
    session = SimulationSession(spec, build_controllers("fixed", cfg, spec), "fixed", cfg, seed=1, drain_limit=300)
    with session:
        t = 0
        while not session.step().done:
            t += 1
            if t == 211:
                session.set_controller(build_controllers("adaptive", cfg, spec), "adaptive")
    for j in "ABCD":
        rows = [a for a in session.actions if a["intersection_id"] == j]
        validate_sequence([SignalPhase.NS_GREEN] + [SignalPhase(a["phase"]) for a in rows])
        assert all(10 <= a["previous_duration"] <= 60 for a in rows if a["previous_phase"].endswith("GREEN"))


def test_network_needs_one_controller_per_junction():
    from src.config import load_config
    from src.simulation.scenario_runner import build_controller, scenario_spec
    from src.simulation.session import SimulationSession

    cfg = load_config(env={}).with_network("grid")
    spec = scenario_spec("grid_normal", 600, cfg)
    with pytest.raises(ValueError):
        SimulationSession(spec, build_controller("adaptive", cfg), "adaptive", cfg)


def test_coordinated_green_wave_on_grid(tmp_path):
    """Downstream junctions start the corridor green about one link travel time after the upstream ones."""
    from src.config import load_config
    from src.simulation.scenario_runner import run_experiment

    cfg = load_config(env={}).with_network("grid")
    result = run_experiment("fixed_coordinated", "grid_peak", seed=1, duration=900, drain_limit=600, cfg=cfg,
                            output_root=tmp_path, experiment_id="EXP-WAVE")
    starts = {j: [a["sim_time"] for a in result.actions if a["intersection_id"] == j and a["phase"] == "NS_GREEN"]
              for j in "ABCD"}
    for j in "ABCD":
        rows = [a for a in result.actions if a["intersection_id"] == j]
        validate_sequence([SignalPhase.NS_GREEN] + [SignalPhase(a["phase"]) for a in rows])
    # steady state: every NS-green start at C follows one at A by ~21.6 s (300 m at 13.89 m/s)
    late_a = [t for t in starts["A"] if t > 300]
    lags = [min((c - a) for c in starts["C"] if c >= a) for a in late_a if any(c >= a for c in starts["C"])]
    assert lags and all(abs(lag - 21.6) <= 1.0 for lag in lags)
