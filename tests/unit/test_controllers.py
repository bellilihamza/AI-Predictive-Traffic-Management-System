from src.config import FixedControllerConfig
from src.control.adaptive import AdaptiveController
from src.control.base import Action, clamp_green
from src.control.fixed import FixedTimeController
from src.traffic.state import SignalPhase as P
from tests.conftest import make_state


def test_clamp_green(signal_cfg):
    assert clamp_green(5, signal_cfg.min_green, signal_cfg.max_green) == 10
    assert clamp_green(90, signal_cfg.min_green, signal_cfg.max_green) == 60
    assert clamp_green(30, signal_cfg.min_green, signal_cfg.max_green) == 30


def test_fixed_switches_after_configured_green(fixed_cfg, signal_cfg):
    c = FixedTimeController(fixed_cfg, signal_cfg)
    assert c.decide(make_state(P.NS_GREEN, 29)).action is Action.KEEP
    assert c.decide(make_state(P.NS_GREEN, 30)).action is Action.SWITCH


def test_fixed_ignores_traffic(fixed_cfg, signal_cfg):
    c = FixedTimeController(fixed_cfg, signal_cfg)
    heavy = make_state(P.NS_GREEN, 5, east={"vehicle_count": 50, "queue_length": 50, "density": 0.9})
    assert c.decide(heavy).action is Action.KEEP


def test_fixed_green_times_are_clamped(signal_cfg):
    c = FixedTimeController(FixedControllerConfig(ns_green=200, ew_green=1), signal_cfg)
    assert c.decide(make_state(P.NS_GREEN, 60)).action is Action.SWITCH
    assert c.decide(make_state(P.EW_GREEN, 9)).action is Action.KEEP
    assert c.decide(make_state(P.EW_GREEN, 10)).action is Action.SWITCH


def test_controllers_keep_during_transitions(fixed_cfg, adaptive_cfg, signal_cfg):
    for c in (FixedTimeController(fixed_cfg, signal_cfg), AdaptiveController(adaptive_cfg, signal_cfg)):
        for phase in (P.NS_YELLOW, P.ALL_RED, P.EW_YELLOW):
            assert c.decide(make_state(phase, 100)).action is Action.KEEP


def test_adaptive_respects_min_green(adaptive_cfg, signal_cfg):
    c = AdaptiveController(adaptive_cfg, signal_cfg)
    state = make_state(P.NS_GREEN, 5, east={"vehicle_count": 30, "queue_length": 30, "density": 0.5})
    d = c.decide(state)
    assert d.action is Action.KEEP and d.reason["rule"] == "min_green"


def test_adaptive_extends_green_for_busier_served_group(adaptive_cfg, signal_cfg):
    c = AdaptiveController(adaptive_cfg, signal_cfg)
    state = make_state(P.NS_GREEN, 20,
                       north={"vehicle_count": 20, "queue_length": 15, "density": 0.3, "waiting_time": 20},
                       east={"vehicle_count": 4, "queue_length": 3, "density": 0.05, "waiting_time": 10})
    assert c.decide(state).action is Action.KEEP


def test_adaptive_switches_when_waiting_pressure_dominates(adaptive_cfg, signal_cfg):
    c = AdaptiveController(adaptive_cfg, signal_cfg)
    state = make_state(P.NS_GREEN, 15,
                       north={"vehicle_count": 3, "queue_length": 1, "density": 0.04},
                       east={"vehicle_count": 25, "queue_length": 20, "density": 0.3, "waiting_time": 30})
    d = c.decide(state)
    assert d.action is Action.SWITCH and d.reason["rule"] == "pressure"
    assert d.reason["waiting_queue"] == 20


def test_adaptive_hysteresis_prevents_switch_on_small_difference(adaptive_cfg, signal_cfg):
    c = AdaptiveController(adaptive_cfg, signal_cfg)
    state = make_state(P.NS_GREEN, 15,
                       north={"vehicle_count": 10, "queue_length": 10},
                       east={"vehicle_count": 12, "queue_length": 12})
    assert c.decide(state).action is Action.KEEP  # 12 < 10 * 1.3


def test_adaptive_gaps_out_when_served_side_empty(adaptive_cfg, signal_cfg):
    c = AdaptiveController(adaptive_cfg, signal_cfg)
    state = make_state(P.NS_GREEN, 12, west={"vehicle_count": 1, "queue_length": 1, "density": 0.01})
    assert c.decide(state).action is Action.SWITCH


def test_adaptive_stays_when_no_competing_demand(adaptive_cfg, signal_cfg):
    c = AdaptiveController(adaptive_cfg, signal_cfg)
    state = make_state(P.NS_GREEN, 40, north={"vehicle_count": 2})
    d = c.decide(state)
    assert d.action is Action.KEEP and d.reason["rule"] == "no_competing_demand"


def test_adaptive_fairness_overrides_pressure(adaptive_cfg, signal_cfg):
    c = AdaptiveController(adaptive_cfg, signal_cfg)
    state = make_state(P.NS_GREEN, 30,
                       north={"vehicle_count": 60, "queue_length": 50, "density": 0.8, "waiting_time": 40},
                       west={"vehicle_count": 1, "queue_length": 1, "density": 0.01, "time_since_green": 95})
    d = c.decide(state)
    assert d.action is Action.SWITCH and d.reason["rule"] == "fairness_max_red_wait"


def test_adaptive_pressure_formula(adaptive_cfg, signal_cfg):
    c = AdaptiveController(adaptive_cfg, signal_cfg)
    state = make_state(P.NS_GREEN, 0,
                       north={"vehicle_count": 10, "queue_length": 4, "density": 0.2, "waiting_time": 10},
                       south={"vehicle_count": 2, "queue_length": 2, "density": 0.1, "waiting_time": 0})
    from src.traffic.state import PhaseGroup
    # (4 + 0.1*10 + 5*0.2) + (2 + 0 + 5*0.1) = 6 + 2.5
    assert c.pressure(state.intersection(), PhaseGroup.NS) == 8.5
