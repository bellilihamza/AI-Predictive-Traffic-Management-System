"""Merge day-evaluation folders (one or more days each) into one runs.csv for the analysis.

Usage:
    python scripts/merge_day_runs.py --out experiments/confirmation/single \
        --expect-days 2026-04-06:2026-05-03 --expect-controllers fixed_tuned adaptive "predictive(w=0.25,h=5)" \
        experiments/day_evaluation/<run 1> experiments/day_evaluation/<run 2> ...

Each source is a folder written by scripts/evaluate_days.py (runs.csv, config.json, runs/). The
merge (docs/preregistration.md section 8):
* refuses sources whose settings differ (network, demand seed, SUMO seed base, demand scale,
  prediction model, weights, horizons): one merged set = one design;
* refuses a (day, controller) pair that appears twice;
* reports pairs missing against --expect-days / --expect-controllers (exit status 1 unless
  --allow-missing; the pre-registration analyses the remaining pairs and reports the missing ones);
* copies, never moves, each source's runs/ folder (signal logs for scripts/audit_safety.py);
* writes <out>/runs.csv and <out>/manifest.json (sources with sha256, settings, missing pairs) and
  never overwrites an existing <out>.
All data is SYNTHETIC / SIMULATED.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# Settings that must agree between sources (config.json of scripts/evaluate_days.py).
DESIGN_KEYS = ["network", "demand_seed", "sumo_seed", "demand_scale", "model", "weights", "horizons", "models"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def day_range(spec: str) -> list[str]:
    """'2026-04-06:2026-05-03' (inclusive) or a comma list of ISO dates."""
    if ":" in spec:
        first, last = (date.fromisoformat(s) for s in spec.split(":"))
        if last < first:
            raise SystemExit(f"--expect-days {spec}: end before start")
        return [(first + timedelta(days=i)).isoformat() for i in range((last - first).days + 1)]
    return [date.fromisoformat(s).isoformat() for s in spec.split(",")]


def design(config: dict) -> dict:
    out = {k: config.get(k) for k in DESIGN_KEYS}
    out["demand_scale"] = float(config.get("demand_scale", 1.0))   # folders from before the option: nominal
    return out


def git_head() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sources", nargs="+", type=Path, help="folders written by scripts/evaluate_days.py")
    parser.add_argument("--out", type=Path, required=True, help="merged set, e.g. experiments/confirmation/single")
    parser.add_argument("--expect-days", default=None, help="FIRST:LAST or a comma list of ISO dates")
    parser.add_argument("--expect-controllers", nargs="*", default=None)
    parser.add_argument("--allow-missing", action="store_true", help="write the set even if pairs are missing")
    args = parser.parse_args()

    if args.out.exists() and any(args.out.iterdir()):
        raise SystemExit(f"{args.out} exists and is not empty; a merged set is never overwritten")

    frames, sources, designs = [], [], []
    for src in args.sources:
        runs_file, config_file = src / "runs.csv", src / "config.json"
        if not runs_file.is_file() or not config_file.is_file():
            raise SystemExit(f"{src}: not an evaluate_days.py folder (needs runs.csv and config.json)")
        config = json.loads(config_file.read_text(encoding="utf-8"))
        frame = pd.read_csv(runs_file, dtype={"day": str})
        if "demand_scale" not in frame.columns:
            frame.insert(frame.columns.get_loc("seed") + 1, "demand_scale", float(config.get("demand_scale", 1.0)))
        frames.append(frame)
        designs.append(design(config))
        sources.append({"folder": src.as_posix(), "runs_sha256": sha256(runs_file),
                        "config_sha256": sha256(config_file), "days": sorted(frame["day"].unique().tolist()),
                        "rows": len(frame)})
    if any(d != designs[0] for d in designs[1:]):
        lines = "\n".join(f"  {s['folder']}: {d}" for s, d in zip(sources, designs))
        raise SystemExit(f"Sources were run with different settings:\n{lines}")

    runs = pd.concat(frames, ignore_index=True)
    dup = runs[runs.duplicated(subset=["day", "controller"], keep=False)]
    if not dup.empty:
        pairs = sorted(set(zip(dup["day"], dup["controller"])))
        raise SystemExit(f"(day, controller) pairs in more than one source: {pairs}")
    runs = runs.sort_values(["day", "controller"]).reset_index(drop=True)

    present = set(zip(runs["day"], runs["controller"]))
    days = day_range(args.expect_days) if args.expect_days else sorted(runs["day"].unique())
    controllers = args.expect_controllers or sorted(runs["controller"].unique())
    missing = [(d, c) for d in days for c in controllers if (d, c) not in present]
    unexpected = sorted(p for p in present if p[0] not in days or p[1] not in controllers)
    if unexpected:
        raise SystemExit(f"pairs outside the expected design: {unexpected}")
    if missing:
        print(f"MISSING {len(missing)} (day, controller) pairs: {missing}")
        if not args.allow_missing:
            raise SystemExit(1)

    args.out.mkdir(parents=True, exist_ok=True)
    runs.to_csv(args.out / "runs.csv", index=False)
    copied = 0
    for src in args.sources:
        if (src / "runs").is_dir():
            shutil.copytree(src / "runs", args.out / "runs", dirs_exist_ok=True)
            copied += 1
    manifest = {
        "merged_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "git_head": git_head(),
        "design": designs[0], "expected_days": days, "expected_controllers": controllers,
        "rows": len(runs), "missing": [list(p) for p in missing], "sources": sources,
        "runs_folders_copied": copied, "runs_sha256": sha256(args.out / "runs.csv"),
        "data_label": "synthetic/simulated",
    }
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{len(runs)} runs from {len(sources)} sources, {len(missing)} missing; written to {args.out}")


if __name__ == "__main__":
    main()
