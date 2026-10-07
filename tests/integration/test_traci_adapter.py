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


def test_throughput_and_arrivals_balance(adapter):
    adapter.apply_signal(SignalPhase.NS_GREEN)
    departed = arrived = 0
    for _ in range(300):
        adapter.client.step()
        inter = adapter.get_traffic_state().intersection()
        departed += sum(d.throughput for d in inter.directions.values())
        arrived += sum(d.arrivals for d in inter.directions.values())
    on_approaches = sum(d.vehicle_count for d in inter.directions.values())
    assert departed > 0
    # Every vehicle that arrived either left again or is still on an approach.
    assert arrived == departed + on_approaches


def _state_after(backend: str, steps: int = 200) -> dict:
    cfg = load_config(env={})
    with SumoClient(["-c", str(SUMOCFG), "--seed", "3", "--no-step-log", "true", "--no-warnings", "true"],
                    backend=backend) as client:
        a = TraciAdapter(client, cfg.intersection)
        a.initialise()
        for _ in range(steps):
            client.step()
        return a.get_traffic_state().to_dict()


def test_traci_and_libsumo_backends_agree():
    from src.simulation.sumo_client import libsumo_available

    if not libsumo_available():
        pytest.skip("libsumo not installed")
    assert _state_after("traci") == _state_after("libsumo")


def test_gui_requires_traci_backend():
    from src.simulation.sumo_client import resolve_backend

    assert resolve_backend("auto", gui=True) == "traci"
    with pytest.raises(SumoConnectionError):
        resolve_backend("libsumo", gui=True)
    with pytest.raises(SumoConnectionError):
        resolve_backend("carrier-pigeon", gui=False)


def test_grid_network_has_four_controllable_junctions():
    """Every grid junction maps all its links to a configured approach, in one SUMO run."""
    cfg = load_config(env={}).with_network("grid")
    net = cfg.net
    cmd = ["-n", str(net.net_file), "-a", str(net.signal_program), "--no-step-log", "true", "--no-warnings", "true",
           "--end", "100"]
    with SumoClient(cmd) as client:
        adapters = []
        for inter in net.intersections:
            a = TraciAdapter(client, inter)
            a.initialise()
            adapters.append(a)
        for a, phase in zip(adapters, (SignalPhase.NS_GREEN, SignalPhase.EW_GREEN, SignalPhase.NS_GREEN, SignalPhase.EW_GREEN)):
            a.apply_signal(phase)
        client.step()
        for a, phase in zip(adapters, (SignalPhase.NS_GREEN, SignalPhase.EW_GREEN, SignalPhase.NS_GREEN, SignalPhase.EW_GREEN)):
            assert a.current_phase() is phase
            assert set(a.get_traffic_state().intersection(a.cfg.id).directions) == set(Direction)
