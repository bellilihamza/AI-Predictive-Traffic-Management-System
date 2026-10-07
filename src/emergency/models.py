"""Emergency vehicles, green corridors and their event log (source-agnostic: no SUMO, no YOLO).

An emergency vehicle is described to the system by an ``EmergencyVehicleObservation``:
SUMO produces them from TraCI today (``src.simulation.emergency_source``); a camera
pipeline with an emergency-vehicle classifier could produce them later. The
``EmergencyPriorityManager`` turns observations into tracked ``EmergencyVehicle``s
and one ``GreenCorridor`` per vehicle.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from src.traffic.state import Direction, PhaseGroup


class EmergencyType(str, Enum):
    """Built-in types. Priorities come from configuration (``emergency.priority``), which may add types."""

    AMBULANCE = "ambulance"
    FIRE_TRUCK = "fire_truck"
    POLICE = "police"


class EmergencyStatus(str, Enum):
    DETECTED = "detected"
    APPROACHING = "approaching"
    AT_INTERSECTION = "at_intersection"
    PASSING = "passing"
    COMPLETED = "completed"
    LOST = "lost"


class CorridorState(str, Enum):
    NONE = "NONE"
    DETECTED = "DETECTED"
    PLANNING = "PLANNING"
    PREPARING = "PREPARING"
    ACTIVE = "ACTIVE"
    PASSING = "PASSING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

    @property
    def finished(self) -> bool:
        return self in (CorridorState.COMPLETED, CorridorState.CANCELLED)


class JunctionPriority(str, Enum):
    """State of one junction inside a corridor."""

    PLANNED = "PLANNED"        # on the route, arrival beyond the preparation horizon
    PREPARING = "PREPARING"    # arrival within the horizon: the junction is being prepared
    ACTIVE = "ACTIVE"          # priority in force: green held or switch requested for the vehicle
    PASSED = "PASSED"
    CANCELLED = "CANCELLED"

    @property
    def open(self) -> bool:
        return self in (JunctionPriority.PLANNED, JunctionPriority.PREPARING, JunctionPriority.ACTIVE)


@dataclass(frozen=True)
class UpcomingJunction:
    junction_id: str
    direction: Direction        # approach the vehicle arrives from (= where it comes FROM)
    distance_m: float           # to the stop line along the route

    @property
    def group(self) -> PhaseGroup:
        return PhaseGroup.NS if self.direction in (Direction.NORTH, Direction.SOUTH) else PhaseGroup.EW


@dataclass(frozen=True)
class EmergencyVehicleObservation:
    """What a source knows about one emergency vehicle at one instant."""

    id: str
    type: str                                   # an EmergencyType value or a configured custom type
    speed: float                                # m/s
    upcoming: tuple[UpcomingJunction, ...]      # signalised junctions still ahead, in route order
    position: tuple[float, float] | None = None
    current_edge: str = ""
    current_lane: str = ""
    route: tuple[str, ...] = ()
    destination: str = ""
    confidence: float = 1.0                     # 1.0 for simulation; a vision classifier would report < 1
    source: str = "SUMO"


@dataclass
class EmergencyVehicle:
    id: str
    type: str
    priority_level: float
    detected_at: float
    status: EmergencyStatus = EmergencyStatus.DETECTED
    last_seen: float = 0.0
    speed: float = 0.0
    position: tuple[float, float] | None = None
    current_edge: str = ""
    current_lane: str = ""
    route: tuple[str, ...] = ()
    destination: str = ""
    direction: Direction | None = None          # approach of the next junction
    eta: dict[str, float] = field(default_factory=dict)   # junction id -> seconds
    completed_at: float | None = None
    source: str = "SUMO"

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id, "type": self.type, "priority_level": self.priority_level, "status": self.status.value,
            "detected_at": self.detected_at, "last_seen": self.last_seen, "speed": round(self.speed, 2),
            "position": list(self.position) if self.position else None, "current_edge": self.current_edge,
            "current_lane": self.current_lane, "route": list(self.route), "destination": self.destination,
            "direction": self.direction.value if self.direction else None,
            "eta": {k: round(v, 1) for k, v in self.eta.items()}, "completed_at": self.completed_at,
            "source": self.source,
        }


@dataclass
class JunctionPlan:
    junction_id: str
    direction: Direction
    state: JunctionPriority = JunctionPriority.PLANNED
    eta: float | None = None
    distance_m: float | None = None
    predicted_arrival: float | None = None      # sim time, fixed when the junction starts PREPARING
    active_since: float | None = None
    passed_at: float | None = None
    stops: int = 0                              # times the vehicle stopped while approaching this junction
    stopped: bool = False

    @property
    def group(self) -> PhaseGroup:
        return PhaseGroup.NS if self.direction in (Direction.NORTH, Direction.SOUTH) else PhaseGroup.EW

    def to_dict(self) -> dict[str, Any]:
        return {
            "junction_id": self.junction_id, "direction": self.direction.value, "movement": f"from {self.direction.value}",
            "group": self.group.value, "state": self.state.value,
            "eta": round(self.eta, 1) if self.eta is not None else None,
            "distance_m": round(self.distance_m, 1) if self.distance_m is not None else None,
            "predicted_arrival": self.predicted_arrival, "active_since": self.active_since,
            "passed_at": self.passed_at, "stops": self.stops,
        }


@dataclass
class GreenCorridor:
    vehicle_id: str
    created_at: float
    state: CorridorState = CorridorState.DETECTED
    junctions: list[JunctionPlan] = field(default_factory=list)
    finished_at: float | None = None

    def plan(self, junction_id: str) -> JunctionPlan | None:
        return next((j for j in self.junctions if j.junction_id == junction_id), None)

    def to_dict(self) -> dict[str, Any]:
        return {"vehicle_id": self.vehicle_id, "created_at": self.created_at, "state": self.state.value,
                "route": [j.junction_id for j in self.junctions], "finished_at": self.finished_at,
                "junctions": [j.to_dict() for j in self.junctions]}


@dataclass(frozen=True)
class EmergencyEvent:
    t: float                         # simulation seconds
    kind: str                        # detected, planned, preparing, active, conflict, passed, released,
                                     # recovery, completed, cancelled
    vehicle_id: str
    vehicle_type: str
    intersection_id: str | None = None
    eta: float | None = None
    phase: str | None = None
    message: str = ""
    detail: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"t": self.t, "kind": self.kind, "vehicle_id": self.vehicle_id, "vehicle_type": self.vehicle_type,
                "intersection_id": self.intersection_id,
                "eta": round(self.eta, 1) if self.eta is not None else None, "phase": self.phase,
                "message": self.message, "detail": self.detail}
