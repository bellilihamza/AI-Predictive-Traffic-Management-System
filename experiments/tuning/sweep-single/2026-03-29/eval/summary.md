# Day evaluation: val days 2026-03-29..2026-03-29

SYNTHETIC / SIMULATED. Network single. Prediction model(s) random_forest_v2. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 3.91 | 0.75 | 6.00 | 55.13 | 0.55 | 716.62 | 113.86 | 1.00 | 3.96 |
| predictive(w=0.25,h=5)@baseline | 3.87 | 0.74 | 7.00 | 55.13 | 0.57 | 716.69 | 113.88 | 1.00 | 4.07 |
| predictive(w=0.25,h=5)@i1_surge | 3.86 | 0.74 | 6.00 | 55.14 | 0.56 | 716.69 | 114.02 | 1.00 | 3.97 |
| predictive(w=0.25,h=5)@i1_surge_900 | 3.89 | 0.75 | 7.00 | 55.11 | 0.56 | 716.62 | 113.81 | 1.00 | 4.01 |
| predictive(w=0.25,h=5)@i2_cap | 3.91 | 0.75 | 6.00 | 55.13 | 0.55 | 716.62 | 113.86 | 1.00 | 3.96 |
| predictive(w=0.25,h=5)@i2_cap_025 | 3.91 | 0.75 | 6.00 | 55.13 | 0.55 | 716.62 | 113.86 | 1.00 | 3.96 |
| predictive(w=0.25,h=5)@i2_waiting_only | 4.16 | 0.80 | 7.00 | 55.57 | 0.59 | 716.69 | 115.04 | 1.00 | 4.42 |
| predictive(w=0.25,h=5)@i3_guard | 3.87 | 0.74 | 7.00 | 55.13 | 0.57 | 716.69 | 113.88 | 1.00 | 4.07 |
| predictive(w=0.25,h=5)@i3_guard_15 | 3.87 | 0.74 | 7.00 | 55.13 | 0.57 | 716.69 | 113.88 | 1.00 | 4.07 |
| predictive(w=0.5,h=5)@baseline | 4.11 | 0.79 | 7.00 | 55.30 | 0.56 | 716.62 | 113.96 | 0.98 | 4.85 |
| predictive(w=0.5,h=5)@i1_surge | 3.96 | 0.76 | 7.00 | 55.26 | 0.57 | 716.69 | 114.25 | 1.00 | 4.07 |
| predictive(w=0.5,h=5)@i1_surge_900 | 3.88 | 0.74 | 6.00 | 55.15 | 0.56 | 716.62 | 114.02 | 1.00 | 4.00 |
| predictive(w=0.5,h=5)@i2_cap | 3.91 | 0.75 | 6.00 | 55.13 | 0.55 | 716.62 | 113.86 | 1.00 | 3.96 |
| predictive(w=0.5,h=5)@i2_cap_025 | 3.91 | 0.75 | 6.00 | 55.13 | 0.55 | 716.62 | 113.86 | 1.00 | 3.96 |
| predictive(w=0.5,h=5)@i2_waiting_only | 4.14 | 0.79 | 6.00 | 55.55 | 0.58 | 716.62 | 114.97 | 1.00 | 4.35 |
| predictive(w=0.5,h=5)@i3_guard | 4.11 | 0.79 | 7.00 | 55.30 | 0.56 | 716.62 | 113.96 | 0.98 | 4.85 |
| predictive(w=0.5,h=5)@i3_guard_15 | 4.12 | 0.79 | 7.00 | 55.32 | 0.56 | 716.62 | 114.01 | 0.99 | 4.71 |
| predictive(w=1,h=5)@baseline | 5.18 | 1.00 | 7.00 | 56.36 | 0.56 | 716.69 | 115.41 | 0.94 | 6.66 |
| predictive(w=1,h=5)@i1_surge | 4.05 | 0.78 | 7.00 | 55.33 | 0.57 | 716.62 | 114.36 | 1.00 | 4.19 |
| predictive(w=1,h=5)@i1_surge_900 | 3.91 | 0.75 | 7.00 | 55.19 | 0.56 | 716.69 | 114.18 | 1.00 | 4.03 |
| predictive(w=1,h=5)@i2_cap | 3.91 | 0.75 | 6.00 | 55.13 | 0.55 | 716.62 | 113.86 | 1.00 | 3.96 |
| predictive(w=1,h=5)@i2_cap_025 | 3.91 | 0.75 | 6.00 | 55.13 | 0.55 | 716.62 | 113.86 | 1.00 | 3.96 |
| predictive(w=1,h=5)@i2_waiting_only | 4.14 | 0.79 | 6.00 | 55.55 | 0.58 | 716.62 | 114.97 | 1.00 | 4.35 |
| predictive(w=1,h=5)@i3_guard | 5.18 | 1.00 | 7.00 | 56.39 | 0.57 | 716.69 | 115.46 | 0.94 | 6.69 |
| predictive(w=1,h=5)@i3_guard_15 | 5.08 | 0.98 | 8.00 | 56.32 | 0.57 | 716.62 | 115.42 | 0.94 | 6.52 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 3.36 | 0.33 | 4.00 | 53.86 |
| predictive(w=0.25,h=5)@baseline | 3.46 | 0.33 | 3.00 | 54.32 |
| predictive(w=0.25,h=5)@i1_surge | 3.44 | 0.33 | 3.00 | 54.24 |
| predictive(w=0.25,h=5)@i1_surge_900 | 3.24 | 0.32 | 3.00 | 53.79 |
| predictive(w=0.25,h=5)@i2_cap | 3.36 | 0.33 | 4.00 | 53.86 |
| predictive(w=0.25,h=5)@i2_cap_025 | 3.36 | 0.33 | 4.00 | 53.86 |
| predictive(w=0.25,h=5)@i2_waiting_only | 3.99 | 0.38 | 3.00 | 55.02 |
| predictive(w=0.25,h=5)@i3_guard | 3.46 | 0.33 | 3.00 | 54.32 |
| predictive(w=0.25,h=5)@i3_guard_15 | 3.46 | 0.33 | 3.00 | 54.32 |
| predictive(w=0.5,h=5)@baseline | 3.43 | 0.33 | 3.00 | 54.37 |
| predictive(w=0.5,h=5)@i1_surge | 3.57 | 0.34 | 3.00 | 54.43 |
| predictive(w=0.5,h=5)@i1_surge_900 | 3.50 | 0.34 | 4.00 | 54.26 |
| predictive(w=0.5,h=5)@i2_cap | 3.36 | 0.33 | 4.00 | 53.86 |
| predictive(w=0.5,h=5)@i2_cap_025 | 3.36 | 0.33 | 4.00 | 53.86 |
| predictive(w=0.5,h=5)@i2_waiting_only | 3.99 | 0.38 | 3.00 | 55.02 |
| predictive(w=0.5,h=5)@i3_guard | 3.43 | 0.33 | 3.00 | 54.37 |
| predictive(w=0.5,h=5)@i3_guard_15 | 3.53 | 0.34 | 3.00 | 54.52 |
| predictive(w=1,h=5)@baseline | 4.09 | 0.40 | 3.00 | 55.01 |
| predictive(w=1,h=5)@i1_surge | 3.72 | 0.36 | 4.00 | 54.61 |
| predictive(w=1,h=5)@i1_surge_900 | 3.62 | 0.35 | 3.00 | 54.50 |
| predictive(w=1,h=5)@i2_cap | 3.36 | 0.33 | 4.00 | 53.86 |
| predictive(w=1,h=5)@i2_cap_025 | 3.36 | 0.33 | 4.00 | 53.86 |
| predictive(w=1,h=5)@i2_waiting_only | 3.99 | 0.38 | 3.00 | 55.02 |
| predictive(w=1,h=5)@i3_guard | 4.09 | 0.40 | 3.00 | 55.03 |
| predictive(w=1,h=5)@i3_guard_15 | 4.08 | 0.40 | 4.00 | 54.99 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 4.02 | 0.90 | 5.00 | 55.26 |
| predictive(w=0.25,h=5)@baseline | 3.88 | 0.87 | 6.00 | 55.06 |
| predictive(w=0.25,h=5)@i1_surge | 3.79 | 0.85 | 5.00 | 54.93 |
| predictive(w=0.25,h=5)@i1_surge_900 | 3.87 | 0.87 | 5.00 | 55.01 |
| predictive(w=0.25,h=5)@i2_cap | 4.02 | 0.90 | 5.00 | 55.26 |
| predictive(w=0.25,h=5)@i2_cap_025 | 4.02 | 0.90 | 5.00 | 55.26 |
| predictive(w=0.25,h=5)@i2_waiting_only | 4.12 | 0.92 | 5.00 | 55.45 |
| predictive(w=0.25,h=5)@i3_guard | 3.88 | 0.87 | 6.00 | 55.06 |
| predictive(w=0.25,h=5)@i3_guard_15 | 3.88 | 0.87 | 6.00 | 55.06 |
| predictive(w=0.5,h=5)@baseline | 4.28 | 0.97 | 7.00 | 55.36 |
| predictive(w=0.5,h=5)@i1_surge | 3.93 | 0.88 | 5.00 | 55.12 |
| predictive(w=0.5,h=5)@i1_surge_900 | 3.90 | 0.88 | 5.00 | 55.09 |
| predictive(w=0.5,h=5)@i2_cap | 4.02 | 0.90 | 5.00 | 55.26 |
| predictive(w=0.5,h=5)@i2_cap_025 | 4.02 | 0.90 | 5.00 | 55.26 |
| predictive(w=0.5,h=5)@i2_waiting_only | 4.11 | 0.92 | 6.00 | 55.43 |
| predictive(w=0.5,h=5)@i3_guard | 4.28 | 0.97 | 7.00 | 55.36 |
| predictive(w=0.5,h=5)@i3_guard_15 | 4.24 | 0.96 | 7.00 | 55.29 |
| predictive(w=1,h=5)@baseline | 5.56 | 1.26 | 7.00 | 56.59 |
| predictive(w=1,h=5)@i1_surge | 4.07 | 0.92 | 6.00 | 55.34 |
| predictive(w=1,h=5)@i1_surge_900 | 3.80 | 0.85 | 5.00 | 54.99 |
| predictive(w=1,h=5)@i2_cap | 4.02 | 0.90 | 5.00 | 55.26 |
| predictive(w=1,h=5)@i2_cap_025 | 4.02 | 0.90 | 5.00 | 55.26 |
| predictive(w=1,h=5)@i2_waiting_only | 4.11 | 0.92 | 6.00 | 55.43 |
| predictive(w=1,h=5)@i3_guard | 5.60 | 1.27 | 7.00 | 56.69 |
| predictive(w=1,h=5)@i3_guard_15 | 5.43 | 1.23 | 7.00 | 56.50 |

### Incident windows (surge + 15 min) (mean over 1 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 4.25 | 1.30 | 6.00 | 56.15 |
| predictive(w=0.25,h=5)@baseline | 4.58 | 1.40 | 7.00 | 56.26 |
| predictive(w=0.25,h=5)@i1_surge | 4.35 | 1.32 | 6.00 | 56.30 |
| predictive(w=0.25,h=5)@i1_surge_900 | 4.42 | 1.35 | 7.00 | 56.28 |
| predictive(w=0.25,h=5)@i2_cap | 4.25 | 1.30 | 6.00 | 56.15 |
| predictive(w=0.25,h=5)@i2_cap_025 | 4.25 | 1.30 | 6.00 | 56.15 |
| predictive(w=0.25,h=5)@i2_waiting_only | 4.45 | 1.35 | 7.00 | 56.36 |
| predictive(w=0.25,h=5)@i3_guard | 4.58 | 1.40 | 7.00 | 56.26 |
| predictive(w=0.25,h=5)@i3_guard_15 | 4.58 | 1.40 | 7.00 | 56.26 |
| predictive(w=0.5,h=5)@baseline | 5.09 | 1.55 | 5.00 | 56.51 |
| predictive(w=0.5,h=5)@i1_surge | 4.25 | 1.29 | 7.00 | 55.96 |
| predictive(w=0.5,h=5)@i1_surge_900 | 4.42 | 1.35 | 6.00 | 56.33 |
| predictive(w=0.5,h=5)@i2_cap | 4.25 | 1.30 | 6.00 | 56.15 |
| predictive(w=0.5,h=5)@i2_cap_025 | 4.25 | 1.30 | 6.00 | 56.15 |
| predictive(w=0.5,h=5)@i2_waiting_only | 4.25 | 1.30 | 6.00 | 56.10 |
| predictive(w=0.5,h=5)@i3_guard | 5.09 | 1.55 | 5.00 | 56.51 |
| predictive(w=0.5,h=5)@i3_guard_15 | 5.06 | 1.54 | 6.00 | 56.39 |
| predictive(w=1,h=5)@baseline | 7.10 | 2.18 | 7.00 | 58.39 |
| predictive(w=1,h=5)@i1_surge | 4.56 | 1.37 | 7.00 | 56.33 |
| predictive(w=1,h=5)@i1_surge_900 | 4.45 | 1.36 | 7.00 | 56.39 |
| predictive(w=1,h=5)@i2_cap | 4.25 | 1.30 | 6.00 | 56.15 |
| predictive(w=1,h=5)@i2_cap_025 | 4.25 | 1.30 | 6.00 | 56.15 |
| predictive(w=1,h=5)@i2_waiting_only | 4.25 | 1.30 | 6.00 | 56.10 |
| predictive(w=1,h=5)@i3_guard | 7.02 | 2.14 | 7.00 | 58.38 |
| predictive(w=1,h=5)@i3_guard_15 | 6.50 | 1.99 | 8.00 | 58.01 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_north | avg_queue_south | avg_queue_east | avg_queue_west |
|---|---:|---:|---:|---:|
| adaptive | 0.23 | 0.12 | 0.18 | 0.22 |
| predictive(w=0.25,h=5)@baseline | 0.23 | 0.13 | 0.17 | 0.21 |
| predictive(w=0.25,h=5)@i1_surge | 0.23 | 0.13 | 0.17 | 0.21 |
| predictive(w=0.25,h=5)@i1_surge_900 | 0.24 | 0.12 | 0.17 | 0.21 |
| predictive(w=0.25,h=5)@i2_cap | 0.23 | 0.12 | 0.18 | 0.22 |
| predictive(w=0.25,h=5)@i2_cap_025 | 0.23 | 0.12 | 0.18 | 0.22 |
| predictive(w=0.25,h=5)@i2_waiting_only | 0.24 | 0.14 | 0.19 | 0.23 |
| predictive(w=0.25,h=5)@i3_guard | 0.23 | 0.13 | 0.17 | 0.21 |
| predictive(w=0.25,h=5)@i3_guard_15 | 0.23 | 0.13 | 0.17 | 0.21 |
| predictive(w=0.5,h=5)@baseline | 0.27 | 0.16 | 0.16 | 0.20 |
| predictive(w=0.5,h=5)@i1_surge | 0.23 | 0.13 | 0.18 | 0.22 |
| predictive(w=0.5,h=5)@i1_surge_900 | 0.24 | 0.13 | 0.17 | 0.21 |
| predictive(w=0.5,h=5)@i2_cap | 0.23 | 0.12 | 0.18 | 0.22 |
| predictive(w=0.5,h=5)@i2_cap_025 | 0.23 | 0.12 | 0.18 | 0.22 |
| predictive(w=0.5,h=5)@i2_waiting_only | 0.24 | 0.14 | 0.19 | 0.23 |
| predictive(w=0.5,h=5)@i3_guard | 0.27 | 0.16 | 0.16 | 0.20 |
| predictive(w=0.5,h=5)@i3_guard_15 | 0.27 | 0.15 | 0.17 | 0.20 |
| predictive(w=1,h=5)@baseline | 0.39 | 0.22 | 0.17 | 0.22 |
| predictive(w=1,h=5)@i1_surge | 0.24 | 0.13 | 0.19 | 0.22 |
| predictive(w=1,h=5)@i1_surge_900 | 0.24 | 0.13 | 0.18 | 0.20 |
| predictive(w=1,h=5)@i2_cap | 0.23 | 0.12 | 0.18 | 0.22 |
| predictive(w=1,h=5)@i2_cap_025 | 0.23 | 0.12 | 0.18 | 0.22 |
| predictive(w=1,h=5)@i2_waiting_only | 0.24 | 0.14 | 0.19 | 0.23 |
| predictive(w=1,h=5)@i3_guard | 0.39 | 0.22 | 0.17 | 0.22 |
| predictive(w=1,h=5)@i3_guard_15 | 0.39 | 0.21 | 0.17 | 0.21 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 1/1 | -0.04 | -1.0% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 1/1 | -0.01 | -1.2% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +0.11 | +2.8% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.10 | +3.0% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 1/1 | -0.14 | -3.4% |
| predictive(w=0.25,h=5)@baseline | incident_avg_waiting_time | 0/1 | +0.33 | +7.7% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 1/1 | -0.04 | -1.2% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 1/1 | -0.01 | -1.4% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.02 | +0.4% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.09 | +2.6% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -0.22 | -5.6% |
| predictive(w=0.25,h=5)@i1_surge | incident_avg_waiting_time | 0/1 | +0.10 | +2.3% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_waiting_time | 1/1 | -0.01 | -0.3% |
| predictive(w=0.25,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.00 | -0.6% |
| predictive(w=0.25,h=5)@i1_surge_900 | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.25,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.05 | +1.4% |
| predictive(w=0.25,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 1/1 | -0.12 | -3.5% |
| predictive(w=0.25,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 1/1 | -0.15 | -3.7% |
| predictive(w=0.25,h=5)@i1_surge_900 | incident_avg_waiting_time | 0/1 | +0.17 | +3.9% |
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
| predictive(w=0.25,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.25 | +6.5% |
| predictive(w=0.25,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.05 | +6.2% |
| predictive(w=0.25,h=5)@i2_waiting_only | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.25,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.47 | +11.8% |
| predictive(w=0.25,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.63 | +18.9% |
| predictive(w=0.25,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +0.10 | +2.6% |
| predictive(w=0.25,h=5)@i2_waiting_only | incident_avg_waiting_time | 0/1 | +0.19 | +4.6% |
| predictive(w=0.25,h=5)@i3_guard | avg_waiting_time | 1/1 | -0.04 | -1.0% |
| predictive(w=0.25,h=5)@i3_guard | avg_queue_length | 1/1 | -0.01 | -1.2% |
| predictive(w=0.25,h=5)@i3_guard | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.25,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +0.11 | +2.8% |
| predictive(w=0.25,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.10 | +3.0% |
| predictive(w=0.25,h=5)@i3_guard | pm_peak_avg_waiting_time | 1/1 | -0.14 | -3.4% |
| predictive(w=0.25,h=5)@i3_guard | incident_avg_waiting_time | 0/1 | +0.33 | +7.7% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_waiting_time | 1/1 | -0.04 | -1.0% |
| predictive(w=0.25,h=5)@i3_guard_15 | avg_queue_length | 1/1 | -0.01 | -1.2% |
| predictive(w=0.25,h=5)@i3_guard_15 | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.25,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +0.11 | +2.8% |
| predictive(w=0.25,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.10 | +3.0% |
| predictive(w=0.25,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 1/1 | -0.14 | -3.4% |
| predictive(w=0.25,h=5)@i3_guard_15 | incident_avg_waiting_time | 0/1 | +0.33 | +7.7% |
| predictive(w=0.5,h=5)@baseline | avg_waiting_time | 0/1 | +0.20 | +5.1% |
| predictive(w=0.5,h=5)@baseline | avg_queue_length | 0/1 | +0.04 | +4.8% |
| predictive(w=0.5,h=5)@baseline | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.5,h=5)@baseline | worst_direction_avg_wait | 0/1 | +0.89 | +22.5% |
| predictive(w=0.5,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.07 | +2.2% |
| predictive(w=0.5,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.27 | +6.7% |
| predictive(w=0.5,h=5)@baseline | incident_avg_waiting_time | 0/1 | +0.83 | +19.6% |
| predictive(w=0.5,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.05 | +1.4% |
| predictive(w=0.5,h=5)@i1_surge | avg_queue_length | 0/1 | +0.01 | +1.1% |
| predictive(w=0.5,h=5)@i1_surge | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.5,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.12 | +3.0% |
| predictive(w=0.5,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.22 | +6.5% |
| predictive(w=0.5,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -0.09 | -2.2% |
| predictive(w=0.5,h=5)@i1_surge | incident_avg_waiting_time | 1/1 | -0.00 | -0.1% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_waiting_time | 1/1 | -0.03 | -0.7% |
| predictive(w=0.5,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.01 | -0.9% |
| predictive(w=0.5,h=5)@i1_surge_900 | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.05 | +1.2% |
| predictive(w=0.5,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.14 | +4.3% |
| predictive(w=0.5,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 1/1 | -0.11 | -2.8% |
| predictive(w=0.5,h=5)@i1_surge_900 | incident_avg_waiting_time | 0/1 | +0.16 | +3.8% |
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
| predictive(w=0.5,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.23 | +6.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.04 | +5.7% |
| predictive(w=0.5,h=5)@i2_waiting_only | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.5,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.40 | +10.1% |
| predictive(w=0.5,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.63 | +18.9% |
| predictive(w=0.5,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +0.09 | +2.3% |
| predictive(w=0.5,h=5)@i2_waiting_only | incident_avg_waiting_time | 1/1 | -0.00 | -0.0% |
| predictive(w=0.5,h=5)@i3_guard | avg_waiting_time | 0/1 | +0.20 | +5.1% |
| predictive(w=0.5,h=5)@i3_guard | avg_queue_length | 0/1 | +0.04 | +4.8% |
| predictive(w=0.5,h=5)@i3_guard | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.5,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +0.89 | +22.5% |
| predictive(w=0.5,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.07 | +2.2% |
| predictive(w=0.5,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +0.27 | +6.7% |
| predictive(w=0.5,h=5)@i3_guard | incident_avg_waiting_time | 0/1 | +0.83 | +19.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +0.21 | +5.3% |
| predictive(w=0.5,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.04 | +5.2% |
| predictive(w=0.5,h=5)@i3_guard_15 | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.5,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +0.76 | +19.1% |
| predictive(w=0.5,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.18 | +5.3% |
| predictive(w=0.5,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +0.23 | +5.6% |
| predictive(w=0.5,h=5)@i3_guard_15 | incident_avg_waiting_time | 0/1 | +0.80 | +18.9% |
| predictive(w=1,h=5)@baseline | avg_waiting_time | 0/1 | +1.27 | +32.5% |
| predictive(w=1,h=5)@baseline | avg_queue_length | 0/1 | +0.25 | +32.7% |
| predictive(w=1,h=5)@baseline | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=1,h=5)@baseline | worst_direction_avg_wait | 0/1 | +2.71 | +68.4% |
| predictive(w=1,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.74 | +21.9% |
| predictive(w=1,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +1.54 | +38.4% |
| predictive(w=1,h=5)@baseline | incident_avg_waiting_time | 0/1 | +2.85 | +67.1% |
| predictive(w=1,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.14 | +3.6% |
| predictive(w=1,h=5)@i1_surge | avg_queue_length | 0/1 | +0.03 | +3.4% |
| predictive(w=1,h=5)@i1_surge | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=1,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.24 | +6.0% |
| predictive(w=1,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.37 | +11.0% |
| predictive(w=1,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.05 | +1.3% |
| predictive(w=1,h=5)@i1_surge | incident_avg_waiting_time | 0/1 | +0.31 | +7.3% |
| predictive(w=1,h=5)@i1_surge_900 | avg_waiting_time | 0/1 | +0.00 | +0.1% |
| predictive(w=1,h=5)@i1_surge_900 | avg_queue_length | 1/1 | -0.00 | -0.4% |
| predictive(w=1,h=5)@i1_surge_900 | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=1,h=5)@i1_surge_900 | worst_direction_avg_wait | 0/1 | +0.08 | +1.9% |
| predictive(w=1,h=5)@i1_surge_900 | am_peak_avg_waiting_time | 0/1 | +0.27 | +7.9% |
| predictive(w=1,h=5)@i1_surge_900 | pm_peak_avg_waiting_time | 1/1 | -0.22 | -5.4% |
| predictive(w=1,h=5)@i1_surge_900 | incident_avg_waiting_time | 0/1 | +0.19 | +4.6% |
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
| predictive(w=1,h=5)@i2_waiting_only | avg_waiting_time | 0/1 | +0.23 | +6.0% |
| predictive(w=1,h=5)@i2_waiting_only | avg_queue_length | 0/1 | +0.04 | +5.7% |
| predictive(w=1,h=5)@i2_waiting_only | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=1,h=5)@i2_waiting_only | worst_direction_avg_wait | 0/1 | +0.40 | +10.1% |
| predictive(w=1,h=5)@i2_waiting_only | am_peak_avg_waiting_time | 0/1 | +0.63 | +18.9% |
| predictive(w=1,h=5)@i2_waiting_only | pm_peak_avg_waiting_time | 0/1 | +0.09 | +2.3% |
| predictive(w=1,h=5)@i2_waiting_only | incident_avg_waiting_time | 1/1 | -0.00 | -0.0% |
| predictive(w=1,h=5)@i3_guard | avg_waiting_time | 0/1 | +1.27 | +32.5% |
| predictive(w=1,h=5)@i3_guard | avg_queue_length | 0/1 | +0.25 | +32.8% |
| predictive(w=1,h=5)@i3_guard | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=1,h=5)@i3_guard | worst_direction_avg_wait | 0/1 | +2.73 | +69.1% |
| predictive(w=1,h=5)@i3_guard | am_peak_avg_waiting_time | 0/1 | +0.74 | +21.9% |
| predictive(w=1,h=5)@i3_guard | pm_peak_avg_waiting_time | 0/1 | +1.58 | +39.4% |
| predictive(w=1,h=5)@i3_guard | incident_avg_waiting_time | 0/1 | +2.77 | +65.1% |
| predictive(w=1,h=5)@i3_guard_15 | avg_waiting_time | 0/1 | +1.18 | +30.1% |
| predictive(w=1,h=5)@i3_guard_15 | avg_queue_length | 0/1 | +0.23 | +30.6% |
| predictive(w=1,h=5)@i3_guard_15 | max_queue_length | 0/1 | +2.00 | +33.3% |
| predictive(w=1,h=5)@i3_guard_15 | worst_direction_avg_wait | 0/1 | +2.57 | +64.9% |
| predictive(w=1,h=5)@i3_guard_15 | am_peak_avg_waiting_time | 0/1 | +0.72 | +21.5% |
| predictive(w=1,h=5)@i3_guard_15 | pm_peak_avg_waiting_time | 0/1 | +1.41 | +35.2% |
| predictive(w=1,h=5)@i3_guard_15 | incident_avg_waiting_time | 0/1 | +2.25 | +52.9% |

### Day type sunday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=0.25,h=5)@baseline | 3.87 | 0.74 | 7.00 | 55.13 |
| predictive(w=0.25,h=5)@i1_surge | 3.86 | 0.74 | 6.00 | 55.14 |
| predictive(w=0.25,h=5)@i1_surge_900 | 3.89 | 0.75 | 7.00 | 55.11 |
| predictive(w=0.25,h=5)@i2_cap | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=0.25,h=5)@i2_cap_025 | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=0.25,h=5)@i2_waiting_only | 4.16 | 0.80 | 7.00 | 55.57 |
| predictive(w=0.25,h=5)@i3_guard | 3.87 | 0.74 | 7.00 | 55.13 |
| predictive(w=0.25,h=5)@i3_guard_15 | 3.87 | 0.74 | 7.00 | 55.13 |
| predictive(w=0.5,h=5)@baseline | 4.11 | 0.79 | 7.00 | 55.30 |
| predictive(w=0.5,h=5)@i1_surge | 3.96 | 0.76 | 7.00 | 55.26 |
| predictive(w=0.5,h=5)@i1_surge_900 | 3.88 | 0.74 | 6.00 | 55.15 |
| predictive(w=0.5,h=5)@i2_cap | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=0.5,h=5)@i2_cap_025 | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=0.5,h=5)@i2_waiting_only | 4.14 | 0.79 | 6.00 | 55.55 |
| predictive(w=0.5,h=5)@i3_guard | 4.11 | 0.79 | 7.00 | 55.30 |
| predictive(w=0.5,h=5)@i3_guard_15 | 4.12 | 0.79 | 7.00 | 55.32 |
| predictive(w=1,h=5)@baseline | 5.18 | 1.00 | 7.00 | 56.36 |
| predictive(w=1,h=5)@i1_surge | 4.05 | 0.78 | 7.00 | 55.33 |
| predictive(w=1,h=5)@i1_surge_900 | 3.91 | 0.75 | 7.00 | 55.19 |
| predictive(w=1,h=5)@i2_cap | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=1,h=5)@i2_cap_025 | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=1,h=5)@i2_waiting_only | 4.14 | 0.79 | 6.00 | 55.55 |
| predictive(w=1,h=5)@i3_guard | 5.18 | 1.00 | 7.00 | 56.39 |
| predictive(w=1,h=5)@i3_guard_15 | 5.08 | 0.98 | 8.00 | 56.32 |

