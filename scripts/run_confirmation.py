"""Run the pre-registered confirmation (docs/preregistration.md) stage by stage, resumably.

Usage (on Google Colab, from notebooks/confirmation_colab.ipynb; `plan` also runs locally):
    python scripts/run_confirmation.py plan                          # print every command, run nothing
    python scripts/run_confirmation.py setup   --inputs <Drive inputs> --store <Drive results>
    python scripts/run_confirmation.py check   --store <Drive results>  # environment check (2026-04-02)
    python scripts/run_confirmation.py pilot   --store <Drive results>  # timing pilot (2026-05-04)
    python scripts/run_confirmation.py history --store <Drive results>  # fresh histories for A5
    python scripts/run_confirmation.py control --store <Drive results>  # A4 day runs (resumable)
    python scripts/run_confirmation.py analyse --store <Drive results>  # merge, paired stats, safety, A5

Every value of the plan (days, seeds, controllers, models, checksums) is fixed below and checked
against the pre-registration by tests/unit/test_run_confirmation.py. Rules this script enforces:
* setup copies the model files from the inputs and stops on any sha256 different from the
  pre-registration; the code must be a clean checkout containing the pre-registration commit;
* every stage writes a manifest (git HEAD, versions, CPU count, model checksums) to the store;
  control and analyse refuse a HEAD different from the one recorded at setup;
* control needs the environment check and the timing pilot to be done; it runs one day per call,
  copies each finished day to the store and never re-runs a finished day; a day that fails is re-run
  once, then recorded as FAILED (reported missing, never dropped silently);
* outputs are copied, never moved or overwritten.
All data is SYNTHETIC / SIMULATED.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Sequence

ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = ROOT / "experiments" / "day_evaluation"            # where scripts/evaluate_days.py writes
PREREG_COMMIT = "80a571bc9504ade9a897ef314bbc80a047d519a1"   # docs/preregistration.md frozen here
DEMAND_SEED, CONTROL_SEED, HISTORY_SEED = 2026, 202, 7
PREDICTIVE = "predictive(w=0.25,h=5)"
# Pre-registered model files (docs/preregistration.md section 3).
MODELS = {
    "random_forest_v3": {"model.joblib": "8bd74cd485fa44bbfab1b1102c02d4054cd4e91f2202ad04889b505e16f36cfb",
                         "fallback.joblib": "f77f886096b16f7e515aed25f943f696df93ba6441a6419509ac424b1d91bd7e"},
    "lstm_grid_v1": {"model.joblib": "9a316ff73c3c7b582802baa4c03e642d89361c4f1ceefbb1610ab4386dc8089b",
                     "fallback.joblib": "287e02bac261708ad49a0072779d3cdb3f5331ae29a884ef9301046ddfadfab7"},
    "random_forest_grid_v2": {"model.joblib": "fd68086bbc9cfac322b6978ffb268408b256120432b002aff26a1a552bc8634e",
                              "fallback.joblib": "287e02bac261708ad49a0072779d3cdb3f5331ae29a884ef9301046ddfadfab7"},
}


def days_from(first: str, n: int) -> list[str]:
    start = date.fromisoformat(first)
    return [(start + timedelta(days=i)).isoformat() for i in range(n)]


SINGLE_DAYS = days_from("2026-04-06", 28)
GRID_DAYS = days_from("2026-04-06", 14)
PILOT_DAY, CHECK_DAY = "2026-05-04", "2026-04-02"


@dataclass(frozen=True)
class ControlSet:
    name: str              # also experiments/confirmation/<name>/ (configs/analysis/confirmation.yaml)
    network: str
    days: tuple[str, ...]
    controllers: tuple[str, ...]
    model: str
    scale: float = 1.0

    @property
    def labels(self) -> list[str]:
        return [PREDICTIVE if c == "predictive" else c for c in self.controllers]


CONTROL_SETS = [
    ControlSet("single", "single", tuple(SINGLE_DAYS), ("fixed_tuned", "adaptive", "predictive"), "random_forest_v3"),
    ControlSet("single-scale-1.25", "single", tuple(GRID_DAYS), ("adaptive", "predictive"), "random_forest_v3", 1.25),
    ControlSet("single-scale-1.50", "single", tuple(GRID_DAYS), ("adaptive", "predictive"), "random_forest_v3", 1.5),
    ControlSet("grid", "grid", tuple(GRID_DAYS), ("fixed_tuned", "adaptive", "predictive"), "lstm_grid_v1"),
]
HISTORIES = {"single": ("traffic_confirm.db", SINGLE_DAYS), "grid": ("traffic_grid_confirm.db", GRID_DAYS)}
FORECASTS = {"single": ["random_forest_v3"], "grid": ["lstm_grid_v1", "random_forest_grid_v2"]}

Runner = Callable[[Sequence[str]], int]


def python() -> str:
    return sys.executable


def evaluate_command(network: str, day: str, controllers: Sequence[str], model: str, seed: int, workers: int,
                     scale: float = 1.0) -> list[str]:
    cmd = [python(), "scripts/evaluate_days.py", "--split", "test", "--network", network, "--days", day,
           "--controllers", *controllers, "--model", model, "--demand-seed", str(DEMAND_SEED),
           "--sumo-seed", str(seed), "--workers", str(workers)]
    return cmd + (["--demand-scale", f"{scale:g}"] if scale != 1.0 else [])


def control_jobs(workers: int) -> list[tuple[ControlSet, str, list[str]]]:
    return [(s, day, evaluate_command(s.network, day, s.controllers, s.model, CONTROL_SEED, workers, s.scale))
            for s in CONTROL_SETS for day in s.days]


def history_commands(work: Path, workers: int) -> list[list[str]]:
    out = []
    for network, (db, days) in HISTORIES.items():
        out.append([python(), "scripts/generate_history.py", "--network", network, "--start", days[0],
                    "--days", str(len(days)), "--demand-seed", str(DEMAND_SEED), "--sumo-seed", str(HISTORY_SEED),
                    "--workers", str(workers), "--database", f"sqlite:///{(work / db).as_posix()}"])
    return out


def forecast_commands(work: Path, out: Path) -> list[list[str]]:
    cmds = []
    for network, models in FORECASTS.items():
        db, days = HISTORIES[network]
        shas = [f"{m}={MODELS[m]['model.joblib']}" for m in models] + [f"{models[0]}/fallback="
                                                                       f"{MODELS[models[0]]['fallback.joblib']}"]
        cmds.append([python(), "scripts/evaluate_forecasters.py", "--network", network,
                     "--database", f"sqlite:///{(work / db).as_posix()}", "--models", *models,
                     "--expect-days", f"{days[0]}:{days[-1]}", "--expect-sha256", *shas,
                     "--out", str(out / f"forecast-{network}")])
    return cmds


def merge_command(s: ControlSet, sources: Sequence[Path]) -> list[str]:
    return [python(), "scripts/merge_day_runs.py", "--out", f"experiments/confirmation/{s.name}",
            "--expect-days", f"{s.days[0]}:{s.days[-1]}", "--expect-controllers", *s.labels, "--allow-missing",
            *[str(p) for p in sources]]


def analysis_commands(out: Path) -> list[list[str]]:
    return [[python(), "scripts/paired_stats.py", "--spec", "configs/analysis/confirmation.yaml",
             "--out", str(out / "paired")],
            [python(), "scripts/audit_safety.py", "--experiments", "experiments/confirmation", "--out",
             str(out / "safety")]]


# --- helpers -----------------------------------------------------------------------------------------

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def default_runner(cmd: Sequence[str]) -> int:
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(list(cmd), cwd=ROOT).returncode


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")


def manifest(store: Path, stage: str, extra: dict | None = None,
             prereg_commit: str | None = PREREG_COMMIT) -> dict:
    def version(module: str) -> str | None:
        try:
            return __import__(module).__version__
        except Exception:   # not installed in this environment
            return None

    sumo = subprocess.run([python(), "-c", "import subprocess; from src.simulation.sumo_client import find_binary; "
                           "print(subprocess.run([find_binary('sumo'), '--version'], capture_output=True, "
                           "text=True).stdout.splitlines()[0])"], cwd=ROOT, capture_output=True, text=True)
    data = {
        "stage": stage, "utc": now(), "git_head": git("rev-parse", "HEAD"), "prereg_commit": prereg_commit,
        "python": sys.version.split()[0], "platform": platform.platform(), "cpus": os.cpu_count(),
        "sumo": sumo.stdout.strip() or sumo.stderr.strip()[-200:],
        "versions": {m: version(m) for m in ("numpy", "pandas", "sklearn", "scipy", "torch", "libsumo")},
        "models": {m: {f: sha256(ROOT / "models" / "prediction" / m / f) for f in files
                       if (ROOT / "models" / "prediction" / m / f).is_file()} for m, files in MODELS.items()},
        "pip_freeze": subprocess.run([python(), "-m", "pip", "freeze"], capture_output=True, text=True).stdout.split("\n"),
        **(extra or {}),
    }
    write_json(store / "manifests" / f"{stage}-{data['utc']}.json", data)
    return data


def require_same_head(store: Path) -> None:
    setup = store / "setup.json"
    if not setup.is_file():
        raise SystemExit("Run the setup stage first")
    recorded = json.loads(setup.read_text(encoding="utf-8"))["git_head"]
    if git("rev-parse", "HEAD") != recorded:
        raise SystemExit(f"HEAD differs from the one recorded at setup ({recorded}); one campaign = one commit")


def require_models(models_dir: Path | None = None) -> None:
    """The pre-registered model files must be in place before any stage that runs them. A fresh runtime
    (e.g. after Colab's 12-hour limit) has none: without this check every remaining day would fail twice
    and be recorded as FAILED for good."""
    models_dir = models_dir or ROOT / "models" / "prediction"
    for model_id, files in MODELS.items():
        for name, digest in files.items():
            path = models_dir / model_id / name
            if not path.is_file() or sha256(path) != digest:
                raise SystemExit(f"{path} is missing or not the pre-registered file: run the setup stage again "
                                 "(a fresh runtime has no models)")


def new_folder(before: set[Path], parent: Path) -> Path:
    after = {p for p in parent.iterdir() if p.is_dir()} if parent.is_dir() else set()
    created = sorted(after - before)
    if len(created) != 1:
        raise RuntimeError(f"expected one new folder in {parent}, found {created}")
    return created[0]


def run_day(cmd: Sequence[str], store_day: Path, runner: Runner, attempts: int = 2) -> bool:
    """One evaluate_days call; the new output folder is copied to store_day/eval. Re-run once on failure."""
    parent = EVAL_DIR
    for attempt in range(1, attempts + 1):
        before = {p for p in parent.iterdir() if p.is_dir()} if parent.is_dir() else set()
        started = time.perf_counter()
        code = runner(cmd)
        seconds = round(time.perf_counter() - started, 1)
        if code == 0:
            folder = new_folder(before, parent)
            shutil.copytree(folder, store_day / "eval")
            write_json(store_day / "DONE.json", {"command": list(cmd), "folder": folder.name, "seconds": seconds,
                                                 "attempt": attempt, "utc": now()})
            return True
        print(f"attempt {attempt} failed with exit status {code}", flush=True)
    write_json(store_day / "FAILED.json", {"command": list(cmd), "attempts": attempts, "utc": now()})
    return False


# --- stages ------------------------------------------------------------------------------------------

def copy_models(source: Path, target: Path) -> None:
    """Copy the pre-registered model folders, refusing any file whose sha256 differs."""
    for model_id, files in MODELS.items():
        for name in ("metadata.json", *files):
            src = source / model_id / name
            if not src.is_file():
                raise SystemExit(f"Missing input {src}")
            if name in files and sha256(src) != files[name]:
                raise SystemExit(f"{src}: sha256 differs from the pre-registration; stopping")
        (target / model_id).mkdir(parents=True, exist_ok=True)
        for name in ("metadata.json", *files):
            shutil.copy2(source / model_id / name, target / model_id / name)


def stage_setup(inputs: Path, store: Path) -> None:
    if git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("The checkout has uncommitted changes to tracked files; run from a clean commit")
    if subprocess.run(["git", "merge-base", "--is-ancestor", PREREG_COMMIT, "HEAD"], cwd=ROOT).returncode != 0:
        raise SystemExit(f"HEAD does not contain the pre-registration commit {PREREG_COMMIT}")
    copy_models(inputs / "models", ROOT / "models" / "prediction")
    write_json(store / "setup.json", manifest(store, "setup"))
    print(f"setup done at {git('rev-parse', 'HEAD')}")


def stage_check(store: Path, workers: int, runner: Runner) -> None:
    """Environment check: re-run a test-week day and compare with the committed local / cloud results."""
    require_same_head(store)
    require_models()
    out = store / "check"
    jobs = {"grid": evaluate_command("grid", CHECK_DAY, ("adaptive", "predictive"), "lstm_grid_v1", 101, workers),
            "single": evaluate_command("single", CHECK_DAY, ("adaptive",), "random_forest_v3", 101, workers)}
    references = {"grid": ("experiments/day_evaluation/20261009-221003-grid-test/runs.csv",
                           {"adaptive": "adaptive", PREDICTIVE: f"{PREDICTIVE}[lstm_grid_v1]"}),
                  "single": ("experiments/day_evaluation/20261007-135433-test/runs.csv", {"adaptive": "adaptive"})}
    import pandas as pd

    report = {}
    for name, cmd in jobs.items():
        if not (out / name / "DONE.json").is_file() and not run_day(cmd, out / name, runner):
            raise SystemExit(f"environment check {name} failed")
        new = pd.read_csv(out / name / "eval" / "runs.csv")
        ref_file, labels = references[name]
        ref = pd.read_csv(ROOT / ref_file)
        rows = {}
        for label, ref_label in labels.items():
            a = new[(new["controller"] == label) & (new["day"] == CHECK_DAY)]["avg_waiting_time"]
            b = ref[(ref["controller"] == ref_label) & (ref["day"] == CHECK_DAY)]["avg_waiting_time"]
            rows[label] = {"colab": float(a.iloc[0]), "reference": float(b.iloc[0]), "reference_file": ref_file,
                           "difference_pct": (float(a.iloc[0]) / float(b.iloc[0]) - 1) * 100}
        report[name] = rows
    write_json(out / "DONE.json", {"comparison": report, "utc": now(),
                                   "note": "recorded only; never used to change the plan (preregistration §8)"})
    manifest(store, "check", {"comparison": report})
    print(json.dumps(report, indent=2))


def stage_pilot(store: Path, workers: int, runner: Runner) -> None:
    require_same_head(store)
    require_models()
    out = store / "pilot"
    for network, model in (("single", "random_forest_v3"), ("grid", "lstm_grid_v1")):
        if not (out / network / "DONE.json").is_file():
            cmd = evaluate_command(network, PILOT_DAY, ("fixed_tuned", "adaptive", "predictive"), model, CONTROL_SEED,
                                   workers)
            if not run_day(cmd, out / network, runner):
                raise SystemExit(f"timing pilot {network} failed")
    seconds = {n: json.loads((out / n / "DONE.json").read_text(encoding="utf-8"))["seconds"] for n in ("single", "grid")}
    write_json(out / "DONE.json", {"seconds_per_day": seconds, "workers": workers, "utc": now(),
                                   "note": "wall-clock only; the pilot day is never analysed"})
    manifest(store, "pilot", {"seconds_per_day": seconds})
    print(f"pilot: seconds per day {seconds}")


def stage_history(store: Path, workers: int, runner: Runner) -> None:
    require_same_head(store)
    work = ROOT / "datasets"
    for cmd in history_commands(work, workers):
        if runner(cmd) != 0:
            raise SystemExit("history generation failed (it skips finished days: re-run the stage to resume)")
    (store / "history").mkdir(parents=True, exist_ok=True)
    for db, _ in HISTORIES.values():
        shutil.copy2(work / db, store / "history" / db)
    manifest(store, "history", {"databases": {db: sha256(work / db) for db, _ in HISTORIES.values()}})


def stage_control(store: Path, workers: int, runner: Runner, sets: Sequence[str] | None = None) -> None:
    require_same_head(store)
    require_models()
    for needed in ("check", "pilot"):
        if not (store / needed / "DONE.json").is_file():
            raise SystemExit(f"The {needed} stage must be done before any analysed run (preregistration §8)")
    done = failed = skipped = 0
    for s, day, cmd in control_jobs(workers):
        if sets and s.name not in sets:
            continue
        store_day = store / "control" / s.name / day
        if (store_day / "DONE.json").is_file() or (store_day / "FAILED.json").is_file():
            skipped += 1        # finished (or failed twice) days are never re-run
            continue
        ok = run_day(cmd, store_day, runner)
        done, failed = done + ok, failed + (not ok)
        manifest(store, f"control-{s.name}-{day}")
    print(f"control: {done} days run, {failed} failed, {skipped} already finished")


def stage_analyse(store: Path, runner: Runner) -> None:
    require_same_head(store)
    require_models()
    out = store / "analysis" / now()
    results = {}
    for s in CONTROL_SETS:
        days = sorted((store / "control" / s.name).glob("*/DONE.json"))
        sources = [d.parent / "eval" for d in days]
        if not sources:
            raise SystemExit(f"no finished day for {s.name}")
        results[f"merge {s.name}"] = runner(merge_command(s, sources))
    for cmd in analysis_commands(out):
        results[" ".join(cmd[1:3])] = runner(cmd)
    (ROOT / "datasets").mkdir(parents=True, exist_ok=True)   # git-ignored: absent on a fresh runtime
    for db, _ in HISTORIES.values():   # A5 reads the fresh histories copied back from the store
        if not (ROOT / "datasets" / db).is_file():
            shutil.copy2(store / "history" / db, ROOT / "datasets" / db)
    for cmd in forecast_commands(ROOT / "datasets", out):
        results[" ".join(cmd[1:5])] = runner(cmd)
    for s in CONTROL_SETS:              # the merged tables (the signal logs are already in the store)
        merged = ROOT / "experiments" / "confirmation" / s.name
        (out / "confirmation" / s.name).mkdir(parents=True, exist_ok=True)
        for name in ("runs.csv", "manifest.json"):
            if (merged / name).is_file():
                shutil.copy2(merged / name, out / "confirmation" / s.name / name)
    manifest(store, "analyse", {"exit_status": results, "output": str(out)})
    print(json.dumps(results, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=["plan", "setup", "check", "pilot", "history", "control", "analyse"])
    parser.add_argument("--store", type=Path, help="results folder on Drive")
    parser.add_argument("--inputs", type=Path, help="inputs folder on Drive (setup)")
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    parser.add_argument("--sets", nargs="*", default=None, help="control: only these sets")
    args = parser.parse_args()
    runner = default_runner
    if args.stage == "plan":
        store = args.store or Path("<store>")
        for cmd in history_commands(ROOT / "datasets", args.workers):
            print(" ".join(cmd))
        for _, _, cmd in control_jobs(args.workers):
            print(" ".join(cmd))
        for s in CONTROL_SETS:
            print(" ".join(merge_command(s, [store / "control" / s.name / "<day>" / "eval"])))
        for cmd in analysis_commands(store / "analysis" / "<utc>") + forecast_commands(ROOT / "datasets",
                                                                                        store / "analysis" / "<utc>"):
            print(" ".join(cmd))
        print(f"{len(control_jobs(args.workers))} control day-runs; nothing was run")
        return
    if args.store is None:
        raise SystemExit("--store is required")
    if args.stage == "setup":
        if args.inputs is None:
            raise SystemExit("setup needs --inputs")
        stage_setup(args.inputs, args.store)
    elif args.stage == "check":
        stage_check(args.store, args.workers, runner)
    elif args.stage == "pilot":
        stage_pilot(args.store, args.workers, runner)
    elif args.stage == "history":
        stage_history(args.store, args.workers, runner)
    elif args.stage == "control":
        stage_control(args.store, args.workers, runner, args.sets)
    else:
        stage_analyse(args.store, runner)


if __name__ == "__main__":
    main()
