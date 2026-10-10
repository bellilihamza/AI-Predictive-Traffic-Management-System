"""AI City Challenge Track 1 (multi-class multi-movement vehicle counting), 2020 and 2021 editions.

The dataset itself is licensed and never committed; camera configs point to
the files under ``datasets/external/aicity2020/``. This module reads a
camera's annotations and counts vehicles per movement of interest (MOI) with
the usual baseline: when a track ends, its trajectory is assigned to the
movement whose polyline lies closest along it, in the direction of travel.

Annotation formats (as distributed for Track 1):

* ROI: text file, one ``x,y`` vertex per line;
* MOI: LabelMe-style JSON, ``{"shapes": [{"label": "movement_1", "points": [[x, y], ...]}, ...]}``;
* counts (submission / ground truth): lines ``video_id frame_id movement_id vehicle_class_id``,
  optionally preceded by a generation time; classes 1 = car, 2 = truck.

The accuracy reported here (per-movement count error and an RMSE over time
segments) is our own simplified measure, not the official challenge score.
"""

from __future__ import annotations

import csv
import json
import math
import re
import statistics
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from src.errors import ConfigurationError
from src.vision.geometry import Point, ground_point, point_in_polygon
from src.vision.tracker import Track

# Challenge vehicle classes: 1 = car (incl. motorcycles), 2 = truck (incl. buses).
CLASS_ID = {"car": 1, "motorcycle": 1, "bus": 2, "truck": 2}


def load_roi(path: Path) -> list[Point]:
    try:
        points = [tuple(float(v) for v in line.replace(";", ",").split(",")[:2])
                  for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, ValueError) as exc:
        raise ConfigurationError(f"Cannot read ROI file {path}: {exc}") from exc
    if len(points) < 3:
        raise ConfigurationError(f"ROI file {path} has fewer than 3 vertices")
    return points


def load_movements(path: Path) -> dict[int, list[Point]]:
    """Movement id -> polyline (in the direction of travel)."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ConfigurationError(f"Cannot read movement file {path}: {exc}") from exc
    out = {}
    for shape in data.get("shapes", []):
        match = re.search(r"(\d+)", str(shape.get("label", "")))
        points = shape.get("points") or []
        if match and len(points) >= 2:
            out[int(match.group(1))] = [(float(x), float(y)) for x, y in points]
    if not out:
        raise ConfigurationError(f"No movements found in {path}")
    return out


@dataclass(frozen=True)
class CountEvent:
    """One counted vehicle. ``frame`` is the last frame its track was seen (the frame written to
    counts.txt); ``exit_frame`` / ``exit_point`` are the last frame and ground point inside the ROI,
    which is closer to the challenge's "fully exits the ROI" event."""

    frame: int
    movement: int
    class_id: int
    track_id: int
    exit_frame: int | None = None
    exit_point: Point | None = None
    class_name: str = ""


@dataclass(frozen=True)
class UnassignedTrack:
    """A trajectory long enough to count that matched no movement (not in counts.txt)."""

    frame: int
    track_id: int
    exit_frame: int | None = None
    exit_point: Point | None = None
    class_name: str = ""


def _project(p: Point, path: Sequence[Point]) -> tuple[float, float]:
    """Distance from ``p`` to the polyline ``path`` and the arc length along it of the closest point."""
    best_d, best_s, start = math.inf, 0.0, 0.0
    for a, b in zip(path, path[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        seg = math.hypot(dx, dy)
        t = 0.0 if seg == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (seg * seg)))
        d = math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))
        if d < best_d:
            best_d, best_s = d, start + t * seg
        start += seg
    return best_d, best_s


def assign_movement(trajectory: Sequence[Point], movements: Mapping[int, Sequence[Point]],
                    max_mean_distance: float = 75.0) -> int | None:
    """Movement whose line lies along the trajectory in the direction of travel, or None.

    Movement lines may be short arrows (AIC21 only gives arrows on a screenshot) while a vehicle is
    tracked across the whole intersection, so the line is compared with the track rather than the
    track's ends with the line: every vertex of the line is projected onto the trajectory, the
    projections must advance along it (same direction of travel), and the score is their mean
    distance to the trajectory. The lowest score within ``max_mean_distance`` pixels wins.
    """
    if len(trajectory) < 2:
        return None
    best, best_score = None, math.inf
    for movement, line in movements.items():
        if len(line) < 2:
            continue
        projections = [_project(p, trajectory) for p in line]
        along = [s for _, s in projections]
        if along[-1] <= along[0] or any(b < a for a, b in zip(along, along[1:])):
            continue   # not followed, or followed against the direction of travel
        score = sum(d for d, _ in projections) / len(projections)
        if score <= max_mean_distance and score < best_score:
            best, best_score = movement, score
    return best


def _resample(path: Sequence[Point], n: int) -> list[Point]:
    """``n`` points equally spaced by arc length along ``path`` (first and last kept)."""
    cum = [0.0]
    for a, b in zip(path, path[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n):
        s = cum[-1] * i / (n - 1)
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        seg = cum[j + 1] - cum[j]
        t = 0.0 if seg == 0 else (s - cum[j]) / seg
        (ax, ay), (bx, by) = path[j], path[j + 1]
        out.append((ax + t * (bx - ax), ay + t * (by - ay)))
    return out


def retrace_movements(trajectories: Iterable[Sequence[Point]], seeds: Mapping[int, Sequence[Point]],
                      iterations: int = 10, min_members: int = 3, n_points: int = 12,
                      max_mean_distance: float = 75.0) -> tuple[dict[int, list[Point]], dict[int, int]]:
    """Movement lines re-traced from observed trajectories (no ground truth), starting from ``seeds``.

    For hand-drawn arrows that only show where a movement starts: assign every trajectory with
    ``assign_movement``, replace each line by the pointwise median of its members (resampled by arc
    length, so the line runs from entry to exit across all lanes used), and repeat. A re-traced line
    is kept only while its own seed still lies along it better than any other seed, so a rare
    movement cannot drift onto a busier one; movements with fewer than ``min_members`` keep their
    line. Returns the lines and the number of member trajectories per movement.
    """
    paths = [list(t) for t in trajectories if len(t) >= 2]
    seeds = {m: [tuple(p) for p in line] for m, line in seeds.items()}
    lines = dict(seeds)
    members: dict[int, list] = {}
    for _ in range(iterations):
        members = {m: [] for m in seeds}
        for path in paths:
            m = assign_movement(path, lines, max_mean_distance)
            if m is not None:
                members[m].append(path)
        new = {}
        for m, group in members.items():
            new[m] = lines[m]
            if len(group) >= min_members:
                resampled = [_resample(path, n_points) for path in group]
                candidate = [(round(statistics.median(p[i][0] for p in resampled)),
                              round(statistics.median(p[i][1] for p in resampled))) for i in range(n_points)]
                if assign_movement(candidate, seeds, max_mean_distance) == m:
                    new[m] = candidate
        if new == lines:
            break
        lines = new
    return lines, {m: len(group) for m, group in members.items()}


@dataclass
class _Trajectory:
    cls: Counter = field(default_factory=Counter)
    points: list = field(default_factory=list)     # ground points inside the ROI
    last_frame: int = 0
    exit_frame: int | None = None                  # last frame with the ground point inside the ROI


class MovementCounter:
    """Counts each tracked vehicle once, by movement and class, when its track ends."""

    def __init__(self, roi: Sequence[Point] | None, movements: Mapping[int, Sequence[Point]],
                 lost_frames: int = 10, min_points: int = 3, min_length_px: float = 30.0) -> None:
        self.roi = list(roi) if roi else None
        self.movements = dict(movements)
        self.lost_frames = lost_frames
        self.min_points = min_points
        self.min_length_px = min_length_px
        self._open: dict[int, _Trajectory] = {}
        self.events: list[CountEvent] = []
        self.unassigned = 0
        self.unassigned_tracks: list[UnassignedTrack] = []

    def update(self, frame: int, tracks: Iterable[Track]) -> None:
        for track in tracks:
            p = ground_point(track.bbox)
            traj = self._open.setdefault(track.id, _Trajectory())
            traj.last_frame = frame
            traj.cls[track.cls] += 1
            if self.roi is None or point_in_polygon(p, self.roi):
                traj.points.append(p)
                traj.exit_frame = frame
        for track_id in [i for i, t in self._open.items() if frame - t.last_frame > self.lost_frames]:
            self._close(track_id)

    def finish(self) -> list[CountEvent]:
        for track_id in list(self._open):
            self._close(track_id)
        return self.events

    def _close(self, track_id: int) -> None:
        traj = self._open.pop(track_id)
        if len(traj.points) < self.min_points:
            return
        (sx, sy), (ex, ey) = traj.points[0], traj.points[-1]
        if math.hypot(ex - sx, ey - sy) < self.min_length_px:
            return   # parked or barely moving
        movement = assign_movement(traj.points, self.movements)
        cls = traj.cls.most_common(1)[0][0]
        if movement is None:
            self.unassigned += 1
            self.unassigned_tracks.append(UnassignedTrack(traj.last_frame, track_id, traj.exit_frame,
                                                          traj.points[-1], cls))
            return
        self.events.append(CountEvent(traj.last_frame, movement, CLASS_ID.get(cls, 1), track_id,
                                      traj.exit_frame, traj.points[-1], cls))


def write_counts(events: Iterable[CountEvent], video_id: int, path: Path) -> None:
    """Counts in the challenge's line format (without generation time)."""
    path.write_text("".join(f"{video_id} {e.frame} {e.movement} {e.class_id}\n" for e in events), encoding="utf-8")


EVENT_COLUMNS = ["track_id", "status", "movement", "class_name", "class_id", "frame_last_seen", "frame_roi_exit",
                 "x", "y"]


def write_events(events: Iterable[CountEvent], unassigned: Iterable[UnassignedTrack], path: Path) -> None:
    """Every counted and unassigned trajectory with both time stamps and its last ground point in the ROI.

    counts.txt keeps the historical time stamp (last frame seen); this file lets an evaluation use
    the ROI-exit frame instead and apply its own class rules, from the same run.
    """
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(EVENT_COLUMNS)
        for e in events:
            x, y = e.exit_point or ("", "")
            w.writerow([e.track_id, "counted", e.movement, e.class_name, e.class_id, e.frame,
                        "" if e.exit_frame is None else e.exit_frame, _num(x), _num(y)])
        for u in unassigned:
            x, y = u.exit_point or ("", "")
            w.writerow([u.track_id, "unassigned", "", u.class_name, CLASS_ID.get(u.class_name, 1), u.frame,
                        "" if u.exit_frame is None else u.exit_frame, _num(x), _num(y)])


def _num(v: Any) -> str:
    return "" if v == "" else f"{float(v):.1f}"


def camera_movements(aicity: Any) -> dict[int, list[Point]]:
    """Movement polylines of a camera: inline ``movement_lines`` (hand-digitised) or the JSON file."""
    if aicity is None:
        return {}
    if aicity.movement_lines:
        return {m: list(line) for m, line in aicity.movement_lines.items()}
    return load_movements(aicity.movements) if aicity.movements else {}


def read_counts(path: Path, video_id: int | None = None) -> list[tuple[int, int, int]]:
    """(frame, movement, class_id) per counted vehicle.

    Accepts the submission format (space-separated, optionally with a leading generation time) and
    the AIC21 sample CSV (``video_clip_id,frame_id,movement_id,vehicle_class_id`` with a header).
    """
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.replace(",", " ").split()
        if len(parts) < 4:
            continue
        try:
            vid, frame, movement, cls = (int(float(v)) for v in parts[-4:])
        except ValueError:      # header line
            continue
        if video_id is None or vid == video_id:
            out.append((frame, movement, cls))
    return out


def count_accuracy(predicted: Sequence[tuple[int, int, int]], truth: Sequence[tuple[int, int, int]],
                   n_frames: int, segments: int = 10) -> dict[str, float | dict]:
    """Per (movement, class) total count error and RMSE of counts over ``segments`` equal time segments."""
    keys = sorted({(m, c) for _, m, c in truth} | {(m, c) for _, m, c in predicted})
    seg_len = max(1, math.ceil(n_frames / segments))

    def per_segment(rows, key):
        counts = [0] * segments
        for frame, m, c in rows:
            if (m, c) == key:
                counts[min(segments - 1, frame // seg_len)] += 1
        return counts

    per_key = {}
    total_abs, total_truth, sq, n = 0, 0, 0.0, 0
    for key in keys:
        pred, true = per_segment(predicted, key), per_segment(truth, key)
        p_total, t_total = sum(pred), sum(true)
        total_abs += abs(p_total - t_total)
        total_truth += t_total
        sq += sum((a - b) ** 2 for a, b in zip(pred, true))
        n += segments
        per_key[f"movement_{key[0]}_class_{key[1]}"] = {"predicted": p_total, "truth": t_total}
    return {
        "vehicles_truth": total_truth,
        "vehicles_predicted": len(predicted),
        "total_abs_error": total_abs,
        "relative_abs_error": total_abs / total_truth if total_truth else float("nan"),
        "segment_rmse": math.sqrt(sq / n) if n else float("nan"),
        "per_movement_class": per_key,
    }
