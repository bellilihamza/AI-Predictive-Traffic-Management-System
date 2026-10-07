import pytest

from src.config import load_config
from src.control.base import Action
from src.control.fixed import FixedTimeController
from src.control.webster import average_window_demand, critical_lane_flows, webster_plan
from src.simulation.scenario_runner import build_controller
from src.errors import ConfigurationError
from src.traffic.state import PhaseGroup as G, SignalPhase as P
from tests.conftest import make_state


def test_critical_lane_flows_uses_busier_approach():
    flows = critical_lane_flows({"north": 800, "south": 150, "east": 600, "west": 400}, lanes_per_approach=2)
    assert flows == {G.NS: 400, G.EW: 300}


def test_webster_textbook_formula():
    # y_NS = 0.3, y_EW = 0.2, Y = 0.5, L = 8 -> C0 = (1.5*8 + 5) / 0.5 = 34 -> clamped to min cycle 40
    plan = webster_plan({G.NS: 540, G.EW: 360}, lost_time_per_phase=4, min_cycle=40)
    assert plan.flow_ratios[G.NS] == pytest.approx(0.3)
    assert plan.greens[G.NS] == pytest.approx(32 * 0.6, abs=0.05)
    assert plan.greens[G.EW] == pytest.approx(32 * 0.4, abs=0.05)
    assert not plan.oversaturated


def test_webster_unclamped_cycle():
    # Y = 0.7 -> C0 = 17 / 0.3 = 56.7, effective green 48.7 split 4:3
    plan = webster_plan({G.NS: 720, G.EW: 540}, lost_time_per_phase=4, min_cycle=40, max_green=60)
    assert plan.greens[G.NS] == pytest.approx(48.67 * 4 / 7, abs=0.1)
    assert plan.cycle == pytest.approx(56.7, abs=0.2)


def test_webster_oversaturated_uses_max_cycle_and_clamps():
    plan = webster_plan({G.NS: 1500, G.EW: 300}, lost_time_per_phase=4, max_cycle=120, max_green=60)
    assert plan.oversaturated
    assert plan.greens[G.NS] == 60  # clamped to max green
    assert plan.greens[G.EW] >= 10


def test_webster_zero_demand_splits_evenly():
    plan = webster_plan({G.NS: 0, G.EW: 0}, lost_time_per_phase=4, min_cycle=40)
    assert plan.greens[G.NS] == plan.greens[G.EW] == 16


def test_average_window_demand_is_time_weighted():
    windows = [{"begin": 0, "end": 1200, "north": 200}, {"begin": 1200, "end": 3600, "north": 500}]
    assert average_window_demand(windows)["north"] == pytest.approx(400)
    assert average_window_demand(windows, 0, 1200)["north"] == pytest.approx(200)


def test_fixed_schedule_switches_plan_by_time(fixed_cfg, signal_cfg):
    c = FixedTimeController(fixed_cfg, signal_cfg, schedule=[(0, {G.NS: 20, G.EW: 20}), (3600, {G.NS: 40, G.EW: 15})])
    morning = make_state(P.NS_GREEN, 25)
    assert c.decide(morning).action is Action.SWITCH
    later = make_state(P.NS_GREEN, 25)
    object.__setattr__(later, "sim_time", 4000.0)
    assert c.decide(later).action is Action.KEEP
    assert c.plan_at(4000) == {G.NS: 40, G.EW: 15}


def test_build_fixed_tuned_requires_demand():
    cfg = load_config(env={})
    with pytest.raises(ConfigurationError):
        build_controller("fixed_tuned", cfg)
    c = build_controller("fixed_tuned", cfg, [(0.0, {"north": 800, "south": 150, "east": 600, "west": 400})])
    assert c.name == "fixed_tuned"
    assert c.green_times[G.NS] > c.green_times[G.EW]
