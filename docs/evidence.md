# Evidence ledger

Where every documented scientific number comes from, how strongly it is supported, and what must
not be claimed. Written on 2026-10-16 from the files listed here; no simulation, training or video
run was made for it. All control and forecasting results are **synthetic / simulated** (SUMO); the
vision results are on real AI City 2021 video.

**Status used below**

| Status | Meaning |
|---|---|
| **reproduced** | recomputed from a committed file by `scripts/paired_stats.py` (449 documented values, 0 mismatches) or re-read from it on 2026-10-16 |
| **local file** | matches a file that exists only on the development machine (git-ignored or untracked by design); not checkable from a clone |
| **documented only** | no stored artifact was found; the number cannot be re-checked |
| **not supported** | the evidence does not back the claim; do not make it |

Statistics: paired by test day (or by scenario / emergency seed). The decision interval is the 95 %
paired t-interval of the mean difference; the smallest effect of practical interest is **±2 % of the
baseline mean**, for both practical significance and equivalence (fixed before the intervals were
computed). Verdicts are defined in `src/evaluation/paired.py`. Full tables:
`python scripts/paired_stats.py` → `experiments/analysis/<timestamp>-paired/paired_stats.md`; the
comparisons and the documented values are in `configs/analysis/paired_comparisons.yaml`.

## 1. Where the evidence lives

| Evidence | Location | In git |
|---|---|---|
| Day evaluations (per day: `runs.csv`, `summary.md`, `config.json`) | `experiments/day_evaluation/<run>/` | yes. Per-run logs (`runs/`: signal actions, online forecasts) exist only locally, for the two local grid runs `20261009-221003-grid-test` and `20261010-014635-grid-test` |
| Scenario comparisons | `experiments/comparison/<run>/` | yes |
| Emergency experiments A–J | `experiments/emergency/20261007-235240/` | yes |
| Forecaster reports and metadata | `models/prediction/<id>/` | yes for `random_forest_v1`, `random_forest_grid_v1`, `random_forest_grid_local_v1`, `historical_average_grid_local_v1` (metadata and report only); **untracked, local only** for `random_forest_v2`, `random_forest_v3`, `random_forest_grid_v2`, `lstm_grid_v1` |
| Forecaster weights | `models/prediction/<id>/model.joblib` | never (git-ignored). The weights of `random_forest_v1`, `random_forest_grid_v1` and `random_forest_grid_local_v1`, used for the documented single-intersection, first grid and emergency closed-loop results, **no longer exist** |
| RL policies and training logs | `models/rl/<id>/` | yes |
| Vision runs | `experiments/vision/<run>/` | never (licensed data; git-ignored). Needs the AI City files to re-run |
| Paired statistics | `experiments/analysis/<timestamp>-paired/` | yes (`20261016-151235-paired`) |
| Safety audit | `experiments/analysis/<timestamp>-safety/` | yes (`20261016-153349-safety`) |

`experiments/day_evaluation/20261009-022906-grid-test/` is an interrupted local run (5 of 7 days,
no `runs.csv` or summary). It is not cited anywhere.

## 2. Signal control in SUMO

| Documented claim | Source run | Check | Paired statistics (Δ = candidate − baseline) | Status |
|---|---|---|---|---|
| Adaptive beats 30/30 fixed in all 6 scenarios (−44 … −85 % wait), `experiments.md` §1 | `comparison/20261007-124347` (3 seeds) | means and % reproduced | wait: superior, practically significant in all 6 (n = 3) | reproduced |
| Adaptive vs Webster `fixed_tuned`: −28.0 … −2.8 % wait, §2 | `comparison/20261007-131523` | reproduced | superior and practically significant in normal, morning peak, weekend; **inconclusive** in evening peak (CI −96 … +42 %), abnormal (−55 … +33 %), asymmetric (−6.3 … +0.8 %) | reproduced; 3 of 6 scenarios established |
| Adaptive "clearly worse on maximum queue" than Webster in asymmetric / abnormal, §2 | same | reproduced (13.3 vs 8.7, 14.0 vs 9.3) | worse in 3 of 3 seeds, but inconclusive (CI −6 … +114 % and −84 … +184 %) | reproduced, **wording corrected** ("clearly" removed) |
| Single test week: adaptive −40 % wait vs hourly Webster, §3.3 | `day_evaluation/20261007-135433-test` | reproduced | −39.7 %, CI −58.5 … −20.9 %, 7/7 days: superior, practically significant | reproduced |
| Both sensing controllers beat both fixed plans (single), §3.3 | same | reproduced | predictive vs `fixed_tuned` −41.0 %, CI −60.6 … −21.4 %, 7/7 | reproduced |
| **Predictive vs adaptive (single): ~2 % lower wait**, §3.2–3.3, README | same | −0.14 s, −2.14 % (§3.2 said −2.2 %: rounding, **corrected**) | CI −4.9 … +0.6 %, Wilcoxon p = 0.16, 5/7 days: **inconclusive** | reproduced; **not statistically established** (README qualified) |
| Predictive: travel time / stops (single) | same | reproduced | travel time −0.8 %, CI −1.6 … −0.0 %, 7/7: superior but within ±2 % (practically equivalent); stops −4.6 %, CI −9.0 … −0.3 % | reproduced (secondary metrics, exploratory) |
| Predictive: incident windows −16 % wait, −19 % max queue (3 days), §3.3 | same | reproduced | inconclusive (n = 3) | reproduced; not established |
| RL `rl` +5.2 %, `rl_pred` +2.8 % wait vs adaptive, §4 | `day_evaluation/20261007-170357-test` | reproduced | inconclusive (CI −4.9 … +15.4 %, −7.5 … +13.1 %) | reproduced; "does not beat adaptive" holds, "worse" is not established |
| RL "clearly behind the hand-designed predictive controller", §4.2 | same | – | `rl` +7.5 % (CI −5.1 … +20.1 %), `rl_pred` +5.0 % (−7.6 … +17.7 %): inconclusive | **wording corrected** ("clearly" removed) |
| RL wins the PM peak (−6 to −7 %), loses the incident windows (+65–75 %), §4.2 | same | reproduced | all inconclusive (PM: CI includes 0; incidents n = 3) | reproduced; not established |
| Grid scenarios: sensing "25–35 % better than both fixed plans", §5.1 | `comparison/20261007-193056-grid` | means reproduced | vs `fixed_tuned` 26–35 %, vs `fixed_coordinated` **20–29 %** (all superior, n = 3) | **corrected to 20–35 %** |
| Grid scenarios: coordination −6 … −16 % vs Webster, §5.1 | same | 6.0–15.8 % | normal superior; peak and surge inconclusive (n = 3) | reproduced |
| Grid test week: sensing ≈ 30 % better than fixed, every day, §5.2–5.4 | `day_evaluation/20261007-185805-grid-test` | reproduced (+41.8 % / +37.2 % for the fixed plans relative to adaptive) | 7/7 days; CIs +38.9 … +44.6 % and +33.1 … +41.2 % | reproduced |
| Grid: coordination only 3 % better than Webster over whole days, §5.4 | same | −3.2 % | CI −6.2 … −0.2 %, 6/7: superior, practically significant | reproduced |
| Grid: predictive within 0.4 % of adaptive, §5.2–5.4 | same | +0.3 % / +0.4 % | inconclusive (CI −1.8 … +2.4 %) | reproduced; neither better nor equivalent shown |
| Grid: predictive worse for the worst-served approach (+13 %), §5.4 | same | reproduced | +13.2 %, CI +9.3 … +17.2 %, 0/7 days lower: **inferior, practically significant** | reproduced; statistically established |
| Grid: neighbour features do not change control, §5.2 | same | reproduced | −0.1 %, CI −1.1 … +0.8 %: equivalent within ±2 % | reproduced |
| LSTM vs random forest in the controller: 10.14 vs 10.21 s (−0.7 %), §5.5, `ai.md` §10 | `day_evaluation/20261009-221003-grid-test` | reproduced, SD 0.13 s | CI −1.8 … +0.4 %: **equivalent within ±2 %** | reproduced. Both are *predictive*; **adaptive is 10.17 s**. Against adaptive: LSTM −0.3 % (CI −2.7 … +2.1 %), RF +0.4 % (−2.2 … +3.0 %), both inconclusive. Summaries outside the repository that call 10.14 / 10.21 "predictive vs adaptive" are wrong |
| LSTM better in the evening peak (−2.2 %, 7/7), §5.5 | same | reproduced | superior, practically significant (one of six metrics; exploratory) | reproduced |
| MARL +3.4 % wait vs adaptive, worse on 6/7 days, §5.6, `rl.md` §7 | `day_evaluation/20261010-014635-grid-test` vs adaptive of `…221003…` (both local, same seeds) | reproduced | CI −0.0 … +6.9 %: **inconclusive** by the pre-specified t-interval; bootstrap +1.0 … +6.0 % and Wilcoxon p = 0.047 point to worse | reproduced; "does not beat adaptive" holds, "worse" is borderline |
| MARL worse than both predictive variants (+3.0 %, +3.7 %) | same | reproduced | inferior, practically significant (CIs +1.0 … +5.0 %, +2.1 … +5.3 %) | reproduced |
| MARL is "the fairest controller" (Jain 0.994), §5.6 | same | reproduced | Jain vs adaptive +0.1 %, CI −0.4 … +0.7 %: **equivalent** | reproduced as a point estimate; **not distinguishable from adaptive** (qualified) |
| Emergency, no vehicle (A): identical with priority on / off | `emergency/20261007-235240` | reproduced | identical for predictive, adaptive and RL | reproduced |
| Emergency vehicles gain clearly (travel time, delay, stops), §6 | same (5 seeds) | all documented means reproduced | travel time with predictive: superior, practically significant in B, E, G, I, J; inconclusive in C, D, F, H. Adaptive: C, G, I, J; RL: C, D, E, I | reproduced; established per experiment only where listed, consistent in direction everywhere |
| Normal-traffic cost −4 … +8 %, up to +7.6 % in I, §6 | same | reproduced | I: +7.6 %, CI +5.7 … +9.5 %, 5/5 seeds: inferior, practically significant; B: −1.0 % (within ±2 %); all others inconclusive | reproduced |

**Reproducibility of the runs themselves.**
* Two cloud runs of the single-intersection test week, same code, days and seeds, are identical day
  by day for adaptive, `fixed_tuned` and predictive.
* Grid adaptive, same days and seeds, **cloud run (7 Oct) vs local run (9 Oct)**:
  * 5 of 7 days differ, +0.4 % on average (CI −0.2 … +1.1 %);
  * the cloud used SUMO 1.27; local headless runs use the libsumo 1.28 wheel. The cause is not
    verified;
  * a difference of this size equals the predictive effects being studied, so only comparisons made
    inside one run (one environment) are valid. Every comparison above is inside one run, except
    MARL vs adaptive / predictive (two local runs on the same machine).

## 3. Forecasting

Skill = mean over the six targets of MAE ÷ persistence MAE; lower is better, < 1 beats persistence.
Candidates are fitted on the training weeks and compared on validation; the selected model is
refitted on train + validation and scored on the test week.

| Documented claim | Source | Status |
|---|---|---|
| Single: validation / test skill RF 0.779 / 0.790, HA 0.834 / 0.947, ridge 0.881 / 0.882 | `models/prediction/random_forest_v1/report.md` (tracked) | reproduced |
| Single: LSTM 0.794 / 0.804, GRU 0.795 / 0.804, per-target MAEs (`ai.md` §10) | `random_forest_v3/report.md` | local file |
| Single: final RF test skill 0.784, same for v1, v2, v3 | `metadata.json` of the three (0.7838) | reproduced (v1) / local file (v2, v3) |
| Arrival forecasts ≈ 20 % better than persistence | v1 / v3 reports: 5-min MAE 5.14 vs 6.38 (−19.5 %), 15-min 10.91 vs 14.01 (−22 %) | reproduced |
| Grid: HA 0.757 / 0.754, RF 0.754 / 0.751, LSTM 0.748 / 0.748 (selected), GRU 0.750 / 0.750 | `lstm_grid_v1/report.md` | local file |
| Grid refit: LSTM 0.7490 vs RF 0.7494 | `lstm_grid_v1`, `random_forest_grid_v2` metadata | local file |
| Grid ablation (`ai.md` §9): RF with neighbours 0.748, without 0.754, HA 0.749 | `random_forest_grid_v1`, `random_forest_grid_local_v1`, `historical_average_grid_local_v1` metadata (0.7475, 0.7537, 0.7492; cloud history) | reproduced |
| RF / LSTM / GRU differences are real | no per-row predictions or intervals exist | **not supported**: differences of 0.001–0.015 skill are not shown to exceed noise |
| ML beats the calendar-only historical average on the grid | 5-min arrivals MAE: RF 3.96, LSTM 3.90, HA 4.01 (−1.2 %, −2.6 %); refitted HA skill 0.749 = LSTM 0.749 | **not supported** beyond a 1–3 % point difference |
| Forecasts are accurate on real traffic | no real traffic series | **not supported** |

## 4. Reinforcement learning (training)

| Documented claim | Source | Status |
|---|---|---|
| `ppo_v2`: 23 min, checkpoint 301 056, validation wait 11.91 s | `models/rl/ppo_v2/metadata.json` (1 403.8 s), `evaluations.csv` | reproduced |
| `ppo_pred_v1`: 87 min, checkpoint 300 000, 10.93 s | `ppo_pred_v1` (5 201.8 s) | reproduced |
| Adaptive on the same two validation days ≈ 12.8 s | `day_evaluation/20261007-133053-val/runs.csv`, 03-23 and 03-27 (7.54, 18.09 → 12.82) | reproduced |
| `ppo_grid_v1`: 1 204 224 steps, 50 min, curve 11.73 / 19.63 / 11.11 / 11.12 / 11.09 / 11.13 / 11.02 | `ppo_grid_v1` (3 019 s) | reproduced |
| RL results vary between training seeds | one seed each | not measured (documented as such) |

## 5. Vision (real AI City video)

All runs are in `experiments/vision/` on the development machine only. "Error" = sum over
(movement, class) of |predicted − true|, our simplified measure, not the official AI City score.

| Documented claim | Run(s) | Status |
|---|---|---|
| First run: 28 / 96 counted, error 92 (95.8 %), RMSE 1.73, **77** unassigned | `CAM-aicity21_cam_5_sample-20261008-155052` (and `-162951`) | local file; **unassigned corrected from 76 to 77** |
| Along-track assignment: 78, error 32 (33.3 %), RMSE 0.76, 27 unassigned | `…-20261008-185407` | local file |
| Re-traced lines: 82, error 24 (25.0 %), RMSE 0.59, 23 unassigned | `…-20261008-194919` (also `-214111`, `-223412`, `-223831`, `-225031`) | local file |
| With nested-box suppression: 82, error 24, RMSE 0.59, 21 unassigned | `…-20261009-013757`, `…-20261010-124030`, `…-20261010-203302` | local file |
| "Movement error 68 → 18" (in summaries outside the repository) | the same runs: 96 − 28 = 68 and 96 − 78 = 18 | a **total count shortfall**, not a movement error |
| Per movement (m2 4, m3 12, m4 14, m5 19, m7 2, m11 30, m12 1); cars / trucks 80 / 2 | `counts.txt` of `-214111`, `-124030` | local file |
| yolo11s: 86 counted, error 28, RMSE 0.66, 206 tracks, 83 / 3, 3.2 frames/s; stride 2: 30 / 70 / 1.68 and 44 / 54 / 1.45 | `-214247`, `-215004`, `-215109` | local file. Measured before nested-box suppression, on the minute the fixes were made with yolo11n |
| Clean `cam_5.mp4`, same minute: 82, error 28 (29.2 %), RMSE 0.76, 30 unassigned | `CAM-aicity21_cam_5_clean_first_minute-20261010-195351` | local file |
| Approach arrivals north 16, south 43, east 7, west 14 (`vision.md` §6.2) | `…-20261008-225031` onwards | local file (throughput, queue and waiting columns not re-checked) |
| Dawn 143 (134 / 9), 61 unassigned, 4.4 frames/s; rain 204 (189 / 15), 103, 9.0 frames/s | `CAM-aicity21_cam_5_dawn-20261009-002851`, `…_rain-20261009-004016` | local file |
| cam_7: 237 (224 / 13), 91 unassigned, 2 024 ids, 5.1 frames/s | `CAM-aicity21_cam_7-20261008-235329` | local file |
| cam_5 frames 6900–9900: 300 (293 / 7), 98 unassigned, 725 tracks, 9.0 frames/s | `CAM-aicity21_cam_5-20261010-124150` | local file |
| Nested-box replay on dawn / rain / cam_7 (§6.6: boxes removed, ratios) | offline replays; outputs not stored | documented only (the labelled-sample row matches `-194919` vs `-013757`) |
| Speed 4.4–12.2 frames/s (`yolo11n`, CPU) | 33 runs; two more runs on 2026-10-16 during the full test suite gave 3.9 and 4.2 | local file; load-dependent. The README said "5–10" (**corrected**) |
| Counting accuracy on unseen video | none: the only labelled minute was also used to develop and choose the fixes ("no threshold was tuned on it", but changes were kept or dropped by its score) | **not supported**. Held-out labels for W01–W05 do not exist |
| Camera `TrafficState` (queues, arrivals) is accurate | never compared with ground truth; east arrivals 2.5–3× the counts | **not supported** |

## 6. Integration

| Claim | Status |
|---|---|
| Video → YOLO → ByteTrack → zones → `TrafficState` → shadow controller (fixed or adaptive), advisory | works as software (`scripts/process_video.py`); accuracy of the state not validated |
| Video feeds forecasting or the SUMO controllers | **not supported**: `process_video.py` refuses the predictive controller (models trained on SUMO data); the backend has no vision input |
| End-to-end "camera → prediction → signal control" | **not supported** |

## 6a. Safety (audit of 2026-10-16)

`python scripts/audit_safety.py` → `experiments/analysis/<timestamp>-safety/` (read-only; method and
limits in `src/evaluation/safety_audit.py`).

| Check | Evidence | Result | Status |
|---|---|---|---|
| Signal programs: no two conflicting links with priority green; a permissive green gives way | adapter states rebuilt from both network files with `build_phase_states`, plus the networks' own programs and `sumo/traffic_lights/*.add.xml`, against SUMO's junction conflict matrices: 75 states, 5 traffic lights | 0 problems. The only conflicting green pairs are the permissive left turns against the opposing through lanes (4 per green phase), and the left turn always gives way | verified (static) |
| Phase sequence, min / max green, yellow, all-red in what was run | 85 logs: 38 grid day-evaluation logs (28 of them behind documented results), 2 scenario-run logs, 45 video shadow logs; 1 522 319 signal changes | 0 violations. Greens 10–60 s, every yellow 3 s, every all-red 1 s; the longest red of a phase group 68 s, exactly the design bound (3 + 1 + 60 + 3 + 1); 3 454 greens ended by max green in the day evaluations | verified **for the logged runs only** |
| The same for every documented run | per-run logs exist for **28 of 609** documented runs: the two local grid test-week runs. Cloud runs and per-run folders that were not kept have none | not checkable for 581 runs (single-intersection test and validation weeks, all scenario comparisons, the first grid test run, all 280 emergency runs) | **not verifiable** from existing evidence |
| Emergency extension (green up to 90 s only under a hold) | no log contains an emergency hold | covered by unit tests only | not verified from runs |
| Teleports (gridlock hidden by SUMO removing stuck vehicles) and collisions | 50 result files: none records them | cannot be ruled out for any existing result. Counted from now on (`teleports`, `colliding_vehicles`, `emergency_stops`; day evaluations write them to `runs.csv`) | **not verifiable** for existing results |
| Starvation | fairness relies on max green: the adaptive rule `max_red_wait` (90 s) can only fire during an emergency hold, because red is bounded at 68 s by the max green | by design; consistent with the logs (longest red 68 s) | verified for the logged runs |

So the claim is: the safety layer enforces minimum / maximum green, yellow and all-red **by
construction**, and every recorded run obeyed it. It is **not** shown that no run gridlocked or had a
collision, and SUMO's own displayed signal states were never logged. Only two phase groups,
permissive left turns and no pedestrian phases are modelled, and SUMO checks collisions on lanes,
not inside junctions, by default.

## 7. Validity issues found on 2026-10-16

1. **Scenario clock.**
   * Scenario runs, including every emergency experiment and the grid scenario table, start at
     `SIM_EPOCH` = Thursday 2026-01-01 00:00 (`src/simulation/traci_adapter.py:22`).
   * The forecaster's calendar features (`src/prediction/features.py`: day of week, minute of day)
     therefore describe Thursday around midnight, outside its 06:00–22:00 training range, whatever
     demand the scenario has.
   * Day evaluations start each run at that day's 06:00 (`demand.start`) and are not affected.
   * The size of the effect is not measured. Predictive results from scenario runs are confounded;
     with priority off, predictive vs adaptive ranges from −17.8 % (I) to +5.4 % (F)
     (`emergency-off-predictive-vs-adaptive`).
   * Priority on vs off is compared within one controller and shares the confound.
2. **Test-week reuse.**
   * The same 7 test days (2026-03-30 … 04-05) were used by 5 evaluation runs (`20261007-135433`,
     `-170357`, `-185805-grid`, `20261009-221003-grid`, `20261010-014635-grid`). The docs report
     180 values from them, and this ledger tabulates 98 metric comparisons on them.
   * No parameter was found to be tuned on them: the weight was tuned on the validation week, RL
     checkpoints on two validation days, model selection on validation skill.
   * But the week is no longer an untouched test set. Confirmatory claims need fresh days: the plan
     for them is `docs/preregistration.md` (analysis in `configs/analysis/confirmation.yaml`).
3. **Environment drift:** see section 2 (+0.4 %, cloud vs local).
4. **Weight tuning with in-sample forecasts.**
   * The predictive weight 0.25 was chosen on the validation week with `random_forest_v1`, which
     was refitted on train **+ validation** (`models/prediction/random_forest_v1/metadata.json`,
     `fitted_on`).
   * The forecasts during tuning were therefore partly in-sample.
   * The test week is unaffected; the effect on the chosen weight is not measured.
5. **Missing weights.** The closed-loop results with `random_forest_v1`, `random_forest_grid_v1`
   and `random_forest_grid_local_v1` cannot be re-run bit for bit. Retrained models use the same
   recipe, but are different files.
6. **Small samples and many comparisons.**
   * 3 seeds per scenario, 5 per emergency experiment, 7 days per split.
   * About 260 metric comparisons are tabulated, so some secondary "significant" results are
     expected by chance.
   * Average waiting time is the primary metric; every other metric is exploratory.
7. **Development minute = test minute** for vision (section 5).
   * The held-out frames (cam_5 9901–17 999) were verified untouched by every run (highest frame
     processed: 9900).
   * Since 2026-10-16 the pipeline refuses them before decoding (`configs/heldout/guard.yaml`) unless
     a committed release names the frozen labels.

## 8. Corrections made on 2026-10-16

| File | Before | After |
|---|---|---|
| `docs/experiments.md` §3.2 | avg wait −0.14 s (−2.2 %) | −2.1 % (−2.14 %; −2.2 % came from the rounded means) |
| `docs/vision.md` §6.1, `docs/PROJECT_HANDOFF.md` validation table | first run: 76 unassigned | 77 (runs `…155052`, `…162951`) |
| `docs/experiments.md` §2 | "clearly worse on maximum queue" | worse in 3 of 3 seeds, not statistically established |
| `docs/experiments.md` §4.2 | RL "clearly behind" predictive | behind on average (+5 … +7.5 %), not established |
| `docs/experiments.md` §5.1 | sensing "25–35 % better than both fixed plans" | 20–35 % (26–35 % vs `fixed_tuned`, 20–29 % vs `fixed_coordinated`) |
| `docs/experiments.md` §5.4, §5.5, §5.6; `docs/ai.md` §10; `docs/rl.md` §7 | – | intervals added; 10.14 / 10.21 marked as LSTM vs RF with adaptive at 10.17; worst-approach cost marked as established; "fairest" qualified |
| `docs/experiments.md` Limitations | "no confidence intervals or significance tests yet" | pointer to this ledger; validity notes added |
| `README.md` | prediction "~2 %"; vision "5–10 frames/s" | ~2 %, not statistically established (CI −4.9 … +0.6 %); about 4–12 frames/s depending on load |
| `PROJECT_SPEC.md` §0, `docs/PROJECT_HANDOFF.md` | MARL "fairest controller" | qualified; pointer to this ledger |

No result file (`runs.csv`, `summary.md`, `report.md`, `metadata.json`, run folders) was changed.

## 8a. Pre-registered confirmation on fresh days (2026-10-17)

The plan in `docs/preregistration.md` (frozen at `80a571b`) was run once on Colab at `22c9c55`:
* 70 of 70 day-runs, 0 failed;
* environment check equal to the committed local results to every digit;
* deviations listed in the pre-registration.

Files: `experiments/confirmation/`:
* merged `runs.csv` per set;
* `analysis/20261017T111647Z/` with `paired/`, `safety/`, `forecast-single/`, `forecast-grid/`;
* `manifests/` (environment of every stage and day).

The paired table was reproduced locally from the merged files. Synthetic SUMO demand, as everywhere else.

**Control (A4), mean waiting time.** Δ = candidate − baseline; the interval is the 95 % paired t-interval.

| Id | Comparison | Days | Δ | 95 % CI | Lower on | Verdict |
|---|---|---:|---:|---|---:|---|
| **P1** | single: predictive vs adaptive | 28 | **−2.9 %** | −4.4 … −1.3 % | 24 | **superior, practically significant** |
| **P2** | grid: predictive (LSTM) vs adaptive | 14 | −0.2 % | −1.2 … +0.9 % | 7 | **equivalent within ±2 %** |
| S1 | single: adaptive vs `fixed_tuned` | 28 | −34.0 % | −40.2 … −27.7 % | 28 | superior, practically significant |
| S2 | grid: adaptive vs `fixed_tuned` | 14 | −29.8 % | −34.7 … −24.8 % | 14 | superior, practically significant |
| S3 | single ×1.25: predictive vs adaptive | 14 | +0.7 % | −1.7 … +3.2 % | 8 | inconclusive |
| S3 | single ×1.5: predictive vs adaptive | 14 | **+3.5 %** | +1.1 … +5.8 % | 4 | **inferior, practically significant** |

**Notes on P1 and S3.**
* P1 meets the pre-registered rule: the interval is below 0 and the mean is beyond −2 %. Its upper end
  (−1.3 %) lies inside the ±2 % margin, so a true gain somewhat below 2 % is not excluded.
* S3: ×1.5 demand is outside the forecaster's training range.

**Exploratory** (predictive vs adaptive, no adjustment for multiple comparisons):

| Metric | Single | Grid |
|---|---|---|
| worst-direction wait | **+6.1 %**, CI +2.6 … +9.5 (inferior) | **+9.4 %**, CI +7.7 … +11.0 (inferior) |
| maximum queue | +9.7 % (inferior) | −2.0 % (inconclusive) |
| PM peak wait | −4.9 % (superior) | −3.9 % (superior) |
| longest single vehicle wait | −11.3 % (superior) | +1.7 % (inconclusive) |
| travel time | −0.8 % (equivalent in practice) | −0.5 % (equivalent in practice) |

* Grid incident windows: 2 days, so not interpretable.
* The fairness cost seen on the test week (section 2) **replicates on both networks**.

**Safety** (`safety/safety_audit.md`):
* 182 of 182 runs have signal logs: 3.02 million signal changes, **0 violations** of min / max green,
  yellow, all-red or the 68 s red bound;
* 75 signal states with 0 conflicting priority greens;
* teleports, colliding vehicles and emergency stops are **0 in every run**.

**Forecasting (A5)**, MAE of the 5-minute arrival forecast on the fresh histories. Rule: *better* =
at least 3 % lower and the day-bootstrap interval below 0.

| Id | Comparison | Δ MAE | 95 % interval | Verdict |
|---|---|---:|---|---|
| **F1** | `random_forest_v3` vs its historical average (single) | −5.6 % | −7.8 … −3.6 % | **better** |
| **F2** | `lstm_grid_v1` vs its historical average (grid) | −3.5 % | −5.2 … −1.8 % | **better** (just above the 3 % bar) |
| F3 | `random_forest_grid_v2` vs the historical average | −1.6 % | −3.2 … −0.3 % | not better |
| F3 | LSTM vs `random_forest_grid_v2` | −1.8 % | −2.3 … −1.4 % | not better |
| F3 | every model vs persistence | −21 … −23 % | all below 0 | better |

## 8b. Second pre-registered confirmation: the surge variant (2026-10-18)

The plan in `docs/preregistration2.md` (frozen at `c3e1976`) was run once on Colab at `07e4594`:
* 49 of 49 day-runs (28 single, 14 single ×1.5, 7 grid), 0 failed, on days never used before
  (2026-05-11 … 06-07);
* environment check (2026-04-06) equal to confirmation 1 to every digit, each of the three times it ran;
* two runtime stops; deviations listed in the pre-registration.

Files: `experiments/confirmation2/`:
* merged `runs.csv` per set;
* `analysis/20261018T221332Z/` with `verdicts.md`, `paired/`, `safety/`;
* `manifests/`.

The paired table was reproduced locally from the merged files (38 comparisons, largest difference
9 × 10⁻¹⁶). Synthetic SUMO demand, as everywhere else.

**Primary.** Surge = `predictive(w=0.25,h=5)@i1_surge`, the winner of the I4 tuning
(`experiments/tuning/`). The claim needs both Q1 and Q2.

| Id | Single, 28 days: surge vs adaptive | Δ | 95 % CI | Lower on | Verdict | Passes |
|---|---|---:|---|---:|---|---|
| **Q1** | mean waiting time | −0.0 % | −2.2 … +2.1 % | 15 | inconclusive | **no** |
| **Q2** | worst-direction mean wait | +0.5 % | −2.8 … +3.7 % | 13 | inconclusive | **no** |

**Claim not confirmed.** On fresh days the surge variant performs like adaptive control. The −2.1 % it
showed on the validation week did not carry over.

**Secondary and exploratory** (no adjustment for multiple comparisons). `@baseline` is the controller
confirmed in section 8a.

| Id | Set | Comparison | Mean wait | Worst-direction wait |
|---|---|---|---|---|
| Q3 | single | surge vs `@baseline` | +3.8 %, CI +1.8 … +5.7 (inferior) | −2.2 %, CI −4.4 … −0.1 (superior) |
| **R** | single | `@baseline` vs adaptive | **−3.7 %**, CI −5.3 … −2.0 (superior) | +2.8 %, CI −1.3 … +6.8 (inconclusive) |
| S | ×1.5 | surge vs adaptive | +0.4 %, CI −1.5 … +2.3 (inconclusive) | −0.8 %, CI −3.1 … +1.5 (inconclusive) |
| S | ×1.5 | surge vs `@baseline` | −2.6 %, CI −5.0 … −0.3 (superior) | −3.4 %, CI −6.2 … −0.5 (superior) |
| X | grid, 7 days | surge vs adaptive | +0.4 %, CI −0.9 … +1.7 (equivalent) | −0.2 %, CI −3.5 … +3.1 (inconclusive) |
| X | grid, 7 days | `@baseline` vs adaptive | −0.1 %, CI −2.3 … +2.2 (inconclusive) | **+12.4 %**, CI +8.4 … +16.5 (inferior) |
| X | grid, 7 days | surge vs `@baseline` | +0.5 %, CI −1.8 … +2.7 (inconclusive) | −11.3 %, CI −14.5 … −8.1 (superior) |

* **R replicates P1** of section 8a on 28 new days: the confirmed controller lowers the mean wait
  against adaptive control (−3.7 % here, −2.9 % there).
* **The worst-direction cost:**
  * single: +2.8 % here, with an interval that includes 0 (section 8a: +6.1 %);
  * grid: +12.4 %, which replicates section 8a (+9.4 %).
* **The surge variant** removes most of that cost and the mean-wait gain with it. On every set it stays
  within a few percent of adaptive control.
* **×1.5 demand:** mean wait 44.73 s for `@baseline` and 43.37 s for adaptive (+3.1 %; this comparison
  was not planned, so no interval). It points the same way as S3 in section 8a.

**Safety** (`safety/safety_audit.md`):
* 147 of 147 runs have signal logs: 2.21 million signal changes, **0 violations**;
* 75 signal states with 0 conflicting priority greens;
* teleports, colliding vehicles and emergency stops are **0 in every run**.

## 9. What can and cannot be claimed today

**Can be claimed** (synthetic SUMO demand):
* sensing (adaptive) control beats fixed-time control, including a Webster plan, by about 30–40 %
  in average wait, on every test day; replicated on fresh days (−34 % single, −30 % grid, section 8a);
* on the single intersection, forecast-assisted control lowers the mean wait against adaptive control
  by about 3 % on fresh days (−2.9 %, CI −4.4 … −1.3 %, pre-registered P1), and again on a second set of
  28 fresh days (−3.7 %, CI −5.3 … −2.0 %, secondary R of section 8b);
* on the 2×2 grid it makes no practical difference (within ±2 %, P2);
* under 1.5× demand it is worse (+3.5 %);
* on both networks it lengthens the worst-served direction's wait (+6 % / +9 % in section 8a; on the
  second set +2.8 % with an interval that includes 0 / +12.4 %);
* the surge variant chosen by the I4 tuning does **not** improve on adaptive control on fresh days
  (Q1 −0.0 %, CI −2.2 … +2.1 %; claim not confirmed, section 8b). It gives up the mean-wait gain for a
  smaller worst-direction cost;
* the random-forest and LSTM forecasters beat the historical averages stored with them on fresh days
  (−5.6 % / −3.5 % 5-minute arrival error);
* emergency priority shortens emergency-vehicle travel times without changing anything when no
  emergency vehicle is present;
* the safety layer enforces minimum / maximum green, yellow and all-red by construction. The 28
  documented runs with signal logs and all 182 + 147 confirmation runs obeyed it without exception, with
  0 teleports, collisions or emergency stops in the confirmation runs (sections 6a, 8a, 8b). The other
  581 documented runs cannot be checked from the existing files.

**Must be stated as unresolved:**
* whether prediction helps in congestion; under the stress demand it did not;
* whether a forecast-assisted controller can keep the mean-wait gain without the worst-direction cost;
  the surge variant removed both;
* whether any ML forecaster beats the calendar average by more than a few percent (F2 passed the 3 %
  bar narrowly, F3 did not).

**Must not be claimed:**
* vision counting accuracy on unseen video;
* camera state accuracy;
* any end-to-end camera-to-control result;
* real-world performance.
