"""Paired statistics for controller comparisons that are already run (no simulation).

Usage:
    # every comparison behind the documented results, with the reproduction check
    python scripts/paired_stats.py
    # some of them, or only the check (writes nothing)
    python scripts/paired_stats.py --only single-test-predictive-vs-adaptive grid-test-lstm-vs-adaptive
    python scripts/paired_stats.py --check
    # one ad-hoc comparison
    python scripts/paired_stats.py --runs experiments/day_evaluation/20261007-135433-test/runs.csv \
        --baseline adaptive --candidate "predictive(w=0.25,h=5)" --metric avg_waiting_time --pair-by day

Reads committed runs.csv files; the comparisons and the values the docs report are listed in
configs/analysis/paired_comparisons.yaml. Writes experiments/analysis/<timestamp>-paired/
(paired_stats.md, paired_stats.csv, run.json). Exits with status 1 if a documented value is not
reproduced. Method and verdicts: src/evaluation/paired.py, docs/evidence.md.
All data is SYNTHETIC / SIMULATED.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy
import pandas
import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.evaluation.paired import (  # noqa: E402
    CSV_COLUMNS, HIGHER_IS_BETTER, Settings, load_spec, run_comparison, run_spec, to_markdown, to_records,
)

DEFAULT_SPEC = ROOT / "configs" / "analysis" / "paired_comparisons.yaml"


def git_state() -> dict[str, object]:
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                                    capture_output=True, text=True, check=True).stdout.strip())
        return {"head": head, "tracked_changes": dirty}
    except (OSError, subprocess.CalledProcessError):
        return {"head": None, "tracked_changes": None}


def parse_where(items: list[str]) -> dict[str, str]:
    where = {}
    for item in items:
        if "=" not in item:
            raise SystemExit(f"--where expects column=value, got {item!r}")
        k, v = item.split("=", 1)
        where[k] = v
    return where


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--spec", type=Path, default=DEFAULT_SPEC)
    parser.add_argument("--only", nargs="*", default=None, help="comparison ids from the spec")
    parser.add_argument("--check", action="store_true", help="reproduction check only; write nothing")
    parser.add_argument("--out", type=Path, default=None, help="output folder (default experiments/analysis/...)")
    adhoc = parser.add_argument_group("ad-hoc comparison (instead of the spec)")
    adhoc.add_argument("--runs", type=Path)
    adhoc.add_argument("--baseline")
    adhoc.add_argument("--candidate")
    adhoc.add_argument("--metric", nargs="*", default=["avg_waiting_time"])
    adhoc.add_argument("--pair-by", nargs="*", default=["day"])
    adhoc.add_argument("--where", nargs="*", default=[], help="column=value filters for both sides")
    args = parser.parse_args()

    if args.runs:
        if not (args.baseline and args.candidate):
            raise SystemExit("--runs needs --baseline and --candidate")
        where = parse_where(args.where)
        comparison = {"id": "adhoc", "title": f"{args.candidate} vs {args.baseline}",
                      "runs": str(args.runs.resolve()), "pair_by": args.pair_by,
                      "baseline": {"controller": args.baseline, **where},
                      "candidate": {"controller": args.candidate, **where}, "metrics": args.metric}
        settings = Settings()
        outcomes = run_comparison(comparison, ROOT, settings)
        spec_note = "ad-hoc comparison"
    else:
        spec = load_spec(args.spec)
        settings, outcomes = run_spec(spec, ROOT, args.only)
        digest = hashlib.sha256(args.spec.read_bytes()).hexdigest()
        spec_note = f"spec `{args.spec.resolve().relative_to(ROOT).as_posix()}` (sha256 {digest[:12]}…)"

    mismatches = [(o, m) for o in outcomes for m in o.mismatches]
    checked = sum(o.checked for o in outcomes)
    print(f"{len(outcomes)} metric comparisons; {checked} documented values checked, {len(mismatches)} not reproduced")
    for o, m in mismatches:
        print(f"  NOT REPRODUCED {o.comparison_id} {o.group or ''} {o.result.metric if o.result else ''} "
              f"{m.field}: documented {m.documented}, computed {m.computed}")
    if args.check:
        raise SystemExit(1 if mismatches else 0)

    state = git_state()
    now = datetime.now(timezone.utc)
    out = args.out or ROOT / "experiments" / "analysis" / f"{now:%Y%m%d-%H%M%S}-paired"
    out.mkdir(parents=True, exist_ok=False)
    header = [f"Generated {now:%Y-%m-%d %H:%M} UTC from git `{state['head']}`"
              f"{' (with uncommitted changes to tracked files)' if state['tracked_changes'] else ''}; {spec_note}.",
              "", "All data is SYNTHETIC / SIMULATED (SUMO)."]
    (out / "paired_stats.md").write_text(to_markdown(outcomes, settings, header), encoding="utf-8")
    with (out / "paired_stats.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(to_records(outcomes))
    (out / "run.json").write_text(json.dumps({
        "generated_utc": now.isoformat(timespec="seconds"), "git": state, "spec": spec_note,
        "settings": dataclasses.asdict(settings), "higher_is_better": sorted(HIGHER_IS_BETTER),
        "documented_checked": checked, "documented_not_reproduced": len(mismatches),
        "versions": {"python": sys.version.split()[0], "numpy": numpy.__version__, "pandas": pandas.__version__,
                     "scipy": scipy.__version__},
    }, indent=2), encoding="utf-8")
    print(f"Outputs in {out}")
    raise SystemExit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
