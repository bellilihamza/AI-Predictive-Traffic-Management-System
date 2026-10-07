"""Pure feature calculations used to build a TrafficState (spec section 15)."""

from __future__ import annotations

from typing import Iterable


def lane_capacity(lane_length_m: float, vehicle_spacing_m: float = 7.5) -> float:
    """Maximum number of vehicles that physically fit on a lane when jammed."""
    if lane_length_m <= 0 or vehicle_spacing_m <= 0:
        raise ValueError("lane length and vehicle spacing must be positive")
    return lane_length_m / vehicle_spacing_m


def approach_capacity(lane_lengths_m: Iterable[float], vehicle_spacing_m: float = 7.5) -> float:
    return sum(lane_capacity(length, vehicle_spacing_m) for length in lane_lengths_m)


def density(vehicle_count: int, capacity: float) -> float:
    """Normalised density: 0 = empty, 1 = jammed. Clamped to [0, 1]."""
    if capacity <= 0:
        raise ValueError("capacity must be positive")
    return max(0.0, min(1.0, vehicle_count / capacity))


def mean_or_zero(values: Iterable[float]) -> float:
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def ms_to_kmh(speed_ms: float) -> float:
    return speed_ms * 3.6


def count_stopped(speeds_ms: Iterable[float], threshold_ms: float = 0.1) -> int:
    """Vehicles slower than the threshold count as stopped."""
    return sum(1 for s in speeds_ms if s < threshold_ms)


def departed_vehicles(previous_ids: set[str], current_ids: set[str]) -> int:
    """Vehicles present on the approach last observation but gone now = throughput."""
    return len(previous_ids - current_ids)


def arrived_vehicles(previous_ids: set[str], current_ids: set[str]) -> int:
    """Vehicles on the approach now that were not there last observation = arrivals."""
    return len(current_ids - previous_ids)
