"""Tune the predictive controller variants (I1-I3) on the validation week, stage by stage, resumably (I4).

Usage (on Google Colab, from notebooks/tuning_colab.ipynb; `plan` also runs locally):
    python scripts/run_tuning.py plan                                 # print every command, run nothing
    python scripts/run_tuning.py setup         --store <Drive results>
    python scripts/run_tuning.py history       --store <Drive results>  # the original 5 weeks, same seeds
    python scripts/run_tuning.py train         --store <Drive results>  # forecasters fitted on the 3 training weeks
    python scripts/run_tuning.py sweep-single  --store <Drive results>  # stage A: every configuration, single
    python scripts/run_tuning.py select-single --store <Drive results>
    python scripts/run_tuning.py sweep-grid    --store <Drive results>  # stage B: the stage A winner on the grid
    python scripts/run_tuning.py select-grid   --store <Drive results>

The plan (docs/experiments.md section 7.1) is fixed below and checked by tests/unit/test_run_tuning.py:
* the history is the original one (2026-03-02, 5 weeks, demand seed 2026, SUMO seed 7), rebuilt;
* the forecasters are refitted on the 3 training weeks only (`--fit-on train`): their forecasts on the
  validation week are out of sample. The stage checks this from the saved metadata;
* only the validation week (2026-03-23 to 03-29, SUMO seed base 101) is simulated. The test week and the
  confirmation days are never used;
* the selection rule is src/evaluation/tuning.py (lowest mean wait among configurations whose
  worst-direction wait is at most 2 % above adaptive's);
* one day per evaluate_days call; each finished day is copied to the store (runs.csv, summary.md and
  config.json only: the per-run logs stay on the runtime) and never re-run; a failing day is re-run once,
  then recorded as FAILED;
* the trained models are copied to the store and restored, checksum-checked, after a runtime reset.
All data is SYNTHETIC / SIMULATED.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import run_confirmation as rc  # noqa: E402  helpers: git, write_json, sha256, now, python, manifest

import pandas as pd  # noqa: E402

from src.evaluation import tuning  # noqa: E402

ROOT = rc.ROOT
EVAL_DIR = ROOT / "experiments" / "day_evaluation"
MODELS_DIR = ROOT / "models" / "prediction"
DATASETS = ROOT / "datasets"

HISTORY_START, HISTORY_WEEKS = "2026-03-02", 5
TRAIN_DAYS = [(date(2026, 3, 2) + timedelta(days=i)).isoformat() for i in range(21)]
VAL_DAYS = [(date(2026, 3, 23) + timedelta(days=i)).isoformat() for i in range(7)]
DEMAND_SEED, HISTORY_SEED, SWEEP_SEED = 2026, 7, 101
NETWORKS = ("single", "grid")
DATABASES = {"single": "traffic_tuning.db", "grid": "traffic_grid_tuning.db"}
FORECASTER = {"single": "random_forest", "grid": "lstm"}    # the families used in the confirmation
WEIGHTS = (0.25, 0.5, 1.0)
VARIANTS = ("baseline", "i1_surge", "i1_surge_900", "i2_waiting_only", "i2_cap", "i2_cap_025", "i3_guard",
            "i3_guard_15")
BASELINE_CONFIG = "0.25@baseline"                           # the confirmed controller
LIGHT_FILES = ("runs.csv", "summary.md", "config.json")

Runner = rc.Runner


def manifest(store: Path, stage: str, extra: dict | None = None) -> dict:
    return rc.manifest(store, stage, extra, prereg_commit=None)    # the tuning was planned, not pre-registered


# --- commands ----------------------------------------------------------------------------------------

def database_url(network: str) -> str:
    return f"sqlite:///{(DATASETS / DATABASES[network]).as_posix()}"


def history_command(network: str, workers: int) -> list[str]:
    return [rc.python(), "scripts/generate_history.py", "--network", network, "--start", HISTORY_START,
            "--weeks", str(HISTORY_WEEKS), "--demand-seed", str(DEMAND_SEED), "--sumo-seed", str(HISTORY_SEED),
            "--workers", str(workers), "--database", database_url(network)]


def train_command(network: str) -> list[str]:
    return [rc.python(), "-m", "src.prediction.train", "--network", network, "--database", database_url(network),
            "--select", FORECASTER[network], "--fit-on", "train"]


def sweep_command(network: str, day: str, model: str, workers: int, configs: Sequence[str] | None = None) -> list[str]:
    cmd = [rc.python(), "scripts/evaluate_days.py", "--split", "val", "--network", network, "--days", day,
           "--controllers", "adaptive", "predictive", "--model", model, "--demand-seed", str(DEMAND_SEED),
           "--sumo-seed", str(SWEEP_SEED), "--workers", str(workers)]
    if configs:
        return cmd + ["--configs", *configs]
    return cmd + ["--weights", *(f"{w:g}" for w in WEIGHTS), "--variants", *VARIANTS]


def config_of(label: str) -> str:
    """'predictive(w=0.5,h=5)@i2_cap_025' -> '0.5@i2_cap_025' (the --configs form)."""
    return f"{tuning.weight_of(label):g}@{tuning.variant_of(label)}"


# --- helpers -----------------------------------------------------------------------------------------

def run_light_day(cmd: Sequence[str], store_day: Path, runner: Runner, attempts: int = 2) -> bool:
    """One evaluate_days call; copies its small result files to store_day/eval. Re-run once on failure."""
    for attempt in range(1, attempts + 1):
        before = {p for p in EVAL_DIR.iterdir() if p.is_dir()} if EVAL_DIR.is_dir() else set()
        started = time.perf_counter()
        code = runner(cmd)
        seconds = round(time.perf_counter() - started, 1)
        if code == 0:
            folder = rc.new_folder(before, EVAL_DIR)
            (store_day / "eval").mkdir(parents=True, exist_ok=True)
            for name in LIGHT_FILES:
                shutil.copy2(folder / name, store_day / "eval" / name)
            rc.write_json(store_day / "DONE.json", {"command": list(cmd), "folder": folder.name, "seconds": seconds,
                                                    "attempt": attempt, "utc": rc.now()})
            return True
        print(f"attempt {attempt} failed with exit status {code}", flush=True)
    rc.write_json(store_day / "FAILED.json", {"command": list(cmd), "attempts": attempts, "utc": rc.now()})
    return False


def trained(store: Path, network: str) -> dict:
    path = store / "train" / f"{network}.json"
    if not path.is_file():
        raise SystemExit(f"No trained {network} forecaster in the store: run the train stage first")
    return json.loads(path.read_text(encoding="utf-8"))


def ensure_models(store: Path, networks: Sequence[str]) -> dict[str, str]:
    """Restore the trained forecasters from the store when the runtime is fresh; check their sha256."""
    ids = {}
    for network in networks:
        record = trained(store, network)
        model_id, target = record["model_id"], MODELS_DIR / record["model_id"]
        target.mkdir(parents=True, exist_ok=True)       # git may track the folder with its metadata only
        for name in record["files"]:
            if not (target / name).is_file():
                shutil.copy2(store / "models" / model_id / name, target / name)
        for name, digest in record["files"].items():
            if rc.sha256(target / name) != digest:
                raise SystemExit(f"{target / name}: sha256 differs from the one recorded at training")
        ids[network] = model_id
    return ids


def check_model_metadata(meta: dict, network: str) -> None:
    window = meta.get("data_window") or {}
    problems = []
    if meta.get("fitted_on") != "train":
        problems.append(f"fitted_on is {meta.get('fitted_on')!r}, not 'train'")
    if window.get("train") != TRAIN_DAYS:
        problems.append("training days differ from 2026-03-02..03-22")
    if window.get("val") != VAL_DAYS:
        problems.append("validation days differ from 2026-03-23..03-29")
    if meta.get("network") != network:
        problems.append(f"network is {meta.get('network')!r}")
    if problems:
        raise SystemExit(f"The trained {network} forecaster is not the planned one: " + "; ".join(problems))


def sweep_days(store: Path, network: str) -> pd.DataFrame:
    """All validation days of a sweep, which must every one be finished."""
    folder = store / f"sweep-{network}"
    failed = [d for d in VAL_DAYS if (folder / d / "FAILED.json").is_file()]
    missing = [d for d in VAL_DAYS if not (folder / d / "DONE.json").is_file()]
    if failed or missing:
        raise SystemExit(f"sweep-{network} is not complete: failed {failed}, not finished {missing}")
    return pd.concat([pd.read_csv(folder / d / "eval" / "runs.csv") for d in VAL_DAYS], ignore_index=True)


# --- stages ------------------------------------------------------------------------------------------

def stage_setup(store: Path) -> None:
    if rc.git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("The checkout has uncommitted changes to tracked files; run from a clean commit")
    rc.write_json(store / "setup.json", manifest(store, "setup"))
    print(f"setup done at {rc.git('rev-parse', 'HEAD')}")


def stage_history(store: Path, workers: int, runner: Runner) -> None:
    rc.require_same_head(store)
    for network in NETWORKS:
        if (store / "train" / f"{network}.json").is_file():
            print(f"{network}: forecaster already trained, history not needed")
            continue
        if runner(history_command(network, workers)) != 0:
            raise SystemExit(f"history generation failed for {network} (finished days are kept: re-run to resume)")
    manifest(store, "history", {"databases": {n: (DATASETS / DATABASES[n]).stat().st_size
                                              for n in NETWORKS if (DATASETS / DATABASES[n]).is_file()}})


def stage_train(store: Path, runner: Runner) -> None:
    rc.require_same_head(store)
    for network in NETWORKS:
        if (store / "train" / f"{network}.json").is_file():
            print(f"{network}: already trained")
            continue
        if not (DATASETS / DATABASES[network]).is_file():
            raise SystemExit(f"No {network} history on this runtime: run the history stage first")
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        before = {p for p in MODELS_DIR.iterdir() if p.is_dir()}
        if runner(train_command(network)) != 0:
            raise SystemExit(f"training failed for {network}")
        folder = rc.new_folder(before, MODELS_DIR)
        meta = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
        check_model_metadata(meta, network)
        shutil.copytree(folder, store / "models" / folder.name)
        files = {p.name: rc.sha256(p) for p in sorted(folder.iterdir()) if p.is_file()}
        rc.write_json(store / "train" / f"{network}.json", {
            "model_id": folder.name, "files": files, "fitted_on": meta["fitted_on"],
            "data_window": meta["data_window"], "selected_by": meta.get("selected_by"), "utc": rc.now()})
    manifest(store, "train", {n: trained(store, n)["model_id"] for n in NETWORKS})


def stage_sweep(store: Path, network: str, workers: int, runner: Runner) -> None:
    rc.require_same_head(store)
    model = ensure_models(store, [network])[network]
    configs = None
    if network == "grid":
        result = json.loads(_selection_path(store, "single").read_text(encoding="utf-8")) \
            if _selection_path(store, "single").is_file() else None
        if result is None:
            raise SystemExit("Run select-single first: the grid stage checks the single-junction winner")
        if result["selected"] is None:
            raise SystemExit("Stage A selected no configuration: the original controller stays, no grid stage")
        configs = list(dict.fromkeys([BASELINE_CONFIG, config_of(result["selected"])]))
    done = failed = skipped = 0
    for day in VAL_DAYS:
        store_day = store / f"sweep-{network}" / day
        if (store_day / "DONE.json").is_file() or (store_day / "FAILED.json").is_file():
            skipped += 1
            continue
        ok = run_light_day(sweep_command(network, day, model, workers, configs), store_day, runner)
        done, failed = done + ok, failed + (not ok)
        manifest(store, f"sweep-{network}-{day}")
    print(f"sweep-{network}: {done} days run, {failed} failed, {skipped} already finished")


def _selection_path(store: Path, network: str) -> Path:
    return store / f"select-{network}.json"


def stage_select(store: Path, network: str) -> dict:
    rc.require_same_head(store)
    result = tuning.select(sweep_days(store, network))
    rc.write_json(_selection_path(store, network), result)
    text = tuning.to_markdown(result, f"I4 selection, {network} (validation week)")
    (store / f"select-{network}.md").write_text(text, encoding="utf-8")
    manifest(store, f"select-{network}", {"selected": result["selected"]})
    print(text)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=["plan", "setup", "history", "train", "sweep-single", "select-single",
                                          "sweep-grid", "select-grid"])
    parser.add_argument("--store", type=Path, help="results folder on Drive")
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    args = parser.parse_args()
    runner = rc.default_runner
    if args.stage == "plan":
        for network in NETWORKS:
            print(" ".join(history_command(network, args.workers)))
            print(" ".join(train_command(network)))
        for day in VAL_DAYS:
            print(" ".join(sweep_command("single", day, "<single model>", args.workers)))
        for day in VAL_DAYS:
            print(" ".join(sweep_command("grid", day, "<grid model>", args.workers, [BASELINE_CONFIG, "<winner>"])))
        print(f"{len(VAL_DAYS)} validation days x {1 + len(WEIGHTS) * len(VARIANTS)} single runs, then "
              f"{len(VAL_DAYS)} x 3 grid runs; nothing was run")
        return
    if args.store is None:
        raise SystemExit("--store is required")
    if args.stage == "setup":
        stage_setup(args.store)
    elif args.stage == "history":
        stage_history(args.store, args.workers, runner)
    elif args.stage == "train":
        stage_train(args.store, runner)
    elif args.stage.startswith("sweep-"):
        stage_sweep(args.store, args.stage.split("-", 1)[1], args.workers, runner)
    else:
        stage_select(args.store, args.stage.split("-", 1)[1])


if __name__ == "__main__":
    main()
