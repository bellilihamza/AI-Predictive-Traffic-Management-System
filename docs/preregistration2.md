# Pre-registration 2: the surge variant (I1) on fresh synthetic days

**Written 2026-10-18, before any run on the days below.** The commit that adds this file freezes the
plan: its hash goes into every run manifest. After that commit:
* the plan is never edited;
* any change is appended under "Deviations" at the end, with its date and reason, before the run it
  affects;
* every pre-registered result is reported, whatever it shows.

Everything here is **synthetic / simulated** (SUMO). It cannot show real-world performance.

## 1. Why

**Confirmation 1** (`docs/preregistration.md`, results in `docs/evidence.md` §8a):
* on the single intersection, the predictive controller (`0.25`, level anticipation) lowered the mean
  wait by 2.9 % against adaptive control;
* it lengthened the worst-served direction's wait by 6 % (single) and 9 % (grid).

**Tuning (I4)** (`docs/experiments.md` §7.1–7.2, validation week only, out-of-sample forecasters):
* the surge variant `0.25@i1_surge` (`anticipation: surge`, `surge_window_s: 300`) was selected for the
  single intersection: −2.1 % wait, −3.0 % worst direction against adaptive;
* the selection was the best of 24 settings on 7 days, so the estimate is optimistic. This plan tests the
  selected setting on days no model, tuning step or evaluation has seen.

## 2. Days, demand and seeds

| Set | Dates | Days | Role |
|---|---|---:|---|
| Single, nominal demand | 2026-05-11 (Mon) … 2026-06-07 (Sun) | 28 | **primary** (Q1, Q2) |
| Single, demand ×1.5 | 2026-05-11 … 2026-05-24 | 14 | secondary (S) |
| Grid, nominal demand | 2026-05-11 … 2026-05-17 | 7 | exploratory (X); the tuning selected nothing for the grid |
| Environment check | 2026-04-06 (confirmation 1, single) | 1 | must reproduce the committed result; never analysed |

* **Day types:** 28 days = 16 Mon–Thu, 4 Fridays, 4 Saturdays, 4 Sundays.
* **Demand:** generator and `configs/demand_profiles.yaml` at the frozen commit, demand seed 2026. The
  ×1.5 set multiplies every profile value by 1.5 (`--demand-scale 1.5`), as in confirmation 1.
* **SUMO seeds:** base **303**. Confirmation 1 used 202, the tuning 101, the histories 7.
* **Fresh:** checked on 2026-10-18 that no file under `experiments/`, `configs/` or `docs/` mentions
  2026-05-11 … 06-07, and that `datasets/generated/` has no demand for them.

## 3. Controllers and models (frozen)

The parameters come from `configs/default.yaml` and `configs/controllers/predictive_variants.yaml` at the
frozen commit. Nothing is tuned on these days.

| Label | Controller |
|---|---|
| `adaptive` | the reactive controller |
| `predictive(w=0.25,h=5)@baseline` | the controller of confirmation 1 (level anticipation, weight 0.25, horizon 5 min) |
| `predictive(w=0.25,h=5)@i1_surge` | the same with `anticipation: surge`, `surge_window_s: 300` (the I4 winner) |

All three run on every set (`evaluate_days.py --controllers adaptive predictive --configs 0.25@baseline
0.25@i1_surge`).

**Forecasters:** those of confirmation 1, checked by sha256 at setup. Using them leaves the controller
variant as the only change against confirmation 1.

| Network | Forecaster | `model.joblib` sha256 |
|---|---|---|
| Single | `random_forest_v3` | `8bd74cd485fa44bbfab1b1102c02d4054cd4e91f2202ad04889b505e16f36cfb` |
| Grid | `lstm_grid_v1` | `9a316ff73c3c7b582802baa4c03e642d89361c4f1ceefbb1610ab4386dc8089b` |

## 4. Hypotheses and decision rules

Unit: one day. Pairing: candidate − baseline on the same day, seed and environment. Interval: 95 % paired
t-interval. Margin: ±2 % of the baseline mean. Verdicts as in `src/evaluation/paired.py`.

| Id | Set | Comparison | Metric | **Passes if** |
|---|---|---|---|---|
| **Q1** | single | surge vs adaptive | mean waiting time | the interval lies **below 0** (superior) |
| **Q2** | single | surge vs adaptive | worst-direction mean wait | the upper end of the interval is **at most +2 %** (not worse than adaptive by more than the margin) |
| Q3 | single | surge vs `@baseline` | mean wait; worst-direction wait | reported (secondary) |
| R | single | `@baseline` vs adaptive | mean wait; worst-direction wait | reported (replication of confirmation 1) |
| S | ×1.5 | surge vs adaptive; surge vs `@baseline` | mean wait; worst direction; maximum wait; teleports | reported (secondary) |
| X | grid | surge vs adaptive; surge vs `@baseline`; `@baseline` vs adaptive | mean wait; worst direction | reported (exploratory) |
| X | single | surge vs adaptive | further metrics, per day type | reported (exploratory) |

**Claim rule.** "The surge variant improves on adaptive control on the single intersection" is made
**only if Q1 and Q2 both pass**. Both must hold, so no adjustment is needed between them. Otherwise the
result is reported as not confirmed, with both intervals. Everything else is secondary or exploratory
and cannot support that claim on its own.

**Machine-readable plan:** `configs/analysis/confirmation2.yaml`. The rules for Q1 and Q2 are applied
by `scripts/run_confirmation2.py analyse` from `paired_stats.csv`, which writes `verdicts.md`.

**Precision** (from confirmation 1's day-to-day spread of the differences: wait SD ≈ 4.1 %, worst
direction SD ≈ 8.9 % of the baseline):
* 28 days give an interval half-width of about ±1.6 % for the wait and ±3.5 % for the worst direction;
* Q1 has about 75 % power if the true gain is 2.1 %;
* Q2 passes only if the true worst-direction change is about −1.5 % or better.

## 5. Safety

`scripts/audit_safety.py` runs on every signal log of these runs: min / max green, yellow, all-red, red
bound and the conflict matrices. Teleports, colliding vehicles and emergency stops are reported per run.
A violation is reported as such and is not explained away.

## 6. Execution

* **Where:** Google Colab, CPU runtime, from `notebooks/confirmation2_colab.ipynb`.
* **Runner:** `scripts/run_confirmation2.py` (stages: setup, check, control, analyse). The code is the
  frozen commit, from the bundles on Drive.
* **One day per call;** each finished day is copied to Drive (with its signal logs, for the safety
  audit) and never re-run.
* **Missing data:** a failing day is re-run once with the same seed, then reported as missing. No day is
  dropped or re-run because of its result.
* **Environment check** (2026-04-06, single, SUMO seed 202): `adaptive` and `0.25@baseline` must
  reproduce `experiments/confirmation/single/runs.csv` (adaptive and `predictive(w=0.25,h=5)`) within
  0.1 % mean wait. This is also a regression test that the variant code leaves the original controller
  unchanged. If it fails, nothing is run until the cause is found and recorded under Deviations.
* **Order:** single, then ×1.5, then grid.
* **Estimate:** single about 5 min per day, ×1.5 about 6 min, grid about 45 min. In total about 9 h on
  2 vCPUs; a runtime reset only repeats the unfinished day.

## 7. What these results can and cannot show

**Can:** on this synthetic generator, whether the surge variant beats adaptive control on wait without
costing the worst-served direction, on fresh days, on the single intersection.

**Cannot:**
* real-world performance;
* other networks;
* the grid beyond an exploratory look (7 days, nothing selected there);
* demand far from the training range, beyond the one ×1.5 stress set.

## Deviations

Recorded on 2026-10-19, after the campaign. Code at `07e4594` throughout; results in
`experiments/confirmation2/` and in `docs/evidence.md` section 8b. None of these changed a day, seed,
model, metric or decision rule.

1. **Two runtime stops.**
   * The Colab runtime ended twice: after single 2026-05-28 (last write 05:10 UTC) and during grid
     2026-05-13 (found 18:33 UTC). Each time the notebook was re-run from the top: mount, clone,
     install, `setup` (same commit, same model checksums) and `check`, then `control`.
   * Finished days were skipped. Grid 2026-05-13 had neither DONE nor FAILED, so it was run again from
     the start with the same seeds.
   * Result: 49 of 49 day-runs, 0 failed, each from one uninterrupted `evaluate_days.py` call. The
     manifests hold 3 `setup` and 3 `check` records.
2. **Environment.**
   * Colab ran Python 3.13.16 with SUMO and libsumo 1.28.0.
   * The environment check reproduced confirmation 1 to every digit (0.0 % for adaptive and
     `0.25@baseline`) each of the three times it ran.
3. **Run time.** Section 6 estimated about 5 / 6 / 45 min per day. Single took about 7 min, ×1.5 about
   11–14 min and grid about 42–47 min.
4. **Wrong label in the manifests.**
   * Every manifest of this campaign records `prereg_commit: 80a571bc…`, the commit of the *first*
     pre-registration. The shared `manifest()` of `scripts/run_confirmation.py` always wrote its own
     constant.
   * What ran is unaffected. Every manifest records `git_head` `07e4594`, and `setup` refused to start
     unless that commit contains this plan (`c3e1976`).
   * Fixed after the campaign: `manifest()` takes the commit as an argument. `run_confirmation2.py`
     passes `c3e1976`, and `run_tuning.py` passes none, because the tuning was planned, not
     pre-registered. Its committed manifests in `experiments/tuning/` carry the same wrong label.
5. **Independent check.** `python scripts/paired_stats.py --spec configs/analysis/confirmation2.yaml`, run
   locally on the merged `runs.csv` files, reproduces the Colab table exactly (38 comparisons, largest
   difference 9 × 10⁻¹⁶). The same verdicts follow: Q1 and Q2 do not pass, so the claim is not
   confirmed.
