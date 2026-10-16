"""Recorded video -> YOLO + ByteTrack -> approach zones -> TrafficState stream (milestone 4).

Usage:
    # check the camera's zones on the first frame (writes reference.png, no detection)
    python scripts/process_video.py --camera aicity_cam_1 --reference-frame
    # same, drawn on an image of the same view (e.g. the dataset's screenshot) instead of the video
    python scripts/process_video.py --camera aicity21_cam_5 --reference-image <screenshot.jpg>
    # full run: per-second states, minute rows, shadow-controller actions, AI City counts
    python scripts/process_video.py --camera aicity_cam_1 --controller adaptive --annotate
    python scripts/process_video.py --camera aicity_cam_1 --max-seconds 120 --store
    # another detector or frame stride than configs/default.yaml (vision.model / vision.frame_stride)
    python scripts/process_video.py --camera aicity_cam_1 --model yolo11s.pt --frame-stride 2
    # on a GPU (e.g. Colab) instead of vision.device
    python scripts/process_video.py --camera aicity_cam_1 --device cuda
    # part of a video: 5 minutes from frame 6900 (frame numbers and times stay those of the whole video)
    python scripts/process_video.py --camera aicity21_cam_5 --start-frame 6900 --max-seconds 300
    # the one released held-out run (docs/vision.md §6.8; release recorded in configs/heldout/guard.yaml)
    python scripts/process_video.py --camera <held-out camera YAML> --start-frame 9901 --max-seconds 430 \
        --heldout-labels <frozen labels CSV>

Held-out frames (cam_5 frames 9901-17999) are refused before anything is decoded unless a release
in configs/heldout/guard.yaml matches --heldout-labels; a run on such a video needs --max-seconds.

Writes experiments/vision/<camera>-<timestamp>/ (git-ignored: derived from licensed video):
    states.jsonl        one TrafficState per second (source CAMERA)
    minutes.csv         one-minute rows per approach (same aggregation as the SUMO history)
    shadow_actions.csv  signal changes the shadow controller would have made (ADVISORY ONLY)
    counts.txt          per-movement counts in AI City Track 1 format (when the camera has movements)
    events.csv          every counted / unassigned trajectory: both time stamps (last seen, ROI exit),
                        class name, last ground point in the ROI (for windowed evaluation)
    summary.json        frames, processing speed, totals, labels
    annotated.mp4       with --annotate: zones, boxes and track ids for checking by eye
--store also writes the run and its minute rows to datasets/traffic_camera.db (source CAMERA).

The real signal in the video is not observed or controlled: the shadow controller's decisions
are advisory and never sent anywhere.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import AppConfig, load_config, vision_overrides  # noqa: E402
from src.errors import ConfigurationError, HeldOutAccessError  # noqa: E402
from src.logging_config import setup_logging  # noqa: E402
from src.simulation.scenario_runner import build_controller  # noqa: E402
from src.traffic.aggregation import MinuteAggregator  # noqa: E402
from src.traffic.state import Direction  # noqa: E402
from src.vision.aicity import MovementCounter, camera_movements, load_roi, write_counts, write_events  # noqa: E402
from src.vision.camera import CameraConfig, load_camera  # noqa: E402
from src.vision.heldout_guard import load_guard  # noqa: E402
from src.vision.video_processor import ShadowSignal, VideoReader, VideoTrafficSource, stop_frame  # noqa: E402

SHADOW_NOTE = "shadow control is advisory only: the real signal in the video was not observed or controlled"
DIRECTION_BGR = {Direction.NORTH: (214, 120, 42), Direction.SOUTH: (52, 104, 235),
                 Direction.EAST: (122, 175, 27), Direction.WEST: (0, 161, 237)}   # series-1..4 of the dashboard
MOVEMENT_BGR = (255, 255, 0)   # cyan: stands out from the red arrows of the AI City screenshots


def draw_zones(frame, camera: CameraConfig, movements=None) -> None:
    import cv2
    import numpy as np

    for d, zone in camera.approaches.items():
        pts = np.array(zone.polygon, dtype=np.int32)
        cv2.polylines(frame, [pts], True, DIRECTION_BGR[d], 2)
        cv2.putText(frame, d.value, tuple(pts[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, DIRECTION_BGR[d], 2)
        if zone.stop_line:
            a, b = (tuple(int(v) for v in p) for p in zone.stop_line)
            cv2.line(frame, a, b, (255, 255, 255), 2)
    for movement, line in (movements or {}).items():
        pts = np.array(line, dtype=np.int32)
        cv2.polylines(frame, [pts], False, MOVEMENT_BGR, 2)
        cv2.arrowedLine(frame, tuple(pts[-2]), tuple(pts[-1]), MOVEMENT_BGR, 2, tipLength=0.3)
        cv2.putText(frame, f"m{movement}", tuple(pts[-1]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, MOVEMENT_BGR, 2)


def reference_frame(camera: CameraConfig, out: Path, movements=None, image: Path | None = None) -> Path:
    import cv2

    if image is not None:
        frame = cv2.imread(str(image))
        if frame is None:
            raise SystemExit(f"Cannot read image {image}")
    else:
        reader = VideoReader(camera.video, camera.fps)
        _, _, frame = next(reader.frames(0, 1))     # decodes frame 0 only
    draw_zones(frame, camera, movements)
    path = out / "reference.png"
    cv2.imwrite(str(path), frame)
    return path


def make_controller(name: str, cfg: AppConfig):
    if name not in ("fixed", "adaptive"):
        raise SystemExit("--controller must be fixed or adaptive (forecasting models were trained on SUMO data)")
    return build_controller(name, cfg)


def store(cfg: AppConfig, run_id: str, camera: CameraConfig, controller: str, rows: list[dict], seconds: float,
          summary: dict) -> str:
    from src.database.database import get_engine, init_db
    from src.database.repository import TrafficRepository

    engine = get_engine(None, "camera")
    init_db(engine)
    repo = TrafficRepository(engine)
    repo.ensure_intersection(camera.intersection_id, f"Camera {camera.name}: {camera.description}",
                             {"camera": camera.name, "observed_directions": [d.value for d in camera.observed]})
    repo.save_run({"id": run_id, "purpose": "camera", "scenario": camera.name, "day_type": None,
                   "start_time": camera.start_time, "duration_s": seconds, "controller": f"shadow:{controller}",
                   "seed": 0, "model_version": None, "source": "CAMERA", "is_synthetic": False,
                   "metrics": {k: v for k, v in summary.items() if isinstance(v, (int, float))}}, replace=True)
    repo.add_observations({**r, "run_id": run_id, "source": "CAMERA"} for r in rows)
    return str(engine.url)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--camera", required=True, help="name in configs/cameras/ or path to a camera YAML")
    parser.add_argument("--controller", default="adaptive", help="shadow controller: fixed | adaptive")
    parser.add_argument("--reference-frame", action="store_true", help="only draw the zones on the first frame")
    parser.add_argument("--reference-image", type=Path, default=None,
                        help="like --reference-frame, but draw on this image of the same view")
    parser.add_argument("--annotate", action="store_true", help="also write annotated.mp4")
    parser.add_argument("--max-seconds", type=float, default=None,
                        help="stop after this much video (counted from --start-frame)")
    parser.add_argument("--start-frame", type=int, default=0,
                        help="first frame to process; earlier frames are decoded and skipped")
    parser.add_argument("--store", action="store_true", help="store minute rows in datasets/traffic_camera.db")
    parser.add_argument("--model", default=None, help="YOLO weights instead of vision.model (e.g. yolo11s.pt)")
    parser.add_argument("--frame-stride", type=int, default=None,
                        help="process every n-th frame instead of vision.frame_stride")
    parser.add_argument("--device", default=None,
                        help="inference device instead of vision.device (cpu, cuda, 0, cuda:0, mps, ...)")
    parser.add_argument("--heldout-labels", type=Path, default=None,
                        help="frozen labels file of the released held-out run (configs/heldout/guard.yaml)")
    args = parser.parse_args()
    if args.start_frame < 0:
        raise SystemExit(f"--start-frame must be >= 0, got {args.start_frame}")

    cfg = load_config()
    try:
        cfg = dataclasses.replace(cfg, vision=vision_overrides(cfg.vision, model=args.model,
                                                               frame_stride=args.frame_stride,
                                                               device=args.device))
    except ConfigurationError as exc:
        raise SystemExit(str(exc)) from exc
    setup_logging("WARNING")
    camera = load_camera(args.camera, cfg.vision)
    movements = camera_movements(camera.aicity) or None
    roi = load_roi(camera.aicity.roi) if camera.aicity and camera.aicity.roi else None
    if not (args.reference_frame or args.reference_image):
        # Held-out guard before any output or decoding (the reader checks again when it starts).
        probe = VideoReader(camera.video, camera.fps)      # opens the file for its frame rate only
        probe.close()
        stop = stop_frame(args.start_frame, args.max_seconds, probe.fps, cfg.vision.frame_stride)
        try:
            load_guard().check(camera.video, args.start_frame, stop, args.heldout_labels)
        except HeldOutAccessError as exc:
            raise SystemExit(f"Refused: {exc}") from exc
    run_id = f"CAM-{camera.name}-{datetime.now():%Y%m%d-%H%M%S}"
    out = cfg.paths.experiments_dir / "vision" / run_id
    out.mkdir(parents=True, exist_ok=True)

    if args.reference_frame or args.reference_image:
        path = reference_frame(camera, out, movements, args.reference_image)
        print(f"Zones drawn on {args.reference_image or 'the first frame'}: {path}")
        return

    from src.vision.tracker import YoloTracker

    tracker = YoloTracker(cfg.vision)
    shadow = ShadowSignal(make_controller(args.controller, cfg), args.controller, cfg.signal)
    counter = MovementCounter(roi, movements) if movements else None

    writer = None
    if args.annotate:
        import cv2

        reader = VideoReader(camera.video, camera.fps)
        writer = cv2.VideoWriter(str(out / "annotated.mp4"), cv2.VideoWriter_fourcc(*"mp4v"),
                                 reader.fps / max(1, cfg.vision.frame_stride), (reader.width, reader.height))

        def on_frame(index, t, frame, tracks):
            draw_zones(frame, camera, movements)
            for tr in tracks:
                x1, y1, x2, y2 = (int(v) for v in tr.bbox)
                label = f"{tr.id} {tr.cls}"
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 4)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 2)
                cv2.putText(frame, label, (x1, max(12, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 4)
                cv2.putText(frame, label, (x1, max(12, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(frame, f"t={t:6.1f}s  shadow {shadow.phase.value} (advisory)", (10, 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            writer.write(frame)
    else:
        on_frame = None

    source = VideoTrafficSource(camera, cfg.vision, tracker, shadow, counter, on_frame, start_frame=args.start_frame,
                                max_seconds=args.max_seconds, heldout_labels=args.heldout_labels)
    aggregator = MinuteAggregator(camera.intersection_id)
    observed = {d.value for d in camera.observed}
    rows: list[dict] = []
    seconds = 0.0
    states = source.states()
    with (out / "states.jsonl").open("w", encoding="utf-8") as f:
        for state in states:
            f.write(json.dumps({**state.to_dict(), "metadata": dict(state.metadata),
                                "phase": state.intersection().signal_phase.value}) + "\n")
            rows.extend(r for r in aggregator.add(state) if r["direction"] in observed)
            seconds = state.sim_time - source.start_seconds
            if args.max_seconds and seconds >= args.max_seconds:
                break
    states.close()   # releases the video and finishes the movement counter
    rows.extend(r for r in aggregator.flush() if r["samples"] >= 30 and r["direction"] in observed)
    if writer is not None:
        writer.release()

    with (out / "minutes.csv").open("w", newline="", encoding="utf-8") as f:
        if rows:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    with (out / "shadow_actions.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["t", "timestamp", "phase", "previous_phase", "action", "controller_type",
                                          "advisory"])
        w.writeheader()
        w.writerows(shadow.actions)
    if counter is not None:
        write_counts(counter.events, camera.aicity.video_id or 0, out / "counts.txt")
        write_events(counter.events, counter.unassigned_tracks, out / "events.csv")

    stats = source.stats
    summary = {
        "run_id": run_id, "camera": camera.name, "video": str(camera.video),
        "camera_config": str(Path(args.camera).resolve()) if Path(args.camera).suffix
        else str(cfg.vision.cameras_dir / f"{args.camera}.yaml"), "data_label": camera.data_label, "shadow_note": SHADOW_NOTE,
        "model": cfg.vision.model, "device": cfg.vision.device, "tracker": cfg.vision.tracker,
        "nested_box_suppression": cfg.vision.nested_box_suppression, "shadow_controller": args.controller,
        "start_frame": args.start_frame, "start_seconds": source.start_seconds,
        "video_seconds": seconds, "fps_video": stats.fps_video, "frames_decoded": stats.frames_decoded,
        "frames_processed": stats.frames_processed, "frame_stride": cfg.vision.frame_stride,
        "processing_seconds": round(stats.processing_seconds, 1),
        "processing_fps": round(stats.frames_processed / stats.processing_seconds, 2) if stats.processing_seconds else None,
        "tracks": len(stats.tracks_seen),
        "arrivals": {d: sum(r["arrivals"] for r in rows if r["direction"] == d) for d in sorted(observed)},
        "counted_vehicles": len(counter.events) if counter else None,
        "unassigned_tracks": counter.unassigned if counter else None,
        "shadow_signal_changes": len(shadow.actions),
    }
    if source.release is not None:   # the held-out run: which release allowed it
        summary["heldout_release"] = dataclasses.asdict(source.release)
    if args.store:
        summary["database"] = store(cfg, run_id, camera, args.controller, rows, seconds, summary)
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Outputs in {out}")


if __name__ == "__main__":
    main()
