"""Saved forecasters on fresh days, inference only (docs/preregistration.md section 6, A5).

Usage:
    python scripts/evaluate_forecasters.py --database sqlite:///datasets/traffic_confirm.db \
        --models random_forest_v3 --expect-days 2026-04-06:2026-05-03 \
        --expect-sha256 random_forest_v3=8bd74cd4... random_forest_v3/fallback=f77f8860... \
        --out experiments/confirmation/forecast-single
    python scripts/evaluate_forecasters.py --network grid --database sqlite:///datasets/traffic_grid_confirm.db \
        --models lstm_grid_v1 random_forest_grid_v2 --expect-days 2026-04-06:2026-04-19 \
        --out experiments/confirmation/forecast-grid

The first model is the primary one (F1 / F2): it is compared with the historical average stored with
it; every other comparison is secondary. Nothing is fitted. Refuses data that are not exactly the
expected days, days any model has seen, model files whose sha256 differs from --expect-sha256, real
(non-synthetic) rows, and an existing output folder. Writes forecasts.md, comparisons.csv,
metrics.csv, per_day.csv and run.json. All data is SYNTHETIC / SIMULATED.
"""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import load_config  # noqa: E402
from src.database.database import get_engine  # noqa: E402
from src.database.repository import TrafficRepository  # noqa: E402
from src.prediction.features import is_network, target_columns  # noqa: E402
from src.prediction.fresh_eval import (  # noqa: E402
    PRIMARY_TARGET, LeakageError, check_checksums, check_no_leakage, compare, data_days, day_errors, group_masks,
    load_candidates, metrics, planned_comparisons, predict_all,
)
from src.prediction.train import prepare_dataset  # noqa: E402


def day_range(spec: str) -> list[str]:
    if ":" in spec:
        first, last = (date.fromisoformat(s) for s in spec.split(":"))
        return [(first + timedelta(days=i)).isoformat() for i in range((last - first).days + 1)]
    return [date.fromisoformat(s).isoformat() for s in spec.split(",")]


def git_head() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def fmt(x: float, digits: int = 3, signed: bool = False) -> str:
    return f"{x:+.{digits}f}" if signed else f"{x:.{digits}f}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--database", required=True, help="the fresh history, e.g. sqlite:///datasets/traffic_confirm.db")
    parser.add_argument("--network", default="single")
    parser.add_argument("--models", nargs="+", required=True, help="model ids; the first is the primary one")
    parser.add_argument("--models-dir", type=Path, default=None, help="default: prediction.models_dir of the config")
    parser.add_argument("--expect-days", required=True, help="FIRST:LAST or a comma list: exactly the days to score")
    parser.add_argument("--expect-sha256", nargs="*", default=[], help="label=sha256 (label: id or id/fallback)")
    parser.add_argument("--resamples", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=20261016)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists() and any(args.out.iterdir()):
        raise SystemExit(f"{args.out} exists and is not empty; results are never overwritten")

    cfg = load_config().with_network(args.network)
    network = cfg.net if is_network(cfg.net) else None
    targets = target_columns(cfg.prediction.horizons)
    obs = TrafficRepository(get_engine(args.database, args.network)).observations("history")
    if obs.empty:
        raise SystemExit(f"No history rows in {args.database}")
    if not obs["is_synthetic"].all():
        raise SystemExit("Refusing real (non-synthetic) rows: this evaluation is for the synthetic confirmation days")
    data = prepare_dataset(obs, cfg, network)

    candidates = load_candidates(args.models_dir or cfg.prediction.models_dir, args.models, targets)
    expected_sha = dict(item.split("=", 1) for item in args.expect_sha256)
    try:
        check_checksums(candidates, expected_sha)
        check_no_leakage(data, candidates, day_range(args.expect_days))
    except LeakageError as exc:
        raise SystemExit(f"Refused: {exc}") from exc

    preds = predict_all(data, candidates, targets)
    table = metrics(data, preds, targets, cfg.prediction.mape_min_actual)
    per_day = day_errors(data, preds, PRIMARY_TARGET)
    results = [{"role": role, **compare(per_day, a, b, resamples=args.resamples, seed=args.seed)}
               for role, a, b in planned_comparisons(args.models)]
    groups = {g: metrics(data[m], {k: v[m] for k, v in preds.items()}, targets, cfg.prediction.mape_min_actual)
              for g, m in group_masks(data).items()}

    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "comparisons.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    with (args.out / "metrics.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate", "group", "target", "mae", "rmse", "mape", "n", "mean_actual", "skill"])
        for group, tab in [("all", table), *groups.items()]:
            for label, m in tab.items():
                for t, v in m["targets"].items():
                    writer.writerow([label, group, t, v["mae"], v["rmse"], v["mape"], v["n"], v["mean_actual"], m["skill"]])
    (per_day.rename_axis("day")).to_csv(args.out / "per_day.csv")

    days = data_days(data)
    lines = [f"# Forecasters on fresh days ({args.network})", "",
             f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC from git `{git_head()}`. Inference only: "
             "nothing was fitted. SYNTHETIC / SIMULATED.", "",
             f"Data: `{args.database}`, {len(days)} days ({days[0]} … {days[-1]}), {len(data)} rows. Leakage check "
             "passed: exactly the expected days, none in any model's data window.", "",
             "Candidates: " + "; ".join(f"`{c.label}`" + (f" (sha256 {c.sha256[:12]}…)" if c.sha256 else "")
                                        for c in candidates) + ".", "",
             f"## Comparisons on the primary metric (MAE of `{PRIMARY_TARGET}`)", "",
             f"Day-level block bootstrap ({args.resamples} resamples, seed {args.seed}). *Better* = at least 3 % "
             "lower MAE and the interval below 0 (docs/preregistration.md §6).", "",
             "| Role | A | B | MAE A | MAE B | A − B (%) | 95 % interval (%) | Verdict |", "|---|---|---|---:|---:|---:|---|---|"]
    for r in results:
        lines.append(f"| {r['role']} | `{r['a']}` | `{r['b']}` | {fmt(r['mae_a'])} | {fmt(r['mae_b'])} | "
                     f"{fmt(r['relative_pct'], 1, True)} | {fmt(r['ci_low_pct'], 1, True)} … "
                     f"{fmt(r['ci_high_pct'], 1, True)} | {r['verdict']} |")
    lines += ["", "## MAE per target (all rows) and skill against persistence", "",
              "| Candidate | " + " | ".join(targets) + " | Skill |", "|---|" + "---:|" * (len(targets) + 1)]
    for label, m in table.items():
        lines.append(f"| `{label}` | " + " | ".join(fmt(m["targets"][t]["mae"]) for t in targets) +
                     f" | {fmt(m['skill'])} |")
    for g, tab in groups.items():
        lines += ["", f"Skill on {g} approaches: " + ", ".join(f"`{k}` {fmt(v['skill'])}" for k, v in tab.items()) + "."]
    (args.out / "forecasts.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (args.out / "run.json").write_text(json.dumps({
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "git_head": git_head(),
        "database": args.database, "network": args.network, "days": days, "rows": len(data),
        "candidates": {c.label: c.sha256 for c in candidates}, "expected_sha256": expected_sha,
        "primary_target": PRIMARY_TARGET, "resamples": args.resamples, "seed": args.seed,
    }, indent=2), encoding="utf-8")
    for r in results:   # plain ASCII: some consoles cannot print the report's symbols
        print(f"{r['role']:<9} {r['a']} vs {r['b']}: {r['relative_pct']:+.1f} % "
              f"[{r['ci_low_pct']:+.1f}, {r['ci_high_pct']:+.1f}] -> {r['verdict']}")
    print(f"Outputs in {args.out}")


if __name__ == "__main__":
    main()
