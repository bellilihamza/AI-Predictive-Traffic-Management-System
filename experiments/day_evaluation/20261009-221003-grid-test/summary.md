# Day evaluation: test days 2026-03-30..2026-04-05

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) random_forest_grid_v2, lstm_grid_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 7 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 10.17 | 5.26 | 15.57 | 92.66 | 1.37 | 1896.73 | 196.67 | 0.99 | 11.33 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 10.14 | 5.23 | 15.57 | 92.20 | 1.32 | 1896.71 | 195.39 | 0.98 | 12.60 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 10.21 | 5.26 | 14.71 | 92.29 | 1.32 | 1896.70 | 195.52 | 0.98 | 12.67 |

### am_peak (07:00-09:30) (mean over 7 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.57 | 7.14 | 14.43 | 95.26 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 11.32 | 6.88 | 14.29 | 94.35 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 11.14 | 6.78 | 12.86 | 94.11 |

### pm_peak (16:00-19:00) (mean over 7 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.58 | 8.21 | 12.14 | 95.05 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 11.16 | 7.84 | 11.57 | 93.91 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 11.41 | 8.01 | 11.71 | 94.19 |

### Incident windows (surge + 15 min) (mean over 1 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 9.04 | 4.41 | 9.00 | 90.56 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 9.42 | 4.65 | 7.00 | 90.63 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 9.27 | 4.57 | 8.00 | 90.72 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 7 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| adaptive | 1.82 | 1.54 | 1.00 | 0.91 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 1.75 | 1.55 | 1.02 | 0.91 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 1.79 | 1.54 | 1.01 | 0.92 |

### Surge propagation: incident window / 30 min before (entry vs downstream link) (mean over 1 days)

| Controller | propagation_entry_arrivals_ratio | propagation_entry_queue_length_ratio | propagation_downstream_arrivals_ratio | propagation_downstream_queue_length_ratio |
|---|---:|---:|---:|---:|
| adaptive | 2.14 | 3.17 | 1.52 | 1.38 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 2.14 | 2.49 | 1.51 | 1.70 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 2.14 | 2.45 | 1.55 | 1.55 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)[lstm_grid_v1] | avg_waiting_time | 3/7 | -0.03 | -0.3% |
| predictive(w=0.25,h=5)[lstm_grid_v1] | avg_queue_length | 3/7 | -0.04 | -0.7% |
| predictive(w=0.25,h=5)[lstm_grid_v1] | max_queue_length | 3/7 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)[lstm_grid_v1] | worst_direction_avg_wait | 0/7 | +1.27 | +11.2% |
| predictive(w=0.25,h=5)[lstm_grid_v1] | am_peak_avg_waiting_time | 5/7 | -0.25 | -2.2% |
| predictive(w=0.25,h=5)[lstm_grid_v1] | pm_peak_avg_waiting_time | 5/7 | -0.42 | -3.7% |
| predictive(w=0.25,h=5)[lstm_grid_v1] | incident_avg_waiting_time | 0/1 | +0.38 | +4.2% |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | avg_waiting_time | 2/7 | +0.04 | +0.4% |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | avg_queue_length | 2/7 | -0.00 | -0.0% |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | max_queue_length | 5/7 | -0.86 | -5.5% |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | worst_direction_avg_wait | 0/7 | +1.34 | +11.8% |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | am_peak_avg_waiting_time | 4/7 | -0.43 | -3.7% |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | pm_peak_avg_waiting_time | 4/7 | -0.18 | -1.5% |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | incident_avg_waiting_time | 0/1 | +0.23 | +2.6% |

### Day type friday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.41 | 6.86 | 17.00 | 94.71 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 10.92 | 6.56 | 15.00 | 93.34 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 11.04 | 6.63 | 15.00 | 93.53 |

### Day type saturday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.38 | 3.23 | 7.00 | 89.49 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 8.67 | 3.35 | 8.00 | 89.74 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 8.64 | 3.34 | 8.00 | 89.62 |

### Day type sunday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.70 | 2.04 | 6.00 | 88.06 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 7.89 | 2.09 | 6.00 | 88.28 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 8.08 | 2.14 | 8.00 | 88.52 |

### Day type weekday (mean over 4 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 10.92 | 6.18 | 19.75 | 94.10 |
| predictive(w=0.25,h=5)[lstm_grid_v1] | 10.87 | 6.15 | 20.00 | 93.52 |
| predictive(w=0.25,h=5)[random_forest_grid_v2] | 10.93 | 6.18 | 18.00 | 93.58 |

