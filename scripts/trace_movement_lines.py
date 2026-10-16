"""Re-trace a camera's AI City movement lines from tracked vehicles (no ground truth used).

The AIC21 download only shows each movement as a short arrow on a screenshot. This runs YOLO +
ByteTrack over a window of the camera's video, keeps the trajectories the movement counter would
keep (ground points inside the ROI, >= 3 points, >= 30 px), and re-traces every line from the
vehicles that follow it, seeded with the camera's current lines (src.vision.aicity.retrace_movements).

Usage:
    # never trace on frames that are scored: the cam_5 ground-truth sample is frames 0-599 of cam_5.mp4
    python scripts/trace_movement_lines.py --camera aicity21_cam_5 --frames 900:6900
    # reuse the tracks of an earlier run instead of running detection again
    python scripts/trace_movement_lines.py --camera aicity21_cam_5 --tracks experiments/vision/TRACE-.../tracks.json

Writes experiments/vision/TRACE-<camera>-<timestamp>/ (git-ignored: derived from licensed video):
    tracks.json          [frame, track id, class, [x1, y1, x2, y2], confidence] per tracked box
    movement_lines.yaml  the re-traced aicity.movement_lines block, to review and paste into the camera YAML
    overlay.png          current lines (red) and re-traced lines (cyan) on a frame of the window
    summary.json         window, trajectories, member trajectories per movement, which lines changed
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import load_config  # noqa: E402
from src.logging_config import setup_logging  # noqa: E402
from src.vision.aicity import MovementCounter, camera_movements, load_roi, retrace_movements  # noqa: E402
from src.vision.camera import load_camera  # noqa: E402
from src.vision.geometry import ground_point, point_in_polygon  # noqa: E402
from src.vision.video_processor import VideoReader  # noqa: E402


def run_tracker(camera, vision, first: int, last: int) -> list[list]:
    from src.vision.tracker import YoloTracker

    tracker = YoloTracker(vision)
    tracker.reset()
    rows = []
    # bounded read: frames at or after `last` are never decoded (held-out guard, configs/heldout/guard.yaml)
    for index, _, frame in VideoReader(camera.video, camera.fps).frames(0, last):
        if index < first:
            continue
        rows.extend([index, t.id, t.cls, [round(v, 1) for v in t.bbox], round(t.conf, 3)] for t in tracker.update(frame))
    return rows


def trajectories(rows: list[list], roi, counter: MovementCounter) -> list[list]:
    """Ground-point trajectories inside the ROI, filtered like the movement counter."""
    paths = defaultdict(list)
    for _, track_id, _, bbox, _ in rows:
        p = ground_point(tuple(bbox))
        if roi is None or point_in_polygon(p, roi):
            paths[track_id].append(p)
    return [p for p in paths.values()
            if len(p) >= counter.min_points and math.dist(p[0], p[-1]) >= counter.min_length_px]


def draw(camera, frame_index: int, seeds, lines, path: Path) -> None:
    import cv2
    import numpy as np

    _, _, frame = next(VideoReader(camera.video, camera.fps).frames(frame_index, frame_index + 1))
    for colour, group in (((0, 0, 255), seeds), ((255, 255, 0), lines)):
        for movement, line in group.items():
            pts = np.array(line, dtype=np.int32)
            cv2.polylines(frame, [pts], False, colour, 2)
            cv2.arrowedLine(frame, tuple(pts[-2]), tuple(pts[-1]), colour, 2, tipLength=0.3)
            if group is lines:
                cv2.putText(frame, f"m{movement}", tuple(pts[-1]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2)
    cv2.putText(frame, "red = current lines, cyan = re-traced from tracks", (10, frame.shape[0] - 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.imwrite(str(path), frame)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--camera", required=True, help="name in configs/cameras/ or path to a camera YAML")
    parser.add_argument("--frames", default=None, help="window START:END of video frames (default: whole video)")
    parser.add_argument("--tracks", type=Path, default=None, help="tracks.json of an earlier run (skips detection)")
    args = parser.parse_args()

    cfg = load_config()
    setup_logging("WARNING")
    camera = load_camera(args.camera, cfg.vision)
    seeds = camera_movements(camera.aicity)
    if not seeds:
        raise SystemExit(f"Camera {camera.name} has no movement lines to start from")
    roi = load_roi(camera.aicity.roi) if camera.aicity.roi else None
    first, last = (int(v) for v in args.frames.split(":")) if args.frames else (0, 10**9)
    out = cfg.paths.experiments_dir / "vision" / f"TRACE-{camera.name}-{datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)

    if args.tracks:
        rows = [r for r in json.loads(args.tracks.read_text(encoding="utf-8")) if first <= r[0] < last]
    else:
        rows = run_tracker(camera, cfg.vision, first, last)
    (out / "tracks.json").write_text(json.dumps(rows), encoding="utf-8")
    paths = trajectories(rows, roi, MovementCounter(roi, seeds))
    lines, members = retrace_movements(paths, seeds)

    block = "  movement_lines:\n" + "".join(
        f"    {m}: {json.dumps([[int(v) if float(v).is_integer() else v for v in p] for p in lines[m]])}\n"
        for m in sorted(lines))
    (out / "movement_lines.yaml").write_text(block, encoding="utf-8")
    frames = [r[0] for r in rows]
    if frames:
        draw(camera, (min(frames) + max(frames)) // 2, seeds, lines, out / "overlay.png")
    summary = {
        "camera": camera.name, "video": str(camera.video), "model": cfg.vision.model,
        "frames": [min(frames), max(frames)] if frames else None, "trajectories": len(paths),
        "members": members, "retraced": sorted(m for m in lines if lines[m] != seeds[m]),
        "kept": sorted(m for m in lines if lines[m] == seeds[m]),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(block)
    print(f"Outputs in {out}")


if __name__ == "__main__":
    main()
