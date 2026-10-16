"""Held-out video guard (src/vision/heldout_guard.py, configs/heldout/guard.yaml). Nothing here decodes video."""

import pytest

from src.config import PROJECT_ROOT
from src.errors import ConfigurationError, HeldOutAccessError
from src.vision.heldout_guard import GUARD_FILE, HeldOutGuard, ProtectedVideo, Release, sha256_of
from src.vision.video_processor import stop_frame

CAM5 = PROJECT_ROOT / "datasets" / "external" / "aicity2021" / "Dataset_A" / "cam_5.mp4"


def test_repository_guard_protects_cam5_after_the_frozen_guard_frame():
    guard = HeldOutGuard.load(GUARD_FILE)
    assert guard.protected == (ProtectedVideo("cam_5.mp4", 427687886, 18000, 9901, "aicity21_cam_5_windows.yaml"),)
    assert guard.releases == ()          # no labels are frozen yet, so nothing is released


def fake_video(tmp_path, name="cam_5.mp4", size=10):
    path = tmp_path / name
    path.write_bytes(b"\0" * size)
    return path


def test_reads_before_the_protected_frames_are_allowed_and_the_rest_refused(tmp_path):
    guard = HeldOutGuard.load(GUARD_FILE)
    video = fake_video(tmp_path)                                   # protected by its name
    assert guard.check(video, 0, 600) is None                     # the scored sample minute
    assert guard.check(video, 6900, 9901) is None                 # the documented plausibility run
    with pytest.raises(HeldOutAccessError, match="frames 9901-9901"):
        guard.check(video, 6900, 9902)                             # one frame too far
    with pytest.raises(HeldOutAccessError, match="no end"):
        guard.check(video, 0, None)                                # to the end of the video
    with pytest.raises(HeldOutAccessError, match="freeze the labels"):
        guard.check(video, 9901, 14202)
    assert guard.check(fake_video(tmp_path, "cam_5_dawn.mp4"), 0, None) is None    # other videos are free
    assert guard.check(video, 9901, None, purpose="labelling") is None              # the labelling tool
    with pytest.raises(ValueError):
        guard.check(video, 0, 10, purpose="debugging")


def test_a_renamed_copy_is_protected_by_its_size(tmp_path):
    guard = HeldOutGuard((ProtectedVideo("cam_5.mp4", 123, 18000, 9901, "w.yaml"),))
    with pytest.raises(HeldOutAccessError):
        guard.check(fake_video(tmp_path, "renamed.mp4", size=123), 0, None)
    assert guard.check(fake_video(tmp_path, "other.mp4", size=124), 0, None) is None


def test_only_a_released_labels_file_opens_the_held_out_frames_up_to_its_bound(tmp_path):
    labels = tmp_path / "labels.csv"
    labels.write_text("window_id,uid\nW01,a\n", encoding="utf-8")
    release = Release(sha256_of(labels), "aicity21_cam_5_windows_W01-W05.yaml", 14202)
    guard = HeldOutGuard((ProtectedVideo("cam_5.mp4", 1, 18000, 9901, "w.yaml"),), (release,))
    video = fake_video(tmp_path)
    assert guard.check(video, 9901, 14202, labels) == release
    with pytest.raises(HeldOutAccessError, match="below 14202"):
        guard.check(video, 9901, 14203, labels)
    other = tmp_path / "other.csv"
    other.write_text("changed after the freeze\n", encoding="utf-8")
    with pytest.raises(HeldOutAccessError, match="not released"):
        guard.check(video, 9901, 14202, other)


def test_guard_file_is_validated(tmp_path):
    heldout = PROJECT_ROOT / "configs" / "heldout"
    with pytest.raises(ConfigurationError, match="missing"):
        HeldOutGuard.load(tmp_path / "guard.yaml")                 # never fail open
    bad = tmp_path / "guard.yaml"
    for name in ("aicity21_cam_5_windows.yaml", "aicity21_cam_5_windows_W01-W05.yaml"):
        (tmp_path / name).write_bytes((heldout / name).read_bytes())
    bad.write_text("protected:\n  - {windows: aicity21_cam_5_windows.yaml, bytes: 1}\n"
                   "releases:\n  - {labels_sha256: abc, windows: aicity21_cam_5_windows_W01-W05.yaml, until_frame: 1}\n",
                   encoding="utf-8")
    with pytest.raises(ConfigurationError, match="64 hex"):
        HeldOutGuard.load(bad)
    bad.write_text("protected: []\nreleases:\n  - {labels_sha256: " + "a" * 64 +
                   ", windows: aicity21_cam_5_windows_W01-W05.yaml, until_frame: 1}\n", encoding="utf-8")
    with pytest.raises(ConfigurationError, match="not protected"):
        HeldOutGuard.load(bad)


@pytest.mark.skipif(not CAM5.is_file(), reason="AIC21 cam_5.mp4 not downloaded")
def test_the_real_cam5_is_recognised_without_opening_it():
    guard = HeldOutGuard.load(GUARD_FILE)
    assert guard.protection(CAM5) is guard.protected[0]
    assert guard.check(CAM5, 6900, 9901) is None
    with pytest.raises(HeldOutAccessError):
        guard.check(CAM5, 9901, 10501)


def test_stop_frame_matches_the_documented_runs():
    assert stop_frame(6900, 300, 10.0) == 9901       # cam_5 frames 6900-9900: 9901 frames decoded
    assert stop_frame(0, 300, 8.0) == 2401           # cam_7 first 5 minutes: 2401 frames decoded
    assert stop_frame(0, 0.5, 10.0) == 11            # the run stops at the state of second 1
    assert stop_frame(303, 30, 10.0, stride=2) == 605
    assert stop_frame(0, None, 10.0) is None and stop_frame(0, 0, 10.0) is None
    assert stop_frame(9901, 430, 10.0) == 14202      # the planned W01-W05 run (guard.yaml comment)
