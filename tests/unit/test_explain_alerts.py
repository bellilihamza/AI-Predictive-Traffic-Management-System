import json
from datetime import datetime

import pytest

from src.control.explain import explain_action, explain_decision
from src.traffic.alerts import congestion_alerts
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction

ADAPTIVE_REASON = {"rule": "pressure", "served": "NS", "served_pressure": 4.2, "waiting_pressure": 9.7,
                   "served_queue": 2, "waiting_queue": 8, "waiting_max_wait": 31.0, "waiting_red_time": 40.0,
                   "time_in_phase": 22.0}


@pytest.mark.parametrize("reason,expected", [
    ({"rule": "min_green", "served": "EW"}, "minimum green"),
    ({"rule": "no_competing_demand", "served": "NS"}, "no vehicles waiting"),
    ({"rule": "fairness_max_red_wait", "served": "NS"}, "waited too long"),
    (ADAPTIVE_REASON, "waiting pressure 9.7 outweighs served pressure 4.2"),
    ({**ADAPTIVE_REASON, "waiting_pressure": 3.0}, "Holding NORTH/SOUTH green"),
    ({"rule": "fixed_cycle", "remaining": 12.0}, "another 12 s"),
    ({"rule": "rl", "rl_action": "SWITCH", "p_switch": 0.81, "p_keep": 0.19, "model": "ppo_v2"}, "learned policy"),
    ({"rule": "transition_in_progress"}, "changing"),
])
def test_explain_decision_rules(reason, expected):
    e = explain_decision(reason, "NS_GREEN")
    assert expected in e.headline
    assert e.rule == reason["rule"]


def test_explain_decision_facts_include_queues_waits_and_forecast():
    reason = {**ADAPTIVE_REASON, "served_predicted_arrivals_per_min": 3.5, "waiting_predicted_arrivals_per_min": 9.0,
              "served_prediction_horizon_min": 5, "served_prediction_warmup": False}
    facts = " | ".join(explain_decision(reason).facts)
    assert "8 veh" in facts and "31 s" in facts and "9 veh/min on red side" in facts


def test_explain_action_for_each_signal_change():
    ended = explain_action({"phase": "NS_YELLOW", "previous_phase": "NS_GREEN", "previous_duration": 22.0,
                            "action": "controller", "reason": json.dumps(ADAPTIVE_REASON)})
    assert ended.headline.startswith("NORTH/SOUTH green ended after 22 s") and ended.rule == "pressure"
    maxed = explain_action({"phase": "EW_YELLOW", "previous_phase": "EW_GREEN", "previous_duration": 60.0,
                            "action": "max_green", "reason": "{}"})
    assert "maximum green" in maxed.headline
    assert explain_action({"phase": "ALL_RED", "previous_phase": "NS_YELLOW"}).rule == "all_red"
    assert "EAST/WEST green started" in explain_action({"phase": "EW_GREEN", "previous_phase": "ALL_RED"}).headline


def _prediction(rates: dict[str, float], horizon: int = 5) -> TrafficPrediction:
    values = {horizon: {d: {"arrivals": rates.get(d.value, 0.0) * horizon, "vehicle_count": 10.0, "queue": 4.0}
                        for d in Direction}}
    return TrafficPrediction(datetime(2026, 3, 30, 7, 30), values, "random_forest_v1")


def test_alerts_thresholds_and_no_confidence():
    alerts = congestion_alerts(_prediction({"north": 20, "east": 13, "south": 5}))
    assert [(a.direction, a.risk) for a in alerts] == [("north", "high"), ("east", "medium")]
    a = alerts[0]
    assert a.expected_time == datetime(2026, 3, 30, 7, 35)
    assert "not available" in a.confidence
    d = a.to_dict()
    assert d["message"].startswith("Predicted high congestion on NORTH within 5 min") and "confidence" in d


def test_alerts_keep_most_severe_horizon_per_direction():
    values = {
        5: {d: {"arrivals": 13 * 5 if d is Direction.NORTH else 0.0, "vehicle_count": 0.0, "queue": 0.0} for d in Direction},
        15: {d: {"arrivals": 19 * 15 if d is Direction.NORTH else 0.0, "vehicle_count": 0.0, "queue": 0.0} for d in Direction},
    }
    alerts = congestion_alerts(TrafficPrediction(datetime(2026, 3, 30, 7), values, "m"))
    assert len(alerts) == 1 and alerts[0].risk == "high" and alerts[0].horizon_min == 15


def test_no_prediction_no_alerts_and_threshold_validation():
    assert congestion_alerts(None) == []
    with pytest.raises(ValueError):
        congestion_alerts(_prediction({"north": 20}), {"medium": 20, "high": 10})
