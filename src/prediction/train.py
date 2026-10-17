"""Train and compare prediction models on the synthetic history.

Usage:
    python -m src.prediction.train
    python -m src.prediction.train --database sqlite:///datasets/traffic.db
    python -m src.prediction.train --network grid                 # with neighbour features
    python -m src.prediction.train --network grid --no-neighbours # ablation

Steps:
1. load one-minute observations (purpose = history) from the database;
2. build features/targets (src/prediction/features.py);
3. split chronologically by date: train -> validation -> test (no shuffling);
4. fit every candidate on train, compare on validation (skill = MAE relative to persistence);
5. refit the best candidate on train + validation, report its test metrics;
6. save it as a new version under models/prediction/ and register it in the database.

Test metrics of all candidates (fitted on train only) are reported too. On a
network the test error is also reported separately for internal approaches
(links from another junction) and external arms. The ablation without
neighbour features uses exactly the same rows.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime
from typing import Any

import joblib
import pandas as pd

from src.config import AppConfig, NetworkConfig, load_config
from src.database.database import get_engine, init_db
from src.database.repository import TrafficRepository
from src.logging_config import setup_logging
from src.prediction.evaluate import evaluate_model, skill
from src.prediction.features import (
    FEATURE_COLUMNS,
    build_features,
    complete_rows,
    feature_columns,
    is_network,
    split_by_date,
    target_columns,
)
from src.prediction.models.baseline import make_models
from src.prediction.registry import save_model


def prepare_dataset(obs: pd.DataFrame, cfg: AppConfig, network: NetworkConfig | None = None) -> pd.DataFrame:
    """Feature rows with every feature (neighbour features included) and target present."""
    p = cfg.prediction
    feats = build_features(obs, p.horizons, with_targets=True, history_minutes=p.history_minutes, network=network)
    return complete_rows(feats, feature_columns(network) + target_columns(p.horizons))


def _groups(data: pd.DataFrame) -> dict[str, pd.Series]:
    """Row masks for the error breakdown: internal approaches vs external arms (networks only)."""
    if "is_internal" not in data.columns:
        return {}
    return {"internal": data["is_internal"] == 1, "external": data["is_internal"] == 0}


FIT_ON = ("train+val", "train")


def train_and_select(data: pd.DataFrame, cfg: AppConfig, features: list[str] = FEATURE_COLUMNS,
                     select: str | None = None, fit_on: str = "train+val") -> dict[str, Any]:
    """Fit and compare the candidates; ``select`` forces the final model (e.g. for a like-for-like ablation).

    ``fit_on="train"`` keeps the final model (and its historical-average fallback) fitted on the
    training weeks only, so that its forecasts on the validation week are out of sample, e.g. for
    tuning a controller on that week (docs/evidence.md section 7, item 4)."""
    if fit_on not in FIT_ON:
        raise ValueError(f"fit_on must be one of {FIT_ON}, got {fit_on!r}")
    p = cfg.prediction
    targets = target_columns(p.horizons)
    train, val, test, window = split_by_date(data, p.train_weeks, p.val_weeks, p.test_weeks)
    groups = _groups(test)

    def models():
        return make_models(p.random_state, p.ridge_alpha, dict(p.random_forest), features, p.history_minutes)

    def cols(model) -> list[str]:
        # The recurrent models also read the seq_* history columns (src/prediction/models/lstm.py).
        return model.input_columns(features)

    results: dict[str, Any] = {}
    for model in models():
        started = time.perf_counter()
        model.fit(train[cols(model)], train[targets])
        fit_seconds = time.perf_counter() - started
        test_pred = model.predict(test[cols(model)])
        results[model.name] = {
            "fit_seconds": round(fit_seconds, 1),
            "val": evaluate_model(model.predict(val[cols(model)]), val[targets], p.mape_min_actual),
            "test": evaluate_model(test_pred, test[targets], p.mape_min_actual),
            "test_groups": {g: evaluate_model(test_pred[m], test.loc[m, targets], p.mape_min_actual)
                            for g, m in groups.items()},
        }
    reference = results["persistence"]
    for name, r in results.items():
        r["val_skill"] = skill(r["val"], reference["val"])
        r["test_skill"] = skill(r["test"], reference["test"])
        r["test_group_skill"] = {g: skill(m, reference["test_groups"][g]) for g, m in r["test_groups"].items()}
    best = min(results, key=lambda n: results[n]["val_skill"])
    if select is not None:
        if select not in results:
            raise ValueError(f"Unknown candidate {select!r}; choose from {sorted(results)}")
        best = select

    final = next(m for m in models() if m.name == best)
    train_val = pd.concat([train, val]) if fit_on == "train+val" else train
    final.fit(train_val[cols(final)], train_val[targets])
    final_pred = final.predict(test[cols(final)])
    final_test = evaluate_model(final_pred, test[targets], p.mape_min_actual)
    final_groups = {g: evaluate_model(final_pred[m], test.loc[m, targets], p.mape_min_actual)
                    for g, m in groups.items()}
    # Calendar-only model used online until enough recent history exists.
    fallback = next(m for m in make_models() if m.name == "historical_average")
    fallback.fit(train_val[features], train_val[targets])

    return {
        "candidates": results,
        "selected": best,
        "final_model": final,
        "fallback_model": fallback,
        "final_test": final_test,
        "final_test_skill": skill(final_test, reference["test"]),
        "final_test_groups": final_groups,
        "final_test_group_skill": {g: skill(m, reference["test_groups"][g]) for g, m in final_groups.items()},
        "window": window,
        "rows": {"train": len(train), "val": len(val), "test": len(test)},
        "targets": targets,
        "features": list(features),
        "fitted_on": "train + validation" if fit_on == "train+val" else "train",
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
             "| Model | Val skill | Test skill | Fit time (s) |", "|---|---:|---:|---:|"]
    for name, r in outcome["candidates"].items():
        mark = " **(selected)**" if name == outcome["selected"] else ""
        lines.append(f"| {name}{mark} | {r['val_skill']:.3f} | {r['test_skill']:.3f} | {r.get('fit_seconds', float('nan')):.1f} |")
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
    if outcome.get("final_test_groups"):
        groups = list(outcome["final_test_groups"])
        lines += ["", "## Test error by approach type (final model)", "",
                  "Internal = link from another junction of the network; external = entry arm.", "",
                  "| Group | Skill vs persistence | " + " | ".join(f"MAE {t}" for t in outcome["targets"]) + " |",
                  "|---|---:|" + "---:|" * len(outcome["targets"])]
        for g in groups:
            m = outcome["final_test_groups"][g]
            lines.append(f"| {g} | {outcome['final_test_group_skill'][g]:.3f} | "
                         + " | ".join(f"{m[t]['mae']:.3f}" for t in outcome["targets"]) + " |")
        lines += ["", "Candidates (fitted on training weeks), test skill by group:", "",
                  "| Model | " + " | ".join(groups) + " |", "|---|" + "---:|" * len(groups)]
        for name, r in outcome["candidates"].items():
            lines.append(f"| {name} | " + " | ".join(f"{r['test_group_skill'][g]:.3f}" for g in groups) + " |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--database", default=None)
    parser.add_argument("--config", default=None)
    parser.add_argument("--network", default="single", help="single or a network in configs/networks/")
    parser.add_argument("--no-neighbours", action="store_true",
                        help="ablation on a network: leave out the upstream (neighbour) features")
    parser.add_argument("--select", default=None,
                        help="force this candidate as the final model instead of the best on validation")
    parser.add_argument("--fit-on", choices=FIT_ON, default="train+val",
                        help="data for the final model and its fallback; 'train' keeps the validation week out of "
                             "sample (for tuning a controller on it)")
    args = parser.parse_args(argv)

    cfg = load_config(args.config).with_network(args.network)
    network = cfg.net if is_network(cfg.net) else None
    if args.no_neighbours and network is None:
        raise SystemExit("--no-neighbours only applies to a multi-intersection network")
    features = feature_columns(network, neighbours=not args.no_neighbours)
    setup_logging(cfg.log_level)
    engine = get_engine(args.database, args.network)
    init_db(engine)
    repo = TrafficRepository(engine)
    obs = repo.observations("history")
    if obs.empty:
        raise SystemExit("No history in the database; run scripts/generate_history.py first")
    if not obs["is_synthetic"].all():
        raise SystemExit("Refusing to mix real and synthetic data without an explicit choice")

    outcome = train_and_select(prepare_dataset(obs, cfg, network), cfg, features, args.select, args.fit_on)
    if network is not None:
        # e.g. random_forest_grid_v1 (neighbour features) / random_forest_grid_local_v1 (ablation)
        outcome["final_model"].name = f"{outcome['selected']}_{network.name}" + ("_local" if args.no_neighbours else "")
    report = report_markdown(outcome)
    metadata = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "data_label": "synthetic/simulated",
        "network": cfg.net.name,
        "neighbour_features": network is not None and not args.no_neighbours,
        "features": features,
        "targets": outcome["targets"],
        "horizons": list(cfg.prediction.horizons),
        "history_minutes": cfg.prediction.history_minutes,
        "data_window": outcome["window"],
        "rows": outcome["rows"],
        "selected_by": (f"forced by --select {args.select}" if args.select
                        else "validation skill (MAE relative to persistence)"),
        "fitted_on": outcome["fitted_on"],
        "test_metrics": outcome["final_test"],
        "test_skill": outcome["final_test_skill"],
        "test_metrics_by_group": outcome["final_test_groups"],
        "test_skill_by_group": outcome["final_test_group_skill"],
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
