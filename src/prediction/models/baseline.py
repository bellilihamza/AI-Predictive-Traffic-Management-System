"""Forecast models: naive baselines and scikit-learn regressors.

All models share one interface: ``fit(features_df, targets_df)`` and
``predict(features_df) -> DataFrame`` with one column per target.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Sequence

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.prediction.features import FEATURE_COLUMNS


class ForecastModel(ABC):
    name: str = "base"
    needs_history: bool = True   # False = can predict from calendar + direction only

    def __init__(self) -> None:
        self.targets: list[str] = []

    @abstractmethod
    def fit(self, X: pd.DataFrame, y: pd.DataFrame) -> "ForecastModel": ...

    @abstractmethod
    def predict(self, X: pd.DataFrame) -> pd.DataFrame: ...

    def params(self) -> dict[str, Any]:
        return {}

    def input_columns(self, features: Sequence[str]) -> list[str]:
        """Columns of the feature frame this model reads (the tabular ``features`` by default)."""
        return list(features)


class PersistenceModel(ForecastModel):
    """'Nothing changes': next h minutes look like the last h minutes / the current minute."""

    name = "persistence"

    def fit(self, X: pd.DataFrame, y: pd.DataFrame) -> "PersistenceModel":
        self.targets = list(y.columns)
        return self

    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        out = {}
        for t in self.targets:
            h = int(t.rsplit("_", 1)[1])
            if t.startswith("y_arrivals_"):
                # Scale the last 5 (or 15) minutes of arrivals to the horizon length.
                base = X["arr_sum_15"] / 15.0 if h >= 15 else X["arr_sum_5"] / 5.0
                out[t] = base * h
            elif t.startswith("y_vehicle_count_"):
                out[t] = X["veh_now"]
            elif t.startswith("y_queue_"):
                out[t] = X["queue_now"]
            else:
                raise ValueError(f"Persistence has no rule for target {t}")
        return pd.DataFrame(out, index=X.index)


class HistoricalAverageModel(ForecastModel):
    """Mean of each target in the training data for (day kind, direction, 15-min slot of day).

    On a network (``junction_*`` columns present) the key also includes the junction.

    Needs no recent history, so it also serves as the warm-up fallback online.
    """

    name = "historical_average"
    needs_history = False

    def __init__(self, slot_minutes: int = 15) -> None:
        super().__init__()
        self.slot_minutes = slot_minutes
        self.table: pd.DataFrame | None = None
        self.fallback: pd.DataFrame | None = None

    def _keys(self, X: pd.DataFrame) -> pd.DataFrame:
        day_kind = np.select([X["dow"] <= 3, X["dow"] == 4, X["dow"] == 5], ["weekday", "friday", "saturday"], "sunday")
        direction = X[[c for c in X.columns if c.startswith("dir_")]].idxmax(axis=1).str.removeprefix("dir_")
        keys = pd.DataFrame({"day_kind": day_kind, "direction": direction.to_numpy(),
                             "slot": (X["minute_of_day"] // self.slot_minutes).to_numpy()}, index=X.index)
        if self._by_junction:
            keys.insert(0, "junction", X[self._junction_cols].idxmax(axis=1).str.removeprefix("junction_").to_numpy())
        return keys

    @property
    def _junction_cols(self) -> list[str]:
        return getattr(self, "junction_columns", [])

    @property
    def _by_junction(self) -> bool:
        return bool(self._junction_cols)

    def fit(self, X: pd.DataFrame, y: pd.DataFrame) -> "HistoricalAverageModel":
        self.targets = list(y.columns)
        self.junction_columns = [c for c in X.columns if c.startswith("junction_")]
        data = pd.concat([self._keys(X), y], axis=1)
        group = ["junction", "direction"] if self._by_junction else ["direction"]
        self.table = data.groupby(group[:-1] + ["day_kind", "direction", "slot"])[self.targets].mean()
        self.fallback = data.groupby(group)[self.targets].mean()
        return self

    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        if self.table is None:
            raise RuntimeError("model is not fitted")
        keys = self._keys(X)
        idx = pd.MultiIndex.from_frame(keys)
        pred = self.table.reindex(idx).set_axis(X.index)
        missing = pred.isna().any(axis=1)
        if missing.any():
            group = ["junction", "direction"] if self._by_junction else ["direction"]
            fallback_key = pd.MultiIndex.from_frame(keys.loc[missing, group]) if self._by_junction \
                else keys.loc[missing, "direction"]
            pred.loc[missing] = self.fallback.reindex(fallback_key).to_numpy()
        return pred[self.targets]

    def params(self) -> dict[str, Any]:
        return {"slot_minutes": self.slot_minutes}


class SklearnModel(ForecastModel):
    """Multi-output scikit-learn regressor on FEATURE_COLUMNS."""

    def __init__(self, name: str, estimator: Any, features: Sequence[str] = FEATURE_COLUMNS) -> None:
        super().__init__()
        self.name = name
        self.estimator = estimator
        self.features = list(features)

    def fit(self, X: pd.DataFrame, y: pd.DataFrame) -> "SklearnModel":
        self.targets = list(y.columns)
        self.estimator.fit(X[self.features].to_numpy(dtype=float), y.to_numpy(dtype=float))
        return self

    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        values = self.estimator.predict(X[self.features].to_numpy(dtype=float))
        values = np.maximum(np.asarray(values).reshape(len(X), len(self.targets)), 0.0)  # counts are >= 0
        return pd.DataFrame(values, columns=self.targets, index=X.index)

    def params(self) -> dict[str, Any]:
        return {"features": self.features, "estimator": repr(self.estimator)}


def make_models(random_state: int = 42, ridge_alpha: float = 1.0,
                rf_params: dict[str, Any] | None = None,
                features: Sequence[str] = FEATURE_COLUMNS, history_minutes: int = 15) -> list[ForecastModel]:
    """The candidate models compared in training (the regressors use ``features``).

    LSTM and GRU (``src/prediction/models/lstm.py``) are added last, and only when PyTorch is installed.
    """
    rf_params = {"n_estimators": 100, "max_depth": 14, "min_samples_leaf": 5, **(rf_params or {})}
    models: list[ForecastModel] = [
        PersistenceModel(),
        HistoricalAverageModel(),
        SklearnModel("ridge", make_pipeline(StandardScaler(), Ridge(alpha=ridge_alpha)), features),
        SklearnModel("random_forest", RandomForestRegressor(random_state=random_state, n_jobs=-1, **rf_params),
                     features),
    ]
    from src.prediction.models.lstm import RecurrentForecastModel, torch_available

    if torch_available():
        models += [RecurrentForecastModel(cell, features, seq_len=history_minutes, random_state=random_state)
                   for cell in ("lstm", "gru")]
    return models


