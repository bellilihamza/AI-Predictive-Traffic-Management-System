import pytest

from src.errors import InvalidTrafficStateError
from src.traffic.state import Direction, DirectionState, IntersectionState, PhaseGroup, SignalPhase, TrafficState
from tests.conftest import make_state


def test_direction_state_defaults_are_valid():
    ds = DirectionState()
    assert ds.vehicle_count == 0 and ds.density == 0.0


@pytest.mark.parametrize("field,value", [
    ("vehicle_count", -1),
    ("queue_length", 1.5),
    ("density", 1.2),
    ("density", -0.1),
    ("average_speed", float("nan")),
    ("waiting_time", -3.0),
    ("vehicle_count", True),
])
def test_direction_state_rejects_invalid_values(field, value):
    with pytest.raises(InvalidTrafficStateError):
        DirectionState(**{field: value})


def test_queue_cannot_exceed_vehicle_count():
    with pytest.raises(InvalidTrafficStateError):
        DirectionState(vehicle_count=2, queue_length=3)


def test_intersection_requires_all_directions():
    with pytest.raises(InvalidTrafficStateError):
        IntersectionState("I01", {Direction.NORTH: DirectionState()}, SignalPhase.NS_GREEN)


def test_traffic_state_rejects_unknown_source():
    state = make_state()
    with pytest.raises(InvalidTrafficStateError):
        TrafficState("t", 0.0, state.intersections, source="LIDAR")


def test_to_dict_matches_spec_shape():
    state = make_state(north={"vehicle_count": 25, "queue_length": 18, "density": 0.72,
                              "average_speed": 18.5, "waiting_time": 42.0})
    d = state.to_dict()
    north = d["intersections"]["I01"]["north"]
    assert north["vehicle_count"] == 25
    assert north["queue_length"] == 18
    assert north["density"] == 0.72
    assert north["average_speed"] == 18.5
    assert north["waiting_time"] == 42.0
    assert d["source"] == "SUMO"
    assert set(d["intersections"]["I01"]) >= {"north", "south", "east", "west", "signal_phase"}


def test_intersection_lookup_by_string():
    state = make_state(east={"vehicle_count": 4})
    assert state.intersection()["east"].vehicle_count == 4


def test_phase_helpers():
    assert SignalPhase.NS_GREEN.group is PhaseGroup.NS
    assert SignalPhase.EW_YELLOW.group is PhaseGroup.EW
    assert SignalPhase.ALL_RED.group is None
    assert PhaseGroup.NS.other is PhaseGroup.EW
    assert PhaseGroup.EW.green is SignalPhase.EW_GREEN
    assert PhaseGroup.NS.directions == (Direction.NORTH, Direction.SOUTH)
