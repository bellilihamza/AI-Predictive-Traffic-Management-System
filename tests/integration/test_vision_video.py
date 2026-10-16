"""Video pipeline end to end on a small synthetic video (needs OpenCV; YOLO only in the last test)."""

from pathlib import Path

import numpy as np
import pytest

from src.config import VisionConfig, load_config
from src.control.adaptive import AdaptiveController
from src.control.safety import validate_sequence
from src.errors import ConfigurationError, HeldOutAccessError, VideoReadError, VisionModelUnavailableError
from src.traffic.aggregation import MinuteAggregator
from src.traffic.state import Direction, SignalPhase
from src.vision.camera import parse_camera
from src.vision.heldout_guard import HeldOutGuard, ProtectedVideo
from src.vision.tracker import Track
from src.vision.video_processor import ShadowSignal, VideoReader, VideoTrafficSource

pytestmark = pytest.mark.vision
CFG = load_config(env={})


def adaptive_shadow() -> ShadowSignal:
    return ShadowSignal(AdaptiveController(CFG.controllers.adaptive, CFG.signal), "adaptive", CFG.signal)

FPS = 10
W, H = 400, 400


def write_video(path: Path, seconds: int = 90) -> None:
    """A white car (20x20) drives down the north approach, waits 40 s before the stop line, then leaves."""
    import cv2

    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), FPS, (W, H))
    for i in range(seconds * FPS):
        t = i / FPS
        frame = np.zeros((H, W, 3), dtype=np.uint8)
        if t < 10:
            y = 20 + 13 * t           # 13 px/s = 6.5 m/s with 0.5 m/px
        elif t < 50:
            y = 150                   # waiting at the stop line
        else:
            y = 150 + 20 * (t - 50)   # leaves through the junction
        if y < H + 20:
            cv2.rectangle(frame, (165, int(y) - 20), (185, int(y)), (255, 255, 255), -1)
        writer.write(frame)
    writer.release()


class BlobTracker:
    """Stands in for YOLO + ByteTrack: one white blob = vehicle 1."""

    def reset(self) -> None:
        pass

    def update(self, frame) -> list[Track]:
        ys, xs = np.nonzero(frame[:, :, 0] > 200)
        if len(xs) == 0:
            return []
        return [Track(1, "car", (float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())))]


CAMERA = {
    "intersection_id": "CAM1", "start_time": "2020-04-01T08:00:00", "metres_per_pixel": 0.5,
    "approaches": {"north": {"polygon": [[150, 0], [200, 0], [200, 155], [150, 155]],
                             "stop_line": [[150, 155], [200, 155]], "capacity": 10}},
}


def test_video_to_traffic_states(tmp_path):
    video = tmp_path / "synthetic.avi"
    write_video(video)
    camera = parse_camera({**CAMERA, "video": str(video)}, "synthetic")
    shadow = adaptive_shadow()
    source = VideoTrafficSource(camera, VisionConfig(), BlobTracker(), shadow)
    states = list(source.states())

    assert len(states) == 89 and all(s.source == "CAMERA" for s in states)
    assert states[0].timestamp == "2020-04-01T08:00:01"
    assert states[0].metadata["signal_observed"] is False
    assert states[0].metadata["observed_directions"] == ["north"]
    north = [s.intersection()[Direction.NORTH] for s in states]
    assert sum(n.arrivals for n in north) == 1 and sum(n.throughput for n in north) == 1
    assert north[30].queue_length == 1 and north[30].vehicle_count == 1      # waiting at t = 31 s
    assert north[30].waiting_time > 15
    assert north[5].queue_length == 0 and north[5].average_speed > 3        # moving at t = 6 s
    assert north[70].vehicle_count == 0                                      # gone after crossing
    assert source.stats.frames_processed == 900

    # The shadow controller reacts to the camera queue, through the safety layer only.
    validate_sequence([SignalPhase.NS_GREEN] + [SignalPhase(a["phase"]) for a in shadow.actions])
    assert all(a["advisory"] for a in shadow.actions)
    # The same minute aggregation as for SUMO works on camera states.
    agg = MinuteAggregator("CAM1")
    rows = [r for s in states for r in agg.add(s)]
    assert {r["direction"] for r in rows} == {d.value for d in Direction}
    assert sum(r["arrivals"] for r in rows if r["direction"] == "north") == 1


def test_frame_stride(tmp_path):
    video = tmp_path / "synthetic.avi"
    write_video(video, seconds=12)
    camera = parse_camera({**CAMERA, "video": str(video)}, "synthetic")
    shadow = adaptive_shadow()
    source = VideoTrafficSource(camera, VisionConfig(frame_stride=5), BlobTracker(), shadow)
    states = list(source.states())
    assert source.stats.frames_processed == 24 and len(states) == 11
    assert sum(s.intersection()[Direction.NORTH].arrivals for s in states) == 1


def test_start_frame(tmp_path):
    """Start at frame 300 (30 s): times stay those of the video, the shadow signal starts there too."""
    video = tmp_path / "synthetic.avi"
    write_video(video)
    camera = parse_camera({**CAMERA, "video": str(video)}, "synthetic")
    shadow = adaptive_shadow()
    source = VideoTrafficSource(camera, VisionConfig(), BlobTracker(), shadow, start_frame=300)
    states = list(source.states())

    assert source.start_seconds == 30 and source.stats.frames_processed == 600 and len(states) == 59
    assert states[0].sim_time == 31 and states[0].timestamp == "2020-04-01T08:00:31"
    assert states[0].metadata["frame"] == 310
    north = [s.intersection()[Direction.NORTH] for s in states]
    assert sum(n.arrivals for n in north) == 1 and sum(n.throughput for n in north) == 1   # the waiting car
    assert north[0].queue_length == 1
    # the shadow's first green starts at 30 s, not at 0 (else max green would end it at 60 s)
    assert not [a for a in shadow.actions if a["action"] == "max_green" and a["t"] < 30 + CFG.signal.max_green]
    assert all(a["t"] >= 30 + CFG.signal.min_green for a in shadow.actions)
    validate_sequence([SignalPhase.NS_GREEN] + [SignalPhase(a["phase"]) for a in shadow.actions])


def test_start_frame_with_stride(tmp_path):
    """The stride counts from the start frame."""
    video = tmp_path / "synthetic.avi"
    write_video(video, seconds=40)
    camera = parse_camera({**CAMERA, "video": str(video)}, "synthetic")
    seen = []
    source = VideoTrafficSource(camera, VisionConfig(frame_stride=5), BlobTracker(), adaptive_shadow(),
                                on_frame=lambda i, t, frame, tracks: seen.append(i), start_frame=303)
    list(source.states())
    assert seen[:3] == [303, 308, 313] and seen[-1] == 398 and source.stats.frames_processed == 20


def test_start_frame_out_of_range(tmp_path):
    video = tmp_path / "synthetic.avi"
    write_video(video, seconds=2)
    camera = parse_camera({**CAMERA, "video": str(video)}, "synthetic")
    with pytest.raises(VideoReadError, match="cannot start at frame 20"):
        list(VideoTrafficSource(camera, VisionConfig(), BlobTracker(), adaptive_shadow(), start_frame=20).states())
    with pytest.raises(ConfigurationError):
        VideoTrafficSource(camera, VisionConfig(), BlobTracker(), adaptive_shadow(), start_frame=-1)


def test_reader_never_decodes_past_stop_or_protected_frames(tmp_path):
    """Held-out guard (configs/heldout/guard.yaml): here the synthetic clip is protected from frame 20."""
    video = tmp_path / "synthetic.avi"
    write_video(video, seconds=4)                                       # 40 frames
    guard = HeldOutGuard((ProtectedVideo("synthetic.avi", 1, 40, 20, "test windows"),))
    reader = VideoReader(video, guard=guard)
    assert [i for i, _, _ in reader.frames(0, 20)] == list(range(20))
    assert reader.decoded == 20                                         # frame 20 was never decoded
    for start, stop in ((0, None), (15, 25), (20, 30)):
        reader = VideoReader(video, guard=guard)
        with pytest.raises(HeldOutAccessError):
            next(reader.frames(start, stop))
        assert reader.decoded == 0                                      # refused before decoding anything
    assert len(list(VideoReader(video, purpose="labelling", guard=guard).frames(15, 25))) == 10
    with pytest.raises(ValueError):
        next(VideoReader(video).frames(10, 10))


@pytest.mark.parametrize("start, stride", [(0, 1), (33, 1), (33, 2)])
def test_max_seconds_bound_changes_no_output(tmp_path, start, stride):
    """The source stops at the state 30 s after the start, and its reader bound (stop_frame) lies past
    the last frame that state needs: same states, same frames decoded as a consumer stopping itself."""
    video = tmp_path / "synthetic.avi"
    write_video(video, seconds=40)
    camera = parse_camera({**CAMERA, "video": str(video)}, "synthetic")

    def run(max_seconds):
        source = VideoTrafficSource(camera, VisionConfig(frame_stride=stride), BlobTracker(), adaptive_shadow(),
                                    start_frame=start, max_seconds=max_seconds)
        states, out = source.states(), []
        for state in states:
            out.append(state.to_dict())
            if state.sim_time - source.start_seconds >= 30 - 1e-6:
                break
        states.close()
        return out, source.stats.frames_decoded

    unbounded, bounded = run(None), run(30)
    assert bounded == unbounded and len(bounded[0]) == 30     # also from frame 33 = 3.3 s: exactly 30 states


def test_process_video_refuses_a_protected_video_before_writing_anything(tmp_path):
    import subprocess
    import sys

    import yaml

    from src.config import PROJECT_ROOT

    clip = tmp_path / "synthetic.avi"
    write_video(clip, seconds=2)
    video = clip.rename(tmp_path / "cam_5.mp4")                         # protected by its name
    camera = tmp_path / "camera.yaml"
    camera.write_text(yaml.safe_dump({**CAMERA, "video": str(video)}), encoding="utf-8")
    runs = PROJECT_ROOT / "experiments" / "vision"
    before = set(runs.iterdir()) if runs.is_dir() else set()
    done = subprocess.run([sys.executable, str(PROJECT_ROOT / "scripts" / "process_video.py"), "--camera", str(camera)],
                          capture_output=True, text=True, cwd=PROJECT_ROOT)
    assert done.returncode != 0 and "Refused" in done.stderr and "held out" in done.stderr
    assert (set(runs.iterdir()) if runs.is_dir() else set()) == before  # no run folder was created


def test_unreadable_videos_raise(tmp_path):
    with pytest.raises(VideoReadError, match="not found"):
        VideoReader(tmp_path / "missing.mp4")
    broken = tmp_path / "broken.mp4"
    broken.write_bytes(b"\x00\x00\x00\x18ftypmp42 this is not a video")
    with pytest.raises(VideoReadError):
        reader = VideoReader(broken, fps=10)
        list(reader.frames())


def test_missing_weights_raise(tmp_path):
    from src.vision.detector import YoloDetector

    with pytest.raises(VisionModelUnavailableError):
        YoloDetector(VisionConfig(model=str(tmp_path / "no_such_weights.pt")))


def test_yolo_detects_vehicles_on_sample_image():
    """Real YOLO (weights fetched on first use) on the street photo shipped with ultralytics."""
    from ultralytics.utils import ASSETS

    from src.vision.detector import YoloDetector

    try:
        detector = YoloDetector(VisionConfig())
    except VisionModelUnavailableError as exc:
        pytest.skip(f"YOLO weights not available offline: {exc}")
    detections = detector.detect(str(ASSETS / "bus.jpg"))
    assert any(d.cls == "bus" and d.conf > 0.5 for d in detections)
    assert all(d.cls in ("car", "motorcycle", "bus", "truck") for d in detections)


def test_yolo_tracker_keeps_ids_on_a_moving_image():
    """Real YOLO + ByteTrack on 15 frames of the sample photo shifted 4 px per frame."""
    import cv2
    from ultralytics.utils import ASSETS

    from src.vision.tracker import YoloTracker

    try:
        tracker = YoloTracker(VisionConfig())
    except VisionModelUnavailableError as exc:
        pytest.skip(f"YOLO weights not available offline: {exc}")
    image = cv2.imread(str(ASSETS / "bus.jpg"))
    tracker.reset()
    frames = [np.roll(image, 4 * i, axis=1) for i in range(15)]
    per_frame = [tracker.update(f) for f in frames]
    buses = [[t.id for t in tracks if t.cls == "bus"] for tracks in per_frame[2:]]
    assert all(len(ids) == 1 for ids in buses) and len({ids[0] for ids in buses}) == 1   # one stable id
    tracker.reset()
    tracker.update(frames[0])   # a reset tracker starts afresh without error
