# Pre-registration: confirmation on fresh synthetic days (A4 control, A5 forecasting)

**Written 2026-10-16, before any run on the days below.** The commit that adds this file freezes the
plan: its hash goes into every run manifest. After that commit:
* the plan is never edited;
* any change is appended under "Deviations" at the end, with its date and reason, before the run it
  affects;
* every pre-registered result is reported, whatever it shows.

Everything here is **synthetic / simulated** (SUMO). It cannot show real-world performance.

## 1. Why

The documented comparisons use one test week (2026-03-30 … 04-05):
* 7 days, one SUMO seed per day;
* reused by 5 evaluation runs (`docs/evidence.md` §7).

On that week:
* predictive vs adaptive is **inconclusive**: single −2.1 %, 95 % CI −4.9 … +0.6 %; grid ±0.4 %;
* ML forecasting vs the calendar-only historical average is **not established** on the grid.

This plan tests both on days no model, tuning step or evaluation has seen.

Checked on 2026-10-16:
* the histories `datasets/traffic.db` and `traffic_grid.db` end on 2026-04-05;
* no file under `experiments/` mentions 2026-04-06 … 05-04;
* `datasets/generated/` has no demand for those days.

## 2. Days, demand and seeds

| Set | Dates | Days | Use |
|---|---|---:|---|
| Single, nominal demand | 2026-04-06 (Mon) … 2026-05-03 (Sun) | 28 | A4 primary, A5 |
| Single, demand ×1.25 and ×1.5 | 2026-04-06 … 2026-04-19 | 14 each | A4 robustness |
| Grid, nominal demand | 2026-04-06 … 2026-04-19 | 14 | A4 primary (grid), A5 |
| Timing pilot | 2026-05-04 (Mon) | 1 | wall-clock time only; never analysed |
| Environment check | 2026-04-02 (test week) | 1 | compared with the committed `runs.csv`; never analysed |

* **Day types:** 28 days = 16 Mon–Thu, 4 Fridays, 4 Saturdays, 4 Sundays; 14 days = half of that.
* **Demand:** the generator and `configs/demand_profiles.yaml` at the frozen commit (profile scale
  1.2), with demand seed 2026; new dates give new realisations. Incidents keep their probability of
  0.3 per day, so about 8 are expected in 28 days.
* **Demand stress:** every profile value is multiplied by 1.25 (total scale 1.5) or 1.5 (total
  1.8); the latter puts weekday peaks near saturation.
  * `fixed_tuned` is not run under stress.
  * The forecaster was trained at scale 1.2, so these runs are **out of its training range**: a
    robustness test, not an in-distribution one.
* **SUMO seeds:**
  * control runs (A4): base **202** (new; the test week used 101);
  * fresh history (A5): base **7**, the procedure that built the training history.

## 3. Controllers and models (frozen)

All parameters come from `configs/default.yaml` at the frozen commit. Nothing is tuned on these days.

| Network | Controllers | Forecaster |
|---|---|---|
| Single | `fixed_tuned` (hourly Webster), `adaptive`, `predictive` (weight 0.25, horizon 5 min) | `random_forest_v3`, `model.joblib` sha256 `8bd74cd485fa44bbfab1b1102c02d4054cd4e91f2202ad04889b505e16f36cfb` |
| Grid | `fixed_tuned`, `adaptive`, `predictive` (0.25, 5) | `lstm_grid_v1` (the grid default), `model.joblib` sha256 `9a316ff73c3c7b582802baa4c03e642d89361c4f1ceefbb1610ab4386dc8089b` |

* **A5 also evaluates:**
  * `random_forest_grid_v2` (sha256 `fd68086bbc9cfac322b6978ffb268408b256120432b002aff26a1a552bc8634e`);
  * the historical-average fallback stored with each model (fitted on train + validation, like the
    model): `random_forest_v3/fallback.joblib` sha256
    `f77f886096b16f7e515aed25f943f696df93ba6441a6419509ac424b1d91bd7e`; the grid models' fallbacks are
    byte-identical, sha256 `287e02bac261708ad49a0072779d3cdb3f5331ae29a884ef9301046ddfadfab7`;
  * persistence.
* **Not included:** RL, MARL, other forecasters, other weights.
* **SUMO options:** unchanged from the documented runs, so the results stay comparable. SUMO's
  default collision checks cover lanes only, not inside junctions.

## 4. Hypotheses

| Id | Network | Comparison (candidate vs baseline) | Role |
|---|---|---|---|
| **P1** | single | predictive vs adaptive, mean waiting time | **primary** |
| **P2** | grid | predictive vs adaptive, mean waiting time | **primary** |
| S1 | single | adaptive vs fixed_tuned | secondary: replication of a known result |
| S2 | grid | adaptive vs fixed_tuned | secondary: replication |
| S3 | single ×1.25, ×1.5 | predictive vs adaptive | secondary: robustness under heavy demand |
| F1 | single | `random_forest_v3` vs the historical average stored with it (`random_forest_v3/fallback.joblib`), 5-min arrival forecast error | **primary for A5** |
| F2 | grid | `lstm_grid_v1` vs its stored historical average (`lstm_grid_v1/fallback.joblib`), same metric | **primary for A5** |
| F3 | grid | `random_forest_grid_v2` vs that same historical average; LSTM vs random forest; every model vs persistence | secondary |

* P1 and P2 are separate claims about separate networks: no pooled claim and no adjustment between
  them.
* F1 and F2 likewise.
* All other comparisons and metrics are exploratory and labelled so.

## 5. Control analysis (A4)

* **Unit:** one day.
* **Endpoint:** the day's mean waiting time per vehicle (`avg_waiting_time` in `runs.csv`).
* **Pairing:** candidate − baseline on the same day, same seed, same environment.
* **Decision interval:** 95 % paired t-interval of the mean difference.
* **Smallest effect of practical interest:** **±2 % of the baseline mean** (chosen by the project
  owner on 2026-10-16), used for practical significance and for equivalence.
* **Verdicts:** exactly as in `src/evaluation/paired.py` at the frozen commit:

| Verdict | Condition |
|---|---|
| superior | the interval lies below 0 |
| practically significant | superior, and the mean difference ≤ −2 % |
| equivalent | the interval lies inside ±2 % |
| inconclusive | otherwise |

  (And the mirror cases for "inferior".)
* **Reported, not decisive:** the day-level bootstrap (10 000 resamples, seed 20261016), Wilcoxon
  and sign tests. If they disagree with the t-interval, both are reported and the t-interval verdict
  stands.
* **How equivalence is tested:** using the 95 % interval for equivalence is conservative (two
  one-sided tests at 2.5 % each).
* **Machine-readable plan:** `configs/analysis/confirmation.yaml` (format of
  `configs/analysis/paired_comparisons.yaml`).
* **Command once the runs exist:**
  ```bash
  python scripts/paired_stats.py --spec configs/analysis/confirmation.yaml
  ```
* **Secondary metrics** (exploratory, no adjustment):
  * travel time, mean and maximum queue, worst-direction wait, fairness (Jain);
  * AM / PM peak waits, incident windows;
  * 95th-percentile and maximum vehicle wait;
  * teleports, colliding vehicles, emergency stops;
  * per day type.

**Sample size** (from the test week's day-to-day spread of the differences: single 0.190 s, grid
0.260 s):

| | Days | Smallest effect detectable with 80 % power | Expected CI half-width |
|---|---:|---:|---:|
| P1 single | 28 | 1.6 % | ±1.1 % |
| P2 grid | 14 | 2.1 % | ±1.5 % |
| S3 each level | 14 | ≈ 2.4 % | ≈ ±1.7 % |

So:
* single can show equivalence within ±2 % if the true difference is below about 0.9 %;
* grid only if it is below about 0.5 %.

## 6. Forecasting analysis (A5)

* **Data:** fresh history for the A5 days, generated exactly like the training history (adaptive
  controller, demand seed 2026, SUMO seed base 7) into separate databases. These are
  `datasets/traffic_confirm.db` and `datasets/traffic_grid_confirm.db`, which are never passed to
  `src.prediction.train`.
* **Models:** the saved models only, by inference. **Nothing is fitted or refitted.**
* **Rows:** the same feature code as training and online use; every row of every approach and
  minute that has a complete 15-minute history and targets on the same day.
* **Primary metric:** MAE of the arrivals in the next 5 minutes (`y_arrivals_5`), the only forecast
  the controller uses.
* **Uncertainty:** day-level block bootstrap of the MAE difference between two models (resample whole
  days; 10 000 resamples, seed 20261016; 95 % percentile interval).
* **Decision rule (pre-registered):** a model counts as better than the historical average only if:
  * its primary MAE is at least **3 %** lower; **and**
  * the bootstrap interval of the difference excludes 0.

  Otherwise the result is "not better than the calendar average".
* **Secondary metrics** (exploratory):
  * the other five targets;
  * skill against persistence (mean over the six targets of MAE ÷ persistence MAE);
  * internal vs external approaches on the grid;
  * the closed-loop forecasts logged by the A4 predictive runs (`predictions.csv`).
* **Leakage check before scoring:**
  * no A5 date is in any model's `data_window`;
  * the fresh databases hold only A5 dates;
  * model checksums equal section 3.

## 7. Safety analysis

```bash
python scripts/audit_safety.py --experiments experiments/confirmation
```

This runs on the per-run signal logs of every A4 run (the `runs/` folders are kept).

**Pass criteria:**
* 0 phase, duration or sequence violations;
* 0 conflicting greens.

**Teleports and colliding vehicles:**
* reported per run;
* a run with either is flagged in every table;
* it is kept in the primary analysis, because gridlock is part of performance;
* if any exist, the primary analysis is also reported without the affected days (sensitivity).

## 8. Execution

* **Where:** Google Colab, CPU runtime (SUMO uses no GPU).
* **Code:** the frozen commit, cloned from a `git bundle` on Drive; Python, SUMO 1.28 wheels and
  `requirements-lock.txt` versions are recorded in a manifest.
* **Same environment:** all controllers of one comparison run in the same environment.
* **Inputs:** model folders and their checksums from Drive. A checksum mismatch stops the run.
* **Granularity:**
  * one day per call, e.g. `evaluate_days.py --split test --days <date> …` (the split only labels
    the output folder);
  * each day copied to Drive;
  * a finished day is never re-run.

**Before the first analysed run:**
1. the timing pilot (2026-05-04) and the environment check (2026-04-02);
2. their results are recorded, but never used to change anything in this plan.

**Code that must exist, tested and committed, before any analysed run.** None of it may change a
controller, model, metric definition or analysis:
1. a `--demand-scale` option for the stress runs. `fixed_tuned` plans are not run under stress; the
   scaled expected demand is used wherever expected demand is computed;
2. a merge script that writes `experiments/confirmation/<set>/runs.csv` from the per-day folders;
3. `scripts/evaluate_forecasters.py` (inference only, section 6), with its leakage checks;
4. the Colab notebook or command list that records the manifest.

**Compute (estimates; the timing pilot replaces them):**

| Part | Estimate |
|---|---|
| Single | about 2–3 core-minutes per day-run |
| Grid predictive | about 30 core-minutes per day-run |
| Total | about 13–17 core-hours, about 7–9 h on Colab's 2 vCPUs |

**Missing data:**
* a run that fails for a technical reason is re-run once with the same seed (runs are deterministic);
* if it fails again, the day is reported as missing and the analysis uses the remaining pairs;
* no day is dropped or re-run because of its result.

## 9. What these results can and cannot show

**Can:** on this synthetic generator, whether forecast-assisted control differs from reactive
control by more than ±2 %, on fresh days, on two networks, at three demand levels.

**Cannot:**
* real-world performance;
* other networks or demand patterns;
* other forecasters or controller weights;
* the effect of vision errors on control.

The demand generator is the one the models were trained on, so A5 is an in-distribution test, except
under demand stress.

## Deviations

Recorded on 2026-10-17, after the campaign. Code at `22c9c55` throughout; results in
`experiments/confirmation/`. None of these changed a day, seed, model, metric or decision rule.

1. **Stages started out of order.**
   * What happened: a mis-click ran `setup`, `check` and `pilot` before the package install.
   * Effect: `check` and `pilot` failed before simulating anything (no `sumolib`; old scikit-learn). They left
     `check/grid/FAILED.json` and `pilot/single/FAILED.json`, which are kept as a record.
   * Fix: after the install, `setup` was re-run (same commit, same model checksums), then `check` and
     `pilot` ran normally.
2. **Environment.**
   * Colab ran Python 3.13.16; the local machine runs 3.12.10. Pinned packages, SUMO 1.28.0 and libsumo 1.28.0
     were the same on both.
   * The environment check (2026-04-02) matched the committed local results to every digit, a 0.0 %
     difference for grid adaptive, grid predictive and single adaptive.
3. **Run time.**
   * Section 8 estimated 7–9 h; control took about 10.8 h, because days run one at a time and a grid
     predictive run is single-threaded.
   * Colab's 12-hour session limit reset the runtime during the last day-run (grid 2026-04-19, predictive).
     That day had neither DONE nor FAILED, so it was run again from the start after re-running the
     mount, clone, install and `setup` cells.
   * Result: 70 of 70 day-runs, 0 failed, each from one uninterrupted `evaluate_days.py` call.
4. **Analysis completed in two steps.**
   * `analyse` stopped with an error after the merges, the paired statistics and the safety audit. The
     fresh runtime had no `datasets/` folder (it is git-ignored), so the history databases could not be
     copied back for A5.
   * The rest of the stage was then run with the runner's own functions (`forecast_commands`, the copy
     of the merged tables, `manifest`), at the same commit and into the same folder
     `analysis/20261017T111647Z`.
   * The runner now creates the folder, and every stage that uses the models first checks that they are
     present with the pre-registered sha256 (`require_models`).
5. **Independent check.** `python scripts/paired_stats.py --spec configs/analysis/confirmation.yaml`, run
   locally on the merged `runs.csv` files, reproduces the Colab table exactly (40 comparisons, largest
   difference 4 × 10⁻¹⁶).
