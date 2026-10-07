"""Read/write helpers so the rest of the project never builds SQL by hand."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Iterable, Mapping

import pandas as pd
from sqlalchemy import Engine, delete, insert, select

from src.database.database import session_scope
from src.database.models import (
    EmergencyEventRecord,
    EmergencyVehicleRecord,
    Event,
    Intersection,
    ModelVersion,
    SignalAction,
    SimulationRun,
    TrafficObservation,
    TrafficPrediction,
)


class TrafficRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    # ----------------------------------------------------------------- writes
    def ensure_intersection(self, intersection_id: str, name: str, configuration: Mapping | None = None) -> None:
        with session_scope(self.engine) as s:
            if s.get(Intersection, intersection_id) is None:
                s.add(Intersection(id=intersection_id, name=name, configuration=dict(configuration or {})))

    def save_run(self, run: Mapping[str, Any], replace: bool = False) -> None:
        """Insert a simulation run. With ``replace`` an existing run and its rows are deleted first."""
        with session_scope(self.engine) as s:
            existing = s.get(SimulationRun, run["id"])
            if existing is not None:
                if not replace:
                    raise ValueError(f"Run {run['id']} already exists")
                for model in (TrafficObservation, TrafficPrediction, SignalAction, Event, EmergencyVehicleRecord,
                              EmergencyEventRecord):
                    s.execute(delete(model).where(model.run_id == run["id"]))
                s.delete(existing)
                s.flush()
            s.add(SimulationRun(created_at=datetime.now(), **run))

    def add_observations(self, rows: Iterable[Mapping[str, Any]]) -> int:
        return self._bulk_insert(TrafficObservation, rows)

    def add_predictions(self, rows: Iterable[Mapping[str, Any]]) -> int:
        return self._bulk_insert(TrafficPrediction, rows)

    def add_signal_actions(self, rows: Iterable[Mapping[str, Any]]) -> int:
        return self._bulk_insert(SignalAction, rows)

    def add_events(self, rows: Iterable[Mapping[str, Any]]) -> int:
        return self._bulk_insert(Event, rows)

    def add_emergency(self, run_id: str, record: Mapping[str, Any], epoch: datetime) -> tuple[int, int]:
        """Store the emergency vehicles and events of a run (``RunResult.emergency``); times relative to ``epoch``."""
        at = lambda t: None if t is None else epoch + timedelta(seconds=float(t))  # noqa: E731
        metrics = {v["id"]: v for v in record.get("metrics", {}).get("ev_vehicles", [])}
        vehicles = [{"run_id": run_id, "external_id": v["id"], "type": v["type"], "priority_level": v["priority_level"],
                     "status": v["status"], "destination": v.get("destination") or None, "route": v.get("route"),
                     "corridor": v.get("corridor"), "detected_at": at(v["detected_at"]),
                     "completed_at": at(v.get("completed_at")), "metrics": metrics.get(v["id"])}
                    for v in record.get("vehicles", [])]
        events = [{"run_id": run_id, "vehicle_id": e["vehicle_id"], "vehicle_type": e["vehicle_type"],
                   "intersection_id": e.get("intersection_id"), "event_type": e["kind"], "timestamp": at(e["t"]),
                   "eta": e.get("eta"), "phase": e.get("phase"), "decision": e.get("message", ""),
                   "reason": e.get("detail")} for e in record.get("events", [])]
        return self._bulk_insert(EmergencyVehicleRecord, vehicles), self._bulk_insert(EmergencyEventRecord, events)

    def register_model(self, row: Mapping[str, Any]) -> None:
        with session_scope(self.engine) as s:
            if s.get(ModelVersion, row["id"]) is not None:
                raise ValueError(f"Model version {row['id']} already registered")
            s.add(ModelVersion(created_at=datetime.now(), **row))

    def _bulk_insert(self, model, rows: Iterable[Mapping[str, Any]]) -> int:
        rows = [dict(r) for r in rows]
        if rows:
            with session_scope(self.engine) as s:
                s.execute(insert(model), rows)
        return len(rows)

    # ------------------------------------------------------------------ reads
    def runs(self, purpose: str | None = None) -> pd.DataFrame:
        stmt = select(SimulationRun)
        if purpose:
            stmt = stmt.where(SimulationRun.purpose == purpose)
        with self.engine.connect() as conn:
            return pd.read_sql(stmt, conn)

    def observations(self, purpose: str | None = "history", run_ids: Iterable[str] | None = None) -> pd.DataFrame:
        """Minute observations joined with run metadata, ordered by run, direction, time."""
        stmt = (
            select(TrafficObservation, SimulationRun.day_type, SimulationRun.is_synthetic)
            .join(SimulationRun, SimulationRun.id == TrafficObservation.run_id)
            .order_by(TrafficObservation.run_id, TrafficObservation.direction, TrafficObservation.timestamp)
        )
        if purpose:
            stmt = stmt.where(SimulationRun.purpose == purpose)
        if run_ids is not None:
            stmt = stmt.where(TrafficObservation.run_id.in_(list(run_ids)))
        with self.engine.connect() as conn:
            df = pd.read_sql(stmt, conn, parse_dates=["timestamp"])
        return df

    def events(self) -> pd.DataFrame:
        with self.engine.connect() as conn:
            return pd.read_sql(select(Event), conn, parse_dates=["start", "end"])

    def emergency_vehicles(self, run_id: str | None = None) -> pd.DataFrame:
        stmt = select(EmergencyVehicleRecord)
        if run_id:
            stmt = stmt.where(EmergencyVehicleRecord.run_id == run_id)
        with self.engine.connect() as conn:
            return pd.read_sql(stmt, conn, parse_dates=["detected_at", "completed_at"])

    def emergency_events(self, run_id: str | None = None) -> pd.DataFrame:
        stmt = select(EmergencyEventRecord).order_by(EmergencyEventRecord.timestamp, EmergencyEventRecord.id)
        if run_id:
            stmt = stmt.where(EmergencyEventRecord.run_id == run_id)
        with self.engine.connect() as conn:
            return pd.read_sql(stmt, conn, parse_dates=["timestamp"])

    def model_versions(self) -> pd.DataFrame:
        with self.engine.connect() as conn:
            return pd.read_sql(select(ModelVersion), conn)
