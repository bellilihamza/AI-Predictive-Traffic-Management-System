"""The held-out counting labeller on a synthetic video: exact frames, and the local web API end to end."""

import importlib.util
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pytest

from src.config import PROJECT_ROOT
from src.vision.heldout import read_labels

pytestmark = pytest.mark.vision


def write_video(path: Path, n: int = 80) -> None:
    """Frame i is a uniform grey of level 3 * i, so a decoded frame tells its own index."""
    import cv2

    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (64, 48))
    for i in range(n):
        writer.write(np.full((48, 64, 3), 3 * i, dtype=np.uint8))
    writer.release()


def grey(jpeg: bytes) -> float:
    import cv2

    return float(cv2.imdecode(np.frombuffer(jpeg, np.uint8), cv2.IMREAD_GRAYSCALE).mean())


def test_frame_store_returns_exact_frames(tmp_path):
    from src.vision.labelling import FrameStore

    video = tmp_path / "v.avi"
    write_video(video)
    store = FrameStore(video, 20, 40).start()
    assert store.done.wait(30) and store.error is None
    assert sorted(store.frames) == list(range(20, 40)) and store.progress == 1.0
    for i in (20, 31, 39):
        assert abs(grey(store.frames[i]) - 3 * i) < 3       # decoded in order: no seek drift


def _load_script():
    spec = importlib.util.spec_from_file_location("label_counts", PROJECT_ROOT / "scripts" / "label_counts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_labeller_web_api(tmp_path):
    video = tmp_path / "v.avi"
    write_video(video)
    roi = tmp_path / "roi.txt"
    roi.write_text("0,0\n63,0\n63,47\n0,47\n", encoding="utf-8")
    camera = tmp_path / "cam.yaml"
    camera.write_text(json.dumps({
        "video": str(video), "intersection_id": "T", "start_time": "2020-01-01T00:00:00",
        "approaches": {"north": {"polygon": [[0, 0], [63, 0], [63, 47], [0, 47]]}},
        "aicity": {"roi": str(roi), "video_id": 11}}), encoding="utf-8")
    windows = tmp_path / "w.yaml"
    windows.write_text("frames: 80\nfps: 10\nwindows: [{id: W1, start: 30, end: 60}]\n", encoding="utf-8")
    out = tmp_path / "labels" / "A.csv"

    tool = _load_script()
    app = tool.Labeller(str(camera), windows, "A", out, context=5)
    server = tool.ThreadingHTTPServer(("127.0.0.1", 0), tool.make_handler(app))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"

    def call(path, body=None):
        req = urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    try:
        status, page = call("/")
        assert status == 200 and b"Counting labeller" in page and b"__FLAGS__" not in page
        state = json.loads(call("/api/state")[1])
        assert state["windows"] == [{"id": "W1", "start": 30, "end": 60}] and state["loaded"] is None
        assert call("/api/window", {"window": "W1"})[0] == 200
        assert app.store.done.wait(30) and app.store.error is None
        loaded = json.loads(call("/api/state")[1])["loaded"]
        assert (loaded["first"], loaded["last"], loaded["done"]) == (25, 65, True)   # 5 frames of context
        status, jpeg = call("/api/frame/27")
        assert status == 200 and abs(grey(jpeg) - 81) < 3
        assert call("/api/frame/10")[0] == 404                                     # not loaded
        status, body = call("/api/add", {"window": "W1", "frame": 40, "movement": 3, "class_id": 2,
                                         "flags": ["occluded"], "x": 10, "y": 20})
        assert status == 200 and json.loads(body)["uid"] == "W1-A-001"
        status, body = call("/api/add", {"window": "W1", "frame": 27, "movement": 3, "class_id": 1, "x": 1, "y": 1})
        assert status == 400 and b"outside" in body                               # context frames are not countable
        assert call("/api/add", {"window": "W1", "frame": 41, "movement": 3, "class_id": 1})[0] == 400  # no click
        rows = read_labels(out)
        assert [(r.frame, r.movement, r.class_id, sorted(r.flags), r.video_id) for r in rows] == \
            [(40, 3, 2, ["occluded"], 11)]
        assert call("/api/delete", {"uid": "W1-A-001"})[0] == 200 and read_labels(out) == []
    finally:
        server.shutdown()
        server.server_close()


def test_labeller_refuses_output_in_the_repository(tmp_path):
    tool = _load_script()
    with pytest.raises(Exception, match="outside the repository"):
        tool.Labeller("aicity21_cam_5", PROJECT_ROOT / "configs" / "heldout" / "aicity21_cam_5_windows.yaml", "A",
                      PROJECT_ROOT / "experiments" / "labels.csv", context=5)
