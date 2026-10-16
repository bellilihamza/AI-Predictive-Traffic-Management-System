"""Recorded video -> TrafficState stream (source CAMERA), one state per second of video.

The signal of a recorded video is not observed, and this system must never
control a real light. The stream therefore carries a **shadow** signal: a
controller and the usual SafetyLayer decide on the camera states as if they
controlled the junction. Their decisions are advisory only; every state is
marked ``signal_observed: false``.
"""

from __future__ import annotations

import logging
import math
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path
from typing import Any, Callable, Iterator

from src.config import SignalConfig, VisionConfig
from src.control.base import TrafficController
from src.control.safety import SafetyLayer, SignalUpdate
from src.errors import ConfigurationError, VideoReadError, VisionModelUnavailableError
from src.traffic.state import Direction, IntersectionState, TrafficState
from src.vision.aicity import MovementCounter
from src.vision.camera import CameraConfig
from src.vision.heldout_guard import HeldOutGuard, Release, load_guard
from src.vision.lane_mapper import ZoneMapper
from src.vision.tracker import Track, Tracker

logger = logging.getLogger(__name__)


def _cv2():
    try:
        import cv2
    except ImportError as exc:
        raise VisionModelUnavailableError("OpenCV is not installed: pip install -r requirements-vision.txt") from exc
    return cv2


class VideoReader:
    """Frames of a video file with their time in seconds. Raises VideoReadError for unreadable files.

    Held-out frames (``configs/heldout/guard.yaml``) are refused before anything is decoded
    (``src/vision/heldout_guard.py``): ``heldout_labels`` is the frozen labels file of a released
    held-out run; ``purpose="labelling"`` is the labelling tool. ``guard`` replaces the repository's
    guard (tests).
    """

    def __init__(self, path: Path, fps: float | None = None, *, purpose: str = "processing",
                 heldout_labels: Path | None = None, guard: HeldOutGuard | None = None) -> None:
        cv2 = _cv2()
        self.purpose = purpose
        self.heldout_labels = heldout_labels
        self._guard = guard
        self.release: Release | None = None
        self.path = Path(path)
        if not self.path.is_file():
            raise VideoReadError(f"Video not found: {self.path}")
        self._cap = cv2.VideoCapture(str(self.path))
        if not self._cap.isOpened():
            raise VideoReadError(f"Cannot open video {self.path} (corrupted or unsupported format)")
        self.fps = float(fps or self._cap.get(cv2.CAP_PROP_FPS) or 0.0)
        if not self.fps > 0:
            raise VideoReadError(f"Unknown frame rate for {self.path}; set 'fps' in the camera config")
        self.reported_frames = int(self._cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        self.width = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.decoded = 0

    def close(self) -> None:
        """Release the file without reading frames (a reader used only for its metadata)."""
        self._cap.release()

    def frames(self, start: int = 0, stop: int | None = None) -> Iterator[tuple[int, float, Any]]:
        """(index, seconds, image) for frames ``start`` up to, not including, ``stop`` (default: the end).
        Earlier frames are decoded and dropped rather than skipped by seeking, which can land on the wrong
        frame in compressed video. No frame at or after ``stop`` is decoded."""
        try:
            if stop is not None and stop <= start:
                raise ValueError(f"stop ({stop}) must be after start ({start})")
            # before any frame is decoded: refuse held-out frames (raises HeldOutAccessError)
            guard = self._guard if self._guard is not None else load_guard()
            self.release = guard.check(self.path, start, stop, self.heldout_labels, self.purpose)
            while self.decoded < start and self._cap.grab():
                self.decoded += 1
            while stop is None or self.decoded < stop:
                ok, frame = self._cap.read()
                if not ok:
                    break
                yield self.decoded, self.decoded / self.fps, frame
                self.decoded += 1
        finally:
            self._cap.release()
        if self.decoded == 0:
            raise VideoReadError(f"No decodable frames in {self.path} (corrupted file?)")
        if self.decoded <= start:
            raise VideoReadError(f"{self.path} has {self.decoded} frames; cannot start at frame {start}")
        if stop is not None and self.decoded >= stop:
            return     # stopped on purpose, not a short video
        if self.reported_frames and self.decoded < 0.95 * self.reported_frames:
            logger.warning("Video ended early", extra={"video": str(self.path), "decoded": self.decoded,
                                                       "reported": self.reported_frames})


class ShadowSignal:
    """A controller + SafetyLayer deciding on camera states. Advisory only: nothing is actuated."""

    def __init__(self, controller: TrafficController, controller_name: str, signal: SignalConfig) -> None:
        self.controller = controller
        self.name = controller_name
        self.signal = signal
        self.reset()

    def reset(self, start_time: float = 0.0) -> None:
        """Start afresh at video time ``start_time`` (where the processed part of the video begins)."""
        self.safety = SafetyLayer(self.signal, start_time=start_time)
        self._last_green = {d: start_time for d in Direction}
        self.actions: list[dict[str, Any]] = []
        self.controller.reset()

    @property
    def phase(self):
        return self.safety.phase

    def time_since_green(self, t: float) -> dict[Direction, float]:
        served = self.phase.group.directions if self.phase.is_green else ()
        for d in served:
            self._last_green[d] = t
        return {d: 0.0 if d in served else t - self._last_green[d] for d in Direction}

    def step(self, state: TrafficState, t: float, prediction: Any | None = None) -> SignalUpdate:
        update = self.safety.update(t, self.controller.decide(state, prediction))
        if update.changed:
            self.actions.append({"t": t, "timestamp": state.timestamp, "phase": update.phase.value,
                                 "previous_phase": update.previous_phase.value if update.previous_phase else "",
                                 "action": update.trigger, "controller_type": self.name, "advisory": True})
        return update


def stop_frame(start: int, max_seconds: float | None, fps: float, stride: int = 1) -> int | None:
    """Exclusive end frame of a run that stops after ``max_seconds`` from frame ``start`` (None: no end).

    The run stops at the first state at least ``max_seconds`` after the start. States come once per
    second, so that is the state of second K = ceil(max_seconds), produced by the first processed frame
    at or after ``start + K * fps``, at most ``stride - 1`` frames later. Example: start 6900,
    300 s, 10 fps, stride 1 -> 9901 (frames up to 9900).
    """
    if not max_seconds:
        return None
    whole_seconds = math.ceil(max_seconds - 1e-9)
    return start + math.ceil(whole_seconds * fps - 1e-9) + max(1, stride)


@dataclass
class ProcessingStats:
    frames_decoded: int = 0
    frames_processed: int = 0
    fps_video: float = 0.0
    tracks_seen: set = field(default_factory=set)
    processing_seconds: float = 0.0


class VideoTrafficSource:
    """Runs tracker -> zone mapper (and optional movement counter) over a video; yields TrafficStates."""

    def __init__(self, camera: CameraConfig, vision: VisionConfig, tracker: Tracker, shadow: ShadowSignal,
                 counter: MovementCounter | None = None,
                 on_frame: Callable[[int, float, Any, list[Track]], None] | None = None,
                 start_frame: int = 0, max_seconds: float | None = None,
                 heldout_labels: Path | None = None) -> None:
        if start_frame < 0:
            raise ConfigurationError(f"start_frame must be >= 0, got {start_frame}")
        self.start_frame = start_frame
        # The source stops at the state max_seconds after the start, and its reader is bounded just past
        # the frame that produces it (stop_frame), so the held-out guard knows where the run ends.
        self.max_seconds = max_seconds or None
        self.heldout_labels = heldout_labels
        self.release: Release | None = None
        self.start_seconds = 0.0
        self.camera = camera
        self.cfg = vision
        self.tracker = tracker
        self.shadow = shadow
        self.counter = counter
        self.on_frame = on_frame
        self.mapper = ZoneMapper(camera, vision)
        self.stats = ProcessingStats()

    def states(self) -> Iterator[TrafficState]:
        import time

        reader = VideoReader(self.camera.video, self.camera.fps, heldout_labels=self.heldout_labels)
        self.stats.fps_video = reader.fps
        self.tracker.reset()
        # Frame numbers and times stay those of the whole video; the shadow signal starts with the processed part.
        start = self.start_frame
        self.start_seconds = start / reader.fps
        self.shadow.reset(self.start_seconds)
        stride = max(1, self.cfg.frame_stride)
        stop = stop_frame(start, self.max_seconds, reader.fps, stride)
        next_emit, frame_index = self.start_seconds + 1.0, start
        wall = time.perf_counter()
        try:
            for frame_index, t, frame in reader.frames(start, stop):
                self.stats.frames_decoded = frame_index + 1
                if (frame_index - start) % stride:
                    continue
                tracks = self.tracker.update(frame)
                self.stats.frames_processed += 1
                self.stats.tracks_seen.update(tr.id for tr in tracks)
                self.mapper.update(t, tracks)
                if self.counter is not None:
                    self.counter.update(frame_index, tracks)
                if self.on_frame is not None:
                    self.on_frame(frame_index, t, frame, tracks)
                while t >= next_emit:
                    yield self._state(next_emit, frame_index)
                    # stop at the state max_seconds after the start; the tolerance absorbs the rounding of
                    # a start that is not a whole second (frame 9901 = 990.1 s), which used to add a state
                    if self.max_seconds is not None and next_emit - self.start_seconds >= self.max_seconds - 1e-6:
                        return
                    next_emit += 1.0
        finally:   # also when the consumer stops early (generator closed)
            self.release = reader.release   # the held-out release this run used, if any
            if self.counter is not None:
                self.counter.finish()
            self.stats.processing_seconds = time.perf_counter() - wall

    def _state(self, t: float, frame_index: int) -> TrafficState:
        directions = self.mapper.direction_states(self.shadow.time_since_green(t))
        inter = IntersectionState(self.camera.intersection_id, directions, self.shadow.phase,
                                  max(0.0, t - self.shadow.safety.phase_start))
        state = TrafficState(
            timestamp=(self.camera.start_time + timedelta(seconds=t)).isoformat(), sim_time=t,
            intersections={self.camera.intersection_id: inter}, source="CAMERA",
            metadata={"camera": self.camera.name, "frame": frame_index, "signal_observed": False,
                      "shadow_controller": self.shadow.name,
                      "observed_directions": [d.value for d in self.camera.observed]})
        self.shadow.step(state, t)
        return state
