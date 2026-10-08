"""Camera configuration: where the approaches are in the image (configs/cameras/<name>.yaml).

Polygons and stop lines are drawn by hand for each fixed camera (spec section
14: "for the first version, use predefined polygons/ROIs"). A camera rarely
sees every arm of an intersection; approaches without a zone are reported as
unobserved (zeros) and listed in the TrafficState metadata.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping

import yaml

from src.config import PROJECT_ROOT, VisionConfig
from src.errors import ConfigurationError
from src.traffic.state import Direction
from src.vision.geometry import Point


@dataclass(frozen=True)
class ApproachZone:
    direction: Direction
    polygon: tuple[Point, ...]                     # area of the approach lanes, in pixels
    stop_line: tuple[Point, Point] | None = None   # crossing it = leaving the approach (throughput)
    capacity: float = 20.0                         # vehicles that fill the zone (density = count / capacity)

    def __post_init__(self) -> None:
        if len(self.polygon) < 3:
            raise ConfigurationError(f"{self.direction.value}: a zone polygon needs at least 3 points")
        if self.capacity <= 0:
            raise ConfigurationError(f"{self.direction.value}: capacity must be > 0")


@dataclass(frozen=True)
class AICityFiles:
    """Annotations of an AI City Challenge Track 1 (2020 / 2021) camera (licensed data, not committed).

    Movements come either from a LabelMe-style JSON file or, when the download only has movement
    screenshots (AIC21), from polylines digitised by hand into the camera YAML (``movement_lines``).
    """

    roi: Path | None = None              # cam_X.txt: one "x,y" vertex per line
    movements: Path | None = None        # cam_X.json: LabelMe-style polylines named "movement_<id>"
    movement_lines: Mapping[int, tuple[Point, ...]] = field(default_factory=dict)   # inline polylines
    ground_truth: Path | None = None     # counts in the challenge's submission format, if provided
    video_id: int | None = None          # id used in the ground-truth file
    movement_approach: Mapping[int, Direction] = field(default_factory=dict)


@dataclass(frozen=True)
class CameraConfig:
    name: str
    video: Path
    intersection_id: str
    start_time: datetime
    approaches: Mapping[Direction, ApproachZone]
    metres_per_pixel: float = 0.05       # rough ground scale near the stop lines (speeds are approximate)
    fps: float | None = None             # override the container's frame rate
    aicity: AICityFiles | None = None
    description: str = ""
    data_label: str = "recorded video"   # e.g. "AI City Challenge 2020 (licensed, not redistributed)"

    @property
    def observed(self) -> list[Direction]:
        return [d for d in Direction if d in self.approaches]


def _resolve(value: str | Path | None) -> Path | None:
    if value in (None, ""):
        return None
    p = Path(value)
    return p if p.is_absolute() else PROJECT_ROOT / p


def _points(raw: Any, what: str) -> tuple[Point, ...]:
    try:
        return tuple((float(x), float(y)) for x, y in raw)
    except (TypeError, ValueError) as exc:
        raise ConfigurationError(f"{what}: expected a list of [x, y] points") from exc


def parse_camera(raw: Mapping[str, Any], name: str) -> CameraConfig:
    try:
        zones = {}
        for key, z in (raw.get("approaches") or {}).items():
            d = Direction(key)
            stop = _points(z["stop_line"], f"{key}.stop_line") if z.get("stop_line") else None
            if stop is not None and len(stop) != 2:
                raise ConfigurationError(f"{key}.stop_line needs exactly 2 points")
            zones[d] = ApproachZone(d, _points(z["polygon"], f"{key}.polygon"), stop, float(z.get("capacity", 20.0)))
        if not zones:
            raise ConfigurationError(f"Camera {name}: no approach zones defined")
        aic = raw.get("aicity")
        aicity = None
        if aic:
            aicity = AICityFiles(
                roi=_resolve(aic.get("roi")), movements=_resolve(aic.get("movements")),
                ground_truth=_resolve(aic.get("ground_truth")), video_id=aic.get("video_id"),
                movement_lines={int(k): _points(v, f"aicity.movement_lines.{k}")
                                for k, v in (aic.get("movement_lines") or {}).items()},
                movement_approach={int(k): Direction(v) for k, v in (aic.get("movement_approach") or {}).items()})
            if any(len(line) < 2 for line in aicity.movement_lines.values()):
                raise ConfigurationError(f"Camera {name}: every movement line needs at least 2 points")
        return CameraConfig(
            name=raw.get("name", name), video=_resolve(raw["video"]),
            intersection_id=str(raw.get("intersection_id", name)),
            start_time=datetime.fromisoformat(str(raw.get("start_time", "2020-01-01T00:00:00"))),
            approaches=zones, metres_per_pixel=float(raw.get("metres_per_pixel", 0.05)),
            fps=float(raw["fps"]) if raw.get("fps") else None, aicity=aicity,
            description=raw.get("description", ""), data_label=raw.get("data_label", "recorded video"))
    except (KeyError, ValueError) as exc:
        raise ConfigurationError(f"Invalid camera config {name}: {exc}") from exc


def _merge(base: Mapping[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for key, value in override.items():
        out[key] = _merge(out[key], value) if isinstance(value, Mapping) and isinstance(out.get(key), Mapping) else value
    return out


def _camera_path(name_or_path: str | Path, vision: VisionConfig | None) -> Path:
    path = Path(name_or_path)
    if not path.suffix:
        path = (vision or VisionConfig()).cameras_dir / f"{name_or_path}.yaml"
    if not path.is_file():
        raise ConfigurationError(f"Camera config not found: {path}")
    return path


def _load_raw(path: Path, vision: VisionConfig | None, seen: tuple[Path, ...] = ()) -> dict[str, Any]:
    """YAML of a camera; ``extends: <camera>`` starts from another camera's config (same view, other video)."""
    if path in seen:
        raise ConfigurationError(f"Camera config {path} extends itself")
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    base = raw.pop("extends", None)
    if base is None:
        return raw
    base_path = Path(base)
    if base_path.suffix and not base_path.is_absolute():
        base_path = path.parent / base_path   # a file next to this one; a bare name is looked up in cameras_dir
    inherited = _load_raw(_camera_path(base_path, vision), vision, (*seen, path))
    inherited.pop("name", None)   # a derived camera is named after its own file unless it sets a name
    return _merge(inherited, raw)


def load_camera(name_or_path: str | Path, vision: VisionConfig | None = None) -> CameraConfig:
    """Camera by name (configs/cameras/<name>.yaml) or by path to a YAML file."""
    path = _camera_path(name_or_path, vision)
    return parse_camera(_load_raw(path, vision), path.stem)
