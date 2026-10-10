"""Shared test helpers."""

from __future__ import annotations

import pytest

from src.config import AdaptiveControllerConfig, FixedControllerConfig, SignalConfig
from src.simulation.sumo_client import sumo_available
from src.traffic.state import Direction, DirectionState, IntersectionState, SignalPhase, TrafficState

SIGNAL = SignalConfig(min_green=10, max_green=60, yellow=3, all_red=1, initial_phase="NS_GREEN")


def make_state(phase: SignalPhase = SignalPhase.NS_GREEN, time_in_phase: float = 0.0, **directions) -> TrafficState:
    """Build a TrafficState; pass e.g. north={"vehicle_count": 5, "queue_length": 3}."""
    dirs = {}
    for d in Direction:
        values = directions.get(d.value, {})
        dirs[d] = DirectionState(**values)
    inter = IntersectionState("I01", dirs, phase, time_in_phase)
    return TrafficState(timestamp="2026-01-01T00:00:00+00:00", sim_time=0.0, intersections={"I01": inter})


@pytest.fixture
def signal_cfg() -> SignalConfig:
    return SIGNAL


@pytest.fixture
def fixed_cfg() -> FixedControllerConfig:
    return FixedControllerConfig(ns_green=30, ew_green=30)


@pytest.fixture
def adaptive_cfg() -> AdaptiveControllerConfig:
    return AdaptiveControllerConfig(queue_weight=1.0, wait_weight=0.1, density_weight=5.0, hysteresis=1.3, max_red_wait=90)


def save_tiny_forecaster(models_dir) -> str:
    """Fit a historical-average forecaster on a synthetic week and save it in the registry format.

    Tests that run the predictive controller use it, so they do not depend on the trained models,
    which are git-ignored (a fresh clone or CI has none). Synthetic, for tests only.
    """
    from datetime import datetime, timedelta

    import joblib
    import numpy as np
    import pandas as pd

    from src.prediction.features import FEATURE_COLUMNS, build_features, complete_rows, target_columns
    from src.prediction.models.baseline import HistoricalAverageModel
    from src.prediction.registry import save_model

    rng = np.random.default_rng(0)
    rows, days = [], [datetime(2026, 3, 2) + timedelta(days=d) for d in range(7)]   # every day kind
    for day in days:
        for i, direction in enumerate(("north", "south", "east", "west")):
            for m in range(24 * 60):
                rate = 4 + 3 * np.sin(m / 90 + i)
                rows.append({"run_id": day.date().isoformat(), "timestamp": day + timedelta(minutes=m),
                             "direction": direction, "arrivals": int(rng.poisson(rate)), "vehicle_count": rate * 2,
                             "queue_length": max(rate - 3, 0.0), "max_queue": int(max(rate - 2, 0)),
                             "green_duration": 30.0, "intersection_id": "I01"})
    targets = target_columns((5, 15))
    data = complete_rows(build_features(pd.DataFrame(rows), horizons=(5, 15)), FEATURE_COLUMNS + targets)
    model = HistoricalAverageModel().fit(data[FEATURE_COLUMNS], data[targets])
    model_id, path = save_model(model, models_dir, {
        "horizons": [5, 15], "history_minutes": 15, "network": "single", "features": FEATURE_COLUMNS,
        "data_window": {"train": [d.date().isoformat() for d in days], "val": [], "test": []},
        "data_label": "synthetic (test fixture)"})
    joblib.dump(model, path / "fallback.joblib")
    return model_id


def with_tiny_forecaster(cfg, tmp_path):
    """``cfg`` whose prediction models directory holds only the tiny test forecaster."""
    from dataclasses import replace

    models_dir = tmp_path / "forecast_models"
    save_tiny_forecaster(models_dir)
    return replace(cfg, prediction=replace(cfg.prediction, models_dir=models_dir))


def rl_available() -> bool:
    try:
        import gymnasium  # noqa: F401
        import stable_baselines3  # noqa: F401

        return True
    except ImportError:
        return False


def vision_available() -> bool:
    try:
        import cv2  # noqa: F401
        import ultralytics  # noqa: F401

        return True
    except ImportError:
        return False


def pytest_collection_modifyitems(config, items):
    skips = {}
    if not sumo_available():
        skips["sumo"] = pytest.mark.skip(reason="SUMO not installed (set SUMO_HOME or pip install eclipse-sumo)")
    if not rl_available():
        skips["rl"] = pytest.mark.skip(reason="RL extras not installed (pip install -r requirements-rl.txt)")
    if not vision_available():
        skips["vision"] = pytest.mark.skip(reason="vision extras not installed (pip install -r requirements-vision.txt)")
    for item in items:
        for marker, skip in skips.items():
            if marker in item.keywords:
                item.add_marker(skip)
