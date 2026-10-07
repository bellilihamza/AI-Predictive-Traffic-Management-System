"""Train and compare prediction models on the synthetic history.

Usage:
    python -m src.prediction.train
    python -m src.prediction.train --database sqlite:///datasets/traffic.db

Steps:
1. load one-minute observations (purpose = history) from the database;
2. build features/targets (src/prediction/features.py);
3. split chronologically by date: train -> validation -> test (no shuffling);
4. fit every candidate on train, compare on validation (skill = MAE relative to persistence);
5. refit the best candidate on train + validation, report its test metrics;
6. save it as a new version under models/prediction/ and register it in the database.

Test metrics of all candidates (fitted on train only) are reported too.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from typing import Any

import joblib
import pandas as pd

from src.config import AppConfig, load_config
from src.database.database import get_engine, init_db
from src.database.repository import TrafficRepository
from src.logging_config import setup_logging
from src.prediction.evaluate import evaluate_model, skill
from src.prediction.features import FEATURE_COLUMNS, build_features, complete_rows, split_by_date, target_columns
from src.prediction.models.baseline import make_models
from src.prediction.registry import save_model


def prepare_dataset(obs: pd.DataFrame, cfg: AppConfig) -> pd.DataFrame:
    p = cfg.prediction
    feats = build_features(obs, p.horizons, with_targets=True, history_minutes=p.history_minutes)
    return complete_rows(feats, FEATURE_COLUMNS + target_columns(p.horizons))


def train_and_select(data: pd.DataFrame, cfg: AppConfig) -> dict[str, Any]:
    p = cfg.prediction
    targets = target_columns(p.horizons)
    train, val, test, window = split_by_date(data, p.train_weeks, p.val_weeks, p.test_weeks)

    results: dict[str, Any] = {}
    for model in make_models(p.random_state, p.ridge_alpha, dict(p.random_forest)):
        model.fit(train[FEATURE_COLUMNS], train[targets])
        results[model.name] = {
            "val": evaluate_model(model.predict(val[FEATURE_COLUMNS]), val[targets], p.mape_min_actual),
            "test": evaluate_model(model.predict(test[FEATURE_COLUMNS]), test[targets], p.mape_min_actual),
        }
    reference_val = results["persistence"]["val"]
    reference_test = results["persistence"]["test"]
    for name, r in results.items():
        r["val_skill"] = skill(r["val"], reference_val)
        r["test_skill"] = skill(r["test"], reference_test)
    best = min(results, key=lambda n: results[n]["val_skill"])

    final = next(m for m in make_models(p.random_state, p.ridge_alpha, dict(p.random_forest)) if m.name == best)
    train_val = pd.concat([train, val])
    final.fit(train_val[FEATURE_COLUMNS], train_val[targets])
    final_test = evaluate_model(final.predict(test[FEATURE_COLUMNS]), test[targets], p.mape_min_actual)
    # Calendar-only model used online until enough recent history exists.
    fallback = next(m for m in make_models() if m.name == "historical_average")
    fallback.fit(train_val[FEATURE_COLUMNS], train_val[targets])

    return {
        "candidates": results,
        "selected": best,
        "final_model": final,
        "fallback_model": fallback,
        "final_test": final_test,
        "final_test_skill": skill(final_test, reference_test),
        "window": window,
        "rows": {"train": len(train), "val": len(val), "test": len(test)},
        "targets": targets,
    }


def report_markdown(outcome: dict[str, Any]) -> str:
    lines = ["# Prediction model comparison", "",
             "SYNTHETIC / SIMULATED data. Chronological split: "
             f"train {outcome['window']['train'][0]}..{outcome['window']['train'][-1]}, "
             f"validation {outcome['window']['val'][0]}..{outcome['window']['val'][-1]}, "
             f"test {outcome['window']['test'][0]}..{outcome['window']['test'][-1]}. "
             f"Rows: {outcome['rows']}.", "",
             "Skill = mean over targets of MAE / persistence MAE (lower is better, < 1 beats persistence). "
             "All candidates fitted on the training weeks only.", "",
             "| Model | Val skill | Test skill |", "|---|---:|---:|"]
    for name, r in outcome["candidates"].items():
        mark = " **(selected)**" if name == outcome["selected"] else ""
        lines.append(f"| {name}{mark} | {r['val_skill']:.3f} | {r['test_skill']:.3f} |")
    lines += ["", "## Test metrics per target (models fitted on training weeks)", "",
              "| Target | Model | MAE | RMSE | MAPE % (rows used) | Mean actual |", "|---|---|---:|---:|---:|---:|"]
    for t in outcome["targets"]:
        for name, r in outcome["candidates"].items():
            m = r["test"][t]
            lines.append(f"| {t} | {name} | {m['mae']:.3f} | {m['rmse']:.3f} | "
                         f"{m['mape']:.1f} ({m['n'] - m['mape_excluded']}) | {m['mean_actual']:.2f} |")
    lines += ["", f"## Final model: {outcome['selected']} refitted on train + validation", "",
              f"Test skill vs persistence: {outcome['final_test_skill']:.3f}", "",
              "| Target | MAE | RMSE | MAPE % |", "|---|---:|---:|---:|"]
    for t, m in outcome["final_test"].items():
        lines.append(f"| {t} | {m['mae']:.3f} | {m['rmse']:.3f} | {m['mape']:.1f} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--database", default=None)
    parser.add_argument("--config", default=None)
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    setup_logging(cfg.log_level)
    engine = get_engine(args.database)
    init_db(engine)
    repo = TrafficRepository(engine)
    obs = repo.observations("history")
    if obs.empty:
        raise SystemExit("No history in the database; run scripts/generate_history.py first")
    if not obs["is_synthetic"].all():
        raise SystemExit("Refusing to mix real and synthetic data without an explicit choice")

    outcome = train_and_select(prepare_dataset(obs, cfg), cfg)
    report = report_markdown(outcome)
    metadata = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "data_label": "synthetic/simulated",
        "features": FEATURE_COLUMNS,
        "targets": outcome["targets"],
        "horizons": list(cfg.prediction.horizons),
        "history_minutes": cfg.prediction.history_minutes,
        "data_window": outcome["window"],
        "rows": outcome["rows"],
        "selected_by": "validation skill (MAE relative to persistence)",
        "fitted_on": "train + validation",
        "test_metrics": outcome["final_test"],
        "test_skill": outcome["final_test_skill"],
        "candidates": {n: {k: v for k, v in r.items()} for n, r in outcome["candidates"].items()},
        "params": outcome["final_model"].params(),
    }
    model_id, path = save_model(outcome["final_model"], cfg.prediction.models_dir, metadata)
    (path / "report.md").write_text(report, encoding="utf-8")
    joblib.dump(outcome["fallback_model"], path / "fallback.joblib")
    repo.register_model({
        "id": model_id, "name": outcome["final_model"].name, "version": int(model_id.rsplit("_v", 1)[1]),
        "path": str(path.relative_to(cfg.prediction.models_dir.parent.parent)),
        "targets": outcome["targets"],
        "metrics": json.loads(json.dumps(outcome["final_test"])),
        "data_window": outcome["window"],
    })
    print(report)
    print(f"Saved {model_id} to {path}")


if __name__ == "__main__":
    main()
