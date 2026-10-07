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
