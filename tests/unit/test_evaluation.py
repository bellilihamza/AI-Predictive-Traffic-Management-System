import math

import pandas as pd
import pytest

from src.evaluation.metrics import jain_fairness, parse_tripinfo, trip_metrics
from src.evaluation.reports import relative_change, results_frame, summary_table, to_markdown
from src.traffic.metrics import StepMetricsCollector
from src.traffic.state import SignalPhase
from tests.conftest import make_state

APPROACHES = {"north": "N_in", "south": "S_in", "east": "E_in", "west": "W_in"}

TRIPINFO = """<?xml version="1.0"?>
<tripinfos>
  <tripinfo id="a" depart="0" departLane="N_in_0" arrival="60" duration="60" waitingTime="10" waitingCount="1" timeLoss="20">
    <emissions CO2_abs="100000" fuel_abs="30000"/>
  </tripinfo>
  <tripinfo id="b" depart="5" departLane="E_in_1" arrival="3700" duration="40" waitingTime="0" waitingCount="0" timeLoss="5">
    <emissions CO2_abs="80000" fuel_abs="20000"/>
  </tripinfo>
  <tripinfo id="c" depart="9" departLane="N_in_1" arrival="70" duration="50" waitingTime="20" waitingCount="2" timeLoss="15"/>
  <tripinfo id="d" depart="3601" departLane="W_in_0" arrival="3601" duration="0" waitingTime="0" waitingCount="0" timeLoss="0" vaporized="traci"/>
</tripinfos>
"""


def test_jain_fairness():
    assert jain_fairness([5, 5, 5, 5]) == pytest.approx(1.0)
    assert jain_fairness([10, 0, 0, 0]) == pytest.approx(0.25)
    assert jain_fairness([0, 0]) == 1.0
    with pytest.raises(ValueError):
        jain_fairness([])


def test_parse_tripinfo_and_metrics(tmp_path):
    path = tmp_path / "tripinfo.xml"
    path.write_text(TRIPINFO)
    trips = parse_tripinfo(path)
    assert [t.depart_edge for t in trips] == ["N_in", "E_in", "N_in", "W_in"]
    m = trip_metrics(trips, APPROACHES, duration_s=3600)
    assert m["completed_trips"] == 3
    assert m["removed_trips"] == 1  # vaporized vehicles are excluded from all averages
    assert m["avg_wait_west"] == 0
    assert m["throughput_per_hour"] == 2  # trip b finished after the demand period
    assert m["avg_waiting_time"] == pytest.approx(10)
    assert m["max_waiting_time"] == 20 and m["p95_waiting_time"] == pytest.approx(19)   # waits 0, 10, 20
    assert m["avg_travel_time"] == pytest.approx(50)
    assert m["avg_stops"] == pytest.approx(1)
    assert m["avg_co2_g"] == pytest.approx(90)
    assert m["avg_wait_north"] == pytest.approx(15)
    assert m["avg_wait_east"] == 0
    assert m["worst_direction_avg_wait"] == pytest.approx(15)


def test_parse_tripinfo_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        parse_tripinfo(tmp_path / "nope.xml")


def test_step_collector_summary():
    c = StepMetricsCollector()
    c.record(make_state(SignalPhase.NS_GREEN, 0, north={"vehicle_count": 5, "queue_length": 4}))
    c.record(make_state(SignalPhase.NS_GREEN, 1, north={"vehicle_count": 3, "queue_length": 2},
                        east={"vehicle_count": 6, "queue_length": 6}))
    s = c.summary()
    assert s["avg_queue_length"] == pytest.approx(6)  # (4 + 8) / 2
    assert s["max_queue_length"] == 6
    assert s["max_total_queue"] == 8
    assert s["avg_queue_north"] == pytest.approx(3)


def test_reports_summary_and_markdown():
    records = [
        {"experiment_id": f"E{i}", "controller": c, "scenario": "normal", "seed": s,
         "metrics": {"avg_waiting_time": w, "avg_queue_length": q, "avg_travel_time": 50.0, "avg_co2_g": None}}
        for i, (c, s, w, q) in enumerate([("fixed", 1, 10.0, 4.0), ("fixed", 2, 12.0, 6.0),
                                          ("adaptive", 1, 8.0, 3.0), ("adaptive", 2, 6.0, 3.0)])
    ]
    summary = summary_table(results_frame(records))
    fixed = summary[summary.controller == "fixed"].iloc[0]
    assert fixed["avg_waiting_time"] == 11.0 and fixed["runs"] == 2
    md = to_markdown(summary)
    assert "| fixed | 2 | 11.00 |" in md and "n/a" in md
    change = relative_change(summary, "fixed", "adaptive", "avg_waiting_time")
    assert change["normal"] == pytest.approx((7 - 11) / 11 * 100)
    assert not math.isnan(change["normal"])
    assert isinstance(summary, pd.DataFrame)
