from datetime import datetime

import numpy as np
import pytest

from src.control.rl.observation import (
    DecisionSchedule,
    build_observation,
    compute_reward,
    observation_names,
    observation_size,
)
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction, SignalPhase as P
from tests.conftest import make_state

WEIGHTS = {"queue": 1.0, "wait": 0.5, "throughput": 0.5, "starvation": 1.0, "switch": 0.05}


def _prediction(rate: float = 6.0) -> TrafficPrediction:
    return TrafficPrediction(datetime(2026, 3, 2, 7), {5: {d: {"arrivals": rate * 5, "vehicle_count": 0.0, "queue": 0.0}
                                                           for d in Direction}}, "m_v1")


def test_observation_shape_bounds_and_names():
    state = make_state(P.EW_GREEN, 30, north={"vehicle_count": 200, "queue_length": 100, "waiting_time": 500,
                                               "time_since_green": 400, "density": 1.0})
    for use_prediction in (False, True):
        obs = build_observation(state, _prediction(), 60, use_prediction)
        assert obs.shape == (observation_size(use_prediction),) == (len(observation_names(use_prediction)),)
        assert obs.dtype == np.float32 and obs.min() >= 0 and obs.max() <= 1
    names = observation_names(False)
    obs = build_observation(state, None, 60, False)
    assert obs[names.index("north_queue")] == 1.0          # clipped
    assert obs[names.index("ew_green")] == 1.0 and obs[names.index("ns_green")] == 0.0
    assert obs[names.index("time_in_phase")] == pytest.approx(0.5)


def test_prediction_features():
    names = observation_names(True)
    state = make_state(P.NS_GREEN, 0)
    with_forecast = build_observation(state, _prediction(6.0), 60, True)
    without = build_observation(state, None, 60, True)
    assert with_forecast[names.index("north_predicted_rate")] == pytest.approx(0.2)   # 6 / 30
    assert with_forecast[names.index("forecast_available")] == 1.0
    assert without[names.index("forecast_available")] == 0.0
    assert without[names.index("north_predicted_rate")] == 0.0


def test_reward_terms():
    calm = [make_state(P.NS_GREEN, t) for t in range(5)]
    busy = [make_state(P.NS_GREEN, t, north={"vehicle_count": 20, "queue_length": 20, "waiting_time": 60}) for t in range(5)]
    r_calm, terms = compute_reward(calm, False, WEIGHTS, 90)
    r_busy, busy_terms = compute_reward(busy, False, WEIGHTS, 90)
    assert r_calm == 0 and r_busy < r_calm
    assert busy_terms["queue"] == pytest.approx(-20 / 10)
    assert busy_terms["wait"] == pytest.approx(-0.5 * 15 / 60)
    flowing = [make_state(P.NS_GREEN, t, north={"vehicle_count": 2, "throughput": 1}) for t in range(5)]
    assert compute_reward(flowing, False, WEIGHTS, 90)[1]["throughput"] == pytest.approx(0.5 * 5 / 5)
    assert compute_reward(calm, True, WEIGHTS, 90)[1]["switch"] == pytest.approx(-0.05)
    starving = [make_state(P.NS_GREEN, 0, east={"vehicle_count": 1, "time_since_green": 120})]
    assert compute_reward(starving, False, WEIGHTS, 90)[1]["starvation"] == -1.0
    with pytest.raises(ValueError):
        compute_reward([], False, WEIGHTS, 90)


def _at(phase, t):
    s = make_state(phase, 0)
    object.__setattr__(s, "sim_time", float(t))
    return s


def test_decision_schedule():
    sched = DecisionSchedule(5)
    asked = [t for t in range(0, 20) if sched.should_query(_at(P.NS_GREEN, t))]
    assert asked == [0, 5, 10, 15]
    assert not sched.should_query(_at(P.NS_YELLOW, 20))
    assert not sched.should_query(_at(P.ALL_RED, 23))
    assert sched.should_query(_at(P.EW_GREEN, 24))      # first green second of the new phase
    assert not sched.should_query(_at(P.EW_GREEN, 25))
    with pytest.raises(ValueError):
        DecisionSchedule(0)


def test_rl_controller_only_proposes_on_schedule():
    from src.control.base import Action
    from src.control.rl.agent import RLController

    class FakeController(RLController):
        def _act(self, obs):
            self.calls += 1
            return 1, np.array([0.2, 0.8])

    c = FakeController(None, use_prediction=False, max_green=60, decision_interval=5, model_version="fake_v1")
    c.calls = 0
    decisions = [c.decide(_at(P.NS_GREEN, t)) for t in range(10)]
    assert c.calls == 2
    assert [d.action for d in decisions].count(Action.SWITCH) == 2
    assert decisions[0].reason["p_switch"] == 0.8 and decisions[0].reason["model"] == "fake_v1"
    assert c.decide(_at(P.NS_YELLOW, 10)).action is Action.KEEP
    c.reset()
    assert c.decide(_at(P.NS_GREEN, 11)).action is Action.SWITCH


def _green_at(t, time_in_phase):
    s = make_state(P.NS_GREEN, time_in_phase)
    object.__setattr__(s, "sim_time", float(t))
    return s


def test_schedule_with_min_green_gate_only_asks_when_a_switch_is_possible():
    sched = DecisionSchedule(5, min_green=10)
    asked = [t for t in range(0, 25) if sched.should_query(_green_at(t, t))]
    assert asked == [10, 15, 20]


def test_observation_normalizer_round_trip():
    from src.control.rl.observation import ObservationNormalizer

    n = ObservationNormalizer([0.5, 0.0], [0.25, 1.0], clip=2.0)
    out = n(np.array([1.0, 5.0], dtype=np.float32))
    assert out[0] == pytest.approx(1.0, abs=1e-4) and out[1] == pytest.approx(2.0)   # second value clipped
    again = ObservationNormalizer.from_dict(n.to_dict())
    assert np.allclose(again(np.array([0.5, 0.0], dtype=np.float32)), [0.0, 0.0])


def test_aligned_schedule_asks_on_one_network_clock():
    from src.control.rl.observation import AlignedDecisionSchedule

    sched = AlignedDecisionSchedule(5, min_green=10)
    # green started at t = 3: allowed once 10 s of green have passed, then only on multiples of 5 s
    asked = [t for t in range(3, 30) if sched.should_query(_green_at(t, t - 3))]
    assert asked == [15, 20, 25]
    assert asked == [t for t in range(3, 30) if sched.should_query(_green_at(t, t - 3))]   # stateless
    assert not sched.should_query(_at(P.NS_YELLOW, 30)) and not sched.should_query(_at(P.ALL_RED, 35))


def test_act_flag_observation():
    from src.control.rl.observation import with_act_flag

    obs = build_observation(make_state(P.NS_GREEN, 12), None, 60, False)
    flagged, blocked = with_act_flag(obs, True), with_act_flag(obs, False)
    assert flagged.shape == (observation_size(False) + 1,) and flagged.dtype == np.float32
    assert flagged[-1] == 1.0 and blocked[-1] == 0.0 and np.array_equal(flagged[:-1], obs)


def test_marl_controller_uses_the_network_clock_and_the_flag():
    from src.control.rl.agent import RLController

    class FakeController(RLController):
        def _act(self, obs):
            self.seen.append(obs)
            return 0, np.array([0.9, 0.1])

    c = FakeController(None, use_prediction=False, max_green=60, decision_interval=5, min_green_gate=10,
                       model_version="fake_grid_v1", aligned=True)
    c.seen = []
    asked = [t for t in range(3, 30) if c.decide(_green_at(t, t - 3)).reason.get("rule") == "rl"]
    assert asked == [15, 20, 25]                        # same moments as AlignedDecisionSchedule in training
    assert all(o.shape == (observation_size(False) + 1,) and o[-1] == 1.0 for o in c.seen)
