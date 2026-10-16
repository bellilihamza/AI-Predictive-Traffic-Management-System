"""Safety audit of the recorded signal logs and of the signal programs (no simulation).

Usage:
    python scripts/audit_safety.py                 # whole audit -> experiments/analysis/<timestamp>-safety/
    python scripts/audit_safety.py --check         # audit only, write nothing; exit 1 on any problem

Replays every signal_actions.csv / shadow_actions.csv under experiments/ (phase legality, green /
yellow / all-red durations, longest red per phase group), lists documented runs that have no
per-run log, checks the signal states of both networks against their junction conflict matrices
and reports whether any result recorded teleports or collisions. Writes safety_audit.md,
signal_logs.csv and run.json. Method and limits: src/evaluation/safety_audit.py, docs/evidence.md.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import load_config  # noqa: E402
from src.evaluation.safety_audit import (  # noqa: E402
    LOG_CSV_COLUMNS, SignalLimits, log_records, report_markdown, run_audit,
)


def git_head() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def networks():
    single = load_config()
    grid = single.with_network("grid")
    sumo = ROOT / "sumo"
    return [("single", sumo / "networks" / "intersection.net.xml", single.net.intersections,
             [sumo / "traffic_lights" / "signal_program.add.xml"]),
            ("grid", sumo / "networks" / "grid.net.xml", grid.net.intersections,
             [sumo / "traffic_lights" / "grid_signal_program.add.xml"])]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--experiments", type=Path, default=ROOT / "experiments")
    parser.add_argument("--check", action="store_true", help="audit only; write nothing")
    parser.add_argument("--out", type=Path, default=None, help="output folder (default experiments/analysis/...)")
    args = parser.parse_args()

    limits = SignalLimits.from_mapping(dataclasses.asdict(load_config().signal))
    report = run_audit(args.experiments, networks(), limits)
    changes = sum(g.changes for g in report.groups.values())
    print(f"{len(report.logs)} signal logs, {changes} signal changes, {len(report.programs)} signal states checked; "
          f"{report.problems} problems")
    if args.check:
        raise SystemExit(1 if report.problems else 0)

    now = datetime.now(timezone.utc)
    out = args.out or ROOT / "experiments" / "analysis" / f"{now:%Y%m%d-%H%M%S}-safety"
    out.mkdir(parents=True, exist_ok=False)
    header = [f"Generated {now:%Y-%m-%d %H:%M} UTC from git `{git_head()}`. Read-only: no simulation was run.",
              "", "SUMO runs are SYNTHETIC / SIMULATED; video logs are the advisory shadow controller."]
    (out / "safety_audit.md").write_text(report_markdown(report, header, args.experiments), encoding="utf-8")
    with (out / "signal_logs.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(log_records(report, args.experiments))
    (out / "run.json").write_text(json.dumps({
        "generated_utc": now.isoformat(timespec="seconds"), "git_head": git_head(),
        "limits": dataclasses.asdict(limits), "logs": len(report.logs), "signal_changes": changes,
        "program_states_checked": len(report.programs), "problems": report.problems,
        "teleport_records": report.teleport_records,
    }, indent=2), encoding="utf-8")
    print(f"Outputs in {out}")
    raise SystemExit(1 if report.problems else 0)


if __name__ == "__main__":
    main()
