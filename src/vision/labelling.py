"""Building blocks of the held-out counting labeller (scripts/label_counts.py).

The labeller shows the video only; it never reads pipeline output, so labels stay blind to the
predictions they will be compared with. Labels are licensed-data derivatives and are kept outside
the repository.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Any

from src.config import PROJECT_ROOT
from src.errors import ConfigurationError
from src.vision.heldout import FLAGS, TWO_WHEELER, Label, Window, read_labels, write_labels


def check_output_path(path: str | Path) -> Path:
    """The labels file must lie outside the repository (it is derived from licensed video)."""
    resolved = Path(path).expanduser().resolve()
    root = PROJECT_ROOT.resolve()
    if resolved == root or root in resolved.parents:
        raise ConfigurationError(f"Labels must be saved outside the repository, not in {resolved}")
    if resolved.suffix.lower() != ".csv":
        raise ConfigurationError(f"Labels file must be a .csv, got {resolved.name}")
    return resolved


class FrameStore:
    """JPEG frames [first, last) of one video, decoded in order (exact indices, no seeking), in a thread."""

    def __init__(self, video: Path, first: int, last: int, quality: int = 85) -> None:
        self.video, self.first, self.last, self.quality = Path(video), first, last, quality
        self.frames: dict[int, bytes] = {}
        self.error: str | None = None
        self.done = threading.Event()
        self._thread = threading.Thread(target=self._load, daemon=True)

    def start(self) -> "FrameStore":
        self._thread.start()
        return self

    @property
    def progress(self) -> float:
        return min(1.0, len(self.frames) / max(1, self.last - self.first))

    def _load(self) -> None:
        import cv2

        from src.vision.video_processor import VideoReader

        try:
            # the labelling tool is how people label held-out frames: exempt from the held-out guard
            for index, _, image in VideoReader(self.video, purpose="labelling").frames(self.first, self.last):
                ok, buf = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, self.quality])
                if ok:
                    self.frames[index] = buf.tobytes()
        except Exception as exc:  # reported to the page, never silently ignored
            self.error = str(exc)
        finally:
            self.done.set()


class LabelSession:
    """One annotator's labels file: add / delete with validation, saved after every change."""

    def __init__(self, path: Path, annotator: str, video_id: int, windows: list[Window]) -> None:
        if not annotator.strip() or any(c in annotator for c in ",;\n"):
            raise ConfigurationError("annotator id must be non-empty, without commas or semicolons")
        self.path, self.annotator, self.video_id = path, annotator.strip(), video_id
        self.windows = {w.id: w for w in windows}
        self.labels: list[Label] = read_labels(path) if path.is_file() else []
        self._lock = threading.Lock()

    def for_window(self, window_id: str) -> list[Label]:
        return sorted((r for r in self.labels if r.window_id == window_id), key=lambda r: (r.frame, r.uid))

    def add(self, window_id: str, frame: int, movement: int, class_id: int, flags: list[str],
            x: float | None, y: float | None) -> Label:
        w = self.windows.get(window_id)
        if w is None:
            raise ConfigurationError(f"unknown window {window_id!r}")
        if frame not in w:
            raise ConfigurationError(f"frame {frame} is outside {w.id} [{w.start}, {w.end}): only exits inside count")
        if class_id not in (1, 2, TWO_WHEELER):
            raise ConfigurationError("class must be 1 (car), 2 (truck / bus) or 0 (two-wheeler)")
        if class_id == TWO_WHEELER:
            movement, flags = 0, [*flags, "two_wheeler"]
        elif not 1 <= movement <= 12:
            raise ConfigurationError("movement must be 1-12")
        unknown = set(flags) - set(FLAGS) - {"two_wheeler"}
        if unknown:
            raise ConfigurationError(f"unknown flags {sorted(unknown)}")
        if x is None or y is None:
            raise ConfigurationError("click the vehicle in the frame first (its position at the exit frame)")
        with self._lock:
            used = [int(r.uid.rsplit("-", 1)[-1]) for r in self.labels
                    if r.window_id == window_id and r.annotator == self.annotator and r.uid.rsplit("-", 1)[-1].isdigit()]
            uid = f"{window_id}-{self.annotator}-{max(used, default=0) + 1:03d}"
            label = Label(window_id, uid, self.annotator, frozenset(flags), float(x), float(y), self.video_id,
                          int(frame), int(movement), int(class_id))
            self.labels.append(label)
            write_labels(self.labels, self.path)
        return label

    def delete(self, uid: str) -> None:
        with self._lock:
            before = len(self.labels)
            self.labels = [r for r in self.labels if r.uid != uid]
            if len(self.labels) == before:
                raise ConfigurationError(f"no label {uid!r}")
            write_labels(self.labels, self.path)

    def as_dicts(self, window_id: str) -> list[dict[str, Any]]:
        return [{"uid": r.uid, "frame": r.frame, "movement": r.movement, "class_id": r.class_id,
                 "flags": sorted(r.flags), "x": r.x, "y": r.y} for r in self.for_window(window_id)]
