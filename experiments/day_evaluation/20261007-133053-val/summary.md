# Day evaluation: val days 2026-03-23..2026-03-29

SYNTHETIC / SIMULATED. Prediction model random_forest_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 7 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 7.64 | 3.26 | 25.43 | 61.48 | 0.87 | 1451.26 | 125.44 | 0.97 | 9.10 |
| predictive(w=0,h=15) | 7.64 | 3.26 | 25.43 | 61.48 | 0.87 | 1451.26 | 125.44 | 0.97 | 9.10 |
| predictive(w=0,h=5) | 7.64 | 3.26 | 25.43 | 61.48 | 0.87 | 1451.26 | 125.44 | 0.97 | 9.10 |
| predictive(w=0.25,h=15) | 7.49 | 3.17 | 23.86 | 61.08 | 0.84 | 1451.24 | 124.71 | 0.97 | 9.51 |
| predictive(w=0.25,h=5) | 7.36 | 3.11 | 25.29 | 60.90 | 0.84 | 1451.24 | 124.41 | 0.97 | 9.36 |
| predictive(w=0.5,h=15) | 8.08 | 3.44 | 26.86 | 61.69 | 0.84 | 1451.24 | 125.39 | 0.92 | 11.90 |
| predictive(w=0.5,h=5) | 7.93 | 3.37 | 27.00 | 61.45 | 0.83 | 1451.24 | 125.01 | 0.93 | 11.53 |
| predictive(w=1,h=15) | 10.28 | 4.38 | 31.71 | 64.13 | 0.87 | 1451.25 | 128.97 | 0.80 | 18.28 |
| predictive(w=1,h=5) | 10.18 | 4.34 | 30.14 | 63.99 | 0.86 | 1451.21 | 128.73 | 0.80 | 18.04 |
| predictive(w=2,h=15) | 15.82 | 6.75 | 38.00 | 70.36 | 0.93 | 1451.20 | 138.40 | 0.69 | 32.14 |
| predictive(w=2,h=5) | 15.55 | 6.62 | 38.43 | 69.93 | 0.91 | 1451.21 | 137.68 | 0.69 | 31.45 |

### am_peak (07:00-09:30) (mean over 7 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.93 | 3.79 | 16.14 | 62.46 |
| predictive(w=0,h=15) | 7.93 | 3.79 | 16.14 | 62.46 |
| predictive(w=0,h=5) | 7.93 | 3.79 | 16.14 | 62.46 |
| predictive(w=0.25,h=15) | 8.06 | 3.87 | 16.14 | 62.74 |
| predictive(w=0.25,h=5) | 7.84 | 3.74 | 16.71 | 62.45 |
| predictive(w=0.5,h=15) | 8.28 | 3.98 | 16.71 | 62.91 |
| predictive(w=0.5,h=5) | 7.98 | 3.81 | 16.14 | 62.35 |
| predictive(w=1,h=15) | 9.98 | 4.82 | 21.86 | 64.85 |
| predictive(w=1,h=5) | 9.85 | 4.76 | 20.86 | 64.55 |
| predictive(w=2,h=15) | 14.25 | 6.89 | 26.86 | 69.33 |
| predictive(w=2,h=5) | 13.70 | 6.60 | 26.00 | 68.40 |

### pm_peak (16:00-19:00) (mean over 7 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 13.37 | 8.41 | 23.00 | 70.53 |
| predictive(w=0,h=15) | 13.37 | 8.41 | 23.00 | 70.53 |
| predictive(w=0,h=5) | 13.37 | 8.41 | 23.00 | 70.53 |
| predictive(w=0.25,h=15) | 12.75 | 7.95 | 21.57 | 69.06 |
| predictive(w=0.25,h=5) | 12.46 | 7.76 | 22.14 | 68.66 |
| predictive(w=0.5,h=15) | 14.14 | 8.86 | 24.43 | 70.66 |
| predictive(w=0.5,h=5) | 13.83 | 8.64 | 23.86 | 70.24 |
| predictive(w=1,h=15) | 17.58 | 10.92 | 28.14 | 74.66 |
| predictive(w=1,h=5) | 17.28 | 10.72 | 27.71 | 74.29 |
| predictive(w=2,h=15) | 25.63 | 15.69 | 36.86 | 84.09 |
| predictive(w=2,h=5) | 25.35 | 15.48 | 37.71 | 83.62 |

### Incident windows (surge + 15 min) (mean over 2 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 4.74 | 1.75 | 7.50 | 56.97 |
| predictive(w=0,h=15) | 4.74 | 1.75 | 7.50 | 56.97 |
| predictive(w=0,h=5) | 4.74 | 1.75 | 7.50 | 56.97 |
| predictive(w=0.25,h=15) | 4.74 | 1.72 | 8.00 | 56.74 |
| predictive(w=0.25,h=5) | 4.76 | 1.72 | 8.00 | 56.71 |
| predictive(w=0.5,h=15) | 4.91 | 1.77 | 7.00 | 56.62 |
| predictive(w=0.5,h=5) | 5.06 | 1.84 | 7.50 | 56.71 |
| predictive(w=1,h=15) | 6.39 | 2.36 | 7.00 | 57.97 |
| predictive(w=1,h=5) | 6.74 | 2.51 | 8.00 | 58.25 |
| predictive(w=2,h=15) | 9.95 | 3.74 | 8.50 | 61.76 |
| predictive(w=2,h=5) | 10.94 | 4.12 | 10.00 | 62.75 |

### Day type friday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 18.09 | 9.26 | 76.00 | 78.13 |
| predictive(w=0,h=15) | 18.09 | 9.26 | 76.00 | 78.13 |
| predictive(w=0,h=5) | 18.09 | 9.26 | 76.00 | 78.13 |
| predictive(w=0.25,h=15) | 17.29 | 8.82 | 69.00 | 76.30 |
| predictive(w=0.25,h=5) | 16.72 | 8.53 | 76.00 | 75.50 |
| predictive(w=0.5,h=15) | 18.52 | 9.48 | 76.00 | 77.49 |
| predictive(w=0.5,h=5) | 17.98 | 9.19 | 76.00 | 76.67 |
| predictive(w=1,h=15) | 21.72 | 11.15 | 76.00 | 81.08 |
| predictive(w=1,h=5) | 21.43 | 10.99 | 76.00 | 80.63 |
| predictive(w=2,h=15) | 28.84 | 14.87 | 76.00 | 89.06 |
| predictive(w=2,h=5) | 27.81 | 14.34 | 76.00 | 87.38 |

### Day type saturday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=0,h=15) | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=0,h=5) | 4.35 | 1.23 | 9.00 | 55.97 |
| predictive(w=0.25,h=15) | 4.32 | 1.22 | 8.00 | 55.90 |
| predictive(w=0.25,h=5) | 4.38 | 1.23 | 9.00 | 55.96 |
| predictive(w=0.5,h=15) | 4.61 | 1.30 | 8.00 | 56.09 |
| predictive(w=0.5,h=5) | 4.64 | 1.31 | 8.00 | 56.10 |
| predictive(w=1,h=15) | 6.10 | 1.74 | 9.00 | 57.60 |
| predictive(w=1,h=5) | 6.12 | 1.75 | 8.00 | 57.60 |
| predictive(w=2,h=15) | 9.73 | 2.81 | 12.00 | 61.39 |
| predictive(w=2,h=5) | 9.86 | 2.85 | 12.00 | 61.50 |

### Day type sunday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=0,h=15) | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=0,h=5) | 3.91 | 0.75 | 6.00 | 55.13 |
| predictive(w=0.25,h=15) | 3.91 | 0.75 | 8.00 | 55.19 |
| predictive(w=0.25,h=5) | 3.90 | 0.75 | 7.00 | 55.19 |
| predictive(w=0.5,h=15) | 4.09 | 0.78 | 7.00 | 55.29 |
| predictive(w=0.5,h=5) | 4.08 | 0.78 | 8.00 | 55.27 |
| predictive(w=1,h=15) | 5.10 | 0.98 | 7.00 | 56.31 |
| predictive(w=1,h=5) | 5.14 | 0.99 | 8.00 | 56.34 |
| predictive(w=2,h=15) | 7.73 | 1.50 | 8.00 | 58.98 |
| predictive(w=2,h=5) | 7.76 | 1.51 | 8.00 | 59.00 |

### Day type weekday (mean over 4 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 6.79 | 2.90 | 21.75 | 60.28 |
| predictive(w=0,h=15) | 6.79 | 2.90 | 21.75 | 60.28 |
| predictive(w=0,h=5) | 6.79 | 2.90 | 21.75 | 60.28 |
| predictive(w=0.25,h=15) | 6.72 | 2.86 | 20.50 | 60.04 |
| predictive(w=0.25,h=5) | 6.62 | 2.81 | 21.25 | 59.92 |
| predictive(w=0.5,h=15) | 7.34 | 3.13 | 24.25 | 60.74 |
| predictive(w=0.5,h=5) | 7.20 | 3.07 | 24.25 | 60.53 |
| predictive(w=1,h=15) | 9.76 | 4.20 | 32.50 | 63.49 |
| predictive(w=1,h=5) | 9.65 | 4.16 | 29.75 | 63.33 |
| predictive(w=2,h=15) | 16.10 | 7.01 | 42.50 | 70.78 |
| predictive(w=2,h=5) | 15.86 | 6.91 | 43.25 | 70.42 |

