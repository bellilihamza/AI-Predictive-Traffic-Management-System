"""Online prediction from a live TrafficState stream."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Sequence

import joblib
import pandas as pd

from src.prediction.features import FEATURE_COLUMNS, build_features, is_network
from src.prediction.models.baseline import ForecastModel
from src.prediction.registry import load_model, resolve_model_path
from src.traffic.aggregation import MinuteAggregator
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction, TrafficState

if TYPE_CHECKING:
    from src.config import NetworkConfig


class TrafficPredictor:
    """Aggregates the live stream into minutes and forecasts after every completed minute.

    Uses exactly the feature code used for training. Until ``history_minutes``
    of history exist, the ``fallback`` model (historical average, calendar
    only) is used and the prediction is flagged ``warmup``.

    On a multi-intersection ``network`` the predictor aggregates every junction
    (the features include the upstream junctions) and forecasts the approaches
    of ``intersection_id``.
    """

    def __init__(self, model: ForecastModel, model_version: str, horizons: Sequence[int],
                 history_minutes: int = 15, fallback: ForecastModel | None = None,
                 intersection_id: str | None = None, network: "NetworkConfig | None" = None) -> None:
        self.model = model
        self.fallback = fallback
        self.model_version = model_version
        self.horizons = tuple(horizons)
        self.history_minutes = history_minutes
        self.network = network if is_network(network) else None
        if self.network is not None and intersection_id not in self.network.ids:
            raise ValueError(f"intersection {intersection_id!r} is not part of network {self.network.name}")
        self.intersection_id = intersection_id
        self.features = list(getattr(model, "features", FEATURE_COLUMNS))
        self.reset()

    @classmethod
    def from_registry(cls, models_dir: Path, model_id: str | None = None, intersection_id: str | None = None,
                      network: "NetworkConfig | None" = None) -> "TrafficPredictor":
        running_on = network.name if is_network(network) else "single"
        path = resolve_model_path(models_dir, model_id, running_on)
        model, meta = load_model(path)
        trained_on = meta.get("network", "single")
        if trained_on != running_on:
            raise ValueError(f"Model {meta['model_id']} was trained on network {trained_on!r}, "
                             f"not {running_on!r}")
        estimator = getattr(model, "estimator", None)
        if estimator is not None and "n_jobs" in estimator.get_params():
            # A handful of rows per minute: threading only adds overhead, and runs are parallel processes.
            estimator.set_params(n_jobs=1)
        if hasattr(model, "inference_threads"):
            model.inference_threads = 1    # same reason for the recurrent models (PyTorch threads)
        fallback_path = path / "fallback.joblib"
        fallback = joblib.load(fallback_path) if fallback_path.is_file() else None
        return cls(model, meta["model_id"], meta["horizons"], meta["history_minutes"], fallback, intersection_id,
                   network)

    def reset(self) -> None:
        ids = self.network.ids if self.network is not None else [self.intersection_id]
        self._aggregators = [MinuteAggregator(i) for i in ids]
        self._rows: list[dict] = []

    def update(self, state: TrafficState) -> TrafficPrediction | None:
        completed = [row for agg in self._aggregators for row in agg.add(state)]
        if not completed:
            return None
        self._rows.extend(completed)
        keep = (self.history_minutes + 5) * len(Direction) * len(self._aggregators)
        self._rows = self._rows[-keep:]
        return self._predict()

    def _predict(self) -> TrafficPrediction | None:
        obs = pd.DataFrame(self._rows)
        obs["run_id"] = "live"
        feats = build_features(obs, self.horizons, with_targets=False, history_minutes=self.history_minutes,
                               network=self.network)
        last = feats["timestamp"].max()
        own = feats["timestamp"] == last
        if self.network is not None:
            own &= feats["intersection_id"] == self.intersection_id
        X = feats[own].set_index("direction")
        if X[self.features].notna().all().all():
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
