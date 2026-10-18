# Day evaluation: val days 2026-03-23..2026-03-23

SYNTHETIC / SIMULATED. Network single. Prediction model(s) random_forest_v2. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 7.54 | 3.29 | 25.00 | 61.52 | 0.91 | 1659.19 | 126.07 | 0.96 | 9.08 |
| predictive(w=0.25,h=5)@baseline | 7.61 | 3.31 | 24.00 | 61.41 | 0.89 | 1659.12 | 125.65 | 0.97 | 9.21 |
| predictive(w=0.25,h=5)@i1_surge | 8.19 | 3.58 | 31.00 | 62.68 | 0.97 | 1659.12 | 127.84 | 0.94 | 9.96 |
| predictive(w=0.25,h=5)@i1_surge_900 | 7.97 | 3.48 | 22.00 | 62.22 | 0.95 | 1659.12 | 127.22 | 0.96 | 9.75 |
| predictive(w=0.25,h=5)@i2_cap | 7.77 | 3.39 | 23.00 | 61.81 | 0.92 | 1659.12 | 126.52 | 0.96 | 9.10 |
| predictive(w=0.25,h=5)@i2_cap_025 | 7.41 | 3.23 | 23.00 | 61.29 | 0.90 | 1659.12 | 125.68 | 0.97 | 8.73 |
| predictive(w=0.25,h=5)@i2_waiting_only | 7.98 | 3.49 | 23.00 | 62.28 | 0.96 | 1659.12 | 127.28 | 0.95 | 10.15 |
| predictive(w=0.25,h=5)@i3_guard | 7.57 | 3.29 | 23.00 | 61.30 | 0.88 | 1659.12 | 125.47 | 0.97 | 9.13 |
| predictive(w=0.25,h=5)@i3_guard_15 | 7.68 | 3.35 | 24.00 | 61.67 | 0.91 | 1659.12 | 126.09 | 0.97 | 9.01 |
| predictive(w=0.5,h=5)@baseline | 8.16 | 3.56 | 28.00 | 62.00 | 0.89 | 1659.12 | 126.47 | 0.93 | 11.70 |
| predictive(w=0.5,h=5)@i1_surge | 7.92 | 3.46 | 26.00 | 62.01 | 0.94 | 1659.12 | 126.83 | 0.96 | 9.58 |
| predictive(w=0.5,h=5)@i1_surge_900 | 7.69 | 3.35 | 22.00 | 61.78 | 0.93 | 1659.12 | 126.46 | 0.95 | 9.52 |
| predictive(w=0.5,h=5)@i2_cap | 7.51 | 3.28 | 23.00 | 61.46 | 0.91 | 1659.12 | 126.00 | 0.96 | 9.02 |
| predictive(w=0.5,h=5)@i2_cap_025 | 7.54 | 3.29 | 25.00 | 61.52 | 0.91 | 1659.19 | 126.07 | 0.96 | 9.08 |
| predictive(w=0.5,h=5)@i2_waiting_only | 8.38 | 3.67 | 29.00 | 63.11 | 1.01 | 1659.12 | 128.70 | 0.93 | 11.39 |
| predictive(w=0.5,h=5)@i3_guard | 8.34 | 3.64 | 28.00 | 62.30 | 0.91 | 1659.12 | 126.91 | 0.93 | 11.82 |
| predictive(w=0.5,h=5)@i3_guard_15 | 7.66 | 3.34 | 20.00 | 61.31 | 0.86 | 1659.12 | 125.36 | 0.95 | 10.17 |
| predictive(w=1,h=5)@baseline | 11.20 | 4.95 | 36.00 | 65.76 | 0.96 | 1659.12 | 131.87 | 0.79 | 20.14 |
| predictive(w=1,h=5)@i1_surge | 7.85 | 3.42 | 22.00 | 61.94 | 0.93 | 1659.19 | 126.69 | 0.97 | 9.35 |
| predictive(w=1,h=5)@i1_surge_900 | 7.39 | 3.21 | 20.00 | 61.17 | 0.89 | 1659.12 | 125.41 | 0.97 | 8.60 |
| predictive(w=1,h=5)@i2_cap | 7.54 | 3.29 | 25.00 | 61.52 | 0.91 | 1659.19 | 126.07 | 0.96 | 9.08 |
| predictive(w=1,h=5)@i2_cap_025 | 7.54 | 3.29 | 25.00 | 61.52 | 0.91 | 1659.19 | 126.07 | 0.96 | 9.08 |
| predictive(w=1,h=5)@i2_waiting_only | 8.42 | 3.70 | 29.00 | 63.60 | 1.05 | 1659.12 | 129.40 | 0.89 | 12.84 |
| predictive(w=1,h=5)@i3_guard | 10.44 | 4.60 | 34.00 | 64.61 | 0.93 | 1659.12 | 130.13 | 0.81 | 18.26 |
| predictive(w=1,h=5)@i3_guard_15 | 9.58 | 4.21 | 22.00 | 63.57 | 0.91 | 1659.12 | 128.61 | 0.86 | 14.89 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 9.58 | 5.00 | 21.00 | 65.30 |
| predictive(w=0.25,h=5)@baseline | 9.07 | 4.71 | 20.00 | 64.24 |
| predictive(w=0.25,h=5)@i1_surge | 9.26 | 4.83 | 20.00 | 64.78 |
| predictive(w=0.25,h=5)@i1_surge_900 | 9.83 | 5.14 | 22.00 | 65.75 |
| predictive(w=0.25,h=5)@i2_cap | 9.70 | 5.06 | 21.00 | 65.41 |
| predictive(w=0.25,h=5)@i2_cap_025 | 9.58 | 5.00 | 21.00 | 65.30 |
| predictive(w=0.25,h=5)@i2_waiting_only | 9.35 | 4.89 | 21.00 | 65.04 |
| predictive(w=0.25,h=5)@i3_guard | 9.07 | 4.71 | 20.00 | 64.24 |
| predictive(w=0.25,h=5)@i3_guard_15 | 9.12 | 4.74 | 20.00 | 64.33 |
| predictive(w=0.5,h=5)@baseline | 9.22 | 4.79 | 19.00 | 64.14 |
| predictive(w=0.5,h=5)@i1_surge | 9.54 | 4.98 | 21.00 | 65.27 |
| predictive(w=0.5,h=5)@i1_surge_900 | 10.37 | 5.41 | 20.00 | 66.88 |
| predictive(w=0.5,h=5)@i2_cap | 9.58 | 5.00 | 21.00 | 65.30 |
| predictive(w=0.5,h=5)@i2_cap_025 | 9.58 | 5.00 | 21.00 | 65.30 |
| predictive(w=0.5,h=5)@i2_waiting_only | 10.21 | 5.34 | 21.00 | 66.46 |
| predictive(w=0.5,h=5)@i3_guard | 9.22 | 4.79 | 19.00 | 64.14 |
| predictive(w=0.5,h=5)@i3_guard_15 | 9.83 | 5.12 | 19.00 | 65.37 |
| predictive(w=1,h=5)@baseline | 13.25 | 6.98 | 35.00 | 70.02 |
| predictive(w=1,h=5)@i1_surge | 10.13 | 5.28 | 20.00 | 66.22 |
| predictive(w=1,h=5)@i1_surge_900 | 9.19 | 4.78 | 20.00 | 64.60 |
| predictive(w=1,h=5)@i2_cap | 9.58 | 5.00 | 21.00 | 65.30 |
| predictive(w=1,h=5)@i2_cap_025 | 9.58 | 5.00 | 21.00 | 65.30 |
| predictive(w=1,h=5)@i2_waiting_only | 10.29 | 5.39 | 27.00 | 67.00 |
| predictive(w=1,h=5)@i3_guard | 11.26 | 5.91 | 24.00 | 66.57 |
| predictive(w=1,h=5)@i3_guard_15 | 11.22 | 5.88 | 21.00 | 66.77 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.76 | 7.13 | 25.00 | 68.55 |
| predictive(w=0.25,h=5)@baseline | 12.39 | 7.52 | 24.00 | 69.09 |
| predictive(w=0.25,h=5)@i1_surge | 14.45 | 8.82 | 31.00 | 73.36 |
| predictive(w=0.25,h=5)@i1_surge_900 | 13.12 | 7.96 | 22.00 | 70.72 |
| predictive(w=0.25,h=5)@i2_cap | 12.42 | 7.53 | 23.00 | 69.38 |
| predictive(w=0.25,h=5)@i2_cap_025 | 11.21 | 6.79 | 23.00 | 67.64 |
| predictive(w=0.25,h=5)@i2_waiting_only | 13.34 | 8.13 | 23.00 | 71.25 |
| predictive(w=0.25,h=5)@i3_guard | 12.30 | 7.45 | 23.00 | 68.75 |
| predictive(w=0.25,h=5)@i3_guard_15 | 12.74 | 7.74 | 24.00 | 70.05 |
| predictive(w=0.5,h=5)@baseline | 13.58 | 8.29 | 28.00 | 70.67 |
| predictive(w=0.5,h=5)@i1_surge | 13.15 | 7.98 | 26.00 | 70.34 |
| predictive(w=0.5,h=5)@i1_surge_900 | 11.85 | 7.17 | 22.00 | 68.50 |
| predictive(w=0.5,h=5)@i2_cap | 11.59 | 7.03 | 23.00 | 68.24 |
| predictive(w=0.5,h=5)@i2_cap_025 | 11.76 | 7.13 | 25.00 | 68.55 |
| predictive(w=0.5,h=5)@i2_waiting_only | 14.13 | 8.64 | 29.00 | 73.25 |
| predictive(w=0.5,h=5)@i3_guard | 14.26 | 8.71 | 28.00 | 71.84 |
| predictive(w=0.5,h=5)@i3_guard_15 | 11.46 | 6.94 | 20.00 | 67.39 |
| predictive(w=1,h=5)@baseline | 18.73 | 11.52 | 36.00 | 77.17 |
| predictive(w=1,h=5)@i1_surge | 12.05 | 7.32 | 22.00 | 68.90 |
| predictive(w=1,h=5)@i1_surge_900 | 11.49 | 6.93 | 20.00 | 67.82 |
| predictive(w=1,h=5)@i2_cap | 11.76 | 7.13 | 25.00 | 68.55 |
| predictive(w=1,h=5)@i2_cap_025 | 11.76 | 7.13 | 25.00 | 68.55 |
| predictive(w=1,h=5)@i2_waiting_only | 14.40 | 8.81 | 29.00 | 74.96 |
| predictive(w=1,h=5)@i3_guard | 17.16 | 10.52 | 34.00 | 75.10 |
| predictive(w=1,h=5)@i3_guard_15 | 14.11 | 8.64 | 22.00 | 71.11 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_north | avg_queue_south | avg_queue_east | avg_queue_west |
|---|---:|---:|---:|---:|
| adaptive | 1.02 | 0.38 | 1.14 | 0.75 |
| predictive(w=0.25,h=5)@baseline | 1.17 | 0.43 | 1.00 | 0.71 |
| predictive(w=0.25,h=5)@i1_surge | 1.20 | 0.36 | 1.25 | 0.76 |
| predictive(w=0.25,h=5)@i1_surge_900 | 1.11 | 0.39 | 1.23 | 0.76 |
| predictive(w=0.25,h=5)@i2_cap | 1.10 | 0.39 | 1.14 | 0.76 |
| predictive(w=0.25,h=5)@i2_cap_025 | 1.00 | 0.37 | 1.09 | 0.76 |
| predictive(w=0.25,h=5)@i2_waiting_only | 1.01 | 0.38 | 1.28 | 0.82 |
| predictive(w=0.25,h=5)@i3_guard | 1.16 | 0.43 | 1.01 | 0.69 |
| predictive(w=0.25,h=5)@i3_guard_15 | 1.15 | 0.43 | 1.10 | 0.68 |
| predictive(w=0.5,h=5)@baseline | 1.49 | 0.55 | 0.92 | 0.60 |
| predictive(w=0.5,h=5)@i1_surge | 1.09 | 0.40 | 1.20 | 0.76 |
| predictive(w=0.5,h=5)@i1_surge_900 | 1.06 | 0.38 | 1.20 | 0.72 |
| predictive(w=0.5,h=5)@i2_cap | 1.02 | 0.37 | 1.13 | 0.75 |
| predictive(w=0.5,h=5)@i2_cap_025 | 1.02 | 0.38 | 1.14 | 0.75 |
| predictive(w=0.5,h=5)@i2_waiting_only | 0.97 | 0.39 | 1.45 | 0.87 |
| predictive(w=0.5,h=5)@i3_guard | 1.51 | 0.55 | 0.99 | 0.59 |
| predictive(w=0.5,h=5)@i3_guard_15 | 1.29 | 0.55 | 0.89 | 0.60 |
| predictive(w=1,h=5)@baseline | 2.59 | 0.92 | 0.87 | 0.57 |
| predictive(w=1,h=5)@i1_surge | 1.09 | 0.42 | 1.18 | 0.74 |
| predictive(w=1,h=5)@i1_surge_900 | 1.00 | 0.39 | 1.07 | 0.75 |
| predictive(w=1,h=5)@i2_cap | 1.02 | 0.38 | 1.14 | 0.75 |
| predictive(w=1,h=5)@i2_cap_025 | 1.02 | 0.38 | 1.14 | 0.75 |
| predictive(w=1,h=5)@i2_waiting_only | 0.84 | 0.38 | 1.64 | 0.84 |
| predictive(w=1,h=5)@i3_guard | 2.34 | 0.88 | 0.83 | 0.54 |
| predictive(w=1,h=5)@i3_guard_15 | 1.90 | 0.88 | 0.87 | 0.55 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 0/1 | +0.06 | +0.8% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 0/1 | +0.02 | +0.6% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 1/1 | -1.00 | -4.0% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +0.13 | +1.4% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 1/1 | -0.51 | -5.4% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.63 | +5.4% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.65 | +8.6% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.29 | +8.9% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 0/1 | +6.00 | +24.0% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.88 | +9.7% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.32 | -3.3% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +2.69 | +22.9% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.43 | +5.7% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.19 | +5.8% |
| predictive(w=0.25,h=5)@i1_surge_900 | max_queue_length | 1/1 | -3.00 | -12.0% |
| predictive(w=0.25,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.67 | +7.4% |
| predictive(w=0.25,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.25 | +2.6% |
| predictive(w=0.25,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +1.36 | +11.5% |
| predictive(w=0.25,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.23 | +3.0% |
| predictive(w=0.25,h=5)@i2_cap | avg_queue_length | 0/1 | +0.10 | +3.1% |
| predictive(w=0.25,h=5)@i2_cap | max_queue_length | 1/1 | -2.00 | -8.0% |
| predictive(w=0.25,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +0.02 | +0.2% |
| predictive(w=0.25,h=5)@i2_cap | am_peak_avg_waiting_time | 0/1 | +0.12 | +1.3% |
| predictive(w=0.25,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.66 | +5.6% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_waiting_time | 1/1 | -0.14 | -1.8% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_queue_length | 1/1 | -0.06 | -1.9% |
| predictive(w=0.25,h=5)@i2_cap_025 | max_queue_length | 1/1 | -2.00 | -8.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | worst_direction_avg_wait | 1/1 | -0.35 | -3.9% |
| predictive(w=0.25,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 1/1 | -0.55 | -4.7% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.43 | +5.8% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.20 | +6.1% |
| predictive(w=0.25,h=5)@i2_waiting_only | max_queue_length | 1/1 | -2.00 | -8.0% |
| predictive(w=0.25,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +1.07 | +11.8% |
| predictive(w=0.25,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 1/1 | -0.23 | -2.4% |
| predictive(w=0.25,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +1.58 | +13.4% |
| predictive(w=0.25,h=5)@i3_guard | avg_waiting_time | 0/1 | +0.02 | +0.3% |
| predictive(w=0.25,h=5)@i3_guard | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i3_guard | max_queue_length | 1/1 | -2.00 | -8.0% |
| predictive(w=0.25,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +0.04 | +0.5% |
| predictive(w=0.25,h=5)@i3_guard | am_peak_avg_waiting_time | 1/1 | -0.51 | -5.4% |
| predictive(w=0.25,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +0.54 | +4.6% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +0.14 | +1.9% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.06 | +1.7% |
| predictive(w=0.25,h=5)@i3_guard_15 | max_queue_length | 1/1 | -1.00 | -4.0% |
| predictive(w=0.25,h=5)@i3_guard_15 | worst_direction_avg_wait | 1/1 | -0.07 | -0.8% |
| predictive(w=0.25,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 1/1 | -0.46 | -4.8% |
| predictive(w=0.25,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +0.98 | +8.3% |
| predictive(w=0.5,h=5)@baseline | avg_waiting_time | 0/1 | +0.62 | +8.2% |
| predictive(w=0.5,h=5)@baseline | avg_queue_length | 0/1 | +0.27 | +8.3% |
| predictive(w=0.5,h=5)@baseline | max_queue_length | 0/1 | +3.00 | +12.0% |
| predictive(w=0.5,h=5)@baseline | worst_direction_avg_wait | 0/1 | +2.62 | +28.8% |
| predictive(w=0.5,h=5)@baseline | am_peak_avg_waiting_time | 1/1 | -0.36 | -3.8% |
| predictive(w=0.5,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +1.82 | +15.5% |
| predictive(w=0.5,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.38 | +5.1% |
| predictive(w=0.5,h=5)@i1_surge | avg_queue_length | 0/1 | +0.17 | +5.2% |
| predictive(w=0.5,h=5)@i1_surge | max_queue_length | 0/1 | +1.00 | +4.0% |
| predictive(w=0.5,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.50 | +5.5% |
| predictive(w=0.5,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.04 | -0.4% |
| predictive(w=0.5,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +1.39 | +11.8% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.15 | +1.9% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.06 | +1.9% |
| predictive(w=0.5,h=5)@i1_surge_900 | max_queue_length | 1/1 | -3.00 | -12.0% |
| predictive(w=0.5,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.44 | +4.9% |
| predictive(w=0.5,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.79 | +8.3% |
| predictive(w=0.5,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.09 | +0.7% |
| predictive(w=0.5,h=5)@i2_cap | avg_waiting_time | 1/1 | -0.03 | -0.4% |
| predictive(w=0.5,h=5)@i2_cap | avg_queue_length | 1/1 | -0.01 | -0.4% |
| predictive(w=0.5,h=5)@i2_cap | max_queue_length | 1/1 | -2.00 | -8.0% |
| predictive(w=0.5,h=5)@i2_cap | worst_direction_avg_wait | 1/1 | -0.06 | -0.7% |
| predictive(w=0.5,h=5)@i2_cap | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | pm_peak_avg_waiting_time | 1/1 | -0.17 | -1.4% |
| predictive(w=0.5,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.83 | +11.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.38 | +11.6% |
| predictive(w=0.5,h=5)@i2_waiting_only | max_queue_length | 0/1 | +4.00 | +16.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +2.31 | +25.4% |
| predictive(w=0.5,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.64 | +6.6% |
| predictive(w=0.5,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +2.37 | +20.2% |
| predictive(w=0.5,h=5)@i3_guard | avg_waiting_time | 0/1 | +0.80 | +10.6% |
| predictive(w=0.5,h=5)@i3_guard | avg_queue_length | 0/1 | +0.35 | +10.7% |
| predictive(w=0.5,h=5)@i3_guard | max_queue_length | 0/1 | +3.00 | +12.0% |
| predictive(w=0.5,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +2.74 | +30.2% |
| predictive(w=0.5,h=5)@i3_guard | am_peak_avg_waiting_time | 1/1 | -0.36 | -3.8% |
| predictive(w=0.5,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +2.50 | +21.3% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +0.12 | +1.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.05 | +1.5% |
| predictive(w=0.5,h=5)@i3_guard_15 | max_queue_length | 1/1 | -5.00 | -20.0% |
| predictive(w=0.5,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +1.09 | +12.0% |
| predictive(w=0.5,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.25 | +2.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 1/1 | -0.30 | -2.6% |
| predictive(w=1,h=5)@baseline | avg_waiting_time | 0/1 | +3.66 | +48.5% |
| predictive(w=1,h=5)@baseline | avg_queue_length | 0/1 | +1.66 | +50.4% |
| predictive(w=1,h=5)@baseline | max_queue_length | 0/1 | +11.00 | +44.0% |
| predictive(w=1,h=5)@baseline | worst_direction_avg_wait | 0/1 | +11.05 | +121.7% |
| predictive(w=1,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +3.67 | +38.3% |
| predictive(w=1,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +6.97 | +59.3% |
| predictive(w=1,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.30 | +4.0% |
| predictive(w=1,h=5)@i1_surge | avg_queue_length | 0/1 | +0.13 | +4.0% |
| predictive(w=1,h=5)@i1_surge | max_queue_length | 1/1 | -3.00 | -12.0% |
| predictive(w=1,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.27 | +3.0% |
| predictive(w=1,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.55 | +5.7% |
| predictive(w=1,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.29 | +2.5% |
| predictive(w=1,h=5)@i1_surge_900 | avg_waiting_time | 1/1 | -0.15 | -2.0% |
| predictive(w=1,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.08 | -2.4% |
| predictive(w=1,h=5)@i1_surge_900 | max_queue_length | 1/1 | -5.00 | -20.0% |
| predictive(w=1,h=5)@i1_surge_900 | worst_direction_avg_wait | 1/1 | -0.48 | -5.3% |
| predictive(w=1,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.39 | -4.0% |
| predictive(w=1,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 1/1 | -0.27 | -2.3% |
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
| predictive(w=1,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.88 | +11.7% |
| predictive(w=1,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.41 | +12.3% |
| predictive(w=1,h=5)@i2_waiting_only | max_queue_length | 0/1 | +4.00 | +16.0% |
| predictive(w=1,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +3.76 | +41.4% |
| predictive(w=1,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.71 | +7.4% |
| predictive(w=1,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +2.64 | +22.4% |
| predictive(w=1,h=5)@i3_guard | avg_waiting_time | 0/1 | +2.89 | +38.4% |
| predictive(w=1,h=5)@i3_guard | avg_queue_length | 0/1 | +1.31 | +39.7% |
| predictive(w=1,h=5)@i3_guard | max_queue_length | 0/1 | +9.00 | +36.0% |
| predictive(w=1,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +9.18 | +101.1% |
| predictive(w=1,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +1.69 | +17.6% |
| predictive(w=1,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +5.39 | +45.9% |
| predictive(w=1,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +2.03 | +27.0% |
| predictive(w=1,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.92 | +27.9% |
| predictive(w=1,h=5)@i3_guard_15 | max_queue_length | 1/1 | -3.00 | -12.0% |
| predictive(w=1,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +5.80 | +63.9% |
| predictive(w=1,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +1.64 | +17.1% |
| predictive(w=1,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +2.35 | +20.0% |

### Day type weekday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.54 | 3.29 | 25.00 | 61.52 |
| predictive(w=0.25,h=5)@baseline | 7.61 | 3.31 | 24.00 | 61.41 |
| predictive(w=0.25,h=5)@i1_surge | 8.19 | 3.58 | 31.00 | 62.68 |
| predictive(w=0.25,h=5)@i1_surge_900 | 7.97 | 3.48 | 22.00 | 62.22 |
| predictive(w=0.25,h=5)@i2_cap | 7.77 | 3.39 | 23.00 | 61.81 |
| predictive(w=0.25,h=5)@i2_cap_025 | 7.41 | 3.23 | 23.00 | 61.29 |
| predictive(w=0.25,h=5)@i2_waiting_only | 7.98 | 3.49 | 23.00 | 62.28 |
| predictive(w=0.25,h=5)@i3_guard | 7.57 | 3.29 | 23.00 | 61.30 |
| predictive(w=0.25,h=5)@i3_guard_15 | 7.68 | 3.35 | 24.00 | 61.67 |
| predictive(w=0.5,h=5)@baseline | 8.16 | 3.56 | 28.00 | 62.00 |
| predictive(w=0.5,h=5)@i1_surge | 7.92 | 3.46 | 26.00 | 62.01 |
| predictive(w=0.5,h=5)@i1_surge_900 | 7.69 | 3.35 | 22.00 | 61.78 |
| predictive(w=0.5,h=5)@i2_cap | 7.51 | 3.28 | 23.00 | 61.46 |
| predictive(w=0.5,h=5)@i2_cap_025 | 7.54 | 3.29 | 25.00 | 61.52 |
| predictive(w=0.5,h=5)@i2_waiting_only | 8.38 | 3.67 | 29.00 | 63.11 |
| predictive(w=0.5,h=5)@i3_guard | 8.34 | 3.64 | 28.00 | 62.30 |
| predictive(w=0.5,h=5)@i3_guard_15 | 7.66 | 3.34 | 20.00 | 61.31 |
| predictive(w=1,h=5)@baseline | 11.20 | 4.95 | 36.00 | 65.76 |
| predictive(w=1,h=5)@i1_surge | 7.85 | 3.42 | 22.00 | 61.94 |
| predictive(w=1,h=5)@i1_surge_900 | 7.39 | 3.21 | 20.00 | 61.17 |
| predictive(w=1,h=5)@i2_cap | 7.54 | 3.29 | 25.00 | 61.52 |
| predictive(w=1,h=5)@i2_cap_025 | 7.54 | 3.29 | 25.00 | 61.52 |
| predictive(w=1,h=5)@i2_waiting_only | 8.42 | 3.70 | 29.00 | 63.60 |
| predictive(w=1,h=5)@i3_guard | 10.44 | 4.60 | 34.00 | 64.61 |
| predictive(w=1,h=5)@i3_guard_15 | 9.58 | 4.21 | 22.00 | 63.57 |

