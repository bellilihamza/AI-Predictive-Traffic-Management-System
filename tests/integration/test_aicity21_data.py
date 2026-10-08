"""AIC21 Track 1 on the real (licensed, git-ignored) files: runs only where they were downloaded.

The dataset is never committed, so in CI and on a fresh clone every test here is skipped.
"""

import json
import subprocess
import sys

import pytest

from src.config import PROJECT_ROOT, load_config
from src.vision.aicity import count_accuracy, read_counts
from src.vision.camera import load_camera

SAMPLE = load_camera("aicity21_cam_5_sample")
needs_ground_truth = pytest.mark.skipif(not SAMPLE.aicity.ground_truth.is_file(),
                                        reason="AIC21 ground-truth sample not downloaded (datasets/external/aicity2021/)")
needs_video = pytest.mark.skipif(not SAMPLE.video.is_file(),
                                 reason="AIC21 cam_5 sample video not downloaded (datasets/external/aicity2021/)")


@needs_ground_truth
def test_ground_truth_sample():
    truth = read_counts(SAMPLE.aicity.ground_truth, SAMPLE.aicity.video_id)
    assert len(truth) == 96                                   # vehicles counted in the 1-minute clip
    assert max(f for f, _, _ in truth) < 600                  # 60 s at 10 fps
    assert {m for _, m, _ in truth} <= set(range(1, 13)) and {c for _, _, c in truth} <= {1, 2}


@pytest.mark.vision
@needs_ground_truth
@needs_video
def test_counting_on_the_ground_truth_sample(tmp_path):
    """Full pipeline (YOLO + ByteTrack + movement counter) on the sample; checks it runs and is scored.

    The accuracy itself is reported in docs/vision.md, not asserted: there is no target to test against.
    """
    run = subprocess.run([sys.executable, "scripts/process_video.py", "--camera", "aicity21_cam_5_sample"],
                         cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=3600)
    assert run.returncode == 0, run.stderr[-2000:]
    out = PROJECT_ROOT / run.stdout.strip().splitlines()[-1].removeprefix("Outputs in ").strip()
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    predicted = read_counts(out / "counts.txt")
    truth = read_counts(SAMPLE.aicity.ground_truth, SAMPLE.aicity.video_id)
    acc = count_accuracy(predicted, truth, summary["frames_decoded"])
    assert summary["frames_decoded"] == 600 and acc["vehicles_truth"] == 96
    assert acc["vehicles_predicted"] > 0
    assert load_config().vision.model in summary["model"]
