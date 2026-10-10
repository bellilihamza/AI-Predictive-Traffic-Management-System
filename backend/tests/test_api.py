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
from tests.conftest import with_tiny_forecaster

LOCAL = ("127.0.0.1", 50000)   # TestClient's default client host is "testclient"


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
def client(db_url, tmp_path):
    app = create_app(load_config(env={}), database_url=db_url,
                     network_urls={"grid": f"sqlite:///{tmp_path / 'grid.db'}"}, env={})
    with TestClient(app, client=LOCAL) as c:   # no API token: actions are accepted from this machine
        yield c


@pytest.fixture
def forecast_client(db_url, tmp_path):
    """Like ``client``, with a small synthetic forecaster: the predictive controller needs one, and the
    trained models are git-ignored (a fresh clone or CI has none)."""
    app = create_app(with_tiny_forecaster(load_config(env={}), tmp_path), database_url=db_url,
                     network_urls={"grid": f"sqlite:///{tmp_path / 'grid.db'}"}, env={})
    with TestClient(app, client=LOCAL) as c:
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


def test_network_endpoints(client):
    assert {"single", "grid"} <= set(client.get("/api/networks").json()["networks"])
    grid = client.get("/api/network", params={"name": "grid"}).json()
    assert [j["id"] for j in grid["junctions"]] == ["A", "B", "C", "D"]
    pos = {j["id"]: (j["x"], j["y"]) for j in grid["junctions"]}
    assert pos["A"][1] > pos["C"][1] and pos["B"][0] > pos["A"][0]   # A is north of C, B east of A
    assert {"from": "A", "to": "C", "direction": "north"} in grid["links"] and len(grid["links"]) == 8
    assert len(grid["entries"]) == 8
    assert client.get("/api/network", params={"name": "nope"}).status_code == 404
    assert len(client.get("/api/network").json()["junctions"]) == 1

    sims = client.get("/api/simulations", params={"network": "grid"}).json()
    assert sims["network"] == "grid" and sims["intersections"] == ["A", "B", "C", "D"]
    assert {s["name"] for s in sims["scenarios"]} >= {"grid_normal", "grid_peak", "grid_corridor_surge"}
    assert sims["days"] == []   # empty test database for the grid
    ctl = {c["name"]: c for c in sims["controllers"]}
    assert ctl["fixed_coordinated"]["available"] and ctl["adaptive"]["available"]
    assert not ctl["rl"]["available"] and "single intersection" in ctl["rl"]["reason"]
    single = {c["name"]: c for c in client.get("/api/simulations").json()["controllers"]}
    assert not single["marl"]["available"] and "multi-intersection" in single["marl"]["reason"]
    assert [i["id"] for i in client.get("/api/intersections", params={"network": "grid"}).json()] == ["A", "B", "C", "D"]
    assert client.post("/api/simulations/run",
                       json={"controller": "adaptive", "network": "grid", "scenario": "normal"}).status_code == 422
    assert client.post("/api/simulations/run",
                       json={"controller": "adaptive", "network": "nope", "scenario": "normal"}).status_code == 422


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
def test_live_grid_run_reports_every_junction(client):
    r = client.post("/api/simulations/run", json={"controller": "fixed_coordinated", "network": "grid",
                                                   "scenario": "grid_peak", "duration": 300, "speed": 0})
    assert r.status_code == 200 and r.json()["network"] == "grid"
    assert _wait_for(lambda: client.get("/api/traffic/current").status_code == 200)
    assert _wait_for(lambda: client.get("/api/traffic/current").json()["sim_time"] >= 60)
    snap = client.get("/api/traffic/current").json()
    assert snap["network"] == "grid" and set(snap["intersections"]) == {"A", "B", "C", "D"}
    assert snap["intersection_id"] == "A" and snap["directions"] == snap["intersections"]["A"]["directions"]
    for junction in snap["intersections"].values():
        assert junction["decision"]["headline"] and junction["controller"] == "fixed_coordinated"
    assert "avg_queue_D" in snap["metrics"]
    point = client.get("/api/traffic/recent", params={"seconds": 5}).json()[-1]
    assert "C.north_queue" in point and "D.total_queue" in point
    client.post("/api/simulations/stop")
    actions = sorted(client.app.state.live.recent_actions, key=lambda a: a["sim_time"])
    for j in "ABCD":
        validate_sequence([SignalPhase(a["phase"]) for a in actions if a["intersection_id"] == j])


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


def test_emergency_options_and_validation(client):
    sims = client.get("/api/simulations").json()
    assert {"ambulance_single", "multiple_emergency"} <= {s["name"] for s in sims["scenarios"] if s["emergency"]}
    assert {t["type"] for t in sims["emergency"]["types"]} == {"ambulance", "fire_truck", "police"}
    assert sims["emergency"]["endpoints"] == ["east", "north", "south", "west"]
    grid = client.get("/api/simulations", params={"network": "grid"}).json()
    assert "emergency_multi_intersection" in {s["name"] for s in grid["scenarios"] if s["emergency"]}
    assert "wA" in grid["emergency"]["endpoints"]
    body = {"type": "ambulance", "origin": "north", "destination": "south"}
    assert client.post("/api/emergency/register", json=body).status_code == 409        # nothing running
    assert client.post("/api/emergency/register", json={**body, "type": "taxi"}).status_code == 422
    assert client.get("/api/emergency/vehicles").status_code == 404
    assert client.get("/api/emergency/active").json()["vehicles"] == []


@pytest.mark.sumo
def test_live_emergency_corridor_on_the_grid(client):
    r = client.post("/api/simulations/run", json={"controller": "adaptive", "network": "grid",
                                                   "scenario": "emergency_multi_intersection", "duration": 900,
                                                   "speed": 60})
    assert r.status_code == 200 and r.json()["emergency_priority"] is True
    seen: dict = {}

    def corridor_visible() -> bool:   # keep the first snapshot in which a junction shows the emergency
        r = client.get("/api/traffic/current")
        if r.status_code == 200 and any(j["emergency_status"] for j in r.json()["intersections"].values()):
            seen["snap"] = r.json()
        return "snap" in seen

    assert _wait_for(corridor_visible)
    snap = seen["snap"]
    statuses = {j: s["emergency_status"] for j, s in snap["intersections"].items() if s["emergency_status"]}
    assert statuses and all(s["vehicle_id"] == "ambulance_01" for s in statuses.values())
    assert snap["emergency"]["events"][0]["timestamp"]                         # clock time for the log
    assert _wait_for(lambda: client.get("/api/emergency/corridors").json()["corridors"][0]["state"] == "COMPLETED",
                     timeout=120)
    client.post("/api/simulations/stop")
    corridors = client.get("/api/emergency/corridors").json()["corridors"]
    assert corridors[0]["route"] == ["A", "B", "D"] and corridors[0]["state"] == "COMPLETED"
    detail = client.get("/api/emergency/ambulance_01").json()
    assert [e["intersection_id"] for e in detail["events"] if e["kind"] == "passed"] == ["A", "B", "D"]
    assert client.get("/api/emergency/nobody").status_code == 404
    phases = [SignalPhase(a["phase"]) for a in sorted(client.app.state.live.recent_actions, key=lambda a: a["sim_time"])
              if a["intersection_id"] == "B"]
    validate_sequence(phases)


@pytest.mark.sumo
def test_dispatch_an_emergency_vehicle_into_a_live_run(forecast_client):
    client = forecast_client
    r = client.post("/api/simulations/run", json={"controller": "predictive", "scenario": "normal", "duration": 900,
                                                   "speed": 30})
    assert r.status_code == 200
    assert _wait_for(lambda: client.get("/api/traffic/current").status_code == 200)
    reply = client.post("/api/emergency/register", json={"type": "police", "origin": "west", "destination": "east"})
    assert reply.status_code == 200, reply.text
    vid = reply.json()["data"]["vehicle_id"]
    assert reply.json()["data"]["edges"] == ["W_in", "E_out"]
    assert _wait_for(lambda: any(v["id"] == vid for v in client.get("/api/emergency/vehicles").json()["vehicles"]))
    assert client.post("/api/emergency/register",
                       json={"type": "police", "origin": "west", "destination": "west"}).status_code == 422
    client.post("/api/simulations/stop")
