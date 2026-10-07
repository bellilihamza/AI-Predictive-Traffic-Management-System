"""Per-step metric collection from TrafficState snapshots."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.traffic.state import Direction, TrafficState


@dataclass
class StepMetricsCollector:
    """Accumulates one row per observed TrafficState for one intersection."""

    rows: list[dict[str, Any]] = field(default_factory=list)

    def record(self, state: TrafficState) -> None:
        inter = state.intersection()
        row: dict[str, Any] = {
            "sim_time": state.sim_time,
            "signal_phase": inter.signal_phase.value,
            "time_in_phase": inter.time_in_phase,
        }
        total_queue = 0
        for d in Direction:
            ds = inter[d]
            total_queue += ds.queue_length
            row[f"{d.value}_vehicles"] = ds.vehicle_count
            row[f"{d.value}_queue"] = ds.queue_length
            row[f"{d.value}_density"] = round(ds.density, 4)
            row[f"{d.value}_speed_kmh"] = round(ds.average_speed, 2)
            row[f"{d.value}_wait"] = round(ds.waiting_time, 2)
            row[f"{d.value}_throughput"] = ds.throughput
            row[f"{d.value}_arrivals"] = ds.arrivals
        row["total_queue"] = total_queue
        self.rows.append(row)

    def summary(self) -> dict[str, float]:
        """Queue statistics over the recorded steps."""
        if not self.rows:
            return {"avg_queue_length": 0.0, "max_queue_length": 0, "max_total_queue": 0}
        n = len(self.rows)
        per_dir_max = max(max(r[f"{d.value}_queue"] for d in Direction) for r in self.rows)
        out: dict[str, float] = {
            # Average number of halted vehicles at the whole intersection per step.
            "avg_queue_length": sum(r["total_queue"] for r in self.rows) / n,
            # Longest queue observed on any single approach.
            "max_queue_length": per_dir_max,
            "max_total_queue": max(r["total_queue"] for r in self.rows),
        }
        for d in Direction:
            out[f"avg_queue_{d.value}"] = sum(r[f"{d.value}_queue"] for r in self.rows) / n
        return out
