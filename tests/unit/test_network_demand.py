from datetime import date, datetime, timedelta

import pytest

from src.config import load_config
from src.simulation.network_demand import (
    approach_volumes,
    build_network_route_file,
    generate_network_day,
    od_pairs,
    schedule_from_windows,
)

NET = load_config(env={}).with_network("grid").net


@pytest.fixture(scope="module")
def pairs():
    return od_pairs(NET)


def test_od_shares_sum_to_one_and_skip_own_arm(pairs):
    for origin in NET.entries:
        mine = [p for p in pairs if p.origin == origin]
        assert len(mine) == 7 and all(p.destination != origin for p in mine)
        assert sum(p.share for p in mine) == pytest.approx(1.0)


def test_routes_start_and_end_on_entry_edges(pairs):
    for p in pairs:
        assert p.edges[0] == NET.entries[p.origin].in_edge
        assert p.edges[-1] == NET.entries[p.destination].out_edge
        # the first junction approach is the entry's own arm
        assert p.approaches[0] == (NET.entries[p.origin].junction, NET.entries[p.origin].direction)


def test_approach_volumes_conserve_entry_flow(pairs):
    vols = approach_volumes({"nA": 600}, pairs)
    assert vols["A"]["north"] == pytest.approx(600)       # everything from nA enters A from the north
    # nA's through traffic (50 %) goes on to C, arriving from the north
    assert vols["C"]["north"] >= 300
    assert sum(v for j in vols.values() for v in j.values()) >= 600


def test_schedule_and_route_file(pairs):
    windows = [{"begin": 0, "end": 1800, "nA": 300}, {"begin": 1800, "end": 3600, "nA": 900}]
    sched = schedule_from_windows(windows, pairs, 1800, 3600)
    assert [t for t, _ in sched["A"]] == [0, 1800]
    assert sched["A"][1][1]["north"] == pytest.approx(900)
    xml = build_network_route_file("t", windows, pairs)
    assert xml.count("<route ") == len(pairs) and 'route="nA_sC"' in xml


def test_network_day_is_deterministic_and_covers_all_entries():
    a = generate_network_day(date(2026, 3, 3), 1, NET)
    b = generate_network_day(date(2026, 3, 3), 1, NET)
    assert a.windows == b.windows
    assert set(a.windows[0]) == {"begin", "end", *NET.entries}
    assert a.windows[-1]["end"] == a.duration_s == 16 * 3600


def test_network_incident_event_rows():
    from types import SimpleNamespace

    from src.simulation.history import _event_rows

    demand = SimpleNamespace(start=datetime(2026, 3, 3, 6),
                             incidents=[{"entry": "nA", "start_s": 60, "end_s": 120, "multiplier": 2.5}])
    entries = {k: {"junction": e.junction, "direction": e.direction} for k, e in NET.entries.items()}
    result = SimpleNamespace(run_config={"parameters": {"network": {"entries": entries}}})
    (row,) = _event_rows(demand, "R", result)
    assert (row["intersection_id"], row["direction"], row["magnitude"]) == ("A", "north", 2.5)
    assert row["end"] - row["start"] == timedelta(seconds=60)
