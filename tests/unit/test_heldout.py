"""Held-out counting evaluation and labelling (no video needed): windows, labels, events, scores."""

import pytest

from src.config import PROJECT_ROOT
from src.errors import ConfigurationError
from src.vision.aicity import MovementCounter, read_counts, write_events
from src.vision.heldout import (
    Label,
    Predicted,
    Window,
    agreement,
    bootstrap,
    cohen_kappa,
    load_windows,
    match,
    pool,
    read_events,
    read_labels,
    score,
    score_window,
    write_labels,
)
from src.vision.labelling import LabelSession, check_output_path
from src.vision.tracker import Track

WINDOWS_FILE = PROJECT_ROOT / "configs" / "heldout" / "aicity21_cam_5_windows.yaml"
APPROACH = {1: "west", 2: "west", 5: "north", 11: "south"}


def label(frame, movement, cls=1, window="W", uid=None, flags=(), x=100.0, y=100.0):
    return Label(window, uid or f"{window}-A-{frame:03d}", "A", frozenset(flags), x, y, 11, frame, movement, cls)


def pred(frame, movement, cls=1, x=100.0, y=100.0, name="car", track=0):
    return Predicted(frame, movement, cls, name, x, y, track or frame)


def test_frozen_cam5_windows():
    """The predeclared test windows must never change (docs/vision.md §6.8)."""
    ws = load_windows(WINDOWS_FILE)
    assert (ws.frames, ws.fps, ws.meta["seed"]) == (18000, 10, 20261010)
    assert [(w.id, w.start, w.end) for w in ws.windows] == [
        ("W01", 10500, 11100), ("W02", 11700, 12300), ("W03", 12300, 12900), ("W04", 12900, 13500),
        ("W05", 13500, 14100), ("W06", 14100, 14700), ("W07", 14700, 15300), ("W08", 15300, 15900),
        ("W09", 16500, 17100), ("W10", 17100, 17700)]
    assert all(w.start > 9900 + 599 and w.end - w.start == 600 for w in ws.windows)   # guard after inspected frames


def test_reduced_scope_is_the_first_five_frozen_windows():
    """The 5-window scope (decided before any label existed) must stay identical to W01-W05."""
    full = load_windows(WINDOWS_FILE)
    five = load_windows(WINDOWS_FILE.with_name("aicity21_cam_5_windows_W01-W05.yaml"))
    assert five.windows == full.windows[:5] and [w.id for w in five.windows] == ["W01", "W02", "W03", "W04", "W05"]
    assert (five.frames, five.fps, five.meta["parent"]) == (full.frames, full.fps, WINDOWS_FILE.name)


@pytest.mark.parametrize("windows,frames", [
    ("[{id: A, start: 0, end: 10}, {id: B, start: 5, end: 20}]", 100),    # overlap
    ("[{id: A, start: 90, end: 110}]", 100),                               # beyond the video
    ("[{id: A, start: 0, end: 10}, {id: A, start: 20, end: 30}]", 100),    # duplicate id
    ("[]", 100),
])
def test_invalid_windows_are_rejected(tmp_path, windows, frames):
    f = tmp_path / "w.yaml"
    f.write_text(f"frames: {frames}\nfps: 10\nwindows: {windows}\n", encoding="utf-8")
    with pytest.raises(ConfigurationError):
        load_windows(f)


def test_labels_round_trip_and_read_counts_compatibility(tmp_path):
    rows = [label(15, 3, uid="W-A-001", flags={"occluded"}), label(40, 0, cls=0, uid="W-A-002", flags={"two_wheeler"}),
            label(20, 11, cls=2, uid="W-A-003", x=None, y=None)]
    f = tmp_path / "labels.csv"
    write_labels(rows, f)
    back = read_labels(f)
    assert sorted(back, key=lambda r: r.uid) == sorted(rows, key=lambda r: r.uid)
    assert [r.frame for r in back] == [15, 20, 40]                      # sorted by window, frame
    assert sorted(read_counts(f, 11)) == [(15, 3, 1), (20, 11, 2), (40, 0, 0)]   # the last four columns
    bad = tmp_path / "bad.csv"
    bad.write_text(f.read_text(encoding="utf-8").replace("occluded", "blurry"), encoding="utf-8")
    with pytest.raises(ConfigurationError, match="unknown flags"):
        read_labels(bad)


def _box(x, y):
    return (x - 10, y - 20, x + 10, y)


def test_counter_records_roi_exit_and_unassigned_tracks(tmp_path):
    """A car tracked past the ROI edge: counts.txt keeps the last frame seen, events.csv adds the ROI exit."""
    roi = [(0, 0), (200, 0), (200, 400), (0, 400)]
    counter = MovementCounter(roi, {1: [(100, 0), (100, 400)]}, lost_frames=2)
    for f in range(30):
        tracks = [Track(1, "car", _box(100, 12 + 15 * f))]              # last inside at f = 25 (y 387; 402 at f = 26)
        if f < 20:
            tracks.append(Track(2, "motorcycle", _box(20 + 8 * f, 300)))   # moves across, matches no line
        counter.update(f, tracks)
    events = counter.finish()
    assert len(events) == 1 and counter.unassigned == 1
    e = events[0]
    assert (e.frame, e.exit_frame, e.class_name, e.exit_point) == (29, 25, "car", (100, 387))
    u = counter.unassigned_tracks[0]
    assert (u.track_id, u.frame, u.exit_frame, u.class_name) == (2, 19, 19, "motorcycle")

    path = tmp_path / "events.csv"
    write_events(events, counter.unassigned_tracks, path)
    counted, unassigned = read_events(path, "roi_exit")
    assert [(p.frame, p.movement, p.class_id) for p in counted] == [(25, 1, 1)]
    assert [p.frame for p in read_events(path, "last_seen")[0]] == [29]
    assert [(p.frame, p.movement) for p in unassigned] == [(19, None)]
    assert read_events(path, "roi_exit", exclude_motorcycles=True)[1] == []
    with pytest.raises(ConfigurationError):
        read_events(path, "entry")


def test_score_window_by_hand():
    """Window [100, 160), 6 bins of 10 frames. Truth: m1 at 101 and 125, m5 at 158. Predictions: m1 at 103,
    m2 (wrong movement, same west leg) at 127, nothing for the north vehicle, one stray at 90 (outside)."""
    w = Window("W", 100, 160)
    truth = [label(101, 1), label(125, 1), label(158, 5)]
    preds = [pred(103, 1), pred(127, 2), pred(90, 11)]
    unassigned = [pred(140, None), pred(170, None)]
    r = score_window(w, preds, truth, unassigned, APPROACH, segments=6)
    assert (r["truth"], r["pred"], r["bias"], r["abs_error"]) == (3, 2, -1, 1)
    assert r["rel_bias"] == pytest.approx(-1 / 3) and r["ape"] == pytest.approx(1 / 3)
    assert r["approach"] == {"west": {"pred": 2, "truth": 2}, "north": {"pred": 0, "truth": 1}}
    assert r["approach_abs_error"] == 1
    assert r["movement_class_abs_error"] == 3                    # m1 1 vs 2, m2 1 vs 0, m5 0 vs 1
    assert r["bin_truth"] == [1, 0, 1, 0, 0, 1] and r["bin_pred"] == [1, 0, 1, 0, 0, 0]
    assert r["bin_mae"] == pytest.approx(1 / 6) and r["zero_truth_bins"] == 3
    assert r["unassigned"] == 1 and r["unassigned_rate"] == pytest.approx(1 / 3)
    assert r["matched"] == 2 and r["unmatched_truth"] == 1
    assert r["movement_confusion"] == {"1": {"1": 1, "2": 1}}    # true m1 -> predicted m1 once, m2 once
    assert r["near_boundary_truth"] == 2 and r["near_boundary_pred"] == 1   # 101 and 158; 103


def test_matching_respects_frame_and_distance_gates():
    truth = [label(100, 1, x=100, y=100), label(102, 1, x=600, y=600)]
    assert match([pred(101, 1, x=590, y=605)], truth) == [(0, 1)]          # nearest in space, not in time
    assert match([pred(130, 1)], truth) == []                              # 28 frames away
    assert match([pred(100, 1, x=400, y=100)], truth[:1]) == []             # 300 px away


def test_score_reports_uncovered_windows_and_flagged_labels():
    from src.vision.heldout import WindowSet

    ws = WindowSet("v", 1000, 10, (Window("W1", 100, 160), Window("W2", 500, 560)))
    labels = [label(110, 1, window="W1", uid="a"), label(120, 1, window="W1", uid="b", flags={"occluded"}),
              label(130, 1, window="W2", uid="stray"),                  # frame not inside W2
              label(140, 0, cls=0, window="W1", uid="moto", flags={"two_wheeler"})]
    preds = [pred(111, 1), pred(121, 1)]
    out = score(ws, preds, [], labels, APPROACH, covered=(0, 300), segments=6, bootstrap_n=50)
    assert [r["window"] for r in out["windows"]] == ["W1"] and out["skipped"][0]["window"] == "W2"
    assert out["windows"][0]["truth"] == 2 and out["windows"][0]["flagged_truth"] == 1
    assert out["two_wheelers_logged"] == 1 and out["labels_outside_their_window"] == ["stray"]
    flagged_out = score(ws, preds, [], labels, APPROACH, covered=(0, 300), segments=6, exclude_flagged=True,
                        bootstrap_n=50)
    assert (flagged_out["windows"][0]["truth"], flagged_out["windows"][0]["pred"]) == (1, 1)


def test_pool_and_bootstrap():
    w1 = score_window(Window("A", 0, 60), [pred(5, 1)], [label(5, 1), label(9, 1)], [], APPROACH, 6)
    w2 = score_window(Window("B", 60, 120), [pred(65, 1), pred(70, 1)], [label(65, 1), label(70, 1)], [], APPROACH, 6)
    p = pool([w1, w2])
    assert (p["truth"], p["pred"], p["bias"]) == (4, 3, -1) and p["rel_bias"] == pytest.approx(-0.25)
    assert p["mean_window_ape"] == pytest.approx(0.25) and p["max_window_ape"] == pytest.approx(0.5)
    b1, b2 = bootstrap([w1, w2], n=200, seed=1), bootstrap([w1, w2], n=200, seed=1)
    assert b1 == b2                                                      # reproducible with a seed
    ci = b1["metrics"]["rel_bias"]
    assert -0.5 <= ci["low"] <= -0.25 <= ci["high"] <= 0.0
    same = bootstrap([w2, w2], n=50)["metrics"]["rel_bias"]
    assert same == {"low": 0.0, "high": 0.0}


def test_agreement_and_kappa():
    a = [label(100, 1, window="W03", uid="1"), label(150, 5, window="W03", uid="2"), label(300, 11, window="W03", uid="3")]
    b = [label(102, 1, window="W03", uid="4"), label(151, 4, window="W03", uid="5")]
    r = agreement(a, b)["W03"]
    assert (r["count_a"], r["count_b"], r["count_diff"], r["matched"]) == (3, 2, 1, 2)
    assert r["matched_share"] == pytest.approx(0.8)
    assert cohen_kappa([1, 1, 2, 2], [1, 1, 2, 2]) == 1.0
    assert cohen_kappa([1, 2, 1, 2], [1, 1, 2, 2]) == pytest.approx(0.0)


def test_labels_must_stay_outside_the_repository(tmp_path):
    with pytest.raises(ConfigurationError, match="outside the repository"):
        check_output_path(PROJECT_ROOT / "labels.csv")
    with pytest.raises(ConfigurationError, match=".csv"):
        check_output_path(tmp_path / "labels.txt")
    assert check_output_path(tmp_path / "labels.csv") == (tmp_path / "labels.csv").resolve()


def test_label_session_validates_and_persists(tmp_path):
    out = tmp_path / "A.csv"
    session = LabelSession(out, "A", 11, [Window("W01", 100, 160)])
    first = session.add("W01", 120, 5, 1, ["occluded"], 400.0, 300.0)
    moto = session.add("W01", 130, 7, 0, [], 10.0, 10.0)                 # two-wheeler: movement ignored
    assert first.uid == "W01-A-001" and (moto.movement, moto.class_id) == (0, 0) and "two_wheeler" in moto.flags
    for bad in [dict(frame=99), dict(frame=160), dict(movement=13), dict(class_id=3), dict(x=None)]:
        args = dict(window_id="W01", frame=125, movement=2, class_id=1, flags=[], x=1.0, y=1.0) | bad
        with pytest.raises(ConfigurationError):
            session.add(**args)
    with pytest.raises(ConfigurationError):
        session.add("W02", 125, 2, 1, [], 1.0, 1.0)
    reopened = LabelSession(out, "A", 11, [Window("W01", 100, 160)])
    assert [r.uid for r in reopened.for_window("W01")] == ["W01-A-001", "W01-A-002"]
    reopened.delete("W01-A-001")
    assert [r.uid for r in read_labels(out)] == ["W01-A-002"]
    assert reopened.add("W01", 140, 2, 2, [], 5.0, 5.0).uid == "W01-A-003"   # ids never reused
    with pytest.raises(ConfigurationError):
        LabelSession(out, "A,B", 11, [])
