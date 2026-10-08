"""AI City Challenge Track 1 (multi-class multi-movement vehicle counting), 2020 and 2021 editions.

The dataset itself is licensed and never committed; camera configs point to
the files under ``datasets/external/aicity2020/``. This module reads a
camera's annotations and counts vehicles per movement of interest (MOI) with
the usual baseline: when a track ends, its trajectory is assigned to the
movement whose polyline it follows best (direction of travel and distance).

Annotation formats (as distributed for Track 1):

* ROI: text file, one ``x,y`` vertex per line;
* MOI: LabelMe-style JSON, ``{"shapes": [{"label": "movement_1", "points": [[x, y], ...]}, ...]}``;
* counts (submission / ground truth): lines ``video_id frame_id movement_id vehicle_class_id``,
  optionally preceded by a generation time; classes 1 = car, 2 = truck.

The accuracy reported here (per-movement count error and an RMSE over time
segments) is our own simplified measure, not the official challenge score.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from src.errors import ConfigurationError
from src.vision.geometry import Point, ground_point, point_in_polygon, point_polyline_distance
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
    frame: int
    movement: int
    class_id: int
    track_id: int


def assign_movement(trajectory: Sequence[Point], movements: Mapping[int, Sequence[Point]],
                    max_mean_distance: float = 150.0) -> int | None:
    """Movement the trajectory follows best, or None when it matches none.

    Score = (1 - cosine similarity of travel directions) + mean distance of the
    trajectory's start and end to the polyline / ``max_mean_distance``.
    """
    if len(trajectory) < 2:
        return None
    (sx, sy), (ex, ey) = trajectory[0], trajectory[-1]
    tdx, tdy = ex - sx, ey - sy
    tlen = math.hypot(tdx, tdy)
    if tlen == 0:
        return None
    best, best_score = None, math.inf
    for movement, line in movements.items():
        mdx, mdy = line[-1][0] - line[0][0], line[-1][1] - line[0][1]
        mlen = math.hypot(mdx, mdy)
        if mlen == 0:
            continue
        cosine = (tdx * mdx + tdy * mdy) / (tlen * mlen)
        mean_dist = (point_polyline_distance(trajectory[0], line) + point_polyline_distance(trajectory[-1], line)) / 2
        if cosine <= 0 or mean_dist > max_mean_distance:
            continue
        score = (1 - cosine) + mean_dist / max_mean_distance
        if score < best_score:
            best, best_score = movement, score
    return best


@dataclass
class _Trajectory:
    cls: Counter = field(default_factory=Counter)
    points: list = field(default_factory=list)     # ground points inside the ROI
    last_frame: int = 0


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

    def update(self, frame: int, tracks: Iterable[Track]) -> None:
        for track in tracks:
            p = ground_point(track.bbox)
            traj = self._open.setdefault(track.id, _Trajectory())
            traj.last_frame = frame
            traj.cls[track.cls] += 1
            if self.roi is None or point_in_polygon(p, self.roi):
                traj.points.append(p)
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
        if movement is None:
            self.unassigned += 1
            return
        cls = traj.cls.most_common(1)[0][0]
        self.events.append(CountEvent(traj.last_frame, movement, CLASS_ID.get(cls, 1), track_id))


def write_counts(events: Iterable[CountEvent], video_id: int, path: Path) -> None:
    """Counts in the challenge's line format (without generation time)."""
    path.write_text("".join(f"{video_id} {e.frame} {e.movement} {e.class_id}\n" for e in events), encoding="utf-8")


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
