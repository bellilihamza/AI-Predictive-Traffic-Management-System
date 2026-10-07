"""Tracked vehicles: one stable id per vehicle across frames (spec section 13).

``Track`` is the only object the rest of the vision module sees. ``YoloTracker``
runs YOLO detection + ByteTrack through ultralytics (``model.track`` with a
persistent tracker); anything with the same ``update``/``reset`` methods can
replace it (tests use a scripted tracker).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from src.config import VisionConfig
from src.vision.detector import load_yolo, vehicle_class_ids


@dataclass(frozen=True)
class Track:
    id: int
    cls: str                                    # car | motorcycle | bus | truck
    bbox: tuple[float, float, float, float]     # x1, y1, x2, y2 in pixels
    conf: float = 1.0


class Tracker(Protocol):
    def update(self, frame: Any) -> list[Track]: ...

    def reset(self) -> None: ...


class YoloTracker:
    """YOLO detections associated over time by ByteTrack (ultralytics)."""

    def __init__(self, vision: VisionConfig) -> None:
        self.cfg = vision
        self.model = load_yolo(vision)
        self.class_ids = vehicle_class_ids(self.model, vision.classes)

    def reset(self) -> None:
        # A fresh tracker for a new video: ultralytics keeps tracker state on the predictor.
        predictor = getattr(self.model, "predictor", None)
        if predictor is not None and hasattr(predictor, "trackers"):
            del predictor.trackers

    def update(self, frame: Any) -> list[Track]:
        result = self.model.track(frame, persist=True, tracker=self.cfg.tracker, conf=self.cfg.confidence,
                                  imgsz=self.cfg.image_size, device=self.cfg.device, classes=self.class_ids,
                                  verbose=False)[0]
        boxes = result.boxes
        if boxes is None or boxes.id is None:
            return []
        names = result.names
        return [Track(int(i), names[int(c)], tuple(float(v) for v in xyxy), float(conf))
                for i, c, xyxy, conf in zip(boxes.id.tolist(), boxes.cls.tolist(), boxes.xyxy.tolist(),
                                            boxes.conf.tolist())]
