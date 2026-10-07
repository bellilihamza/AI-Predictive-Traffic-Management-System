from datetime import datetime

import pytest

from src.database.database import get_engine, init_db
from src.database.repository import TrafficRepository


@pytest.fixture
def repo(tmp_path):
    engine = get_engine(f"sqlite:///{tmp_path / 't.db'}")
    init_db(engine)
    return TrafficRepository(engine)


def _run(run_id="R1"):
    return {"id": run_id, "purpose": "history", "scenario": "day", "day_type": "weekday",
            "start_time": datetime(2026, 3, 2, 6), "duration_s": 600.0, "controller": "adaptive", "seed": 1,
            "model_version": None, "source": "SUMO", "is_synthetic": True, "metrics": {"avg_waiting_time": 3.2}}


def _obs(run_id, minute, direction="north"):
    return {"run_id": run_id, "timestamp": datetime(2026, 3, 2, 6, minute), "intersection_id": "I01",
            "direction": direction, "samples": 60, "vehicle_count": 3.0, "queue_length": 1.0, "max_queue": 2,
            "density": 0.04, "average_speed": 30.0, "waiting_time": 2.0, "stopped_vehicles": 1.0, "throughput": 4,
            "arrivals": 5, "green_duration": 30.0, "signal_phase": "NS_GREEN", "source": "SUMO"}


def test_round_trip(repo):
    repo.ensure_intersection("I01", "test")
    repo.save_run(_run())
    assert repo.add_observations([_obs("R1", m) for m in (1, 0)]) == 2
    df = repo.observations()
    assert list(df.timestamp.dt.minute) == [0, 1]  # ordered by time
    assert df.day_type.unique().tolist() == ["weekday"]
    assert bool(df.is_synthetic.all())
    assert repo.runs("history").metrics.iloc[0]["avg_waiting_time"] == 3.2


def test_duplicate_run_requires_replace(repo):
    repo.save_run(_run())
    repo.add_observations([_obs("R1", 0)])
    with pytest.raises(ValueError):
        repo.save_run(_run())
    repo.save_run(_run(), replace=True)
    assert repo.observations().empty  # old rows removed with the run


def test_purpose_filter(repo):
    repo.save_run(_run("H"))
    repo.save_run({**_run("E"), "purpose": "evaluation"})
    repo.add_observations([_obs("H", 0), _obs("E", 0)])
    assert repo.observations("history").run_id.unique().tolist() == ["H"]
    assert len(repo.observations(None)) == 2


def test_model_versions_are_unique(repo):
    row = {"id": "rf_v1", "name": "rf", "version": 1, "path": "models/x", "targets": ["a"], "metrics": {}, "data_window": {}}
    repo.register_model(row)
    with pytest.raises(ValueError):
        repo.register_model(row)
    assert repo.model_versions().id.tolist() == ["rf_v1"]


def test_database_url_per_network(monkeypatch):
    from src.database.database import database_url

    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert database_url().endswith("datasets/traffic.db")
    assert database_url(network="single").endswith("datasets/traffic.db")
    assert database_url(network="grid").endswith("datasets/traffic_grid.db")
    assert database_url("sqlite:///x.db", network="grid") == "sqlite:///x.db"


def test_emergency_vehicles_and_events_roundtrip(repo):
    repo.save_run(_run("EMR"))
    record = {
        "vehicles": [{"id": "ambulance_01", "type": "ambulance", "priority_level": 100.0, "status": "completed",
                      "destination": "S_out", "route": ["N_in", "S_out"], "detected_at": 601.0, "completed_at": 638.0,
                      "corridor": {"state": "COMPLETED", "route": ["I01"], "junctions": []}}],
        "events": [{"t": 601.0, "kind": "detected", "vehicle_id": "ambulance_01", "vehicle_type": "ambulance",
                    "intersection_id": None, "eta": None, "phase": None, "message": "detected", "detail": {}},
                   {"t": 601.0, "kind": "active", "vehicle_id": "ambulance_01", "vehicle_type": "ambulance",
                    "intersection_id": "I01", "eta": 17.0, "phase": "EW_GREEN", "message": "active",
                    "detail": {"group": "NS"}}],
        "metrics": {"ev_vehicles": [{"id": "ambulance_01", "travel_time": 37.0}]},
    }
    assert repo.add_emergency("EMR", record, datetime(2026, 3, 2, 6)) == (1, 2)
    vehicles = repo.emergency_vehicles("EMR")
    assert vehicles.iloc[0]["external_id"] == "ambulance_01" and vehicles.iloc[0]["metrics"]["travel_time"] == 37.0
    assert str(vehicles.iloc[0]["completed_at"]) == "2026-03-02 06:10:38"
    events = repo.emergency_events("EMR")
    assert list(events["event_type"]) == ["detected", "active"] and events.iloc[1]["phase"] == "EW_GREEN"
    repo.save_run(_run("EMR"), replace=True)          # replacing a run removes its emergency rows too
    assert repo.emergency_events("EMR").empty and repo.emergency_vehicles("EMR").empty
