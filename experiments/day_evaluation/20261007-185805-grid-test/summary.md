# Day evaluation: test days 2026-03-30..2026-04-05

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) random_forest_grid_v1, random_forest_grid_local_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 7 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 10.13 | 5.24 | 15.43 | 92.59 | 1.37 | 1896.75 | 196.59 | 0.99 | 11.15 |
| fixed_coordinated | 13.89 | 7.17 | 26.00 | 96.74 | 1.44 | 1896.56 | 202.52 | 0.96 | 17.88 |
| fixed_tuned | 14.35 | 7.42 | 22.43 | 97.15 | 1.42 | 1896.62 | 203.87 | 0.96 | 18.98 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 10.17 | 5.24 | 14.71 | 92.23 | 1.31 | 1896.68 | 195.42 | 0.98 | 12.70 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 10.16 | 5.23 | 15.00 | 92.21 | 1.31 | 1896.68 | 195.44 | 0.98 | 12.63 |

### am_peak (07:00-09:30) (mean over 7 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.46 | 7.05 | 14.29 | 95.01 |
| fixed_coordinated | 17.36 | 10.60 | 24.86 | 102.89 |
| fixed_tuned | 17.69 | 10.60 | 21.29 | 102.47 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 11.12 | 6.78 | 13.86 | 94.06 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 11.07 | 6.74 | 13.57 | 94.00 |

### pm_peak (16:00-19:00) (mean over 7 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.50 | 8.13 | 12.29 | 94.95 |
| fixed_coordinated | 14.42 | 10.04 | 14.43 | 97.51 |
| fixed_tuned | 14.79 | 10.34 | 14.14 | 98.09 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 11.29 | 7.92 | 11.57 | 94.05 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 11.21 | 7.88 | 11.43 | 93.95 |

### Incident windows (surge + 15 min) (mean over 1 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 9.04 | 4.41 | 9.00 | 90.56 |
| fixed_coordinated | 12.69 | 6.19 | 13.00 | 94.23 |
| fixed_tuned | 13.02 | 6.39 | 14.00 | 94.45 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 9.60 | 4.72 | 10.00 | 90.89 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 9.35 | 4.55 | 9.00 | 90.93 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 7 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| adaptive | 1.81 | 1.54 | 0.99 | 0.90 |
| fixed_coordinated | 2.58 | 1.82 | 1.47 | 1.29 |
| fixed_tuned | 2.53 | 1.93 | 1.71 | 1.25 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 1.77 | 1.53 | 1.01 | 0.92 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 1.76 | 1.55 | 1.02 | 0.91 |

### Surge propagation: incident window / 30 min before (entry vs downstream link) (mean over 1 days)

| Controller | propagation_entry_arrivals_ratio | propagation_entry_queue_length_ratio | propagation_downstream_arrivals_ratio | propagation_downstream_queue_length_ratio |
|---|---:|---:|---:|---:|
| adaptive | 2.14 | 3.17 | 1.52 | 1.38 |
| fixed_coordinated | 2.14 | 3.53 | 1.57 | 0.59 |
| fixed_tuned | 2.14 | 3.63 | 1.62 | 2.72 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 2.14 | 2.77 | 1.56 | 1.26 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 2.14 | 2.90 | 1.55 | 1.86 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| fixed_coordinated | avg_waiting_time | 0/7 | +3.76 | +37.2% |
| fixed_coordinated | avg_queue_length | 0/7 | +1.93 | +36.9% |
| fixed_coordinated | max_queue_length | 0/7 | +10.57 | +68.5% |
| fixed_coordinated | worst_direction_avg_wait | 0/7 | +6.73 | +60.3% |
| fixed_coordinated | am_peak_avg_waiting_time | 0/7 | +5.90 | +51.4% |
| fixed_coordinated | pm_peak_avg_waiting_time | 0/7 | +2.92 | +25.4% |
| fixed_coordinated | incident_avg_waiting_time | 0/1 | +3.65 | +40.4% |
| fixed_tuned | avg_waiting_time | 0/7 | +4.23 | +41.8% |
| fixed_tuned | avg_queue_length | 0/7 | +2.18 | +41.7% |
| fixed_tuned | max_queue_length | 0/7 | +7.00 | +45.4% |
| fixed_tuned | worst_direction_avg_wait | 0/7 | +7.82 | +70.1% |
| fixed_tuned | am_peak_avg_waiting_time | 0/7 | +6.22 | +54.3% |
| fixed_tuned | pm_peak_avg_waiting_time | 0/7 | +3.28 | +28.5% |
| fixed_tuned | incident_avg_waiting_time | 0/1 | +3.99 | +44.1% |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | avg_waiting_time | 3/7 | +0.05 | +0.4% |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | avg_queue_length | 3/7 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | max_queue_length | 3/7 | -0.71 | -4.6% |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | worst_direction_avg_wait | 0/7 | +1.54 | +13.8% |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | am_peak_avg_waiting_time | 5/7 | -0.35 | -3.0% |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | pm_peak_avg_waiting_time | 4/7 | -0.21 | -1.9% |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | incident_avg_waiting_time | 0/1 | +0.56 | +6.2% |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | avg_waiting_time | 4/7 | +0.03 | +0.3% |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | avg_queue_length | 4/7 | -0.01 | -0.1% |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | max_queue_length | 3/7 | -0.43 | -2.8% |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | worst_direction_avg_wait | 0/7 | +1.48 | +13.2% |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | am_peak_avg_waiting_time | 5/7 | -0.39 | -3.4% |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | pm_peak_avg_waiting_time | 5/7 | -0.29 | -2.5% |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | incident_avg_waiting_time | 0/1 | +0.32 | +3.5% |

### Day type friday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.26 | 6.77 | 16.00 | 94.47 |
| fixed_coordinated | 14.55 | 8.81 | 24.00 | 97.92 |
| fixed_tuned | 15.21 | 9.26 | 23.00 | 98.65 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 11.00 | 6.61 | 15.00 | 93.43 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 10.96 | 6.58 | 14.00 | 93.37 |

### Day type saturday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.37 | 3.22 | 8.00 | 89.50 |
| fixed_coordinated | 11.98 | 4.65 | 9.00 | 93.39 |
| fixed_tuned | 13.03 | 5.08 | 9.00 | 94.77 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 8.70 | 3.36 | 9.00 | 89.71 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 8.68 | 3.35 | 8.00 | 89.72 |

### Day type sunday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.70 | 2.04 | 6.00 | 88.06 |
| fixed_coordinated | 11.75 | 3.13 | 8.00 | 92.64 |
| fixed_tuned | 12.23 | 3.26 | 8.00 | 93.22 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 8.05 | 2.14 | 6.00 | 88.49 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 8.02 | 2.13 | 7.00 | 88.45 |

### Day type weekday (mean over 4 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 10.89 | 6.16 | 19.50 | 94.03 |
| fixed_coordinated | 14.74 | 8.40 | 35.25 | 98.31 |
| fixed_tuned | 15.00 | 8.59 | 29.25 | 98.35 |
| predictive(w=0.25,h=5)[random_forest_grid_local_v1] | 10.86 | 6.14 | 18.25 | 93.49 |
| predictive(w=0.25,h=5)[random_forest_grid_v1] | 10.86 | 6.14 | 19.00 | 93.49 |

