# Day evaluation: test days 2026-03-30..2026-04-05

SYNTHETIC / SIMULATED. Prediction model random_forest_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 7 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 6.44 | 2.57 | 21.29 | 59.70 | 0.81 | 1432.59 | 122.67 | 0.99 | 7.18 |
| fixed | 19.63 | 8.23 | 40.57 | 76.21 | 1.16 | 1432.60 | 147.71 | 0.90 | 25.90 |
| fixed_tuned | 10.67 | 4.37 | 32.86 | 65.96 | 1.02 | 1432.62 | 132.04 | 0.91 | 15.46 |
| predictive(w=0.25,h=5) | 6.30 | 2.50 | 22.57 | 59.22 | 0.77 | 1432.62 | 121.71 | 0.98 | 7.66 |

### am_peak (07:00-09:30) (mean over 7 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.28 | 3.34 | 16.14 | 61.26 |
| fixed | 13.94 | 6.17 | 23.14 | 67.63 |
| fixed_tuned | 15.54 | 7.52 | 27.43 | 74.11 |
| predictive(w=0.25,h=5) | 7.38 | 3.41 | 16.43 | 61.32 |

### pm_peak (16:00-19:00) (mean over 7 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.54 | 4.73 | 17.29 | 62.85 |
| fixed | 39.18 | 23.42 | 40.00 | 104.75 |
| fixed_tuned | 12.97 | 7.33 | 21.29 | 70.03 |
| predictive(w=0.25,h=5) | 8.23 | 4.52 | 17.57 | 62.05 |

### Incident windows (surge + 15 min) (mean over 3 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 14.07 | 9.17 | 20.67 | 78.72 |
| fixed | 35.40 | 22.97 | 43.67 | 103.67 |
| fixed_tuned | 32.21 | 20.19 | 35.33 | 110.00 |
| predictive(w=0.25,h=5) | 11.81 | 7.68 | 16.67 | 70.92 |

### Day type friday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.44 | 3.68 | 36.00 | 62.60 |
| fixed | 39.45 | 17.92 | 59.00 | 106.05 |
| fixed_tuned | 14.91 | 6.63 | 52.00 | 74.11 |
| predictive(w=0.25,h=5) | 8.26 | 3.61 | 44.00 | 61.88 |

### Day type saturday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 4.28 | 1.17 | 6.00 | 55.81 |
| fixed | 9.77 | 2.72 | 11.00 | 61.49 |
| fixed_tuned | 6.08 | 1.67 | 8.00 | 57.63 |
| predictive(w=0.25,h=5) | 4.17 | 1.13 | 7.00 | 55.64 |

### Day type sunday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 3.88 | 0.73 | 6.00 | 55.02 |
| fixed | 9.29 | 1.77 | 9.00 | 60.58 |
| fixed_tuned | 5.92 | 1.12 | 7.00 | 57.22 |
| predictive(w=0.25,h=5) | 3.80 | 0.71 | 5.00 | 54.95 |

### Day type weekday (mean over 4 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.12 | 3.10 | 25.25 | 61.11 |
| fixed | 19.72 | 8.80 | 51.25 | 76.34 |
| fixed_tuned | 11.95 | 5.29 | 40.75 | 68.19 |
| predictive(w=0.25,h=5) | 6.97 | 3.02 | 25.50 | 60.52 |

