# Day evaluation: val days 2026-03-28..2026-03-28

SYNTHETIC / SIMULATED. Network single. Prediction model(s) random_forest_v2. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 4.35 | 1.23 | 9.00 | 55.97 | 0.62 | 1071.62 | 115.99 | 1.00 | 4.48 |
| predictive(w=0.25,h=5)@baseline | 4.38 | 1.23 | 7.00 | 55.97 | 0.61 | 1071.75 | 115.89 | 1.00 | 4.77 |
| predictive(w=0.25,h=5)@i1_surge | 4.40 | 1.24 | 12.00 | 56.05 | 0.62 | 1071.75 | 116.15 | 1.00 | 4.68 |
| predictive(w=0.25,h=5)@i1_surge_900 | 4.40 | 1.24 | 10.00 | 56.04 | 0.62 | 1071.75 | 116.08 | 1.00 | 4.59 |
| predictive(w=0.25,h=5)@i2_cap | 4.35 | 1.23 | 9.00 | 55.97 | 0.62 | 1071.62 | 115.99 | 1.00 | 4.48 |
| predictive(w=0.25,h=5)@i2_cap_025 | 4.35 | 1.23 | 9.00 | 55.97 | 0.62 | 1071.62 | 115.99 | 1.00 | 4.48 |
| predictive(w=0.25,h=5)@i2_waiting_only | 4.51 | 1.28 | 9.00 | 56.22 | 0.63 | 1071.75 | 116.60 | 1.00 | 4.65 |
| predictive(w=0.25,h=5)@i3_guard | 4.38 | 1.23 | 7.00 | 55.97 | 0.61 | 1071.75 | 115.89 | 1.00 | 4.77 |
| predictive(w=0.25,h=5)@i3_guard_15 | 4.38 | 1.23 | 7.00 | 55.97 | 0.61 | 1071.75 | 115.89 | 1.00 | 4.77 |
| predictive(w=0.5,h=5)@baseline | 4.62 | 1.30 | 7.00 | 56.12 | 0.60 | 1071.75 | 115.89 | 0.94 | 6.00 |
| predictive(w=0.5,h=5)@i1_surge | 4.44 | 1.25 | 11.00 | 56.10 | 0.62 | 1071.75 | 116.25 | 1.00 | 4.62 |
| predictive(w=0.5,h=5)@i1_surge_900 | 4.37 | 1.23 | 11.00 | 56.01 | 0.62 | 1071.75 | 116.11 | 1.00 | 4.58 |
| predictive(w=0.5,h=5)@i2_cap | 4.35 | 1.23 | 9.00 | 55.97 | 0.62 | 1071.62 | 115.99 | 1.00 | 4.48 |
| predictive(w=0.5,h=5)@i2_cap_025 | 4.35 | 1.23 | 9.00 | 55.97 | 0.62 | 1071.62 | 115.99 | 1.00 | 4.48 |
| predictive(w=0.5,h=5)@i2_waiting_only | 4.50 | 1.27 | 10.00 | 56.21 | 0.63 | 1071.75 | 116.58 | 1.00 | 4.71 |
| predictive(w=0.5,h=5)@i3_guard | 4.62 | 1.30 | 7.00 | 56.12 | 0.60 | 1071.75 | 115.89 | 0.94 | 6.00 |
| predictive(w=0.5,h=5)@i3_guard_15 | 4.63 | 1.31 | 8.00 | 56.15 | 0.61 | 1071.75 | 115.93 | 0.95 | 5.92 |
| predictive(w=1,h=5)@baseline | 6.10 | 1.74 | 8.00 | 57.58 | 0.60 | 1071.62 | 117.75 | 0.79 | 9.92 |
| predictive(w=1,h=5)@i1_surge | 4.47 | 1.26 | 10.00 | 56.12 | 0.62 | 1071.75 | 116.29 | 1.00 | 4.67 |
| predictive(w=1,h=5)@i1_surge_900 | 4.37 | 1.23 | 11.00 | 56.03 | 0.62 | 1071.75 | 116.19 | 1.00 | 4.58 |
| predictive(w=1,h=5)@i2_cap | 4.35 | 1.23 | 9.00 | 55.97 | 0.62 | 1071.62 | 115.99 | 1.00 | 4.48 |
| predictive(w=1,h=5)@i2_cap_025 | 4.35 | 1.23 | 9.00 | 55.97 | 0.62 | 1071.62 | 115.99 | 1.00 | 4.48 |
| predictive(w=1,h=5)@i2_waiting_only | 4.50 | 1.27 | 10.00 | 56.21 | 0.63 | 1071.75 | 116.58 | 1.00 | 4.71 |
| predictive(w=1,h=5)@i3_guard | 6.11 | 1.75 | 8.00 | 57.63 | 0.60 | 1071.62 | 117.83 | 0.79 | 9.94 |
| predictive(w=1,h=5)@i3_guard_15 | 5.96 | 1.70 | 8.00 | 57.46 | 0.60 | 1071.62 | 117.67 | 0.80 | 9.50 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 3.81 | 0.63 | 4.00 | 54.89 |
| predictive(w=0.25,h=5)@baseline | 3.82 | 0.63 | 5.00 | 54.93 |
| predictive(w=0.25,h=5)@i1_surge | 3.70 | 0.60 | 4.00 | 54.72 |
| predictive(w=0.25,h=5)@i1_surge_900 | 3.74 | 0.62 | 5.00 | 54.79 |
| predictive(w=0.25,h=5)@i2_cap | 3.81 | 0.63 | 4.00 | 54.89 |
| predictive(w=0.25,h=5)@i2_cap_025 | 3.81 | 0.63 | 4.00 | 54.89 |
| predictive(w=0.25,h=5)@i2_waiting_only | 4.02 | 0.66 | 4.00 | 55.08 |
| predictive(w=0.25,h=5)@i3_guard | 3.82 | 0.63 | 5.00 | 54.93 |
| predictive(w=0.25,h=5)@i3_guard_15 | 3.82 | 0.63 | 5.00 | 54.93 |
| predictive(w=0.5,h=5)@baseline | 4.04 | 0.66 | 5.00 | 55.12 |
| predictive(w=0.5,h=5)@i1_surge | 3.56 | 0.58 | 6.00 | 54.55 |
| predictive(w=0.5,h=5)@i1_surge_900 | 3.87 | 0.64 | 4.00 | 54.99 |
| predictive(w=0.5,h=5)@i2_cap | 3.81 | 0.63 | 4.00 | 54.89 |
| predictive(w=0.5,h=5)@i2_cap_025 | 3.81 | 0.63 | 4.00 | 54.89 |
| predictive(w=0.5,h=5)@i2_waiting_only | 3.98 | 0.65 | 4.00 | 55.05 |
| predictive(w=0.5,h=5)@i3_guard | 4.04 | 0.66 | 5.00 | 55.12 |
| predictive(w=0.5,h=5)@i3_guard_15 | 4.11 | 0.68 | 5.00 | 55.23 |
| predictive(w=1,h=5)@baseline | 4.64 | 0.77 | 5.00 | 55.67 |
| predictive(w=1,h=5)@i1_surge | 3.86 | 0.63 | 4.00 | 54.91 |
| predictive(w=1,h=5)@i1_surge_900 | 4.00 | 0.66 | 5.00 | 55.17 |
| predictive(w=1,h=5)@i2_cap | 3.81 | 0.63 | 4.00 | 54.89 |
| predictive(w=1,h=5)@i2_cap_025 | 3.81 | 0.63 | 4.00 | 54.89 |
| predictive(w=1,h=5)@i2_waiting_only | 3.98 | 0.65 | 4.00 | 55.05 |
| predictive(w=1,h=5)@i3_guard | 4.58 | 0.76 | 5.00 | 55.63 |
| predictive(w=1,h=5)@i3_guard_15 | 4.76 | 0.79 | 5.00 | 55.79 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 4.43 | 1.45 | 7.00 | 56.07 |
| predictive(w=0.25,h=5)@baseline | 4.57 | 1.49 | 7.00 | 56.27 |
| predictive(w=0.25,h=5)@i1_surge | 4.45 | 1.46 | 6.00 | 56.17 |
| predictive(w=0.25,h=5)@i1_surge_900 | 4.48 | 1.47 | 8.00 | 56.13 |
| predictive(w=0.25,h=5)@i2_cap | 4.43 | 1.45 | 7.00 | 56.07 |
| predictive(w=0.25,h=5)@i2_cap_025 | 4.43 | 1.45 | 7.00 | 56.07 |
| predictive(w=0.25,h=5)@i2_waiting_only | 4.51 | 1.48 | 7.00 | 56.28 |
| predictive(w=0.25,h=5)@i3_guard | 4.57 | 1.49 | 7.00 | 56.27 |
| predictive(w=0.25,h=5)@i3_guard_15 | 4.57 | 1.49 | 7.00 | 56.27 |
| predictive(w=0.5,h=5)@baseline | 4.81 | 1.57 | 7.00 | 56.35 |
| predictive(w=0.5,h=5)@i1_surge | 4.60 | 1.50 | 6.00 | 56.34 |
| predictive(w=0.5,h=5)@i1_surge_900 | 4.48 | 1.46 | 6.00 | 56.17 |
| predictive(w=0.5,h=5)@i2_cap | 4.43 | 1.45 | 7.00 | 56.07 |
| predictive(w=0.5,h=5)@i2_cap_025 | 4.43 | 1.45 | 7.00 | 56.07 |
| predictive(w=0.5,h=5)@i2_waiting_only | 4.52 | 1.49 | 7.00 | 56.28 |
| predictive(w=0.5,h=5)@i3_guard | 4.81 | 1.57 | 7.00 | 56.35 |
| predictive(w=0.5,h=5)@i3_guard_15 | 4.75 | 1.56 | 6.00 | 56.25 |
| predictive(w=1,h=5)@baseline | 6.39 | 2.12 | 7.00 | 57.92 |
| predictive(w=1,h=5)@i1_surge | 4.62 | 1.52 | 6.00 | 56.28 |
| predictive(w=1,h=5)@i1_surge_900 | 4.57 | 1.50 | 6.00 | 56.31 |
| predictive(w=1,h=5)@i2_cap | 4.43 | 1.45 | 7.00 | 56.07 |
| predictive(w=1,h=5)@i2_cap_025 | 4.43 | 1.45 | 7.00 | 56.07 |
| predictive(w=1,h=5)@i2_waiting_only | 4.52 | 1.49 | 7.00 | 56.28 |
| predictive(w=1,h=5)@i3_guard | 6.44 | 2.14 | 8.00 | 58.01 |
| predictive(w=1,h=5)@i3_guard_15 | 6.36 | 2.11 | 7.00 | 57.96 |

### Incident windows (surge + 15 min) (mean over 1 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 5.23 | 2.19 | 9.00 | 57.79 |
| predictive(w=0.25,h=5)@baseline | 4.40 | 1.84 | 7.00 | 56.34 |
| predictive(w=0.25,h=5)@i1_surge | 5.81 | 2.45 | 12.00 | 58.54 |
| predictive(w=0.25,h=5)@i1_surge_900 | 5.30 | 2.24 | 10.00 | 57.86 |
| predictive(w=0.25,h=5)@i2_cap | 5.23 | 2.19 | 9.00 | 57.79 |
| predictive(w=0.25,h=5)@i2_cap_025 | 5.23 | 2.19 | 9.00 | 57.79 |
| predictive(w=0.25,h=5)@i2_waiting_only | 5.39 | 2.27 | 9.00 | 58.00 |
| predictive(w=0.25,h=5)@i3_guard | 4.40 | 1.84 | 7.00 | 56.34 |
| predictive(w=0.25,h=5)@i3_guard_15 | 4.40 | 1.84 | 7.00 | 56.34 |
| predictive(w=0.5,h=5)@baseline | 5.45 | 2.28 | 6.00 | 57.37 |
| predictive(w=0.5,h=5)@i1_surge | 5.69 | 2.40 | 11.00 | 58.55 |
| predictive(w=0.5,h=5)@i1_surge_900 | 5.93 | 2.51 | 11.00 | 58.71 |
| predictive(w=0.5,h=5)@i2_cap | 5.23 | 2.19 | 9.00 | 57.79 |
| predictive(w=0.5,h=5)@i2_cap_025 | 5.23 | 2.19 | 9.00 | 57.79 |
| predictive(w=0.5,h=5)@i2_waiting_only | 5.54 | 2.35 | 10.00 | 58.27 |
| predictive(w=0.5,h=5)@i3_guard | 5.45 | 2.28 | 6.00 | 57.37 |
| predictive(w=0.5,h=5)@i3_guard_15 | 5.46 | 2.27 | 8.00 | 57.28 |
| predictive(w=1,h=5)@baseline | 8.39 | 3.54 | 8.00 | 60.27 |
| predictive(w=1,h=5)@i1_surge | 6.14 | 2.58 | 10.00 | 59.03 |
| predictive(w=1,h=5)@i1_surge_900 | 5.15 | 2.15 | 11.00 | 57.60 |
| predictive(w=1,h=5)@i2_cap | 5.23 | 2.19 | 9.00 | 57.79 |
| predictive(w=1,h=5)@i2_cap_025 | 5.23 | 2.19 | 9.00 | 57.79 |
| predictive(w=1,h=5)@i2_waiting_only | 5.54 | 2.35 | 10.00 | 58.27 |
| predictive(w=1,h=5)@i3_guard | 8.33 | 3.53 | 8.00 | 60.27 |
| predictive(w=1,h=5)@i3_guard_15 | 7.52 | 3.16 | 8.00 | 59.62 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_north | avg_queue_south | avg_queue_east | avg_queue_west |
|---|---:|---:|---:|---:|
| adaptive | 0.31 | 0.23 | 0.38 | 0.31 |
| predictive(w=0.25,h=5)@baseline | 0.34 | 0.25 | 0.35 | 0.29 |
| predictive(w=0.25,h=5)@i1_surge | 0.31 | 0.22 | 0.40 | 0.31 |
| predictive(w=0.25,h=5)@i1_surge_900 | 0.30 | 0.23 | 0.39 | 0.32 |
| predictive(w=0.25,h=5)@i2_cap | 0.31 | 0.23 | 0.38 | 0.31 |
| predictive(w=0.25,h=5)@i2_cap_025 | 0.31 | 0.23 | 0.38 | 0.31 |
| predictive(w=0.25,h=5)@i2_waiting_only | 0.33 | 0.23 | 0.39 | 0.33 |
| predictive(w=0.25,h=5)@i3_guard | 0.34 | 0.25 | 0.35 | 0.29 |
| predictive(w=0.25,h=5)@i3_guard_15 | 0.34 | 0.25 | 0.35 | 0.29 |
| predictive(w=0.5,h=5)@baseline | 0.43 | 0.32 | 0.30 | 0.26 |
| predictive(w=0.5,h=5)@i1_surge | 0.31 | 0.23 | 0.39 | 0.32 |
| predictive(w=0.5,h=5)@i1_surge_900 | 0.31 | 0.22 | 0.39 | 0.31 |
| predictive(w=0.5,h=5)@i2_cap | 0.31 | 0.23 | 0.38 | 0.31 |
| predictive(w=0.5,h=5)@i2_cap_025 | 0.31 | 0.23 | 0.38 | 0.31 |
| predictive(w=0.5,h=5)@i2_waiting_only | 0.32 | 0.22 | 0.40 | 0.33 |
| predictive(w=0.5,h=5)@i3_guard | 0.43 | 0.32 | 0.30 | 0.26 |
| predictive(w=0.5,h=5)@i3_guard_15 | 0.44 | 0.31 | 0.30 | 0.26 |
| predictive(w=1,h=5)@baseline | 0.74 | 0.52 | 0.26 | 0.21 |
| predictive(w=1,h=5)@i1_surge | 0.32 | 0.23 | 0.40 | 0.32 |
| predictive(w=1,h=5)@i1_surge_900 | 0.30 | 0.22 | 0.39 | 0.33 |
| predictive(w=1,h=5)@i2_cap | 0.31 | 0.23 | 0.38 | 0.31 |
| predictive(w=1,h=5)@i2_cap_025 | 0.31 | 0.23 | 0.38 | 0.31 |
| predictive(w=1,h=5)@i2_waiting_only | 0.32 | 0.22 | 0.40 | 0.33 |
| predictive(w=1,h=5)@i3_guard | 0.73 | 0.53 | 0.26 | 0.22 |
| predictive(w=1,h=5)@i3_guard_15 | 0.71 | 0.50 | 0.27 | 0.22 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 0/1 | +0.03 | +0.7% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 0/1 | +0.01 | +0.6% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 1/1 | -2.00 | -22.2% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +0.29 | +6.6% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.01 | +0.2% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.14 | +3.2% |
| predictive(w=0.25,h=5)@baseline | incident_avg_waiting_time | 1/1 | -0.83 | -15.8% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.06 | +1.3% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.02 | +1.2% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 0/1 | +3.00 | +33.3% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.20 | +4.4% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.11 | -2.8% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.02 | +0.5% |
| predictive(w=0.25,h=5)@i1_surge | incident_avg_waiting_time | 0/1 | +0.58 | +11.0% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.05 | +1.2% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.01 | +1.2% |
| predictive(w=0.25,h=5)@i1_surge_900 | max_queue_length | 0/1 | +1.00 | +11.1% |
| predictive(w=0.25,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.11 | +2.6% |
| predictive(w=0.25,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.07 | -1.9% |
| predictive(w=0.25,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.05 | +1.1% |
| predictive(w=0.25,h=5)@i1_surge_900 | incident_avg_waiting_time | 0/1 | +0.07 | +1.3% |
| predictive(w=0.25,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap | incident_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_cap_025 | incident_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.16 | +3.8% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.05 | +4.1% |
| predictive(w=0.25,h=5)@i2_waiting_only | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.17 | +3.9% |
| predictive(w=0.25,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.21 | +5.6% |
| predictive(w=0.25,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +0.08 | +1.9% |
| predictive(w=0.25,h=5)@i2_waiting_only | incident_avg_waiting_time | 0/1 | +0.16 | +3.0% |
| predictive(w=0.25,h=5)@i3_guard | avg_waiting_time | 0/1 | +0.03 | +0.7% |
| predictive(w=0.25,h=5)@i3_guard | avg_queue_length | 0/1 | +0.01 | +0.6% |
| predictive(w=0.25,h=5)@i3_guard | max_queue_length | 1/1 | -2.00 | -22.2% |
| predictive(w=0.25,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +0.29 | +6.6% |
| predictive(w=0.25,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.01 | +0.2% |
| predictive(w=0.25,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +0.14 | +3.2% |
| predictive(w=0.25,h=5)@i3_guard | incident_avg_waiting_time | 1/1 | -0.83 | -15.8% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +0.03 | +0.7% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.01 | +0.6% |
| predictive(w=0.25,h=5)@i3_guard_15 | max_queue_length | 1/1 | -2.00 | -22.2% |
| predictive(w=0.25,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +0.29 | +6.6% |
| predictive(w=0.25,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.01 | +0.2% |
| predictive(w=0.25,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +0.14 | +3.2% |
| predictive(w=0.25,h=5)@i3_guard_15 | incident_avg_waiting_time | 1/1 | -0.83 | -15.8% |
| predictive(w=0.5,h=5)@baseline | avg_waiting_time | 0/1 | +0.27 | +6.3% |
| predictive(w=0.5,h=5)@baseline | avg_queue_length | 0/1 | +0.08 | +6.3% |
| predictive(w=0.5,h=5)@baseline | max_queue_length | 1/1 | -2.00 | -22.2% |
| predictive(w=0.5,h=5)@baseline | worst_direction_avg_wait | 0/1 | +1.52 | +34.0% |
| predictive(w=0.5,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.23 | +6.1% |
| predictive(w=0.5,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.38 | +8.6% |
| predictive(w=0.5,h=5)@baseline | incident_avg_waiting_time | 0/1 | +0.23 | +4.3% |
| predictive(w=0.5,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.09 | +2.0% |
| predictive(w=0.5,h=5)@i1_surge | avg_queue_length | 0/1 | +0.02 | +2.0% |
| predictive(w=0.5,h=5)@i1_surge | max_queue_length | 0/1 | +2.00 | +22.2% |
| predictive(w=0.5,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.14 | +3.2% |
| predictive(w=0.5,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.25 | -6.5% |
| predictive(w=0.5,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.17 | +3.8% |
| predictive(w=0.5,h=5)@i1_surge | incident_avg_waiting_time | 0/1 | +0.46 | +8.8% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.02 | +0.4% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.01 | +0.4% |
| predictive(w=0.5,h=5)@i1_surge_900 | max_queue_length | 0/1 | +2.00 | +22.2% |
| predictive(w=0.5,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.10 | +2.3% |
| predictive(w=0.5,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.06 | +1.6% |
| predictive(w=0.5,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.04 | +1.0% |
| predictive(w=0.5,h=5)@i1_surge_900 | incident_avg_waiting_time | 0/1 | +0.71 | +13.5% |
| predictive(w=0.5,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap | incident_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_cap_025 | incident_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.16 | +3.6% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.05 | +3.8% |
| predictive(w=0.5,h=5)@i2_waiting_only | max_queue_length | 0/1 | +1.00 | +11.1% |
| predictive(w=0.5,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.23 | +5.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.17 | +4.6% |
| predictive(w=0.5,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +0.09 | +2.1% |
| predictive(w=0.5,h=5)@i2_waiting_only | incident_avg_waiting_time | 0/1 | +0.31 | +6.0% |
| predictive(w=0.5,h=5)@i3_guard | avg_waiting_time | 0/1 | +0.27 | +6.3% |
| predictive(w=0.5,h=5)@i3_guard | avg_queue_length | 0/1 | +0.08 | +6.3% |
| predictive(w=0.5,h=5)@i3_guard | max_queue_length | 1/1 | -2.00 | -22.2% |
| predictive(w=0.5,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +1.52 | +34.0% |
| predictive(w=0.5,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.23 | +6.1% |
| predictive(w=0.5,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +0.38 | +8.6% |
| predictive(w=0.5,h=5)@i3_guard | incident_avg_waiting_time | 0/1 | +0.23 | +4.3% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +0.29 | +6.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.08 | +6.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | max_queue_length | 1/1 | -1.00 | -11.1% |
| predictive(w=0.5,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +1.44 | +32.3% |
| predictive(w=0.5,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.30 | +8.0% |
| predictive(w=0.5,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +0.31 | +7.1% |
| predictive(w=0.5,h=5)@i3_guard_15 | incident_avg_waiting_time | 0/1 | +0.24 | +4.5% |
| predictive(w=1,h=5)@baseline | avg_waiting_time | 0/1 | +1.75 | +40.2% |
| predictive(w=1,h=5)@baseline | avg_queue_length | 0/1 | +0.51 | +41.7% |
| predictive(w=1,h=5)@baseline | max_queue_length | 1/1 | -1.00 | -11.1% |
| predictive(w=1,h=5)@baseline | worst_direction_avg_wait | 0/1 | +5.44 | +121.4% |
| predictive(w=1,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.83 | +21.9% |
| predictive(w=1,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +1.96 | +44.1% |
| predictive(w=1,h=5)@baseline | incident_avg_waiting_time | 0/1 | +3.16 | +60.5% |
| predictive(w=1,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.12 | +2.9% |
| predictive(w=1,h=5)@i1_surge | avg_queue_length | 0/1 | +0.04 | +3.0% |
| predictive(w=1,h=5)@i1_surge | max_queue_length | 0/1 | +1.00 | +11.1% |
| predictive(w=1,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.19 | +4.1% |
| predictive(w=1,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.05 | +1.4% |
| predictive(w=1,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.19 | +4.3% |
| predictive(w=1,h=5)@i1_surge | incident_avg_waiting_time | 0/1 | +0.92 | +17.5% |
| predictive(w=1,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.02 | +0.5% |
| predictive(w=1,h=5)@i1_surge_900 | avg_queue_length | 0/1 | +0.01 | +0.7% |
| predictive(w=1,h=5)@i1_surge_900 | max_queue_length | 0/1 | +2.00 | +22.2% |
| predictive(w=1,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.10 | +2.1% |
| predictive(w=1,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.19 | +4.9% |
| predictive(w=1,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 0/1 | +0.13 | +3.0% |
| predictive(w=1,h=5)@i1_surge_900 | incident_avg_waiting_time | 1/1 | -0.08 | -1.6% |
| predictive(w=1,h=5)@i2_cap | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap | incident_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | avg_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | worst_direction_avg_wait | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | am_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | pm_peak_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_cap_025 | incident_avg_waiting_time | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.16 | +3.6% |
| predictive(w=1,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.05 | +3.8% |
| predictive(w=1,h=5)@i2_waiting_only | max_queue_length | 0/1 | +1.00 | +11.1% |
| predictive(w=1,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.23 | +5.0% |
| predictive(w=1,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.17 | +4.6% |
| predictive(w=1,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +0.09 | +2.1% |
| predictive(w=1,h=5)@i2_waiting_only | incident_avg_waiting_time | 0/1 | +0.31 | +6.0% |
| predictive(w=1,h=5)@i3_guard | avg_waiting_time | 0/1 | +1.77 | +40.6% |
| predictive(w=1,h=5)@i3_guard | avg_queue_length | 0/1 | +0.52 | +42.4% |
| predictive(w=1,h=5)@i3_guard | max_queue_length | 1/1 | -1.00 | -11.1% |
| predictive(w=1,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +5.46 | +122.0% |
| predictive(w=1,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.77 | +20.2% |
| predictive(w=1,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +2.01 | +45.3% |
| predictive(w=1,h=5)@i3_guard | incident_avg_waiting_time | 0/1 | +3.10 | +59.3% |
| predictive(w=1,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +1.61 | +37.0% |
| predictive(w=1,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.47 | +38.4% |
| predictive(w=1,h=5)@i3_guard_15 | max_queue_length | 1/1 | -1.00 | -11.1% |
| predictive(w=1,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +5.02 | +112.2% |
| predictive(w=1,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.95 | +25.0% |
| predictive(w=1,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +1.93 | +43.6% |
| predictive(w=1,h=5)@i3_guard_15 | incident_avg_waiting_time | 0/1 | +2.29 | +43.9% |

### Day type saturday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=0.25,h=5)@baseline | 4.38 | 1.23 | 7.00 | 55.97 |
| predictive(w=0.25,h=5)@i1_surge | 4.40 | 1.24 | 12.00 | 56.05 |
| predictive(w=0.25,h=5)@i1_surge_900 | 4.40 | 1.24 | 10.00 | 56.04 |
| predictive(w=0.25,h=5)@i2_cap | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=0.25,h=5)@i2_cap_025 | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=0.25,h=5)@i2_waiting_only | 4.51 | 1.28 | 9.00 | 56.22 |
| predictive(w=0.25,h=5)@i3_guard | 4.38 | 1.23 | 7.00 | 55.97 |
| predictive(w=0.25,h=5)@i3_guard_15 | 4.38 | 1.23 | 7.00 | 55.97 |
| predictive(w=0.5,h=5)@baseline | 4.62 | 1.30 | 7.00 | 56.12 |
| predictive(w=0.5,h=5)@i1_surge | 4.44 | 1.25 | 11.00 | 56.10 |
| predictive(w=0.5,h=5)@i1_surge_900 | 4.37 | 1.23 | 11.00 | 56.01 |
| predictive(w=0.5,h=5)@i2_cap | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=0.5,h=5)@i2_cap_025 | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=0.5,h=5)@i2_waiting_only | 4.50 | 1.27 | 10.00 | 56.21 |
| predictive(w=0.5,h=5)@i3_guard | 4.62 | 1.30 | 7.00 | 56.12 |
| predictive(w=0.5,h=5)@i3_guard_15 | 4.63 | 1.31 | 8.00 | 56.15 |
| predictive(w=1,h=5)@baseline | 6.10 | 1.74 | 8.00 | 57.58 |
| predictive(w=1,h=5)@i1_surge | 4.47 | 1.26 | 10.00 | 56.12 |
| predictive(w=1,h=5)@i1_surge_900 | 4.37 | 1.23 | 11.00 | 56.03 |
| predictive(w=1,h=5)@i2_cap | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=1,h=5)@i2_cap_025 | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=1,h=5)@i2_waiting_only | 4.50 | 1.27 | 10.00 | 56.21 |
| predictive(w=1,h=5)@i3_guard | 6.11 | 1.75 | 8.00 | 57.63 |
| predictive(w=1,h=5)@i3_guard_15 | 5.96 | 1.70 | 8.00 | 57.46 |

