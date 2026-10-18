"""The I4 tuning runner (scripts/run_tuning.py). Nothing is simulated or trained."""

import importlib.util
import json
import re
import subprocess
import sys
from datetime import date

import pandas as pd
import pytest

from src.config import PROJECT_ROOT

SPEC = importlib.util.spec_from_file_location("run_tuning", PROJECT_ROOT / "scripts" / "run_tuning.py")
rt = importlib.util.module_from_spec(SPEC)
sys.modules["run_tuning"] = rt
SPEC.loader.exec_module(rt)
rc = rt.rc


def test_the_plan_only_uses_training_and_validation_days():
    assert rt.TRAIN_DAYS[0] == "2026-03-02" and rt.TRAIN_DAYS[-1] == "2026-03-22" and len(rt.TRAIN_DAYS) == 21
    assert rt.VAL_DAYS == [f"2026-03-{d}" for d in range(23, 30)]
    test_week = {f"2026-03-{d}" for d in range(30, 32)} | {f"2026-04-0{d}" for d in range(1, 6)}
    confirmation = {d for s in rc.CONTROL_SETS for d in s.days} | {rc.PILOT_DAY, rc.CHECK_DAY}
    assert not set(rt.VAL_DAYS) & (test_week | confirmation | set(rt.TRAIN_DAYS))
    assert (rt.DEMAND_SEED, rt.HISTORY_SEED, rt.SWEEP_SEED) == (2026, 7, 101)   # as the original tuning
    assert date.fromisoformat(rt.HISTORY_START).weekday() == 0 and rt.HISTORY_WEEKS == 5


def test_variants_and_weights_exist_and_baseline_is_the_confirmed_controller():
    spec = importlib.util.spec_from_file_location("evaluate_days", PROJECT_ROOT / "scripts" / "evaluate_days.py")
    ed = importlib.util.module_from_spec(spec)
    sys.modules["evaluate_days"] = ed
    spec.loader.exec_module(ed)
    assert set(rt.VARIANTS) == set(ed.load_variants())
    assert 0.25 in rt.WEIGHTS and rt.BASELINE_CONFIG == "0.25@baseline"
    assert rt.config_of("predictive(w=0.5,h=5)@i2_cap_025") == "0.5@i2_cap_025"


def test_commands_use_only_options_the_scripts_have():
    commands = ([rt.history_command(n, 2) for n in rt.NETWORKS]
                + [rt.sweep_command("single", rt.VAL_DAYS[0], "m", 2),
                   rt.sweep_command("grid", rt.VAL_DAYS[0], "m", 2, [rt.BASELINE_CONFIG, "0.5@i2_cap"])])
    for cmd in commands + [rt.train_command(n) for n in rt.NETWORKS]:
        script = cmd[1:3] if cmd[1] == "-m" else cmd[1:2]
        used = {t for t in cmd if t.startswith("--")}
        help_text = subprocess.run([sys.executable, *script, "--help"], capture_output=True, text=True,
                                   cwd=PROJECT_ROOT).stdout
        assert used <= set(re.findall(r"--[a-z0-9-]+", help_text)), (script, used)
    assert "--fit-on" in rt.train_command("single") and rt.train_command("single")[-1] == "train"
    assert all("--split" in c and c[c.index("--split") + 1] == "val" for c in commands[2:])


@pytest.fixture
def store(tmp_path, monkeypatch):
    s = tmp_path / "store"
    rc.write_json(s / "setup.json", {"git_head": rc.git("rev-parse", "HEAD")})
    monkeypatch.setattr(rt, "EVAL_DIR", tmp_path / "day_evaluation")
    monkeypatch.setattr(rt, "MODELS_DIR", tmp_path / "models")
    monkeypatch.setattr(rt, "DATASETS", tmp_path / "datasets")
    monkeypatch.setattr(rc, "manifest", lambda *a, **k: {})
    return s


def fake_trainer(tmp_path, fitted_on="train", val=None):
    def run(cmd):
        network = cmd[cmd.index("--network") + 1]
        folder = tmp_path / "models" / f"{rt.FORECASTER[network]}_v9"
        folder.mkdir(parents=True)
        (folder / "model.joblib").write_bytes(b"weights " + network.encode())
        (folder / "metadata.json").write_text(json.dumps({
            "fitted_on": fitted_on, "network": network, "selected_by": "forced",
            "data_window": {"train": rt.TRAIN_DAYS, "val": val or rt.VAL_DAYS, "test": []}}), encoding="utf-8")
        return 0
    return run


def test_train_records_checks_and_restores_the_models(store, tmp_path):
    (tmp_path / "datasets").mkdir()
    for n in rt.NETWORKS:
        (tmp_path / "datasets" / rt.DATABASES[n]).write_bytes(b"db")
    rt.stage_train(store, fake_trainer(tmp_path))
    record = json.loads((store / "train" / "single.json").read_text(encoding="utf-8"))
    assert record["model_id"] == "random_forest_v9" and record["fitted_on"] == "train"
    assert (store / "models" / "lstm_v9" / "model.joblib").is_file()
    import shutil
    shutil.rmtree(tmp_path / "models")                                    # a fresh runtime
    assert rt.ensure_models(store, rt.NETWORKS) == {"single": "random_forest_v9", "grid": "lstm_v9"}
    (tmp_path / "models" / "lstm_v9" / "model.joblib").write_bytes(b"changed")
    with pytest.raises(SystemExit, match="sha256 differs"):
        rt.ensure_models(store, ["grid"])
    shutil.rmtree(tmp_path / "models")
    (tmp_path / "models" / "random_forest_v9").mkdir(parents=True)        # a tracked folder without weights
    (tmp_path / "models" / "random_forest_v9" / "report.md").write_text("tracked", encoding="utf-8")
    assert rt.ensure_models(store, ["single"]) == {"single": "random_forest_v9"}
    assert (tmp_path / "models" / "random_forest_v9" / "model.joblib").is_file()


@pytest.mark.parametrize("kwargs, message", [({"fitted_on": "train + validation"}, "not 'train'"),
                                             ({"val": ["2026-03-30"]}, "validation days differ")])
def test_a_forecaster_that_saw_the_validation_week_is_refused(store, tmp_path, kwargs, message):
    (tmp_path / "datasets").mkdir()
    (tmp_path / "datasets" / rt.DATABASES["single"]).write_bytes(b"db")
    with pytest.raises(SystemExit, match=message):
        rt.stage_train(store, fake_trainer(tmp_path, **kwargs))
    assert not (store / "train" / "single.json").exists()


def test_train_needs_the_history(store, tmp_path):
    with pytest.raises(SystemExit, match="run the history stage first"):
        rt.stage_train(store, fake_trainer(tmp_path))


def with_models(store, tmp_path):
    for network in rt.NETWORKS:
        folder = store / "models" / f"m_{network}"
        folder.mkdir(parents=True)
        (folder / "model.joblib").write_bytes(network.encode())
        rc.write_json(store / "train" / f"{network}.json",
                      {"model_id": f"m_{network}", "files": {"model.joblib": rc.sha256(folder / "model.joblib")}})


def fake_sweeper(tmp_path, values, fail_day=None):
    """values: controller -> (mean wait, worst-direction wait), written for every requested day."""
    calls = []

    def run(cmd):
        day = cmd[cmd.index("--days") + 1]
        calls.append(cmd)
        if day == fail_day:
            return 1
        folder = tmp_path / "day_evaluation" / f"{cmd[cmd.index('--network') + 1]}-{day}-{len(calls)}"
        folder.mkdir(parents=True)
        pd.DataFrame([{"day": day, "controller": c, "avg_waiting_time": w, "worst_direction_avg_wait": f}
                      for c, (w, f) in values.items()]).to_csv(folder / "runs.csv", index=False)   # labels hold commas
        (folder / "summary.md").write_text("", encoding="utf-8")
        (folder / "config.json").write_text("{}", encoding="utf-8")
        (folder / "runs").mkdir()                                       # per-run logs: not copied
        return 0
    return run, calls


CAP = "predictive(w=0.5,h=5)@i2_cap_025"
SINGLE = {"adaptive": (7.0, 9.0), "predictive(w=0.25,h=5)@baseline": (6.8, 9.6), CAP: (6.9, 9.1)}


def test_sweep_resumes_records_failures_and_copies_only_small_files(store, tmp_path):
    with_models(store, tmp_path)
    run, calls = fake_sweeper(tmp_path, SINGLE, fail_day=rt.VAL_DAYS[2])
    rt.stage_sweep(store, "single", 2, run)
    assert len(calls) == len(rt.VAL_DAYS) + 1                          # the failing day was tried twice
    day = store / "sweep-single" / rt.VAL_DAYS[0]
    assert sorted(p.name for p in (day / "eval").iterdir()) == sorted(rt.LIGHT_FILES)
    assert (store / "sweep-single" / rt.VAL_DAYS[2] / "FAILED.json").is_file()
    run_again, calls_again = fake_sweeper(tmp_path, SINGLE)
    rt.stage_sweep(store, "single", 2, run_again)
    assert calls_again == []                                            # finished and failed days are not re-run
    with pytest.raises(SystemExit, match="not complete"):
        rt.stage_select(store, "single")                                # a failed day blocks the selection


def test_select_then_grid_runs_baseline_and_winner_only(store, tmp_path):
    with_models(store, tmp_path)
    run, _ = fake_sweeper(tmp_path, SINGLE)
    rt.stage_sweep(store, "single", 2, run)
    result = rt.stage_select(store, "single")
    assert result["selected"] == CAP                                    # the baseline is not fair enough
    assert "**" + CAP + "**" in (store / "select-single.md").read_text(encoding="utf-8")
    grid_run, grid_calls = fake_sweeper(tmp_path, {"adaptive": (10.5, 11.8), CAP: (10.4, 11.9),
                                                    "predictive(w=0.25,h=5)@baseline": (10.5, 12.9)})
    rt.stage_sweep(store, "grid", 2, grid_run)
    cmd = grid_calls[0]
    assert cmd[cmd.index("--configs") + 1:cmd.index("--configs") + 3] == ["0.25@baseline", "0.5@i2_cap_025"]
    assert "--variants" not in cmd and cmd[cmd.index("--model") + 1] == "m_grid"
    assert rt.stage_select(store, "grid")["selected"] == CAP


def test_grid_stage_needs_a_stage_a_winner(store, tmp_path):
    with_models(store, tmp_path)
    with pytest.raises(SystemExit, match="select-single first"):
        rt.stage_sweep(store, "grid", 2, fake_sweeper(tmp_path, SINGLE)[0])
    rc.write_json(store / "select-single.json", {"selected": None})
    with pytest.raises(SystemExit, match="selected no configuration"):
        rt.stage_sweep(store, "grid", 2, fake_sweeper(tmp_path, SINGLE)[0])


def test_stages_refuse_another_commit(store):
    rc.write_json(store / "setup.json", {"git_head": "0" * 40})
    with pytest.raises(SystemExit, match="differs from the one recorded at setup"):
        rt.stage_train(store, lambda cmd: 0)


def test_notebook_only_calls_the_runner_stages():
    nb = json.loads((PROJECT_ROOT / "notebooks" / "tuning_colab.ipynb").read_text(encoding="utf-8"))
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert all(c["outputs"] == [] and c["execution_count"] is None for c in code_cells)
    code = "\n".join("".join(c["source"]) for c in code_cells)
    assert re.findall(r"run_tuning\.py ([\w-]+)", code) == ["plan", "setup", "history", "train", "sweep-single",
                                                            "select-single", "sweep-grid", "select-grid"]
    for forbidden in ("rm -rf", "git push", "git commit", "--force", "--split test"):
        assert forbidden not in code


def test_tuning_manifests_name_no_preregistration(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(rc, "manifest", lambda *a, **k: seen.append(k) or {})
    rt.manifest(tmp_path, "select-single", {"selected": "x"})
    assert seen == [{"prereg_commit": None}]                                    # the tuning was planned, not pre-registered
