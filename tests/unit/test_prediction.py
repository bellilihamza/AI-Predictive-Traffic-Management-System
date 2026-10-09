from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import pytest

from src.prediction.evaluate import evaluate_model, regression_metrics, skill
from src.prediction.features import (
    FEATURE_COLUMNS,
    build_features,
    complete_rows,
    split_by_date,
    target_columns,
)
from src.prediction.inference import TrafficPredictor
from src.prediction.models.baseline import HistoricalAverageModel, PersistenceModel, make_models
from src.prediction.registry import load_model, next_version, resolve_model_path, save_model
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction, PhaseGroup

DIRS = ["north", "south", "east", "west"]


def synthetic_obs(days: int = 2, minutes: int = 60, start: datetime = datetime(2026, 3, 2, 7, 0), seed: int = 0):
    rng = np.random.default_rng(seed)
    rows = []
    for d in range(days):
        day_start = start + timedelta(days=d)
        for i, direction in enumerate(DIRS):
            for m in range(minutes):
                rate = 5 + 4 * np.sin(m / 10 + i)
                rows.append({
                    "run_id": f"R{d}", "timestamp": day_start + timedelta(minutes=m), "direction": direction,
                    "arrivals": int(rng.poisson(max(rate, 0))), "vehicle_count": float(rate * 2),
                    "queue_length": float(max(rate - 3, 0)), "max_queue": int(max(rate - 2, 0)),
                    "green_duration": 30.0, "intersection_id": "I01",
                })
    return pd.DataFrame(rows)


def test_targets_are_future_sums_and_features_use_only_past():
    obs = synthetic_obs(days=1)
    f = build_features(obs, horizons=(5,), history_minutes=15)
    north = f[f.direction == "north"].reset_index(drop=True)
    arr = obs[obs.direction == "north"].sort_values("timestamp")["arrivals"].to_numpy()
    t = 20
    assert north.loc[t, "y_arrivals_5"] == arr[t + 1:t + 6].sum()
    assert north.loc[t, "arr_sum_5"] == arr[t - 4:t + 1].sum()
    assert north.loc[t, "arr_trend_5"] == arr[t - 4:t + 1].sum() - arr[t - 9:t - 4].sum()
    # Changing the future must not change today's features.
    obs2 = obs.copy()
    obs2.loc[(obs2.direction == "north") & (obs2.timestamp > obs2.timestamp.min() + timedelta(minutes=t)), "arrivals"] += 100
    f2 = build_features(obs2, horizons=(5,), history_minutes=15)
    north2 = f2[f2.direction == "north"].reset_index(drop=True)
    pd.testing.assert_series_equal(north.loc[t, FEATURE_COLUMNS[:-2]], north2.loc[t, FEATURE_COLUMNS[:-2]])


def test_no_lags_or_targets_across_runs():
    f = build_features(synthetic_obs(days=2), horizons=(5,), history_minutes=15)
    for run, part in f.groupby("run_id"):
        part = part.sort_values("timestamp")
        first_minutes = part.groupby("direction").head(15)
        assert first_minutes["arr_sum_15"].isna().all()       # no history borrowed from the previous run
        last_minutes = part.groupby("direction").tail(5)
        assert last_minutes["y_arrivals_5"].isna().all()      # no target borrowed from the next run


def test_gap_in_minutes_breaks_lags():
    obs = synthetic_obs(days=1)
    obs = obs[obs.timestamp != obs.timestamp.min() + timedelta(minutes=30)]
    f = build_features(obs, horizons=(5,), history_minutes=15)
    after_gap = f[(f.direction == "north") & (f.timestamp == obs.timestamp.min() + timedelta(minutes=31))]
    assert after_gap["arr_sum_5"].isna().all()


def test_neighbour_features():
    f = complete_rows(build_features(synthetic_obs(days=1), horizons=(5,)), FEATURE_COLUMNS)
    row = f.iloc[0]
    same = f[(f.run_id == row.run_id) & (f.timestamp == row.timestamp)].set_index("direction")
    assert same.loc["north", "others_arr_sum_5"] == pytest.approx(same.arr_sum_5.sum() - same.loc["north", "arr_sum_5"])
    assert same.loc["north", "opposite_arr_sum_5"] == same.loc["south", "arr_sum_5"]


def test_split_by_date_is_chronological_and_disjoint():
    obs = synthetic_obs(days=35, minutes=20)
    train, val, test, window = split_by_date(obs, 3, 1, 1)
    assert len(window["train"]) == 21 and len(window["val"]) == 7 and len(window["test"]) == 7
    assert max(window["train"]) < min(window["val"]) <= max(window["val"]) < min(window["test"])
    assert len(train) + len(val) + len(test) == len(obs)
    with pytest.raises(ValueError):
        split_by_date(obs, 4, 1, 1)


def test_regression_metrics_and_mape_near_zero():
    m = regression_metrics([0, 0.5, 2, 4], [1, 0.5, 3, 2], mape_min_actual=1.0)
    assert m["mae"] == pytest.approx((1 + 0 + 1 + 2) / 4)
    assert m["rmse"] == pytest.approx(np.sqrt((1 + 0 + 1 + 4) / 4))
    assert m["mape"] == pytest.approx((0.5 + 0.5) / 2 * 100)  # only actual >= 1
    assert m["mape_excluded"] == 2
    with pytest.raises(ValueError):
        regression_metrics([1, 2], [1])


def test_models_fit_predict_and_beat_nothing_obvious():
    data = complete_rows(build_features(synthetic_obs(days=4), horizons=(5, 15)),
                         FEATURE_COLUMNS + target_columns((5, 15)))
    targets = target_columns((5, 15))
    for model in make_models(rf_params={"n_estimators": 10}):
        cols = model.input_columns(FEATURE_COLUMNS)          # + seq_* history for the recurrent models
        model.fit(data[cols], data[targets])
        pred = model.predict(data[cols])
        assert list(pred.columns) == targets and len(pred) == len(data)
        assert (pred.to_numpy() >= 0).all()
    pers = PersistenceModel().fit(data[FEATURE_COLUMNS], data[targets])
    ev = evaluate_model(pers.predict(data[FEATURE_COLUMNS]), data[targets])
    assert skill(ev, ev) == pytest.approx(1.0)


def test_historical_average_needs_only_calendar():
    data = complete_rows(build_features(synthetic_obs(days=3), horizons=(5,)), FEATURE_COLUMNS + target_columns((5,)))
    ha = HistoricalAverageModel().fit(data[FEATURE_COLUMNS], data[target_columns((5,))])
    calendar_only = data[FEATURE_COLUMNS].copy()
    calendar_only[["arr_sum_5", "veh_now", "queue_now"]] = np.nan
    assert not ha.predict(calendar_only).isna().any().any()


def test_registry_never_overwrites(tmp_path):
    model = PersistenceModel()
    id1, p1 = save_model(model, tmp_path, {"horizons": [5], "history_minutes": 15})
    id2, p2 = save_model(model, tmp_path, {"horizons": [5], "history_minutes": 15})
    assert (id1, id2) == ("persistence_v1", "persistence_v2")
    assert next_version(tmp_path, "persistence") == 3
    assert resolve_model_path(tmp_path, "persistence_v1") == p1
    loaded, meta = load_model(p2)
    assert isinstance(loaded, PersistenceModel) and meta["version"] == 2
    with pytest.raises(FileNotFoundError):
        resolve_model_path(tmp_path, "nope_v1")


def test_traffic_prediction_helpers():
    p = TrafficPrediction(datetime(2026, 3, 2, 7, 30),
                          {5: {d: {"arrivals": 10.0, "vehicle_count": 4.0, "queue": 2.0} for d in Direction}}, "m_v1")
    assert p.arrival_rate("north", 5) == 2.0
    assert p.group_arrival_rate(PhaseGroup.NS, 5) == 4.0
    rows = p.to_rows()
    assert len(rows) == 4 and rows[0]["target_timestamp"] == datetime(2026, 3, 2, 7, 35)


@pytest.mark.parametrize("kind", ["ridge", "gru"])
def test_online_predictor_matches_offline_features(kind):
    """The predictor must produce the same forecast as the offline pipeline on the same minutes."""
    from tests.conftest import make_state
    from src.traffic.state import SignalPhase

    obs = synthetic_obs(days=1, minutes=30)
    targets = target_columns((5,))
    data = complete_rows(build_features(obs, horizons=(5,)), FEATURE_COLUMNS + targets)
    if kind == "ridge":
        model = make_models()[2]
    else:
        pytest.importorskip("torch")
        from src.prediction.models.lstm import RecurrentForecastModel

        model = RecurrentForecastModel("gru", epochs=2)
    model.fit(data[model.input_columns(FEATURE_COLUMNS)], data[targets])
    fallback = HistoricalAverageModel().fit(data[FEATURE_COLUMNS], data[targets])
    predictor = TrafficPredictor(model, f"{kind}_v1", (5,), 15, fallback, "I01")

    # Replay each minute as 60 one-second states with the same per-minute values.
    t0 = obs.timestamp.min()
    last = None
    for m in range(21):
        minute = obs[obs.timestamp == t0 + timedelta(minutes=m)].set_index("direction")
        for s in range(60):
            dirs = {d: {"vehicle_count": int(minute.loc[d, "vehicle_count"]),
                        "queue_length": int(minute.loc[d, "queue_length"]),
                        "arrivals": int(minute.loc[d, "arrivals"]) if s == 0 else 0} for d in DIRS}
            state = make_state(SignalPhase.NS_GREEN, 0, **dirs)
            object.__setattr__(state, "timestamp", (t0 + timedelta(minutes=m, seconds=s)).isoformat())
            out = predictor.update(state)
            if out is not None:
                last = out
    assert last is not None and not last.warmup
    assert last.created_at == t0 + timedelta(minutes=20)

    offline_obs = obs[obs.timestamp < t0 + timedelta(minutes=20)].copy()
    offline_obs["vehicle_count"] = offline_obs["vehicle_count"].astype(int).astype(float)
    offline_obs["queue_length"] = offline_obs["queue_length"].astype(int).astype(float)
    offline_obs["max_queue"] = offline_obs["queue_length"].astype(int)
    # As the live aggregator records it under NS_GREEN: 60 s of green for north / south, none for east / west.
    offline_obs["green_duration"] = np.where(offline_obs["direction"].isin(["north", "south"]), 60.0, 0.0)
    feats = build_features(offline_obs, horizons=(5,), with_targets=False)
    X = feats[feats.timestamp == feats.timestamp.max()].set_index("direction")
    expected = model.predict(X)
    for d in DIRS:
        assert last.get(d, 5) == pytest.approx(expected.at[d, "y_arrivals_5"])


def test_sequence_columns_are_the_raw_minutes_before_t():
    from src.prediction.features import sequence_columns

    obs = synthetic_obs(days=2)
    f = build_features(obs, horizons=(5,), history_minutes=15)
    assert not set(sequence_columns(15)) & set(FEATURE_COLUMNS)       # the tabular models are untouched
    north = f[(f.direction == "north") & (f.run_id == "R0")].reset_index(drop=True)
    raw = obs[(obs.direction == "north") & (obs.run_id == "R0")].sort_values("timestamp").reset_index(drop=True)
    t = 30
    for c in ("arrivals", "vehicle_count", "queue_length", "green_duration"):
        for k in (0, 1, 14):
            assert north.loc[t, f"seq_{c}_{k}"] == raw.loc[t - k, c]
    assert north.loc[:14, sequence_columns(15)].isna().all().all()  # not enough history yet
    second = f[(f.direction == "north") & (f.run_id == "R1")].sort_values("timestamp").head(15)
    assert second[sequence_columns(15)].isna().all().all()          # nothing borrowed from the previous run
    gap = obs[obs.timestamp != obs.timestamp.min() + timedelta(minutes=30)]
    g = build_features(gap, horizons=(5,), history_minutes=15)
    after = g[(g.direction == "north") & (g.timestamp == obs.timestamp.min() + timedelta(minutes=31))]
    assert after[sequence_columns(15)].isna().all().all()           # nothing across a gap


def test_recurrent_models_learn_save_and_reload(tmp_path):
    pytest.importorskip("torch")
    from src.prediction.models.lstm import RecurrentForecastModel

    targets = target_columns((5, 15))
    data = complete_rows(build_features(synthetic_obs(days=4, minutes=120), horizons=(5, 15)),
                         FEATURE_COLUMNS + targets)
    reference = evaluate_model(PersistenceModel().fit(data[FEATURE_COLUMNS], data[targets]).predict(data[FEATURE_COLUMNS]),
                               data[targets])
    for cell in ("lstm", "gru"):
        model = RecurrentForecastModel(cell, epochs=40, random_state=1)
        cols = model.input_columns(FEATURE_COLUMNS)
        pred = model.fit(data[cols], data[targets]).predict(data[cols])
        assert list(pred.columns) == targets and (pred.to_numpy() >= 0).all()
        assert skill(evaluate_model(pred, data[targets]), reference) < 0.8        # learns the pattern
        again = RecurrentForecastModel(cell, epochs=40, random_state=1).fit(data[cols], data[targets])
        pd.testing.assert_frame_equal(again.predict(data[cols]), pred)            # deterministic for a seed
        model_id, path = save_model(model, tmp_path, {"horizons": [5, 15], "history_minutes": 15})
        loaded, _ = load_model(path)
        assert model_id == f"{cell}_v1"
        pd.testing.assert_frame_equal(loaded.predict(data[cols]), pred)          # identical after reload
    with pytest.raises(ValueError):
        RecurrentForecastModel("rnn")


def test_candidates_include_lstm_and_gru_only_with_torch(monkeypatch):
    from src.prediction.models import lstm

    names = [m.name for m in make_models()]
    assert names[:4] == ["persistence", "historical_average", "ridge", "random_forest"]
    assert names[4:] == (["lstm", "gru"] if lstm.torch_available() else [])
    monkeypatch.setattr(lstm, "torch_available", lambda: False)
    assert [m.name for m in make_models()] == names[:4]


def test_predictor_warmup_uses_fallback():
    from tests.conftest import make_state
    from src.traffic.state import SignalPhase

    obs = synthetic_obs(days=2)
    targets = target_columns((5,))
    data = complete_rows(build_features(obs, horizons=(5,)), FEATURE_COLUMNS + targets)
    fallback = HistoricalAverageModel().fit(data[FEATURE_COLUMNS], data[targets])
    predictor = TrafficPredictor(PersistenceModel().fit(data[FEATURE_COLUMNS], data[targets]), "p_v1", (5,), 15, fallback)
    t0 = datetime(2026, 3, 2, 7, 0)
    outs = []
    for s in range(121):
        state = make_state(SignalPhase.NS_GREEN, 0)
        object.__setattr__(state, "timestamp", (t0 + timedelta(seconds=s)).isoformat())
        if (p := predictor.update(state)) is not None:
            outs.append(p)
    assert len(outs) == 2 and all(p.warmup for p in outs)
    no_fallback = TrafficPredictor(PersistenceModel(), "p_v1", (5,), 15, None)
    state = make_state(SignalPhase.NS_GREEN, 0)
    object.__setattr__(state, "timestamp", t0.isoformat())
    no_fallback.update(state)
    object.__setattr__(state, "timestamp", (t0 + timedelta(minutes=1)).isoformat())
    assert no_fallback.update(state) is None
