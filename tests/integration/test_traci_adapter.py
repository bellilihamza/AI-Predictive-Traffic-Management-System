"""Python -> TraCI -> SUMO integration tests (skipped when SUMO is not installed)."""

import pytest

from src.config import PROJECT_ROOT, load_config
from src.errors import SumoConnectionError
from src.simulation.sumo_client import SumoClient
from src.simulation.traci_adapter import TraciAdapter
from src.traffic.state import Direction, SignalPhase, TrafficState

pytestmark = pytest.mark.sumo

SUMOCFG = PROJECT_ROOT / "sumo" / "configurations" / "morning_peak.sumocfg"


@pytest.fixture
def adapter():
    cfg = load_config(env={})
    client = SumoClient(["-c", str(SUMOCFG), "--seed", "7", "--no-step-log", "true", "--no-warnings", "true"])
    client.start()
    a = TraciAdapter(client, cfg.intersection)
    a.initialise()
    yield a
    client.close()


def test_adapter_produces_valid_traffic_state(adapter):
    for _ in range(120):
        adapter.client.step()
    state = adapter.get_traffic_state()
    assert isinstance(state, TrafficState)
    assert state.source == "SUMO"
    assert state.sim_time == 120
    inter = state.intersection()
    assert set(inter.directions) == set(Direction)
    assert sum(d.vehicle_count for d in inter.directions.values()) > 0
    for d in inter.directions.values():
        assert 0.0 <= d.density <= 1.0
        assert d.queue_length <= d.vehicle_count


def test_apply_signal_changes_sumo_state(adapter):
    adapter.client.step()
    for phase in (SignalPhase.NS_YELLOW, SignalPhase.ALL_RED, SignalPhase.EW_GREEN):
        adapter.apply_signal(phase)
        adapter.client.step()
        assert adapter.current_phase() is phase
        assert adapter.conn.trafficlight.getRedYellowGreenState("C") == adapter.phase_state_string(phase)


def test_phase_strings_cover_all_directions(adapter):
    ns = adapter.phase_state_string(SignalPhase.NS_GREEN)
    ew = adapter.phase_state_string(SignalPhase.EW_GREEN)
    assert len(ns) == len(ew) == 16
    # Every link is green in exactly one of the two green phases.
    for a, b in zip(ns, ew):
        assert (a in "Gg") != (b in "Gg")


def test_throughput_counts_departures(adapter):
    adapter.apply_signal(SignalPhase.NS_GREEN)
    total = 0
    for _ in range(300):
        adapter.client.step()
        state = adapter.get_traffic_state()
        total += sum(d.throughput for d in state.intersection().directions.values())
    assert total > 0


def test_closed_client_raises():
    client = SumoClient(["-c", str(SUMOCFG)])
    with pytest.raises(SumoConnectionError):
        client.step()
