# Paired comparisons

Generated 2026-10-16 15:12 UTC from git `e95b73098d4312de150fa1f5ec8b2aa690f8ff95` (with uncommitted changes to tracked files); spec `configs/analysis/paired_comparisons.yaml` (sha256 4ef4cfc4237b…).

All data is SYNTHETIC / SIMULATED (SUMO).

Decision interval: 95 % paired t-interval. Check: bootstrap over whole pairing units (10000 resamples, seed 20261016, percentile; indicative only below 10 units). Wilcoxon signed-rank (exact up to 25 non-zero differences without ties) and sign test, zero differences dropped. d_z = mean / SD of the differences. Smallest effect of practical interest: ±2 % of the baseline mean.

Small samples: with 3 pairs the exact tests cannot go below p = 0.25, with 5 pairs below 0.0625 and with 7 pairs below 0.016, so only the t-interval can exclude 0 there. When every pair has the same difference, the t-interval has zero width; that says nothing about the variability of a new sample.

Δ = candidate − baseline (negative = candidate lower); Δ % = mean Δ / baseline mean. Verdicts: *superior* / *inferior* = the decision interval excludes 0; *practically significant* = also |mean Δ| ≥ 2 %; *within the margin* = statistically different but by less than 2 %; *equivalent* = the interval contains 0 and lies inside ±2 %; *inconclusive* = the interval contains 0 and reaches beyond the margin. † = the bootstrap interval gives a different verdict. ‡ = the whole interval lies beyond the margin.

## Reproduction of documented values

All 449 documented values checked were reproduced.

## Single intersection, test week: predictive (w 0.25, h 5) vs adaptive

`single-test-predictive-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §3.2, docs/rl.md §5.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 6.44 | 6.30 | -0.14 | -2.1 | -4.9 … +0.6 | -4.2 … -0.2 | 0.156 | 0.453 | -0.73 | 5/7 | inconclusive† |
| avg_queue_length | 7 | 2.57 | 2.50 | -0.06 | -2.5 | -5.7 … +0.7 | -4.9 … -0.3 | 0.109 | 0.125 | -0.72 | 6/7 | inconclusive† |
| max_queue_length | 7 | 21.29 | 22.57 | +1.29 | +6.0 | -11.1 … +23.2 | -5.4 … +19.5 | 0.610 | 1.000 | 0.33 | 3/7 | inconclusive |
| worst_direction_avg_wait | 7 | 7.18 | 7.66 | +0.48 | +6.7 | -5.7 … +19.0 | -0.4 … +16.9 | 0.219 | 0.453 | 0.50 | 2/7 | inconclusive |
| avg_travel_time | 7 | 59.70 | 59.22 | -0.48 | -0.8 | -1.6 … -0.0 | -1.4 … -0.3 | 0.016 | 0.016 | -0.98 | 7/7 | superior, but within ±2 % (practically equivalent) |
| avg_stops | 7 | 0.81 | 0.77 | -0.04 | -4.6 | -9.0 … -0.3 | -7.8 … -1.5 | 0.031 | 0.125 | -0.99 | 6/7 | superior, practically significant |
| fairness_jain_wait | 7 | 0.99 | 0.98 | -0.00 | -0.3 | -1.8 … +1.1 | -1.5 … +0.5 | 1.000 | 1.000 | -0.21 | 4/7 | equivalent within ±2 % |
| am_peak_avg_waiting_time | 7 | 7.28 | 7.38 | +0.10 | +1.4 | -4.6 … +7.4 | -2.6 … +6.2 | 1.000 | 1.000 | 0.22 | 4/7 | inconclusive |
| pm_peak_avg_waiting_time | 7 | 8.54 | 8.23 | -0.31 | -3.6 | -9.6 … +2.4 | -8.6 … -0.2 | 0.109 | 0.453 | -0.55 | 5/7 | inconclusive† |
| incident_avg_waiting_time | 3 | 14.07 | 11.81 | -2.26 | -16.1 | -43.8 … +11.7 | -27.6 … -5.3 | 0.250 | 0.250 | -1.44 | 3/3 | inconclusive† |
| incident_max_queue | 3 | 20.67 | 16.67 | -4.00 | -19.4 | -40.2 … +1.5 | -29.0 … -14.5 | 0.102 | 0.250 | -2.31 | 3/3 | inconclusive† |

## Single intersection, test week: adaptive vs fixed_tuned (hourly Webster)

`single-test-adaptive-vs-fixed-tuned`; candidate `controller=adaptive` vs baseline `controller=fixed_tuned`; paired by day; documented in docs/experiments.md §3.2-3.3.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.67 | 6.44 | -4.24 | -39.7 | -58.5 … -20.9 | -53.5 … -26.2 | 0.016 | 0.016 | -1.95 | 7/7 | superior, practically significant‡ |
| avg_queue_length | 7 | 4.37 | 2.57 | -1.80 | -41.2 | -66.2 … -16.3 | -59.3 … -23.1 | 0.016 | 0.016 | -1.53 | 7/7 | superior, practically significant‡ |
| max_queue_length | 7 | 32.86 | 21.29 | -11.57 | -35.2 | -55.2 … -15.3 | -48.7 … -20.4 | 0.016 | 0.016 | -1.63 | 7/7 | superior, practically significant‡ |
| avg_travel_time | 7 | 65.96 | 59.70 | -6.27 | -9.5 | -15.3 … -3.7 | -13.7 … -5.4 | 0.016 | 0.016 | -1.53 | 7/7 | superior, practically significant‡ |
| worst_direction_avg_wait | 7 | 15.46 | 7.18 | -8.28 | -53.6 | -88.8 … -18.4 | -79.5 … -28.5 | 0.016 | 0.016 | -1.41 | 7/7 | superior, practically significant‡ |

## Single intersection, test week: adaptive vs fixed (30/30)

`single-test-adaptive-vs-fixed`; candidate `controller=adaptive` vs baseline `controller=fixed`; paired by day; documented in docs/experiments.md §3.2.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 19.63 | 6.44 | -13.19 | -67.2 | -109.3 … -25.1 | -99.6 … -40.4 | 0.016 | 0.016 | -1.48 | 7/7 | superior, practically significant‡ |
| avg_travel_time | 7 | 76.21 | 59.70 | -16.51 | -21.7 | -37.7 … -5.6 | -34.2 … -11.7 | 0.016 | 0.016 | -1.25 | 7/7 | superior, practically significant‡ |

## Single intersection, test week: rl (ppo_v2) vs adaptive

`single-test-rl-vs-adaptive`; candidate `controller=rl` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §4.1, docs/rl.md §5.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 6.44 | 6.77 | +0.34 | +5.2 | -4.9 … +15.4 | -1.7 … +13.0 | 0.297 | 0.453 | 0.48 | 2/7 | inconclusive |
| worst_direction_avg_wait | 7 | 7.18 | 9.29 | +2.11 | +29.4 | -13.0 … +71.8 | +2.5 … +63.8 | 0.078 | 0.125 | 0.64 | 1/7 | inconclusive† |
| pm_peak_avg_waiting_time | 7 | 8.54 | 8.00 | -0.53 | -6.3 | -14.5 … +1.9 | -12.7 … -1.0 | 0.078 | 0.453 | -0.71 | 5/7 | inconclusive† |
| incident_avg_waiting_time | 3 | 14.07 | 24.57 | +10.49 | +74.6 | -121.0 … +270.1 | +2.1 … +158.3 | 0.250 | 0.250 | 0.95 | 0/3 | inconclusive† |

## Single intersection, test week: rl_pred (ppo_pred_v1) vs adaptive

`single-test-rl-pred-vs-adaptive`; candidate `controller=rl_pred` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §4.1, docs/rl.md §5.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 6.44 | 6.62 | +0.18 | +2.8 | -7.5 … +13.1 | -4.4 … +10.6 | 0.469 | 0.453 | 0.25 | 2/7 | inconclusive |
| worst_direction_avg_wait | 7 | 7.18 | 8.74 | +1.56 | +21.7 | -15.8 … +59.2 | -3.0 … +51.0 | 0.297 | 0.453 | 0.53 | 2/7 | inconclusive |
| pm_peak_avg_waiting_time | 7 | 8.54 | 7.94 | -0.60 | -7.1 | -18.4 … +4.3 | -15.8 … +0.2 | 0.297 | 1.000 | -0.58 | 4/7 | inconclusive |
| incident_avg_waiting_time | 3 | 14.07 | 23.25 | +9.18 | +65.2 | -128.0 … +258.4 | -4.8 … +149.0 | 0.500 | 1.000 | 0.84 | 1/3 | inconclusive |

## Single intersection, test week: predictive vs fixed_tuned

`single-test-predictive-vs-fixed-tuned`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=fixed_tuned`; paired by day; documented in docs/experiments.md §3.3 ("both sensing controllers clearly beat both fixed-time plans").

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.67 | 6.30 | -4.38 | -41.0 | -60.6 … -21.4 | -55.5 … -27.0 | 0.016 | 0.016 | -1.93 | 7/7 | superior, practically significant‡ |

## Single intersection, test week: rl and rl_pred vs predictive

`single-test-rl-vs-predictive`; candidate `controller per group` vs baseline `controller=predictive(w=0.25,h=5)`; paired by day; documented in docs/experiments.md §4.2 ("clearly behind the hand-designed predictive controller").

Seeds identical in every pair: yes.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rl | avg_waiting_time | 7 | 6.30 | 6.77 | +0.47 | +7.5 | -5.1 … +20.1 | -1.2 … +17.2 | 0.469 | 0.453 | 0.55 | 2/7 | inconclusive |
| rl | worst_direction_avg_wait | 7 | 7.66 | 9.29 | +1.63 | +21.3 | -24.6 … +67.3 | -8.1 … +58.5 | 0.688 | 1.000 | 0.43 | 3/7 | inconclusive |
| rl_pred | avg_waiting_time | 7 | 6.30 | 6.62 | +0.32 | +5.0 | -7.6 … +17.7 | -4.2 … +14.8 | 0.469 | 0.453 | 0.37 | 2/7 | inconclusive |
| rl_pred | worst_direction_avg_wait | 7 | 7.66 | 8.74 | +1.08 | +14.1 | -28.5 … +56.7 | -14.8 … +47.7 | 0.812 | 1.000 | 0.31 | 4/7 | inconclusive |

## Reproducibility: adaptive, same days and seeds, two cloud runs (07 Oct, 13:54 and 17:03)

`single-repro-adaptive-two-cloud-runs`; candidate `controller=adaptive` vs baseline `controller=adaptive`; paired by day; documented in docs/evidence.md (new).

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 6.44 | 6.44 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/7 | identical |

## Validation week: predictive with weight 0 (h 5) vs adaptive (implementation check)

`single-val-weight-0-h5-vs-adaptive`; candidate `controller=predictive(w=0,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §3.1.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 7.64 | 7.64 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/7 | identical |

## Validation week: predictive with weight 0 (h 15) vs adaptive (implementation check)

`single-val-weight-0-h15-vs-adaptive`; candidate `controller=predictive(w=0,h=15)` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §3.1.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 7.64 | 7.64 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/7 | identical |

## Validation week: selected predictive (w 0.25, h 5) vs adaptive (the tuning data)

`single-val-selected-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §3.1.

Seeds identical in every pair: yes.

Note: These are the days the weight was selected on, with random_forest_v1 fitted on train + this validation week. Not an independent result.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 7.64 | 7.36 | -0.29 | -3.8 | -9.7 … +2.1 | -8.6 … -0.7 | 0.047 | 0.125 | -0.59 | 6/7 | inconclusive† |

## Single intersection, scenarios (TraCI run): adaptive vs fixed (30/30)

`single-scenarios-adaptive-vs-fixed`; candidate `controller=adaptive` vs baseline `controller=fixed`; paired by seed; documented in docs/experiments.md §1.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abnormal | avg_waiting_time | 3 | 9.82 | 5.14 | -4.68 | -47.6 | -78.4 … -16.8 | -61.9 … -40.0 | 0.250 | 0.250 | -3.84 | 3/3 | superior, practically significant‡ |
| abnormal | avg_travel_time | 3 | 61.75 | 57.59 | -4.16 | -6.7 | -13.9 … +0.4 | -10.0 … -4.6 | 0.250 | 0.250 | -2.35 | 3/3 | inconclusive† |
| asymmetric | avg_waiting_time | 3 | 10.42 | 4.96 | -5.47 | -52.4 | -67.8 … -37.0 | -58.6 … -46.2 | 0.250 | 0.250 | -8.46 | 3/3 | superior, practically significant‡ |
| asymmetric | avg_travel_time | 3 | 63.45 | 57.61 | -5.84 | -9.2 | -12.1 … -6.3 | -10.3 … -8.0 | 0.250 | 0.250 | -7.88 | 3/3 | superior, practically significant‡ |
| evening_peak | avg_waiting_time | 3 | 85.09 | 12.99 | -72.09 | -84.7 | -99.2 … -70.3 | -91.2 … -80.0 | 0.250 | 0.250 | -14.54 | 3/3 | superior, practically significant‡ |
| evening_peak | avg_travel_time | 3 | 169.09 | 69.42 | -99.67 | -58.9 | -70.9 … -47.0 | -64.4 … -55.3 | 0.250 | 0.250 | -12.23 | 3/3 | superior, practically significant‡ |
| morning_peak | avg_waiting_time | 3 | 11.06 | 6.24 | -4.83 | -43.6 | -63.5 … -23.8 | -48.4 … -34.4 | 0.250 | 0.250 | -5.45 | 3/3 | superior, practically significant‡ |
| morning_peak | avg_travel_time | 3 | 64.24 | 59.49 | -4.75 | -7.4 | -11.5 … -3.3 | -8.4 … -5.5 | 0.250 | 0.250 | -4.44 | 3/3 | superior, practically significant‡ |
| normal | avg_waiting_time | 3 | 9.26 | 3.99 | -5.27 | -56.9 | -70.5 … -43.3 | -62.4 … -51.5 | 0.250 | 0.250 | -10.39 | 3/3 | superior, practically significant‡ |
| normal | avg_travel_time | 3 | 60.57 | 55.29 | -5.28 | -8.7 | -11.1 … -6.4 | -9.8 … -7.9 | 0.250 | 0.250 | -9.20 | 3/3 | superior, practically significant‡ |
| weekend | avg_waiting_time | 3 | 9.09 | 3.23 | -5.86 | -64.5 | -91.2 … -37.8 | -75.6 … -54.2 | 0.250 | 0.250 | -6.00 | 3/3 | superior, practically significant‡ |
| weekend | avg_travel_time | 3 | 59.99 | 53.66 | -6.33 | -10.5 | -15.7 … -5.4 | -12.7 … -8.6 | 0.250 | 0.250 | -5.12 | 3/3 | superior, practically significant‡ |

## Single intersection, scenarios (libsumo run): adaptive vs fixed_tuned (Webster)

`single-scenarios-adaptive-vs-fixed-tuned`; candidate `controller=adaptive` vs baseline `controller=fixed_tuned`; paired by seed; documented in docs/experiments.md §2.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abnormal | avg_waiting_time | 3 | 5.76 | 5.14 | -0.62 | -10.7 | -54.8 … +33.4 | -29.9 … +5.2 | 0.500 | 1.000 | -0.60 | 2/3 | inconclusive |
| abnormal | max_queue_length | 3 | 9.33 | 14.00 | +4.67 | +50.0 | -84.0 … +184.0 | +0.0 … +107.1 | 0.500 | 0.500 | 0.93 | 0/3 | inconclusive |
| abnormal | avg_travel_time | 3 | 57.50 | 57.59 | +0.09 | +0.2 | -6.8 … +7.1 | -2.9 … +2.6 | 1.000 | 1.000 | 0.06 | 1/3 | inconclusive |
| asymmetric | avg_waiting_time | 3 | 5.10 | 4.96 | -0.14 | -2.8 | -6.3 … +0.8 | -4.4 … -1.6 | 0.250 | 0.250 | -1.91 | 3/3 | inconclusive† |
| asymmetric | max_queue_length | 3 | 8.67 | 13.33 | +4.67 | +53.8 | -5.8 … +113.5 | +34.6 … +80.8 | 0.250 | 0.250 | 2.24 | 0/3 | inconclusive† |
| asymmetric | avg_travel_time | 3 | 56.88 | 57.61 | +0.72 | +1.3 | +0.3 … +2.2 | +0.8 … +1.6 | 0.250 | 0.250 | 3.23 | 0/3 | inferior, practical size not established† |
| evening_peak | avg_waiting_time | 3 | 17.88 | 12.99 | -4.89 | -27.3 | -96.4 … +41.7 | -54.8 … +0.8 | 0.500 | 1.000 | -0.98 | 2/3 | inconclusive |
| evening_peak | max_queue_length | 3 | 21.33 | 16.33 | -5.00 | -23.4 | -70.0 … +23.1 | -42.2 … -4.7 | 0.250 | 0.250 | -1.25 | 3/3 | inconclusive† |
| evening_peak | avg_travel_time | 3 | 77.89 | 69.42 | -8.47 | -10.9 | -39.7 … +17.9 | -22.9 … +0.3 | 0.500 | 1.000 | -0.94 | 2/3 | inconclusive |
| morning_peak | avg_waiting_time | 3 | 8.25 | 6.24 | -2.01 | -24.4 | -28.6 … -20.1 | -26.3 … -23.0 | 0.250 | 0.250 | -14.20 | 3/3 | superior, practically significant‡ |
| morning_peak | max_queue_length | 3 | 15.33 | 13.33 | -2.00 | -13.0 | -55.9 … +29.8 | -32.6 … +0.0 | 0.500 | 0.500 | -0.76 | 2/3 | inconclusive |
| morning_peak | avg_travel_time | 3 | 61.47 | 59.49 | -1.98 | -3.2 | -3.8 … -2.6 | -3.5 … -3.1 | 0.250 | 0.250 | -13.98 | 3/3 | superior, practically significant‡ |
| normal | avg_waiting_time | 3 | 5.54 | 3.99 | -1.55 | -28.0 | -45.8 … -10.2 | -35.6 … -21.4 | 0.250 | 0.250 | -3.90 | 3/3 | superior, practically significant‡ |
| normal | max_queue_length | 3 | 5.33 | 4.67 | -0.67 | -12.5 | -39.4 … +14.4 | -18.8 … +0.0 | 0.157 | 0.500 | -1.15 | 2/3 | inconclusive |
| normal | avg_travel_time | 3 | 56.88 | 55.29 | -1.58 | -2.8 | -5.2 … -0.4 | -3.8 … -1.9 | 0.250 | 0.250 | -2.88 | 3/3 | superior, practically significant |
| weekend | avg_waiting_time | 3 | 5.76 | 3.23 | -2.53 | -43.9 | -47.7 … -40.2 | -45.6 … -42.6 | 0.250 | 0.250 | -28.95 | 3/3 | superior, practically significant‡ |
| weekend | max_queue_length | 3 | 3.67 | 2.67 | -1.00 | -27.3 | -144.6 … +90.1 | -54.5 … +27.3 | 0.276 | 1.000 | -0.58 | 2/3 | inconclusive |
| weekend | avg_travel_time | 3 | 56.73 | 53.66 | -3.07 | -5.4 | -6.9 … -4.0 | -6.0 … -4.9 | 0.250 | 0.250 | -9.25 | 3/3 | superior, practically significant‡ |

## Grid, test week (cloud run): every controller vs adaptive

`grid-test-cloud-vs-adaptive`; candidate `controller per group` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §5.2.

Seeds identical in every pair: yes.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fixed_tuned | avg_waiting_time | 7 | 10.13 | 14.35 | +4.23 | +41.8 | +38.9 … +44.6 | +39.7 … +43.9 | 0.016 | 0.016 | 13.44 | 0/7 | inferior, practically significant‡ |
| fixed_tuned | avg_queue_length | 7 | 5.24 | 7.42 | +2.18 | +41.7 | +33.0 … +50.4 | +34.6 … +47.1 | 0.016 | 0.016 | 4.44 | 0/7 | inferior, practically significant‡ |
| fixed_tuned | max_queue_length | 7 | 15.43 | 22.43 | +7.00 | +45.4 | +19.9 … +70.8 | +25.9 … +63.9 | 0.018 | 0.016 | 1.65 | 0/7 | inferior, practically significant‡ |
| fixed_tuned | avg_travel_time | 7 | 92.59 | 97.15 | +4.56 | +4.9 | +4.4 … +5.5 | +4.5 … +5.3 | 0.016 | 0.016 | 8.38 | 0/7 | inferior, practically significant‡ |
| fixed_tuned | am_peak_avg_waiting_time | 7 | 11.46 | 17.69 | +6.22 | +54.3 | +46.5 … +62.1 | +49.4 … +60.7 | 0.016 | 0.016 | 6.41 | 0/7 | inferior, practically significant‡ |
| fixed_tuned | pm_peak_avg_waiting_time | 7 | 11.50 | 14.79 | +3.28 | +28.5 | +23.3 … +33.8 | +24.9 … +32.5 | 0.016 | 0.016 | 5.00 | 0/7 | inferior, practically significant‡ |
| fixed_tuned | worst_direction_avg_wait | 7 | 11.15 | 18.98 | +7.82 | +70.1 | +60.3 … +80.0 | +62.8 … +76.9 | 0.016 | 0.016 | 6.57 | 0/7 | inferior, practically significant‡ |
| fixed_tuned | fairness_jain_wait | 7 | 0.99 | 0.96 | -0.03 | -3.4 | -4.3 … -2.6 | -4.0 … -2.8 | 0.016 | 0.016 | -3.66 | 7/7 | inferior, practically significant‡ |
| fixed_coordinated | avg_waiting_time | 7 | 10.13 | 13.89 | +3.76 | +37.2 | +33.1 … +41.2 | +34.3 … +40.1 | 0.016 | 0.016 | 8.46 | 0/7 | inferior, practically significant‡ |
| fixed_coordinated | avg_queue_length | 7 | 5.24 | 7.17 | +1.93 | +36.9 | +27.2 … +46.6 | +29.7 … +43.8 | 0.016 | 0.016 | 3.52 | 0/7 | inferior, practically significant‡ |
| fixed_coordinated | max_queue_length | 7 | 15.43 | 26.00 | +10.57 | +68.5 | +9.5 … +127.5 | +28.7 … +113.9 | 0.016 | 0.016 | 1.07 | 0/7 | inferior, practically significant‡ |
| fixed_coordinated | avg_travel_time | 7 | 92.59 | 96.74 | +4.15 | +4.5 | +3.7 … +5.3 | +3.9 … +5.1 | 0.016 | 0.016 | 5.27 | 0/7 | inferior, practically significant‡ |
| fixed_coordinated | am_peak_avg_waiting_time | 7 | 11.46 | 17.36 | +5.90 | +51.4 | +34.4 … +68.5 | +40.0 … +63.9 | 0.016 | 0.016 | 2.79 | 0/7 | inferior, practically significant‡ |
| fixed_coordinated | pm_peak_avg_waiting_time | 7 | 11.50 | 14.42 | +2.92 | +25.4 | +20.6 … +30.2 | +22.1 … +29.2 | 0.016 | 0.016 | 4.86 | 0/7 | inferior, practically significant‡ |
| fixed_coordinated | worst_direction_avg_wait | 7 | 11.15 | 17.88 | +6.73 | +60.3 | +47.2 … +73.4 | +50.7 … +69.6 | 0.016 | 0.016 | 4.26 | 0/7 | inferior, practically significant‡ |
| fixed_coordinated | fairness_jain_wait | 7 | 0.99 | 0.96 | -0.03 | -3.1 | -5.0 … -1.2 | -4.5 … -1.8 | 0.016 | 0.016 | -1.50 | 7/7 | inferior, practically significant |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | avg_waiting_time | 7 | 10.13 | 10.16 | +0.03 | +0.3 | -1.8 … +2.4 | -1.2 … +1.9 | 0.812 | 1.000 | 0.14 | 4/7 | inconclusive† |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | avg_queue_length | 7 | 5.24 | 5.23 | -0.01 | -0.1 | -2.0 … +1.8 | -1.5 … +1.2 | 0.938 | 1.000 | -0.05 | 4/7 | inconclusive† |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | max_queue_length | 7 | 15.43 | 15.00 | -0.43 | -2.8 | -11.8 … +6.3 | -10.2 … +3.7 | 0.335 | 1.000 | -0.28 | 3/7 | inconclusive |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | avg_travel_time | 7 | 92.59 | 92.21 | -0.38 | -0.4 | -1.0 … +0.1 | -0.8 … -0.0 | 0.156 | 0.453 | -0.69 | 5/7 | equivalent within ±2 %† |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | am_peak_avg_waiting_time | 7 | 11.46 | 11.07 | -0.39 | -3.4 | -9.3 … +2.5 | -8.5 … +0.1 | 0.156 | 0.453 | -0.53 | 5/7 | inconclusive |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | pm_peak_avg_waiting_time | 7 | 11.50 | 11.21 | -0.29 | -2.5 | -6.3 … +1.3 | -5.5 … -0.1 | 0.219 | 0.453 | -0.61 | 5/7 | inconclusive† |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | worst_direction_avg_wait | 7 | 11.15 | 12.63 | +1.48 | +13.2 | +9.3 … +17.2 | +10.4 … +16.1 | 0.016 | 0.016 | 3.07 | 0/7 | inferior, practically significant‡ |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | fairness_jain_wait | 7 | 0.99 | 0.98 | -0.01 | -1.4 | -1.9 … -0.9 | -1.8 … -1.1 | 0.016 | 0.016 | -2.76 | 7/7 | inferior, but within ±2 % (practically equivalent) |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | avg_waiting_time | 7 | 10.13 | 10.17 | +0.05 | +0.4 | -1.7 … +2.6 | -1.1 … +2.0 | 0.812 | 1.000 | 0.19 | 3/7 | inconclusive |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | avg_queue_length | 7 | 5.24 | 5.24 | +0.00 | +0.0 | -1.8 … +1.8 | -1.3 … +1.3 | 1.000 | 1.000 | 0.00 | 3/7 | equivalent within ±2 % |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | max_queue_length | 7 | 15.43 | 14.71 | -0.71 | -4.6 | -14.2 … +5.0 | -12.0 … +0.9 | 0.257 | 0.625 | -0.45 | 3/7 | inconclusive |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | avg_travel_time | 7 | 92.59 | 92.23 | -0.37 | -0.4 | -0.9 … +0.1 | -0.8 … -0.0 | 0.109 | 0.453 | -0.69 | 5/7 | equivalent within ±2 %† |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | am_peak_avg_waiting_time | 7 | 11.46 | 11.12 | -0.35 | -3.0 | -6.3 … +0.2 | -5.6 … -0.7 | 0.078 | 0.453 | -0.86 | 5/7 | inconclusive† |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | pm_peak_avg_waiting_time | 7 | 11.50 | 11.29 | -0.21 | -1.9 | -5.6 … +1.8 | -4.6 … +0.7 | 0.375 | 1.000 | -0.47 | 4/7 | inconclusive |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | worst_direction_avg_wait | 7 | 11.15 | 12.70 | +1.54 | +13.8 | +9.6 … +18.0 | +10.7 … +16.9 | 0.016 | 0.016 | 3.06 | 0/7 | inferior, practically significant‡ |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | fairness_jain_wait | 7 | 0.99 | 0.98 | -0.01 | -1.5 | -2.0 … -0.9 | -1.8 … -1.1 | 0.016 | 0.016 | -2.65 | 7/7 | inferior, but within ±2 % (practically equivalent) |

## Grid, test week (cloud run): fixed_coordinated vs fixed_tuned

`grid-test-coordinated-vs-tuned`; candidate `controller=fixed_coordinated` vs baseline `controller=fixed_tuned`; paired by day; documented in docs/experiments.md §5.4 ("only 3 % over whole days").

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 14.35 | 13.89 | -0.46 | -3.2 | -6.2 … -0.2 | -5.4 … -1.0 | 0.047 | 0.125 | -1.00 | 6/7 | superior, practically significant |
| max_queue_length | 7 | 22.43 | 26.00 | +3.57 | +15.9 | -13.2 … +45.1 | +0.0 … +40.1 | 0.131 | 0.375 | 0.51 | 1/7 | inconclusive |

## Grid, test week (cloud run): predictive with vs without neighbour features

`grid-test-neighbours-vs-no-neighbours`; candidate `controller=predictive(w=0.25,h=5)[random_forest_grid_v1]` vs baseline `controller=predictive(w=0.25,h=5)[random_forest_grid_local_v1]`; paired by day; documented in docs/experiments.md §5.2.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.17 | 10.16 | -0.01 | -0.1 | -1.1 … +0.8 | -0.9 … +0.5 | 0.938 | 1.000 | -0.13 | 4/7 | equivalent within ±2 % |
| max_queue_length | 7 | 14.71 | 15.00 | +0.29 | +1.9 | -5.9 … +9.8 | -3.9 … +7.8 | 0.527 | 1.000 | 0.23 | 3/7 | inconclusive |

## Grid, test week (local run): predictive + LSTM vs adaptive

`grid-test-lstm-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)[lstm_grid_v1]` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §5.5, docs/ai.md §10.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.17 | 10.14 | -0.03 | -0.3 | -2.7 … +2.1 | -2.1 … +1.3 | 1.000 | 1.000 | -0.12 | 3/7 | inconclusive |
| avg_queue_length | 7 | 5.26 | 5.23 | -0.04 | -0.7 | -3.1 … +1.7 | -2.6 … +0.9 | 0.812 | 1.000 | -0.27 | 3/7 | inconclusive |
| avg_travel_time | 7 | 92.66 | 92.20 | -0.46 | -0.5 | -1.1 … +0.1 | -0.9 … -0.1 | 0.078 | 0.453 | -0.80 | 5/7 | equivalent within ±2 %† |
| am_peak_avg_waiting_time | 7 | 11.57 | 11.32 | -0.25 | -2.2 | -7.2 … +2.8 | -5.9 … +1.4 | 0.375 | 0.453 | -0.40 | 5/7 | inconclusive |
| pm_peak_avg_waiting_time | 7 | 11.58 | 11.16 | -0.42 | -3.7 | -9.2 … +1.9 | -8.1 … -0.3 | 0.156 | 0.453 | -0.61 | 5/7 | inconclusive† |
| worst_direction_avg_wait | 7 | 11.33 | 12.60 | +1.27 | +11.2 | +8.5 … +13.9 | +9.0 … +13.1 | 0.016 | 0.016 | 3.82 | 0/7 | inferior, practically significant‡ |

## Grid, test week (local run): predictive + random forest v2 vs adaptive

`grid-test-rf-v2-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)[random_forest_grid_v2]` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §5.5, docs/rl.md §7.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.17 | 10.21 | +0.04 | +0.4 | -2.2 … +3.0 | -1.5 … +2.3 | 0.688 | 0.453 | 0.15 | 2/7 | inconclusive |
| avg_travel_time | 7 | 92.66 | 92.29 | -0.38 | -0.4 | -1.0 … +0.2 | -0.8 … +0.0 | 0.219 | 0.453 | -0.64 | 5/7 | equivalent within ±2 % |
| worst_direction_avg_wait | 7 | 11.33 | 12.67 | +1.34 | +11.8 | +9.3 … +14.3 | +10.1 … +13.8 | 0.016 | 0.016 | 4.34 | 0/7 | inferior, practically significant‡ |

## Grid, test week (local run): predictive + LSTM vs predictive + random forest v2

`grid-test-lstm-vs-rf`; candidate `controller=predictive(w=0.25,h=5)[lstm_grid_v1]` vs baseline `controller=predictive(w=0.25,h=5)[random_forest_grid_v2]`; paired by day; documented in docs/experiments.md §5.5, docs/ai.md §10.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.21 | 10.14 | -0.07 | -0.7 | -1.8 … +0.4 | -1.5 … +0.2 | 0.219 | 0.453 | -0.57 | 5/7 | equivalent within ±2 % |
| avg_queue_length | 7 | 5.26 | 5.23 | -0.03 | -0.7 | -1.8 … +0.5 | -1.4 … +0.3 | 0.297 | 0.453 | -0.52 | 5/7 | equivalent within ±2 % |
| avg_travel_time | 7 | 92.29 | 92.20 | -0.08 | -0.1 | -0.3 … +0.1 | -0.2 … +0.1 | 0.375 | 0.453 | -0.44 | 5/7 | equivalent within ±2 % |
| am_peak_avg_waiting_time | 7 | 11.14 | 11.32 | +0.18 | +1.6 | -1.4 … +4.6 | -0.5 … +3.8 | 0.469 | 0.453 | 0.49 | 2/7 | inconclusive |
| pm_peak_avg_waiting_time | 7 | 11.41 | 11.16 | -0.25 | -2.2 | -3.5 … -0.8 | -3.2 … -1.2 | 0.016 | 0.016 | -1.46 | 7/7 | superior, practically significant |
| worst_direction_avg_wait | 7 | 12.67 | 12.60 | -0.07 | -0.5 | -2.5 … +1.4 | -1.9 … +1.0 | 0.562 | 0.688 | -0.25 | 4/7 | inconclusive† |

## Grid, test week (local runs): marl (ppo_grid_v1) vs adaptive

`grid-test-marl-vs-adaptive`; candidate `controller=marl` vs baseline `controller=adaptive`; paired by day; documented in docs/experiments.md §5.6, docs/rl.md §7.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.17 | 10.52 | +0.35 | +3.4 | -0.0 … +6.9 | +1.0 … +6.0 | 0.047 | 0.125 | 0.92 | 1/7 | inconclusive† |
| am_peak_avg_waiting_time | 7 | 11.57 | 11.79 | +0.21 | +1.9 | -4.6 … +8.3 | -2.4 … +6.8 | 0.812 | 1.000 | 0.27 | 3/7 | inconclusive |
| pm_peak_avg_waiting_time | 7 | 11.58 | 11.57 | -0.02 | -0.2 | -5.6 … +5.3 | -4.2 … +3.8 | 0.938 | 1.000 | -0.03 | 3/7 | inconclusive |
| worst_direction_avg_wait | 7 | 11.33 | 11.79 | +0.45 | +4.0 | -3.3 … +11.3 | -1.3 … +9.3 | 0.219 | 0.453 | 0.51 | 2/7 | inconclusive |
| max_queue_length | 7 | 15.57 | 17.57 | +2.00 | +12.8 | -20.0 … +45.7 | -10.1 … +37.6 | 0.462 | 0.688 | 0.36 | 2/7 | inconclusive |
| fairness_jain_wait | 7 | 0.99 | 0.99 | +0.00 | +0.1 | -0.4 … +0.7 | -0.2 … +0.5 | 0.469 | 0.453 | 0.28 | 2/7 | equivalent within ±2 % |

## Grid, test week (local runs): marl vs predictive + random forest v2

`grid-test-marl-vs-rf`; candidate `controller=marl` vs baseline `controller=predictive(w=0.25,h=5)[random_forest_grid_v2]`; paired by day; documented in docs/experiments.md §5.6.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.21 | 10.52 | +0.31 | +3.0 | +1.0 … +5.0 | +1.4 … +4.4 | 0.031 | 0.125 | 1.37 | 1/7 | inferior, practically significant |
| am_peak_avg_waiting_time | 7 | 11.14 | 11.79 | +0.65 | +5.8 | +1.1 … +10.5 | +2.4 … +9.3 | 0.016 | 0.016 | 1.14 | 0/7 | inferior, practically significant |
| pm_peak_avg_waiting_time | 7 | 11.41 | 11.57 | +0.16 | +1.4 | -1.0 … +3.7 | -0.6 … +2.9 | 0.297 | 0.453 | 0.54 | 2/7 | inconclusive |
| worst_direction_avg_wait | 7 | 12.67 | 11.79 | -0.88 | -7.0 | -12.4 … -1.5 | -11.0 … -3.2 | 0.031 | 0.125 | -1.19 | 6/7 | superior, practically significant |
| max_queue_length | 7 | 14.71 | 17.57 | +2.86 | +19.4 | -15.3 … +54.1 | -3.9 … +46.6 | 0.344 | 1.000 | 0.52 | 3/7 | inconclusive |

## Grid, test week (local runs): marl vs predictive + LSTM

`grid-test-marl-vs-lstm`; candidate `controller=marl` vs baseline `controller=predictive(w=0.25,h=5)[lstm_grid_v1]`; paired by day; documented in docs/experiments.md §5.6.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.14 | 10.52 | +0.38 | +3.7 | +2.1 … +5.3 | +2.6 … +4.9 | 0.016 | 0.016 | 2.16 | 0/7 | inferior, practically significant‡ |
| am_peak_avg_waiting_time | 7 | 11.32 | 11.79 | +0.47 | +4.1 | +0.9 … +7.3 | +1.7 … +6.4 | 0.031 | 0.125 | 1.20 | 1/7 | inferior, practically significant |
| pm_peak_avg_waiting_time | 7 | 11.16 | 11.57 | +0.40 | +3.6 | +1.2 … +6.0 | +1.8 … +5.4 | 0.016 | 0.016 | 1.40 | 0/7 | inferior, practically significant |
| worst_direction_avg_wait | 7 | 12.60 | 11.79 | -0.82 | -6.5 | -12.4 … -0.5 | -11.0 … -2.4 | 0.031 | 0.125 | -1.00 | 6/7 | superior, practically significant |
| max_queue_length | 7 | 15.57 | 17.57 | +2.00 | +12.8 | -19.3 … +45.0 | -8.3 … +38.5 | 0.684 | 1.000 | 0.37 | 3/7 | inconclusive |

## Reproducibility: grid adaptive, same days and seeds, local run (9 Oct) vs cloud run (7 Oct)

`grid-repro-adaptive-local-vs-cloud`; candidate `controller=adaptive` vs baseline `controller=adaptive`; paired by day; documented in docs/evidence.md (new).

Seeds identical in every pair: yes.

Note: Same code path, days, demand seed 2026 and SUMO seed base 101; different machine and SUMO build (cloud SUMO 1.27; local headless runs libsumo 1.28). The cause of the difference is not verified.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.13 | 10.17 | +0.04 | +0.4 | -0.2 … +1.1 | +0.0 … +0.9 | 0.125 | 0.375 | 0.64 | 1/7 | equivalent within ±2 %† |
| avg_travel_time | 7 | 92.59 | 92.66 | +0.07 | +0.1 | -0.1 … +0.2 | -0.0 … +0.2 | 0.312 | 1.000 | 0.56 | 2/7 | equivalent within ±2 % |
| max_queue_length | 7 | 15.43 | 15.57 | +0.14 | +0.9 | -3.2 … +5.1 | -1.9 … +3.7 | 0.564 | 1.000 | 0.21 | 1/7 | inconclusive |

## Grid, scenarios: adaptive and fixed_coordinated vs fixed_tuned

`grid-scenarios-vs-fixed-tuned`; candidate `controller per group` vs baseline `controller=fixed_tuned`; paired by scenario + seed; documented in docs/experiments.md §5.1.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adaptive | avg_waiting_time | 9 | 15.51 | 10.78 | -4.73 | -30.5 | -33.7 … -27.2 | -33.2 … -28.0 | 0.004 | 0.004 | -7.19 | 9/9 | superior, practically significant‡ |
| fixed_coordinated | avg_waiting_time | 9 | 15.51 | 14.07 | -1.44 | -9.3 | -13.7 … -4.8 | -12.5 … -5.6 | 0.004 | 0.004 | -1.61 | 9/9 | superior, practically significant‡ |

## Grid, scenarios: adaptive vs fixed_tuned per scenario

`grid-scenarios-by-scenario`; candidate `controller=adaptive` vs baseline `controller=fixed_tuned`; paired by seed; documented in docs/experiments.md §5.1.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grid_corridor_surge | avg_waiting_time | 3 | 16.33 | 11.16 | -5.17 | -31.7 | -42.4 … -20.9 | -35.9 … -27.2 | 0.250 | 0.250 | -7.30 | 3/3 | superior, practically significant‡ |
| grid_normal | avg_waiting_time | 3 | 14.29 | 9.34 | -4.94 | -34.6 | -41.0 … -28.2 | -37.6 … -32.7 | 0.250 | 0.250 | -13.39 | 3/3 | superior, practically significant‡ |
| grid_peak | avg_waiting_time | 3 | 15.92 | 11.85 | -4.07 | -25.6 | -30.3 … -20.9 | -27.1 … -23.5 | 0.250 | 0.250 | -13.47 | 3/3 | superior, practically significant‡ |

## Grid, scenarios: adaptive and predictive vs each fixed plan, per scenario

`grid-scenarios-sensing-vs-fixed`; candidate `controller per group` vs baseline `controller=fixed_coordinated`; paired by scenario + seed; documented in docs/experiments.md §5.1 ("sensing controllers ... better than both fixed plans").

Note: Pooled over the three scenarios (9 scenario-seeds); per scenario see the next two entries. Predictive in scenario runs: see the scenario-clock note below.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adaptive | avg_waiting_time | 9 | 14.07 | 10.78 | -3.29 | -23.4 | -29.1 … -17.6 | -28.6 … -19.7 | 0.004 | 0.004 | -3.14 | 9/9 | superior, practically significant‡ |
| predictive | avg_waiting_time | 9 | 14.07 | 10.64 | -3.43 | -24.4 | -31.1 … -17.6 | -30.5 … -19.8 | 0.004 | 0.004 | -2.77 | 9/9 | superior, practically significant‡ |

## Grid, scenarios: adaptive vs fixed_coordinated per scenario

`grid-scenarios-by-scenario-vs-coordinated`; candidate `controller=adaptive` vs baseline `controller=fixed_coordinated`; paired by seed; documented in docs/experiments.md §5.1.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grid_corridor_surge | avg_waiting_time | 3 | 15.35 | 11.16 | -4.19 | -27.3 | -50.6 … -4.0 | -38.1 … -21.7 | 0.250 | 0.250 | -2.91 | 3/3 | superior, practically significant‡ |
| grid_normal | avg_waiting_time | 3 | 12.02 | 9.34 | -2.68 | -22.3 | -29.2 … -15.4 | -25.0 … -19.4 | 0.250 | 0.250 | -7.99 | 3/3 | superior, practically significant‡ |
| grid_peak | avg_waiting_time | 3 | 14.85 | 11.85 | -3.00 | -20.2 | -29.6 … -10.8 | -24.5 … -17.4 | 0.250 | 0.250 | -5.34 | 3/3 | superior, practically significant‡ |

## Grid, scenarios: fixed_coordinated vs fixed_tuned per scenario

`grid-scenarios-coordinated-vs-tuned`; candidate `controller=fixed_coordinated` vs baseline `controller=fixed_tuned`; paired by seed; documented in docs/experiments.md §5.1 ("coordination lowers the waiting time ... by 6-16 %").

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grid_corridor_surge | avg_waiting_time | 3 | 16.33 | 15.35 | -0.98 | -6.0 | -20.2 … +8.3 | -11.5 … -0.0 | 0.250 | 0.250 | -1.04 | 3/3 | inconclusive† |
| grid_normal | avg_waiting_time | 3 | 14.29 | 12.02 | -2.26 | -15.8 | -18.6 … -13.1 | -16.5 … -14.6 | 0.250 | 0.250 | -14.50 | 3/3 | superior, practically significant‡ |
| grid_peak | avg_waiting_time | 3 | 15.92 | 14.85 | -1.07 | -6.7 | -20.2 … +6.7 | -10.9 … -0.6 | 0.250 | 0.250 | -1.24 | 3/3 | inconclusive† |

## Grid, scenarios: predictive vs adaptive per scenario (scenario clock: see note)

`grid-scenarios-predictive-vs-adaptive`; candidate `controller=predictive` vs baseline `controller=adaptive`; paired by seed; documented in docs/experiments.md §5.1.

Note: Scenario runs start the clock at Thursday 2026-01-01 00:00 (SIM_EPOCH), so the forecaster's calendar features describe midnight, outside its 06:00-22:00 training range, whatever the scenario's demand. Predictive results from scenario runs are confounded by this.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grid_corridor_surge | avg_waiting_time | 3 | 11.16 | 10.83 | -0.33 | -3.0 | -7.5 … +1.5 | -4.5 … -1.0 | 0.250 | 0.250 | -1.64 | 3/3 | inconclusive† |
| grid_normal | avg_waiting_time | 3 | 9.34 | 9.41 | +0.06 | +0.7 | -10.4 … +11.7 | -4.4 … +3.6 | 1.000 | 1.000 | 0.15 | 1/3 | inconclusive |
| grid_peak | avg_waiting_time | 3 | 11.85 | 11.69 | -0.15 | -1.3 | -4.2 … +1.6 | -2.1 … +0.0 | 0.500 | 1.000 | -1.12 | 2/3 | inconclusive |

## Emergency A (no emergency vehicle): priority layer on vs off

`emergency-no-vehicle`; candidate `experiment=A, priority=True` vs baseline `experiment=A, priority=False`; paired by seed; documented in docs/experiments.md §6.1-6.2.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adaptive | avg_waiting_time | 5 | 3.94 | 3.94 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/5 | identical |
| adaptive | win_avg_waiting_time | 5 | 3.99 | 3.99 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/5 | identical |
| predictive | avg_waiting_time | 5 | 4.12 | 4.12 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/5 | identical |
| predictive | win_avg_waiting_time | 5 | 4.32 | 4.32 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/5 | identical |
| rl | avg_waiting_time | 5 | 3.86 | 3.86 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/5 | identical |
| rl | win_avg_waiting_time | 5 | 3.65 | 3.65 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/5 | identical |

## Emergency B-J, predictive: priority on vs off

`emergency-predictive-priority`; candidate `controller=predictive, priority=True` vs baseline `controller=predictive, priority=False`; paired by seed; documented in docs/experiments.md §6.1.

Note: Scenario clock (see grid-scenarios-predictive-vs-adaptive): the predictive controller's forecasts are confounded in absolute terms; on and off share the same confound.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B | ev_avg_travel_time | 5 | 44.60 | 37.80 | -6.80 | -15.2 | -27.9 … -2.6 | -22.4 … -6.7 | 0.125 | 0.125 | -1.49 | 4/5 | superior, practically significant‡ |
| B | ev_avg_delay | 5 | 8.53 | 1.44 | -7.08 | -83.1 | -151.2 … -15.0 | -122.6 … -36.3 | 0.125 | 0.125 | -1.51 | 4/5 | superior, practically significant‡ |
| B | ev_junction_stops | 5 | 0.80 | 0.00 | -0.80 | -100.0 | -229.9 … +29.9 | -175.0 … -25.0 | 0.102 | 0.250 | -0.96 | 3/5 | inconclusive† |
| B | avg_waiting_time | 5 | 4.04 | 4.00 | -0.04 | -1.0 | -1.9 … -0.2 | -1.5 … -0.4 | 0.125 | 0.125 | -1.54 | 4/5 | superior, but within ±2 % (practically equivalent) |
| B | win_avg_waiting_time | 5 | 4.28 | 4.40 | +0.12 | +2.8 | -4.5 … +10.1 | -1.4 … +7.5 | 0.625 | 0.625 | 0.48 | 1/5 | inconclusive |
| C | ev_avg_travel_time | 5 | 55.00 | 42.20 | -12.80 | -23.3 | -57.5 … +10.9 | -45.8 … -4.4 | 0.250 | 0.250 | -0.84 | 3/5 | inconclusive† |
| C | ev_avg_delay | 5 | 15.89 | 3.10 | -12.79 | -80.5 | -197.9 … +36.9 | -157.1 … -16.0 | 0.125 | 0.125 | -0.85 | 4/5 | inconclusive† |
| C | ev_junction_stops | 5 | 1.00 | 0.20 | -0.80 | -80.0 | -183.9 … +23.9 | -140.0 … -20.0 | 0.102 | 0.250 | -0.96 | 3/5 | inconclusive† |
| C | avg_waiting_time | 5 | 6.26 | 6.45 | +0.19 | +3.1 | -1.3 … +7.5 | +0.5 … +6.0 | 0.250 | 0.625 | 0.87 | 1/5 | inconclusive† |
| C | win_avg_waiting_time | 5 | 6.12 | 6.84 | +0.72 | +11.8 | -3.2 … +26.9 | +2.2 … +21.5 | 0.125 | 0.125 | 0.97 | 0/5 | inconclusive† |
| D | ev_avg_travel_time | 5 | 52.20 | 46.80 | -5.40 | -10.3 | -39.1 … +18.4 | -31.0 … +0.0 | 1.000 | 1.000 | -0.45 | 1/5 | inconclusive |
| D | ev_avg_delay | 5 | 16.15 | 10.61 | -5.54 | -34.3 | -129.4 … +60.9 | -102.8 … +0.0 | 0.500 | 0.500 | -0.45 | 2/5 | inconclusive |
| D | ev_junction_stops | 5 | 1.00 | 0.60 | -0.40 | -40.0 | -151.1 … +71.1 | -120.0 … +0.0 | 1.000 | 1.000 | -0.45 | 1/5 | inconclusive |
| D | avg_waiting_time | 5 | 11.33 | 11.42 | +0.09 | +0.8 | -4.5 … +6.1 | -2.5 … +4.5 | 0.750 | 1.000 | 0.18 | 1/5 | inconclusive |
| D | win_avg_waiting_time | 5 | 11.66 | 10.81 | -0.85 | -7.3 | -20.7 … +6.1 | -17.1 … -0.5 | 0.250 | 0.250 | -0.68 | 3/5 | inconclusive† |
| E | ev_avg_travel_time | 5 | 50.00 | 37.20 | -12.80 | -25.6 | -45.2 … -6.0 | -35.6 … -12.0 | 0.066 | 0.125 | -1.62 | 4/5 | superior, practically significant‡ |
| E | ev_avg_delay | 5 | 14.12 | 1.09 | -13.03 | -92.3 | -163.8 … -20.8 | -130.3 … -42.6 | 0.125 | 0.125 | -1.60 | 4/5 | superior, practically significant‡ |
| E | ev_junction_stops | 5 | 0.80 | 0.00 | -0.80 | -100.0 | -169.4 … -30.6 | -125.0 … -50.0 | 0.046 | 0.125 | -1.79 | 4/5 | superior, practically significant‡ |
| E | avg_waiting_time | 5 | 38.05 | 37.78 | -0.27 | -0.7 | -12.7 … +11.2 | -8.7 … +6.4 | 1.000 | 1.000 | -0.07 | 2/5 | inconclusive |
| E | win_avg_waiting_time | 5 | 35.79 | 32.78 | -3.00 | -8.4 | -26.5 … +9.7 | -19.1 … +2.3 | 0.312 | 1.000 | -0.57 | 3/5 | inconclusive |
| F | ev_avg_travel_time | 5 | 49.30 | 43.80 | -5.50 | -11.2 | -24.3 … +2.0 | -19.1 … -3.2 | 0.102 | 0.250 | -1.05 | 3/5 | inconclusive† |
| F | ev_avg_delay | 5 | 11.73 | 5.98 | -5.75 | -49.1 | -103.4 … +5.3 | -81.9 … -15.4 | 0.125 | 0.125 | -1.12 | 4/5 | inconclusive† |
| F | ev_junction_stops | 5 | 1.60 | 1.00 | -0.60 | -37.5 | -106.9 … +31.9 | -87.5 … +0.0 | 0.500 | 0.500 | -0.67 | 2/5 | inconclusive |
| F | avg_waiting_time | 5 | 4.12 | 3.97 | -0.16 | -3.8 | -10.8 … +3.1 | -8.8 … -0.8 | 0.125 | 0.125 | -0.68 | 4/5 | inconclusive† |
| F | win_avg_waiting_time | 5 | 4.49 | 4.38 | -0.11 | -2.3 | -12.7 … +8.0 | -8.7 … +4.0 | 0.625 | 1.000 | -0.28 | 2/5 | inconclusive |
| G | ev_avg_travel_time | 5 | 95.40 | 79.20 | -16.20 | -17.0 | -33.7 … -0.3 | -27.9 … -6.3 | 0.066 | 0.125 | -1.26 | 4/5 | superior, practically significant |
| G | ev_avg_delay | 5 | 23.64 | 7.25 | -16.39 | -69.3 | -136.3 … -2.4 | -113.1 … -26.9 | 0.062 | 0.062 | -1.29 | 5/5 | superior, practically significant‡ |
| G | ev_junction_stops | 5 | 1.40 | 0.00 | -1.40 | -100.0 | -179.3 … -20.7 | -142.9 … -42.9 | 0.059 | 0.125 | -1.57 | 4/5 | superior, practically significant‡ |
| G | avg_waiting_time | 5 | 9.55 | 9.71 | +0.16 | +1.6 | -0.9 … +4.1 | +0.2 … +3.1 | 0.312 | 1.000 | 0.81 | 2/5 | inconclusive† |
| G | win_avg_waiting_time | 5 | 9.54 | 10.03 | +0.50 | +5.2 | -3.3 … +13.7 | -0.7 … +10.2 | 0.188 | 0.375 | 0.76 | 1/5 | inconclusive |
| H | ev_avg_travel_time | 5 | 41.40 | 37.00 | -4.40 | -10.6 | -25.7 … +4.5 | -21.3 … -1.9 | 0.125 | 0.125 | -0.87 | 4/5 | inconclusive† |
| H | ev_avg_delay | 5 | 5.28 | 0.75 | -4.53 | -85.8 | -209.9 … +38.2 | -173.0 … -14.2 | 0.125 | 0.125 | -0.86 | 4/5 | inconclusive† |
| H | ev_junction_stops | 5 | 0.40 | 0.00 | -0.40 | -100.0 | -270.0 … +70.0 | -200.0 … +0.0 | 0.157 | 0.500 | -0.73 | 2/5 | inconclusive |
| H | avg_waiting_time | 5 | 6.15 | 6.19 | +0.03 | +0.6 | -10.9 … +12.0 | -5.7 … +8.6 | 1.000 | 1.000 | 0.06 | 3/5 | inconclusive |
| H | win_avg_waiting_time | 5 | 5.98 | 6.24 | +0.26 | +4.4 | -13.4 … +22.2 | -6.9 … +15.7 | 0.625 | 1.000 | 0.31 | 2/5 | inconclusive |
| I | ev_avg_travel_time | 5 | 57.00 | 40.20 | -16.80 | -29.5 | -34.2 … -24.8 | -32.3 … -26.3 | 0.042 | 0.062 | -7.75 | 5/5 | superior, practically significant‡ |
| I | ev_avg_delay | 5 | 20.92 | 3.85 | -17.07 | -81.6 | -94.0 … -69.2 | -89.1 … -74.1 | 0.062 | 0.062 | -8.15 | 5/5 | superior, practically significant‡ |
| I | ev_junction_stops | 5 | 1.20 | 0.00 | -1.20 | -100.0 | -146.3 … -53.7 | -133.3 … -83.3 | 0.034 | 0.062 | -2.68 | 5/5 | superior, practically significant‡ |
| I | avg_waiting_time | 5 | 10.37 | 11.15 | +0.79 | +7.6 | +5.7 … +9.5 | +6.3 … +8.5 | 0.062 | 0.062 | 5.09 | 0/5 | inferior, practically significant‡ |
| I | win_avg_waiting_time | 5 | 10.81 | 11.89 | +1.08 | +10.0 | -9.5 … +29.5 | -0.9 … +23.0 | 0.312 | 1.000 | 0.63 | 2/5 | inconclusive |
| J | ev_avg_travel_time | 5 | 84.20 | 75.10 | -9.10 | -10.8 | -19.8 … -1.8 | -16.4 … -5.6 | 0.062 | 0.062 | -1.49 | 5/5 | superior, practically significant |
| J | ev_avg_delay | 5 | 21.15 | 12.04 | -9.10 | -43.0 | -78.3 … -7.8 | -64.6 … -22.4 | 0.062 | 0.062 | -1.51 | 5/5 | superior, practically significant‡ |
| J | ev_junction_stops | 5 | 2.80 | 1.20 | -1.60 | -57.1 | -116.6 … +2.4 | -92.9 … -21.4 | 0.063 | 0.125 | -1.19 | 4/5 | inconclusive† |
| J | avg_waiting_time | 5 | 9.55 | 9.72 | +0.17 | +1.8 | -0.9 … +4.5 | -0.0 … +3.4 | 0.188 | 0.375 | 0.82 | 1/5 | inconclusive |
| J | win_avg_waiting_time | 5 | 9.44 | 10.23 | +0.79 | +8.4 | -1.2 … +18.0 | +2.0 … +14.2 | 0.125 | 0.375 | 1.08 | 1/5 | inconclusive† |

## Emergency B-J, adaptive: priority on vs off

`emergency-adaptive-priority`; candidate `controller=adaptive, priority=True` vs baseline `controller=adaptive, priority=False`; paired by seed; documented in docs/experiments.md §6.1 (second table).

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B | ev_avg_travel_time | 5 | 45.40 | 37.00 | -8.40 | -18.5 | -41.3 … +4.3 | -33.0 … -4.0 | 0.250 | 0.250 | -1.01 | 3/5 | inconclusive† |
| B | ev_junction_stops | 5 | 0.60 | 0.00 | -0.60 | -100.0 | -213.3 … +13.3 | -166.7 … -33.3 | 0.083 | 0.250 | -1.10 | 3/5 | inconclusive† |
| B | avg_waiting_time | 5 | 3.96 | 3.97 | +0.02 | +0.4 | -1.0 … +1.8 | -0.4 … +1.3 | 0.500 | 1.000 | 0.35 | 1/5 | equivalent within ±2 % |
| C | ev_avg_travel_time | 5 | 59.40 | 42.20 | -17.20 | -29.0 | -54.3 … -3.6 | -45.5 … -12.5 | 0.125 | 0.125 | -1.42 | 4/5 | superior, practically significant‡ |
| C | ev_junction_stops | 5 | 1.20 | 0.20 | -1.00 | -83.3 | -156.5 … -10.2 | -133.3 … -33.3 | 0.059 | 0.125 | -1.41 | 4/5 | superior, practically significant‡ |
| C | avg_waiting_time | 5 | 6.29 | 6.32 | +0.03 | +0.4 | -2.0 … +2.9 | -1.3 … +1.9 | 0.438 | 0.375 | 0.22 | 1/5 | inconclusive† |
| D | ev_avg_travel_time | 5 | 62.20 | 50.00 | -12.20 | -19.6 | -43.2 … +3.9 | -34.4 … -4.8 | 0.250 | 0.250 | -1.03 | 3/5 | inconclusive† |
| D | ev_junction_stops | 5 | 1.80 | 1.00 | -0.80 | -44.4 | -102.2 … +13.3 | -77.8 … -11.1 | 0.102 | 0.250 | -0.96 | 3/5 | inconclusive† |
| D | avg_waiting_time | 5 | 12.19 | 12.07 | -0.11 | -0.9 | -5.6 … +3.7 | -3.9 … +1.9 | 0.750 | 1.000 | -0.25 | 2/5 | inconclusive |
| E | ev_avg_travel_time | 5 | 48.40 | 40.60 | -7.80 | -16.1 | -37.1 … +4.8 | -29.8 … -4.1 | 0.125 | 0.125 | -0.96 | 4/5 | inconclusive† |
| E | ev_junction_stops | 5 | 0.60 | 0.40 | -0.20 | -33.3 | -125.9 … +59.2 | -100.0 … +0.0 | 1.000 | 1.000 | -0.45 | 1/5 | inconclusive |
| E | avg_waiting_time | 5 | 37.34 | 37.80 | +0.46 | +1.2 | -7.1 … +9.6 | -2.3 … +7.2 | 0.625 | 0.375 | 0.18 | 4/5 | inconclusive |
| F | ev_avg_travel_time | 5 | 44.40 | 42.90 | -1.50 | -3.4 | -8.6 … +1.9 | -6.8 … -0.2 | 0.250 | 0.250 | -0.80 | 3/5 | inconclusive† |
| F | ev_junction_stops | 5 | 1.00 | 1.00 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/5 | identical |
| F | avg_waiting_time | 5 | 3.91 | 3.97 | +0.06 | +1.5 | -1.1 … +4.1 | +0.0 … +3.1 | 0.250 | 0.625 | 0.73 | 1/5 | inconclusive |
| G | ev_avg_travel_time | 5 | 105.80 | 79.00 | -26.80 | -25.3 | -40.5 … -10.1 | -34.8 … -16.1 | 0.062 | 0.062 | -2.07 | 5/5 | superior, practically significant‡ |
| G | ev_junction_stops | 5 | 1.80 | 0.00 | -1.80 | -100.0 | -157.7 … -42.3 | -133.3 … -66.7 | 0.041 | 0.062 | -2.15 | 5/5 | superior, practically significant‡ |
| G | avg_waiting_time | 5 | 9.27 | 9.33 | +0.06 | +0.6 | -2.1 … +3.3 | -1.0 … +2.5 | 0.812 | 1.000 | 0.28 | 3/5 | inconclusive |
| H | ev_avg_travel_time | 5 | 40.80 | 38.80 | -2.00 | -4.9 | -14.3 … +4.5 | -11.8 … +0.0 | 0.500 | 0.500 | -0.65 | 2/5 | inconclusive |
| H | ev_junction_stops | 5 | 0.20 | 0.00 | -0.20 | -100.0 | -377.6 … +177.6 | -300.0 … +0.0 | 1.000 | 1.000 | -0.45 | 1/5 | inconclusive |
| H | avg_waiting_time | 5 | 6.24 | 6.18 | -0.06 | -1.0 | -4.5 … +2.6 | -3.5 … +0.5 | 1.000 | 1.000 | -0.34 | 1/5 | inconclusive |
| I | ev_avg_travel_time | 5 | 55.60 | 39.60 | -16.00 | -28.8 | -43.6 … -14.0 | -37.4 … -19.4 | 0.042 | 0.062 | -2.41 | 5/5 | superior, practically significant‡ |
| I | ev_junction_stops | 5 | 1.20 | 0.00 | -1.20 | -100.0 | -146.3 … -53.7 | -133.3 … -83.3 | 0.034 | 0.062 | -2.68 | 5/5 | superior, practically significant‡ |
| I | avg_waiting_time | 5 | 12.60 | 12.85 | +0.25 | +2.0 | -13.5 … +17.4 | -8.8 … +11.0 | 0.625 | 0.375 | 0.16 | 1/5 | inconclusive |
| J | ev_avg_travel_time | 5 | 87.40 | 75.80 | -11.60 | -13.3 | -21.3 … -5.3 | -18.8 … -9.2 | 0.062 | 0.062 | -2.06 | 5/5 | superior, practically significant‡ |
| J | ev_junction_stops | 5 | 3.00 | 1.20 | -1.80 | -60.0 | -94.6 … -25.4 | -80.0 … -40.0 | 0.041 | 0.062 | -2.15 | 5/5 | superior, practically significant‡ |
| J | avg_waiting_time | 5 | 9.32 | 9.62 | +0.30 | +3.2 | -3.6 … +10.1 | -1.4 … +7.1 | 0.312 | 0.375 | 0.59 | 1/5 | inconclusive |

## Emergency, rl (ppo_v2): priority on vs off (single-intersection experiments)

`emergency-rl-priority`; candidate `controller=rl, priority=True` vs baseline `controller=rl, priority=False`; paired by seed; documented in docs/experiments.md §6.1 (second table).

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B | ev_avg_travel_time | 5 | 42.20 | 37.00 | -5.20 | -12.3 | -34.2 … +9.5 | -27.5 … +0.0 | 0.500 | 0.500 | -0.70 | 2/5 | inconclusive |
| B | ev_junction_stops | 5 | 0.40 | 0.00 | -0.40 | -100.0 | -270.0 … +70.0 | -200.0 … +0.0 | 0.157 | 0.500 | -0.73 | 2/5 | inconclusive |
| B | avg_waiting_time | 5 | 3.90 | 3.96 | +0.06 | +1.6 | -2.8 … +5.9 | -1.0 … +4.4 | 0.375 | 0.625 | 0.45 | 1/5 | inconclusive |
| C | ev_avg_travel_time | 5 | 61.60 | 43.60 | -18.00 | -29.2 | -57.4 … -1.0 | -48.4 … -11.7 | 0.125 | 0.125 | -1.29 | 4/5 | superior, practically significant |
| C | ev_junction_stops | 5 | 1.40 | 0.20 | -1.20 | -85.7 | -182.9 … +11.4 | -157.1 … -28.6 | 0.059 | 0.125 | -1.10 | 4/5 | inconclusive† |
| C | avg_waiting_time | 5 | 6.44 | 6.37 | -0.08 | -1.2 | -7.5 … +5.2 | -4.7 … +3.2 | 0.625 | 0.625 | -0.23 | 3/5 | inconclusive |
| D | ev_avg_travel_time | 5 | 59.80 | 45.20 | -14.60 | -24.4 | -36.0 … -12.8 | -30.1 … -16.4 | 0.062 | 0.062 | -2.61 | 5/5 | superior, practically significant‡ |
| D | ev_junction_stops | 5 | 1.20 | 0.60 | -0.60 | -50.0 | -106.7 … +6.7 | -83.3 … -16.7 | 0.083 | 0.250 | -1.10 | 3/5 | inconclusive† |
| D | avg_waiting_time | 5 | 10.71 | 11.24 | +0.53 | +4.9 | -3.5 … +13.3 | -0.4 … +9.7 | 0.188 | 0.375 | 0.73 | 1/5 | inconclusive |
| E | ev_avg_travel_time | 5 | 52.60 | 38.80 | -13.80 | -26.2 | -30.8 … -21.7 | -28.9 … -23.2 | 0.062 | 0.062 | -7.17 | 5/5 | superior, practically significant‡ |
| E | ev_junction_stops | 5 | 1.20 | 0.20 | -1.00 | -83.3 | -83.3 … -83.3 | -83.3 … -83.3 | 0.025 | 0.062 | – | 5/5 | superior, practically significant‡ |
| E | avg_waiting_time | 5 | 30.83 | 31.86 | +1.03 | +3.3 | -4.2 … +10.9 | -2.0 … +8.1 | 0.438 | 0.375 | 0.55 | 1/5 | inconclusive |
| F | ev_avg_travel_time | 5 | 44.10 | 43.50 | -0.60 | -1.4 | -6.1 … +3.4 | -4.8 … +0.9 | 0.705 | 1.000 | -0.36 | 2/5 | inconclusive |
| F | ev_junction_stops | 5 | 1.00 | 1.00 | +0.00 | +0.0 | +0.0 … +0.0 | +0.0 … +0.0 | – | – | – | 0/5 | identical |
| F | avg_waiting_time | 5 | 3.90 | 3.90 | +0.00 | +0.0 | -9.1 … +9.2 | -6.1 … +5.1 | 1.000 | 1.000 | 0.00 | 2/5 | inconclusive |
| H | ev_avg_travel_time | 5 | 43.40 | 37.00 | -6.40 | -14.7 | -34.4 … +4.9 | -27.2 … -2.3 | 0.250 | 0.250 | -0.93 | 3/5 | inconclusive† |
| H | ev_junction_stops | 5 | 0.60 | 0.00 | -0.60 | -100.0 | -213.3 … +13.3 | -166.7 … -33.3 | 0.083 | 0.250 | -1.10 | 3/5 | inconclusive† |
| H | avg_waiting_time | 5 | 6.45 | 6.58 | +0.12 | +1.9 | -7.4 … +11.2 | -3.7 … +7.9 | 0.750 | 1.000 | 0.25 | 1/5 | inconclusive |
| I | ev_avg_travel_time | 5 | 46.80 | 40.80 | -6.00 | -12.8 | -17.8 … -7.9 | -15.4 … -9.4 | 0.042 | 0.062 | -3.21 | 5/5 | superior, practically significant‡ |
| I | ev_junction_stops | 5 | 1.00 | 0.00 | -1.00 | -100.0 | -224.2 … +24.2 | -180.0 … -20.0 | 0.102 | 0.250 | -1.00 | 3/5 | inconclusive† |
| I | avg_waiting_time | 5 | 10.50 | 11.09 | +0.60 | +5.7 | -4.5 … +15.9 | -0.1 … +12.3 | 0.312 | 0.375 | 0.69 | 1/5 | inconclusive |

## Emergency A-J, priority off: predictive vs adaptive (scenario clock: see note)

`emergency-off-predictive-vs-adaptive`; candidate `controller=predictive, priority=False` vs baseline `controller=adaptive, priority=False`; paired by seed; documented in docs/evidence.md (new).

Note: Not a documented claim. Shown because scenario runs start at Thursday 00:00 (SIM_EPOCH): the predictive controller is confounded here, so these rows must not be read as evidence for or against prediction.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | avg_waiting_time | 5 | 3.94 | 4.12 | +0.18 | +4.5 | -4.2 … +13.2 | -0.2 … +10.4 | 0.188 | 0.375 | 0.64 | 1/5 | inconclusive |
| B | avg_waiting_time | 5 | 3.96 | 4.04 | +0.08 | +2.1 | -2.8 … +6.9 | -1.2 … +5.0 | 0.438 | 1.000 | 0.53 | 2/5 | inconclusive |
| C | avg_waiting_time | 5 | 6.29 | 6.26 | -0.03 | -0.5 | -9.2 … +8.2 | -6.2 … +4.7 | 1.000 | 1.000 | -0.07 | 2/5 | inconclusive |
| D | avg_waiting_time | 5 | 12.19 | 11.33 | -0.86 | -7.1 | -24.8 … +10.7 | -18.9 … +3.5 | 0.438 | 1.000 | -0.49 | 3/5 | inconclusive |
| E | avg_waiting_time | 5 | 37.34 | 38.05 | +0.71 | +1.9 | -10.5 … +14.3 | -5.6 … +9.4 | 0.625 | 1.000 | 0.19 | 2/5 | inconclusive |
| F | avg_waiting_time | 5 | 3.91 | 4.12 | +0.21 | +5.4 | +0.5 … +10.2 | +3.2 … +9.0 | 0.062 | 0.062 | 1.37 | 0/5 | inferior, practically significant |
| G | avg_waiting_time | 5 | 9.27 | 9.55 | +0.28 | +3.0 | -2.9 … +9.0 | -0.3 … +7.1 | 0.312 | 1.000 | 0.63 | 2/5 | inconclusive |
| H | avg_waiting_time | 5 | 6.24 | 6.15 | -0.09 | -1.4 | -10.7 … +7.8 | -8.1 … +3.9 | 1.000 | 1.000 | -0.19 | 2/5 | inconclusive |
| I | avg_waiting_time | 5 | 12.60 | 10.37 | -2.24 | -17.8 | -24.9 … -10.6 | -22.2 … -13.3 | 0.062 | 0.062 | -3.10 | 5/5 | superior, practically significant‡ |
| J | avg_waiting_time | 5 | 9.32 | 9.55 | +0.23 | +2.5 | -1.9 … +6.8 | -0.1 … +5.2 | 0.312 | 0.375 | 0.71 | 1/5 | inconclusive |
