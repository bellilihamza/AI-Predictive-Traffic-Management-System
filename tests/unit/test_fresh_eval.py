"""Forecasters on fresh days, inference only (src/prediction/fresh_eval.py, scripts/evaluate_forecasters.py)."""

import csv
import json
import subprocess
import sys
from datetime import datetime, timedelta

import joblib
import numpy as np
import pandas as pd
import pytest

from src.config import PROJECT_ROOT, load_config
from src.prediction.features import FEATURE_COLUMNS, target_columns
from src.prediction.fresh_eval import (
    LeakageError, check_checksums, check_no_leakage, compare, day_errors, load_candidates, metrics,
    planned_comparisons, predict_all,
)
from src.prediction.models.baseline import HistoricalAverageModel, SklearnModel
from src.prediction.registry import save_model
from src.prediction.train import prepare_dataset

CFG = load_config(env={})
TARGETS = target_columns(CFG.prediction.horizons)
TRAIN_DAYS = [datetime(2026, 3, 2) + timedelta(days=d) for d in range(7)]
FRESH_DAYS = [datetime(2026, 4, 6) + timedelta(days=d) for d in range(3)]


def observations(days, seed=0):
    """Synthetic minute rows (06:00-10:00), the columns the history database holds."""
    rng = np.random.default_rng(seed)
    rows = []
    for day in days:
        for i, direction in enumerate(("north", "south", "east", "west")):
            for m in range(6 * 60, 10 * 60):
                rate = 4 + 3 * np.sin(m / 90 + i)
                rows.append({"run_id": f"H-{day.date().isoformat()}", "timestamp": day + timedelta(minutes=m),
                             "direction": direction, "arrivals": int(rng.poisson(rate)), "vehicle_count": rate * 2,
                             "queue_length": max(rate - 3, 0.0), "max_queue": int(max(rate - 2, 0)),
                             "green_duration": 30.0, "intersection_id": "I01"})
    return pd.DataFrame(rows)


@pytest.fixture(scope="module")
def models_dir(tmp_path_factory):
    """Two tiny saved models (historical average, small forest) with their fallbacks, trained on TRAIN_DAYS."""
    from sklearn.ensemble import RandomForestRegressor

    out = tmp_path_factory.mktemp("models")
    train = prepare_dataset(observations(TRAIN_DAYS), CFG)
    window = {"train": [d.date().isoformat() for d in TRAIN_DAYS], "val": [], "test": []}
    ha = HistoricalAverageModel().fit(train[FEATURE_COLUMNS], train[TARGETS])
    forest = SklearnModel("random_forest", RandomForestRegressor(n_estimators=5, max_depth=4, random_state=0),
                          FEATURE_COLUMNS).fit(train[FEATURE_COLUMNS], train[TARGETS])
    for model in (forest, ha):
        _, path = save_model(model, out, {"horizons": [5, 15], "history_minutes": 15, "network": "single",
                                          "features": FEATURE_COLUMNS, "data_window": window,
                                          "data_label": "synthetic (test fixture)"})
        joblib.dump(ha, path / "fallback.joblib")
    return out


def ids(models_dir):
    return sorted(p.name for p in models_dir.iterdir())          # historical_average_v1, random_forest_v1


def test_candidates_leakage_and_checksums(models_dir):
    candidates = load_candidates(models_dir, ids(models_dir), TARGETS)
    assert [c.label for c in candidates] == ["persistence", "historical_average_v1", "historical_average_v1/fallback",
                                             "random_forest_v1", "random_forest_v1/fallback"]
    fresh = prepare_dataset(observations(FRESH_DAYS, seed=1), CFG)
    check_no_leakage(fresh, candidates, [d.date().isoformat() for d in FRESH_DAYS])
    with pytest.raises(LeakageError, match="not exactly the expected days: 2 unexpected"):
        check_no_leakage(fresh, candidates, ["2026-04-06"])
    seen = prepare_dataset(observations(FRESH_DAYS + TRAIN_DAYS[:1], seed=1), CFG)
    with pytest.raises(LeakageError, match="trained, validated or tested on"):
        check_no_leakage(seen, candidates, None)
    forest = next(c for c in candidates if c.label == "random_forest_v1")
    check_checksums(candidates, {"random_forest_v1": forest.sha256})
    with pytest.raises(LeakageError, match="differs from the pre-registered"):
        check_checksums(candidates, {"random_forest_v1": "0" * 64})


def test_predictions_metrics_and_day_errors(models_dir):
    candidates = load_candidates(models_dir, ids(models_dir), TARGETS)
    fresh = prepare_dataset(observations(FRESH_DAYS, seed=1), CFG)
    preds = predict_all(fresh, candidates, TARGETS)
    table = metrics(fresh, preds, TARGETS)
    assert table["persistence"]["skill"] == pytest.approx(1.0)
    assert table["historical_average_v1"]["targets"] == table["historical_average_v1/fallback"]["targets"]
    per_day = day_errors(fresh, preds)
    assert list(per_day.index) == [d.date().isoformat() for d in FRESH_DAYS] and per_day["n"].sum() == len(fresh)
    pooled = per_day["random_forest_v1"].sum() / per_day["n"].sum()
    assert pooled == pytest.approx(table["random_forest_v1"]["targets"]["y_arrivals_5"]["mae"])


def test_bootstrap_comparison_and_the_pre_registered_rule():
    per_day = pd.DataFrame({"a": [5.0, 6.0, 4.0, 5.0], "b": [10.0, 11.0, 9.0, 10.0], "n": [10, 10, 10, 10]},
                           index=["d1", "d2", "d3", "d4"])
    r = compare(per_day, "a", "b", resamples=2000, seed=1)
    assert r["mae_a"] == pytest.approx(0.5) and r["mae_b"] == pytest.approx(1.0) and r["relative_pct"] == pytest.approx(-50)
    assert r["ci_low"] <= r["difference"] <= r["ci_high"] < 0 and r["verdict"] == "better"
    assert compare(per_day, "a", "b", resamples=2000, seed=1) == r                  # reproducible
    close = per_day.assign(a=[9.8, 10.9, 8.9, 9.9])                                 # 1.5 % lower, consistently
    r = compare(close, "a", "b", resamples=2000, seed=1)
    assert r["ci_high"] < 0 and r["verdict"] == "not better"                        # below the 3 % threshold
    assert planned_comparisons(["m1", "m2"])[:2] == [("primary", "m1", "m1/fallback"),
                                                      ("secondary", "m2", "m2/fallback")]


def fresh_database(path, days):
    from src.database.database import get_engine, init_db
    from src.database.repository import TrafficRepository

    engine = get_engine(f"sqlite:///{path.as_posix()}")
    init_db(engine)
    repo = TrafficRepository(engine)
    obs = observations(days, seed=1)
    for day in days:
        repo.save_run({"id": f"H-{day.date().isoformat()}", "purpose": "history", "scenario": "day", "day_type": "weekday",
                       "start_time": day + timedelta(hours=6), "duration_s": 4 * 3600.0, "controller": "adaptive",
                       "seed": 7, "is_synthetic": True})
    extra = {"samples": 60, "density": 0.1, "average_speed": 30.0, "waiting_time": 1.0, "stopped_vehicles": 0.0,
             "throughput": 3, "signal_phase": "NS_GREEN"}
    repo.add_observations({**r, **extra} for r in obs.to_dict("records"))
    engine.dispose()


def run_script(*args):
    return subprocess.run([sys.executable, str(PROJECT_ROOT / "scripts" / "evaluate_forecasters.py"), *map(str, args)],
                          capture_output=True, text=True, cwd=PROJECT_ROOT)


def test_script_end_to_end_and_refusals(models_dir, tmp_path):
    db = tmp_path / "confirm.db"
    fresh_database(db, FRESH_DAYS)
    common = ["--database", f"sqlite:///{db.as_posix()}", "--models-dir", models_dir, "--models", "random_forest_v1",
              "historical_average_v1", "--resamples", "500"]
    out = tmp_path / "out"
    done = run_script(*common, "--expect-days", "2026-04-06:2026-04-08", "--out", out)
    assert done.returncode == 0, done.stderr
    assert {p.name for p in out.iterdir()} == {"forecasts.md", "comparisons.csv", "metrics.csv", "per_day.csv", "run.json"}
    with (out / "comparisons.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert (rows[0]["role"], rows[0]["a"], rows[0]["b"]) == ("primary", "random_forest_v1", "random_forest_v1/fallback")
    assert json.loads((out / "run.json").read_text(encoding="utf-8"))["days"] == ["2026-04-06", "2026-04-07", "2026-04-08"]

    refused = run_script(*common, "--expect-days", "2026-04-06:2026-04-09", "--out", tmp_path / "o2")
    assert refused.returncode != 0 and "Refused" in refused.stderr and not (tmp_path / "o2").exists()
    bad_sha = run_script(*common, "--expect-days", "2026-04-06:2026-04-08", "--expect-sha256",
                         "random_forest_v1=" + "0" * 64, "--out", tmp_path / "o3")
    assert bad_sha.returncode != 0 and "pre-registered" in bad_sha.stderr
    seen_db = tmp_path / "seen.db"
    fresh_database(seen_db, TRAIN_DAYS[:2])                    # days the models were trained on
    leak = run_script("--database", f"sqlite:///{seen_db.as_posix()}", "--models-dir", models_dir, "--models",
                      "random_forest_v1", "--expect-days", "2026-03-02:2026-03-03", "--out", tmp_path / "o4")
    assert leak.returncode != 0 and "trained, validated or tested on" in leak.stderr
    assert run_script(*common, "--expect-days", "2026-04-06:2026-04-08", "--out", out).returncode != 0  # no overwrite
