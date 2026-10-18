"""Run the second pre-registered confirmation (docs/preregistration2.md) stage by stage, resumably.

Usage (on Google Colab, from notebooks/confirmation2_colab.ipynb; `plan` also runs locally):
    python scripts/run_confirmation2.py plan                            # print every command, run nothing
    python scripts/run_confirmation2.py setup   --inputs <Drive inputs> --store <Drive results>
    python scripts/run_confirmation2.py check   --store <Drive results>  # must reproduce confirmation 1
    python scripts/run_confirmation2.py control --store <Drive results>  # day runs (resumable)
    python scripts/run_confirmation2.py analyse --store <Drive results>  # merge, paired stats, safety, verdicts

Every value of the plan (days, seeds, controllers, models, rules) is fixed below and checked against
the pre-registration by tests/unit/test_run_confirmation2.py. Rules this script enforces:
* setup copies the forecasters of confirmation 1 from the inputs and stops on any sha256 different
  from the pre-registration; the code must be a clean checkout containing the pre-registration commit;
* every stage writes a manifest; later stages refuse a HEAD different from the one recorded at setup
  and need the checked models on the runtime;
* control needs a passed environment check: adaptive and 0.25@baseline must reproduce confirmation 1's
  committed day within 0.1 % mean wait;
* one day per call, copied to the store with its signal logs (for the safety audit), never re-run; a
  failing day is re-run once, then recorded as FAILED;
* analyse applies the claim rule (Q1 and Q2 both pass) from paired_stats.csv and writes verdicts.md.
All data is SYNTHETIC / SIMULATED.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_confirmation as rc  # noqa: E402  helpers and the frozen forecaster checksums

import pandas as pd  # noqa: E402

ROOT = rc.ROOT
PREREG2_COMMIT = "c3e197631e171e9f7b08cbbe098fa8fd0c74689d"   # docs/preregistration2.md frozen here
SPEC = "configs/analysis/confirmation2.yaml"


def days(start: date, n: int) -> tuple[str, ...]:
    return tuple((start + timedelta(days=i)).isoformat() for i in range(n))


SINGLE_DAYS = days(date(2026, 5, 11), 28)
STRESS_DAYS = days(date(2026, 5, 11), 14)
GRID_DAYS = days(date(2026, 5, 11), 7)
DEMAND_SEED, SEED = 2026, 303
CONFIGS = ("0.25@baseline", "0.25@i1_surge")
BASELINE, SURGE = "predictive(w=0.25,h=5)@baseline", "predictive(w=0.25,h=5)@i1_surge"
LABELS = ("adaptive", BASELINE, SURGE)

# Environment check: confirmation 1's first single day must be reproduced (preregistration2 §6).
CHECK_DAY, CHECK_SEED, CHECK_TOLERANCE_PCT = "2026-04-06", 202, 0.1
CHECK_REFERENCE = "experiments/confirmation/single/runs.csv"
CHECK_PAIRS = {"adaptive": "adaptive", BASELINE: rc.PREDICTIVE}       # this run's label -> reference label


@dataclass(frozen=True)
class Set:
    name: str              # also experiments/confirmation2/<name>/ (configs/analysis/confirmation2.yaml)
    network: str
    days: tuple[str, ...]
    model: str
    scale: float = 1.0


SETS = [Set("single", "single", SINGLE_DAYS, "random_forest_v3"),
        Set("single-scale-1.50", "single", STRESS_DAYS, "random_forest_v3", 1.5),
        Set("grid", "grid", GRID_DAYS, "lstm_grid_v1")]

# Claim rule (preregistration2 §4): both must pass.
Q1 = ("Q1-single-surge-vs-adaptive-wait", "avg_waiting_time")
Q2 = ("Q2-single-surge-vs-adaptive-worst-direction", "worst_direction_avg_wait")
Q2_MARGIN_PCT = 2.0

Runner = rc.Runner


# --- commands ----------------------------------------------------------------------------------------

def evaluate_command(network: str, day: str, model: str, seed: int, workers: int, scale: float = 1.0,
                     configs: Sequence[str] = CONFIGS) -> list[str]:
    cmd = [rc.python(), "scripts/evaluate_days.py", "--split", "test", "--network", network, "--days", day,
           "--controllers", "adaptive", "predictive", "--model", model, "--configs", *configs,
           "--demand-seed", str(DEMAND_SEED), "--sumo-seed", str(seed), "--workers", str(workers)]
    return cmd + (["--demand-scale", f"{scale:g}"] if scale != 1.0 else [])


def control_jobs(workers: int) -> list[tuple[Set, str, list[str]]]:
    return [(s, day, evaluate_command(s.network, day, s.model, SEED, workers, s.scale)) for s in SETS for day in s.days]


def check_command(workers: int) -> list[str]:
    return evaluate_command("single", CHECK_DAY, "random_forest_v3", CHECK_SEED, workers, configs=("0.25@baseline",))


def merge_command(s: Set, sources: Sequence[Path]) -> list[str]:
    return [rc.python(), "scripts/merge_day_runs.py", "--out", f"experiments/confirmation2/{s.name}",
            "--expect-days", f"{s.days[0]}:{s.days[-1]}", "--expect-controllers", *LABELS, "--allow-missing",
            *[str(p) for p in sources]]


def analysis_commands(out: Path) -> list[list[str]]:
    return [[rc.python(), "scripts/paired_stats.py", "--spec", SPEC, "--out", str(out / "paired")],
            [rc.python(), "scripts/audit_safety.py", "--experiments", "experiments/confirmation2",
             "--out", str(out / "safety")]]


# --- rules -------------------------------------------------------------------------------------------

def check_report(new: pd.DataFrame, reference: pd.DataFrame) -> dict:
    rows = {}
    for label, ref_label in CHECK_PAIRS.items():
        a = new[(new["controller"] == label) & (new["day"] == CHECK_DAY)]["avg_waiting_time"]
        b = reference[(reference["controller"] == ref_label) & (reference["day"] == CHECK_DAY)]["avg_waiting_time"]
        if len(a) != 1 or len(b) != 1:
            raise SystemExit(f"environment check: expected one {label} and one reference {ref_label} row")
        diff = (float(a.iloc[0]) / float(b.iloc[0]) - 1) * 100
        rows[label] = {"colab": float(a.iloc[0]), "reference": float(b.iloc[0]), "reference_label": ref_label,
                       "difference_pct": diff}
    return {"rows": rows, "passed": all(abs(r["difference_pct"]) <= CHECK_TOLERANCE_PCT for r in rows.values()),
            "tolerance_pct": CHECK_TOLERANCE_PCT, "reference_file": CHECK_REFERENCE}


def verdicts(paired: pd.DataFrame) -> dict:
    """Q1: the interval of surge - adaptive mean wait lies below 0. Q2: the upper end of the interval of the
    worst-direction difference is at most +2 %. The claim is made only if both pass."""
    def row(comparison: str, metric: str) -> pd.Series:
        r = paired[(paired["comparison_id"] == comparison) & (paired["metric"] == metric)
                   & (paired["group"].fillna("").astype(str) == "")]
        if len(r) != 1:
            raise SystemExit(f"paired_stats.csv has {len(r)} rows for {comparison} / {metric}")
        return r.iloc[0]

    q1, q2 = row(*Q1), row(*Q2)
    out = {}
    for name, r, passed in (("Q1", q1, float(q1["ci_high"]) < 0),
                            ("Q2", q2, float(q2["ci_high_pct"]) <= Q2_MARGIN_PCT)):
        out[name] = {"comparison": r["comparison_id"], "metric": r["metric"], "n": int(r["n"]),
                     "relative_pct": float(r["relative_pct"]), "ci_low_pct": float(r["ci_low_pct"]),
                     "ci_high_pct": float(r["ci_high_pct"]), "verdict": r["verdict"], "passes": bool(passed)}
    out["claim"] = out["Q1"]["passes"] and out["Q2"]["passes"]
    return out


def verdicts_markdown(v: dict) -> str:
    lines = ["# Second confirmation: pre-registered verdicts", "",
             "Rules (docs/preregistration2.md §4): Q1 passes if the 95 % interval of surge - adaptive mean wait lies "
             "below 0; Q2 passes if the upper end of the interval of the worst-direction difference is at most "
             f"+{Q2_MARGIN_PCT:g} %. The claim needs both. SYNTHETIC / SIMULATED.", "",
             "| Id | Metric | Days | Difference | 95 % interval | Verdict | Passes |", "|---|---|---:|---:|---|---|---|"]
    for name in ("Q1", "Q2"):
        r = v[name]
        lines.append(f"| {name} | {r['metric']} | {r['n']} | {r['relative_pct']:+.1f} % | {r['ci_low_pct']:+.1f} … "
                     f"{r['ci_high_pct']:+.1f} % | {r['verdict']} | {'yes' if r['passes'] else 'no'} |")
    lines += ["", "**Claim: " + ("the surge variant improves on adaptive control on the single intersection "
                                 "(Q1 and Q2 pass)." if v["claim"] else "not confirmed (Q1 and Q2 must both pass).")
              + "**"]
    return "\n".join(lines) + "\n"


# --- stages ------------------------------------------------------------------------------------------

def stage_setup(inputs: Path, store: Path) -> None:
    if rc.git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("The checkout has uncommitted changes to tracked files; run from a clean commit")
    if subprocess.run(["git", "merge-base", "--is-ancestor", PREREG2_COMMIT, "HEAD"], cwd=ROOT).returncode != 0:
        raise SystemExit(f"HEAD does not contain the pre-registration commit {PREREG2_COMMIT}")
    rc.copy_models(inputs / "models", ROOT / "models" / "prediction")
    rc.write_json(store / "setup.json", rc.manifest(store, "setup", prereg_commit=PREREG2_COMMIT))
    print(f"setup done at {rc.git('rev-parse', 'HEAD')}")


def stage_check(store: Path, workers: int, runner: Runner) -> None:
    rc.require_same_head(store)
    rc.require_models()
    out = store / "check"
    if not (out / "DONE.json").is_file() and not rc.run_day(check_command(workers), out, runner):
        raise SystemExit("environment check failed to run")
    report = check_report(pd.read_csv(out / "eval" / "runs.csv"), pd.read_csv(ROOT / CHECK_REFERENCE))
    rc.write_json(out / "REPORT.json", {**report, "utc": rc.now()})
    rc.manifest(store, "check", report, prereg_commit=PREREG2_COMMIT)
    print(json.dumps(report, indent=2))
    if not report["passed"]:
        raise SystemExit("environment check: confirmation 1 not reproduced; stop and record it under Deviations")


def stage_control(store: Path, workers: int, runner: Runner, sets: Sequence[str] | None = None) -> None:
    rc.require_same_head(store)
    rc.require_models()
    report = store / "check" / "REPORT.json"
    if not report.is_file() or not json.loads(report.read_text(encoding="utf-8"))["passed"]:
        raise SystemExit("The environment check must pass before any analysed run (preregistration2 §6)")
    done = failed = skipped = 0
    for s, day, cmd in control_jobs(workers):
        if sets and s.name not in sets:
            continue
        store_day = store / "control" / s.name / day
        if (store_day / "DONE.json").is_file() or (store_day / "FAILED.json").is_file():
            skipped += 1        # finished (or failed twice) days are never re-run
            continue
        ok = rc.run_day(cmd, store_day, runner)
        done, failed = done + ok, failed + (not ok)
        rc.manifest(store, f"control-{s.name}-{day}", prereg_commit=PREREG2_COMMIT)
    print(f"control: {done} days run, {failed} failed, {skipped} already finished")


def stage_analyse(store: Path, runner: Runner) -> None:
    rc.require_same_head(store)
    out = store / "analysis" / rc.now()
    results = {}
    for s in SETS:
        finished = sorted((store / "control" / s.name).glob("*/DONE.json"))
        if not finished:
            raise SystemExit(f"no finished day for {s.name}")
        results[f"merge {s.name}"] = runner(merge_command(s, [d.parent / "eval" for d in finished]))
    for cmd in analysis_commands(out):
        results[" ".join(cmd[1:3])] = runner(cmd)
    v = verdicts(pd.read_csv(out / "paired" / "paired_stats.csv"))
    rc.write_json(out / "verdicts.json", v)
    (out / "verdicts.md").write_text(verdicts_markdown(v), encoding="utf-8")
    for s in SETS:                      # the merged tables (the signal logs are already in the store)
        merged = ROOT / "experiments" / "confirmation2" / s.name
        (out / "confirmation2" / s.name).mkdir(parents=True, exist_ok=True)
        for name in ("runs.csv", "manifest.json"):
            if (merged / name).is_file():
                shutil.copy2(merged / name, out / "confirmation2" / s.name / name)
    rc.manifest(store, "analyse", {"exit_status": results, "output": str(out), "claim": v["claim"]},
                prereg_commit=PREREG2_COMMIT)
    print(json.dumps(results, indent=2))
    print(verdicts_markdown(v))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=["plan", "setup", "check", "control", "analyse"])
    parser.add_argument("--store", type=Path, help="results folder on Drive")
    parser.add_argument("--inputs", type=Path, help="inputs folder on Drive (setup)")
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    parser.add_argument("--sets", nargs="*", default=None, help="control: only these sets")
    args = parser.parse_args()
    runner = rc.default_runner
    if args.stage == "plan":
        store = args.store or Path("<store>")
        print(" ".join(check_command(args.workers)))
        for _, _, cmd in control_jobs(args.workers):
            print(" ".join(cmd))
        for s in SETS:
            print(" ".join(merge_command(s, [store / "control" / s.name / "<day>" / "eval"])))
        for cmd in analysis_commands(store / "analysis" / "<utc>"):
            print(" ".join(cmd))
        print(f"{len(control_jobs(args.workers))} day-runs of {len(LABELS)} controllers; nothing was run")
        return
    if args.store is None:
        raise SystemExit("--store is required")
    if args.stage == "setup":
        if args.inputs is None:
            raise SystemExit("setup needs --inputs")
        stage_setup(args.inputs, args.store)
    elif args.stage == "check":
        stage_check(args.store, args.workers, runner)
    elif args.stage == "control":
        stage_control(args.store, args.workers, runner, args.sets)
    else:
        stage_analyse(args.store, runner)


if __name__ == "__main__":
    main()
