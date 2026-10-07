"""Compare controllers on whole synthetic days held out from model training.

Usage:
    # tune the predictive controller on the validation week
    python scripts/evaluate_days.py --split val --controllers adaptive predictive --weights 0 0.25 0.5 1 2
    # final comparison on the test week
    python scripts/evaluate_days.py --split test --controllers fixed fixed_tuned adaptive predictive
    # including the RL policies (needs requirements-rl.txt and trained policies in models/rl)
    python scripts/evaluate_days.py --split test --controllers adaptive predictive rl rl_pred

Days come from the prediction model's metadata (validation or test dates), so
evaluation days are never days the model was fitted on. The demand of each day
is regenerated from its seed; SUMO seeds differ from the ones used to build
the history. Writes experiments/day_evaluation/<timestamp>-<split>/.
All data is SYNTHETIC / SIMULATED.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import date, datetime, time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import AppConfig, load_config  # noqa: E402
from src.evaluation.metrics import parse_tripinfo, window_metrics  # noqa: E402
from src.logging_config import setup_logging  # noqa: E402
from src.prediction.registry import load_model, resolve_model_path  # noqa: E402
from src.simulation.history import day_seed, prepare_day  # noqa: E402
from src.simulation.scenario_runner import load_predictor, run_simulation  # noqa: E402

WINDOWS = {"am_peak": (time(7, 0), time(9, 30)), "pm_peak": (time(16, 0), time(19, 0))}
INCIDENT_AFTER_S = 900  # also count 15 minutes after an incident ends
SUMMARY_METRICS = ["avg_waiting_time", "avg_queue_length", "max_queue_length", "avg_travel_time", "avg_stops",
                   "throughput_per_hour", "avg_co2_g", "fairness_jain_wait", "worst_direction_avg_wait"]


def variant_label(controller: str, weight: float | None, horizon: int | None) -> str:
    return controller if weight is None else f"{controller}(w={weight:g},h={horizon})"


def with_predictive(cfg: AppConfig, weight: float, horizon: int) -> AppConfig:
    predictive = dataclasses.replace(cfg.controllers.predictive, prediction_weight=weight, horizon_min=horizon)
    return dataclasses.replace(cfg, controllers=dataclasses.replace(cfg.controllers, predictive=predictive))


def run_job(day_iso: str, controller: str, weight: float | None, horizon: int | None, model_id: str,
            demand_seed: int, sumo_seed_base: int, out_root: str) -> dict:
    cfg = load_config()
    if weight is not None:
        cfg = with_predictive(cfg, weight, horizon)
    day = date.fromisoformat(day_iso)
    label = variant_label(controller, weight, horizon)
    run_dir = Path(out_root) / "runs" / day_iso
    demand, spec = prepare_day(day, demand_seed, cfg, out_dir=run_dir / "demand")
    predictor = load_predictor(cfg, model_id) if controller in ("predictive", "rl_pred") else None
    seed = day_seed(sumo_seed_base, day)
    safe = label.replace("(", "_").replace(")", "").replace(",", "_").replace("=", "")
    result = run_simulation(controller, spec, seed=seed, cfg=cfg, output_root=run_dir, predictor=predictor,
                            experiment_id=f"EVAL-{day_iso}-{safe}", write_timeseries=False)

    trips = parse_tripinfo(result.output_dir / "tripinfo.xml")
    epoch = spec.sim_epoch
    for r in result.minute_rows:
        r["sim_minute"] = int((r["timestamp"] - epoch).total_seconds() // 60)
    row = {"day": day_iso, "day_type": spec.day_type, "controller": label, "seed": seed,
           "incidents": len(demand.incidents), **{k: result.metrics[k] for k in SUMMARY_METRICS}}
    for name, (start, end) in WINDOWS.items():
        s = (datetime.combine(day, start) - epoch).total_seconds()
        e = (datetime.combine(day, end) - epoch).total_seconds()
        for k, v in window_metrics(trips, result.minute_rows, s, e).items():
            row[f"{name}_{k}"] = v
    for k, v in (window_metrics(trips, result.minute_rows, demand.incidents[0].start_s,
                                demand.incidents[0].end_s + INCIDENT_AFTER_S).items() if demand.incidents else []):
        row[f"incident_{k}"] = v
    (result.output_dir / "tripinfo.xml").unlink(missing_ok=True)
    return row


PAIRED_METRICS = ["avg_waiting_time", "avg_queue_length", "max_queue_length", "worst_direction_avg_wait",
                  "am_peak_avg_waiting_time", "pm_peak_avg_waiting_time", "incident_avg_waiting_time"]


def paired_vs(runs: pd.DataFrame, baseline: str) -> list[str]:
    """Per-day differences of every controller against ``baseline`` (negative = lower than baseline)."""
    if baseline not in set(runs["controller"]):
        return []
    base = runs[runs["controller"] == baseline].set_index("day")
    lines = [f"### Paired per-day difference vs {baseline} (negative = lower)", "",
             "| Controller | Metric | Days lower | Mean difference | Relative |", "|---|---|---:|---:|---:|"]
    for name, part in runs.groupby("controller", sort=False):
        if name == baseline:
            continue
        part = part.set_index("day")
        for m in PAIRED_METRICS:
            if m not in part.columns:
                continue
            diff = (part[m] - base[m]).dropna()
            if diff.empty:
                continue
            rel = diff.mean() / base.loc[diff.index, m].mean() * 100 if base.loc[diff.index, m].mean() else float("nan")
            lines.append(f"| {name} | {m} | {(diff < 0).sum()}/{len(diff)} | {diff.mean():+.2f} | {rel:+.1f}% |")
    return lines + [""]


def summarise(runs: pd.DataFrame) -> str:
    def table(df: pd.DataFrame, cols: list[str], title: str) -> list[str]:
        g = df.groupby("controller", sort=False)[cols].mean()
        lines = [f"### {title} (mean over {df['day'].nunique()} days)", "",
                 "| Controller | " + " | ".join(cols) + " |", "|---|" + "---:|" * len(cols)]
        for name, r in g.iterrows():
            lines.append(f"| {name} | " + " | ".join(f"{r[c]:.2f}" for c in cols) + " |")
        return lines + [""]

    lines = table(runs, SUMMARY_METRICS, "Whole day (06:00-22:00)")
    for w in WINDOWS:
        lines += table(runs, [f"{w}_{k}" for k in ("avg_waiting_time", "avg_queue", "max_queue", "avg_travel_time")],
                       f"{w} ({WINDOWS[w][0]:%H:%M}-{WINDOWS[w][1]:%H:%M})")
    inc = runs[runs["incidents"] > 0]
    if not inc.empty:
        lines += table(inc, [f"incident_{k}" for k in ("avg_waiting_time", "avg_queue", "max_queue", "avg_travel_time")],
                       "Incident windows (surge + 15 min)")
    lines += paired_vs(runs, "adaptive")
    for dt, part in runs.groupby("day_type"):
        lines += table(part, ["avg_waiting_time", "avg_queue_length", "max_queue_length", "avg_travel_time"],
                       f"Day type {dt}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--split", choices=["val", "test"], required=True)
    parser.add_argument("--controllers", nargs="+", default=["fixed_tuned", "adaptive", "predictive"])
    parser.add_argument("--weights", nargs="*", type=float, default=None,
                        help="predictive prediction_weight values to try (default: config value)")
    parser.add_argument("--horizons", nargs="*", type=int, default=None, help="predictive horizons to try")
    parser.add_argument("--model", default=None, help="prediction model id (default: config / most recent)")
    parser.add_argument("--days", nargs="*", default=None, help="explicit ISO dates (overrides --split)")
    parser.add_argument("--demand-seed", type=int, default=2026, help="must match the history generation")
    parser.add_argument("--sumo-seed", type=int, default=101, help="differs from the history seed on purpose")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    setup_logging("WARNING")
    cfg = load_config()
    model_path = resolve_model_path(cfg.prediction.models_dir, args.model or cfg.controllers.predictive.model)
    _, meta = load_model(model_path)
    days = args.days or meta["data_window"][args.split]
    weights = args.weights if args.weights else [cfg.controllers.predictive.prediction_weight]
    horizons = args.horizons if args.horizons else [cfg.controllers.predictive.horizon_min]

    out = cfg.paths.experiments_dir / "day_evaluation" / f"{datetime.now():%Y%m%d-%H%M%S}-{args.split}"
    out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for day in days:
        for c in args.controllers:
            if c == "predictive":
                jobs += [(day, c, w, h) for w in weights for h in horizons]
            else:
                jobs.append((day, c, None, None))
    print(f"{len(days)} days ({args.split}) x {len(jobs) // len(days)} controllers = {len(jobs)} runs, "
          f"model {meta['model_id']}", flush=True)

    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_job, d, c, w, h, meta["model_id"], args.demand_seed, args.sumo_seed, str(out))
                   for d, c, w, h in jobs]
        for i, fut in enumerate(as_completed(futures), 1):
            row = fut.result()
            rows.append(row)
            print(f"[{i}/{len(jobs)}] {row['day']} {row['controller']:<26} wait={row['avg_waiting_time']:.2f}s "
                  f"queue={row['avg_queue_length']:.2f} maxq={row['max_queue_length']}", flush=True)

    runs = pd.DataFrame(rows).sort_values(["day", "controller"])
    runs.to_csv(out / "runs.csv", index=False)
    header = [f"# Day evaluation: {args.split} days {days[0]}..{days[-1]}", "",
              f"SYNTHETIC / SIMULATED. Prediction model {meta['model_id']}. SUMO seed base {args.sumo_seed}, "
              f"demand seed {args.demand_seed}.", ""]
    (out / "summary.md").write_text("\n".join(header) + summarise(runs) + "\n", encoding="utf-8")
    (out / "config.json").write_text(json.dumps({**vars(args), "days": days, "model": meta["model_id"]}, indent=2),
                                     encoding="utf-8")
    print("\n".join(header) + summarise(runs))
    print(f"Results written to {out}")


if __name__ == "__main__":
    main()
