"""Aggregate a per-second TrafficState stream into one-minute rows per approach.

Source-agnostic: works on any TrafficState (SUMO now, camera later). Used both
to store history and to feed the online predictor, so training and inference
see exactly the same features.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from src.traffic.state import Direction, TrafficState


@dataclass
class _MinuteBucket:
    minute: datetime
    samples: int = 0
    sums: dict[Direction, dict[str, float]] = field(default_factory=dict)
    max_queue: dict[Direction, int] = field(default_factory=dict)
    green_seconds: dict[Direction, float] = field(default_factory=dict)
    last_phase: str = ""


MEAN_FIELDS = ("vehicle_count", "queue_length", "density", "average_speed", "waiting_time", "stopped_vehicles")
SUM_FIELDS = ("throughput", "arrivals")


class MinuteAggregator:
    """Feed TrafficStates in time order; completed minutes are returned as rows.

    Each row: timestamp (start of minute), intersection_id, direction, samples,
    means of MEAN_FIELDS, max_queue, sums of SUM_FIELDS, green_duration (seconds
    the approach had green), signal_phase (at the last sample of the minute).
    """

    def __init__(self, intersection_id: str | None = None, step_seconds: float = 1.0) -> None:
        self.intersection_id = intersection_id
        self.step_seconds = step_seconds
        self._bucket: _MinuteBucket | None = None

    def add(self, state: TrafficState) -> list[dict[str, Any]]:
        inter = state.intersection(self.intersection_id)
        self.intersection_id = inter.intersection_id
        minute = datetime.fromisoformat(state.timestamp).replace(second=0, microsecond=0, tzinfo=None)
        completed: list[dict[str, Any]] = []
        if self._bucket is not None and minute != self._bucket.minute:
            if minute < self._bucket.minute:
                raise ValueError("TrafficStates must be added in time order")
            completed = self._rows(self._bucket)
            self._bucket = None
        if self._bucket is None:
            self._bucket = _MinuteBucket(minute)
        b = self._bucket
        b.samples += 1
        b.last_phase = inter.signal_phase.value
        served = inter.signal_phase.group.directions if inter.signal_phase.is_green else ()
        for d in Direction:
            ds = inter[d]
            sums = b.sums.setdefault(d, {f: 0.0 for f in MEAN_FIELDS + SUM_FIELDS})
            for f in MEAN_FIELDS + SUM_FIELDS:
                sums[f] += getattr(ds, f)
            b.max_queue[d] = max(b.max_queue.get(d, 0), ds.queue_length)
            b.green_seconds[d] = b.green_seconds.get(d, 0.0) + (self.step_seconds if d in served else 0.0)
        return completed

    def flush(self) -> list[dict[str, Any]]:
        """Rows of the current (possibly partial) minute."""
        if self._bucket is None:
            return []
        rows = self._rows(self._bucket)
        self._bucket = None
        return rows

    def _rows(self, b: _MinuteBucket) -> list[dict[str, Any]]:
        rows = []
        for d in Direction:
            sums = b.sums[d]
            row: dict[str, Any] = {
                "timestamp": b.minute,
                "intersection_id": self.intersection_id,
                "direction": d.value,
                "samples": b.samples,
                "max_queue": b.max_queue[d],
                "green_duration": b.green_seconds[d],
                "signal_phase": b.last_phase,
            }
            for f in MEAN_FIELDS:
                row[f] = sums[f] / b.samples
            for f in SUM_FIELDS:
                row[f] = int(sums[f])
            rows.append(row)
        return rows
