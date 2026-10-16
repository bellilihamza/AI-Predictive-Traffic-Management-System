"""Merging day-evaluation folders (scripts/merge_day_runs.py) and auditing a merged set."""

import json
import subprocess
import sys

import pandas as pd

from src.config import PROJECT_ROOT
from src.evaluation.safety_audit import SignalLimits, log_coverage, run_audit

SCRIPT = str(PROJECT_ROOT / "scripts" / "merge_day_runs.py")
CONFIG = {"split": "test", "network": "single", "demand_seed": 2026, "sumo_seed": 202, "demand_scale": 1.0,
          "model": "random_forest_v3", "models": ["random_forest_v3"], "weights": None, "horizons": None,
          "workers": 2}
LOG = ("sim_time,timestamp,intersection_id,phase,previous_phase,previous_duration,action,controller_type,reason\n"
       "10.0,t,C,NS_YELLOW,NS_GREEN,10.0,controller,adaptive,{}\n13.0,t,C,ALL_RED,NS_YELLOW,3.0,yellow_elapsed,adaptive,{}\n"
       "14.0,t,C,EW_GREEN,ALL_RED,1.0,all_red_elapsed,adaptive,{}\n")


def source(root, name, days, controllers=("adaptive", "predictive(w=0.25,h=5)"), **config):
    folder = root / name
    rows = [{"day": d, "day_type": "weekday", "controller": c, "seed": 1, "demand_scale": 1.0,
             "avg_waiting_time": 5.0 + i} for i, d in enumerate(days) for c in controllers]
    folder.mkdir(parents=True)
    pd.DataFrame(rows).to_csv(folder / "runs.csv", index=False)
    (folder / "config.json").write_text(json.dumps({**CONFIG, **config}), encoding="utf-8")
    for d in days:
        for c in controllers:
            log = folder / "runs" / d / c.split("(")[0] / f"EVAL-{d}" / "signal_actions.csv"
            log.parent.mkdir(parents=True, exist_ok=True)
            log.write_text(LOG, encoding="utf-8")
    return folder


def merge(*args):
    return subprocess.run([sys.executable, SCRIPT, *map(str, args)], capture_output=True, text=True, cwd=PROJECT_ROOT)


EXPECT = ["--expect-days", "2026-04-06:2026-04-07", "--expect-controllers", "adaptive", "predictive(w=0.25,h=5)"]


def test_merge_combines_days_copies_logs_and_keeps_the_sources(tmp_path):
    a = source(tmp_path, "a", ["2026-04-06"])
    b = source(tmp_path, "b", ["2026-04-07"])
    out = tmp_path / "confirmation" / "single"
    done = merge(a, b, "--out", out, *EXPECT)
    assert done.returncode == 0, done.stderr
    runs = pd.read_csv(out / "runs.csv")
    assert list(zip(runs["day"], runs["controller"])) == [
        ("2026-04-06", "adaptive"), ("2026-04-06", "predictive(w=0.25,h=5)"),
        ("2026-04-07", "adaptive"), ("2026-04-07", "predictive(w=0.25,h=5)")]
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["missing"] == [] and manifest["design"]["sumo_seed"] == 202 and len(manifest["sources"]) == 2
    assert (out / "runs" / "2026-04-07" / "adaptive" / "EVAL-2026-04-07" / "signal_actions.csv").is_file()
    assert (a / "runs.csv").is_file() and (b / "runs").is_dir()                     # sources untouched
    assert merge(a, b, "--out", out, *EXPECT).returncode != 0                         # never overwritten

    report = run_audit(tmp_path / "confirmation", [], SignalLimits())                 # the pre-registered audit
    assert [(c.runs, c.logs) for c in log_coverage(tmp_path / "confirmation")] == [(4, 4)]
    assert report.problems == 0 and set(report.groups) == {"runs of single/runs.csv"}


def test_missing_pairs_are_reported_and_need_allow_missing(tmp_path):
    a = source(tmp_path, "a", ["2026-04-06"])
    b = source(tmp_path, "b", ["2026-04-07"], controllers=("adaptive",))           # predictive failed that day
    done = merge(a, b, "--out", tmp_path / "out", *EXPECT)
    assert done.returncode == 1 and "MISSING 1" in done.stdout and not (tmp_path / "out").exists()
    done = merge(a, b, "--out", tmp_path / "out", *EXPECT, "--allow-missing")
    assert done.returncode == 0, done.stderr
    manifest = json.loads((tmp_path / "out" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["missing"] == [["2026-04-07", "predictive(w=0.25,h=5)"]]


def test_inconsistent_or_duplicated_sources_are_refused(tmp_path):
    a = source(tmp_path, "a", ["2026-04-06"])
    other_seed = source(tmp_path, "b", ["2026-04-07"], sumo_seed=101)
    done = merge(a, other_seed, "--out", tmp_path / "out")
    assert done.returncode != 0 and "different settings" in done.stderr and not (tmp_path / "out").exists()
    scaled = source(tmp_path, "c", ["2026-04-07"], demand_scale=1.25)
    assert "different settings" in merge(a, scaled, "--out", tmp_path / "out").stderr
    again = source(tmp_path, "d", ["2026-04-06"])
    assert "more than one source" in merge(a, again, "--out", tmp_path / "out").stderr
    stray = source(tmp_path, "e", ["2026-04-08"])
    assert "outside the expected design" in merge(a, stray, "--out", tmp_path / "out", *EXPECT).stderr
