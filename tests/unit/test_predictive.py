from datetime import datetime

import pytest

from src.config import PredictiveControllerConfig
from src.control.adaptive import AdaptiveController
from src.control.base import Action
from src.control.predictive import PredictiveController
from src.evaluation.metrics import TripRecord, window_metrics
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction, SignalPhase as P
from tests.conftest import make_state


def prediction(rates_per_min: dict[str, float], horizon: int = 5, warmup: bool = False) -> TrafficPrediction:
    values = {horizon: {Direction(d): {"arrivals": rates_per_min.get(d, 0.0) * horizon, "vehicle_count": 0.0,
                                       "queue": 0.0} for d in ("north", "south", "east", "west")}}
    return TrafficPrediction(datetime(2026, 3, 2, 7, 30), values, "test_v1", warmup)


def controllers(adaptive_cfg, signal_cfg, weight=0.5, use_warmup=True):
    pred_cfg = PredictiveControllerConfig(prediction_weight=weight, horizon_min=5, use_warmup=use_warmup)
    return AdaptiveController(adaptive_cfg, signal_cfg), PredictiveController(adaptive_cfg, pred_cfg, signal_cfg)


STATES = [
    make_state(P.NS_GREEN, 15, north={"vehicle_count": 3, "queue_length": 1, "density": 0.04},
               east={"vehicle_count": 25, "queue_length": 20, "density": 0.3, "waiting_time": 30}),
    make_state(P.NS_GREEN, 20, north={"vehicle_count": 20, "queue_length": 15, "density": 0.3, "waiting_time": 20},
               east={"vehicle_count": 4, "queue_length": 3, "density": 0.05, "waiting_time": 10}),
    make_state(P.EW_GREEN, 12, west={"vehicle_count": 1, "queue_length": 1, "density": 0.01}),
    make_state(P.NS_GREEN, 5, east={"vehicle_count": 30, "queue_length": 30, "density": 0.5}),
]


@pytest.mark.parametrize("state", STATES)
def test_weight_zero_equals_adaptive(state, adaptive_cfg, signal_cfg):
    adaptive, predictive = controllers(adaptive_cfg, signal_cfg, weight=0.0)
    p = prediction({"north": 20, "east": 3})
    assert predictive.decide(state, p).action is adaptive.decide(state, p).action


@pytest.mark.parametrize("state", STATES)
def test_without_prediction_equals_adaptive(state, adaptive_cfg, signal_cfg):
    adaptive, predictive = controllers(adaptive_cfg, signal_cfg)
    assert predictive.decide(state, None) == adaptive.decide(state, None)


def test_predicted_surge_on_waiting_side_switches_earlier(adaptive_cfg, signal_cfg):
    adaptive, predictive = controllers(adaptive_cfg, signal_cfg, weight=1.0)
    # Served side NS has a small queue, EW slightly smaller now - adaptive keeps NS green ...
    state = make_state(P.NS_GREEN, 15, north={"vehicle_count": 6, "queue_length": 5},
                       east={"vehicle_count": 4, "queue_length": 4})
    assert adaptive.decide(state).action is Action.KEEP
    # ... but a surge is forecast on east: predictive hands over now.
    d = predictive.decide(state, prediction({"east": 12, "north": 1}))
    assert d.action is Action.SWITCH
    assert d.reason["waiting_predicted_arrivals_per_min"] == 12
    assert d.reason["served_predicted_arrivals_per_min"] == 1


def test_predicted_demand_on_served_side_holds_green(adaptive_cfg, signal_cfg):
    adaptive, predictive = controllers(adaptive_cfg, signal_cfg, weight=1.0)
    state = make_state(P.NS_GREEN, 15, north={"vehicle_count": 2, "queue_length": 2},
                       east={"vehicle_count": 4, "queue_length": 4})
    assert adaptive.decide(state).action is Action.SWITCH
    assert predictive.decide(state, prediction({"north": 10})).action is Action.KEEP


def test_min_green_and_fairness_still_apply(adaptive_cfg, signal_cfg):
    _, predictive = controllers(adaptive_cfg, signal_cfg, weight=10.0)
    early = make_state(P.NS_GREEN, 5, east={"vehicle_count": 4, "queue_length": 4})
    assert predictive.decide(early, prediction({"east": 50})).action is Action.KEEP
    starving = make_state(P.NS_GREEN, 30, north={"vehicle_count": 30, "queue_length": 30},
                          west={"vehicle_count": 1, "queue_length": 1, "time_since_green": 95})
    d = predictive.decide(starving, prediction({"north": 50}))
    assert d.action is Action.SWITCH and d.reason["rule"] == "fairness_max_red_wait"


def test_warmup_predictions_can_be_ignored(adaptive_cfg, signal_cfg):
    adaptive, predictive = controllers(adaptive_cfg, signal_cfg, weight=1.0, use_warmup=False)
    state = make_state(P.NS_GREEN, 15, north={"vehicle_count": 2, "queue_length": 2},
                       east={"vehicle_count": 4, "queue_length": 4})
    assert predictive.decide(state, prediction({"north": 10}, warmup=True)) == adaptive.decide(state)


def test_missing_horizon_is_an_error(adaptive_cfg, signal_cfg):
    _, predictive = controllers(adaptive_cfg, signal_cfg)
    with pytest.raises(ValueError):
        predictive.decide(STATES[0], prediction({"north": 1}, horizon=15))


def test_window_metrics_select_by_departure():
    trips = [TripRecord("a", "N_in", 50, 10, 1, 5, depart=100), TripRecord("b", "N_in", 70, 30, 2, 9, depart=500),
             TripRecord("c", "N_in", 60, 0, 0, 0, depart=150, vaporized="traci")]
    rows = [{"sim_minute": 1, "max_queue": 3, "queue_length": 1.0}, {"sim_minute": 1, "max_queue": 1, "queue_length": 2.0},
            {"sim_minute": 9, "max_queue": 9, "queue_length": 5.0}]
    m = window_metrics(trips, rows, 0, 300)
    assert m["trips"] == 1 and m["avg_waiting_time"] == 10 and m["max_queue"] == 3
    assert m["avg_queue"] == pytest.approx(3.0)  # 1 + 2 halted vehicles at the intersection in minute 1
