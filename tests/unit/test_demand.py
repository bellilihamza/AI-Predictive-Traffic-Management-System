from datetime import date

import pytest

from src.simulation.demand import (
    day_type_of,
    expected_windows,
    generate_day,
    hourly_expected_demand,
    interpolate,
    load_demand_config,
)

CFG = load_demand_config()


def test_interpolate_between_and_outside_anchors():
    anchors = {"06:00": 100, "07:00": 400, "08:00": 200}
    assert interpolate(anchors, 6 * 60 + 30) == pytest.approx(250)
    assert interpolate(anchors, 5 * 60) == 100
    assert interpolate(anchors, 9 * 60) == 200


def test_day_types():
    assert day_type_of(date(2026, 3, 2), CFG["day_types"]) == "weekday"   # Monday
    assert day_type_of(date(2026, 3, 6), CFG["day_types"]) == "friday"
    assert day_type_of(date(2026, 3, 7), CFG["day_types"]) == "saturday"
    assert day_type_of(date(2026, 3, 8), CFG["day_types"]) == "sunday"


def test_generate_day_is_deterministic():
    a = generate_day(date(2026, 3, 3), seed=1, config=CFG)
    b = generate_day(date(2026, 3, 3), seed=1, config=CFG)
    c = generate_day(date(2026, 3, 3), seed=2, config=CFG)
    assert a.windows == b.windows and a.incidents == b.incidents
    assert a.windows != c.windows


def test_day_covers_simulation_period_in_bins():
    d = generate_day(date(2026, 3, 3), seed=1, config=CFG)
    assert d.start.hour == 6 and d.duration_s == 16 * 3600
    assert d.windows[0]["begin"] == 0 and d.windows[-1]["end"] == d.duration_s
    assert all(w["end"] - w["begin"] == 300 for w in d.windows)
    assert all(w[k] >= 0 for w in d.windows for k in ("north", "south", "east", "west"))


def test_weekday_expected_peaks_follow_spec_order():
    scale = CFG["simulation"]["scale"]
    ws = expected_windows(CFG["profiles"], "weekday", 6 * 60, 22 * 60, 5, scale=scale)

    def peak_minute(direction):
        morning = [w for w in ws if w["begin"] < 4 * 3600]  # 06:00-10:00
        best = max(morning, key=lambda w: w[direction])
        return 6 * 60 + best["begin"] / 60

    assert peak_minute("north") < peak_minute("east") < peak_minute("west")
    assert 7 * 60 + 25 <= peak_minute("north") <= 7 * 60 + 40


def test_weekend_is_lighter_than_weekday():
    def total(day):
        return sum(sum(w[k] for k in ("north", "south", "east", "west")) for w in generate_day(day, 1, CFG).expected)

    assert total(date(2026, 3, 8)) < total(date(2026, 3, 7)) < total(date(2026, 3, 3))


def test_incidents_raise_demand_in_their_window():
    cfg = {**CFG, "incidents": {**CFG["incidents"], "probability_per_day": 1.0}, "noise": {}}
    d = generate_day(date(2026, 3, 3), seed=5, config=cfg)
    assert len(d.incidents) == 1
    inc = d.incidents[0]
    for w, e in zip(d.windows, d.expected):
        inside = w["begin"] < inc.end_s and w["end"] > inc.start_s
        ratio = w[inc.direction.value] / e[inc.direction.value]
        assert ratio == pytest.approx(inc.multiplier if inside else 1.0, rel=0.02)


def test_hourly_expected_demand():
    d = generate_day(date(2026, 3, 3), seed=1, config=CFG)
    plans = hourly_expected_demand(d, 3600)
    assert len(plans) == 16 and plans[0][0] == 0 and plans[1][0] == 3600
    assert plans[1][1]["north"] > plans[0][1]["north"]  # 07:00-08:00 busier than 06:00-07:00


def test_scaled_demand_is_the_same_day_with_more_traffic(tmp_path):
    """Demand stress (docs/preregistration.md §2): every rate x factor, same noise and incidents."""
    from src.config import load_config
    from src.simulation.demand import scaled_demand_config
    from src.simulation.history import prepare_any_day

    scaled_cfg = scaled_demand_config(CFG, 1.5)
    assert scaled_cfg["simulation"]["scale"] == pytest.approx(1.5 * CFG["simulation"]["scale"])
    assert CFG["simulation"]["scale"] == load_demand_config()["simulation"]["scale"]     # original untouched
    with pytest.raises(Exception, match="> 0"):
        scaled_demand_config(CFG, 0)

    day = date(2026, 4, 2)
    nominal, scaled = generate_day(day, 2026, CFG), generate_day(day, 2026, scaled_cfg)
    assert scaled.incidents == nominal.incidents and scaled.day_type == nominal.day_type
    # realised rates are rounded to 0.1 veh/h, before and after scaling
    for a, b in zip(nominal.windows + nominal.expected, scaled.windows + scaled.expected):
        assert {k: (b[k] if k in ("begin", "end") else b[k] / 1.5) for k in b} == pytest.approx(a, abs=0.1)

    cfg = load_config(env={})
    _, spec_n = prepare_any_day(day, 2026, cfg, out_dir=tmp_path / "n")
    _, spec_s = prepare_any_day(day, 2026, cfg, out_dir=tmp_path / "s", demand_config=scaled_cfg)
    hourly_n = [rates for _, rates in spec_n.demand_schedule]
    hourly_s = [rates for _, rates in spec_s.demand_schedule]
    assert len(hourly_s) == len(hourly_n)
    for hn, hs in zip(hourly_n, hourly_s):                     # the expected demand the Webster plans use
        assert {k: v / 1.5 for k, v in hs.items()} == pytest.approx(hn, abs=0.1)
    flows = lambda p: [float(x.split('"')[0]) for x in p.read_text().split('probability="')[1:]]  # noqa: E731
    assert flows(tmp_path / "s" / "day.rou.xml") == pytest.approx(
        [1.5 * f for f in flows(tmp_path / "n" / "day.rou.xml")], abs=3e-5)        # 0.1 veh/h rounding


def test_scaled_demand_on_the_grid(tmp_path):
    from src.config import load_config
    from src.simulation.demand import scaled_demand_config
    from src.simulation.history import prepare_any_day

    cfg = load_config(env={}).with_network("grid")
    day = date(2026, 4, 2)
    demand_n, _ = prepare_any_day(day, 2026, cfg, out_dir=tmp_path / "n")
    demand_s, _ = prepare_any_day(day, 2026, cfg, out_dir=tmp_path / "s", demand_config=scaled_demand_config(CFG, 1.25))
    assert demand_s.incidents == demand_n.incidents
    for a, b in zip(demand_n.windows, demand_s.windows):
        assert {k: (v if k in ("begin", "end") else v / 1.25) for k, v in b.items()} == pytest.approx(a, abs=0.1)
