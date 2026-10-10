"""Emergency priority end to end in SUMO: vehicle -> TrafficState / observation -> manager -> SafetyLayer -> TraCI."""

import json

import pytest

from src.config import load_config
from src.control.safety import validate_sequence
from src.traffic.state import SignalPhase
from tests.conftest import with_tiny_forecaster

pytestmark = pytest.mark.sumo


def _run(scenario, controller="predictive", emergency=True, network="single", tmp_path=None, duration=900, seed=3,
         cfg=None):
    from src.simulation.scenario_runner import run_experiment

    cfg = (cfg or load_config(env={})).with_network(network)
    return run_experiment(controller, scenario, seed=seed, duration=duration, drain_limit=300, cfg=cfg,
                          output_root=tmp_path, emergency=emergency, write_timeseries=False, keep_tripinfo=False)


def _phases(result, junction):
    return [SignalPhase.NS_GREEN] + [SignalPhase(a["phase"]) for a in result.actions if a["intersection_id"] == junction]


def test_ambulance_gets_a_safe_green_corridor(tmp_path):
    cfg = with_tiny_forecaster(load_config(env={}), tmp_path)    # predictive needs a forecaster; trained ones are git-ignored
    base = _run("ambulance_single", emergency=False, tmp_path=tmp_path, cfg=cfg)
    prio = _run("ambulance_single", emergency=True, tmp_path=tmp_path, cfg=cfg)
    # The baseline tracks the ambulance (metrics exist) but never changes a decision.
    assert base.metrics["ev_count"] == 1 and base.metrics["priority_windows"] == 0
    assert not any(json.loads(a["reason"]).get("rule") == "emergency_priority" for a in base.actions)
    # With priority: the corridor runs through the whole state machine and the ambulance does better.
    kinds = [e["kind"] for e in prio.emergency["events"]]
    for a, b in zip(["detected", "planned", "preparing", "active", "passed", "released", "completed"],
                    ["planned", "preparing", "active", "passed", "released", "completed", None]):
        assert a in kinds and (b is None or kinds.index(a) <= kinds.index(b))
    assert prio.emergency["vehicles"][0]["corridor"]["state"] == "COMPLETED"
    assert prio.metrics["ev_junction_stops"] <= base.metrics["ev_junction_stops"]
    assert prio.metrics["ev_avg_travel_time"] <= base.metrics["ev_avg_travel_time"]
    # Safety: every signal change, emergency ones included, follows GREEN -> YELLOW -> ALL_RED -> GREEN.
    validate_sequence(_phases(prio, "I01"))
    assert any(json.loads(a["reason"]).get("rule") == "emergency_priority" for a in prio.actions)
    assert (tmp_path / "predictive" / prio.experiment_id / "emergency_events.csv").is_file()


def test_no_emergency_vehicle_means_identical_runs(tmp_path):
    off = _run("normal", controller="adaptive", emergency=False, tmp_path=tmp_path, duration=600)
    on = _run("normal", controller="adaptive", emergency=True, tmp_path=tmp_path, duration=600)
    assert [(a["sim_time"], a["phase"]) for a in off.actions] == [(a["sim_time"], a["phase"]) for a in on.actions]
    strip = lambda m: {k: v for k, v in m.items() if k != "wall_clock_seconds"}  # noqa: E731
    assert strip(off.metrics) == strip(on.metrics) and on.emergency is None


def test_grid_corridor_prepares_downstream_junctions(tmp_path):
    r = _run("emergency_multi_intersection", controller="adaptive", network="grid", tmp_path=tmp_path)
    vehicle = r.emergency["vehicles"][0]
    assert vehicle["corridor"]["route"] == ["A", "B", "D"]
    events = r.emergency["events"]
    first_active = next(e for e in events if e["kind"] == "active")
    assert first_active["intersection_id"] == "A"
    # When A became active, B and D had already been prepared (proactive corridor, not reactive).
    prepared_before = {e["intersection_id"] for e in events if e["kind"] == "preparing" and e["t"] <= first_active["t"]}
    assert {"B", "D"} <= prepared_before
    assert [e["intersection_id"] for e in events if e["kind"] == "passed"] == ["A", "B", "D"]
    for junction in "ABCD":
        validate_sequence(_phases(r, junction))


def test_conflicting_vehicles_are_both_served_and_the_decision_is_logged(tmp_path):
    r = _run("multiple_emergency", controller="adaptive", tmp_path=tmp_path)
    events = r.emergency["events"]
    conflict = next(e for e in events if e["kind"] == "conflict")
    assert {conflict["detail"]["winner"], conflict["detail"]["loser"]} == {"ambulance_01", "firetruck_01"}
    assert {v["corridor"]["state"] for v in r.emergency["vehicles"]} == {"COMPLETED"}
    validate_sequence(_phases(r, "I01"))


def test_dispatch_into_a_running_simulation(tmp_path):
    """An emergency vehicle added while the simulation runs (the API's register endpoint) is detected and served."""
    from src.emergency.manager import EmergencyPriorityManager
    from src.simulation.emergency_source import dispatch
    from src.simulation.scenario_runner import build_controllers, scenario_spec
    from src.simulation.session import SimulationSession

    cfg = load_config(env={})
    spec = scenario_spec("normal", 600, cfg)
    manager = EmergencyPriorityManager(cfg.emergency, cfg.signal)
    with SimulationSession(spec, build_controllers("adaptive", cfg, spec), "adaptive", cfg, seed=1,
                           drain_limit=60, emergency=manager) as session:
        for _ in range(100):
            session.step()
        edges = dispatch(session.client.connection, "police_live", "police", "W_in", "E_out")
        assert edges == ["W_in", "E_out"]
        for _ in range(120):
            session.step()
    corridor = manager.corridors["police_live"]
    assert manager.vehicles["police_live"].type == "police" and corridor.junctions[0].state.value == "PASSED"


@pytest.mark.rl
def test_rl_controller_works_under_the_emergency_layer(tmp_path):
    cfg = load_config(env={})
    if not any(cfg.rl.models_dir.glob("ppo_v*/model.zip")):
        pytest.skip("no trained PPO policy in models/rl")
    r = _run("ambulance_single", controller="rl", tmp_path=tmp_path)
    assert r.metrics["priority_windows"] >= 1
    validate_sequence(_phases(r, "I01"))


@pytest.mark.parametrize("controller,scenario,network", [
    ("fixed", "ambulance_single", "single"),
    ("fixed_tuned", "firetruck_single", "single"),
    ("fixed_coordinated", "emergency_multi_intersection", "grid"),
])
def test_every_fixed_time_controller_works_under_the_emergency_layer(tmp_path, controller, scenario, network):
    r = _run(scenario, controller=controller, network=network, tmp_path=tmp_path)
    assert r.metrics["priority_windows"] >= 1
    assert {v["corridor"]["state"] for v in r.emergency["vehicles"]} == {"COMPLETED"}
    for junction in ({"I01"} if network == "single" else set("ABCD")):
        validate_sequence(_phases(r, junction))


@pytest.mark.rl
def test_rl_with_prediction_works_under_the_emergency_layer(tmp_path):
    cfg = load_config(env={})
    if not any(cfg.rl.models_dir.glob("ppo_pred_v*/model.zip")):
        pytest.skip("no trained PPO+prediction policy in models/rl")
    r = _run("ambulance_single", controller="rl_pred", tmp_path=tmp_path)
    assert r.metrics["priority_windows"] >= 1
    validate_sequence(_phases(r, "I01"))
