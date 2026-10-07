"""ORM models for the historical traffic database (spec section 18)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Intersection(Base):
    __tablename__ = "intersections"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(128))
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    configuration: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class SimulationRun(Base):
    __tablename__ = "simulation_runs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # experiment id
    created_at: Mapped[datetime] = mapped_column(DateTime)
    purpose: Mapped[str] = mapped_column(String(32))               # history | evaluation | test
    scenario: Mapped[str] = mapped_column(String(64))
    day_type: Mapped[str | None] = mapped_column(String(16), nullable=True)
    start_time: Mapped[datetime] = mapped_column(DateTime)         # clock time of simulation second 0
    duration_s: Mapped[float] = mapped_column(Float)
    controller: Mapped[str] = mapped_column(String(32))
    seed: Mapped[int] = mapped_column(Integer)
    model_version: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source: Mapped[str] = mapped_column(String(16), default="SUMO")
    is_synthetic: Mapped[bool] = mapped_column(Boolean, default=True)
    metrics: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class TrafficObservation(Base):
    """One-minute aggregate for one approach."""

    __tablename__ = "traffic_observations"
    __table_args__ = (Index("ix_obs_run_dir_time", "run_id", "direction", "timestamp"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("simulation_runs.id", ondelete="CASCADE"))
    timestamp: Mapped[datetime] = mapped_column(DateTime)          # start of the minute
    intersection_id: Mapped[str] = mapped_column(String(32))
    direction: Mapped[str] = mapped_column(String(8))
    lane_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    samples: Mapped[int] = mapped_column(Integer)                  # observations in the minute
    vehicle_count: Mapped[float] = mapped_column(Float)            # mean over the minute
    queue_length: Mapped[float] = mapped_column(Float)             # mean over the minute
    max_queue: Mapped[int] = mapped_column(Integer)
    density: Mapped[float] = mapped_column(Float)
    average_speed: Mapped[float] = mapped_column(Float)            # km/h
    waiting_time: Mapped[float] = mapped_column(Float)             # s
    stopped_vehicles: Mapped[float] = mapped_column(Float)
    throughput: Mapped[int] = mapped_column(Integer)               # vehicles that left in the minute
    arrivals: Mapped[int] = mapped_column(Integer)                 # vehicles that arrived in the minute
    green_duration: Mapped[float] = mapped_column(Float)           # seconds of green in the minute
    signal_phase: Mapped[str] = mapped_column(String(16))          # phase at the end of the minute
    source: Mapped[str] = mapped_column(String(16), default="SUMO")


class TrafficPrediction(Base):
    __tablename__ = "traffic_predictions"
    __table_args__ = (Index("ix_pred_run_time", "run_id", "created_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str | None] = mapped_column(ForeignKey("simulation_runs.id", ondelete="CASCADE"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime)         # (simulated) time the prediction was made
    target_timestamp: Mapped[datetime] = mapped_column(DateTime)
    horizon_min: Mapped[int] = mapped_column(Integer)
    intersection_id: Mapped[str] = mapped_column(String(32))
    direction: Mapped[str] = mapped_column(String(8))
    predicted_arrivals: Mapped[float | None] = mapped_column(Float, nullable=True)
    predicted_vehicle_count: Mapped[float | None] = mapped_column(Float, nullable=True)
    predicted_queue_length: Mapped[float | None] = mapped_column(Float, nullable=True)
    predicted_density: Mapped[float | None] = mapped_column(Float, nullable=True)
    predicted_waiting_time: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_version: Mapped[str] = mapped_column(String(64))


class SignalAction(Base):
    __tablename__ = "signal_actions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("simulation_runs.id", ondelete="CASCADE"))
    timestamp: Mapped[datetime] = mapped_column(DateTime)
    intersection_id: Mapped[str] = mapped_column(String(32))
    phase: Mapped[str] = mapped_column(String(16))
    action: Mapped[str] = mapped_column(String(32))
    green_duration: Mapped[float | None] = mapped_column(Float, nullable=True)  # duration of the phase that ended
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    controller_type: Mapped[str] = mapped_column(String(32))


class Event(Base):
    """Injected synthetic incidents (sudden surges), for analysis only."""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("simulation_runs.id", ondelete="CASCADE"))
    intersection_id: Mapped[str] = mapped_column(String(32))
    direction: Mapped[str] = mapped_column(String(8))
    kind: Mapped[str] = mapped_column(String(32))
    start: Mapped[datetime] = mapped_column(DateTime)
    end: Mapped[datetime] = mapped_column(DateTime)
    magnitude: Mapped[float] = mapped_column(Float)


class EmergencyVehicleRecord(Base):
    """One emergency vehicle of a run with its green corridor and metrics (milestone 6)."""

    __tablename__ = "emergency_vehicles"
    __table_args__ = (Index("ix_ev_run", "run_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("simulation_runs.id", ondelete="CASCADE"))
    external_id: Mapped[str] = mapped_column(String(64))            # vehicle id in the source (SUMO id)
    type: Mapped[str] = mapped_column(String(32))
    priority_level: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(16))
    destination: Mapped[str | None] = mapped_column(String(64), nullable=True)
    route: Mapped[list | None] = mapped_column(JSON, nullable=True)   # edges
    corridor: Mapped[dict | None] = mapped_column(JSON, nullable=True)   # junction plans and corridor state
    detected_at: Mapped[datetime] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    metrics: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class EmergencyEventRecord(Base):
    """Emergency priority decisions and corridor transitions (signal changes stay in signal_actions)."""

    __tablename__ = "emergency_events"
    __table_args__ = (Index("ix_eev_run_time", "run_id", "timestamp"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("simulation_runs.id", ondelete="CASCADE"))
    vehicle_id: Mapped[str] = mapped_column(String(64))             # external id
    vehicle_type: Mapped[str] = mapped_column(String(32))
    intersection_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    event_type: Mapped[str] = mapped_column(String(16))             # detected, planned, active, conflict, ...
    timestamp: Mapped[datetime] = mapped_column(DateTime)
    eta: Mapped[float | None] = mapped_column(Float, nullable=True)
    phase: Mapped[str | None] = mapped_column(String(16), nullable=True)   # signal phase when it happened
    decision: Mapped[str] = mapped_column(Text)                      # human-readable message
    reason: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # e.g. random_forest_v1
    name: Mapped[str] = mapped_column(String(32))
    version: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    path: Mapped[str] = mapped_column(String(256))
    targets: Mapped[list | None] = mapped_column(JSON, nullable=True)
    metrics: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    data_window: Mapped[dict | None] = mapped_column(JSON, nullable=True)
