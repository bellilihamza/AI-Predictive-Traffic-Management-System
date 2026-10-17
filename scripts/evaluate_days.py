"""Compare controllers on whole synthetic days held out from model training.

Usage:
    # tune the predictive controller on the validation week
    python scripts/evaluate_days.py --split val --controllers adaptive predictive --weights 0 0.25 0.5 1 2
    # final comparison on the test week
    python scripts/evaluate_days.py --split test --controllers fixed fixed_tuned adaptive predictive
    # including the RL policies (needs requirements-rl.txt and trained policies in models/rl)
    python scripts/evaluate_days.py --split test --controllers adaptive predictive rl rl_pred
    # 2x2 grid; predictive also with the ablation model (no neighbour features)
    python scripts/evaluate_days.py --network grid --split test \
        --controllers fixed_tuned fixed_coordinated adaptive predictive --compare-models random_forest_grid_local_v1
    # explicit days (the split then only labels the folder), demand scaled x1.25 (demand stress)
    python scripts/evaluate_days.py --split test --days 2026-04-06 --controllers adaptive predictive \
        --sumo-seed 202 --demand-scale 1.25
    # predictive controller variants side by side (configs/controllers/predictive_variants.yaml)
    python scripts/evaluate_days.py --split val --controllers adaptive predictive \
        --variants baseline i1_surge i2_waiting_only i2_cap i3_guard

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
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import PROJECT_ROOT, AppConfig, load_config  # noqa: E402
from src.evaluation.metrics import parse_tripinfo, window_metrics  # noqa: E402
from src.logging_config import setup_logging  # noqa: E402
from src.prediction.registry import load_model, resolve_model_path  # noqa: E402
from src.simulation.demand import load_demand_config, scaled_demand_config  # noqa: E402
from src.simulation.history import day_seed, prepare_any_day  # noqa: E402
from src.simulation.scenario_runner import load_predictor, run_simulation  # noqa: E402

WINDOWS = {"am_peak": (time(7, 0), time(9, 30)), "pm_peak": (time(16, 0), time(19, 0))}
INCIDENT_AFTER_S = 900  # also count 15 minutes after an incident ends
SUMMARY_METRICS = ["avg_waiting_time", "avg_queue_length", "max_queue_length", "avg_travel_time", "avg_stops",
                   "throughput_per_hour", "avg_co2_g", "fairness_jain_wait", "worst_direction_avg_wait"]
# Per-run safety counters, written to runs.csv (not to the summary tables); see docs/evidence.md.
SAFETY_METRICS = ["max_waiting_time", "p95_waiting_time", "teleports", "colliding_vehicles", "emergency_stops"]


VARIANTS_FILE = PROJECT_ROOT / "configs" / "controllers" / "predictive_variants.yaml"
# Fields a variant may set; weight, horizon and model come from --weights / --horizons / --model.
VARIANT_FIELDS = ("anticipation", "surge_window_s", "apply_to", "cap_ratio", "anticipation_max_wait_s")


def load_variants(path: Path = VARIANTS_FILE) -> dict[str, dict]:
    """Named predictive-controller variants: name -> fields of controllers.predictive to override."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    variants = raw.get("variants") or {}
    for name, options in variants.items():
        unknown = set(options or {}) - set(VARIANT_FIELDS)
        if unknown:
            raise SystemExit(f"{path}: variant {name!r} sets {sorted(unknown)}; allowed: {list(VARIANT_FIELDS)}")
    return {name: dict(options or {}) for name, options in variants.items()}


def variant_label(controller: str, weight: float | None, horizon: int | None, model: str | None = None,
                  variant: str | None = None) -> str:
    label = controller if weight is None else f"{controller}(w={weight:g},h={horizon})"
    label = label if model is None else f"{label}[{model}]"
    return label if variant is None else f"{label}@{variant}"


def incident_window(inc) -> tuple[float, float]:
    """(start_s, end_s) of a single-intersection Incident or a network entry incident (dict)."""
    return (inc["start_s"], inc["end_s"]) if isinstance(inc, dict) else (inc.start_s, inc.end_s)


def propagation(cfg: AppConfig, inc: dict, minute_rows: list[dict]) -> dict[str, float]:
    """Does an entry surge reach the next junction? Arrivals and queue on the surged entry approach and on the
    downstream link (straight on), during the surge relative to the 30 minutes before it."""
    net = cfg.net
    entry = net.entries[inc["entry"]]
    heading_to = {"north": "south", "south": "north", "east": "west", "west": "east"}[entry.direction]
    downstream = next((j for j in net.ids if net.upstream(j, entry.direction) == entry.junction), None)
    out: dict[str, float] = {}
    targets = {"entry": (entry.junction, entry.direction)}
    if downstream is not None:
        targets["downstream"] = (downstream, entry.direction)   # e.g. A north -> C north (vehicles heading south)
    start, end = inc["start_s"] / 60, inc["end_s"] / 60
    for name, (junction, direction) in targets.items():
        rows = [r for r in minute_rows if r["intersection_id"] == junction and r["direction"] == direction]
        during = [r for r in rows if start <= r["sim_minute"] < end]
        before = [r for r in rows if start - 30 <= r["sim_minute"] < start]
        for k in ("arrivals", "queue_length"):
            d, b = _mean_of(during, k), _mean_of(before, k)
            out[f"{name}_{k}_ratio"] = d / b if b else float("nan")
    out["downstream_junction"] = downstream or ""
    out["heading"] = heading_to
    return out


def _mean_of(rows: list[dict], key: str) -> float:
    return sum(r[key] for r in rows) / len(rows) if rows else 0.0


def with_predictive(cfg: AppConfig, weight: float, horizon: int, options: dict | None = None) -> AppConfig:
    predictive = dataclasses.replace(cfg.controllers.predictive, prediction_weight=weight, horizon_min=horizon,
                                     **(options or {}))
    return dataclasses.replace(cfg, controllers=dataclasses.replace(cfg.controllers, predictive=predictive))


def run_job(day_iso: str, controller: str, weight: float | None, horizon: int | None, model_id: str,
            demand_seed: int, sumo_seed_base: int, out_root: str, network: str = "single",
            label_model: bool = False, demand_scale: float = 1.0, variant: str | None = None,
            variant_options: dict | None = None) -> dict:
    cfg = load_config().with_network(network)
    if weight is not None:
        cfg = with_predictive(cfg, weight, horizon, variant_options)
    day = date.fromisoformat(day_iso)
    uses_model = controller in ("predictive", "rl_pred")
    label = variant_label(controller, weight, horizon, model_id if label_model and uses_model else None, variant)
    run_dir = Path(out_root) / "runs" / day_iso
    # demand stress: the same day with every profile value scaled (nominal runs keep the default path)
    demand_config = scaled_demand_config(load_demand_config(), demand_scale) if demand_scale != 1.0 else None
    demand, spec = prepare_any_day(day, demand_seed, cfg, out_dir=run_dir / "demand", demand_config=demand_config)
    predictor = None
    if uses_model:
        predictor = ({i: load_predictor(cfg, model_id, i) for i in cfg.net.ids} if len(cfg.net.ids) > 1
                     else load_predictor(cfg, model_id))
    seed = day_seed(sumo_seed_base, day)
    safe = (label.replace("(", "_").replace(")", "").replace(",", "_").replace("=", "").replace("[", "_")
            .replace("]", "").replace("@", "_"))
    result = run_simulation(controller, spec, seed=seed, cfg=cfg, output_root=run_dir, predictor=predictor,
                            experiment_id=f"EVAL-{day_iso}-{safe}", write_timeseries=False)

    trips = parse_tripinfo(result.output_dir / "tripinfo.xml")
    epoch = spec.sim_epoch
    for r in result.minute_rows:
        r["sim_minute"] = int((r["timestamp"] - epoch).total_seconds() // 60)
    row = {"day": day_iso, "day_type": spec.day_type, "controller": label, "seed": seed,
           "demand_scale": demand_scale, "incidents": len(demand.incidents),
           **{k: result.metrics[k] for k in SUMMARY_METRICS},
           **{k: result.metrics[k] for k in SAFETY_METRICS}}
    for name, (start, end) in WINDOWS.items():
        s = (datetime.combine(day, start) - epoch).total_seconds()
        e = (datetime.combine(day, end) - epoch).total_seconds()
        for k, v in window_metrics(trips, result.minute_rows, s, e).items():
            row[f"{name}_{k}"] = v
    if demand.incidents:
        s, e = incident_window(demand.incidents[0])
        for k, v in window_metrics(trips, result.minute_rows, s, e + INCIDENT_AFTER_S).items():
            row[f"incident_{k}"] = v
        if isinstance(demand.incidents[0], dict):
            for k, v in propagation(cfg, demand.incidents[0], result.minute_rows).items():
                row[f"propagation_{k}"] = v
    for k, v in result.metrics.items():
        if k.startswith("avg_queue_") and k != "avg_queue_length":   # per junction on a network
            row[k] = v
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
    junction_cols = [c for c in runs.columns if c.startswith("avg_queue_") and c != "avg_queue_length"]
    if junction_cols:
        lines += table(runs, junction_cols, "Mean queue per junction (halted vehicles, all approaches)")
    prop_cols = [c for c in runs.columns if c.startswith("propagation_") and c.endswith("_ratio")]
    if prop_cols and not inc.empty:
        lines += table(inc, prop_cols, "Surge propagation: incident window / 30 min before (entry vs downstream link)")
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
    parser.add_argument("--model", default=None, help="prediction model id (default: config / network default)")
    parser.add_argument("--compare-models", nargs="*", default=[],
                        help="further prediction models to run the predictive controller with")
    parser.add_argument("--network", default="single", help="single or a network in configs/networks/")
    parser.add_argument("--days", nargs="*", default=None, help="explicit ISO dates (overrides --split)")
    parser.add_argument("--demand-seed", type=int, default=2026, help="must match the history generation")
    parser.add_argument("--sumo-seed", type=int, default=101, help="differs from the history seed on purpose")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--demand-scale", type=float, default=1.0,
                        help="multiply every demand profile value (demand stress, docs/preregistration.md section 2)")
    parser.add_argument("--variants", nargs="+", default=None,
                        help="predictive controller variants to run side by side (names in --variants-file); "
                             "default: the configured controller only, without a variant label")
    parser.add_argument("--variants-file", default=str(VARIANTS_FILE), help="YAML file of named variants")
    parser.add_argument("--configs", nargs="+", default=None, metavar="WEIGHT@VARIANT",
                        help="explicit predictive configurations, e.g. 0.25@baseline 0.5@i2_cap_050, instead of "
                             "every --weights x --variants combination")
    args = parser.parse_args()
    if not args.demand_scale > 0:
        raise SystemExit(f"--demand-scale must be > 0, got {args.demand_scale}")
    configs: list[tuple[float, str]] = []
    if args.configs:
        if args.weights or args.variants:
            raise SystemExit("--configs replaces --weights and --variants; give one or the other")
        for c in args.configs:
            weight, sep, variant = c.partition("@")
            try:
                configs.append((float(weight), variant))
            except ValueError:
                raise SystemExit(f"--configs {c!r}: expected WEIGHT@VARIANT, e.g. 0.25@baseline") from None
            if not sep or not variant:
                raise SystemExit(f"--configs {c!r}: expected WEIGHT@VARIANT, e.g. 0.25@baseline")
        if len(set(configs)) != len(configs):
            raise SystemExit(f"--configs lists a configuration twice: {args.configs}")
        args.variants = list(dict.fromkeys(v for _, v in configs))   # validated like --variants below
    variant_options: dict[str, dict] = {}
    if args.variants:
        if "predictive" not in args.controllers:
            raise SystemExit("--variants applies to the predictive controller; add predictive to --controllers")
        if len(set(args.variants)) != len(args.variants):
            raise SystemExit(f"--variants lists a variant twice: {args.variants}")
        known = load_variants(Path(args.variants_file))
        missing = [v for v in args.variants if v not in known]
        if missing:
            raise SystemExit(f"Unknown variant(s) {missing}; {args.variants_file} defines {sorted(known)}")
        variant_options = {v: known[v] for v in args.variants}

    setup_logging("WARNING")
    cfg = load_config().with_network(args.network)
    default_model = cfg.net.prediction_model if len(cfg.net.ids) > 1 else cfg.controllers.predictive.model
    model_path = resolve_model_path(cfg.prediction.models_dir, args.model or default_model, args.network)
    _, meta = load_model(model_path)
    days = args.days or meta["data_window"][args.split]
    weights = args.weights if args.weights else [cfg.controllers.predictive.prediction_weight]
    horizons = args.horizons if args.horizons else [cfg.controllers.predictive.horizon_min]
    if configs:
        weights = list(dict.fromkeys(w for w, _ in configs))
    pairs = configs or [(w, v) for w in weights for v in (args.variants or [None])]
    for w, v in pairs:                               # invalid values fail here, before any run starts
        for h in horizons:
            with_predictive(cfg, w, h, variant_options.get(v))

    suffix = args.split if args.network == "single" else f"{args.network}-{args.split}"
    out = cfg.paths.experiments_dir / "day_evaluation" / f"{datetime.now():%Y%m%d-%H%M%S}-{suffix}"
    out.mkdir(parents=True, exist_ok=True)
    models = [meta["model_id"], *args.compare_models]
    jobs = []
    for day in days:
        for c in args.controllers:
            if c == "predictive":
                jobs += [(day, c, w, h, m, v) for w, v in pairs for h in horizons for m in models]
            else:
                jobs.append((day, c, None, None, meta["model_id"], None))
    print(f"{len(days)} days ({args.split}) x {len(jobs) // len(days)} controllers = {len(jobs)} runs, "
          f"model {meta['model_id']}", flush=True)

    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_job, d, c, w, h, m, args.demand_seed, args.sumo_seed, str(out), args.network,
                               len(models) > 1, args.demand_scale, v, variant_options.get(v))
                   for d, c, w, h, m, v in jobs]
        for i, fut in enumerate(as_completed(futures), 1):
            row = fut.result()
            rows.append(row)
            print(f"[{i}/{len(jobs)}] {row['day']} {row['controller']:<40} wait={row['avg_waiting_time']:.2f}s "
                  f"queue={row['avg_queue_length']:.2f} maxq={row['max_queue_length']}", flush=True)

    runs = pd.DataFrame(rows).sort_values(["day", "controller"])
    runs.to_csv(out / "runs.csv", index=False)
    header = [f"# Day evaluation: {args.split} days {days[0]}..{days[-1]}", "",
              f"SYNTHETIC / SIMULATED. Network {args.network}. Prediction model(s) {', '.join(models)}. "
              f"SUMO seed base {args.sumo_seed}, "
              f"demand seed {args.demand_seed}"
              + (f", demand scaled x{args.demand_scale:g}." if args.demand_scale != 1.0 else "."), ""]
    (out / "summary.md").write_text("\n".join(header) + summarise(runs) + "\n", encoding="utf-8")
    record = {**vars(args), "days": days, "models": models}
    if variant_options:          # every variant field of every variant as run, defaults included
        record["variant_options"] = {
            v: {f: getattr(with_predictive(cfg, weights[0], horizons[0], o).controllers.predictive, f)
                for f in VARIANT_FIELDS}
            for v, o in variant_options.items()}
    (out / "config.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print("\n".join(header) + summarise(runs))
    print(f"Results written to {out}")


if __name__ == "__main__":
    main()
