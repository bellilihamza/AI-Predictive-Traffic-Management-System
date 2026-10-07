"""Emergency vehicle metrics (milestone 6), kept apart from normal-traffic metrics.

Per emergency vehicle, from SUMO's tripinfo and the manager's corridor record:
travel time, delay (SUMO ``timeLoss``: time lost against driving the route at the
desired speed), waiting time, stops, stops at signalised junctions, corridor
success (planned junctions passed without stopping) and ETA error. Per priority
window: how long, how many vehicles were held red, and how long the held queue
needed to fall back to its level at the start (queue recovery).

Normal-traffic metrics are computed by ``trip_metrics`` on the other vehicles, so
the impact of priority is the paired difference to a run without priority.
"""

from __future__ import annotations

from statistics import mean
from typing import Any, Iterable, Mapping

from src.evaluation.metrics import TripRecord


def split_trips(trips: Iterable[TripRecord], ev_ids: set[str], prefixes: Mapping[str, str]
                ) -> tuple[list[TripRecord], list[TripRecord]]:
    """(normal trips, emergency trips): by vehicle id seen by the manager or by vType prefix."""
    from src.simulation.emergency_source import emergency_type_of

    normal, emergency = [], []
    for t in trips:
        is_ev = t.vehicle_id in ev_ids or (t.vtype and emergency_type_of(t.vtype, prefixes) is not None)
        (emergency if is_ev else normal).append(t)
    return normal, emergency


def _avg(values: list[float]) -> float | None:
    return round(mean(values), 2) if values else None


def emergency_metrics(ev_trips: list[TripRecord], summary: Mapping[str, Any] | None) -> dict[str, Any]:
    """Flat ``ev_*`` metrics for metrics.json plus a per-vehicle list."""
    summary = summary or {"vehicles": [], "windows": []}
    trips = {t.vehicle_id: t for t in ev_trips}
    per_vehicle = []
    for v in summary["vehicles"]:
        corridor = v["corridor"]
        plans = corridor["junctions"]
        trip = trips.get(v["id"])
        passed = [p for p in plans if p["state"] == "PASSED"]
        errors = [abs(p["passed_at"] - p["predicted_arrival"]) for p in passed if p["predicted_arrival"] is not None]
        per_vehicle.append({
            "id": v["id"], "type": v["type"], "priority_level": v["priority_level"], "corridor_state": corridor["state"],
            "route_junctions": [p["junction_id"] for p in plans],
            "travel_time": trip.duration if trip else None,
            "delay": trip.time_loss if trip else None,
            "waiting_time": trip.waiting_time if trip else None,
            "stops": trip.waiting_count if trip else None,
            "junction_stops": sum(p["stops"] for p in plans),
            "junctions_stopped_at": sum(1 for p in plans if p["stops"] > 0),
            "junctions_planned": len(plans),
            "junctions_without_stop": sum(1 for p in passed if p["stops"] == 0),
            "eta_abs_error": _avg(errors),
            "finished": trip is not None and not trip.vaporized,
        })
    for vid, trip in trips.items():   # emergency trips the manager never saw (should not happen; kept visible)
        if not any(p["id"] == vid for p in per_vehicle):
            per_vehicle.append({"id": vid, "type": trip.vtype, "travel_time": trip.duration, "delay": trip.time_loss,
                                "waiting_time": trip.waiting_time, "stops": trip.waiting_count,
                                "junction_stops": None, "junctions_planned": 0, "junctions_without_stop": 0,
                                "finished": not trip.vaporized})

    windows = summary.get("windows", [])
    planned = sum(p.get("junctions_planned", 0) for p in per_vehicle)
    clean = sum(p.get("junctions_without_stop", 0) for p in per_vehicle)
    recovery = [w["recovery_s"] for w in windows if w.get("recovery_s") is not None]
    done = [p for p in per_vehicle if p.get("travel_time") is not None]
    return {
        "ev_count": len(per_vehicle),
        "ev_finished": sum(1 for p in per_vehicle if p.get("finished")),
        "ev_avg_travel_time": _avg([p["travel_time"] for p in done]),
        "ev_avg_delay": _avg([p["delay"] for p in done]),
        "ev_avg_waiting_time": _avg([p["waiting_time"] for p in done]),
        "ev_total_stops": sum(p["stops"] for p in done) if done else None,
        "ev_junction_stops": sum(p["junction_stops"] or 0 for p in per_vehicle),
        "ev_corridor_success_rate": round(clean / planned, 3) if planned else None,
        "ev_eta_abs_error": _avg([p["eta_abs_error"] for p in per_vehicle if p.get("eta_abs_error") is not None]),
        "priority_windows": len(windows),
        "priority_seconds": round(sum(w["duration_s"] or 0 for w in windows), 1),
        "held_queue_at_release_max": max((w["held_queue_at_release"] or 0 for w in windows), default=None),
        "queue_recovery_s_avg": _avg(recovery),
        "queue_recovery_s_max": max(recovery) if recovery else None,
        "windows_not_recovered": sum(1 for w in windows if w.get("end") is not None and w.get("recovery_s") is None),
        "ev_vehicles": per_vehicle,
    }
