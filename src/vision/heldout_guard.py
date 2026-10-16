"""Held-out video guard: protected frames are never decoded outside the held-out protocol.

``configs/heldout/guard.yaml`` names the protected videos through the frozen windows files that
define them (cam_5: frames after ``guard_after_frame`` 9900, i.e. 9901-17999) and the releases that
allow one held-out run each. ``VideoReader.frames`` asks :meth:`HeldOutGuard.check` before it
decodes anything:

* a video is protected when its file name or its exact size matches, so a renamed copy or a copy
  on Google Drive is protected too (checked with ``os.stat``, without opening the video);
* reading frames ``[start, stop)`` of a protected video is allowed when ``stop`` is at most the
  first protected frame. A read without ``stop`` would run to the end of the video and is refused;
* beyond that, the caller must pass the frozen labels file. Its sha256 must be listed as a release
  in the committed guard file, and ``stop`` must not pass the release's ``until_frame``;
* the labelling tool (``purpose="labelling"``) is exempt: it is how people label held-out frames.

This prevents accidents (a plausibility run, a re-trace, a debugging session on held-out frames);
it is not protection against someone editing the guard file, which the commit history would show.
"""

from __future__ import annotations

import functools
import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

import yaml

from src.config import PROJECT_ROOT
from src.errors import ConfigurationError, HeldOutAccessError

GUARD_FILE = PROJECT_ROOT / "configs" / "heldout" / "guard.yaml"
PURPOSES = ("processing", "labelling")


@dataclass(frozen=True)
class ProtectedVideo:
    name: str                # file name of the original video, e.g. cam_5.mp4
    bytes: int               # exact size of the original
    frames: int
    first_protected: int     # frames from here on are held out
    windows: str             # the frozen windows file that defines them


@dataclass(frozen=True)
class Release:
    labels_sha256: str
    windows: str
    until_frame: int         # exclusive bound of the frames this run may decode


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


@dataclass(frozen=True)
class HeldOutGuard:
    protected: tuple[ProtectedVideo, ...]
    releases: tuple[Release, ...] = ()

    @classmethod
    def load(cls, path: Path = GUARD_FILE) -> "HeldOutGuard":
        from src.vision.heldout import load_windows

        path = Path(path)
        if not path.is_file():   # never fail open: without the guard file no video is read
            raise ConfigurationError(f"Held-out guard file missing: {path}")
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        protected = []
        for entry in raw.get("protected") or []:
            windows = load_windows(path.parent / entry["windows"])
            if "guard_after_frame" not in windows.meta:
                raise ConfigurationError(f"{entry['windows']}: no guard_after_frame")
            protected.append(ProtectedVideo(Path(windows.video).name, int(entry["bytes"]), windows.frames,
                                            int(windows.meta["guard_after_frame"]) + 1, str(entry["windows"])))
        releases = []
        for entry in raw.get("releases") or []:
            digest = str(entry["labels_sha256"]).lower()
            if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise ConfigurationError(f"{path}: labels_sha256 must be 64 hex digits, got {digest!r}")
            windows = load_windows(path.parent / entry["windows"])
            video = Path(windows.video).name
            if not any(p.name == video for p in protected):
                raise ConfigurationError(f"{path}: release for {entry['windows']}, whose video {video} is not protected")
            releases.append(Release(digest, str(entry["windows"]), int(entry["until_frame"])))
        return cls(tuple(protected), tuple(releases))

    def protection(self, video: Path) -> ProtectedVideo | None:
        video = Path(video)
        size = os.stat(video).st_size if video.is_file() else None
        for p in self.protected:
            if video.name.lower() == p.name.lower() or size == p.bytes:
                return p
        return None

    def check(self, video: Path, start: int, stop: int | None, labels: Path | None = None,
              purpose: str = "processing") -> Release | None:
        """Allow reading frames [start, stop) of ``video`` or raise HeldOutAccessError, before decoding.
        Returns the release used, if any."""
        if purpose not in PURPOSES:
            raise ValueError(f"purpose must be one of {PURPOSES}, got {purpose!r}")
        p = self.protection(video)
        if p is None or purpose == "labelling":
            return None
        where = f"{Path(video).name} frames {p.first_protected}-{p.frames - 1} are held out ({p.windows}; docs/vision.md §6.8)"
        if stop is None:
            raise HeldOutAccessError(f"{where}. This read has no end and would decode them: give an end "
                                     f"(e.g. --max-seconds) so that it stops before frame {p.first_protected}.")
        if stop <= p.first_protected:
            return None
        if labels is None:
            raise HeldOutAccessError(f"{where}. This read would decode frames {max(start, p.first_protected)}-{stop - 1}. "
                                     "Only the one released held-out run may: freeze the labels, release them in "
                                     "configs/heldout/guard.yaml, then pass --heldout-labels.")
        digest = sha256_of(labels)
        release = next((r for r in self.releases if r.labels_sha256 == digest), None)
        if release is None:
            raise HeldOutAccessError(f"{where}. The labels file {labels} (sha256 {digest[:12]}...) is not released in "
                                     "configs/heldout/guard.yaml.")
        if stop > release.until_frame:
            raise HeldOutAccessError(f"{where}. The release allows frames below {release.until_frame}; this read would "
                                     f"decode up to frame {stop - 1}.")
        return release


@functools.lru_cache(maxsize=4)
def load_guard(path: Path = GUARD_FILE) -> HeldOutGuard:
    return HeldOutGuard.load(path)
