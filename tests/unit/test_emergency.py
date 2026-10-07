"""Emergency priority: model, manager decisions, corridor state machine, conflicts, recovery, safety."""

from dataclasses import replace

import pytest

from src.config import EmergencyConfig, SignalConfig
from src.control.base import Action, ControlDecision
from src.control.explain import explain_decision
from src.control.safety import SafetyLayer, validate_sequence
from src.emergency.manager import EmergencyPriorityManager
from src.emergency.models import (
    CorridorState,
    EmergencyStatus,
    EmergencyVehicleObservation,
    JunctionPriority,
    UpcomingJunction,
)
from src.errors import ConfigurationError
from src.traffic.state import Direction, PhaseGroup, SignalPhase
from tests.conftest import SIGNAL, make_state

CFG = EmergencyConfig()
N, E = Direction.NORTH, Direction.EAST


def obs(vid="EV1", kind="ambulance", speed=10.0, upcoming=(("I01", N, 300.0),)):
    return EmergencyVehicleObservation(vid, kind, speed, tuple(UpcomingJunction(j, d, dist) for j, d, dist in upcoming))


def state(phase=SignalPhase.NS_GREEN, time_in_phase=20.0, **dirs):
    return make_state(phase, time_in_phase, **dirs)


NORMAL_KEEP = ControlDecision.keep(rule="pressure")
NORMAL_SWITCH = ControlDecision.switch(rule="pressure")


def test_config_priorities_are_configurable_and_validated():
    assert CFG.priority["ambulance"] == CFG.priority["fire_truck"] > CFG.priority["police"]
    custom = EmergencyConfig(priority={"ambulance": 100, "civil_protection": 70},
                             vtype_prefixes={"ambulance": "ambulance", "cp": "civil_protection"})
    m = EmergencyPriorityManager(custom, SIGNAL)
    m.update(0, [obs(kind="civil_protection")])
    assert m.vehicles["EV1"].priority_level == 70
    with pytest.raises(ValueError, match="Unknown emergency vehicle type"):
        m.update(1, [obs("EV2", kind="taxi")])
    with pytest.raises(ConfigurationError):
        EmergencyConfig(vtype_prefixes={"x": "unknown"})
    with pytest.raises(ConfigurationError):
        SignalConfig(max_green=60, priority_max_green=50)


def test_no_emergency_returns_the_normal_decision_unchanged():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    m.update(0, [])
    s = state()
    assert m.arbitrate("I01", s, NORMAL_SWITCH, 0) is NORMAL_SWITCH
    assert m.arbitrate("I01", s, NORMAL_KEEP, 0) is NORMAL_KEEP


def test_eta_and_corridor_planning_over_several_junctions():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    upcoming = (("A", Direction.WEST, 120.0), ("B", Direction.WEST, 420.0), ("D", N, 720.0))
    m.update(0, [obs(speed=12.0, upcoming=upcoming)])
    v, c = m.vehicles["EV1"], m.corridors["EV1"]
    assert v.eta == pytest.approx({"A": 10.0, "B": 35.0, "D": 60.0})
    assert [p.junction_id for p in c.junctions] == ["A", "B", "D"]
    # All three within the 60 s horizon -> prepared before the vehicle arrives.
    assert [p.state for p in c.junctions] == [JunctionPriority.PREPARING] * 3
    assert c.state is CorridorState.PREPARING
    # A stopped vehicle still gets an ETA (planning speed), not infinity.
    m.update(1, [obs(speed=0.0, upcoming=upcoming)])
    assert v.eta["A"] == pytest.approx(120.0 / CFG.min_planning_speed_ms)
    kinds = [e.kind for e in m.events]
    assert kinds[:2] == ["detected", "planned"] and kinds.count("preparing") == 3


def test_hold_green_for_the_vehicle_and_veto_a_switch_away():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    m.update(0, [obs(speed=10.0, upcoming=(("I01", N, 100.0),))])   # ETA 10 s, NS green
    d = m.arbitrate("I01", state(SignalPhase.NS_GREEN), NORMAL_SWITCH, 0)
    assert d.action is Action.KEEP and d.reason["emergency_hold"] and d.reason["rule"] == "emergency_priority"
    assert m.corridors["EV1"].junctions[0].state is JunctionPriority.ACTIVE
    assert m.corridors["EV1"].state is CorridorState.ACTIVE
    assert "holding" in explain_decision(d.reason, "NS_GREEN").headline.lower()


def test_switch_requested_only_when_needed_and_early_enough():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    # Vehicle from the east (EW) while NS is green; ETA 50 s: too early, the normal controller decides.
    m.update(0, [obs(speed=10.0, upcoming=(("I01", E, 500.0),))])
    assert m.arbitrate("I01", state(SignalPhase.NS_GREEN, 20.0), NORMAL_KEEP, 0) is NORMAL_KEEP
    # ETA 12 s <= switch lead (15 s): request the switch.
    m.update(38, [obs(speed=10.0, upcoming=(("I01", E, 120.0),))])
    d = m.arbitrate("I01", state(SignalPhase.NS_GREEN, 58.0), NORMAL_KEEP, 38)
    assert d.action is Action.SWITCH and d.reason["action"] == "switch_for_emergency"
    # The lead time includes the minimum green still to run: NS green only 2 s old, ETA 22 s -> switch now.
    m2 = EmergencyPriorityManager(CFG, SIGNAL)
    m2.update(0, [obs(speed=10.0, upcoming=(("I01", E, 220.0),))])
    assert m2.arbitrate("I01", state(SignalPhase.NS_GREEN, 2.0), NORMAL_KEEP, 0).action is Action.SWITCH
    # During yellow / all-red nothing is decided: the safety layer completes the change.
    assert m.arbitrate("I01", state(SignalPhase.NS_YELLOW, 1.0), NORMAL_KEEP, 39) is NORMAL_KEEP


def test_far_vehicle_lets_the_controller_cycle():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    m.update(0, [obs(speed=10.0, upcoming=(("I01", N, 500.0),))])   # ETA 50 s > return time (29 s)
    assert m.arbitrate("I01", state(SignalPhase.NS_GREEN), NORMAL_SWITCH, 0) is NORMAL_SWITCH


def test_pass_release_complete_and_eta_error():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    m.update(0, [obs(speed=10.0, upcoming=(("A", N, 100.0), ("C", N, 400.0)))])
    m.arbitrate("A", state(SignalPhase.NS_GREEN), NORMAL_KEEP, 0)
    m.update(11, [obs(speed=10.0, upcoming=(("C", N, 290.0),))])     # A no longer ahead -> passed
    a, c_plan = m.corridors["EV1"].junctions
    assert a.state is JunctionPriority.PASSED and a.passed_at == 11
    passed = next(e for e in m.events if e.kind == "passed")
    assert passed.detail["eta_error_s"] == pytest.approx(1.0)
    assert any(e.kind == "released" and e.intersection_id == "A" for e in m.events)
    assert m.windows[0].end == 11 and m.windows[0].held_group is PhaseGroup.EW
    m.update(41, [obs(speed=10.0, upcoming=())])                     # past C, still driving
    assert m.corridors["EV1"].state is CorridorState.PASSING and m.vehicles["EV1"].status is EmergencyStatus.PASSING
    m.update(45, [])                                                 # arrived (left the network)
    assert m.corridors["EV1"].state is CorridorState.COMPLETED
    assert m.vehicles["EV1"].status is EmergencyStatus.COMPLETED
    assert m.arbitrate("C", state(), NORMAL_SWITCH, 46) is NORMAL_SWITCH   # priority released


def test_vehicle_lost_before_its_junction_cancels_the_corridor():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    m.update(0, [obs(speed=10.0, upcoming=(("I01", N, 100.0),))])
    m.arbitrate("I01", state(SignalPhase.NS_GREEN), NORMAL_KEEP, 0)
    m.update(2, [])
    assert m.corridors["EV1"].state is CorridorState.PREPARING or m.corridors["EV1"].state is CorridorState.ACTIVE
    m.update(2 + CFG.lost_after_s, [])
    assert m.corridors["EV1"].state is CorridorState.CANCELLED
    assert m.vehicles["EV1"].status is EmergencyStatus.LOST
    assert m.corridors["EV1"].junctions[0].state is JunctionPriority.CANCELLED
    assert m.arbitrate("I01", state(SignalPhase.NS_GREEN), NORMAL_SWITCH, 8).reason.get("rule") != "emergency_priority"


def test_conflict_higher_priority_wins_and_is_logged():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    police = obs("POL", "police", 10.0, (("I01", N, 100.0),))       # ETA 10 s, priority 80
    ambulance = obs("AMB", "ambulance", 10.0, (("I01", E, 120.0),))  # ETA 12 s, priority 100
    m.update(0, [police, ambulance])
    d = m.arbitrate("I01", state(SignalPhase.NS_GREEN, 30.0), NORMAL_KEEP, 0)
    assert d.action is Action.SWITCH and d.reason["vehicle"] == "AMB"
    conflict = next(e for e in m.events if e.kind == "conflict")
    assert conflict.detail["winner"] == "AMB" and conflict.detail["loser"] == "POL"
    assert conflict.detail["winner_score"] > conflict.detail["loser_score"]
    # The loser is not forgotten: once the winner passed, it gets the junction.
    m.update(14, [obs("POL", "police", 10.0, (("I01", N, 60.0),)), obs("AMB", "ambulance", 10.0, ())])
    d = m.arbitrate("I01", state(SignalPhase.EW_GREEN, 10.0), NORMAL_KEEP, 14)
    assert d.action is Action.SWITCH and d.reason["vehicle"] == "POL"


def test_same_group_vehicles_are_served_together_and_active_plan_is_sticky():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    m.update(0, [obs("A1", "ambulance", 10.0, (("I01", N, 100.0),)),
                 obs("F1", "fire_truck", 10.0, (("I01", Direction.SOUTH, 90.0),))])
    d = m.arbitrate("I01", state(SignalPhase.NS_GREEN), NORMAL_SWITCH, 0)
    assert d.action is Action.KEEP and not any(e.kind == "conflict" for e in m.events)
    first = d.reason["vehicle"]
    # A slightly higher score elsewhere does not steal an active junction.
    m.update(1, [obs("A1", "ambulance", 10.0, (("I01", N, 90.0),)),
                 obs("F1", "fire_truck", 10.0, (("I01", Direction.SOUTH, 80.0),)),
                 obs("A2", "ambulance", 10.0, (("I01", E, 70.0),))])
    assert m.arbitrate("I01", state(SignalPhase.NS_GREEN), NORMAL_SWITCH, 1).reason["vehicle"] == first


def test_recovery_serves_the_held_approaches_once():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    m.update(0, [obs(speed=10.0, upcoming=(("I01", N, 100.0),))])
    m.arbitrate("I01", state(SignalPhase.NS_GREEN, 5.0, east={"vehicle_count": 4, "queue_length": 4}), NORMAL_KEEP, 0)
    m.update(11, [obs(speed=10.0, upcoming=())])
    held = {"east": {"vehicle_count": 9, "queue_length": 9, "time_since_green": 45.0},
            "west": {"vehicle_count": 3, "queue_length": 3, "time_since_green": 45.0}}
    d = m.arbitrate("I01", state(SignalPhase.NS_GREEN, 20.0, **held), NORMAL_KEEP, 12)
    assert d.action is Action.SWITCH and d.reason["rule"] == "emergency_recovery"
    assert m.arbitrate("I01", state(SignalPhase.NS_GREEN, 21.0, **held), NORMAL_KEEP, 13) is NORMAL_KEEP   # once
    w = m.windows[0]
    assert w.held_queue_start == 4 and w.held_queue_at_release == 12 and w.recovered_at is None
    m.arbitrate("I01", state(SignalPhase.EW_GREEN, 25.0, east={"vehicle_count": 2, "queue_length": 2}), NORMAL_KEEP, 40)
    assert w.recovered_at == 40 and w.to_dict()["recovery_s"] == 29


def test_snapshot_and_junction_status():
    m = EmergencyPriorityManager(CFG, SIGNAL)
    m.update(0, [obs(speed=10.0, upcoming=(("A", N, 100.0), ("C", N, 400.0)))])
    m.arbitrate("A", state(SignalPhase.NS_GREEN), NORMAL_KEEP, 0)
    status = m.junction_status("A")
    assert status["state"] == "ACTIVE" and status["icon"] == "🚑" and status["movement"] == "north"
    assert m.junction_status("C")["state"] == "PREPARING" and m.junction_status("B") is None
    snap = m.snapshot(0)
    assert snap["active"] == 1 and snap["vehicles"][0]["corridor"]["route"] == ["A", "C"]
    assert snap["events"][0]["kind"] == "active"           # newest first


# ------------------------------------------------------------------ safety
def _drive(layer: SafetyLayer, decisions, start=0.0):
    phases, t = [layer.phase], start
    for d in decisions:
        t += 1.0
        u = layer.update(t, d)
        if u.changed:
            phases.append(u.phase)
    return phases, t


def test_emergency_switch_cannot_skip_yellow_or_all_red_nor_min_green():
    layer = SafetyLayer(SIGNAL)
    switch = ControlDecision.switch(rule="emergency_priority", action="switch_for_emergency")
    phases, _ = _drive(layer, [switch] * 20)
    # Requested from t=1, but min green (10 s) is kept, then YELLOW (3 s) and ALL_RED (1 s).
    assert phases[:4] == [SignalPhase.NS_GREEN, SignalPhase.NS_YELLOW, SignalPhase.ALL_RED, SignalPhase.EW_GREEN]
    validate_sequence(phases)
    layer2 = SafetyLayer(SIGNAL)
    for t in range(1, 10):
        assert not layer2.update(float(t), switch).changed      # still within minimum green


def test_emergency_hold_extends_max_green_only_up_to_the_cap():
    hold = ControlDecision.keep(rule="emergency_priority", emergency_hold=True)
    layer = SafetyLayer(SIGNAL)
    changes = [(t, layer.update(float(t), hold)) for t in range(1, 120)]
    first, update = next((t, u) for t, u in changes if u.changed)
    assert first == SIGNAL.priority_max_green and update.phase is SignalPhase.NS_YELLOW
    assert update.trigger == "max_green"
    plain = SafetyLayer(SIGNAL)
    first_plain = next(t for t in range(1, 120) if plain.update(float(t), ControlDecision.keep()).changed)
    assert first_plain == SIGNAL.max_green


def test_no_conflicting_greens_under_alternating_emergency_requests():
    layer = SafetyLayer(replace(SIGNAL))
    decisions = [ControlDecision.switch(rule="emergency_priority") if i % 3 else
                 ControlDecision.keep(rule="emergency_priority", emergency_hold=True) for i in range(400)]
    phases, _ = _drive(layer, decisions)
    validate_sequence(phases)                                  # legal order, never GREEN -> GREEN
    for a, b in zip(phases, phases[1:]):
        assert not (a.is_green and b.is_green)


# ------------------------------------------------------------------ SUMO source geometry (no SUMO needed)
class _FakeLane:
    def getLength(self, lane_id):
        return 300.0


class _FakeConn:
    lane = _FakeLane()


class _FakeClient:
    connection = _FakeConn()


def test_route_to_upcoming_junctions_and_distances():
    from src.config import load_config
    from src.simulation.emergency_source import SumoEmergencySource, emergency_type_of

    net = load_config(env={}).with_network("grid").net
    src = SumoEmergencySource(_FakeClient(), net, CFG)
    route = ("wA_A", "A_B", "B_D", "D_sD")
    # 100 m into the entry edge: A is 200 m ahead, B 500 m, D 800 m (D is reached from the north).
    ahead = src.upcoming(route, 0, "wA_A", 100.0)
    assert [(u.junction_id, u.direction, u.distance_m) for u in ahead] == [
        ("A", Direction.WEST, 200.0), ("B", Direction.WEST, 500.0), ("D", N, 800.0)]
    # Inside junction A (internal edge, route index still on wA_A): A is no longer ahead.
    assert [u.junction_id for u in src.upcoming(route, 0, ":A_5_0", 0.0)] == ["B", "D"]
    assert [u.junction_id for u in src.upcoming(route, 3, "D_sD", 10.0)] == []
    prefixes = CFG.vtype_prefixes
    assert emergency_type_of("ambulance", prefixes) == "ambulance"
    assert emergency_type_of("fire_truck_heavy", prefixes) == "fire_truck"
    assert emergency_type_of("car", prefixes) is None and emergency_type_of("policeman", prefixes) is None
