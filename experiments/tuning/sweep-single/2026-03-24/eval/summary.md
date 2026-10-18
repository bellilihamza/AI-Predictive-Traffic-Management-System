# Day evaluation: val days 2026-03-24..2026-03-24

SYNTHETIC / SIMULATED. Network single. Prediction model(s) random_forest_v2. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 5.74 | 2.22 | 20.00 | 58.49 | 0.75 | 1474.44 | 120.89 | 0.99 | 6.22 |
| predictive(w=0.25,h=5)@baseline | 5.54 | 2.13 | 15.00 | 58.04 | 0.72 | 1474.44 | 119.95 | 0.99 | 6.45 |
| predictive(w=0.25,h=5)@i1_surge | 5.57 | 2.15 | 17.00 | 58.19 | 0.74 | 1474.31 | 120.32 | 1.00 | 5.80 |
| predictive(w=0.25,h=5)@i1_surge_900 | 5.72 | 2.21 | 18.00 | 58.46 | 0.75 | 1474.31 | 120.81 | 0.99 | 6.12 |
| predictive(w=0.25,h=5)@i2_cap | 5.78 | 2.23 | 20.00 | 58.53 | 0.75 | 1474.44 | 120.96 | 0.99 | 6.26 |
| predictive(w=0.25,h=5)@i2_cap_025 | 5.74 | 2.22 | 20.00 | 58.49 | 0.75 | 1474.44 | 120.89 | 0.99 | 6.22 |
| predictive(w=0.25,h=5)@i2_waiting_only | 5.86 | 2.27 | 16.00 | 58.69 | 0.77 | 1474.44 | 121.29 | 0.99 | 6.55 |
| predictive(w=0.25,h=5)@i3_guard | 5.54 | 2.13 | 15.00 | 58.04 | 0.72 | 1474.44 | 119.95 | 0.99 | 6.45 |
| predictive(w=0.25,h=5)@i3_guard_15 | 5.46 | 2.10 | 15.00 | 57.94 | 0.72 | 1474.44 | 119.75 | 0.99 | 6.32 |
| predictive(w=0.5,h=5)@baseline | 6.01 | 2.32 | 19.00 | 58.50 | 0.72 | 1474.44 | 120.42 | 0.93 | 8.15 |
| predictive(w=0.5,h=5)@i1_surge | 5.88 | 2.27 | 19.00 | 58.74 | 0.76 | 1474.38 | 121.24 | 0.99 | 6.41 |
| predictive(w=0.5,h=5)@i1_surge_900 | 5.69 | 2.19 | 18.00 | 58.37 | 0.75 | 1474.38 | 120.55 | 1.00 | 5.99 |
| predictive(w=0.5,h=5)@i2_cap | 5.74 | 2.22 | 20.00 | 58.49 | 0.75 | 1474.44 | 120.89 | 0.99 | 6.22 |
| predictive(w=0.5,h=5)@i2_cap_025 | 5.74 | 2.22 | 20.00 | 58.49 | 0.75 | 1474.44 | 120.89 | 0.99 | 6.22 |
| predictive(w=0.5,h=5)@i2_waiting_only | 5.86 | 2.27 | 15.00 | 58.68 | 0.77 | 1474.44 | 121.29 | 0.99 | 6.49 |
| predictive(w=0.5,h=5)@i3_guard | 6.01 | 2.32 | 19.00 | 58.51 | 0.71 | 1474.31 | 120.42 | 0.93 | 8.11 |
| predictive(w=0.5,h=5)@i3_guard_15 | 6.01 | 2.32 | 17.00 | 58.49 | 0.72 | 1474.38 | 120.36 | 0.93 | 8.16 |
| predictive(w=1,h=5)@baseline | 8.53 | 3.34 | 22.00 | 61.40 | 0.77 | 1474.38 | 124.71 | 0.78 | 14.33 |
| predictive(w=1,h=5)@i1_surge | 5.82 | 2.25 | 17.00 | 58.51 | 0.75 | 1474.38 | 120.89 | 0.99 | 6.49 |
| predictive(w=1,h=5)@i1_surge_900 | 5.75 | 2.22 | 20.00 | 58.50 | 0.75 | 1474.38 | 120.81 | 0.99 | 6.50 |
| predictive(w=1,h=5)@i2_cap | 5.74 | 2.22 | 20.00 | 58.49 | 0.75 | 1474.44 | 120.89 | 0.99 | 6.22 |
| predictive(w=1,h=5)@i2_cap_025 | 5.74 | 2.22 | 20.00 | 58.49 | 0.75 | 1474.44 | 120.89 | 0.99 | 6.22 |
| predictive(w=1,h=5)@i2_waiting_only | 5.86 | 2.27 | 15.00 | 58.68 | 0.77 | 1474.44 | 121.29 | 0.99 | 6.49 |
| predictive(w=1,h=5)@i3_guard | 8.59 | 3.36 | 25.00 | 61.53 | 0.77 | 1474.38 | 124.89 | 0.78 | 14.55 |
| predictive(w=1,h=5)@i3_guard_15 | 8.06 | 3.15 | 21.00 | 60.91 | 0.77 | 1474.38 | 124.06 | 0.81 | 13.13 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.47 | 3.62 | 20.00 | 61.73 |
| predictive(w=0.25,h=5)@baseline | 6.62 | 3.19 | 15.00 | 60.16 |
| predictive(w=0.25,h=5)@i1_surge | 6.95 | 3.34 | 17.00 | 60.68 |
| predictive(w=0.25,h=5)@i1_surge_900 | 7.21 | 3.48 | 18.00 | 61.24 |
| predictive(w=0.25,h=5)@i2_cap | 7.47 | 3.62 | 20.00 | 61.73 |
| predictive(w=0.25,h=5)@i2_cap_025 | 7.47 | 3.62 | 20.00 | 61.73 |
| predictive(w=0.25,h=5)@i2_waiting_only | 6.98 | 3.36 | 15.00 | 60.79 |
| predictive(w=0.25,h=5)@i3_guard | 6.62 | 3.19 | 15.00 | 60.16 |
| predictive(w=0.25,h=5)@i3_guard_15 | 6.62 | 3.19 | 15.00 | 60.16 |
| predictive(w=0.5,h=5)@baseline | 7.26 | 3.51 | 19.00 | 61.13 |
| predictive(w=0.5,h=5)@i1_surge | 7.59 | 3.67 | 19.00 | 62.02 |
| predictive(w=0.5,h=5)@i1_surge_900 | 7.07 | 3.41 | 18.00 | 61.00 |
| predictive(w=0.5,h=5)@i2_cap | 7.47 | 3.62 | 20.00 | 61.73 |
| predictive(w=0.5,h=5)@i2_cap_025 | 7.47 | 3.62 | 20.00 | 61.73 |
| predictive(w=0.5,h=5)@i2_waiting_only | 6.98 | 3.36 | 15.00 | 60.79 |
| predictive(w=0.5,h=5)@i3_guard | 7.26 | 3.51 | 19.00 | 61.13 |
| predictive(w=0.5,h=5)@i3_guard_15 | 6.87 | 3.30 | 17.00 | 60.41 |
| predictive(w=1,h=5)@baseline | 9.11 | 4.42 | 21.00 | 63.23 |
| predictive(w=1,h=5)@i1_surge | 7.19 | 3.48 | 17.00 | 61.01 |
| predictive(w=1,h=5)@i1_surge_900 | 7.37 | 3.57 | 20.00 | 61.64 |
| predictive(w=1,h=5)@i2_cap | 7.47 | 3.62 | 20.00 | 61.73 |
| predictive(w=1,h=5)@i2_cap_025 | 7.47 | 3.62 | 20.00 | 61.73 |
| predictive(w=1,h=5)@i2_waiting_only | 6.98 | 3.36 | 15.00 | 60.79 |
| predictive(w=1,h=5)@i3_guard | 9.73 | 4.72 | 25.00 | 64.32 |
| predictive(w=1,h=5)@i3_guard_15 | 9.33 | 4.53 | 21.00 | 63.63 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 6.76 | 3.62 | 12.00 | 60.17 |
| predictive(w=0.25,h=5)@baseline | 6.61 | 3.51 | 12.00 | 59.75 |
| predictive(w=0.25,h=5)@i1_surge | 6.60 | 3.53 | 12.00 | 59.93 |
| predictive(w=0.25,h=5)@i1_surge_900 | 6.79 | 3.65 | 12.00 | 60.25 |
| predictive(w=0.25,h=5)@i2_cap | 6.89 | 3.69 | 12.00 | 60.33 |
| predictive(w=0.25,h=5)@i2_cap_025 | 6.76 | 3.62 | 12.00 | 60.17 |
| predictive(w=0.25,h=5)@i2_waiting_only | 7.45 | 4.03 | 16.00 | 61.36 |
| predictive(w=0.25,h=5)@i3_guard | 6.61 | 3.51 | 12.00 | 59.75 |
| predictive(w=0.25,h=5)@i3_guard_15 | 6.39 | 3.39 | 11.00 | 59.44 |
| predictive(w=0.5,h=5)@baseline | 7.18 | 3.87 | 11.00 | 60.11 |
| predictive(w=0.5,h=5)@i1_surge | 6.98 | 3.74 | 13.00 | 60.59 |
| predictive(w=0.5,h=5)@i1_surge_900 | 6.77 | 3.60 | 12.00 | 60.15 |
| predictive(w=0.5,h=5)@i2_cap | 6.76 | 3.62 | 12.00 | 60.17 |
| predictive(w=0.5,h=5)@i2_cap_025 | 6.76 | 3.62 | 12.00 | 60.17 |
| predictive(w=0.5,h=5)@i2_waiting_only | 7.42 | 4.04 | 15.00 | 61.33 |
| predictive(w=0.5,h=5)@i3_guard | 7.20 | 3.88 | 12.00 | 60.19 |
| predictive(w=0.5,h=5)@i3_guard_15 | 7.52 | 4.06 | 15.00 | 60.60 |
| predictive(w=1,h=5)@baseline | 11.85 | 6.54 | 22.00 | 65.78 |
| predictive(w=1,h=5)@i1_surge | 6.71 | 3.61 | 12.00 | 60.15 |
| predictive(w=1,h=5)@i1_surge_900 | 6.65 | 3.55 | 12.00 | 60.02 |
| predictive(w=1,h=5)@i2_cap | 6.76 | 3.62 | 12.00 | 60.17 |
| predictive(w=1,h=5)@i2_cap_025 | 6.76 | 3.62 | 12.00 | 60.17 |
| predictive(w=1,h=5)@i2_waiting_only | 7.42 | 4.04 | 15.00 | 61.33 |
| predictive(w=1,h=5)@i3_guard | 11.65 | 6.44 | 23.00 | 65.57 |
| predictive(w=1,h=5)@i3_guard_15 | 10.30 | 5.65 | 18.00 | 64.06 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_north | avg_queue_south | avg_queue_east | avg_queue_west |
|---|---:|---:|---:|---:|
| adaptive | 0.73 | 0.31 | 0.55 | 0.63 |
| predictive(w=0.25,h=5)@baseline | 0.76 | 0.34 | 0.50 | 0.53 |
| predictive(w=0.25,h=5)@i1_surge | 0.68 | 0.31 | 0.57 | 0.59 |
| predictive(w=0.25,h=5)@i1_surge_900 | 0.72 | 0.30 | 0.57 | 0.62 |
| predictive(w=0.25,h=5)@i2_cap | 0.73 | 0.31 | 0.56 | 0.62 |
| predictive(w=0.25,h=5)@i2_cap_025 | 0.73 | 0.31 | 0.55 | 0.63 |
| predictive(w=0.25,h=5)@i2_waiting_only | 0.67 | 0.30 | 0.59 | 0.70 |
| predictive(w=0.25,h=5)@i3_guard | 0.76 | 0.34 | 0.50 | 0.53 |
| predictive(w=0.25,h=5)@i3_guard_15 | 0.74 | 0.33 | 0.48 | 0.54 |
| predictive(w=0.5,h=5)@baseline | 0.96 | 0.47 | 0.42 | 0.47 |
| predictive(w=0.5,h=5)@i1_surge | 0.75 | 0.31 | 0.57 | 0.64 |
| predictive(w=0.5,h=5)@i1_surge_900 | 0.70 | 0.31 | 0.56 | 0.61 |
| predictive(w=0.5,h=5)@i2_cap | 0.73 | 0.31 | 0.55 | 0.63 |
| predictive(w=0.5,h=5)@i2_cap_025 | 0.73 | 0.31 | 0.55 | 0.63 |
| predictive(w=0.5,h=5)@i2_waiting_only | 0.67 | 0.30 | 0.60 | 0.70 |
| predictive(w=0.5,h=5)@i3_guard | 0.96 | 0.47 | 0.42 | 0.47 |
| predictive(w=0.5,h=5)@i3_guard_15 | 0.96 | 0.45 | 0.44 | 0.46 |
| predictive(w=1,h=5)@baseline | 1.70 | 0.81 | 0.40 | 0.43 |
| predictive(w=1,h=5)@i1_surge | 0.76 | 0.33 | 0.53 | 0.62 |
| predictive(w=1,h=5)@i1_surge_900 | 0.76 | 0.32 | 0.54 | 0.60 |
| predictive(w=1,h=5)@i2_cap | 0.73 | 0.31 | 0.55 | 0.63 |
| predictive(w=1,h=5)@i2_cap_025 | 0.73 | 0.31 | 0.55 | 0.63 |
| predictive(w=1,h=5)@i2_waiting_only | 0.67 | 0.30 | 0.60 | 0.70 |
| predictive(w=1,h=5)@i3_guard | 1.73 | 0.79 | 0.40 | 0.44 |
| predictive(w=1,h=5)@i3_guard_15 | 1.56 | 0.73 | 0.41 | 0.45 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 1/1 | -0.20 | -3.5% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 1/1 | -0.09 | -4.2% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 1/1 | -5.00 | -25.0% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +0.23 | +3.7% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 1/1 | -0.85 | -11.4% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 1/1 | -0.15 | -2.1% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 1/1 | -0.17 | -3.0% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 1/1 | -0.07 | -3.2% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 1/1 | -3.00 | -15.0% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 1/1 | -0.42 | -6.7% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.53 | -7.0% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -0.16 | -2.3% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_waiting_time | 1/1 | -0.02 | -0.4% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.01 | -0.5% |
| predictive(w=0.25,h=5)@i1_surge_900 | max_queue_length | 1/1 | -2.00 | -10.0% |
| predictive(w=0.25,h=5)@i1_surge_900 | worst_direction_avg_wait | 1/1 | -0.10 | -1.6% |
| predictive(w=0.25,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.27 | -3.6% |
| predictive(w=0.25,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.03 | +0.5% |
| predictive(w=0.25,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.04 | +0.6% |
| predictive(w=0.25,h=5)@i2_cap | avg_queue_length | 0/1 | +0.01 | +0.6% |
| predictive(w=0.25,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +0.04 | +0.6% |
| predictive(w=0.25,h=5)@i2_cap | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.14 | +2.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.12 | +2.2% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.05 | +2.3% |
| predictive(w=0.25,h=5)@i2_waiting_only | max_queue_length | 1/1 | -4.00 | -20.0% |
| predictive(w=0.25,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.33 | +5.3% |
| predictive(w=0.25,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 1/1 | -0.50 | -6.6% |
| predictive(w=0.25,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +0.69 | +10.3% |
| predictive(w=0.25,h=5)@i3_guard | avg_waiting_time | 1/1 | -0.20 | -3.5% |
| predictive(w=0.25,h=5)@i3_guard | avg_queue_length | 1/1 | -0.09 | -4.2% |
| predictive(w=0.25,h=5)@i3_guard | max_queue_length | 1/1 | -5.00 | -25.0% |
| predictive(w=0.25,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +0.23 | +3.7% |
| predictive(w=0.25,h=5)@i3_guard | am_peak_avg_waiting_time | 1/1 | -0.85 | -11.4% |
| predictive(w=0.25,h=5)@i3_guard | pm_peak_avg_waiting_time | 1/1 | -0.15 | -2.1% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_waiting_time | 1/1 | -0.28 | -4.8% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_queue_length | 1/1 | -0.12 | -5.4% |
| predictive(w=0.25,h=5)@i3_guard_15 | max_queue_length | 1/1 | -5.00 | -25.0% |
| predictive(w=0.25,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +0.10 | +1.6% |
| predictive(w=0.25,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 1/1 | -0.85 | -11.4% |
| predictive(w=0.25,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 1/1 | -0.37 | -5.5% |
| predictive(w=0.5,h=5)@baseline | avg_waiting_time | 0/1 | +0.27 | +4.7% |
| predictive(w=0.5,h=5)@baseline | avg_queue_length | 0/1 | +0.11 | +4.8% |
| predictive(w=0.5,h=5)@baseline | max_queue_length | 1/1 | -1.00 | -5.0% |
| predictive(w=0.5,h=5)@baseline | worst_direction_avg_wait | 0/1 | +1.93 | +31.0% |
| predictive(w=0.5,h=5)@baseline | am_peak_avg_waiting_time | 1/1 | -0.21 | -2.8% |
| predictive(w=0.5,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.43 | +6.3% |
| predictive(w=0.5,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.14 | +2.5% |
| predictive(w=0.5,h=5)@i1_surge | avg_queue_length | 0/1 | +0.05 | +2.4% |
| predictive(w=0.5,h=5)@i1_surge | max_queue_length | 1/1 | -1.00 | -5.0% |
| predictive(w=0.5,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.19 | +3.1% |
| predictive(w=0.5,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.12 | +1.6% |
| predictive(w=0.5,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.23 | +3.3% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_waiting_time | 1/1 | -0.05 | -0.8% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.03 | -1.3% |
| predictive(w=0.5,h=5)@i1_surge_900 | max_queue_length | 1/1 | -2.00 | -10.0% |
| predictive(w=0.5,h=5)@i1_surge_900 | worst_direction_avg_wait | 1/1 | -0.23 | -3.7% |
| predictive(w=0.5,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.40 | -5.3% |
| predictive(w=0.5,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.01 | +0.2% |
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
| predictive(w=0.5,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.12 | +2.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.05 | +2.3% |
| predictive(w=0.5,h=5)@i2_waiting_only | max_queue_length | 1/1 | -5.00 | -25.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.27 | +4.4% |
| predictive(w=0.5,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 1/1 | -0.50 | -6.6% |
| predictive(w=0.5,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +0.66 | +9.8% |
| predictive(w=0.5,h=5)@i3_guard | avg_waiting_time | 0/1 | +0.27 | +4.6% |
| predictive(w=0.5,h=5)@i3_guard | avg_queue_length | 0/1 | +0.10 | +4.7% |
| predictive(w=0.5,h=5)@i3_guard | max_queue_length | 1/1 | -1.00 | -5.0% |
| predictive(w=0.5,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +1.90 | +30.5% |
| predictive(w=0.5,h=5)@i3_guard | am_peak_avg_waiting_time | 1/1 | -0.21 | -2.8% |
| predictive(w=0.5,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +0.45 | +6.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +0.27 | +4.7% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.10 | +4.7% |
| predictive(w=0.5,h=5)@i3_guard_15 | max_queue_length | 1/1 | -3.00 | -15.0% |
| predictive(w=0.5,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +1.94 | +31.2% |
| predictive(w=0.5,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 1/1 | -0.61 | -8.1% |
| predictive(w=0.5,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +0.76 | +11.3% |
| predictive(w=1,h=5)@baseline | avg_waiting_time | 0/1 | +2.79 | +48.7% |
| predictive(w=1,h=5)@baseline | avg_queue_length | 0/1 | +1.12 | +50.6% |
| predictive(w=1,h=5)@baseline | max_queue_length | 0/1 | +2.00 | +10.0% |
| predictive(w=1,h=5)@baseline | worst_direction_avg_wait | 0/1 | +8.11 | +130.4% |
| predictive(w=1,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +1.64 | +21.9% |
| predictive(w=1,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +5.09 | +75.4% |
| predictive(w=1,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.08 | +1.4% |
| predictive(w=1,h=5)@i1_surge | avg_queue_length | 0/1 | +0.03 | +1.4% |
| predictive(w=1,h=5)@i1_surge | max_queue_length | 1/1 | -3.00 | -15.0% |
| predictive(w=1,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.27 | +4.3% |
| predictive(w=1,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.28 | -3.7% |
| predictive(w=1,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -0.04 | -0.6% |
| predictive(w=1,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.01 | +0.2% |
| predictive(w=1,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.00 | -0.1% |
| predictive(w=1,h=5)@i1_surge_900 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.29 | +4.6% |
| predictive(w=1,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.10 | -1.3% |
| predictive(w=1,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 1/1 | -0.11 | -1.6% |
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
| predictive(w=1,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.12 | +2.0% |
| predictive(w=1,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.05 | +2.3% |
| predictive(w=1,h=5)@i2_waiting_only | max_queue_length | 1/1 | -5.00 | -25.0% |
| predictive(w=1,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.27 | +4.4% |
| predictive(w=1,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 1/1 | -0.50 | -6.6% |
| predictive(w=1,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +0.66 | +9.8% |
| predictive(w=1,h=5)@i3_guard | avg_waiting_time | 0/1 | +2.85 | +49.6% |
| predictive(w=1,h=5)@i3_guard | avg_queue_length | 0/1 | +1.15 | +51.7% |
| predictive(w=1,h=5)@i3_guard | max_queue_length | 0/1 | +5.00 | +25.0% |
| predictive(w=1,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +8.33 | +134.0% |
| predictive(w=1,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +2.25 | +30.2% |
| predictive(w=1,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +4.89 | +72.4% |
| predictive(w=1,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +2.32 | +40.4% |
| predictive(w=1,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.93 | +41.9% |
| predictive(w=1,h=5)@i3_guard_15 | max_queue_length | 0/1 | +1.00 | +5.0% |
| predictive(w=1,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +6.91 | +111.1% |
| predictive(w=1,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +1.86 | +24.9% |
| predictive(w=1,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +3.54 | +52.4% |

### Day type weekday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 5.74 | 2.22 | 20.00 | 58.49 |
| predictive(w=0.25,h=5)@baseline | 5.54 | 2.13 | 15.00 | 58.04 |
| predictive(w=0.25,h=5)@i1_surge | 5.57 | 2.15 | 17.00 | 58.19 |
| predictive(w=0.25,h=5)@i1_surge_900 | 5.72 | 2.21 | 18.00 | 58.46 |
| predictive(w=0.25,h=5)@i2_cap | 5.78 | 2.23 | 20.00 | 58.53 |
| predictive(w=0.25,h=5)@i2_cap_025 | 5.74 | 2.22 | 20.00 | 58.49 |
| predictive(w=0.25,h=5)@i2_waiting_only | 5.86 | 2.27 | 16.00 | 58.69 |
| predictive(w=0.25,h=5)@i3_guard | 5.54 | 2.13 | 15.00 | 58.04 |
| predictive(w=0.25,h=5)@i3_guard_15 | 5.46 | 2.10 | 15.00 | 57.94 |
| predictive(w=0.5,h=5)@baseline | 6.01 | 2.32 | 19.00 | 58.50 |
| predictive(w=0.5,h=5)@i1_surge | 5.88 | 2.27 | 19.00 | 58.74 |
| predictive(w=0.5,h=5)@i1_surge_900 | 5.69 | 2.19 | 18.00 | 58.37 |
| predictive(w=0.5,h=5)@i2_cap | 5.74 | 2.22 | 20.00 | 58.49 |
| predictive(w=0.5,h=5)@i2_cap_025 | 5.74 | 2.22 | 20.00 | 58.49 |
| predictive(w=0.5,h=5)@i2_waiting_only | 5.86 | 2.27 | 15.00 | 58.68 |
| predictive(w=0.5,h=5)@i3_guard | 6.01 | 2.32 | 19.00 | 58.51 |
| predictive(w=0.5,h=5)@i3_guard_15 | 6.01 | 2.32 | 17.00 | 58.49 |
| predictive(w=1,h=5)@baseline | 8.53 | 3.34 | 22.00 | 61.40 |
| predictive(w=1,h=5)@i1_surge | 5.82 | 2.25 | 17.00 | 58.51 |
| predictive(w=1,h=5)@i1_surge_900 | 5.75 | 2.22 | 20.00 | 58.50 |
| predictive(w=1,h=5)@i2_cap | 5.74 | 2.22 | 20.00 | 58.49 |
| predictive(w=1,h=5)@i2_cap_025 | 5.74 | 2.22 | 20.00 | 58.49 |
| predictive(w=1,h=5)@i2_waiting_only | 5.86 | 2.27 | 15.00 | 58.68 |
| predictive(w=1,h=5)@i3_guard | 8.59 | 3.36 | 25.00 | 61.53 |
| predictive(w=1,h=5)@i3_guard_15 | 8.06 | 3.15 | 21.00 | 60.91 |

