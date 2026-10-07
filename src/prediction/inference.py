"""Online prediction from a live TrafficState stream."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from typing import Sequence

import joblib
import pandas as pd

from src.prediction.features import FEATURE_COLUMNS, build_features
from src.prediction.models.baseline import ForecastModel
from src.prediction.registry import load_model, resolve_model_path
from src.traffic.aggregation import MinuteAggregator
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction, TrafficState


class TrafficPredictor:
    """Aggregates the live stream into minutes and forecasts after every completed minute.

    Uses exactly the feature code used for training. Until ``history_minutes``
    of history exist, the ``fallback`` model (historical average, calendar
    only) is used and the prediction is flagged ``warmup``.
    """

    def __init__(self, model: ForecastModel, model_version: str, horizons: Sequence[int],
                 history_minutes: int = 15, fallback: ForecastModel | None = None,
                 intersection_id: str | None = None) -> None:
        self.model = model
        self.fallback = fallback
        self.model_version = model_version
        self.horizons = tuple(horizons)
        self.history_minutes = history_minutes
        self.intersection_id = intersection_id
        self.reset()

    @classmethod
    def from_registry(cls, models_dir: Path, model_id: str | None = None,
                      intersection_id: str | None = None) -> "TrafficPredictor":
        path = resolve_model_path(models_dir, model_id)
        model, meta = load_model(path)
        estimator = getattr(model, "estimator", None)
        if estimator is not None and "n_jobs" in estimator.get_params():
            # A handful of rows per minute: threading only adds overhead, and runs are parallel processes.
            estimator.set_params(n_jobs=1)
        fallback_path = path / "fallback.joblib"
        fallback = joblib.load(fallback_path) if fallback_path.is_file() else None
        return cls(model, meta["model_id"], meta["horizons"], meta["history_minutes"], fallback, intersection_id)

    def reset(self) -> None:
        self._aggregator = MinuteAggregator(self.intersection_id)
        self._rows: list[dict] = []

    def update(self, state: TrafficState) -> TrafficPrediction | None:
        completed = self._aggregator.add(state)
        if not completed:
            return None
        self._rows.extend(completed)
        keep = (self.history_minutes + 5) * len(Direction)
        self._rows = self._rows[-keep:]
        return self._predict()

    def _predict(self) -> TrafficPrediction | None:
        obs = pd.DataFrame(self._rows)
        obs["run_id"] = "live"
        feats = build_features(obs, self.horizons, with_targets=False, history_minutes=self.history_minutes)
        last = feats["timestamp"].max()
        X = feats[feats["timestamp"] == last].set_index("direction")
        if X[FEATURE_COLUMNS].notna().all().all():
            model, warmup = self.model, False
        elif self.fallback is not None:
            model, warmup = self.fallback, True
        else:
            return None
        pred = model.predict(X)
        values = {
            h: {Direction(d): {"arrivals": pred.at[d, f"y_arrivals_{h}"],
                               "vehicle_count": pred.at[d, f"y_vehicle_count_{h}"],
                               "queue": pred.at[d, f"y_queue_{h}"]} for d in X.index}
            for h in self.horizons
        }
        return TrafficPrediction(created_at=pd.Timestamp(last).to_pydatetime() + timedelta(minutes=1),
                                 values=values, model_version=self.model_version, warmup=warmup)
