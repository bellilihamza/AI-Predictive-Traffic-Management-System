import pytest

from src.config import load_config
from src.control.base import Action
from src.control.coordination import (
    CoordinatedFixedController,
    CyclePlan,
    corridor_heading,
    coordinated_plans,
    wave_offsets,
)
from src.traffic.state import PhaseGroup as G, SignalPhase as P
from tests.conftest import make_state

CFG = load_config(env={}).with_network("grid")
NET = CFG.net


def plan(offset=0.0):
    return CyclePlan(cycle=64, greens={G.NS: 30, G.EW: 26}, offset=offset, intergreen=4)


def test_cycle_windows_and_due_group():
    p = plan()
    assert p.window(G.NS) == (0, 30) and p.window(G.EW) == (34, 60)
    assert p.group_due(10) is G.NS and p.group_due(31) is None and p.group_due(40) is G.EW
    assert p.group_due(64 + 10) is G.NS                        # periodic
    assert plan(offset=20).group_due(25) is G.NS               # shifted by the offset


def test_corridor_heading_picks_busiest_internal_flow():
    volumes = {j: {"north": 0.0, "south": 0.0, "east": 0.0, "west": 0.0} for j in NET.ids}
    volumes["C"]["north"] = 500    # A -> C: southbound
    volumes["B"]["west"] = 300     # A -> B: eastbound
    volumes["A"]["north"] = 900    # external arm: ignored
    assert corridor_heading(volumes, NET) == "southbound"


def test_wave_offsets_southbound():
    plans = {j: plan() for j in NET.ids}
    offsets = wave_offsets(NET, "southbound", plans, travel_time=21.6)
    assert offsets["A"] == offsets["B"] == 0
    assert offsets["C"] == pytest.approx(21.6) and offsets["D"] == pytest.approx(21.6)


def test_wave_offsets_eastbound_shift_ew_green():
    plans = {j: plan() for j in NET.ids}
    offsets = wave_offsets(NET, "eastbound", plans, travel_time=20)
    # EW green starts 34 s after the NS-green start; downstream B, D start EW 20 s later than A, C
    ew_start = {j: (offsets[j] + 34) % 64 for j in NET.ids}
    assert ew_start["A"] == pytest.approx(0) and ew_start["B"] == pytest.approx(20)


def test_coordinated_plans_share_one_cycle():
    schedules = {j: [(0.0, {"north": 600, "south": 300, "east": 200, "west": 250})] for j in NET.ids}
    schedules["C"] = [(0.0, {"north": 700, "south": 200, "east": 300, "west": 300})]
    plans = coordinated_plans(NET, schedules, CFG.signal, CFG.controllers.fixed_tuned)
    cycles = {round(p[0][1].cycle, 1) for p in plans.values()}
    assert len(cycles) == 1
    for p in plans.values():
        assert CFG.signal.min_green <= p[0][1].greens[G.NS] <= CFG.signal.max_green


def test_controller_requests_switch_outside_its_window():
    c = CoordinatedFixedController([(0.0, plan())])
    inside = make_state(P.NS_GREEN, 12)
    object.__setattr__(inside, "sim_time", 12.0)
    assert c.decide(inside).action is Action.KEEP
    late = make_state(P.NS_GREEN, 31)
    object.__setattr__(late, "sim_time", 31.0)
    d = c.decide(late)
    assert d.action is Action.SWITCH and d.reason["rule"] == "coordinated_cycle"
    assert c.decide(make_state(P.NS_YELLOW, 1)).action is Action.KEEP
