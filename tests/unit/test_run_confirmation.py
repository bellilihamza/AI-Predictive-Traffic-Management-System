"""The confirmation runner (scripts/run_confirmation.py) against the pre-registration. Nothing is simulated."""

import importlib.util
import json
import re
import subprocess
import sys

import pytest
import yaml

from src.config import PROJECT_ROOT

SPEC = importlib.util.spec_from_file_location("run_confirmation", PROJECT_ROOT / "scripts" / "run_confirmation.py")
rc = importlib.util.module_from_spec(SPEC)
sys.modules["run_confirmation"] = rc          # dataclasses look their module up here
SPEC.loader.exec_module(rc)
PREREG = (PROJECT_ROOT / "docs" / "preregistration.md").read_text(encoding="utf-8")


def test_the_plan_is_the_preregistered_one():
    assert rc.SINGLE_DAYS[0] == "2026-04-06" and rc.SINGLE_DAYS[-1] == "2026-05-03" and len(rc.SINGLE_DAYS) == 28
    assert rc.GRID_DAYS[-1] == "2026-04-19" and len(rc.GRID_DAYS) == 14
    analysed = {d for s in rc.CONTROL_SETS for d in s.days}
    assert rc.PILOT_DAY not in analysed and rc.CHECK_DAY not in analysed      # never analysed
    assert min(analysed) > "2026-04-05"                                       # after every history day
    assert (rc.DEMAND_SEED, rc.CONTROL_SEED, rc.HISTORY_SEED) == (2026, 202, 7)
    assert {(s.name, s.network, s.model, s.scale) for s in rc.CONTROL_SETS} == {
        ("single", "single", "random_forest_v3", 1.0), ("single-scale-1.25", "single", "random_forest_v3", 1.25),
        ("single-scale-1.50", "single", "random_forest_v3", 1.5), ("grid", "grid", "lstm_grid_v1", 1.0)}
    for files in rc.MODELS.values():                                          # checksums as pre-registered
        assert all(sha in PREREG for sha in files.values())
    spec = yaml.safe_load((PROJECT_ROOT / "configs" / "analysis" / "confirmation.yaml").read_text(encoding="utf-8"))
    planned = {c["runs"] for c in spec["comparisons"]}
    assert planned == {f"experiments/confirmation/{s.name}/runs.csv" for s in rc.CONTROL_SETS}
    labels = {c["candidate"].get("controller") for c in spec["comparisons"]} | {c["baseline"]["controller"]
                                                                                  for c in spec["comparisons"]}
    assert labels <= {label for s in rc.CONTROL_SETS for label in s.labels}


def test_prereg_commit_is_in_the_history():
    if subprocess.run(["git", "cat-file", "-e", rc.PREREG_COMMIT], cwd=PROJECT_ROOT).returncode != 0:
        pytest.skip("shallow clone without the pre-registration commit")
    assert subprocess.run(["git", "merge-base", "--is-ancestor", rc.PREREG_COMMIT, "HEAD"],
                          cwd=PROJECT_ROOT).returncode == 0


def test_commands_use_only_options_the_scripts_have():
    jobs = rc.control_jobs(2)
    assert len(jobs) == 28 + 14 + 14 + 14
    assert all(("--demand-scale" in cmd) == (s.scale != 1.0) for s, _, cmd in jobs)
    commands = ([cmd for _, _, cmd in jobs] + rc.history_commands(PROJECT_ROOT / "datasets", 2)
                + rc.forecast_commands(PROJECT_ROOT / "datasets", PROJECT_ROOT / "out")
                + [rc.merge_command(s, [PROJECT_ROOT]) for s in rc.CONTROL_SETS]
                + rc.analysis_commands(PROJECT_ROOT / "out"))
    options = {}
    for cmd in commands:
        options.setdefault(cmd[1], set()).update(t for t in cmd[2:] if t.startswith("--"))
    for script, used in options.items():
        help_text = subprocess.run([sys.executable, script, "--help"], capture_output=True, text=True,
                                   cwd=PROJECT_ROOT).stdout
        known = set(re.findall(r"--[a-z0-9-]+", help_text))
        assert used <= known, (script, used - known)


def prepared_store(tmp_path, monkeypatch, *, check=True, pilot=True):
    store = tmp_path / "store"
    rc.write_json(store / "setup.json", {"git_head": rc.git("rev-parse", "HEAD")})
    for stage, done in (("check", check), ("pilot", pilot)):
        if done:
            rc.write_json(store / stage / "DONE.json", {})
    monkeypatch.setattr(rc, "EVAL_DIR", tmp_path / "day_evaluation")
    monkeypatch.setattr(rc, "manifest", lambda *a, **k: {})            # no pip freeze per day in the test
    monkeypatch.setattr(rc, "require_models", lambda models_dir=None: None)   # CI has no model files
    return store


def fake_runner(tmp_path, fail_day=None):
    calls = []

    def run(cmd):
        day = cmd[cmd.index("--days") + 1]
        calls.append(day)
        if day == fail_day:
            return 1
        folder = tmp_path / "day_evaluation" / f"{len(calls):04d}-test"
        folder.mkdir(parents=True)
        (folder / "runs.csv").write_text("day,controller\n", encoding="utf-8")
        return 0
    return run, calls


def test_control_resumes_never_reruns_and_records_failures(tmp_path, monkeypatch):
    store = prepared_store(tmp_path, monkeypatch)
    run, calls = fake_runner(tmp_path, fail_day="2026-04-10")
    rc.stage_control(store, 2, run, sets=["grid"])
    assert len(calls) == 14 + 1                                          # the failing day was tried twice
    grid = store / "control" / "grid"
    assert len(list(grid.glob("*/DONE.json"))) == 13 and (grid / "2026-04-10" / "FAILED.json").is_file()
    assert (grid / "2026-04-06" / "eval" / "runs.csv").is_file()
    run_again, calls_again = fake_runner(tmp_path)
    rc.stage_control(store, 2, run_again, sets=["grid"])
    assert calls_again == []                                             # finished and failed days are not re-run


def test_control_needs_the_check_and_pilot_and_the_same_commit(tmp_path, monkeypatch):
    store = prepared_store(tmp_path, monkeypatch, pilot=False)
    with pytest.raises(SystemExit, match="pilot stage must be done"):
        rc.stage_control(store, 2, fake_runner(tmp_path)[0])
    rc.write_json(store / "setup.json", {"git_head": "0" * 40})
    with pytest.raises(SystemExit, match="differs from the one recorded at setup"):
        rc.stage_control(store, 2, fake_runner(tmp_path)[0])


def test_stages_stop_before_any_day_when_the_models_are_missing(tmp_path, monkeypatch):
    store = prepared_store(tmp_path, monkeypatch)

    def missing(models_dir=None):
        raise SystemExit("models missing: run the setup stage again")
    monkeypatch.setattr(rc, "require_models", missing)       # a fresh runtime: setup not re-run yet
    run, calls = fake_runner(tmp_path)
    for stage in (lambda: rc.stage_control(store, 2, run), lambda: rc.stage_pilot(store, 2, run),
                  lambda: rc.stage_check(store, 2, run), lambda: rc.stage_analyse(store, run)):
        with pytest.raises(SystemExit, match="run the setup stage again"):
            stage()
    assert calls == [] and not (store / "control").exists()          # no day run, none marked FAILED


def test_require_models_checks_presence_and_checksum(tmp_path, monkeypatch):
    models = tmp_path / "models"
    (models / "m").mkdir(parents=True)
    (models / "m" / "model.joblib").write_bytes(b"weights")
    monkeypatch.setattr(rc, "MODELS", {"m": {"model.joblib": rc.sha256(models / "m" / "model.joblib")}})
    rc.require_models(models)                                          # present and as registered
    (models / "m" / "model.joblib").write_bytes(b"other weights")
    with pytest.raises(SystemExit, match="not the pre-registered file"):
        rc.require_models(models)
    with pytest.raises(SystemExit, match="missing"):
        rc.require_models(tmp_path / "fresh_clone")


def test_analyse_on_a_fresh_runtime_creates_the_datasets_folder(tmp_path, monkeypatch):
    store = prepared_store(tmp_path, monkeypatch)
    for s in rc.CONTROL_SETS:
        rc.write_json(store / "control" / s.name / s.days[0] / "DONE.json", {})
    for db, _ in rc.HISTORIES.values():
        (store / "history").mkdir(exist_ok=True)
        (store / "history" / db).write_bytes(b"history " + db.encode())
    root = tmp_path / "fresh_clone"                                    # no datasets/: it is git-ignored
    root.mkdir()
    monkeypatch.setattr(rc, "ROOT", root)
    monkeypatch.setattr(rc, "require_same_head", lambda store: None)
    commands = []
    rc.stage_analyse(store, lambda cmd: commands.append(cmd) or 0)
    for db, _ in rc.HISTORIES.values():
        assert (root / "datasets" / db).read_bytes() == b"history " + db.encode()
    assert sum("scripts/evaluate_forecasters.py" in cmd for cmd in commands) == len(rc.FORECASTS)


def test_models_with_a_different_checksum_are_refused(tmp_path):
    source = tmp_path / "inputs"
    for model_id, files in rc.MODELS.items():
        (source / model_id).mkdir(parents=True)
        (source / model_id / "metadata.json").write_text(json.dumps({}), encoding="utf-8")
        for name in files:
            (source / model_id / name).write_bytes(b"not the pre-registered model")
    with pytest.raises(SystemExit, match="differs from the pre-registration"):
        rc.copy_models(source, tmp_path / "target")
    assert not (tmp_path / "target").exists()                            # nothing copied before the check


def test_notebook_only_calls_the_runner_stages():
    nb = json.loads((PROJECT_ROOT / "notebooks" / "confirmation_colab.ipynb").read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert all(c["outputs"] == [] and c["execution_count"] is None for c in code_cells)   # committed without outputs
    code = "\n".join("".join(c["source"]) for c in code_cells)
    assert re.findall(r"run_confirmation\.py (\w+)", code) == ["plan", "setup", "check", "pilot", "history",
                                                               "control", "analyse"]
    for forbidden in ("rm -rf", "git push", "git commit", "--force"):
        assert forbidden not in code
    text = "".join("".join(c["source"]) for c in nb["cells"])
    assert rc.PREREG_COMMIT[:7] in text and "repo.bundle" in text


def test_manifest_records_the_given_preregistration(tmp_path, monkeypatch):
    monkeypatch.setattr(rc.subprocess, "run", lambda args, **k: subprocess.CompletedProcess(args, 0, "x", ""))
    assert rc.manifest(tmp_path, "a")["prereg_commit"] == rc.PREREG_COMMIT          # confirmation 1 by default
    assert rc.manifest(tmp_path, "b", prereg_commit="c3e1976")["prereg_commit"] == "c3e1976"
    written = json.loads(next((tmp_path / "manifests").glob("b-*.json")).read_text(encoding="utf-8"))
    assert written["prereg_commit"] == "c3e1976"
