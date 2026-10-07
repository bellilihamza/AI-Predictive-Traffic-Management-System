"""Neighbour (upstream) features on the 2x2 grid (spec section 24)."""

from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import pytest

from src.config import load_config
from src.prediction.features import (
    FEATURE_COLUMNS,
    NEIGHBOUR_COLUMNS,
    build_features,
    complete_rows,
    feature_columns,
    target_columns,
)
from src.prediction.inference import TrafficPredictor
from src.prediction.models.baseline import HistoricalAverageModel, PersistenceModel, make_models

NET = load_config(env={}).with_network("grid").net
DIRS = ["north", "south", "east", "west"]
T0 = datetime(2026, 3, 2, 7, 0)


def grid_obs(minutes: int = 40, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for j_idx, junction in enumerate(NET.ids):
        for d_idx, direction in enumerate(DIRS):
            for m in range(minutes):
                rate = 4 + 3 * np.sin(m / 7 + d_idx + j_idx)
                rows.append({"run_id": "R0", "intersection_id": junction, "direction": direction,
                             "timestamp": T0 + timedelta(minutes=m), "arrivals": int(rng.poisson(max(rate, 0))),
                             "vehicle_count": float(rate * 2), "queue_length": float(rng.uniform(0, 5)),
                             "max_queue": 5, "green_duration": float(rng.uniform(10, 40))})
    return pd.DataFrame(rows)


def test_feature_columns():
    assert feature_columns(None) == FEATURE_COLUMNS
    full = feature_columns(NET)
    assert full[-4:] == NEIGHBOUR_COLUMNS and {"junction_A", "junction_D"} <= set(full)
    assert not set(NEIGHBOUR_COLUMNS) & set(feature_columns(NET, neighbours=False))


def test_upstream_features_follow_the_in_line_approach():
    f = build_features(grid_obs(), horizons=(5,), network=NET).set_index(["intersection_id", "direction", "timestamp"])
    t = T0 + timedelta(minutes=20)
    # C's north approach is the link from A; A's north approach is the stream that continues straight to C.
    c_north, a_north = f.loc[("C", "north", t)], f.loc[("A", "north", t)]
    assert c_north["is_internal"] == 1 and c_north["junction_C"] == 1
    assert c_north["upstream_arr_sum_5"] == a_north["arr_sum_5"]
    assert c_north["upstream_queue_mean_5"] == pytest.approx(a_north["queue_mean_5"])
    assert c_north["upstream_green_share_5"] == pytest.approx(a_north["green_share_5"])
    # B's west approach is the link from A (eastbound).
    assert f.loc[("B", "west", t), "upstream_arr_sum_5"] == f.loc[("A", "west", t), "arr_sum_5"]
    # External arm: flagged and zero.
    a_north_row = f.loc[("A", "north", t)]
    assert a_north_row["is_internal"] == 0 and a_north_row["upstream_arr_sum_5"] == 0
    internal = f.groupby(level=["intersection_id", "direction"])["is_internal"].first()
    assert internal.sum() == 8   # every junction has two links from neighbours


def test_upstream_features_never_use_the_future():
    obs = grid_obs()
    t = T0 + timedelta(minutes=20)
    f1 = build_features(obs, horizons=(5,), network=NET).set_index(["intersection_id", "direction", "timestamp"])
    future = (obs.intersection_id == "A") & (obs.timestamp > t)
    obs.loc[future, ["arrivals", "queue_length", "green_duration"]] += 50
    f2 = build_features(obs, horizons=(5,), network=NET).set_index(["intersection_id", "direction", "timestamp"])
    cols = feature_columns(NET)
    pd.testing.assert_series_equal(f1.loc[("C", "north", t), cols], f2.loc[("C", "north", t), cols])


def test_lags_stay_within_one_junction():
    f = build_features(grid_obs(), horizons=(5,), network=NET)
    first = f.groupby(["intersection_id", "direction"]).head(15)
    assert first["arr_sum_15"].isna().all()   # no junction borrows history from another


def test_historical_average_is_keyed_by_junction():
    obs = grid_obs()
    obs.loc[obs.intersection_id == "D", "arrivals"] += 20
    targets = target_columns((5,))
    data = complete_rows(build_features(obs, horizons=(5,), network=NET), feature_columns(NET) + targets)
    ha = HistoricalAverageModel().fit(data[feature_columns(NET)], data[targets])
    pred = ha.predict(data[feature_columns(NET)])
    d_mean = pred[data.intersection_id == "D"]["y_arrivals_5"].mean()
    a_mean = pred[data.intersection_id == "A"]["y_arrivals_5"].mean()
    assert d_mean > a_mean + 50


def test_network_predictor_forecasts_its_own_junction():
    from dataclasses import replace

    from src.traffic.state import SignalPhase, TrafficState
    from tests.conftest import make_state

    obs = grid_obs(minutes=60)
    targets = target_columns((5,))
    cols = feature_columns(NET)
    data = complete_rows(build_features(obs, horizons=(5,), network=NET), cols + targets)
    model = make_models(features=cols)[2].fit(data[cols], data[targets])
    fallback = HistoricalAverageModel().fit(data[cols], data[targets])
    predictor = TrafficPredictor(model, "ridge_grid_v1", (5,), 15, fallback, intersection_id="C", network=NET)
    with pytest.raises(ValueError):
        TrafficPredictor(model, "x", (5,), 15, fallback, intersection_id="Z", network=NET)

    template = make_state(SignalPhase.NS_GREEN, 0).intersection()
    last = None
    for s in range(17 * 60 + 1):
        inters = {j: replace(template, intersection_id=j) for j in NET.ids}
        state = TrafficState(timestamp=(T0 + timedelta(seconds=s)).isoformat(), sim_time=float(s), source="SUMO",
                             intersections=inters)
        last = predictor.update(state) or last
    assert last is not None and not last.warmup
    assert len(predictor._rows) <= (15 + 5) * 4 * len(NET.ids)


def test_model_trained_on_another_network_is_refused(tmp_path):
    from src.prediction.registry import save_model

    model = PersistenceModel()
    model_id, _ = save_model(model, tmp_path, {"horizons": [5], "history_minutes": 15, "network": "single"})
    with pytest.raises(ValueError, match="trained on network"):
        TrafficPredictor.from_registry(tmp_path, model_id, "A", network=NET)
