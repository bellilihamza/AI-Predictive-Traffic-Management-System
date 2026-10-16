"""Run-level evaluation metrics (spec section 43).

Trip-based metrics come from SUMO's tripinfo output, which records every
vehicle that completed its route.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping


@dataclass(frozen=True)
class TripRecord:
    vehicle_id: str
    depart_edge: str
    duration: float        # travel time, s
    waiting_time: float    # s spent with speed < 0.1 m/s
    waiting_count: int     # number of stops
    time_loss: float       # s lost compared to free flow
    arrival: float = 0.0   # simulation time the vehicle finished its route
    depart: float = 0.0    # simulation time the vehicle entered the network
    vaporized: str = ""    # non-empty if the vehicle was removed instead of arriving
    co2_mg: float | None = None
    fuel_mg: float | None = None
    vtype: str = ""


def parse_tripinfo(path: str | Path) -> list[TripRecord]:
    """Parse a SUMO tripinfo XML file."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"tripinfo file not found: {path}")
    trips: list[TripRecord] = []
    for _, elem in ET.iterparse(path, events=("end",)):
        if elem.tag != "tripinfo":
            continue
        emissions = elem.find("emissions")
        depart_lane = elem.get("departLane", "")
        trips.append(
            TripRecord(
                vehicle_id=elem.get("id", ""),
                depart_edge=depart_lane.rsplit("_", 1)[0] if depart_lane else "",
                duration=float(elem.get("duration", 0)),
                waiting_time=float(elem.get("waitingTime", 0)),
                waiting_count=int(elem.get("waitingCount", 0)),
                time_loss=float(elem.get("timeLoss", 0)),
                arrival=float(elem.get("arrival", 0)),
                depart=float(elem.get("depart", 0)),
                vaporized=elem.get("vaporized", ""),
                co2_mg=float(emissions.get("CO2_abs")) if emissions is not None and emissions.get("CO2_abs") else None,
                fuel_mg=float(emissions.get("fuel_abs")) if emissions is not None and emissions.get("fuel_abs") else None,
                vtype=elem.get("vType", ""),
            )
        )
        elem.clear()
    return trips


def jain_fairness(values: Iterable[float]) -> float:
    """Jain's fairness index: 1 = perfectly equal, 1/n = maximally unequal.

    Applied to per-direction mean waiting times; an all-zero input counts as fair.
    """
    values = [float(v) for v in values]
    if not values:
        raise ValueError("jain_fairness needs at least one value")
    if any(v < 0 for v in values):
        raise ValueError("jain_fairness expects non-negative values")
    sq = sum(v * v for v in values)
    if sq == 0:
        return 1.0
    return sum(values) ** 2 / (len(values) * sq)


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _quantile(values: list[float], q: float) -> float:
    """Quantile with linear interpolation between ranks (numpy's default); 0 for no values."""
    if not values:
        return 0.0
    xs = sorted(values)
    pos = (len(xs) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)


def trip_metrics(trips: list[TripRecord], approaches: Mapping[str, str], duration_s: float) -> dict[str, float | None]:
    """Aggregate trip-level metrics, including per-direction waits and fairness.

    ``duration_s`` is the demand period; throughput counts trips completed
    within it. Trips finishing during the drain period still count for
    waiting/travel-time metrics so a controller that leaves vehicles stuck is
    not rewarded by dropping them from the averages.
    """
    removed = sum(1 for t in trips if t.vaporized)
    trips = [t for t in trips if not t.vaporized]
    edge_to_dir = {edge: d for d, edge in approaches.items()}
    by_dir: dict[str, list[float]] = defaultdict(list)
    for t in trips:
        if t.depart_edge in edge_to_dir:
            by_dir[edge_to_dir[t.depart_edge]].append(t.waiting_time)

    per_dir_wait = {d: _mean(by_dir.get(d, [])) for d in approaches}
    co2 = [t.co2_mg for t in trips if t.co2_mg is not None]
    fuel = [t.fuel_mg for t in trips if t.fuel_mg is not None]
    in_period = sum(1 for t in trips if t.arrival <= duration_s)
    out: dict[str, float | None] = {
        "completed_trips": len(trips),
        "removed_trips": removed,
        "throughput_per_hour": in_period * 3600.0 / duration_s if duration_s > 0 else 0.0,
        "avg_waiting_time": _mean([t.waiting_time for t in trips]),
        "max_waiting_time": max((t.waiting_time for t in trips), default=0.0),
        "p95_waiting_time": _quantile([t.waiting_time for t in trips], 0.95),
        "avg_travel_time": _mean([t.duration for t in trips]),
        "avg_time_loss": _mean([t.time_loss for t in trips]),
        "avg_stops": _mean([float(t.waiting_count) for t in trips]),
        "avg_co2_g": _mean(co2) / 1000.0 if co2 else None,
        "avg_fuel_g": _mean(fuel) / 1000.0 if fuel else None,
        "fairness_jain_wait": jain_fairness(per_dir_wait.values()) if per_dir_wait else 1.0,
        "worst_direction_avg_wait": max(per_dir_wait.values(), default=0.0),
    }
    for d, w in per_dir_wait.items():
        out[f"avg_wait_{d}"] = w
    return out


def window_metrics(trips: list[TripRecord], minute_rows: list[dict], start_s: float, end_s: float
                   ) -> dict[str, float]:
    """Metrics for trips that departed in [start_s, end_s) and minutes inside that window.

    ``minute_rows`` carry a ``sim_minute`` key (minutes since simulation start)
    so queues can be restricted to the same window.
    """
    sel = [t for t in trips if not t.vaporized and start_s <= t.depart < end_s]
    rows = [r for r in minute_rows if start_s <= r["sim_minute"] * 60 < end_s]
    return {
        "trips": len(sel),
        "avg_waiting_time": _mean([t.waiting_time for t in sel]),
        "avg_travel_time": _mean([t.duration for t in sel]),
        "avg_stops": _mean([float(t.waiting_count) for t in sel]),
        "max_queue": max((r["max_queue"] for r in rows), default=0),
        # Mean halted vehicles at the whole intersection (rows are per approach).
        "avg_queue": sum(r["queue_length"] for r in rows) / len({r["sim_minute"] for r in rows}) if rows else 0.0,
    }
