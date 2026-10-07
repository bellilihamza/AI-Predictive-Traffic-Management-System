"""Predicted-congestion alerts (spec section 49).

An alert is raised when the forecast for an approach exceeds configured
thresholds. The forecasting models are not calibrated, so alerts carry **no
confidence value** (spec: do not display fake confidence).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from typing import Any, Mapping

from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction

RISK_ORDER = {"low": 0, "medium": 1, "high": 2}

# Default thresholds: predicted arrivals per minute on one approach (2 lanes, ~1800 veh/h/lane of green).
DEFAULT_THRESHOLDS: Mapping[str, float] = {"medium": 12.0, "high": 18.0}


@dataclass(frozen=True)
class CongestionAlert:
    direction: str
    risk: str                    # medium | high
    horizon_min: int
    expected_time: datetime      # end of the forecast window
    predicted_arrivals_per_min: float
    predicted_vehicles: float
    predicted_queue: float
    model_version: str
    warmup: bool
    confidence: str = "not available (model not calibrated)"

    @property
    def message(self) -> str:
        return (f"Predicted {self.risk} congestion on {self.direction.upper()} within {self.horizon_min} min "
                f"({self.predicted_arrivals_per_min:.1f} veh/min expected)")

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["expected_time"] = self.expected_time.isoformat()
        d["message"] = self.message
        return d


def congestion_alerts(prediction: TrafficPrediction | None,
                      thresholds: Mapping[str, float] = DEFAULT_THRESHOLDS) -> list[CongestionAlert]:
    """Alerts for every approach and horizon whose predicted arrival rate reaches a threshold.

    Only the most severe horizon per approach is reported. Sorted high -> medium.
    """
    if prediction is None:
        return []
    medium, high = float(thresholds["medium"]), float(thresholds["high"])
    if high < medium:
        raise ValueError("high threshold must be >= medium threshold")
    best: dict[str, CongestionAlert] = {}
    for h in prediction.horizons:
        for d in Direction:
            rate = prediction.arrival_rate(d, h)
            if rate < medium:
                continue
            risk = "high" if rate >= high else "medium"
            alert = CongestionAlert(
                direction=d.value, risk=risk, horizon_min=h,
                expected_time=prediction.created_at + timedelta(minutes=h),
                predicted_arrivals_per_min=round(rate, 2),
                predicted_vehicles=round(prediction.get(d, h, "vehicle_count"), 2),
                predicted_queue=round(prediction.get(d, h, "queue"), 2),
                model_version=prediction.model_version, warmup=prediction.warmup,
            )
            current = best.get(d.value)
            if current is None or RISK_ORDER[risk] > RISK_ORDER[current.risk] or (
                    risk == current.risk and h < current.horizon_min):
                best[d.value] = alert
    return sorted(best.values(), key=lambda a: (-RISK_ORDER[a.risk], a.horizon_min, a.direction))

