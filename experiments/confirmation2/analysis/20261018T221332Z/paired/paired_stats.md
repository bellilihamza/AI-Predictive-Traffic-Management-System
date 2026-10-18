# Paired comparisons

Generated 2026-10-18 22:18 UTC from git `07e45944db325b97b20ea7f7cebfe434469cb354`; spec `configs/analysis/confirmation2.yaml` (sha256 387724fc326a…).

All data is SYNTHETIC / SIMULATED (SUMO).

Decision interval: 95 % paired t-interval. Check: bootstrap over whole pairing units (10000 resamples, seed 20261018, percentile; indicative only below 10 units). Wilcoxon signed-rank (exact up to 25 non-zero differences without ties) and sign test, zero differences dropped. d_z = mean / SD of the differences. Smallest effect of practical interest: ±2 % of the baseline mean.

Small samples: with 3 pairs the exact tests cannot go below p = 0.25, with 5 pairs below 0.0625 and with 7 pairs below 0.016, so only the t-interval can exclude 0 there. When every pair has the same difference, the t-interval has zero width; that says nothing about the variability of a new sample.

Δ = candidate − baseline (negative = candidate lower); Δ % = mean Δ / baseline mean. Verdicts: *superior* / *inferior* = the decision interval excludes 0; *practically significant* = also |mean Δ| ≥ 2 %; *within the margin* = statistically different but by less than 2 %; *equivalent* = the interval contains 0 and lies inside ±2 %; *inconclusive* = the interval contains 0 and reaches beyond the margin. † = the bootstrap interval gives a different verdict. ‡ = the whole interval lies beyond the margin.

## Reproduction of documented values

All 0 documented values checked were reproduced.

## Q1 (primary). Single, 28 fresh days: surge vs adaptive, mean waiting time

`Q1-single-surge-vs-adaptive-wait`; candidate `controller=predictive(w=0.25,h=5)@i1_surge` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 28 | 6.87 | 6.87 | -0.00 | -0.0 | -2.2 … +2.1 | -1.9 … +2.1 | 0.616 | 0.851 | -0.01 | 15/28 | inconclusive |

## Q2 (primary). Single, 28 fresh days: surge vs adaptive, worst-direction mean wait

`Q2-single-surge-vs-adaptive-worst-direction`; candidate `controller=predictive(w=0.25,h=5)@i1_surge` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst_direction_avg_wait | 28 | 7.89 | 7.93 | +0.04 | +0.5 | -2.8 … +3.7 | -2.1 … +3.9 | 0.767 | 0.851 | 0.05 | 13/28 | inconclusive |

## Q3 (secondary). Single, 28 fresh days: surge vs the confirmation-1 controller

`Q3-single-surge-vs-confirmed`; candidate `controller=predictive(w=0.25,h=5)@i1_surge` vs baseline `controller=predictive(w=0.25,h=5)@baseline`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 28 | 6.62 | 6.87 | +0.25 | +3.8 | +1.8 … +5.7 | +2.0 … +5.7 | 0.000 | 0.001 | 0.75 | 5/28 | inferior, practically significant |
| worst_direction_avg_wait | 28 | 8.11 | 7.93 | -0.18 | -2.2 | -4.4 … -0.1 | -4.2 … -0.3 | 0.034 | 0.087 | -0.41 | 19/28 | superior, practically significant |

## R (secondary, replication of confirmation 1). Single, 28 fresh days: 0.25@baseline vs adaptive

`R-single-confirmed-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)@baseline` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 28 | 6.87 | 6.62 | -0.25 | -3.7 | -5.3 … -2.0 | -5.3 … -2.2 | 0.000 | 0.000 | -0.87 | 24/28 | superior, practically significant‡ |
| worst_direction_avg_wait | 28 | 7.89 | 8.11 | +0.22 | +2.8 | -1.3 … +6.8 | -0.6 … +7.0 | 0.172 | 0.036 | 0.26 | 8/28 | inconclusive |

## S (secondary). Single, demand x1.5, 14 fresh days: surge vs adaptive

`S-single-demand-1.50-surge-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)@i1_surge` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 14 | 43.37 | 43.55 | +0.18 | +0.4 | -1.5 … +2.3 | -1.2 … +2.0 | 0.326 | 0.180 | 0.13 | 4/14 | inconclusive |
| worst_direction_avg_wait | 14 | 53.74 | 53.32 | -0.42 | -0.8 | -3.1 … +1.5 | -2.9 … +1.1 | 0.626 | 1.000 | -0.20 | 7/14 | inconclusive |
| max_waiting_time | 14 | 1256.29 | 1250.36 | -5.93 | -0.5 | -4.5 … +3.5 | -3.6 … +3.3 | 0.363 | 0.581 | -0.07 | 8/14 | inconclusive |
| teleports | 14 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/14 | identical |

## S (secondary). Single, demand x1.5, 14 fresh days: surge vs 0.25@baseline

`S-single-demand-1.50-surge-vs-confirmed`; candidate `controller=predictive(w=0.25,h=5)@i1_surge` vs baseline `controller=predictive(w=0.25,h=5)@baseline`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 14 | 44.73 | 43.55 | -1.18 | -2.6 | -5.0 … -0.3 | -4.7 … -0.5 | 0.068 | 0.424 | -0.64 | 9/14 | superior, practically significant |
| worst_direction_avg_wait | 14 | 55.17 | 53.32 | -1.85 | -3.4 | -6.2 … -0.5 | -5.9 … -0.9 | 0.058 | 0.424 | -0.67 | 9/14 | superior, practically significant |

## Exploratory. Grid, 7 fresh days: surge vs adaptive

`X-grid-surge-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)@i1_surge` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.03 | 10.07 | +0.04 | +0.4 | -0.9 … +1.7 | -0.6 … +1.3 | 0.469 | 1.000 | 0.28 | 3/7 | equivalent within ±2 % |
| worst_direction_avg_wait | 7 | 11.10 | 11.08 | -0.02 | -0.2 | -3.5 … +3.1 | -2.7 … +2.2 | 0.938 | 1.000 | -0.06 | 3/7 | inconclusive |

## Exploratory. Grid, 7 fresh days: surge vs 0.25@baseline

`X-grid-surge-vs-confirmed`; candidate `controller=predictive(w=0.25,h=5)@i1_surge` vs baseline `controller=predictive(w=0.25,h=5)@baseline`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.02 | 10.07 | +0.05 | +0.5 | -1.8 … +2.7 | -0.8 … +2.4 | 0.812 | 1.000 | 0.19 | 4/7 | inconclusive |
| worst_direction_avg_wait | 7 | 12.48 | 11.08 | -1.41 | -11.3 | -14.5 … -8.1 | -13.9 … -9.1 | 0.016 | 0.016 | -3.25 | 7/7 | superior, practically significant‡ |

## Exploratory. Grid, 7 fresh days: 0.25@baseline vs adaptive

`X-grid-confirmed-vs-adaptive`; candidate `controller=predictive(w=0.25,h=5)@baseline` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_waiting_time | 7 | 10.03 | 10.02 | -0.01 | -0.1 | -2.3 … +2.2 | -1.8 … +1.6 | 0.938 | 1.000 | -0.03 | 4/7 | inconclusive† |
| worst_direction_avg_wait | 7 | 11.10 | 12.48 | +1.38 | +12.4 | +8.4 … +16.5 | +9.6 … +15.5 | 0.016 | 0.016 | 2.84 | 0/7 | inferior, practically significant‡ |

## Exploratory. Single, 28 fresh days: surge vs adaptive, further metrics

`X-single-surge-vs-adaptive-metrics`; candidate `controller=predictive(w=0.25,h=5)@i1_surge` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| avg_travel_time | 28 | 60.46 | 60.45 | -0.01 | -0.0 | -0.4 … +0.3 | -0.4 … +0.3 | 0.873 | 0.345 | -0.02 | 11/28 | equivalent within ±2 % |
| avg_queue_length | 28 | 2.81 | 2.81 | -0.00 | -0.0 | -2.6 … +2.5 | -2.2 … +2.6 | 0.699 | 0.851 | -0.00 | 15/28 | inconclusive |
| max_queue_length | 28 | 21.36 | 21.00 | -0.36 | -1.7 | -7.9 … +4.6 | -7.0 … +4.7 | 0.154 | 0.210 | -0.10 | 15/28 | inconclusive |
| fairness_jain_wait | 28 | 0.98 | 0.98 | +0.00 | +0.0 | -0.1 … +0.2 | -0.1 … +0.1 | 0.554 | 0.851 | 0.06 | 13/28 | equivalent within ±2 % |
| am_peak_avg_waiting_time | 28 | 9.05 | 8.98 | -0.07 | -0.8 | -3.8 … +2.1 | -3.8 … +1.8 | 0.802 | 1.000 | -0.11 | 14/28 | inconclusive |
| pm_peak_avg_waiting_time | 28 | 9.46 | 9.54 | +0.07 | +0.8 | -4.2 … +5.8 | -3.1 … +6.2 | 0.524 | 0.572 | 0.06 | 16/28 | inconclusive |
| incident_avg_waiting_time | 8 | 11.25 | 11.26 | +0.01 | +0.0 | -4.1 … +4.2 | -3.5 … +2.7 | 0.641 | 0.289 | 0.01 | 2/8 | inconclusive |
| p95_waiting_time | 28 | 23.27 | 23.25 | -0.02 | -0.1 | -2.7 … +2.5 | -2.6 … +2.4 | 0.959 | 1.000 | -0.01 | 5/28 | inconclusive |
| max_waiting_time | 28 | 167.07 | 156.07 | -11.00 | -6.6 | -18.3 … +5.2 | -18.5 … +3.6 | 0.155 | 0.185 | -0.22 | 18/28 | inconclusive |
| teleports | 28 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/28 | identical |
| colliding_vehicles | 28 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/28 | identical |
| emergency_stops | 28 | 0.00 | 0.00 | +0.00 | – | – … – | – … – | – | – | – | 0/28 | identical |

## Exploratory. Single, 28 fresh days: surge vs adaptive per day type

`X-single-surge-vs-adaptive-by-day-type`; candidate `controller=predictive(w=0.25,h=5)@i1_surge` vs baseline `controller=adaptive`; paired by day; documented in docs/preregistration2.md §4.

Seeds identical in every pair: yes.

| Group | Metric | n | Baseline | Candidate | Δ | Δ % | 95 % CI (Δ %) | Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| friday | avg_waiting_time | 4 | 9.50 | 9.81 | +0.31 | +3.3 | -10.2 … +16.8 | -2.0 … +11.4 | 1.000 | 1.000 | 0.39 | 2/4 | inconclusive |
| friday | worst_direction_avg_wait | 4 | 11.43 | 12.10 | +0.68 | +5.9 | -16.3 … +28.2 | -2.3 … +19.8 | 0.875 | 1.000 | 0.43 | 2/4 | inconclusive |
| saturday | avg_waiting_time | 4 | 4.43 | 4.44 | +0.01 | +0.2 | -2.1 … +2.4 | -1.2 … +1.2 | 0.875 | 0.625 | 0.11 | 1/4 | inconclusive† |
| saturday | worst_direction_avg_wait | 4 | 4.84 | 4.78 | -0.06 | -1.2 | -3.0 … +0.7 | -2.0 … -0.1 | 0.250 | 0.625 | -0.98 | 3/4 | inconclusive† |
| sunday | avg_waiting_time | 4 | 3.91 | 3.93 | +0.02 | +0.4 | -2.2 … +3.1 | -0.6 … +2.1 | 0.875 | 0.625 | 0.26 | 3/4 | inconclusive |
| sunday | worst_direction_avg_wait | 4 | 3.97 | 4.04 | +0.06 | +1.6 | -3.8 … +7.1 | -0.9 … +5.0 | 0.625 | 0.625 | 0.48 | 1/4 | inconclusive |
| weekday | avg_waiting_time | 16 | 7.56 | 7.47 | -0.09 | -1.2 | -3.3 … +1.0 | -3.2 … +0.5 | 0.433 | 0.804 | -0.29 | 9/16 | inconclusive |
| weekday | worst_direction_avg_wait | 16 | 8.75 | 8.64 | -0.11 | -1.2 | -3.7 … +1.2 | -3.5 … +0.8 | 0.632 | 0.804 | -0.27 | 7/16 | inconclusive |
