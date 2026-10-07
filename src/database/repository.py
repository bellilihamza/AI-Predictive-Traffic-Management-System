"""Read/write helpers so the rest of the project never builds SQL by hand."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable, Mapping

import pandas as pd
from sqlalchemy import Engine, delete, insert, select

from src.database.database import session_scope
from src.database.models import (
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
                for model in (TrafficObservation, TrafficPrediction, SignalAction, Event):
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

    def model_versions(self) -> pd.DataFrame:
        with self.engine.connect() as conn:
            return pd.read_sql(select(ModelVersion), conn)
