"""Emergency priority experiments A-G (and the extra emergency scenarios), with paired baselines.

Usage:
    python scripts/evaluate_emergency.py                       # all experiments, predictive, seeds 1..5
    python scripts/evaluate_emergency.py --controllers predictive adaptive rl --seeds 5
    python scripts/evaluate_emergency.py --experiments B G --seeds 2

Every (experiment, controller, seed) is simulated twice with the same seed and demand:
priority OFF (the emergency vehicle drives through normal control; it is tracked but no
decision changes) and priority ON. Reported separately:

* emergency vehicles: travel time, delay (SUMO timeLoss), waiting time, stops, stops at
  signalised junctions, corridor success rate, ETA error;
* normal traffic (emergency vehicles excluded): whole-run average wait, queue, travel time,
  throughput, maximum wait, Jain fairness of per-approach waits, and the same in the
  "emergency window" (vehicles departing within 5 minutes of the first emergency departure);
* recovery: priority windows, queue held red at release, time until that queue fell back.

Writes experiments/emergency/<timestamp>/ (runs.csv, summary.md, config.json; per-run folders
git-ignored). All data is SYNTHETIC / SIMULATED.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import load_config, load_emergency_scenarios  # noqa: E402
from src.logging_config import setup_logging  # noqa: E402

# Experiment letter -> (scenario, description). A has no emergency vehicle: identity check.
EXPERIMENTS = {
    "A": ("normal", "Normal traffic, no emergency vehicle (behaviour must be unchanged)"),
    "B": ("ambulance_single", "One ambulance, normal traffic"),
    "C": ("firetruck_single", "Fire truck during the morning peak"),
    "D": ("police_single", "Police vehicle during congestion (evening peak)"),
    "E": ("emergency_severe_congestion", "Ambulance in severe congestion"),
    "F": ("multiple_emergency", "Two emergency vehicles, conflicting directions"),
    "G": ("emergency_multi_intersection", "Ambulance across the 2x2 grid (A -> B -> D)"),
    "H": ("emergency_during_peak", "Ambulance from the light approach during the morning peak"),
    "I": ("emergency_during_congestion", "Ambulance north -> south during the evening peak"),
    "J": ("multiple_emergency_grid", "Ambulance and police meeting at B and D on the grid"),
}
WINDOW_S = 300.0
NORMAL = ["avg_waiting_time", "avg_queue_length", "avg_travel_time", "throughput_per_hour", "max_waiting_time",
          "fairness_jain_wait", "worst_direction_avg_wait"]
EV = ["ev_avg_travel_time", "ev_avg_delay", "ev_avg_waiting_time", "ev_total_stops", "ev_junction_stops",
      "ev_corridor_success_rate", "ev_eta_abs_error"]
RECOVERY = ["priority_windows", "priority_seconds", "held_queue_at_release_max", "queue_recovery_s_avg",
            "queue_recovery_s_max", "windows_not_recovered"]
WINDOW = ["win_avg_waiting_time", "win_avg_queue", "win_max_queue"]


def run_job(letter: str, controller: str, seed: int, priority: bool, out_root: str, duration: float) -> dict:
    from src.evaluation.metrics import parse_tripinfo, window_metrics
    from src.simulation.scenario_runner import run_experiment

    setup_logging("WARNING")
    scenario = EXPERIMENTS[letter][0]
    em = load_emergency_scenarios().get(scenario)
    network = em["network"] if em else "single"
    cfg = load_config().with_network(network)
    r = run_experiment(controller, scenario, seed=seed, duration=duration, cfg=cfg, emergency=priority,
                       output_root=Path(out_root) / "runs" / letter, write_timeseries=False,
                       experiment_id=f"EM-{letter}-{controller}-{'on' if priority else 'off'}-s{seed}")
    row = {"experiment": letter, "scenario": scenario, "network": network, "controller": controller, "seed": seed,
           "priority": priority, "prediction_model": r.run_config.get("prediction_model")}
    row.update({k: r.metrics.get(k) for k in NORMAL + EV + RECOVERY})
    # Normal traffic around the emergency: vehicles departing in [first EV departure, + 5 min).
    start = min((float(v["depart"]) for v in em["vehicles"]), default=None) if em else 600.0
    ev_ids = {v["id"] for v in (r.emergency or {}).get("vehicles", [])}
    trips = [t for t in parse_tripinfo(r.output_dir / "tripinfo.xml") if t.vehicle_id not in ev_ids]
    epoch = datetime.fromisoformat(r.run_config["start_time"]).replace(tzinfo=None)
    rows = [{**m, "sim_minute": int((m["timestamp"] - epoch).total_seconds() // 60)} for m in r.minute_rows]
    win = window_metrics(trips, rows, start, start + WINDOW_S)
    row.update({"win_avg_waiting_time": win["avg_waiting_time"], "win_avg_queue": win["avg_queue"],
                "win_max_queue": win["max_queue"]})
    (r.output_dir / "tripinfo.xml").unlink(missing_ok=True)
    return row


def summarise(runs: pd.DataFrame) -> str:
    lines = []
    for letter, part in runs.groupby("experiment", sort=True):
        scenario = part["scenario"].iloc[0]
        lines += [f"## {letter}. {EXPERIMENTS[letter][1]} (`{scenario}`, {part['network'].iloc[0]})", ""]
        for controller, cpart in part.groupby("controller", sort=False):
            off = cpart[~cpart["priority"]].set_index("seed").sort_index()
            on = cpart[cpart["priority"]].set_index("seed").sort_index()
            seeds = sorted(set(off.index) & set(on.index))
            lines += [f"**{controller}** — mean over seeds {', '.join(map(str, seeds))} "
                      f"(paired: same seed and demand in both arms)", "",
                      "| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |",
                      "|---|---:|---:|---:|---:|"]
            groups = [("Emergency vehicle", EV), ("Normal traffic, whole run", NORMAL),
                      (f"Normal traffic, {int(WINDOW_S / 60)} min after the emergency departure", WINDOW),
                      ("Recovery", RECOVERY)]
            for title, cols in groups:
                lines.append(f"| *{title}* | | | | |")
                for c in cols:
                    a, b = off.loc[seeds, c].astype(float), on.loc[seeds, c].astype(float)
                    if a.isna().all() and b.isna().all():
                        continue
                    diff = (b - a).dropna()
                    higher_better = c in ("throughput_per_hour", "fairness_jain_wait", "ev_corridor_success_rate")
                    better = int((diff > 0).sum() if higher_better else (diff < 0).sum())
                    worse = int((diff < 0).sum() if higher_better else (diff > 0).sum())
                    fmt = lambda v: "–" if pd.isna(v) else f"{v:.2f}"  # noqa: E731
                    counts = "–" if cols is RECOVERY else f"{better} / {worse}"   # recovery rows are descriptive
                    lines.append(f"| {c} | {fmt(a.mean())} | {fmt(b.mean())} | "
                                 f"{fmt(diff.mean()) if len(diff) else '–'} | {counts} |")
            lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--experiments", nargs="*", default=list(EXPERIMENTS))
    parser.add_argument("--controllers", nargs="*", default=["predictive"])
    parser.add_argument("--seeds", type=int, default=5)
    parser.add_argument("--duration", type=float, default=1800.0, help="demand period simulated (s)")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    cfg = load_config()
    out = cfg.paths.experiments_dir / "emergency" / f"{datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for letter in args.experiments:
        scenario = EXPERIMENTS[letter][0]
        em = load_emergency_scenarios().get(scenario)
        for controller in args.controllers:
            if controller.startswith("rl") and em and em["network"] != "single":
                continue   # PPO policies are single-intersection
            jobs += [(letter, controller, seed, prio) for seed in range(1, args.seeds + 1) for prio in (False, True)]
    print(f"{len(jobs)} runs", flush=True)

    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_job, *j, str(out), args.duration) for j in jobs]
        for i, fut in enumerate(as_completed(futures), 1):
            row = fut.result()
            rows.append(row)
            print(f"[{i}/{len(jobs)}] {row['experiment']} {row['controller']:<11} s{row['seed']} "
                  f"{'ON ' if row['priority'] else 'OFF'} normal wait={row['avg_waiting_time']:.2f} "
                  f"ev travel={row['ev_avg_travel_time']} ev stops={row['ev_total_stops']}", flush=True)

    runs = pd.DataFrame(rows).sort_values(["experiment", "controller", "seed", "priority"])
    runs.to_csv(out / "runs.csv", index=False)
    scenarios = load_emergency_scenarios()
    config = {**vars(args), "duration_s": args.duration, "window_s": WINDOW_S, "emergency": dict(cfg.emergency.__dict__),
              "signal": dict(cfg.signal.__dict__),
              "experiments": {k: {"scenario": s, "description": d, "definition": scenarios.get(s)}
                              for k, (s, d) in EXPERIMENTS.items() if k in args.experiments},
              "prediction_models": sorted(set(runs["prediction_model"].dropna()))}
    (out / "config.json").write_text(json.dumps(config, indent=2, default=str), encoding="utf-8")
    header = ["# Emergency priority experiments", "",
              f"SYNTHETIC / SIMULATED. Seeds 1..{args.seeds}, {args.duration:.0f} s of demand per run, controllers "
              f"{', '.join(args.controllers)}. Parameters in config.json.", ""]
    (out / "summary.md").write_text("\n".join(header) + summarise(runs) + "\n", encoding="utf-8")
    print("\n".join(header) + summarise(runs))
    print(f"Results written to {out}")


if __name__ == "__main__":
    main()
