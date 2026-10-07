"""The common TrafficState abstraction (spec section 4).

Every data source (SUMO today, YOLO + tracking later) produces these objects
and every controller consumes them. Nothing in here knows about SUMO or YOLO.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping

from src.errors import InvalidTrafficStateError


class Direction(str, Enum):
    """Approach direction: where vehicles come *from*."""

    NORTH = "north"
    SOUTH = "south"
    EAST = "east"
    WEST = "west"


class PhaseGroup(str, Enum):
    """Sets of non-conflicting approaches that receive green together."""

    NS = "NS"
    EW = "EW"

    @property
    def directions(self) -> tuple[Direction, Direction]:
        return (Direction.NORTH, Direction.SOUTH) if self is PhaseGroup.NS else (Direction.EAST, Direction.WEST)

    @property
    def other(self) -> "PhaseGroup":
        return PhaseGroup.EW if self is PhaseGroup.NS else PhaseGroup.NS

    @property
    def green(self) -> "SignalPhase":
        return SignalPhase.NS_GREEN if self is PhaseGroup.NS else SignalPhase.EW_GREEN

    @property
    def yellow(self) -> "SignalPhase":
        return SignalPhase.NS_YELLOW if self is PhaseGroup.NS else SignalPhase.EW_YELLOW


class SignalPhase(str, Enum):
    NS_GREEN = "NS_GREEN"
    NS_YELLOW = "NS_YELLOW"
    EW_GREEN = "EW_GREEN"
    EW_YELLOW = "EW_YELLOW"
    ALL_RED = "ALL_RED"

    @property
    def is_green(self) -> bool:
        return self in (SignalPhase.NS_GREEN, SignalPhase.EW_GREEN)

    @property
    def is_yellow(self) -> bool:
        return self in (SignalPhase.NS_YELLOW, SignalPhase.EW_YELLOW)

    @property
    def group(self) -> PhaseGroup | None:
        """Phase group served (green or yellow) by this phase; None for ALL_RED."""
        if self in (SignalPhase.NS_GREEN, SignalPhase.NS_YELLOW):
            return PhaseGroup.NS
        if self in (SignalPhase.EW_GREEN, SignalPhase.EW_YELLOW):
            return PhaseGroup.EW
        return None


@dataclass(frozen=True)
class DirectionState:
    """Traffic measurements for one approach.

    Units: counts are vehicles, ``average_speed`` is km/h, times are seconds,
    ``density`` is normalised to [0, 1]. ``throughput`` is the number of
    vehicles that left the approach (crossed the stop line) since the previous
    observation; ``arrivals`` is the number that entered it (demand, largely
    independent of the signal controller). ``time_since_green`` is how long the approach has been
    without green (0 while it is green).
    """

    vehicle_count: int = 0
    queue_length: int = 0
    density: float = 0.0
    average_speed: float = 0.0
    waiting_time: float = 0.0
    stopped_vehicles: int = 0
    throughput: int = 0
    time_since_green: float = 0.0
    arrivals: int = 0

    def __post_init__(self) -> None:
        for name in ("vehicle_count", "queue_length", "stopped_vehicles", "throughput", "arrivals"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise InvalidTrafficStateError(f"{name} must be a non-negative int, got {value!r}")
        for name in ("density", "average_speed", "waiting_time", "time_since_green"):
            value = getattr(self, name)
            if not isinstance(value, (int, float)) or math.isnan(value) or value < 0:
                raise InvalidTrafficStateError(f"{name} must be a non-negative number, got {value!r}")
        if self.density > 1.0:
            raise InvalidTrafficStateError(f"density must be within [0, 1], got {self.density}")
        if self.queue_length > self.vehicle_count:
            raise InvalidTrafficStateError(
                f"queue_length ({self.queue_length}) cannot exceed vehicle_count ({self.vehicle_count})"
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "vehicle_count": self.vehicle_count,
            "queue_length": self.queue_length,
            "density": round(self.density, 4),
            "average_speed": round(self.average_speed, 2),
            "waiting_time": round(self.waiting_time, 2),
            "stopped_vehicles": self.stopped_vehicles,
            "throughput": self.throughput,
            "arrivals": self.arrivals,
            "time_since_green": round(self.time_since_green, 2),
        }


@dataclass(frozen=True)
class IntersectionState:
    intersection_id: str
    directions: Mapping[Direction, DirectionState]
    signal_phase: SignalPhase
    time_in_phase: float = 0.0

    def __post_init__(self) -> None:
        missing = set(Direction) - set(self.directions)
        if missing:
            raise InvalidTrafficStateError(
                f"Intersection {self.intersection_id} is missing directions: {sorted(d.value for d in missing)}"
            )
        if self.time_in_phase < 0:
            raise InvalidTrafficStateError("time_in_phase must be >= 0")

    def __getitem__(self, direction: Direction | str) -> DirectionState:
        return self.directions[Direction(direction)]

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "intersection_id": self.intersection_id,
            "signal_phase": self.signal_phase.value,
            "time_in_phase": round(self.time_in_phase, 2),
        }
        for direction in Direction:
            out[direction.value] = self.directions[direction].to_dict()
        return out


@dataclass(frozen=True)
class TrafficState:
    """Snapshot of all observed intersections at one instant."""

    timestamp: str
    sim_time: float
    intersections: Mapping[str, IntersectionState]
    source: str = "SUMO"
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.intersections:
            raise InvalidTrafficStateError("TrafficState needs at least one intersection")
        if self.source not in ("SUMO", "CAMERA"):
            raise InvalidTrafficStateError(f"Unknown source {self.source!r}; expected SUMO or CAMERA")

    def intersection(self, intersection_id: str | None = None) -> IntersectionState:
        """The given intersection, or the only one when there is exactly one."""
        if intersection_id is None:
            if len(self.intersections) != 1:
                raise KeyError("Several intersections present; pass intersection_id")
            return next(iter(self.intersections.values()))
        return self.intersections[intersection_id]

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "sim_time": self.sim_time,
            "source": self.source,
            "intersections": {k: v.to_dict() for k, v in self.intersections.items()},
        }
