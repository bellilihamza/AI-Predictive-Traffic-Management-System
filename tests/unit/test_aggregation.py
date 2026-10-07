from datetime import datetime, timedelta

import pytest

from src.traffic.aggregation import MinuteAggregator
from src.traffic.state import SignalPhase
from tests.conftest import make_state


def _state(t: datetime, phase=SignalPhase.NS_GREEN, **dirs):
    s = make_state(phase, 0, **dirs)
    object.__setattr__(s, "timestamp", t.isoformat())
    return s


def test_minute_rows_are_emitted_on_boundary():
    agg = MinuteAggregator("I01")
    t0 = datetime(2026, 3, 2, 7, 30)
    out = []
    for i in range(60):
        out += agg.add(_state(t0 + timedelta(seconds=i), north={"vehicle_count": 4, "queue_length": i % 2,
                                                                 "arrivals": 1 if i % 10 == 0 else 0}))
    assert out == []
    rows = agg.add(_state(t0 + timedelta(seconds=60)))
    assert len(rows) == 4
    north = next(r for r in rows if r["direction"] == "north")
    assert north["timestamp"] == t0
    assert north["samples"] == 60
    assert north["vehicle_count"] == pytest.approx(4)
    assert north["queue_length"] == pytest.approx(0.5)
    assert north["max_queue"] == 1
    assert north["arrivals"] == 6
    assert north["green_duration"] == 60
    east = next(r for r in rows if r["direction"] == "east")
    assert east["green_duration"] == 0


def test_flush_returns_partial_minute_and_order_is_enforced():
    agg = MinuteAggregator("I01")
    t0 = datetime(2026, 3, 2, 7, 30, 30)
    agg.add(_state(t0))
    with pytest.raises(ValueError):
        agg.add(_state(t0 - timedelta(minutes=2)))
    rows = agg.flush()
    assert len(rows) == 4 and rows[0]["samples"] == 1
    assert agg.flush() == []
