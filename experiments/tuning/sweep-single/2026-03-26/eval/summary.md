# Day evaluation: val days 2026-03-26..2026-03-26

SYNTHETIC / SIMULATED. Network single. Prediction model(s) random_forest_v2. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 6.56 | 2.86 | 20.00 | 59.79 | 0.83 | 1663.19 | 123.38 | 0.99 | 7.00 |
| predictive(w=0.25,h=5)@baseline | 6.56 | 2.85 | 20.00 | 59.78 | 0.82 | 1663.06 | 123.29 | 0.99 | 7.69 |
| predictive(w=0.25,h=5)@i1_surge | 6.56 | 2.86 | 21.00 | 59.84 | 0.84 | 1663.19 | 123.58 | 0.99 | 7.05 |
| predictive(w=0.25,h=5)@i1_surge_900 | 6.78 | 2.95 | 20.00 | 60.23 | 0.85 | 1663.19 | 124.10 | 0.98 | 7.40 |
| predictive(w=0.25,h=5)@i2_cap | 6.65 | 2.90 | 20.00 | 59.94 | 0.84 | 1663.19 | 123.64 | 0.99 | 7.12 |
| predictive(w=0.25,h=5)@i2_cap_025 | 6.56 | 2.86 | 20.00 | 59.79 | 0.83 | 1663.19 | 123.38 | 0.99 | 7.00 |
| predictive(w=0.25,h=5)@i2_waiting_only | 6.92 | 3.03 | 20.00 | 60.46 | 0.87 | 1663.12 | 124.55 | 0.98 | 7.60 |
| predictive(w=0.25,h=5)@i3_guard | 6.56 | 2.85 | 20.00 | 59.78 | 0.82 | 1663.06 | 123.29 | 0.99 | 7.69 |
| predictive(w=0.25,h=5)@i3_guard_15 | 6.39 | 2.78 | 21.00 | 59.48 | 0.80 | 1663.06 | 122.77 | 0.99 | 7.47 |
| predictive(w=0.5,h=5)@baseline | 7.01 | 3.06 | 20.00 | 60.14 | 0.81 | 1663.19 | 123.64 | 0.95 | 9.62 |
| predictive(w=0.5,h=5)@i1_surge | 6.68 | 2.91 | 20.00 | 59.95 | 0.84 | 1663.12 | 123.68 | 0.99 | 7.03 |
| predictive(w=0.5,h=5)@i1_surge_900 | 6.61 | 2.88 | 20.00 | 59.89 | 0.84 | 1663.12 | 123.58 | 0.98 | 7.10 |
| predictive(w=0.5,h=5)@i2_cap | 6.56 | 2.86 | 20.00 | 59.79 | 0.83 | 1663.19 | 123.38 | 0.99 | 7.00 |
| predictive(w=0.5,h=5)@i2_cap_025 | 6.56 | 2.86 | 20.00 | 59.79 | 0.83 | 1663.19 | 123.38 | 0.99 | 7.00 |
| predictive(w=0.5,h=5)@i2_waiting_only | 7.35 | 3.23 | 21.00 | 61.27 | 0.92 | 1663.12 | 125.86 | 0.97 | 8.29 |
| predictive(w=0.5,h=5)@i3_guard | 7.01 | 3.06 | 20.00 | 60.14 | 0.81 | 1663.19 | 123.64 | 0.95 | 9.62 |
| predictive(w=0.5,h=5)@i3_guard_15 | 6.98 | 3.04 | 21.00 | 60.14 | 0.82 | 1663.06 | 123.70 | 0.95 | 9.58 |
| predictive(w=1,h=5)@baseline | 9.44 | 4.16 | 26.00 | 63.14 | 0.88 | 1663.06 | 128.13 | 0.80 | 16.61 |
| predictive(w=1,h=5)@i1_surge | 6.73 | 2.93 | 20.00 | 60.04 | 0.84 | 1663.06 | 123.82 | 0.99 | 7.33 |
| predictive(w=1,h=5)@i1_surge_900 | 6.51 | 2.84 | 19.00 | 59.75 | 0.82 | 1663.06 | 123.34 | 0.99 | 7.16 |
| predictive(w=1,h=5)@i2_cap | 6.56 | 2.86 | 20.00 | 59.79 | 0.83 | 1663.19 | 123.38 | 0.99 | 7.00 |
| predictive(w=1,h=5)@i2_cap_025 | 6.56 | 2.86 | 20.00 | 59.79 | 0.83 | 1663.19 | 123.38 | 0.99 | 7.00 |
| predictive(w=1,h=5)@i2_waiting_only | 7.29 | 3.20 | 22.00 | 61.19 | 0.92 | 1663.12 | 125.77 | 0.97 | 8.43 |
| predictive(w=1,h=5)@i3_guard | 9.41 | 4.16 | 25.00 | 63.05 | 0.88 | 1663.06 | 127.98 | 0.81 | 16.23 |
| predictive(w=1,h=5)@i3_guard_15 | 8.79 | 3.87 | 21.00 | 62.23 | 0.85 | 1663.06 | 126.73 | 0.84 | 14.49 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.33 | 4.45 | 20.00 | 63.13 |
| predictive(w=0.25,h=5)@baseline | 8.23 | 4.39 | 20.00 | 62.97 |
| predictive(w=0.25,h=5)@i1_surge | 7.83 | 4.18 | 21.00 | 62.27 |
| predictive(w=0.25,h=5)@i1_surge_900 | 8.80 | 4.70 | 20.00 | 64.14 |
| predictive(w=0.25,h=5)@i2_cap | 8.14 | 4.34 | 20.00 | 62.80 |
| predictive(w=0.25,h=5)@i2_cap_025 | 8.33 | 4.45 | 20.00 | 63.13 |
| predictive(w=0.25,h=5)@i2_waiting_only | 8.55 | 4.59 | 20.00 | 63.68 |
| predictive(w=0.25,h=5)@i3_guard | 8.23 | 4.39 | 20.00 | 62.97 |
| predictive(w=0.25,h=5)@i3_guard_15 | 8.04 | 4.30 | 21.00 | 62.58 |
| predictive(w=0.5,h=5)@baseline | 8.53 | 4.54 | 20.00 | 63.09 |
| predictive(w=0.5,h=5)@i1_surge | 7.71 | 4.10 | 20.00 | 62.01 |
| predictive(w=0.5,h=5)@i1_surge_900 | 7.89 | 4.21 | 20.00 | 62.43 |
| predictive(w=0.5,h=5)@i2_cap | 8.33 | 4.45 | 20.00 | 63.13 |
| predictive(w=0.5,h=5)@i2_cap_025 | 8.33 | 4.45 | 20.00 | 63.13 |
| predictive(w=0.5,h=5)@i2_waiting_only | 8.92 | 4.79 | 20.00 | 64.44 |
| predictive(w=0.5,h=5)@i3_guard | 8.53 | 4.54 | 20.00 | 63.09 |
| predictive(w=0.5,h=5)@i3_guard_15 | 8.44 | 4.51 | 21.00 | 63.04 |
| predictive(w=1,h=5)@baseline | 10.67 | 5.72 | 24.00 | 65.90 |
| predictive(w=1,h=5)@i1_surge | 8.24 | 4.39 | 20.00 | 62.87 |
| predictive(w=1,h=5)@i1_surge_900 | 8.13 | 4.34 | 19.00 | 62.82 |
| predictive(w=1,h=5)@i2_cap | 8.33 | 4.45 | 20.00 | 63.13 |
| predictive(w=1,h=5)@i2_cap_025 | 8.33 | 4.45 | 20.00 | 63.13 |
| predictive(w=1,h=5)@i2_waiting_only | 8.83 | 4.75 | 19.00 | 64.24 |
| predictive(w=1,h=5)@i3_guard | 10.72 | 5.77 | 24.00 | 65.92 |
| predictive(w=1,h=5)@i3_guard_15 | 10.40 | 5.60 | 21.00 | 65.53 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.78 | 5.33 | 16.00 | 63.46 |
| predictive(w=0.25,h=5)@baseline | 9.13 | 5.52 | 17.00 | 63.80 |
| predictive(w=0.25,h=5)@i1_surge | 9.06 | 5.53 | 19.00 | 64.04 |
| predictive(w=0.25,h=5)@i1_surge_900 | 9.40 | 5.72 | 19.00 | 64.46 |
| predictive(w=0.25,h=5)@i2_cap | 9.32 | 5.70 | 19.00 | 64.33 |
| predictive(w=0.25,h=5)@i2_cap_025 | 8.78 | 5.33 | 16.00 | 63.46 |
| predictive(w=0.25,h=5)@i2_waiting_only | 10.02 | 6.15 | 18.00 | 65.53 |
| predictive(w=0.25,h=5)@i3_guard | 9.13 | 5.52 | 17.00 | 63.80 |
| predictive(w=0.25,h=5)@i3_guard_15 | 8.60 | 5.19 | 19.00 | 63.00 |
| predictive(w=0.5,h=5)@baseline | 9.75 | 5.93 | 20.00 | 64.39 |
| predictive(w=0.5,h=5)@i1_surge | 9.82 | 6.00 | 18.00 | 64.97 |
| predictive(w=0.5,h=5)@i1_surge_900 | 9.50 | 5.78 | 19.00 | 64.55 |
| predictive(w=0.5,h=5)@i2_cap | 8.78 | 5.33 | 16.00 | 63.46 |
| predictive(w=0.5,h=5)@i2_cap_025 | 8.78 | 5.33 | 16.00 | 63.46 |
| predictive(w=0.5,h=5)@i2_waiting_only | 11.12 | 6.88 | 21.00 | 67.57 |
| predictive(w=0.5,h=5)@i3_guard | 9.75 | 5.93 | 20.00 | 64.39 |
| predictive(w=0.5,h=5)@i3_guard_15 | 9.51 | 5.78 | 18.00 | 64.08 |
| predictive(w=1,h=5)@baseline | 13.90 | 8.60 | 26.00 | 69.93 |
| predictive(w=1,h=5)@i1_surge | 9.24 | 5.62 | 17.00 | 64.20 |
| predictive(w=1,h=5)@i1_surge_900 | 8.88 | 5.40 | 18.00 | 63.63 |
| predictive(w=1,h=5)@i2_cap | 8.78 | 5.33 | 16.00 | 63.46 |
| predictive(w=1,h=5)@i2_cap_025 | 8.78 | 5.33 | 16.00 | 63.46 |
| predictive(w=1,h=5)@i2_waiting_only | 10.91 | 6.74 | 22.00 | 67.35 |
| predictive(w=1,h=5)@i3_guard | 13.75 | 8.51 | 25.00 | 69.64 |
| predictive(w=1,h=5)@i3_guard_15 | 12.01 | 7.41 | 20.00 | 67.24 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_north | avg_queue_south | avg_queue_east | avg_queue_west |
|---|---:|---:|---:|---:|
| adaptive | 0.88 | 0.39 | 0.81 | 0.79 |
| predictive(w=0.25,h=5)@baseline | 1.00 | 0.43 | 0.73 | 0.70 |
| predictive(w=0.25,h=5)@i1_surge | 0.86 | 0.38 | 0.81 | 0.80 |
| predictive(w=0.25,h=5)@i1_surge_900 | 0.96 | 0.38 | 0.84 | 0.77 |
| predictive(w=0.25,h=5)@i2_cap | 0.90 | 0.38 | 0.82 | 0.80 |
| predictive(w=0.25,h=5)@i2_cap_025 | 0.88 | 0.39 | 0.81 | 0.79 |
| predictive(w=0.25,h=5)@i2_waiting_only | 0.94 | 0.38 | 0.88 | 0.83 |
| predictive(w=0.25,h=5)@i3_guard | 1.00 | 0.43 | 0.73 | 0.70 |
| predictive(w=0.25,h=5)@i3_guard_15 | 0.97 | 0.41 | 0.70 | 0.70 |
| predictive(w=0.5,h=5)@baseline | 1.25 | 0.54 | 0.63 | 0.64 |
| predictive(w=0.5,h=5)@i1_surge | 0.90 | 0.39 | 0.80 | 0.82 |
| predictive(w=0.5,h=5)@i1_surge_900 | 0.92 | 0.38 | 0.79 | 0.80 |
| predictive(w=0.5,h=5)@i2_cap | 0.88 | 0.39 | 0.81 | 0.79 |
| predictive(w=0.5,h=5)@i2_cap_025 | 0.88 | 0.39 | 0.81 | 0.79 |
| predictive(w=0.5,h=5)@i2_waiting_only | 0.94 | 0.38 | 0.96 | 0.94 |
| predictive(w=0.5,h=5)@i3_guard | 1.25 | 0.54 | 0.63 | 0.64 |
| predictive(w=0.5,h=5)@i3_guard_15 | 1.25 | 0.53 | 0.65 | 0.63 |
| predictive(w=1,h=5)@baseline | 2.18 | 0.82 | 0.60 | 0.57 |
| predictive(w=1,h=5)@i1_surge | 0.95 | 0.41 | 0.81 | 0.76 |
| predictive(w=1,h=5)@i1_surge_900 | 0.93 | 0.39 | 0.73 | 0.79 |
| predictive(w=1,h=5)@i2_cap | 0.88 | 0.39 | 0.81 | 0.79 |
| predictive(w=1,h=5)@i2_cap_025 | 0.88 | 0.39 | 0.81 | 0.79 |
| predictive(w=1,h=5)@i2_waiting_only | 0.92 | 0.38 | 0.98 | 0.92 |
| predictive(w=1,h=5)@i3_guard | 2.13 | 0.84 | 0.61 | 0.57 |
| predictive(w=1,h=5)@i3_guard_15 | 1.90 | 0.80 | 0.60 | 0.58 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 0/1 | +0.01 | +0.1% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 1/1 | -0.01 | -0.2% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +0.69 | +9.8% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 1/1 | -0.10 | -1.2% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.35 | +4.0% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.00 | +0.1% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 0/1 | +1.00 | +5.0% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.05 | +0.7% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.51 | -6.1% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.28 | +3.2% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.22 | +3.4% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.10 | +3.3% |
| predictive(w=0.25,h=5)@i1_surge_900 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.40 | +5.7% |
| predictive(w=0.25,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.46 | +5.6% |
| predictive(w=0.25,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.62 | +7.0% |
| predictive(w=0.25,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.09 | +1.4% |
| predictive(w=0.25,h=5)@i2_cap | avg_queue_length | 0/1 | +0.05 | +1.6% |
| predictive(w=0.25,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +0.11 | +1.6% |
| predictive(w=0.25,h=5)@i2_cap | am_peak_avg_waiting_time | 1/1 | -0.19 | -2.3% |
| predictive(w=0.25,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.54 | +6.2% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.36 | +5.5% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.18 | +6.2% |
| predictive(w=0.25,h=5)@i2_waiting_only | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.59 | +8.5% |
| predictive(w=0.25,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.21 | +2.6% |
| predictive(w=0.25,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +1.24 | +14.1% |
| predictive(w=0.25,h=5)@i3_guard | avg_waiting_time | 0/1 | +0.01 | +0.1% |
| predictive(w=0.25,h=5)@i3_guard | avg_queue_length | 1/1 | -0.01 | -0.2% |
| predictive(w=0.25,h=5)@i3_guard | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +0.69 | +9.8% |
| predictive(w=0.25,h=5)@i3_guard | am_peak_avg_waiting_time | 1/1 | -0.10 | -1.2% |
| predictive(w=0.25,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +0.35 | +4.0% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_waiting_time | 1/1 | -0.16 | -2.5% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_queue_length | 1/1 | -0.08 | -2.7% |
| predictive(w=0.25,h=5)@i3_guard_15 | max_queue_length | 0/1 | +1.00 | +5.0% |
| predictive(w=0.25,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +0.47 | +6.7% |
| predictive(w=0.25,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 1/1 | -0.29 | -3.5% |
| predictive(w=0.25,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 1/1 | -0.18 | -2.1% |
| predictive(w=0.5,h=5)@baseline | avg_waiting_time | 0/1 | +0.45 | +6.9% |
| predictive(w=0.5,h=5)@baseline | avg_queue_length | 0/1 | +0.20 | +7.0% |
| predictive(w=0.5,h=5)@baseline | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@baseline | worst_direction_avg_wait | 0/1 | +2.61 | +37.3% |
| predictive(w=0.5,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.19 | +2.3% |
| predictive(w=0.5,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.96 | +11.0% |
| predictive(w=0.5,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.13 | +1.9% |
| predictive(w=0.5,h=5)@i1_surge | avg_queue_length | 0/1 | +0.06 | +2.0% |
| predictive(w=0.5,h=5)@i1_surge | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.02 | +0.3% |
| predictive(w=0.5,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.63 | -7.5% |
| predictive(w=0.5,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +1.04 | +11.9% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.06 | +0.9% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.03 | +0.9% |
| predictive(w=0.5,h=5)@i1_surge_900 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.09 | +1.3% |
| predictive(w=0.5,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.44 | -5.3% |
| predictive(w=0.5,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.72 | +8.2% |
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
| predictive(w=0.5,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.80 | +12.1% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.37 | +13.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | max_queue_length | 0/1 | +1.00 | +5.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +1.29 | +18.4% |
| predictive(w=0.5,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.59 | +7.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +2.34 | +26.6% |
| predictive(w=0.5,h=5)@i3_guard | avg_waiting_time | 0/1 | +0.45 | +6.9% |
| predictive(w=0.5,h=5)@i3_guard | avg_queue_length | 0/1 | +0.20 | +7.0% |
| predictive(w=0.5,h=5)@i3_guard | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +2.61 | +37.3% |
| predictive(w=0.5,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.19 | +2.3% |
| predictive(w=0.5,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +0.96 | +11.0% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +0.43 | +6.5% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.19 | +6.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | max_queue_length | 0/1 | +1.00 | +5.0% |
| predictive(w=0.5,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +2.58 | +36.9% |
| predictive(w=0.5,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.11 | +1.3% |
| predictive(w=0.5,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +0.73 | +8.3% |
| predictive(w=1,h=5)@baseline | avg_waiting_time | 0/1 | +2.88 | +44.0% |
| predictive(w=1,h=5)@baseline | avg_queue_length | 0/1 | +1.31 | +45.7% |
| predictive(w=1,h=5)@baseline | max_queue_length | 0/1 | +6.00 | +30.0% |
| predictive(w=1,h=5)@baseline | worst_direction_avg_wait | 0/1 | +9.60 | +137.1% |
| predictive(w=1,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +2.33 | +28.0% |
| predictive(w=1,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +5.12 | +58.3% |
| predictive(w=1,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.17 | +2.6% |
| predictive(w=1,h=5)@i1_surge | avg_queue_length | 0/1 | +0.08 | +2.7% |
| predictive(w=1,h=5)@i1_surge | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.33 | +4.7% |
| predictive(w=1,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.09 | -1.1% |
| predictive(w=1,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.46 | +5.3% |
| predictive(w=1,h=5)@i1_surge_900 | avg_waiting_time | 1/1 | -0.05 | -0.7% |
| predictive(w=1,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.02 | -0.7% |
| predictive(w=1,h=5)@i1_surge_900 | max_queue_length | 1/1 | -1.00 | -5.0% |
| predictive(w=1,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.16 | +2.3% |
| predictive(w=1,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.21 | -2.5% |
| predictive(w=1,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.10 | +1.1% |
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
| predictive(w=1,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.74 | +11.2% |
| predictive(w=1,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.35 | +12.1% |
| predictive(w=1,h=5)@i2_waiting_only | max_queue_length | 0/1 | +2.00 | +10.0% |
| predictive(w=1,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +1.43 | +20.4% |
| predictive(w=1,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.50 | +6.0% |
| predictive(w=1,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +2.13 | +24.3% |
| predictive(w=1,h=5)@i3_guard | avg_waiting_time | 0/1 | +2.86 | +43.6% |
| predictive(w=1,h=5)@i3_guard | avg_queue_length | 0/1 | +1.30 | +45.4% |
| predictive(w=1,h=5)@i3_guard | max_queue_length | 0/1 | +5.00 | +25.0% |
| predictive(w=1,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +9.23 | +131.7% |
| predictive(w=1,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +2.39 | +28.6% |
| predictive(w=1,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +4.97 | +56.6% |
| predictive(w=1,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +2.23 | +34.0% |
| predictive(w=1,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +1.02 | +35.6% |
| predictive(w=1,h=5)@i3_guard_15 | max_queue_length | 0/1 | +1.00 | +5.0% |
| predictive(w=1,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +7.48 | +106.8% |
| predictive(w=1,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +2.06 | +24.8% |
| predictive(w=1,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +3.23 | +36.8% |

### Day type weekday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 6.56 | 2.86 | 20.00 | 59.79 |
| predictive(w=0.25,h=5)@baseline | 6.56 | 2.85 | 20.00 | 59.78 |
| predictive(w=0.25,h=5)@i1_surge | 6.56 | 2.86 | 21.00 | 59.84 |
| predictive(w=0.25,h=5)@i1_surge_900 | 6.78 | 2.95 | 20.00 | 60.23 |
| predictive(w=0.25,h=5)@i2_cap | 6.65 | 2.90 | 20.00 | 59.94 |
| predictive(w=0.25,h=5)@i2_cap_025 | 6.56 | 2.86 | 20.00 | 59.79 |
| predictive(w=0.25,h=5)@i2_waiting_only | 6.92 | 3.03 | 20.00 | 60.46 |
| predictive(w=0.25,h=5)@i3_guard | 6.56 | 2.85 | 20.00 | 59.78 |
| predictive(w=0.25,h=5)@i3_guard_15 | 6.39 | 2.78 | 21.00 | 59.48 |
| predictive(w=0.5,h=5)@baseline | 7.01 | 3.06 | 20.00 | 60.14 |
| predictive(w=0.5,h=5)@i1_surge | 6.68 | 2.91 | 20.00 | 59.95 |
| predictive(w=0.5,h=5)@i1_surge_900 | 6.61 | 2.88 | 20.00 | 59.89 |
| predictive(w=0.5,h=5)@i2_cap | 6.56 | 2.86 | 20.00 | 59.79 |
| predictive(w=0.5,h=5)@i2_cap_025 | 6.56 | 2.86 | 20.00 | 59.79 |
| predictive(w=0.5,h=5)@i2_waiting_only | 7.35 | 3.23 | 21.00 | 61.27 |
| predictive(w=0.5,h=5)@i3_guard | 7.01 | 3.06 | 20.00 | 60.14 |
| predictive(w=0.5,h=5)@i3_guard_15 | 6.98 | 3.04 | 21.00 | 60.14 |
| predictive(w=1,h=5)@baseline | 9.44 | 4.16 | 26.00 | 63.14 |
| predictive(w=1,h=5)@i1_surge | 6.73 | 2.93 | 20.00 | 60.04 |
| predictive(w=1,h=5)@i1_surge_900 | 6.51 | 2.84 | 19.00 | 59.75 |
| predictive(w=1,h=5)@i2_cap | 6.56 | 2.86 | 20.00 | 59.79 |
| predictive(w=1,h=5)@i2_cap_025 | 6.56 | 2.86 | 20.00 | 59.79 |
| predictive(w=1,h=5)@i2_waiting_only | 7.29 | 3.20 | 22.00 | 61.19 |
| predictive(w=1,h=5)@i3_guard | 9.41 | 4.16 | 25.00 | 63.05 |
| predictive(w=1,h=5)@i3_guard_15 | 8.79 | 3.87 | 21.00 | 62.23 |

