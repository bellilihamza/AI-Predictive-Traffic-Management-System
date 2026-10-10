# Day evaluation: test days 2026-03-30..2026-04-05

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) random_forest_grid_v2. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 7 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| marl | 10.52 | 5.40 | 17.57 | 92.64 | 1.33 | 1896.70 | 196.31 | 0.99 | 11.79 |

### am_peak (07:00-09:30) (mean over 7 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| marl | 11.79 | 7.07 | 16.29 | 94.78 |

### pm_peak (16:00-19:00) (mean over 7 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| marl | 11.57 | 8.09 | 11.86 | 94.40 |

### Incident windows (surge + 15 min) (mean over 1 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| marl | 10.26 | 5.08 | 9.00 | 91.74 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 7 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| marl | 1.78 | 1.59 | 1.06 | 0.98 |

### Surge propagation: incident window / 30 min before (entry vs downstream link) (mean over 1 days)

| Controller | propagation_entry_arrivals_ratio | propagation_entry_queue_length_ratio | propagation_downstream_arrivals_ratio | propagation_downstream_queue_length_ratio |
|---|---:|---:|---:|---:|
| marl | 2.14 | 4.02 | 1.56 | 2.64 |

### Day type friday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| marl | 11.26 | 6.76 | 14.00 | 93.80 |

### Day type saturday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| marl | 9.19 | 3.55 | 8.00 | 90.41 |

### Day type sunday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| marl | 8.56 | 2.27 | 6.00 | 89.14 |

### Day type weekday (mean over 4 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| marl | 11.15 | 6.31 | 23.75 | 93.78 |

