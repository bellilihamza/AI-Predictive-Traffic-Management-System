"""Forecast error metrics (spec section 61)."""

from __future__ import annotations

import numpy as np
import pandas as pd


def regression_metrics(actual: pd.Series | np.ndarray, predicted: pd.Series | np.ndarray,
                       mape_min_actual: float = 1.0) -> dict[str, float]:
    """MAE, RMSE and MAPE.

    MAPE is undefined/unstable when the actual value is near zero (night-time
    arrivals, empty queues), so it is computed only where ``|actual| >=
    mape_min_actual``; the number of rows excluded is reported.
    """
    a = np.asarray(actual, dtype=float)
    p = np.asarray(predicted, dtype=float)
    if a.shape != p.shape:
        raise ValueError("actual and predicted must have the same shape")
    if a.size == 0:
        raise ValueError("no rows to evaluate")
    err = p - a
    mask = np.abs(a) >= mape_min_actual
    mape = float(np.mean(np.abs(err[mask]) / np.abs(a[mask])) * 100) if mask.any() else float("nan")
    return {
        "mae": float(np.mean(np.abs(err))),
        "rmse": float(np.sqrt(np.mean(err ** 2))),
        "mape": mape,
        "n": int(a.size),
        "mape_excluded": int((~mask).sum()),
        "mean_actual": float(np.mean(a)),
    }


def evaluate_model(predictions: pd.DataFrame, targets: pd.DataFrame, mape_min_actual: float = 1.0
                   ) -> dict[str, dict[str, float]]:
    """Metrics per target column."""
    return {t: regression_metrics(targets[t], predictions[t], mape_min_actual) for t in targets.columns}


def skill(metrics: dict[str, dict[str, float]], reference: dict[str, dict[str, float]]) -> float:
    """Mean over targets of MAE / reference MAE (lower is better, < 1 beats the reference)."""
    ratios = [metrics[t]["mae"] / reference[t]["mae"] for t in metrics if reference[t]["mae"] > 0]
    return float(np.mean(ratios)) if ratios else float("nan")
