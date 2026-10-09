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


def _inside(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    """Fraction of box ``a``'s area that lies inside box ``b``."""
    area = (a[2] - a[0]) * (a[3] - a[1])
    if area <= 0:
        return 0.0
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    return ix * iy / area


def suppress_nested(tracks: list[Track], max_inside: float | None = 0.9) -> list[Track]:
    """Tracks without nested duplicates: a box lying ``max_inside`` or more inside another box is dropped.

    YOLO's NMS compares boxes by IoU, so a small box inside a larger one (a second box on part of
    the same vehicle) survives it, of the same class or not. Of two such boxes the smaller one is
    dropped; of two nearly identical boxes (each inside the other) the less confident one. ``None``
    disables the filter.
    """
    if max_inside is None or len(tracks) < 2:
        return list(tracks)
    dropped: set[int] = set()
    for i, a in enumerate(tracks):
        for j in range(i + 1, len(tracks)):
            b = tracks[j]
            a_in_b, b_in_a = _inside(a.bbox, b.bbox), _inside(b.bbox, a.bbox)
            if a_in_b >= max_inside and b_in_a >= max_inside:
                dropped.add(i if a.conf < b.conf else j)
            elif a_in_b >= max_inside:
                dropped.add(i)
            elif b_in_a >= max_inside:
                dropped.add(j)
    return [t for k, t in enumerate(tracks) if k not in dropped]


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
        tracks = [Track(int(i), names[int(c)], tuple(float(v) for v in xyxy), float(conf))
                  for i, c, xyxy, conf in zip(boxes.id.tolist(), boxes.cls.tolist(), boxes.xyxy.tolist(),
                                              boxes.conf.tolist())]
        return suppress_nested(tracks, self.cfg.nested_box_suppression)
