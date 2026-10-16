"""Paired statistics for controller comparisons (src/evaluation/paired.py, scripts/paired_stats.py)."""

import math
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

from src.config import PROJECT_ROOT
from src.evaluation.paired import (
    Settings, bootstrap_interval, check_documented, classify, compare, effect_size_dz, load_spec, pair_runs,
    run_comparison, run_spec, sign_test, t_interval, to_markdown, to_records, wilcoxon_test,
)

SPEC = PROJECT_ROOT / "configs" / "analysis" / "paired_comparisons.yaml"


def test_t_interval_by_hand():
    # mean 2.5, sd sqrt(5/3), se 0.6455, t(0.975, 3) = 3.1824 -> 2.5 +- 2.0543
    lo, hi = t_interval(np.array([1.0, 2.0, 3.0, 4.0]), 0.95)
    assert lo == pytest.approx(0.445745, abs=1e-5) and hi == pytest.approx(4.554255, abs=1e-5)
    assert all(math.isnan(x) for x in t_interval(np.array([1.0]), 0.95))


def test_bootstrap_resamples_whole_units_reproducibly():
    d = np.array([1.0, 2.0, 3.0, 4.0])
    first = bootstrap_interval(d, 0.95, 2000, seed=7)
    assert first == bootstrap_interval(d, 0.95, 2000, seed=7)              # fixed seed, same interval
    assert 1.0 <= first[0] < 2.5 < first[1] <= 4.0
    assert bootstrap_interval(np.array([2.0, 2.0, 2.0]), 0.95, 500, seed=1) == (2.0, 2.0)


def test_sign_and_wilcoxon_drop_zero_differences():
    assert sign_test(np.array([-1.0] * 7)) == pytest.approx(2 * 0.5 ** 7)    # 0.015625
    assert sign_test(np.array([0.0, 0.0, -1.0, 1.0])) == pytest.approx(1.0)   # 1 of 2 non-zero
    assert sign_test(np.zeros(4)) is None
    p, method = wilcoxon_test(-np.arange(1.0, 8.0))                            # all 7 negative, no ties
    assert method == "exact" and p == pytest.approx(2 / 2 ** 7)
    assert wilcoxon_test(np.array([-1.0, -1.0, -2.0, 3.0]))[1] == "asymptotic"  # tied magnitudes
    assert wilcoxon_test(np.zeros(3)) == (None, None)


def test_effect_size_dz():
    assert effect_size_dz(np.array([1.0, 2.0, 3.0, 4.0])) == pytest.approx(2.5 / math.sqrt(5 / 3))
    assert effect_size_dz(np.array([2.0, 2.0])) is None
    assert effect_size_dz(np.array([2.0])) is None


@pytest.mark.parametrize("mean, interval, verdict", [
    (-5.0, (-8.0, -3.0), "superior_practical"),       # lower, by at least the margin
    (-1.0, (-1.5, -0.5), "superior_within_margin"),   # lower, but the whole interval inside the margin
    (-1.0, (-3.0, -0.1), "superior"),                 # lower; whether by 2 % or more is not established
    (0.1, (-1.0, 1.5), "equivalent"),
    (-1.0, (-3.0, 1.0), "inconclusive"),
    (1.0, (0.1, 3.0), "inferior"),
    (1.0, (0.5, 1.5), "inferior_within_margin"),
    (5.0, (3.0, 8.0), "inferior_practical"),
])
def test_classify_lower_is_better(mean, interval, verdict):
    assert classify(mean, interval, margin_abs=2.0, lower_is_better=True) == verdict


def test_classify_mirrors_for_higher_is_better_and_handles_missing_margin():
    assert classify(5.0, (3.0, 8.0), 2.0, lower_is_better=False) == "superior_practical"
    assert classify(-1.0, (-1.5, -0.5), 2.0, lower_is_better=False) == "inferior_within_margin"
    assert classify(-5.0, (-8.0, -3.0), float("nan"), True) == "superior"   # baseline mean 0: no margin
    assert classify(-1.0, (-2.0, 1.0), float("nan"), True) == "inconclusive"
    assert classify(-1.0, (float("nan"), float("nan")), 2.0, True) == "insufficient"


def test_compare_paired_result():
    r = compare([10, 10, 10, 10], [9.0, 9.1, 8.9, 9.0], metric="wait", settings=Settings(resamples=500))
    assert r.n == 4 and r.mean_diff == pytest.approx(-1.0) and r.relative_pct == pytest.approx(-10.0)
    assert r.margin_abs == pytest.approx(0.2) and r.candidate_lower == 4 and r.candidate_higher == 0
    assert r.verdict == "superior_practical" and r.ci_beyond_margin
    same = compare([3.0, 4.0], [3.0, 4.0])
    assert same.verdict == same.bootstrap_verdict == "identical" and same.sign_p is None
    with pytest.raises(ValueError):
        compare([], [])
    with pytest.raises(ValueError):
        compare([1.0, 2.0], [1.0])
    with pytest.raises(ValueError):
        compare([1.0, float("nan")], [1.0, 2.0])


def runs_frame(rows):
    return pd.DataFrame(rows, columns=["day", "seed", "controller", "wait"]).astype(str)


def test_pair_runs_reports_unpaired_and_incomplete_units():
    base = runs_frame([("d1", 1, "a", 5.0), ("d2", 2, "a", 6.0), ("d3", 3, "a", 7.0)])
    cand = runs_frame([("d1", 1, "b", 4.0), ("d2", 2, "b", ""), ("d4", 4, "b", 1.0)])   # "" as on non-incident days
    pairs = pair_runs(base, cand, ["day"], "wait")
    assert pairs.keys == [("d1",)] and list(pairs.baseline) == [5.0] and list(pairs.candidate) == [4.0]
    assert pairs.incomplete == [("d2",)] and pairs.baseline_only == [("d3",)] and pairs.candidate_only == [("d4",)]
    assert pairs.seeds_match is True
    with pytest.raises(ValueError, match="several rows"):
        pair_runs(pd.concat([base, base]), cand, ["day"], "wait")
    other_seed = runs_frame([("d1", 9, "b", 4.0)])
    assert pair_runs(base, other_seed, ["day"], "wait").seeds_match is False


def test_check_documented_tolerance_follows_the_documented_decimals():
    r = compare([6.437] * 2, [6.299, 6.299], settings=Settings(resamples=100))
    checked, bad = check_documented(r, {"baseline": "6.44", "relative_pct": "-2.1", "lower": "2/2"})
    assert checked == 3 and bad == []
    _, bad = check_documented(r, {"relative_pct": "-2.2"})          # -2.14 is not -2.2 at one decimal
    assert [m.field for m in bad] == ["relative_pct"]
    _, bad = check_documented(r, {"lower": "1/2"})
    assert bad[0].computed == "2/2"
    with pytest.raises(ValueError, match="quoted"):
        check_documented(r, {"baseline": 6.44})
    with pytest.raises(ValueError, match="unknown"):
        check_documented(r, {"median": "1"})


def write_runs(path, rows):
    pd.DataFrame(rows, columns=["day", "seed", "controller", "wait"]).to_csv(path, index=False)
    return path


def test_expanded_comparison_keeps_each_sides_own_filter(tmp_path):
    write_runs(tmp_path / "runs.csv", [
        ("d1", 1, "fixed", 10.0), ("d2", 2, "fixed", 12.0),
        ("d1", 1, "adaptive", 6.0), ("d2", 2, "adaptive", 7.0),
        ("d1", 1, "predictive", 6.5), ("d2", 2, "predictive", 6.5)])
    comparison = {"id": "x", "runs": "runs.csv", "pair_by": ["day"], "expand": "controller",
                  "groups": ["adaptive", "predictive"], "baseline": {"controller": "fixed"}, "candidate": {},
                  "metrics": ["wait"],
                  "documented": {"adaptive": {"wait": {"baseline": "11.0", "candidate": "6.5"}}}}
    outcomes = run_comparison(comparison, tmp_path, Settings(resamples=200))
    assert [o.group for o in outcomes] == ["adaptive", "predictive"]
    assert [o.result.baseline_mean for o in outcomes] == [11.0, 11.0]     # baseline stays "fixed"
    assert [o.result.candidate_mean for o in outcomes] == [6.5, 6.5]
    assert outcomes[0].checked == 2 and outcomes[0].mismatches == []
    comparison["documented"] = {"adaptiv": {"wait": {"baseline": "11.0"}}}    # a typo must not skip the check
    with pytest.raises(ValueError, match="unknown groups"):
        run_comparison(comparison, tmp_path, Settings(resamples=200))


def test_pairs_with_different_seeds_are_refused(tmp_path):
    write_runs(tmp_path / "runs.csv", [("d1", 1, "a", 5.0), ("d1", 2, "b", 4.0), ("d2", 3, "a", 5.0),
                                       ("d2", 3, "b", 4.0)])
    comparison = {"id": "x", "runs": "runs.csv", "pair_by": ["day"], "baseline": {"controller": "a"},
                  "candidate": {"controller": "b"}, "metrics": ["wait"]}
    with pytest.raises(ValueError, match="different seeds"):
        run_comparison(comparison, tmp_path, Settings(resamples=100))


def test_documented_results_reproduce_and_key_verdicts():
    """The committed runs.csv files reproduce every value the docs report (docs/evidence.md)."""
    settings, outcomes = run_spec(load_spec(SPEC), PROJECT_ROOT)
    assert settings == Settings(confidence=0.95, margin=0.02, resamples=10000, seed=20261016)
    assert sum(o.checked for o in outcomes) >= 400
    assert [(o.comparison_id, o.group, m) for o in outcomes for m in o.mismatches] == []
    verdict = {(o.comparison_id, o.group, o.result.metric): o.result for o in outcomes if o.result}
    assert verdict[("single-test-adaptive-vs-fixed-tuned", None, "avg_waiting_time")].verdict == "superior_practical"
    single = verdict[("single-test-predictive-vs-adaptive", None, "avg_waiting_time")]
    assert single.verdict == "inconclusive" and single.relative_ci == pytest.approx((-4.86, 0.58), abs=0.01)
    assert verdict[("grid-test-lstm-vs-adaptive", None, "avg_waiting_time")].verdict == "inconclusive"
    marl = verdict[("grid-test-marl-vs-adaptive", None, "avg_waiting_time")]
    assert marl.verdict == "inconclusive" and marl.bootstrap_verdict.startswith("inferior")
    assert verdict[("single-val-weight-0-h5-vs-adaptive", None, "avg_waiting_time")].verdict == "identical"
    assert verdict[("single-repro-adaptive-two-cloud-runs", None, "avg_waiting_time")].verdict == "identical"
    drift = verdict[("grid-repro-adaptive-local-vs-cloud", None, "avg_waiting_time")]
    assert drift.mean_diff != 0 and drift.ties == 2                     # 5 of 7 days differ between machines


def test_report_and_records():
    settings, outcomes = run_spec(load_spec(SPEC), PROJECT_ROOT, only=["grid-test-lstm-vs-rf"])
    text = to_markdown(outcomes, settings, ["header line"])
    assert "header line" in text and "All 24 documented values checked were reproduced." in text
    assert "equivalent within ±2 %" in text and "superior, practically significant" in text
    records = to_records(outcomes)
    assert len(records) == 6 and {r["comparison_id"] for r in records} == {"grid-test-lstm-vs-rf"}
    with pytest.raises(ValueError, match="unknown comparison"):
        run_spec(load_spec(SPEC), PROJECT_ROOT, only=["nope"])


def test_preregistered_confirmation_analysis_is_fixed_and_executable(tmp_path):
    """configs/analysis/confirmation.yaml (docs/preregistration.md): the pre-specified settings and the two
    primary comparisons, and it runs on stand-in files with the columns evaluate_days.py writes."""
    spec = load_spec(PROJECT_ROOT / "configs" / "analysis" / "confirmation.yaml")
    assert spec["settings"] == {"confidence": 0.95, "margin": 0.02, "resamples": 10000, "seed": 20261016}
    primary = {c["id"]: c for c in spec["comparisons"] if c["id"].startswith("P")}
    assert set(primary) == {"P1-single-predictive-vs-adaptive", "P2-grid-predictive-vs-adaptive"}
    assert all(c["metrics"] == ["avg_waiting_time"] and c["baseline"] == {"controller": "adaptive"}
               for c in primary.values())
    runs = {c["runs"] for c in spec["comparisons"]}
    assert all(r.startswith("experiments/confirmation/") for r in runs)

    metrics = sorted({m for c in spec["comparisons"] for m in c["metrics"]})
    rng = np.random.default_rng(1)
    for r in runs:
        rows = [{"day": f"2026-04-{6 + i:02d}", "day_type": "weekday" if i < 3 else "friday", "seed": 202 + i,
                 "controller": ctrl, **{m: float(rng.uniform(1, 20)) for m in metrics}}
                for i in range(4) for ctrl in ("fixed_tuned", "adaptive", "predictive(w=0.25,h=5)")]
        (tmp_path / r).parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(tmp_path / r, index=False)
    _, outcomes = run_spec(spec, tmp_path)
    assert all(o.result is not None and o.result.n == (3 if o.group == "weekday" else 1 if o.group else 4)
               for o in outcomes)


def test_script_ad_hoc_comparison_writes_outputs(tmp_path):
    runs = write_runs(tmp_path / "runs.csv", [("d1", 1, "a", 5.0), ("d2", 2, "a", 6.0), ("d3", 3, "a", 7.0),
                                              ("d1", 1, "b", 4.0), ("d2", 2, "b", 5.5), ("d3", 3, "b", 6.0)])
    out = tmp_path / "out"
    done = subprocess.run([sys.executable, str(PROJECT_ROOT / "scripts" / "paired_stats.py"), "--runs", str(runs),
                           "--baseline", "a", "--candidate", "b", "--metric", "wait", "--out", str(out)],
                          capture_output=True, text=True, cwd=PROJECT_ROOT)
    assert done.returncode == 0, done.stderr
    assert {p.name for p in out.iterdir()} == {"paired_stats.md", "paired_stats.csv", "run.json"}
    assert "b vs a" in (out / "paired_stats.md").read_text(encoding="utf-8")
