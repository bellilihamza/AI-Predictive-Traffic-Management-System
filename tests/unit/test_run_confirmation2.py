"""The second confirmation runner (scripts/run_confirmation2.py) against docs/preregistration2.md. Nothing is simulated."""

import importlib.util
import json
import re
import subprocess
import sys
from datetime import date, timedelta

import pandas as pd
import pytest
import yaml

from src.config import PROJECT_ROOT

SPEC = importlib.util.spec_from_file_location("run_confirmation2", PROJECT_ROOT / "scripts" / "run_confirmation2.py")
c2 = importlib.util.module_from_spec(SPEC)
sys.modules["run_confirmation2"] = c2
SPEC.loader.exec_module(c2)
rc = c2.rc
PREREG = (PROJECT_ROOT / "docs" / "preregistration2.md").read_text(encoding="utf-8")


def span(first: str, n: int) -> set[str]:
    d = date.fromisoformat(first)
    return {(d + timedelta(days=i)).isoformat() for i in range(n)}


def test_the_plan_is_the_preregistered_one():
    assert c2.SINGLE_DAYS[0] == "2026-05-11" and c2.SINGLE_DAYS[-1] == "2026-06-07" and len(c2.SINGLE_DAYS) == 28
    assert c2.STRESS_DAYS == c2.SINGLE_DAYS[:14] and c2.GRID_DAYS == c2.SINGLE_DAYS[:7]
    assert date.fromisoformat(c2.SINGLE_DAYS[0]).weekday() == 0
    assert (c2.DEMAND_SEED, c2.SEED) == (2026, 303) and c2.SEED not in (7, 101, rc.CONTROL_SEED)
    assert {(s.name, s.network, s.model, s.scale) for s in c2.SETS} == {
        ("single", "single", "random_forest_v3", 1.0), ("single-scale-1.50", "single", "random_forest_v3", 1.5),
        ("grid", "grid", "lstm_grid_v1", 1.0)}
    for s in c2.SETS:
        for name, digest in rc.MODELS[s.model].items():
            assert name != "model.joblib" or digest in PREREG                # checksums as pre-registered
    assert c2.LABELS == ("adaptive", "predictive(w=0.25,h=5)@baseline", "predictive(w=0.25,h=5)@i1_surge")


def test_the_new_days_were_never_used():
    used = ({d for s in rc.CONTROL_SETS for d in s.days} | {rc.PILOT_DAY, rc.CHECK_DAY}       # confirmation 1
            | span("2026-03-02", 35))                                     # history: train, validation, test weeks
    assert not set(c2.SINGLE_DAYS) & used
    assert c2.CHECK_DAY in {d for s in rc.CONTROL_SETS if s.name == "single" for d in s.days}   # a reference day


def test_the_configurations_are_the_tuning_winner_and_the_confirmed_controller():
    variants = yaml.safe_load((PROJECT_ROOT / "configs" / "controllers" / "predictive_variants.yaml")
                              .read_text(encoding="utf-8"))["variants"]
    assert variants["baseline"] == {} and variants["i1_surge"] == {"anticipation": "surge", "surge_window_s": 300}
    winner = json.loads((PROJECT_ROOT / "experiments" / "tuning" / "select-single.json").read_text(encoding="utf-8"))
    assert winner["selected"] == c2.SURGE                                # the I4 selection, not a later choice
    assert c2.CONFIGS == ("0.25@baseline", "0.25@i1_surge")


def test_the_analysis_spec_uses_only_planned_sets_and_labels():
    spec = yaml.safe_load((PROJECT_ROOT / c2.SPEC).read_text(encoding="utf-8"))
    assert {c["runs"] for c in spec["comparisons"]} == {f"experiments/confirmation2/{s.name}/runs.csv" for s in c2.SETS}
    labels = {c[side]["controller"] for c in spec["comparisons"] for side in ("baseline", "candidate")}
    assert labels <= set(c2.LABELS)
    by_id = {c["id"]: c for c in spec["comparisons"]}
    for comparison, metric in (c2.Q1, c2.Q2):
        assert by_id[comparison]["metrics"] == [metric]
        assert by_id[comparison]["candidate"]["controller"] == c2.SURGE and by_id[comparison]["baseline"] == {
            "controller": "adaptive"}


def test_prereg_commit_is_in_the_history():
    if subprocess.run(["git", "cat-file", "-e", c2.PREREG2_COMMIT], cwd=PROJECT_ROOT).returncode != 0:
        pytest.skip("shallow clone without the pre-registration commit")
    assert subprocess.run(["git", "merge-base", "--is-ancestor", c2.PREREG2_COMMIT, "HEAD"],
                          cwd=PROJECT_ROOT).returncode == 0
    files = subprocess.run(["git", "show", "--name-only", "--format=", c2.PREREG2_COMMIT], cwd=PROJECT_ROOT,
                           capture_output=True, text=True).stdout.split()
    assert "docs/preregistration2.md" in files and c2.SPEC in files       # the freeze commit holds the plan


def test_commands_use_only_options_the_scripts_have():
    jobs = c2.control_jobs(2)
    assert len(jobs) == 28 + 14 + 7
    assert all(("--demand-scale" in cmd) == (s.scale != 1.0) for s, _, cmd in jobs)
    commands = ([cmd for _, _, cmd in jobs] + [c2.check_command(2)] + [c2.merge_command(s, [PROJECT_ROOT]) for s in c2.SETS]
                + c2.analysis_commands(PROJECT_ROOT / "out"))
    options = {}
    for cmd in commands:
        options.setdefault(cmd[1], set()).update(t for t in cmd[2:] if t.startswith("--"))
    for script, used in options.items():
        help_text = subprocess.run([sys.executable, script, "--help"], capture_output=True, text=True,
                                   cwd=PROJECT_ROOT).stdout
        assert used <= set(re.findall(r"--[a-z0-9-]+", help_text)), (script, used)
    check = c2.check_command(2)
    assert check[check.index("--sumo-seed") + 1] == "202" and check[check.index("--configs") + 1:][0] == "0.25@baseline"


def test_check_report_compares_with_the_committed_confirmation_day():
    reference = pd.read_csv(PROJECT_ROOT / c2.CHECK_REFERENCE)
    ref = reference[reference["day"] == c2.CHECK_DAY].set_index("controller")["avg_waiting_time"]
    same = pd.DataFrame([{"day": c2.CHECK_DAY, "controller": "adaptive", "avg_waiting_time": ref["adaptive"]},
                         {"day": c2.CHECK_DAY, "controller": c2.BASELINE, "avg_waiting_time": ref[rc.PREDICTIVE]}])
    assert c2.check_report(same, reference)["passed"]
    drifted = same.assign(avg_waiting_time=same["avg_waiting_time"] * [1.0, 1.002])
    report = c2.check_report(drifted, reference)
    assert not report["passed"] and report["rows"][c2.BASELINE]["difference_pct"] == pytest.approx(0.2)


def paired_rows(q1_ci_high, q2_ci_high_pct, n=28):
    rows = []
    for (cid, metric), hi_pct in ((c2.Q1, q1_ci_high), (c2.Q2, q2_ci_high_pct)):
        rows.append({"comparison_id": cid, "group": None, "metric": metric, "n": n, "relative_pct": hi_pct - 1.5,
                     "ci_low_pct": hi_pct - 3.0, "ci_high_pct": hi_pct, "ci_high": hi_pct / 100,
                     "verdict": "superior" if hi_pct < 0 else "inconclusive"})
    rows.append({"comparison_id": c2.Q1[0], "group": "sunday", "metric": c2.Q1[1], "n": 4, "relative_pct": 9.0,
                 "ci_low_pct": 5.0, "ci_high_pct": 9.0, "ci_high": 0.09, "verdict": "inferior"})   # ignored
    return pd.DataFrame(rows)


@pytest.mark.parametrize("q1, q2, claim", [(-0.5, 1.9, True), (-0.5, 2.0, True), (0.3, -1.0, False),
                                           (-1.0, 2.1, False)])
def test_claim_needs_q1_and_q2(q1, q2, claim):
    v = c2.verdicts(paired_rows(q1, q2))
    assert v["claim"] is claim and v["Q1"]["passes"] is (q1 < 0) and v["Q2"]["passes"] is (q2 <= 2.0)
    text = c2.verdicts_markdown(v)
    assert ("improves on adaptive control" in text) is claim and "| Q1 |" in text and "| Q2 |" in text


def test_verdicts_need_exactly_one_row_per_rule():
    with pytest.raises(SystemExit, match="rows for"):
        c2.verdicts(paired_rows(-0.5, 1.0).iloc[1:])


@pytest.fixture
def store(tmp_path, monkeypatch):
    s = tmp_path / "store"
    rc.write_json(s / "setup.json", {"git_head": rc.git("rev-parse", "HEAD")})
    monkeypatch.setattr(rc, "EVAL_DIR", tmp_path / "day_evaluation")
    monkeypatch.setattr(rc, "manifest", lambda *a, **k: {})
    monkeypatch.setattr(rc, "require_models", lambda models_dir=None: None)   # CI has no model files
    return s


def fake_runner(tmp_path, fail_day=None):
    calls = []

    def run(cmd):
        day = cmd[cmd.index("--days") + 1]
        calls.append(day)
        if day == fail_day:
            return 1
        folder = tmp_path / "day_evaluation" / f"{len(calls):04d}"
        folder.mkdir(parents=True)
        (folder / "runs.csv").write_text("day,controller\n", encoding="utf-8")
        return 0
    return run, calls


def test_control_needs_a_passed_check(store, tmp_path):
    with pytest.raises(SystemExit, match="environment check must pass"):
        c2.stage_control(store, 2, fake_runner(tmp_path)[0])
    rc.write_json(store / "check" / "REPORT.json", {"passed": False})
    with pytest.raises(SystemExit, match="environment check must pass"):
        c2.stage_control(store, 2, fake_runner(tmp_path)[0])


def test_control_resumes_never_reruns_and_records_failures(store, tmp_path):
    rc.write_json(store / "check" / "REPORT.json", {"passed": True})
    run, calls = fake_runner(tmp_path, fail_day=c2.GRID_DAYS[3])
    c2.stage_control(store, 2, run, sets=["grid"])
    assert len(calls) == 7 + 1 and (store / "control" / "grid" / c2.GRID_DAYS[3] / "FAILED.json").is_file()
    run_again, calls_again = fake_runner(tmp_path)
    c2.stage_control(store, 2, run_again, sets=["grid"])
    assert calls_again == []


def test_analyse_writes_the_verdicts(store, tmp_path, monkeypatch):
    monkeypatch.setattr(c2, "ROOT", tmp_path / "clone")
    for s in c2.SETS:
        rc.write_json(store / "control" / s.name / s.days[0] / "DONE.json", {})

    def run(cmd):
        if "scripts/paired_stats.py" in cmd:
            out = c2.Path(cmd[cmd.index("--out") + 1])
            out.mkdir(parents=True)
            paired_rows(-0.4, 1.0).to_csv(out / "paired_stats.csv", index=False)
        return 0
    c2.stage_analyse(store, run)
    folder = next((store / "analysis").iterdir())
    assert json.loads((folder / "verdicts.json").read_text(encoding="utf-8"))["claim"] is True
    assert "Claim: the surge variant improves" in (folder / "verdicts.md").read_text(encoding="utf-8")


def test_notebook_only_calls_the_runner_stages():
    nb = json.loads((PROJECT_ROOT / "notebooks" / "confirmation2_colab.ipynb").read_text(encoding="utf-8"))
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert all(c["outputs"] == [] and c["execution_count"] is None for c in code_cells)
    code = "\n".join("".join(c["source"]) for c in code_cells)
    assert re.findall(r"run_confirmation2\.py (\w+)", code) == ["plan", "setup", "check", "control", "analyse"]
    for forbidden in ("rm -rf", "git push", "git commit", "--force"):
        assert forbidden not in code
    assert "update2.bundle" in code and "repo.bundle" in code


def test_manifests_name_the_second_preregistration(store, tmp_path, monkeypatch):
    commits = []
    monkeypatch.setattr(rc, "manifest", lambda *a, **k: commits.append(k.get("prereg_commit")) or {})
    rc.write_json(store / "check" / "REPORT.json", {"passed": True})
    c2.stage_control(store, 2, fake_runner(tmp_path)[0], sets=["grid"])
    assert commits == [c2.PREREG2_COMMIT] * len(c2.GRID_DAYS)                 # not confirmation 1's commit
