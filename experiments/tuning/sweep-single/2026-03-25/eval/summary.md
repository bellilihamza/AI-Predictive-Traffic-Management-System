# Day evaluation: val days 2026-03-25..2026-03-25

SYNTHETIC / SIMULATED. Network single. Prediction model(s) random_forest_v2. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 7.31 | 3.22 | 22.00 | 61.33 | 0.91 | 1673.56 | 125.79 | 0.97 | 8.16 |
| predictive(w=0.25,h=5)@baseline | 7.18 | 3.15 | 24.00 | 61.05 | 0.88 | 1673.50 | 125.12 | 0.97 | 8.93 |
| predictive(w=0.25,h=5)@i1_surge | 7.63 | 3.36 | 24.00 | 61.82 | 0.94 | 1673.50 | 126.58 | 0.97 | 8.46 |
| predictive(w=0.25,h=5)@i1_surge_900 | 7.45 | 3.28 | 21.00 | 61.49 | 0.92 | 1673.56 | 126.00 | 0.97 | 8.36 |
| predictive(w=0.25,h=5)@i2_cap | 7.48 | 3.28 | 24.00 | 61.48 | 0.92 | 1673.50 | 126.03 | 0.97 | 8.12 |
| predictive(w=0.25,h=5)@i2_cap_025 | 7.31 | 3.22 | 22.00 | 61.33 | 0.91 | 1673.56 | 125.79 | 0.97 | 8.16 |
| predictive(w=0.25,h=5)@i2_waiting_only | 7.95 | 3.52 | 24.00 | 62.52 | 0.98 | 1673.56 | 127.80 | 0.96 | 9.73 |
| predictive(w=0.25,h=5)@i3_guard | 7.18 | 3.15 | 24.00 | 61.05 | 0.88 | 1673.50 | 125.12 | 0.97 | 8.93 |
| predictive(w=0.25,h=5)@i3_guard_15 | 7.35 | 3.23 | 25.00 | 61.37 | 0.90 | 1673.50 | 125.69 | 0.97 | 9.23 |
| predictive(w=0.5,h=5)@baseline | 7.80 | 3.42 | 28.00 | 61.45 | 0.87 | 1673.50 | 125.50 | 0.92 | 11.60 |
| predictive(w=0.5,h=5)@i1_surge | 7.62 | 3.35 | 23.00 | 61.86 | 0.95 | 1673.50 | 126.64 | 0.97 | 8.30 |
| predictive(w=0.5,h=5)@i1_surge_900 | 7.54 | 3.32 | 23.00 | 61.71 | 0.93 | 1673.50 | 126.35 | 0.97 | 8.44 |
| predictive(w=0.5,h=5)@i2_cap | 7.31 | 3.22 | 22.00 | 61.33 | 0.91 | 1673.56 | 125.79 | 0.97 | 8.16 |
| predictive(w=0.5,h=5)@i2_cap_025 | 7.31 | 3.22 | 22.00 | 61.33 | 0.91 | 1673.56 | 125.79 | 0.97 | 8.16 |
| predictive(w=0.5,h=5)@i2_waiting_only | 8.05 | 3.56 | 24.00 | 62.86 | 1.00 | 1673.56 | 128.27 | 0.94 | 10.45 |
| predictive(w=0.5,h=5)@i3_guard | 7.67 | 3.37 | 28.00 | 61.24 | 0.85 | 1673.50 | 125.10 | 0.92 | 11.41 |
| predictive(w=0.5,h=5)@i3_guard_15 | 7.47 | 3.27 | 23.00 | 61.10 | 0.85 | 1673.50 | 124.93 | 0.93 | 10.82 |
| predictive(w=1,h=5)@baseline | 10.23 | 4.55 | 36.00 | 64.15 | 0.89 | 1673.50 | 129.32 | 0.75 | 19.64 |
| predictive(w=1,h=5)@i1_surge | 7.49 | 3.29 | 21.00 | 61.51 | 0.92 | 1673.50 | 126.11 | 0.98 | 8.13 |
| predictive(w=1,h=5)@i1_surge_900 | 7.53 | 3.31 | 22.00 | 61.61 | 0.92 | 1673.50 | 126.22 | 0.96 | 8.95 |
| predictive(w=1,h=5)@i2_cap | 7.31 | 3.22 | 22.00 | 61.33 | 0.91 | 1673.56 | 125.79 | 0.97 | 8.16 |
| predictive(w=1,h=5)@i2_cap_025 | 7.31 | 3.22 | 22.00 | 61.33 | 0.91 | 1673.56 | 125.79 | 0.97 | 8.16 |
| predictive(w=1,h=5)@i2_waiting_only | 8.48 | 3.77 | 24.00 | 63.93 | 1.06 | 1673.56 | 129.88 | 0.91 | 11.90 |
| predictive(w=1,h=5)@i3_guard | 10.17 | 4.52 | 34.00 | 64.14 | 0.90 | 1673.50 | 129.40 | 0.77 | 19.06 |
| predictive(w=1,h=5)@i3_guard_15 | 9.45 | 4.19 | 27.00 | 63.57 | 0.92 | 1673.50 | 128.42 | 0.81 | 16.62 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.96 | 6.61 | 22.00 | 70.11 |
| predictive(w=0.25,h=5)@baseline | 12.14 | 6.73 | 24.00 | 70.64 |
| predictive(w=0.25,h=5)@i1_surge | 12.43 | 6.89 | 24.00 | 71.02 |
| predictive(w=0.25,h=5)@i1_surge_900 | 11.27 | 6.23 | 21.00 | 69.04 |
| predictive(w=0.25,h=5)@i2_cap | 11.83 | 6.53 | 24.00 | 69.62 |
| predictive(w=0.25,h=5)@i2_cap_025 | 11.96 | 6.61 | 22.00 | 70.11 |
| predictive(w=0.25,h=5)@i2_waiting_only | 12.59 | 6.99 | 24.00 | 71.45 |
| predictive(w=0.25,h=5)@i3_guard | 12.14 | 6.73 | 24.00 | 70.64 |
| predictive(w=0.25,h=5)@i3_guard_15 | 12.70 | 7.04 | 25.00 | 71.85 |
| predictive(w=0.5,h=5)@baseline | 12.90 | 7.12 | 28.00 | 70.67 |
| predictive(w=0.5,h=5)@i1_surge | 12.50 | 6.92 | 23.00 | 71.44 |
| predictive(w=0.5,h=5)@i1_surge_900 | 12.65 | 7.01 | 23.00 | 71.50 |
| predictive(w=0.5,h=5)@i2_cap | 11.96 | 6.61 | 22.00 | 70.11 |
| predictive(w=0.5,h=5)@i2_cap_025 | 11.96 | 6.61 | 22.00 | 70.11 |
| predictive(w=0.5,h=5)@i2_waiting_only | 12.55 | 6.95 | 24.00 | 71.81 |
| predictive(w=0.5,h=5)@i3_guard | 12.71 | 7.02 | 28.00 | 70.30 |
| predictive(w=0.5,h=5)@i3_guard_15 | 11.76 | 6.49 | 23.00 | 69.57 |
| predictive(w=1,h=5)@baseline | 14.29 | 7.92 | 36.00 | 71.78 |
| predictive(w=1,h=5)@i1_surge | 11.31 | 6.24 | 21.00 | 69.08 |
| predictive(w=1,h=5)@i1_surge_900 | 12.54 | 6.94 | 22.00 | 70.83 |
| predictive(w=1,h=5)@i2_cap | 11.96 | 6.61 | 22.00 | 70.11 |
| predictive(w=1,h=5)@i2_cap_025 | 11.96 | 6.61 | 22.00 | 70.11 |
| predictive(w=1,h=5)@i2_waiting_only | 12.32 | 6.84 | 24.00 | 71.48 |
| predictive(w=1,h=5)@i3_guard | 14.87 | 8.23 | 34.00 | 72.89 |
| predictive(w=1,h=5)@i3_guard_15 | 14.62 | 8.13 | 27.00 | 74.28 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 9.02 | 5.27 | 20.00 | 64.00 |
| predictive(w=0.25,h=5)@baseline | 8.44 | 4.90 | 19.00 | 62.72 |
| predictive(w=0.25,h=5)@i1_surge | 9.55 | 5.58 | 19.00 | 64.77 |
| predictive(w=0.25,h=5)@i1_surge_900 | 9.72 | 5.67 | 18.00 | 65.06 |
| predictive(w=0.25,h=5)@i2_cap | 9.49 | 5.52 | 18.00 | 64.61 |
| predictive(w=0.25,h=5)@i2_cap_025 | 9.02 | 5.27 | 20.00 | 64.00 |
| predictive(w=0.25,h=5)@i2_waiting_only | 10.60 | 6.25 | 20.00 | 66.97 |
| predictive(w=0.25,h=5)@i3_guard | 8.44 | 4.90 | 19.00 | 62.72 |
| predictive(w=0.25,h=5)@i3_guard_15 | 8.72 | 5.05 | 20.00 | 63.19 |
| predictive(w=0.5,h=5)@baseline | 9.37 | 5.45 | 16.00 | 63.52 |
| predictive(w=0.5,h=5)@i1_surge | 9.46 | 5.52 | 20.00 | 64.61 |
| predictive(w=0.5,h=5)@i1_surge_900 | 9.08 | 5.30 | 19.00 | 64.12 |
| predictive(w=0.5,h=5)@i2_cap | 9.02 | 5.27 | 20.00 | 64.00 |
| predictive(w=0.5,h=5)@i2_cap_025 | 9.02 | 5.27 | 20.00 | 64.00 |
| predictive(w=0.5,h=5)@i2_waiting_only | 11.21 | 6.66 | 22.00 | 68.34 |
| predictive(w=0.5,h=5)@i3_guard | 9.09 | 5.29 | 15.00 | 63.06 |
| predictive(w=0.5,h=5)@i3_guard_15 | 9.10 | 5.27 | 20.00 | 63.16 |
| predictive(w=1,h=5)@baseline | 13.95 | 8.31 | 25.00 | 69.28 |
| predictive(w=1,h=5)@i1_surge | 9.82 | 5.72 | 17.00 | 65.04 |
| predictive(w=1,h=5)@i1_surge_900 | 9.51 | 5.55 | 19.00 | 64.67 |
| predictive(w=1,h=5)@i2_cap | 9.02 | 5.27 | 20.00 | 64.00 |
| predictive(w=1,h=5)@i2_cap_025 | 9.02 | 5.27 | 20.00 | 64.00 |
| predictive(w=1,h=5)@i2_waiting_only | 12.79 | 7.64 | 24.00 | 72.40 |
| predictive(w=1,h=5)@i3_guard | 13.12 | 7.80 | 24.00 | 68.15 |
| predictive(w=1,h=5)@i3_guard_15 | 10.86 | 6.41 | 18.00 | 65.29 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_north | avg_queue_south | avg_queue_east | avg_queue_west |
|---|---:|---:|---:|---:|
| adaptive | 0.97 | 0.34 | 0.83 | 1.08 |
| predictive(w=0.25,h=5)@baseline | 1.12 | 0.39 | 0.71 | 0.94 |
| predictive(w=0.25,h=5)@i1_surge | 1.03 | 0.35 | 0.86 | 1.12 |
| predictive(w=0.25,h=5)@i1_surge_900 | 0.97 | 0.35 | 0.85 | 1.10 |
| predictive(w=0.25,h=5)@i2_cap | 1.00 | 0.36 | 0.86 | 1.06 |
| predictive(w=0.25,h=5)@i2_cap_025 | 0.97 | 0.34 | 0.83 | 1.08 |
| predictive(w=0.25,h=5)@i2_waiting_only | 0.99 | 0.35 | 0.88 | 1.30 |
| predictive(w=0.25,h=5)@i3_guard | 1.12 | 0.39 | 0.71 | 0.94 |
| predictive(w=0.25,h=5)@i3_guard_15 | 1.16 | 0.39 | 0.74 | 0.95 |
| predictive(w=0.5,h=5)@baseline | 1.46 | 0.53 | 0.64 | 0.80 |
| predictive(w=0.5,h=5)@i1_surge | 1.02 | 0.35 | 0.89 | 1.09 |
| predictive(w=0.5,h=5)@i1_surge_900 | 0.98 | 0.34 | 0.88 | 1.11 |
| predictive(w=0.5,h=5)@i2_cap | 0.97 | 0.34 | 0.83 | 1.08 |
| predictive(w=0.5,h=5)@i2_cap_025 | 0.97 | 0.34 | 0.83 | 1.08 |
| predictive(w=0.5,h=5)@i2_waiting_only | 0.95 | 0.32 | 0.89 | 1.40 |
| predictive(w=0.5,h=5)@i3_guard | 1.43 | 0.53 | 0.63 | 0.78 |
| predictive(w=0.5,h=5)@i3_guard_15 | 1.36 | 0.51 | 0.64 | 0.77 |
| predictive(w=1,h=5)@baseline | 2.49 | 0.85 | 0.54 | 0.67 |
| predictive(w=1,h=5)@i1_surge | 0.99 | 0.37 | 0.86 | 1.07 |
| predictive(w=1,h=5)@i1_surge_900 | 1.01 | 0.34 | 0.78 | 1.18 |
| predictive(w=1,h=5)@i2_cap | 0.97 | 0.34 | 0.83 | 1.08 |
| predictive(w=1,h=5)@i2_cap_025 | 0.97 | 0.34 | 0.83 | 1.08 |
| predictive(w=1,h=5)@i2_waiting_only | 0.91 | 0.33 | 0.93 | 1.60 |
| predictive(w=1,h=5)@i3_guard | 2.41 | 0.86 | 0.56 | 0.70 |
| predictive(w=1,h=5)@i3_guard_15 | 2.10 | 0.79 | 0.59 | 0.71 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 1/1 | -0.13 | -1.7% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 1/1 | -0.06 | -1.9% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 0/1 | +2.00 | +9.1% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +0.77 | +9.5% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.18 | +1.5% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 1/1 | -0.58 | -6.4% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.32 | +4.4% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.15 | +4.5% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 0/1 | +2.00 | +9.1% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.30 | +3.7% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.47 | +3.9% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.53 | +5.9% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.14 | +1.9% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.06 | +1.9% |
| predictive(w=0.25,h=5)@i1_surge_900 | max_queue_length | 1/1 | -1.00 | -4.5% |
| predictive(w=0.25,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.20 | +2.5% |
| predictive(w=0.25,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.69 | -5.8% |
| predictive(w=0.25,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.71 | +7.8% |
| predictive(w=0.25,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.17 | +2.3% |
| predictive(w=0.25,h=5)@i2_cap | avg_queue_length | 0/1 | +0.07 | +2.1% |
| predictive(w=0.25,h=5)@i2_cap | max_queue_length | 0/1 | +2.00 | +9.1% |
| predictive(w=0.25,h=5)@i2_cap | worst_direction_avg_wait | 1/1 | -0.04 | -0.5% |
| predictive(w=0.25,h=5)@i2_cap | am_peak_avg_waiting_time | 1/1 | -0.12 | -1.0% |
| predictive(w=0.25,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.47 | +5.2% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.64 | +8.8% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.30 | +9.4% |
| predictive(w=0.25,h=5)@i2_waiting_only | max_queue_length | 0/1 | +2.00 | +9.1% |
| predictive(w=0.25,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +1.57 | +19.3% |
| predictive(w=0.25,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.63 | +5.3% |
| predictive(w=0.25,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +1.58 | +17.5% |
| predictive(w=0.25,h=5)@i3_guard | avg_waiting_time | 1/1 | -0.13 | -1.7% |
| predictive(w=0.25,h=5)@i3_guard | avg_queue_length | 1/1 | -0.06 | -1.9% |
| predictive(w=0.25,h=5)@i3_guard | max_queue_length | 0/1 | +2.00 | +9.1% |
| predictive(w=0.25,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +0.77 | +9.5% |
| predictive(w=0.25,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.18 | +1.5% |
| predictive(w=0.25,h=5)@i3_guard | pm_peak_avg_waiting_time | 1/1 | -0.58 | -6.4% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +0.04 | +0.5% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.01 | +0.4% |
| predictive(w=0.25,h=5)@i3_guard_15 | max_queue_length | 0/1 | +3.00 | +13.6% |
| predictive(w=0.25,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +1.07 | +13.1% |
| predictive(w=0.25,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.74 | +6.2% |
| predictive(w=0.25,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 1/1 | -0.30 | -3.3% |
| predictive(w=0.5,h=5)@baseline | avg_waiting_time | 0/1 | +0.49 | +6.8% |
| predictive(w=0.5,h=5)@baseline | avg_queue_length | 0/1 | +0.21 | +6.5% |
| predictive(w=0.5,h=5)@baseline | max_queue_length | 0/1 | +6.00 | +27.3% |
| predictive(w=0.5,h=5)@baseline | worst_direction_avg_wait | 0/1 | +3.44 | +42.2% |
| predictive(w=0.5,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.95 | +7.9% |
| predictive(w=0.5,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.35 | +3.9% |
| predictive(w=0.5,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.31 | +4.2% |
| predictive(w=0.5,h=5)@i1_surge | avg_queue_length | 0/1 | +0.14 | +4.3% |
| predictive(w=0.5,h=5)@i1_surge | max_queue_length | 0/1 | +1.00 | +4.5% |
| predictive(w=0.5,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.14 | +1.8% |
| predictive(w=0.5,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.54 | +4.5% |
| predictive(w=0.5,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.45 | +4.9% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.23 | +3.1% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.10 | +3.1% |
| predictive(w=0.5,h=5)@i1_surge_900 | max_queue_length | 0/1 | +1.00 | +4.5% |
| predictive(w=0.5,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.28 | +3.5% |
| predictive(w=0.5,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.69 | +5.8% |
| predictive(w=0.5,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.06 | +0.7% |
| predictive(w=0.5,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.74 | +10.2% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.35 | +10.9% |
| predictive(w=0.5,h=5)@i2_waiting_only | max_queue_length | 0/1 | +2.00 | +9.1% |
| predictive(w=0.5,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +2.29 | +28.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.60 | +5.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +2.19 | +24.3% |
| predictive(w=0.5,h=5)@i3_guard | avg_waiting_time | 0/1 | +0.36 | +5.0% |
| predictive(w=0.5,h=5)@i3_guard | avg_queue_length | 0/1 | +0.15 | +4.7% |
| predictive(w=0.5,h=5)@i3_guard | max_queue_length | 0/1 | +6.00 | +27.3% |
| predictive(w=0.5,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +3.25 | +39.8% |
| predictive(w=0.5,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.75 | +6.3% |
| predictive(w=0.5,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +0.07 | +0.7% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +0.16 | +2.2% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.06 | +1.9% |
| predictive(w=0.5,h=5)@i3_guard_15 | max_queue_length | 0/1 | +1.00 | +4.5% |
| predictive(w=0.5,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +2.66 | +32.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 1/1 | -0.20 | -1.7% |
| predictive(w=0.5,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +0.08 | +0.9% |
| predictive(w=1,h=5)@baseline | avg_waiting_time | 0/1 | +2.92 | +40.0% |
| predictive(w=1,h=5)@baseline | avg_queue_length | 0/1 | +1.33 | +41.5% |
| predictive(w=1,h=5)@baseline | max_queue_length | 0/1 | +14.00 | +63.6% |
| predictive(w=1,h=5)@baseline | worst_direction_avg_wait | 0/1 | +11.48 | +140.8% |
| predictive(w=1,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +2.33 | +19.5% |
| predictive(w=1,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +4.93 | +54.7% |
| predictive(w=1,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.18 | +2.5% |
| predictive(w=1,h=5)@i1_surge | avg_queue_length | 0/1 | +0.08 | +2.4% |
| predictive(w=1,h=5)@i1_surge | max_queue_length | 1/1 | -1.00 | -4.5% |
| predictive(w=1,h=5)@i1_surge | worst_direction_avg_wait | 1/1 | -0.02 | -0.3% |
| predictive(w=1,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.65 | -5.5% |
| predictive(w=1,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.81 | +8.9% |
| predictive(w=1,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.22 | +3.0% |
| predictive(w=1,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.10 | +3.0% |
| predictive(w=1,h=5)@i1_surge_900 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.80 | +9.7% |
| predictive(w=1,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.58 | +4.9% |
| predictive(w=1,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.49 | +5.4% |
| predictive(w=1,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +1.17 | +16.0% |
| predictive(w=1,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.55 | +17.1% |
| predictive(w=1,h=5)@i2_waiting_only | max_queue_length | 0/1 | +2.00 | +9.1% |
| predictive(w=1,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +3.74 | +45.8% |
| predictive(w=1,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.36 | +3.0% |
| predictive(w=1,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +3.78 | +41.9% |
| predictive(w=1,h=5)@i3_guard | avg_waiting_time | 0/1 | +2.86 | +39.1% |
| predictive(w=1,h=5)@i3_guard | avg_queue_length | 0/1 | +1.30 | +40.5% |
| predictive(w=1,h=5)@i3_guard | max_queue_length | 0/1 | +12.00 | +54.5% |
| predictive(w=1,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +10.90 | +133.6% |
| predictive(w=1,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +2.91 | +24.4% |
| predictive(w=1,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +4.10 | +45.5% |
| predictive(w=1,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +2.14 | +29.2% |
| predictive(w=1,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.98 | +30.3% |
| predictive(w=1,h=5)@i3_guard_15 | max_queue_length | 0/1 | +5.00 | +22.7% |
| predictive(w=1,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +8.47 | +103.8% |
| predictive(w=1,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +2.66 | +22.2% |
| predictive(w=1,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +1.84 | +20.4% |

### Day type weekday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.31 | 3.22 | 22.00 | 61.33 |
| predictive(w=0.25,h=5)@baseline | 7.18 | 3.15 | 24.00 | 61.05 |
| predictive(w=0.25,h=5)@i1_surge | 7.63 | 3.36 | 24.00 | 61.82 |
| predictive(w=0.25,h=5)@i1_surge_900 | 7.45 | 3.28 | 21.00 | 61.49 |
| predictive(w=0.25,h=5)@i2_cap | 7.48 | 3.28 | 24.00 | 61.48 |
| predictive(w=0.25,h=5)@i2_cap_025 | 7.31 | 3.22 | 22.00 | 61.33 |
| predictive(w=0.25,h=5)@i2_waiting_only | 7.95 | 3.52 | 24.00 | 62.52 |
| predictive(w=0.25,h=5)@i3_guard | 7.18 | 3.15 | 24.00 | 61.05 |
| predictive(w=0.25,h=5)@i3_guard_15 | 7.35 | 3.23 | 25.00 | 61.37 |
| predictive(w=0.5,h=5)@baseline | 7.80 | 3.42 | 28.00 | 61.45 |
| predictive(w=0.5,h=5)@i1_surge | 7.62 | 3.35 | 23.00 | 61.86 |
| predictive(w=0.5,h=5)@i1_surge_900 | 7.54 | 3.32 | 23.00 | 61.71 |
| predictive(w=0.5,h=5)@i2_cap | 7.31 | 3.22 | 22.00 | 61.33 |
| predictive(w=0.5,h=5)@i2_cap_025 | 7.31 | 3.22 | 22.00 | 61.33 |
| predictive(w=0.5,h=5)@i2_waiting_only | 8.05 | 3.56 | 24.00 | 62.86 |
| predictive(w=0.5,h=5)@i3_guard | 7.67 | 3.37 | 28.00 | 61.24 |
| predictive(w=0.5,h=5)@i3_guard_15 | 7.47 | 3.27 | 23.00 | 61.10 |
| predictive(w=1,h=5)@baseline | 10.23 | 4.55 | 36.00 | 64.15 |
| predictive(w=1,h=5)@i1_surge | 7.49 | 3.29 | 21.00 | 61.51 |
| predictive(w=1,h=5)@i1_surge_900 | 7.53 | 3.31 | 22.00 | 61.61 |
| predictive(w=1,h=5)@i2_cap | 7.31 | 3.22 | 22.00 | 61.33 |
| predictive(w=1,h=5)@i2_cap_025 | 7.31 | 3.22 | 22.00 | 61.33 |
| predictive(w=1,h=5)@i2_waiting_only | 8.48 | 3.77 | 24.00 | 63.93 |
| predictive(w=1,h=5)@i3_guard | 10.17 | 4.52 | 34.00 | 64.14 |
| predictive(w=1,h=5)@i3_guard_15 | 9.45 | 4.19 | 27.00 | 63.57 |

