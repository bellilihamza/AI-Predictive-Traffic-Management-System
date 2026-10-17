# Paired comparisons

Generated 2026-10-17 11:20 UTC from git `22c9c55dee0a486d79a58f60f1c462ecfe15ca90`; spec `configs/analysis/confirmation.yaml` (sha256 4f294f5d61b5…).

All data is SYNTHETIC / SIMULATED (SUMO).

Decision interval: 95 % paired t-interval. Check: bootstrap over whole pairing units (10000 resamples, seed 20261016, percentile; indicative only below 10 units). Wilcoxon signed-rank (exact up to 25 non-zero differences without ties) and sign test, zero differences dropped. d_z = mean / SD of the differences. Smallest effect of practical interest: ±2 % of the baseline mean.

Small samples: with 3 pairs the exact tests cannot go below p = 0.25, with 5 pairs below 0.0625 and with 7 pairs below 0.016, so only the t-interval can exclude 0 there. When every pair has the same difference, the t-interval has zero width; that says nothing about the variability of a new sample.

Δ = candidate − baseline (negative = candidate lower); Δ % = mean Δ / baseline mean. Verdicts: *superior* / *inferior* = the decision interval excludes 0; *practically significant* = also |mean Δ| ≥ 2 %; *within the margin* = statistically different but by less than 2 %; *equivalent* = the interval contains 0 and lies inside ±2 %; *inconclusive* = the interval contains 0 and reaches beyond the margin. † = the bootstrap interval gives a different verdict. ‡ = the whole interval lies beyond the margin.

## Reproduction of documented values

All 0 documented values checked were reproduced.

## P1 (primary). Single intersection, 28 fresh days: predictive vs adaptive

`P1-single-predictive-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration.md §4-5.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 28 | 6.80 | 6.61 | -0.19 | -2.9 | -4.4 … -1.3 | -4.4 … -1.4 | 0.001 | 0.000 | -0.70 | 24/28 | superior, practically significant |

## P2 (primary). 2x2 grid, 14 fresh days: predictive (lstm_grid_v1) vs adaptive

`P2-grid-predictive-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration.md §4-5.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 14 | 10.52 | 10.51 | -0.02 | -0.2 | -1.2 … +0.9 | -1.1 … +0.7 | 0.761 | 1.000 | -0.09 | 7/14 | equivalent within ±2 % |

## S1 (secondary). Single, 28 fresh days: adaptive vs fixed_tuned

`S1-single-adaptive-vs-fixed-tuned`; candidate `controller=adaptive` vs baseline `controller=fixed_tuned`; paired by day; documented in docs/preregistration.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 28 | 10.30 | 6.80 | -3.50 | -34.0 | -40.2 … -27.7 | -40.0 … -28.4 | 0.000 | 0.000 | -2.12 | 28/28 | superior, practically significant‡ |

## S2 (secondary). Grid, 14 fresh days: adaptive vs fixed_tuned

`S2-grid-adaptive-vs-fixed-tuned`; candidate `controller=adaptive` vs baseline `controller=fixed_tuned`; paired by day; documented in docs/preregistration.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 14 | 14.99 | 10.52 | -4.46 | -29.8 | -34.7 … -24.8 | -34.8 … -26.5 | 0.000 | 0.000 | -3.46 | 14/14 | superior, practically significant‡ |

## S3 (secondary, out of the forecaster's training range). Single, demand x1.25: predictive vs adaptive

`S3-single-demand-1.25`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration.md §2, §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 14 | 22.83 | 22.99 | +0.16 | +0.7 | -1.7 … +3.2 | -1.3 … +3.0 | 0.903 | 0.791 | 0.17 | 8/14 | inconclusive |
| max_waiting_time | 14 | 832.50 | 835.21 | +2.71 | +0.3 | -8.2 … +8.9 | -7.5 … +7.4 | 0.594 | 0.791 | 0.02 | 6/14 | inconclusive |
| teleports | 14 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/14 | identical |

## S3 (secondary, out of the forecaster's training range). Single, demand x1.5: predictive vs adaptive

`S3-single-demand-1.50`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration.md §2, §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 14 | 48.32 | 50.00 | +1.67 | +3.5 | +1.1 … +5.8 | +1.5 … +5.6 | 0.013 | 0.180 | 0.84 | 4/14 | inferior, practically significant |
| max_waiting_time | 14 | 1298.71 | 1347.36 | +48.64 | +3.7 | +1.0 … +6.5 | +1.5 … +6.4 | 0.019 | 0.267 | 0.78 | 4/14 | inferior, practically significant |
| teleports | 14 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/14 | identical |

## Exploratory. Single, 28 fresh days: predictive vs adaptive, secondary metrics

`X-single-predictive-vs-adaptive-metrics`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration.md §5.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_travel_time | 28 | 60.29 | 59.83 | -0.45 | -0.8 | -1.1 … -0.4 | -1.1 … -0.5 | 0.000 | 0.000 | -0.89 | 26/28 | superior, but within ±2 % (practically equivalent) |
| avg_queue_length | 28 | 2.76 | 2.67 | -0.09 | -3.2 | -5.0 … -1.3 | -4.9 … -1.5 | 0.001 | 0.000 | -0.67 | 25/28 | superior, practically significant |
| max_queue_length | 28 | 20.89 | 22.93 | +2.04 | +9.7 | +1.4 … +18.1 | +2.6 … +18.1 | 0.068 | 0.359 | 0.45 | 7/28 | inferior, practically significant |
| worst_direction_avg_wait | 28 | 7.74 | 8.21 | +0.47 | +6.1 | +2.6 … +9.5 | +3.1 … +9.5 | 0.000 | 0.000 | 0.68 | 4/28 | inferior, practically significant‡ |
| fairness_jain_wait | 28 | 0.98 | 0.97 | -0.00 | -0.3 | -0.7 … +0.0 | -0.7 … +0.0 | 0.045 | 0.004 | -0.34 | 22/28 | equivalent within ±2 % |
| am_peak_avg_waiting_time | 28 | 9.08 | 8.94 | -0.15 | -1.6 | -4.2 … +1.0 | -4.1 … +0.9 | 0.274 | 0.345 | -0.24 | 17/28 | inconclusive |
| pm_peak_avg_waiting_time | 28 | 9.33 | 8.87 | -0.46 | -4.9 | -8.8 … -1.0 | -8.8 … -1.4 | 0.004 | 0.004 | -0.49 | 22/28 | superior, practically significant |
| incident_avg_waiting_time | 7 | 10.93 | 10.91 | -0.01 | -0.1 | -13.6 … +13.4 | -9.8 … +10.0 | 0.938 | 1.000 | -0.01 | 4/7 | inconclusive |
| p95_waiting_time | 28 | 23.07 | 22.50 | -0.57 | -2.5 | -5.2 … +0.3 | -5.1 … +0.0 | 0.077 | 0.267 | -0.35 | 9/28 | inconclusive |
| max_waiting_time | 28 | 163.32 | 144.86 | -18.46 | -11.3 | -16.3 … -6.3 | -16.5 … -7.1 | 0.000 | 0.001 | -0.87 | 23/28 | superior, practically significant‡ |
| teleports | 28 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/28 | identical |
| colliding_vehicles | 28 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/28 | identical |
| emergency_stops | 28 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/28 | identical |

## Exploratory. Grid, 14 fresh days: predictive vs adaptive, secondary metrics

`X-grid-predictive-vs-adaptive-metrics`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration.md §5.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_travel_time | 14 | 93.26 | 92.82 | -0.44 | -0.5 | -0.7 … -0.2 | -0.7 … -0.2 | 0.003 | 0.022 | -0.98 | 11/14 | superior, but within ±2 % (practically equivalent) |
| avg_queue_length | 14 | 5.62 | 5.60 | -0.02 | -0.4 | -1.5 … +0.7 | -1.4 … +0.6 | 0.542 | 1.000 | -0.21 | 7/14 | equivalent within ±2 % |
| max_queue_length | 14 | 17.71 | 17.36 | -0.36 | -2.0 | -8.7 … +4.7 | -8.1 … +3.6 | 0.537 | 1.000 | -0.17 | 5/14 | inconclusive |
| worst_direction_avg_wait | 14 | 11.80 | 12.91 | +1.11 | +9.4 | +7.7 … +11.0 | +7.9 … +10.7 | 0.000 | 0.000 | 3.27 | 0/14 | inferior, practically significant‡ |
| fairness_jain_wait | 14 | 0.99 | 0.98 | -0.01 | -1.1 | -1.2 … -1.0 | -1.2 … -1.0 | 0.000 | 0.000 | -5.85 | 14/14 | inferior, but within ±2 % (practically equivalent) |
| am_peak_avg_waiting_time | 14 | 12.05 | 11.96 | -0.09 | -0.7 | -3.3 … +1.8 | -3.1 … +1.5 | 0.952 | 0.424 | -0.17 | 5/14 | inconclusive |
| pm_peak_avg_waiting_time | 14 | 12.53 | 12.04 | -0.49 | -3.9 | -5.9 … -1.9 | -5.6 … -2.1 | 0.002 | 0.013 | -1.11 | 12/14 | superior, practically significant |
| incident_avg_waiting_time | 2 | 9.68 | 10.12 | +0.43 | +4.5 | +3.7 … +5.3 | +4.4 … +4.5 | 0.500 | 0.500 | 51.05 | 0/2 | inferior, practically significant‡ |
| p95_waiting_time | 14 | 28.50 | 29.04 | +0.54 | +1.9 | +0.6 … +3.2 | +0.8 … +3.0 | 0.014 | 0.016 | 0.84 | 0/14 | inferior, practical size not established |
| max_waiting_time | 14 | 155.36 | 157.93 | +2.57 | +1.7 | -6.1 … +9.4 | -4.9 … +8.8 | 0.826 | 0.424 | 0.12 | 9/14 | inconclusive |
| teleports | 14 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/14 | identical |
| colliding_vehicles | 14 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/14 | identical |
| emergency_stops | 14 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/14 | identical |

## Exploratory. Single, 28 fresh days: predictive vs adaptive per day type

`X-single-predictive-vs-adaptive-by-day-type`; candidate `controller=predictive(w=0.25,h=5)` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration.md §5.

Seeds identical in every pair: yes.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| friday | avg_waiting_time | 4 | 9.17 | 9.11 | -0.06 | -0.7 | -9.3 … +8.0 | -5.9 … +3.0 | 0.875 | 0.625 | -0.12 | 1/4 | inconclusive |
| saturday | avg_waiting_time | 4 | 4.30 | 4.27 | -0.03 | -0.7 | -5.0 … +3.6 | -2.4 … +1.9 | 0.875 | 0.625 | -0.25 | 3/4 | inconclusive |
| sunday | avg_waiting_time | 4 | 3.95 | 3.84 | -0.10 | -2.6 | -3.2 … -2.1 | -2.9 … -2.3 | 0.125 | 0.125 | -7.29 | 4/4 | superior, practically significant‡ |
| weekday | avg_waiting_time | 16 | 7.54 | 7.25 | -0.29 | -3.8 | -5.6 … -2.1 | -5.5 … -2.4 | 0.000 | 0.000 | -1.17 | 16/16 | superior, practically significant‡ |
