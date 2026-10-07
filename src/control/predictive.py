"""Predictive controller (spec section 34): current state + short-term forecast.

Same rules and safety constraints as the adaptive controller, but each phase
group's pressure gets an anticipation term:

    pressure += prediction_weight * expected arrivals per minute over the next H minutes

so green is held longer when the served side is about to get busier, and
handed over earlier when the waiting side is about to surge. Without a usable
forecast (none yet, or warm-up when ``use_warmup`` is false) it behaves
exactly like the adaptive controller; ``prediction_weight = 0`` is the same as
adaptive by construction.
"""

from __future__ import annotations

from typing import Any

from src.config import AdaptiveControllerConfig, PredictiveControllerConfig, SignalConfig
from src.control.adaptive import AdaptiveController
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import PhaseGroup


class PredictiveController(AdaptiveController):
    name = "predictive"
    needs_prediction = True

    def __init__(self, cfg: AdaptiveControllerConfig, predictive: PredictiveControllerConfig,
                 signal: SignalConfig) -> None:
        super().__init__(cfg, signal)
        self.predictive = predictive

    def anticipation(self, group: PhaseGroup, prediction: Any | None) -> tuple[float, dict[str, Any]]:
        if not isinstance(prediction, TrafficPrediction):
            return 0.0, {}
        if prediction.warmup and not self.predictive.use_warmup:
            return 0.0, {}
        h = self.predictive.horizon_min
        if h not in prediction.horizons:
            raise ValueError(f"Prediction has horizons {prediction.horizons}, controller needs {h}")
        rate = prediction.group_arrival_rate(group, h)
        return self.predictive.prediction_weight * rate, {
            "predicted_arrivals_per_min": round(rate, 2),
            "prediction_horizon_min": h,
            "prediction_warmup": prediction.warmup,
        }
