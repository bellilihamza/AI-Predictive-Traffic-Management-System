"""Held-out evaluation of vehicle counting on predeclared time windows (docs/vision.md §6.8).

Ground truth follows the AI City Track 1 event definition: one row per counted vehicle, at the
frame it fully exits the ROI. A window is frames ``[start, end)``; a vehicle belongs to the window
that contains its event frame, so adjacent windows never share a vehicle.

Predictions come from a run's ``events.csv`` (written by scripts/process_video.py), which keeps
both time stamps of every trajectory, so one run can be scored with either event definition:

* ``last_seen``: the frame written to counts.txt (historical; the track's last frame, possibly
  after the vehicle left the ROI);
* ``roi_exit``: the last frame the vehicle's ground point was inside the ROI.

Labels file (one per annotator or adjudicated), CSV with a header::

    window_id,vehicle_uid,annotator,flags,x,y,video_clip_id,frame_id,movement_id,vehicle_class_id

``flags`` is a ``;``-separated subset of FLAGS; ``vehicle_class_id`` is 1 = car, 2 = truck (buses
count as trucks) or 0 = two-wheeler (logged, never counted); ``x, y`` is where the annotator
clicked the vehicle at its exit frame (pixels). The last four columns keep the challenge's order,
so ``read_counts`` reads the file too.

All measures here are our own simplified counting measures, not the official AI City score.
"""

from __future__ import annotations

import csv
import math
import os
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import yaml

from src.errors import ConfigurationError

FLAGS = ("occluded", "class_uncertain", "movement_uncertain")
TWO_WHEELER = 0
LABEL_COLUMNS = ["window_id", "vehicle_uid", "annotator", "flags", "x", "y",
                 "video_clip_id", "frame_id", "movement_id", "vehicle_class_id"]
EVENTS = ("last_seen", "roi_exit")


@dataclass(frozen=True)
class Window:
    id: str
    start: int      # first frame (inclusive)
    end: int        # last frame + 1 (exclusive)

    def __contains__(self, frame: int) -> bool:
        return self.start <= frame < self.end


@dataclass(frozen=True)
class WindowSet:
    video: str
    frames: int
    fps: float
    windows: tuple[Window, ...]
    meta: Mapping[str, Any] = field(default_factory=dict)


def load_windows(path: str | Path) -> WindowSet:
    """Predeclared windows; rejects overlapping windows and windows outside the video."""
    try:
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        frames, fps = int(raw["frames"]), float(raw["fps"])
        windows = tuple(Window(str(w["id"]), int(w["start"]), int(w["end"])) for w in raw["windows"])
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
        raise ConfigurationError(f"Invalid windows file {path}: {exc}") from exc
    if not windows:
        raise ConfigurationError(f"{path}: no windows")
    if len({w.id for w in windows}) != len(windows):
        raise ConfigurationError(f"{path}: duplicate window ids")
    ordered = sorted(windows, key=lambda w: w.start)
    for w in ordered:
        if not 0 <= w.start < w.end <= frames:
            raise ConfigurationError(f"{path}: window {w.id} [{w.start}, {w.end}) is outside 0..{frames}")
    for a, b in zip(ordered, ordered[1:]):
        if b.start < a.end:
            raise ConfigurationError(f"{path}: windows {a.id} and {b.id} overlap")
    meta = {k: v for k, v in raw.items() if k not in ("windows", "frames", "fps", "video")}
    return WindowSet(str(raw.get("video", "")), frames, fps, windows, meta)


# ------------------------------------------------------------------ labels
@dataclass(frozen=True)
class Label:
    window_id: str
    uid: str
    annotator: str
    flags: frozenset[str]
    x: float | None
    y: float | None
    video_id: int
    frame: int
    movement: int
    class_id: int

    @property
    def counted(self) -> bool:
        return self.class_id != TWO_WHEELER


def _opt_float(v: str) -> float | None:
    v = (v or "").strip()
    return float(v) if v else None


def read_labels(path: str | Path) -> list[Label]:
    try:
        with Path(path).open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            missing = set(LABEL_COLUMNS) - set(reader.fieldnames or [])
            if missing:
                raise ConfigurationError(f"{path}: missing columns {sorted(missing)}")
            rows = [Label(r["window_id"], r["vehicle_uid"], r["annotator"],
                          frozenset(x for x in r["flags"].split(";") if x), _opt_float(r["x"]), _opt_float(r["y"]),
                          int(r["video_clip_id"]), int(r["frame_id"]), int(r["movement_id"]),
                          int(r["vehicle_class_id"])) for r in reader]
    except (OSError, KeyError, ValueError) as exc:
        raise ConfigurationError(f"Cannot read labels {path}: {exc}") from exc
    unknown = {flag for r in rows for flag in r.flags} - set(FLAGS) - {"two_wheeler"}
    if unknown:
        raise ConfigurationError(f"{path}: unknown flags {sorted(unknown)}")
    if len({r.uid for r in rows}) != len(rows):
        raise ConfigurationError(f"{path}: duplicate vehicle_uid")
    return rows


def write_labels(rows: Iterable[Label], path: str | Path) -> None:
    """Write atomically (temp file + replace), sorted by window and frame."""
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(LABEL_COLUMNS)
        for r in sorted(rows, key=lambda r: (r.window_id, r.frame, r.uid)):
            w.writerow([r.window_id, r.uid, r.annotator, ";".join(sorted(r.flags)),
                        "" if r.x is None else f"{r.x:.1f}", "" if r.y is None else f"{r.y:.1f}",
                        r.video_id, r.frame, r.movement, r.class_id])
    os.replace(tmp, path)


# ------------------------------------------------------------- predictions
@dataclass(frozen=True)
class Predicted:
    frame: int
    movement: int | None      # None: unassigned trajectory
    class_id: int             # 1 car, 2 truck
    class_name: str
    x: float | None
    y: float | None
    track_id: int


def read_events(path: str | Path, event: str = "roi_exit", exclude_motorcycles: bool = False
                ) -> tuple[list[Predicted], list[Predicted]]:
    """(counted, unassigned) predictions from a run's events.csv, time-stamped by ``event``.

    ``exclude_motorcycles`` drops trajectories whose majority class is motorcycle (the challenge does not
    count two-wheelers); buses stay class 2, as trucks.
    """
    if event not in EVENTS:
        raise ConfigurationError(f"event must be one of {EVENTS}, got {event!r}")
    counted, unassigned = [], []
    try:
        with Path(path).open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if exclude_motorcycles and r["class_name"] == "motorcycle":
                    continue
                frame = r["frame_roi_exit"] if event == "roi_exit" and r["frame_roi_exit"] else r["frame_last_seen"]
                p = Predicted(int(frame), int(r["movement"]) if r["movement"] else None, int(r["class_id"]),
                              r["class_name"], _opt_float(r["x"]), _opt_float(r["y"]), int(r["track_id"]))
                (counted if r["status"] == "counted" else unassigned).append(p)
    except (OSError, KeyError, ValueError) as exc:
        raise ConfigurationError(f"Cannot read events {path}: {exc}") from exc
    return counted, unassigned


# ---------------------------------------------------------------- matching
def match(pred: Sequence[Any], truth: Sequence[Any], max_frames: int = 15, max_px: float = 150.0
          ) -> list[tuple[int, int]]:
    """One-to-one pairs (pred index, truth index): frames within ``max_frames`` and, when both have a
    position, points within ``max_px``; minimises frame gap + distance / 20 (Hungarian assignment)."""
    from scipy.optimize import linear_sum_assignment

    if not pred or not truth:
        return []
    big = 1e9
    cost = [[big] * len(truth) for _ in pred]
    for i, p in enumerate(pred):
        for j, t in enumerate(truth):
            df = abs(p.frame - t.frame)
            if df > max_frames:
                continue
            dist = 0.0
            if None not in (p.x, p.y, t.x, t.y):
                dist = math.hypot(p.x - t.x, p.y - t.y)
                if dist > max_px:
                    continue
            cost[i][j] = df + dist / 20.0
    rows, cols = linear_sum_assignment(cost)
    return [(int(i), int(j)) for i, j in zip(rows, cols) if cost[i][j] < big]


# ----------------------------------------------------------------- scoring
def _ratio(a: float, b: float) -> float | None:
    return a / b if b else None


def _rmse(values: Sequence[float]) -> float | None:
    return math.sqrt(sum(v * v for v in values) / len(values)) if values else None


def score_window(window: Window, pred: Sequence[Predicted], truth: Sequence[Label], unassigned: Sequence[Predicted],
                 movement_approach: Mapping[int, str], segments: int = 10, boundary: int = 10) -> dict[str, Any]:
    """Counts and errors for one window. ``truth`` must be counted labels (no two-wheelers)."""
    p = [e for e in pred if e.frame in window]
    t = [e for e in truth if e.frame in window]
    u = [e for e in unassigned if e.frame in window]
    n_t, n_p = len(t), len(p)
    seg_len = (window.end - window.start) / segments

    def bins(rows, key=None) -> list[int]:
        out = [0] * segments
        for e in rows:
            if key is None or key(e):
                out[min(segments - 1, int((e.frame - window.start) // seg_len))] += 1
        return out

    keys = sorted({(e.movement, e.class_id) for e in t} | {(e.movement, e.class_id) for e in p})
    mc_abs, cells = 0, []
    for m, c in keys:
        bp = bins(p, lambda e: (e.movement, e.class_id) == (m, c))
        bt = bins(t, lambda e: (e.movement, e.class_id) == (m, c))
        mc_abs += abs(sum(bp) - sum(bt))
        cells += [a - b for a, b in zip(bp, bt)]
    approaches = sorted({movement_approach.get(e.movement, "?") for e in t + p})
    by_app = {a: {"pred": sum(1 for e in p if movement_approach.get(e.movement, "?") == a),
                  "truth": sum(1 for e in t if movement_approach.get(e.movement, "?") == a)} for a in approaches}
    movements = sorted({e.movement for e in t + p})
    by_mov = {m: {"pred": sum(1 for e in p if e.movement == m), "truth": sum(1 for e in t if e.movement == m)}
              for m in movements}
    by_cls = {c: {"pred": sum(1 for e in p if e.class_id == c), "truth": sum(1 for e in t if e.class_id == c)}
              for c in (1, 2)}
    tb, pb = bins(t), bins(p)
    diff = [a - b for a, b in zip(pb, tb)]
    nonzero = [d for d, n in zip(diff, tb) if n > 0]
    pairs = match(p, t)
    confusion: dict[str, dict[str, int]] = {}
    for i, j in pairs:
        row = confusion.setdefault(str(t[j].movement), {})
        row[str(p[i].movement)] = row.get(str(p[i].movement), 0) + 1
    flagged = {j for j, e in enumerate(t) if e.flags & set(FLAGS)}
    near = lambda e: e.frame - window.start < boundary or window.end - 1 - e.frame < boundary  # noqa: E731
    return {
        "window": window.id, "start": window.start, "end": window.end,
        "truth": n_t, "pred": n_p, "bias": n_p - n_t, "rel_bias": _ratio(n_p - n_t, n_t),
        "abs_error": abs(n_p - n_t), "ape": _ratio(abs(n_p - n_t), n_t),
        "movement_class_abs_error": mc_abs, "movement_class_rel_error": _ratio(mc_abs, n_t),
        "segment_rmse": _rmse(cells),
        "approach": by_app, "approach_abs_error": sum(abs(v["pred"] - v["truth"]) for v in by_app.values()),
        "movement": by_mov, "class": by_cls,
        "bin_truth": tb, "bin_pred": pb, "bin_mae": sum(abs(d) for d in diff) / segments,
        "bin_rmse": _rmse(diff), "bin_bias": sum(diff) / segments, "zero_truth_bins": sum(1 for n in tb if n == 0),
        "bin_rmse_nonzero_truth": _rmse(nonzero),
        "unassigned": len(u), "unassigned_rate": _ratio(len(u), len(u) + n_p),
        "matched": len(pairs), "unmatched_pred": n_p - len(pairs), "unmatched_truth": n_t - len(pairs),
        "movement_confusion": confusion,
        "flagged_truth": len(flagged), "matched_to_flagged": sum(1 for _, j in pairs if j in flagged),
        "near_boundary_truth": sum(1 for e in t if near(e)), "near_boundary_pred": sum(1 for e in p if near(e)),
    }


def pool(results: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Totals over windows (errors computed on the summed counts) plus per-window means."""
    truth = sum(r["truth"] for r in results)
    pred = sum(r["pred"] for r in results)
    app: dict[str, dict[str, int]] = {}
    mov: dict[Any, dict[str, int]] = {}
    for r in results:
        for k, v in r["approach"].items():
            a = app.setdefault(k, {"pred": 0, "truth": 0})
            a["pred"] += v["pred"]
            a["truth"] += v["truth"]
        for k, v in r["movement"].items():
            m = mov.setdefault(k, {"pred": 0, "truth": 0})
            m["pred"] += v["pred"]
            m["truth"] += v["truth"]
    mc_abs = sum(r["movement_class_abs_error"] for r in results)
    unassigned = sum(r["unassigned"] for r in results)
    diffs = [a - b for r in results for a, b in zip(r["bin_pred"], r["bin_truth"])]
    return {
        "windows": len(results), "truth": truth, "pred": pred, "bias": pred - truth,
        "rel_bias": _ratio(pred - truth, truth), "abs_error": abs(pred - truth),
        "approach": app, "approach_abs_error": sum(abs(v["pred"] - v["truth"]) for v in app.values()),
        "approach_rel_error": _ratio(sum(abs(v["pred"] - v["truth"]) for v in app.values()), truth),
        "movement": mov,
        "movement_class_abs_error_sum_of_windows": mc_abs,
        "movement_class_rel_error_sum_of_windows": _ratio(mc_abs, truth),
        "bin_mae": sum(abs(d) for d in diffs) / len(diffs) if diffs else None, "bin_rmse": _rmse(diffs),
        "unassigned": unassigned, "unassigned_rate": _ratio(unassigned, unassigned + pred),
        "matched": sum(r["matched"] for r in results),
        "mean_window_ape": _mean([r["ape"] for r in results]),
        "max_window_ape": max((r["ape"] for r in results if r["ape"] is not None), default=None),
    }


def _mean(values: Iterable[float | None]) -> float | None:
    v = [x for x in values if x is not None]
    return sum(v) / len(v) if v else None


BOOTSTRAP_METRICS = ("rel_bias", "approach_rel_error", "movement_class_rel_error_sum_of_windows", "unassigned_rate")


def bootstrap(results: Sequence[Mapping[str, Any]], n: int = 10_000, seed: int = 20261010,
              level: float = 0.95) -> dict[str, dict[str, float | None]]:
    """Percentile intervals from resampling whole windows (bins inside a window are not independent)."""
    if not results:
        return {}
    rng = random.Random(seed)
    draws: dict[str, list[float]] = {m: [] for m in BOOTSTRAP_METRICS}
    for _ in range(n):
        sample = [results[rng.randrange(len(results))] for _ in results]
        pooled = pool(sample)
        for m in BOOTSTRAP_METRICS:
            if pooled[m] is not None:
                draws[m].append(pooled[m])
    lo_q, hi_q = (1 - level) / 2, 1 - (1 - level) / 2
    out = {}
    for m, values in draws.items():
        values.sort()
        out[m] = ({"low": values[int(lo_q * (len(values) - 1))], "high": values[int(hi_q * (len(values) - 1))]}
                  if values else {"low": None, "high": None})
    return {"resamples": n, "seed": seed, "level": level, "metrics": out}


def score(windows: WindowSet, pred: Sequence[Predicted], unassigned: Sequence[Predicted], labels: Sequence[Label],
          movement_approach: Mapping[int, str], covered: tuple[int, int], segments: int = 10,
          exclude_flagged: bool = False, bootstrap_n: int = 10_000) -> dict[str, Any]:
    """Per-window results, pooled results and bootstrap intervals.

    ``covered`` is the frame range the run processed; a window not fully inside it is reported as
    not covered, never silently dropped. With ``exclude_flagged``, flagged labels and the predictions
    matched to them are removed before scoring (a secondary result).
    """
    truth = [r for r in labels if r.counted]
    two_wheelers = [r for r in labels if not r.counted]
    results, skipped = [], []
    for w in windows.windows:
        if w.start < covered[0] or w.end > covered[1]:
            skipped.append({"window": w.id, "reason": f"run covers frames [{covered[0]}, {covered[1]}) only"})
            continue
        t = [r for r in truth if r.frame in w and r.window_id == w.id]
        p = list(pred)
        if exclude_flagged:
            flagged = [j for j, r in enumerate(t) if r.flags & set(FLAGS)]
            pw = [e for e in p if e.frame in w]
            drop = {id(pw[i]) for i, j in match(pw, t) if j in set(flagged)}
            p = [e for e in p if id(e) not in drop]
            t = [r for j, r in enumerate(t) if j not in set(flagged)]
        results.append(score_window(w, p, t, unassigned, movement_approach, segments))
    stray = [r.uid for r in truth if not any(r.frame in w and r.window_id == w.id for w in windows.windows)]
    return {
        "windows": results, "skipped": skipped, "pooled": pool(results) if results else None,
        "bootstrap": bootstrap(results, bootstrap_n) if results else None,
        "two_wheelers_logged": len(two_wheelers), "labels_outside_their_window": stray,
        "exclude_flagged": exclude_flagged, "segments_per_window": segments,
    }


# ------------------------------------------------------- annotator agreement
def cohen_kappa(a: Sequence[Any], b: Sequence[Any]) -> float | None:
    if not a or len(a) != len(b):
        return None
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    cats = set(a) | set(b)
    pe = sum((list(a).count(c) / n) * (list(b).count(c) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def agreement(a: Sequence[Label], b: Sequence[Label], max_frames: int = 10) -> dict[str, Any]:
    """Two annotators' labels for the same windows: counts, matched share, kappa on movement and class."""
    out = {}
    for wid in sorted({r.window_id for r in a} | {r.window_id for r in b}):
        ta = [r for r in a if r.window_id == wid and r.counted]
        tb = [r for r in b if r.window_id == wid and r.counted]
        pairs = match(ta, tb, max_frames=max_frames)
        out[wid] = {
            "count_a": len(ta), "count_b": len(tb), "count_diff": len(ta) - len(tb), "matched": len(pairs),
            "matched_share": _ratio(2 * len(pairs), len(ta) + len(tb)),
            "kappa_movement": cohen_kappa([ta[i].movement for i, _ in pairs], [tb[j].movement for _, j in pairs]),
            "kappa_class": cohen_kappa([ta[i].class_id for i, _ in pairs], [tb[j].class_id for _, j in pairs]),
        }
    return out
