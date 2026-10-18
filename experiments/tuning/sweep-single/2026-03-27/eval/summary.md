# Day evaluation: val days 2026-03-27..2026-03-27

SYNTHETIC / SIMULATED. Network single. Prediction model(s) random_forest_v2. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 18.09 | 9.26 | 76.00 | 78.13 | 1.53 | 1900.19 | 152.07 | 0.88 | 24.80 |
| predictive(w=0.25,h=5)@baseline | 18.59 | 9.51 | 76.00 | 78.14 | 1.45 | 1900.12 | 151.93 | 0.86 | 28.22 |
| predictive(w=0.25,h=5)@i1_surge | 16.18 | 8.25 | 70.00 | 75.16 | 1.44 | 1900.12 | 147.55 | 0.89 | 21.84 |
| predictive(w=0.25,h=5)@i1_surge_900 | 16.56 | 8.46 | 69.00 | 75.88 | 1.48 | 1900.19 | 148.62 | 0.90 | 22.39 |
| predictive(w=0.25,h=5)@i2_cap | 18.05 | 9.24 | 76.00 | 77.54 | 1.47 | 1900.19 | 151.19 | 0.88 | 25.80 |
| predictive(w=0.25,h=5)@i2_cap_025 | 18.13 | 9.28 | 76.00 | 77.49 | 1.46 | 1900.19 | 151.20 | 0.89 | 25.27 |
| predictive(w=0.25,h=5)@i2_waiting_only | 17.75 | 9.09 | 73.00 | 78.97 | 1.69 | 1900.19 | 153.54 | 0.89 | 23.19 |
| predictive(w=0.25,h=5)@i3_guard | 17.35 | 8.86 | 72.00 | 77.73 | 1.57 | 1900.19 | 151.26 | 0.87 | 25.50 |
| predictive(w=0.25,h=5)@i3_guard_15 | 17.29 | 8.84 | 75.00 | 77.44 | 1.55 | 1900.19 | 150.85 | 0.88 | 24.73 |
| predictive(w=0.5,h=5)@baseline | 18.47 | 9.45 | 76.00 | 77.37 | 1.38 | 1900.12 | 150.49 | 0.84 | 30.28 |
| predictive(w=0.5,h=5)@i1_surge | 17.00 | 8.69 | 71.00 | 76.41 | 1.47 | 1900.19 | 149.45 | 0.89 | 22.97 |
| predictive(w=0.5,h=5)@i1_surge_900 | 18.62 | 9.54 | 76.00 | 78.92 | 1.56 | 1900.19 | 153.17 | 0.87 | 26.07 |
| predictive(w=0.5,h=5)@i2_cap | 18.77 | 9.61 | 76.00 | 78.16 | 1.45 | 1900.12 | 152.14 | 0.87 | 27.20 |
| predictive(w=0.5,h=5)@i2_cap_025 | 17.65 | 9.03 | 76.00 | 76.90 | 1.46 | 1900.19 | 150.33 | 0.88 | 24.66 |
| predictive(w=0.5,h=5)@i2_waiting_only | 17.61 | 9.02 | 68.00 | 79.80 | 1.81 | 1900.19 | 154.78 | 0.88 | 22.63 |
| predictive(w=0.5,h=5)@i3_guard | 17.33 | 8.86 | 63.00 | 78.44 | 1.66 | 1900.12 | 152.07 | 0.87 | 26.76 |
| predictive(w=0.5,h=5)@i3_guard_15 | 15.69 | 8.00 | 60.00 | 75.46 | 1.52 | 1900.19 | 147.57 | 0.89 | 22.92 |
| predictive(w=1,h=5)@baseline | 23.65 | 12.17 | 76.00 | 83.65 | 1.46 | 1900.12 | 160.03 | 0.75 | 44.71 |
| predictive(w=1,h=5)@i1_surge | 16.15 | 8.24 | 67.00 | 75.14 | 1.43 | 1900.19 | 147.54 | 0.90 | 22.05 |
| predictive(w=1,h=5)@i1_surge_900 | 17.49 | 8.94 | 76.00 | 77.00 | 1.48 | 1900.12 | 150.39 | 0.88 | 24.36 |
| predictive(w=1,h=5)@i2_cap | 18.42 | 9.43 | 76.00 | 77.81 | 1.47 | 1900.19 | 151.64 | 0.88 | 26.20 |
| predictive(w=1,h=5)@i2_cap_025 | 17.80 | 9.11 | 76.00 | 77.49 | 1.50 | 1900.19 | 151.13 | 0.88 | 24.50 |
| predictive(w=1,h=5)@i2_waiting_only | 19.51 | 10.02 | 64.00 | 85.29 | 2.13 | 1900.19 | 162.89 | 0.88 | 24.52 |
| predictive(w=1,h=5)@i3_guard | 19.64 | 10.06 | 59.00 | 81.26 | 1.74 | 1900.06 | 156.38 | 0.83 | 32.88 |
| predictive(w=1,h=5)@i3_guard_15 | 17.65 | 9.02 | 54.00 | 78.05 | 1.62 | 1900.06 | 151.60 | 0.89 | 26.92 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.01 | 5.93 | 22.00 | 68.21 |
| predictive(w=0.25,h=5)@baseline | 11.98 | 6.48 | 23.00 | 70.24 |
| predictive(w=0.25,h=5)@i1_surge | 11.22 | 6.06 | 21.00 | 68.69 |
| predictive(w=0.25,h=5)@i1_surge_900 | 10.74 | 5.81 | 24.00 | 68.01 |
| predictive(w=0.25,h=5)@i2_cap | 10.38 | 5.59 | 22.00 | 66.99 |
| predictive(w=0.25,h=5)@i2_cap_025 | 10.72 | 5.77 | 22.00 | 67.68 |
| predictive(w=0.25,h=5)@i2_waiting_only | 11.98 | 6.48 | 21.00 | 70.44 |
| predictive(w=0.25,h=5)@i3_guard | 11.98 | 6.48 | 23.00 | 70.24 |
| predictive(w=0.25,h=5)@i3_guard_15 | 11.16 | 6.03 | 21.00 | 68.57 |
| predictive(w=0.5,h=5)@baseline | 11.34 | 6.13 | 23.00 | 68.59 |
| predictive(w=0.5,h=5)@i1_surge | 11.06 | 5.97 | 23.00 | 68.21 |
| predictive(w=0.5,h=5)@i1_surge_900 | 12.40 | 6.71 | 23.00 | 70.94 |
| predictive(w=0.5,h=5)@i2_cap | 10.72 | 5.77 | 22.00 | 67.68 |
| predictive(w=0.5,h=5)@i2_cap_025 | 11.01 | 5.93 | 22.00 | 68.21 |
| predictive(w=0.5,h=5)@i2_waiting_only | 13.13 | 7.13 | 22.00 | 73.78 |
| predictive(w=0.5,h=5)@i3_guard | 11.34 | 6.13 | 23.00 | 68.59 |
| predictive(w=0.5,h=5)@i3_guard_15 | 10.74 | 5.79 | 21.00 | 67.20 |
| predictive(w=1,h=5)@baseline | 12.82 | 6.93 | 34.00 | 69.76 |
| predictive(w=1,h=5)@i1_surge | 11.10 | 6.00 | 21.00 | 68.68 |
| predictive(w=1,h=5)@i1_surge_900 | 11.75 | 6.37 | 23.00 | 69.74 |
| predictive(w=1,h=5)@i2_cap | 11.01 | 5.93 | 22.00 | 68.21 |
| predictive(w=1,h=5)@i2_cap_025 | 11.01 | 5.93 | 22.00 | 68.21 |
| predictive(w=1,h=5)@i2_waiting_only | 17.90 | 9.80 | 31.00 | 90.54 |
| predictive(w=1,h=5)@i3_guard | 12.94 | 7.00 | 34.00 | 70.02 |
| predictive(w=1,h=5)@i3_guard_15 | 11.69 | 6.32 | 28.00 | 68.22 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 48.81 | 35.18 | 76.00 | 126.21 |
| predictive(w=0.25,h=5)@baseline | 50.79 | 36.60 | 76.00 | 126.40 |
| predictive(w=0.25,h=5)@i1_surge | 41.23 | 29.64 | 70.00 | 114.40 |
| predictive(w=0.25,h=5)@i1_surge_900 | 42.81 | 30.86 | 69.00 | 117.24 |
| predictive(w=0.25,h=5)@i2_cap | 49.10 | 35.41 | 76.00 | 124.74 |
| predictive(w=0.25,h=5)@i2_cap_025 | 48.94 | 35.32 | 76.00 | 123.79 |
| predictive(w=0.25,h=5)@i2_waiting_only | 46.03 | 33.25 | 73.00 | 126.44 |
| predictive(w=0.25,h=5)@i3_guard | 46.01 | 33.12 | 72.00 | 124.81 |
| predictive(w=0.25,h=5)@i3_guard_15 | 45.91 | 33.08 | 75.00 | 124.15 |
| predictive(w=0.5,h=5)@baseline | 49.31 | 35.50 | 76.00 | 123.13 |
| predictive(w=0.5,h=5)@i1_surge | 44.70 | 32.18 | 71.00 | 119.76 |
| predictive(w=0.5,h=5)@i1_surge_900 | 50.12 | 36.18 | 76.00 | 127.76 |
| predictive(w=0.5,h=5)@i2_cap | 51.53 | 37.16 | 76.00 | 126.60 |
| predictive(w=0.5,h=5)@i2_cap_025 | 47.15 | 33.95 | 76.00 | 121.55 |
| predictive(w=0.5,h=5)@i2_waiting_only | 44.82 | 32.40 | 68.00 | 127.58 |
| predictive(w=0.5,h=5)@i3_guard | 44.94 | 32.34 | 63.00 | 127.23 |
| predictive(w=0.5,h=5)@i3_guard_15 | 39.13 | 28.10 | 60.00 | 116.86 |
| predictive(w=1,h=5)@baseline | 61.07 | 44.20 | 76.00 | 137.77 |
| predictive(w=1,h=5)@i1_surge | 41.02 | 29.51 | 67.00 | 114.08 |
| predictive(w=1,h=5)@i1_surge_900 | 46.20 | 33.30 | 76.00 | 121.34 |
| predictive(w=1,h=5)@i2_cap | 50.04 | 36.06 | 76.00 | 124.98 |
| predictive(w=1,h=5)@i2_cap_025 | 47.73 | 34.38 | 76.00 | 123.81 |
| predictive(w=1,h=5)@i2_waiting_only | 48.80 | 35.34 | 64.00 | 137.43 |
| predictive(w=1,h=5)@i3_guard | 46.00 | 33.18 | 59.00 | 129.04 |
| predictive(w=1,h=5)@i3_guard_15 | 40.67 | 29.27 | 54.00 | 119.62 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_north | avg_queue_south | avg_queue_east | avg_queue_west |
|---|---:|---:|---:|---:|
| adaptive | 3.79 | 0.53 | 2.61 | 2.33 |
| predictive(w=0.25,h=5)@baseline | 4.31 | 0.61 | 2.55 | 2.03 |
| predictive(w=0.25,h=5)@i1_surge | 3.33 | 0.49 | 2.42 | 2.01 |
| predictive(w=0.25,h=5)@i1_surge_900 | 3.42 | 0.52 | 2.41 | 2.11 |
| predictive(w=0.25,h=5)@i2_cap | 3.95 | 0.58 | 2.66 | 2.06 |
| predictive(w=0.25,h=5)@i2_cap_025 | 3.86 | 0.59 | 2.66 | 2.17 |
| predictive(w=0.25,h=5)@i2_waiting_only | 3.54 | 0.50 | 2.66 | 2.39 |
| predictive(w=0.25,h=5)@i3_guard | 3.90 | 0.55 | 2.26 | 2.16 |
| predictive(w=0.25,h=5)@i3_guard_15 | 3.78 | 0.55 | 2.48 | 2.03 |
| predictive(w=0.5,h=5)@baseline | 4.63 | 0.75 | 2.23 | 1.84 |
| predictive(w=0.5,h=5)@i1_surge | 3.51 | 0.52 | 2.64 | 2.02 |
| predictive(w=0.5,h=5)@i1_surge_900 | 3.99 | 0.53 | 2.71 | 2.31 |
| predictive(w=0.5,h=5)@i2_cap | 4.16 | 0.60 | 2.79 | 2.05 |
| predictive(w=0.5,h=5)@i2_cap_025 | 3.77 | 0.54 | 2.57 | 2.14 |
| predictive(w=0.5,h=5)@i2_waiting_only | 3.46 | 0.44 | 2.72 | 2.41 |
| predictive(w=0.5,h=5)@i3_guard | 4.09 | 0.63 | 2.00 | 2.13 |
| predictive(w=0.5,h=5)@i3_guard_15 | 3.50 | 0.60 | 2.09 | 1.81 |
| predictive(w=1,h=5)@baseline | 6.85 | 1.05 | 2.43 | 1.84 |
| predictive(w=1,h=5)@i1_surge | 3.37 | 0.51 | 2.19 | 2.17 |
| predictive(w=1,h=5)@i1_surge_900 | 3.72 | 0.52 | 2.49 | 2.20 |
| predictive(w=1,h=5)@i2_cap | 4.01 | 0.59 | 2.76 | 2.06 |
| predictive(w=1,h=5)@i2_cap_025 | 3.74 | 0.51 | 2.63 | 2.23 |
| predictive(w=1,h=5)@i2_waiting_only | 3.75 | 0.45 | 2.90 | 2.92 |
| predictive(w=1,h=5)@i3_guard | 5.03 | 0.84 | 2.26 | 1.94 |
| predictive(w=1,h=5)@i3_guard_15 | 4.11 | 0.80 | 2.13 | 1.97 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 0/1 | +0.49 | +2.7% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 0/1 | +0.25 | +2.7% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +3.42 | +13.8% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.96 | +8.8% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +1.98 | +4.0% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 1/1 | -1.92 | -10.6% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 1/1 | -1.01 | -10.9% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 1/1 | -6.00 | -7.9% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 1/1 | -2.96 | -11.9% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.20 | +1.9% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -7.58 | -15.5% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_waiting_time | 1/1 | -1.53 | -8.5% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.80 | -8.7% |
| predictive(w=0.25,h=5)@i1_surge_900 | max_queue_length | 1/1 | -7.00 | -9.2% |
| predictive(w=0.25,h=5)@i1_surge_900 | worst_direction_avg_wait | 1/1 | -2.41 | -9.7% |
| predictive(w=0.25,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.27 | -2.5% |
| predictive(w=0.25,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 1/1 | -6.01 | -12.3% |
| predictive(w=0.25,h=5)@i2_cap | avg_waiting_time | 1/1 | -0.04 | -0.2% |
| predictive(w=0.25,h=5)@i2_cap | avg_queue_length | 1/1 | -0.02 | -0.2% |
| predictive(w=0.25,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +1.00 | +4.0% |
| predictive(w=0.25,h=5)@i2_cap | am_peak_avg_waiting_time | 1/1 | -0.63 | -5.7% |
| predictive(w=0.25,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.28 | +0.6% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.04 | +0.2% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.02 | +0.2% |
| predictive(w=0.25,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.47 | +1.9% |
| predictive(w=0.25,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 1/1 | -0.29 | -2.6% |
| predictive(w=0.25,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.12 | +0.3% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_waiting_time | 1/1 | -0.35 | -1.9% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_queue_length | 1/1 | -0.18 | -1.9% |
| predictive(w=0.25,h=5)@i2_waiting_only | max_queue_length | 1/1 | -3.00 | -3.9% |
| predictive(w=0.25,h=5)@i2_waiting_only | worst_direction_avg_wait | 1/1 | -1.61 | -6.5% |
| predictive(w=0.25,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.96 | +8.8% |
| predictive(w=0.25,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 1/1 | -2.78 | -5.7% |
| predictive(w=0.25,h=5)@i3_guard | avg_waiting_time | 1/1 | -0.74 | -4.1% |
| predictive(w=0.25,h=5)@i3_guard | avg_queue_length | 1/1 | -0.40 | -4.3% |
| predictive(w=0.25,h=5)@i3_guard | max_queue_length | 1/1 | -4.00 | -5.3% |
| predictive(w=0.25,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +0.70 | +2.8% |
| predictive(w=0.25,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.96 | +8.8% |
| predictive(w=0.25,h=5)@i3_guard | pm_peak_avg_waiting_time | 1/1 | -2.80 | -5.7% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_waiting_time | 1/1 | -0.80 | -4.4% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_queue_length | 1/1 | -0.43 | -4.6% |
| predictive(w=0.25,h=5)@i3_guard_15 | max_queue_length | 1/1 | -1.00 | -1.3% |
| predictive(w=0.25,h=5)@i3_guard_15 | worst_direction_avg_wait | 1/1 | -0.07 | -0.3% |
| predictive(w=0.25,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.14 | +1.3% |
| predictive(w=0.25,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 1/1 | -2.90 | -5.9% |
| predictive(w=0.5,h=5)@baseline | avg_waiting_time | 0/1 | +0.38 | +2.1% |
| predictive(w=0.5,h=5)@baseline | avg_queue_length | 0/1 | +0.19 | +2.0% |
| predictive(w=0.5,h=5)@baseline | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@baseline | worst_direction_avg_wait | 0/1 | +5.48 | +22.1% |
| predictive(w=0.5,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.33 | +3.0% |
| predictive(w=0.5,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.49 | +1.0% |
| predictive(w=0.5,h=5)@i1_surge | avg_waiting_time | 1/1 | -1.09 | -6.0% |
| predictive(w=0.5,h=5)@i1_surge | avg_queue_length | 1/1 | -0.58 | -6.2% |
| predictive(w=0.5,h=5)@i1_surge | max_queue_length | 1/1 | -5.00 | -6.6% |
| predictive(w=0.5,h=5)@i1_surge | worst_direction_avg_wait | 1/1 | -1.83 | -7.4% |
| predictive(w=0.5,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.05 | +0.4% |
| predictive(w=0.5,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -4.12 | -8.4% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.53 | +2.9% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.27 | +3.0% |
| predictive(w=0.5,h=5)@i1_surge_900 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +1.27 | +5.1% |
| predictive(w=0.5,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +1.38 | +12.6% |
| predictive(w=0.5,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +1.31 | +2.7% |
| predictive(w=0.5,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.68 | +3.7% |
| predictive(w=0.5,h=5)@i2_cap | avg_queue_length | 0/1 | +0.35 | +3.7% |
| predictive(w=0.5,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +2.40 | +9.7% |
| predictive(w=0.5,h=5)@i2_cap | am_peak_avg_waiting_time | 1/1 | -0.29 | -2.6% |
| predictive(w=0.5,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +2.72 | +5.6% |
| predictive(w=0.5,h=5)@i2_cap_025 | avg_waiting_time | 1/1 | -0.44 | -2.4% |
| predictive(w=0.5,h=5)@i2_cap_025 | avg_queue_length | 1/1 | -0.23 | -2.5% |
| predictive(w=0.5,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | worst_direction_avg_wait | 1/1 | -0.14 | -0.6% |
| predictive(w=0.5,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 1/1 | -1.66 | -3.4% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_waiting_time | 1/1 | -0.48 | -2.7% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_queue_length | 1/1 | -0.24 | -2.6% |
| predictive(w=0.5,h=5)@i2_waiting_only | max_queue_length | 1/1 | -8.00 | -10.5% |
| predictive(w=0.5,h=5)@i2_waiting_only | worst_direction_avg_wait | 1/1 | -2.17 | -8.7% |
| predictive(w=0.5,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +2.12 | +19.2% |
| predictive(w=0.5,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 1/1 | -3.99 | -8.2% |
| predictive(w=0.5,h=5)@i3_guard | avg_waiting_time | 1/1 | -0.77 | -4.2% |
| predictive(w=0.5,h=5)@i3_guard | avg_queue_length | 1/1 | -0.41 | -4.4% |
| predictive(w=0.5,h=5)@i3_guard | max_queue_length | 1/1 | -13.00 | -17.1% |
| predictive(w=0.5,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +1.96 | +7.9% |
| predictive(w=0.5,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.33 | +3.0% |
| predictive(w=0.5,h=5)@i3_guard | pm_peak_avg_waiting_time | 1/1 | -3.87 | -7.9% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_waiting_time | 1/1 | -2.41 | -13.3% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_queue_length | 1/1 | -1.26 | -13.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | max_queue_length | 1/1 | -16.00 | -21.1% |
| predictive(w=0.5,h=5)@i3_guard_15 | worst_direction_avg_wait | 1/1 | -1.88 | -7.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 1/1 | -0.27 | -2.4% |
| predictive(w=0.5,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 1/1 | -9.68 | -19.8% |
| predictive(w=1,h=5)@baseline | avg_waiting_time | 0/1 | +5.56 | +30.7% |
| predictive(w=1,h=5)@baseline | avg_queue_length | 0/1 | +2.90 | +31.4% |
| predictive(w=1,h=5)@baseline | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@baseline | worst_direction_avg_wait | 0/1 | +19.91 | +80.3% |
| predictive(w=1,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +1.81 | +16.4% |
| predictive(w=1,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +12.26 | +25.1% |
| predictive(w=1,h=5)@i1_surge | avg_waiting_time | 1/1 | -1.95 | -10.7% |
| predictive(w=1,h=5)@i1_surge | avg_queue_length | 1/1 | -1.03 | -11.1% |
| predictive(w=1,h=5)@i1_surge | max_queue_length | 1/1 | -9.00 | -11.8% |
| predictive(w=1,h=5)@i1_surge | worst_direction_avg_wait | 1/1 | -2.75 | -11.1% |
| predictive(w=1,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.09 | +0.8% |
| predictive(w=1,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -7.80 | -16.0% |
| predictive(w=1,h=5)@i1_surge_900 | avg_waiting_time | 1/1 | -0.61 | -3.4% |
| predictive(w=1,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.32 | -3.5% |
| predictive(w=1,h=5)@i1_surge_900 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i1_surge_900 | worst_direction_avg_wait | 1/1 | -0.44 | -1.8% |
| predictive(w=1,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.74 | +6.7% |
| predictive(w=1,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 1/1 | -2.61 | -5.3% |
| predictive(w=1,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.32 | +1.8% |
| predictive(w=1,h=5)@i2_cap | avg_queue_length | 0/1 | +0.17 | +1.8% |
| predictive(w=1,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +1.40 | +5.7% |
| predictive(w=1,h=5)@i2_cap | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +1.23 | +2.5% |
| predictive(w=1,h=5)@i2_cap_025 | avg_waiting_time | 1/1 | -0.29 | -1.6% |
| predictive(w=1,h=5)@i2_cap_025 | avg_queue_length | 1/1 | -0.15 | -1.7% |
| predictive(w=1,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | worst_direction_avg_wait | 1/1 | -0.30 | -1.2% |
| predictive(w=1,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 1/1 | -1.09 | -2.2% |
| predictive(w=1,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +1.42 | +7.8% |
| predictive(w=1,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.76 | +8.2% |
| predictive(w=1,h=5)@i2_waiting_only | max_queue_length | 1/1 | -12.00 | -15.8% |
| predictive(w=1,h=5)@i2_waiting_only | worst_direction_avg_wait | 1/1 | -0.29 | -1.2% |
| predictive(w=1,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +6.89 | +62.6% |
| predictive(w=1,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 1/1 | -0.02 | -0.0% |
| predictive(w=1,h=5)@i3_guard | avg_waiting_time | 0/1 | +1.54 | +8.5% |
| predictive(w=1,h=5)@i3_guard | avg_queue_length | 0/1 | +0.80 | +8.7% |
| predictive(w=1,h=5)@i3_guard | max_queue_length | 1/1 | -17.00 | -22.4% |
| predictive(w=1,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +8.08 | +32.6% |
| predictive(w=1,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +1.93 | +17.5% |
| predictive(w=1,h=5)@i3_guard | pm_peak_avg_waiting_time | 1/1 | -2.82 | -5.8% |
| predictive(w=1,h=5)@i3_guard_15 | avg_waiting_time | 1/1 | -0.45 | -2.5% |
| predictive(w=1,h=5)@i3_guard_15 | avg_queue_length | 1/1 | -0.25 | -2.7% |
| predictive(w=1,h=5)@i3_guard_15 | max_queue_length | 1/1 | -22.00 | -28.9% |
| predictive(w=1,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +2.12 | +8.5% |
| predictive(w=1,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.68 | +6.2% |
| predictive(w=1,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 1/1 | -8.15 | -16.7% |

### Day type friday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 18.09 | 9.26 | 76.00 | 78.13 |
| predictive(w=0.25,h=5)@baseline | 18.59 | 9.51 | 76.00 | 78.14 |
| predictive(w=0.25,h=5)@i1_surge | 16.18 | 8.25 | 70.00 | 75.16 |
| predictive(w=0.25,h=5)@i1_surge_900 | 16.56 | 8.46 | 69.00 | 75.88 |
| predictive(w=0.25,h=5)@i2_cap | 18.05 | 9.24 | 76.00 | 77.54 |
| predictive(w=0.25,h=5)@i2_cap_025 | 18.13 | 9.28 | 76.00 | 77.49 |
| predictive(w=0.25,h=5)@i2_waiting_only | 17.75 | 9.09 | 73.00 | 78.97 |
| predictive(w=0.25,h=5)@i3_guard | 17.35 | 8.86 | 72.00 | 77.73 |
| predictive(w=0.25,h=5)@i3_guard_15 | 17.29 | 8.84 | 75.00 | 77.44 |
| predictive(w=0.5,h=5)@baseline | 18.47 | 9.45 | 76.00 | 77.37 |
| predictive(w=0.5,h=5)@i1_surge | 17.00 | 8.69 | 71.00 | 76.41 |
| predictive(w=0.5,h=5)@i1_surge_900 | 18.62 | 9.54 | 76.00 | 78.92 |
| predictive(w=0.5,h=5)@i2_cap | 18.77 | 9.61 | 76.00 | 78.16 |
| predictive(w=0.5,h=5)@i2_cap_025 | 17.65 | 9.03 | 76.00 | 76.90 |
| predictive(w=0.5,h=5)@i2_waiting_only | 17.61 | 9.02 | 68.00 | 79.80 |
| predictive(w=0.5,h=5)@i3_guard | 17.33 | 8.86 | 63.00 | 78.44 |
| predictive(w=0.5,h=5)@i3_guard_15 | 15.69 | 8.00 | 60.00 | 75.46 |
| predictive(w=1,h=5)@baseline | 23.65 | 12.17 | 76.00 | 83.65 |
| predictive(w=1,h=5)@i1_surge | 16.15 | 8.24 | 67.00 | 75.14 |
| predictive(w=1,h=5)@i1_surge_900 | 17.49 | 8.94 | 76.00 | 77.00 |
| predictive(w=1,h=5)@i2_cap | 18.42 | 9.43 | 76.00 | 77.81 |
| predictive(w=1,h=5)@i2_cap_025 | 17.80 | 9.11 | 76.00 | 77.49 |
| predictive(w=1,h=5)@i2_waiting_only | 19.51 | 10.02 | 64.00 | 85.29 |
| predictive(w=1,h=5)@i3_guard | 19.64 | 10.06 | 59.00 | 81.26 |
| predictive(w=1,h=5)@i3_guard_15 | 17.65 | 9.02 | 54.00 | 78.05 |

