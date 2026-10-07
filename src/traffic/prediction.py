"""Forecast object passed to controllers (independent of the model that produced it)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Mapping

from src.traffic.state import Direction, PhaseGroup

QUANTITIES = ("arrivals", "vehicle_count", "queue")


@dataclass(frozen=True)
class TrafficPrediction:
    """Forecast made at ``created_at`` (end of the last complete minute).

    ``values[h][direction]`` holds, for horizon ``h`` minutes:
    * ``arrivals``: vehicles expected to arrive in the next h minutes;
    * ``vehicle_count`` / ``queue``: expected mean during minute +h.
    ``warmup`` is True while there is not yet enough history and the forecast
    comes from the historical-average fallback. No confidence is reported
    because the models are not calibrated (spec section 49).
    """

    created_at: datetime
    values: Mapping[int, Mapping[Direction, Mapping[str, float]]]
    model_version: str
    warmup: bool = False

    @property
    def horizons(self) -> tuple[int, ...]:
        return tuple(sorted(self.values))

    def get(self, direction: Direction | str, horizon: int, quantity: str = "arrivals") -> float:
        return float(self.values[horizon][Direction(direction)][quantity])

    def arrival_rate(self, direction: Direction | str, horizon: int) -> float:
        """Expected arrivals per minute over the next ``horizon`` minutes."""
        return self.get(direction, horizon, "arrivals") / horizon

    def group_arrival_rate(self, group: PhaseGroup, horizon: int) -> float:
        return sum(self.arrival_rate(d, horizon) for d in group.directions)

    def to_rows(self) -> list[dict[str, Any]]:
        rows = []
        for h, per_dir in self.values.items():
            for d, v in per_dir.items():
                rows.append({
                    "created_at": self.created_at,
                    "target_timestamp": self.created_at + timedelta(minutes=h),
                    "horizon_min": h,
                    "direction": d.value,
                    "predicted_arrivals": round(float(v["arrivals"]), 3),
                    "predicted_vehicle_count": round(float(v["vehicle_count"]), 3),
                    "predicted_queue_length": round(float(v["queue"]), 3),
                    "model_version": self.model_version,
                })
        return rows
