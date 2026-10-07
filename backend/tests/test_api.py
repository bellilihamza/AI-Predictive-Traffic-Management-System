"""API tests with FastAPI's TestClient (live tests need SUMO)."""

from __future__ import annotations

import time
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app
from src.config import load_config
from src.control.safety import validate_sequence
from src.database.database import get_engine, init_db
from src.database.repository import TrafficRepository
from src.traffic.state import SignalPhase


@pytest.fixture
def db_url(tmp_path):
    url = f"sqlite:///{tmp_path / 'api.db'}"
    repo = TrafficRepository(get_engine(url))
    init_db(repo.engine)
    repo.save_run({"id": "HIST-2026-03-30", "purpose": "history", "scenario": "day", "day_type": "weekday",
                   "start_time": datetime(2026, 3, 30, 6), "duration_s": 1200.0, "controller": "adaptive", "seed": 1,
                   "model_version": None, "source": "SUMO", "is_synthetic": True, "metrics": {"avg_waiting_time": 5.0}})
    rows = []
    for m in range(20):
        for i, d in enumerate(("north", "south", "east", "west")):
            rows.append({"run_id": "HIST-2026-03-30", "timestamp": datetime(2026, 3, 30, 6, m), "intersection_id": "I01",
                         "direction": d, "samples": 60, "vehicle_count": 3.0 + i, "queue_length": 1.0, "max_queue": 2,
                         "density": 0.05, "average_speed": 30.0, "waiting_time": 2.0, "stopped_vehicles": 1.0,
                         "throughput": 4, "arrivals": 4 + (m % 3), "green_duration": 30.0, "signal_phase": "NS_GREEN",
                         "source": "SUMO"})
    repo.add_observations(rows)
    return url


@pytest.fixture
def client(db_url):
    app = create_app(load_config(env={}), database_url=db_url)
    with TestClient(app) as c:
        yield c


def test_static_endpoints(client):
    assert client.get("/api/health").json() == {"status": "ok"}
    inters = client.get("/api/intersections").json()
    assert inters[0]["id"] == "I01" and inters[0]["data_label"] == "synthetic/simulated"
    assert client.get("/api/intersections/I01").status_code == 200
    assert client.get("/api/intersections/NOPE").status_code == 404
    sims = client.get("/api/simulations").json()
    assert sims["status"]["status"] == "idle"
    assert {"normal", "morning_peak"} <= {s["name"] for s in sims["scenarios"]}
    assert {c["name"] for c in sims["controllers"]} >= {"fixed", "fixed_tuned", "adaptive", "predictive"}
    assert all("available" in c and "reason" in c for c in sims["controllers"])
    assert client.get("/api/traffic/current").status_code == 404   # nothing running yet


def test_history_endpoints(client):
    days = client.get("/api/traffic/history").json()["days"]
    assert [d["run_id"] for d in days] == ["HIST-2026-03-30"]
    day = client.get("/api/traffic/history", params={"run": "HIST-2026-03-30"}).json()
    assert len(day["rows"]) == 20 and "north_arrivals" in day["rows"][0]
    assert day["data_label"] == "synthetic/simulated" and "in-sample" in day["forecast_note"]
    assert client.get("/api/traffic/history", params={"run": "missing"}).status_code == 404


def test_experiments_and_models(client):
    exp = client.get("/api/experiments").json()
    assert exp["data_label"] == "synthetic/simulated"
    assert isinstance(exp["day_evaluations"], list) and isinstance(exp["scenario_comparisons"], list)
    models = client.get("/api/models").json()
    assert set(models) == {"prediction", "rl"}


def test_run_request_validation(client):
    assert client.post("/api/simulations/run", json={"controller": "adaptive"}).status_code == 422
    assert client.post("/api/simulations/run",
                       json={"controller": "adaptive", "scenario": "normal", "day": "2026-03-30"}).status_code == 422
    assert client.post("/api/simulations/run", json={"controller": "warp_drive", "scenario": "normal"}).status_code == 422
    assert client.post("/api/controllers/adaptive/activate").status_code == 409   # nothing running


def _wait_for(predicate, timeout=60.0):
    end = time.time() + timeout
    while time.time() < end:
        if predicate():
            return True
        time.sleep(0.05)
    return False


@pytest.mark.sumo
def test_live_run_stream_swap_and_stop(client):
    r = client.post("/api/simulations/run",
                    json={"controller": "fixed", "scenario": "morning_peak", "duration": 900, "speed": 0, "seed": 3})
    assert r.status_code == 200 and r.json()["controller"] == "fixed"
    assert _wait_for(lambda: client.get("/api/traffic/current").status_code == 200)

    with client.websocket_connect("/ws/live") as ws:
        first = ws.receive_json()
        assert first["type"] == "status"
        snap = ws.receive_json()
    assert snap["type"] == "snapshot" and snap["data_label"] == "synthetic/simulated"
    assert set(snap["directions"]) == {"north", "south", "east", "west"}
    assert {"phase", "time_in_phase", "min_green", "max_green"} <= set(snap["signal"])
    assert snap["decision"]["headline"]
    assert snap["controller"] == "fixed"

    assert client.post("/api/controllers/adaptive/activate").status_code == 200
    assert _wait_for(lambda: client.get("/api/simulations").json()["status"]["controller"] == "adaptive")
    assert _wait_for(lambda: any(a["controller_type"] == "adaptive"
                                 for a in client.get("/api/signals").json()["recent_actions"]))
    assert client.post("/api/simulations/speed", json={"speed": 50}).status_code == 200
    assert len(client.get("/api/traffic/recent", params={"seconds": 60}).json()) > 0

    stopped = client.post("/api/simulations/stop").json()
    assert stopped["status"] in ("stopped", "finished")
    live = client.app.state.live
    actions = sorted(live.recent_actions, key=lambda a: a["sim_time"])
    phases = [SignalPhase(a["phase"]) for a in actions]
    validate_sequence(phases)   # legal sequence across the controller swap
    assert all(a["explanation"]["headline"] for a in actions)
    # recent_actions keeps the last 50 changes; at full speed these are all after the swap.
    assert "adaptive" in {a["controller_type"] for a in actions}


@pytest.mark.sumo
def test_live_run_reports_errors(client):
    r = client.post("/api/simulations/run", json={"controller": "adaptive", "day": "2026-03-30",
                                                   "start_time": "23:30", "speed": 0})
    assert r.status_code == 200
    assert _wait_for(lambda: client.get("/api/simulations").json()["status"]["status"] == "error")
    assert "outside the simulated day" in client.get("/api/simulations").json()["status"]["error"]


def test_websocket_disconnect_is_detected_without_traffic(client):
    """A client that leaves while nothing is published must not leak a subscriber."""
    live = client.app.state.live
    with client.websocket_connect("/ws/live") as ws:
        assert ws.receive_json()["type"] == "status"
        assert _wait_for(lambda: live.subscriber_count == 1, timeout=5)
    assert _wait_for(lambda: live.subscriber_count == 0, timeout=5)


def test_close_subscribers_ends_open_handlers(client):
    live = client.app.state.live
    with client.websocket_connect("/ws/live") as ws:
        ws.receive_json()
        assert _wait_for(lambda: live.subscriber_count == 1, timeout=5)
        live.close_subscribers()
        assert _wait_for(lambda: live.subscriber_count == 0, timeout=5)
