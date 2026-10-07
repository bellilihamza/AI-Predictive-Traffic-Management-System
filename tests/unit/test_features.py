import pytest

from src.traffic import features


def test_lane_capacity():
    assert features.lane_capacity(300, 7.5) == pytest.approx(40)


def test_approach_capacity_sums_lanes():
    assert features.approach_capacity([300, 300], 7.5) == pytest.approx(80)


@pytest.mark.parametrize("count,capacity,expected", [(0, 80, 0.0), (40, 80, 0.5), (80, 80, 1.0), (120, 80, 1.0)])
def test_density_normalised_and_clamped(count, capacity, expected):
    assert features.density(count, capacity) == pytest.approx(expected)


def test_density_rejects_zero_capacity():
    with pytest.raises(ValueError):
        features.density(3, 0)


def test_count_stopped_and_mean():
    assert features.count_stopped([0.0, 0.05, 5.0, 13.0], threshold_ms=0.1) == 2
    assert features.mean_or_zero([]) == 0.0
    assert features.mean_or_zero([2.0, 4.0]) == 3.0
    assert features.ms_to_kmh(10) == pytest.approx(36)


def test_departed_vehicles_counts_ids_that_left():
    assert features.departed_vehicles({"a", "b", "c"}, {"b", "d"}) == 2


def test_arrived_vehicles_counts_new_ids():
    assert features.arrived_vehicles({"a", "b"}, {"b", "c", "d"}) == 2
