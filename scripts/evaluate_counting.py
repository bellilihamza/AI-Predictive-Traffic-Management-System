"""Compare per-movement vehicle counts of a processed video with the AI City ground truth.

Usage:
    python scripts/evaluate_counting.py experiments/vision/CAM-aicity_cam_1-20260101-120000
    python scripts/evaluate_counting.py <run dir> [<run dir> ...] --segments 10
    # held-out windows (docs/vision.md §6.8): labels per window, predictions from the run's events.csv
    python scripts/evaluate_counting.py <run dir> --windows configs/heldout/aicity21_cam_5_windows.yaml \
        --labels <labels.csv> --event roi_exit --exclude-motorcycles

Reads counts.txt and summary.json written by scripts/process_video.py and the ground-truth file
named in the camera config (``aicity.ground_truth``). Reports, per camera, total counts, the
absolute count error per (movement, class) and an RMSE over equal time segments. This is our
own simplified measure, not the official AI City Challenge score. Writes accuracy.json next to
the counts and prints a markdown table.

With --windows, scores each predeclared window separately (signed bias, approach / movement / class
errors, 6-s bin errors, unassigned rate, movement confusion from matched vehicles) plus pooled
results and window-level bootstrap intervals, and writes heldout_<event>[...].json and .md into the
run folder. Windows the run did not process are reported, never dropped.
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
from src.vision.heldout import EVENTS, load_windows, read_events, read_labels, score  # noqa: E402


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


def _pct(v: float | None) -> str:
    return "–" if v is None else f"{v:+.1%}"


def _abs_pct(v: float | None) -> str:
    return "–" if v is None else f"{v:.1%}"


def heldout_report(result: dict, run: str, labels: Path, tag: str) -> str:
    lines = [f"# Held-out counting, {run} ({tag})", "",
             f"Labels `{labels}`. Simplified measure, not the official AI City score. "
             f"{result['segments_per_window']} bins per window.", "",
             "| Window | Frames | Truth | Pred | Bias | Rel. bias | Approach Σ\\|err\\| | Movement×class Σ\\|err\\| "
             "| Bin MAE | Bin RMSE | Unassigned (rate) | Matched | Near-edge truth / pred |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in result["windows"]:
        lines.append(f"| {r['window']} | {r['start']}–{r['end'] - 1} | {r['truth']} | {r['pred']} | {r['bias']:+d} | "
                     f"{_pct(r['rel_bias'])} | {r['approach_abs_error']} | {r['movement_class_abs_error']} "
                     f"({_abs_pct(r['movement_class_rel_error'])}) | {r['bin_mae']:.2f} | "
                     f"{r['bin_rmse']:.2f} | {r['unassigned']} ({_abs_pct(r['unassigned_rate'])}) | {r['matched']} | "
                     f"{r['near_boundary_truth']} / {r['near_boundary_pred']} |")
    for s in result["skipped"]:
        lines.append(f"| {s['window']} | NOT SCORED: {s['reason']} | | | | | | | | | | | |")
    p = result["pooled"]
    if p:
        ci = result["bootstrap"]["metrics"]

        def band(m: str, signed: bool) -> str:
            f = _pct if signed else _abs_pct
            return f"{f(ci[m]['low'])} … {f(ci[m]['high'])}"

        lines += ["", f"**Pooled over {p['windows']} windows:** truth {p['truth']}, predicted {p['pred']}, "
                  f"bias {p['bias']:+d} ({_pct(p['rel_bias'])}, 95 % bootstrap {band('rel_bias', True)}); "
                  f"approach Σ|err| {p['approach_abs_error']} ({_abs_pct(p['approach_rel_error'])}, "
                  f"{band('approach_rel_error', False)}); movement×class Σ|err| over windows "
                  f"{p['movement_class_abs_error_sum_of_windows']} "
                  f"({_abs_pct(p['movement_class_rel_error_sum_of_windows'])}, "
                  f"{band('movement_class_rel_error_sum_of_windows', False)}); unassigned rate "
                  f"{_abs_pct(p['unassigned_rate'])} ({band('unassigned_rate', False)}); bin MAE {p['bin_mae']:.2f}, "
                  f"bin RMSE {p['bin_rmse']:.2f} vehicles per bin.",
                  "", f"Bootstrap: {result['bootstrap']['resamples']} resamples of whole windows, seed "
                  f"{result['bootstrap']['seed']}; describes this camera and session only.",
                  f"Two-wheelers logged (not counted): {result['two_wheelers_logged']}. "
                  f"Labels outside their window: {len(result['labels_outside_their_window'])}."]
    return "\n".join(lines) + "\n"


def evaluate_windows(run_dir: Path, windows_path: Path, labels_path: Path, event: str, exclude_motorcycles: bool,
                     exclude_flagged: bool, segments: int, bootstrap_n: int) -> dict:
    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    camera = load_camera(summary["camera_config"], load_config().vision)
    if not (run_dir / "events.csv").is_file():
        raise SystemExit(f"{run_dir} has no events.csv (run made before it was written): re-run process_video.py")
    windows = load_windows(windows_path)
    labels = read_labels(labels_path)
    ids = {r.video_id for r in labels}
    if camera.aicity and camera.aicity.video_id is not None and ids - {camera.aicity.video_id}:
        raise SystemExit(f"Labels use video ids {sorted(ids)}, camera {camera.name} is {camera.aicity.video_id}")
    pred, unassigned = read_events(run_dir / "events.csv", event, exclude_motorcycles)
    approach = {m: d.value for m, d in (camera.aicity.movement_approach if camera.aicity else {}).items()}
    covered = (int(summary.get("start_frame", 0)), int(summary["frames_decoded"]))
    result = score(windows, pred, unassigned, labels, approach, covered, segments, exclude_flagged, bootstrap_n)
    result.update({"run": run_dir.name, "camera": camera.name, "event": event,
                   "exclude_motorcycles": exclude_motorcycles, "labels": str(labels_path),
                   "windows_file": str(windows_path), "covered_frames": list(covered),
                   "note": "simplified measure, not the official AI City Challenge score"})
    tag = event + ("_nomoto" if exclude_motorcycles else "") + ("_noflagged" if exclude_flagged else "")
    (run_dir / f"heldout_{tag}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    report = heldout_report(result, run_dir.name, labels_path, tag)
    (run_dir / f"heldout_{tag}.md").write_text(report, encoding="utf-8")
    print(report)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--segments", type=int, default=10, help="equal time bins per clip (or per window)")
    parser.add_argument("--windows", type=Path, default=None, help="predeclared windows file (held-out mode)")
    parser.add_argument("--labels", type=Path, default=None, help="held-out labels CSV (src/vision/heldout.py)")
    parser.add_argument("--event", choices=EVENTS, default="roi_exit",
                        help="prediction time stamp: ROI exit (default) or last frame seen (as in counts.txt)")
    parser.add_argument("--exclude-motorcycles", action="store_true", help="do not count two-wheeler tracks")
    parser.add_argument("--exclude-flagged", action="store_true",
                        help="secondary result: drop flagged labels and the predictions matched to them")
    parser.add_argument("--bootstrap", type=int, default=10_000, help="window-level bootstrap resamples")
    args = parser.parse_args()
    if args.windows or args.labels:
        if not (args.windows and args.labels):
            raise SystemExit("--windows and --labels go together")
        for r in args.runs:
            evaluate_windows(r, args.windows, args.labels, args.event, args.exclude_motorcycles,
                             args.exclude_flagged, args.segments, args.bootstrap)
        return
    results = [evaluate(r, args.segments) for r in args.runs]
    print("| Camera | Frames | Truth | Predicted | Abs. count error | Relative | Segment RMSE | Processing fps |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for r in results:
        print(f"| {r['camera']} | {r['frames']} | {r['vehicles_truth']} | {r['vehicles_predicted']} | "
              f"{r['total_abs_error']} | {r['relative_abs_error']:.1%} | {r['segment_rmse']:.2f} | "
              f"{r['processing_fps']} |")


if __name__ == "__main__":
    main()
