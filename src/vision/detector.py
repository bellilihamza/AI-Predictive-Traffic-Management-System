"""Vehicle detection with YOLO (spec section 12: perception only, no forecasting)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

from src.config import VisionConfig
from src.errors import VisionModelUnavailableError


@dataclass(frozen=True)
class Detection:
    cls: str
    bbox: tuple[float, float, float, float]   # x1, y1, x2, y2 in pixels
    conf: float


def load_yolo(vision: VisionConfig) -> Any:
    """The configured YOLO model; weights are fetched into ``models_dir`` on first use."""
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise VisionModelUnavailableError("ultralytics is not installed: pip install -r requirements-vision.txt") from exc
    weights = Path(vision.model)
    if not weights.is_absolute() and weights.parent == Path("."):
        vision.models_dir.mkdir(parents=True, exist_ok=True)
        weights = vision.models_dir / weights
    try:
        return YOLO(str(weights))
    except Exception as exc:   # missing file, failed download, corrupted weights
        raise VisionModelUnavailableError(f"Cannot load YOLO weights {weights}: {exc}") from exc


def vehicle_class_ids(model: Any, classes: Sequence[str]) -> list[int]:
    names = {v: k for k, v in model.names.items()}
    missing = [c for c in classes if c not in names]
    if missing:
        raise VisionModelUnavailableError(f"Model has no classes {missing}; it knows {sorted(names)}")
    return [names[c] for c in classes]


class YoloDetector:
    """Single-image detection (no tracking): which vehicles are visible, where, and of what class."""

    def __init__(self, vision: VisionConfig) -> None:
        self.cfg = vision
        self.model = load_yolo(vision)
        self.class_ids = vehicle_class_ids(self.model, vision.classes)

    def detect(self, image: Any) -> list[Detection]:
        result = self.model.predict(image, conf=self.cfg.confidence, imgsz=self.cfg.image_size,
                                    device=self.cfg.device, classes=self.class_ids, verbose=False)[0]
        names = result.names
        return [Detection(names[int(c)], tuple(float(v) for v in xyxy), float(conf))
                for c, xyxy, conf in zip(result.boxes.cls.tolist(), result.boxes.xyxy.tolist(),
                                         result.boxes.conf.tolist())]
