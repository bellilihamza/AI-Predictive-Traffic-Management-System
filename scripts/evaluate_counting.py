"""Compare per-movement vehicle counts of a processed video with the AI City ground truth.

Usage:
    python scripts/evaluate_counting.py experiments/vision/CAM-aicity_cam_1-20260101-120000
    python scripts/evaluate_counting.py <run dir> [<run dir> ...] --segments 10

Reads counts.txt and summary.json written by scripts/process_video.py and the ground-truth file
named in the camera config (``aicity.ground_truth``). Reports, per camera, total counts, the
absolute count error per (movement, class) and an RMSE over equal time segments. This is our
own simplified measure, not the official AI City Challenge score. Writes accuracy.json next to
the counts and prints a markdown table.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import load_config  # noqa: E402
from src.vision.aicity import count_accuracy, read_counts  # noqa: E402
from src.vision.camera import load_camera  # noqa: E402


def evaluate(run_dir: Path, segments: int) -> dict:
    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    cfg = load_config()
    camera = load_camera(summary["camera_config"], cfg.vision)
    if not camera.aicity or not camera.aicity.ground_truth:
        raise SystemExit(f"Camera {camera.name} has no aicity.ground_truth file configured")
    if not camera.aicity.ground_truth.is_file():
        raise SystemExit(f"Ground truth not found: {camera.aicity.ground_truth}")
    if not (run_dir / "counts.txt").is_file():
        raise SystemExit(f"{run_dir} has no counts.txt (camera without movements?)")
    n_frames = summary["frames_decoded"]
    predicted = read_counts(run_dir / "counts.txt")
    truth = [(f, m, c) for f, m, c in read_counts(camera.aicity.ground_truth, camera.aicity.video_id) if f < n_frames]
    result = {"run": run_dir.name, "camera": camera.name, "frames": n_frames,
              "processing_fps": summary.get("processing_fps"), "segments": segments,
              "note": "simplified measure, not the official AI City Challenge score",
              **count_accuracy(predicted, truth, n_frames, segments)}
    (run_dir / "accuracy.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--segments", type=int, default=10)
    args = parser.parse_args()
    results = [evaluate(r, args.segments) for r in args.runs]
    print("| Camera | Frames | Truth | Predicted | Abs. count error | Relative | Segment RMSE | Processing fps |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for r in results:
        print(f"| {r['camera']} | {r['frames']} | {r['vehicles_truth']} | {r['vehicles_predicted']} | "
              f"{r['total_abs_error']} | {r['relative_abs_error']:.1%} | {r['segment_rmse']:.2f} | "
              f"{r['processing_fps']} |")


if __name__ == "__main__":
    main()
