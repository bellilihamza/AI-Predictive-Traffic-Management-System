"""Run every controller on every scenario with the same seeds and compare them.

Usage:
    python scripts/compare_controllers.py                   # all scenarios, seeds 1..3
    python scripts/compare_controllers.py --seeds 5 --scenarios normal morning_peak
    python scripts/compare_controllers.py --network grid    # grid scenarios, non-RL controllers

Writes:
    experiments/<controller>/<EXP-id>/...          per-run outputs
    experiments/comparison/<timestamp>/runs.csv     one row per run
    experiments/comparison/<timestamp>/summary.csv  mean over seeds
    experiments/comparison/<timestamp>/summary.md   markdown tables

All numbers come from the simulations actually run by this script.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import load_config, load_scenarios  # noqa: E402
from src.evaluation.reports import relative_change, results_frame, summary_table, to_markdown  # noqa: E402
from src.logging_config import setup_logging  # noqa: E402
from src.simulation.scenario_runner import CONTROLLERS, run_experiment  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seeds", type=int, default=3, help="number of seeds (1..N)")
    parser.add_argument("--scenarios", nargs="*", default=None)
    parser.add_argument("--controllers", nargs="*", default=None,
                        help="default: all (on a network: all except the single-intersection RL policies)")
    parser.add_argument("--duration", type=float, default=None)
    parser.add_argument("--network", default="single", help="single or a network in configs/networks/")
    args = parser.parse_args()

    cfg = load_config().with_network(args.network)
    setup_logging("WARNING")
    if args.network == "single":
        default_scenarios = list(load_scenarios()["scenarios"])
        args.controllers = args.controllers or list(CONTROLLERS)
    else:
        from src.simulation.network_demand import network_demand_config

        default_scenarios = list(network_demand_config(cfg.net).get("scenarios", {}))
        args.controllers = args.controllers or [c for c in CONTROLLERS if not c.startswith("rl")]
    scenarios = args.scenarios or default_scenarios
    records = []
    total = len(scenarios) * len(args.controllers) * args.seeds
    i = 0
    for scenario in scenarios:
        for seed in range(1, args.seeds + 1):
            for controller in args.controllers:
                i += 1
                result = run_experiment(controller, scenario, seed=seed, duration=args.duration, cfg=cfg)
                print(f"[{i}/{total}] {scenario:<19} seed={seed} {controller:<17} "
                      f"wait={result.metrics['avg_waiting_time']:.2f}s queue={result.metrics['avg_queue_length']:.2f} "
                      f"-> {result.experiment_id}", flush=True)
                records.append({"experiment_id": result.experiment_id, "controller": controller,
                                "scenario": scenario, "seed": seed, "metrics": result.metrics})

    suffix = "" if args.network == "single" else f"-{args.network}"
    out = cfg.paths.experiments_dir / "comparison" / f"{datetime.now():%Y%m%d-%H%M%S}{suffix}"
    out.mkdir(parents=True, exist_ok=True)
    runs = results_frame(records)
    summary = summary_table(runs)
    runs.to_csv(out / "runs.csv", index=False)
    summary.to_csv(out / "summary.csv", index=False)

    md = [f"# Controller comparison ({datetime.now():%Y-%m-%d})", "",
          f"SYNTHETIC / SIMULATED data (SUMO), network {args.network}. Mean over seeds "
          + ", ".join(str(s) for s in range(1, args.seeds + 1)) + ".", "",
          to_markdown(summary)]
    baselines = [b for b in ("fixed", "fixed_tuned") if b in args.controllers]
    candidates = [c for c in args.controllers if c not in ("fixed", "fixed_tuned")]
    for baseline in baselines:
        for candidate in candidates:
            md += [f"### {candidate} vs {baseline} (% change, negative = lower)", "",
                   "| Scenario | Avg wait | Avg queue | Travel time |", "|---|---:|---:|---:|"]
            changes = {m: relative_change(summary, baseline, candidate, m)
                       for m in ("avg_waiting_time", "avg_queue_length", "avg_travel_time")}
            for scenario in scenarios:
                md.append(f"| {scenario} | " + " | ".join(f"{changes[m][scenario]:+.1f}%" for m in changes) + " |")
            md.append("")
    (out / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"\nResults written to {out}")


if __name__ == "__main__":
    main()
