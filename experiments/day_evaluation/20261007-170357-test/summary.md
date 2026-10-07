# Day evaluation: test days 2026-03-30..2026-04-05

SYNTHETIC / SIMULATED. Prediction model random_forest_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 7 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 6.44 | 2.57 | 21.29 | 59.70 | 0.81 | 1432.59 | 122.67 | 0.99 | 7.18 |
| fixed_tuned | 10.67 | 4.37 | 32.86 | 65.96 | 1.02 | 1432.62 | 132.04 | 0.91 | 15.46 |
| predictive(w=0.25,h=5) | 6.30 | 2.50 | 22.57 | 59.22 | 0.77 | 1432.62 | 121.71 | 0.98 | 7.66 |
| rl | 6.77 | 2.72 | 24.00 | 60.88 | 0.88 | 1432.62 | 124.47 | 0.95 | 9.29 |
| rl_pred | 6.62 | 2.65 | 21.57 | 60.52 | 0.86 | 1432.60 | 123.81 | 0.96 | 8.74 |

### am_peak (07:00-09:30) (mean over 7 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.28 | 3.34 | 16.14 | 61.26 |
| fixed_tuned | 15.54 | 7.52 | 27.43 | 74.11 |
| predictive(w=0.25,h=5) | 7.38 | 3.41 | 16.43 | 61.32 |
| rl | 7.69 | 3.52 | 15.00 | 62.14 |
| rl_pred | 7.47 | 3.43 | 15.29 | 61.74 |

### pm_peak (16:00-19:00) (mean over 7 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.54 | 4.73 | 17.29 | 62.85 |
| fixed_tuned | 12.97 | 7.33 | 21.29 | 70.03 |
| predictive(w=0.25,h=5) | 8.23 | 4.52 | 17.57 | 62.05 |
| rl | 8.00 | 4.40 | 15.57 | 62.24 |
| rl_pred | 7.94 | 4.34 | 16.00 | 61.90 |

### Incident windows (surge + 15 min) (mean over 3 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 14.07 | 9.17 | 20.67 | 78.72 |
| fixed_tuned | 32.21 | 20.19 | 35.33 | 110.00 |
| predictive(w=0.25,h=5) | 11.81 | 7.68 | 16.67 | 70.92 |
| rl | 24.57 | 15.44 | 29.67 | 114.57 |
| rl_pred | 23.25 | 14.79 | 24.67 | 112.02 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| fixed_tuned | avg_waiting_time | 0/7 | +4.24 | +65.8% |
| fixed_tuned | avg_queue_length | 0/7 | +1.80 | +70.2% |
| fixed_tuned | max_queue_length | 0/7 | +11.57 | +54.4% |
| fixed_tuned | worst_direction_avg_wait | 0/7 | +8.28 | +115.4% |
| fixed_tuned | am_peak_avg_waiting_time | 0/7 | +8.27 | +113.6% |
| fixed_tuned | pm_peak_avg_waiting_time | 0/7 | +4.43 | +51.9% |
| fixed_tuned | incident_avg_waiting_time | 0/3 | +18.13 | +128.9% |
| predictive(w=0.25,h=5) | avg_waiting_time | 5/7 | -0.14 | -2.1% |
| predictive(w=0.25,h=5) | avg_queue_length | 6/7 | -0.06 | -2.5% |
| predictive(w=0.25,h=5) | max_queue_length | 3/7 | +1.29 | +6.0% |
| predictive(w=0.25,h=5) | worst_direction_avg_wait | 2/7 | +0.48 | +6.7% |
| predictive(w=0.25,h=5) | am_peak_avg_waiting_time | 4/7 | +0.10 | +1.4% |
| predictive(w=0.25,h=5) | pm_peak_avg_waiting_time | 5/7 | -0.31 | -3.6% |
| predictive(w=0.25,h=5) | incident_avg_waiting_time | 3/3 | -2.26 | -16.1% |
| rl | avg_waiting_time | 2/7 | +0.34 | +5.2% |
| rl | avg_queue_length | 2/7 | +0.15 | +5.8% |
| rl | max_queue_length | 2/7 | +2.71 | +12.8% |
| rl | worst_direction_avg_wait | 1/7 | +2.11 | +29.4% |
| rl | am_peak_avg_waiting_time | 2/7 | +0.41 | +5.6% |
| rl | pm_peak_avg_waiting_time | 5/7 | -0.53 | -6.3% |
| rl | incident_avg_waiting_time | 0/3 | +10.49 | +74.6% |
| rl_pred | avg_waiting_time | 2/7 | +0.18 | +2.8% |
| rl_pred | avg_queue_length | 2/7 | +0.08 | +3.2% |
| rl_pred | max_queue_length | 3/7 | +0.29 | +1.3% |
| rl_pred | worst_direction_avg_wait | 2/7 | +1.56 | +21.7% |
| rl_pred | am_peak_avg_waiting_time | 2/7 | +0.20 | +2.7% |
| rl_pred | pm_peak_avg_waiting_time | 4/7 | -0.60 | -7.1% |
| rl_pred | incident_avg_waiting_time | 1/3 | +9.18 | +65.2% |

### Day type friday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.44 | 3.68 | 36.00 | 62.60 |
| fixed_tuned | 14.91 | 6.63 | 52.00 | 74.11 |
| predictive(w=0.25,h=5) | 8.26 | 3.61 | 44.00 | 61.88 |
| rl | 7.92 | 3.45 | 27.00 | 62.20 |
| rl_pred | 7.70 | 3.34 | 28.00 | 61.57 |

### Day type saturday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 4.28 | 1.17 | 6.00 | 55.81 |
| fixed_tuned | 6.08 | 1.67 | 8.00 | 57.63 |
| predictive(w=0.25,h=5) | 4.17 | 1.13 | 7.00 | 55.64 |
| rl | 4.30 | 1.18 | 6.00 | 55.84 |
| rl_pred | 4.32 | 1.18 | 9.00 | 55.85 |

### Day type sunday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 3.88 | 0.73 | 6.00 | 55.02 |
| fixed_tuned | 5.92 | 1.12 | 7.00 | 57.22 |
| predictive(w=0.25,h=5) | 3.80 | 0.71 | 5.00 | 54.95 |
| rl | 4.14 | 0.78 | 7.00 | 55.40 |
| rl_pred | 3.95 | 0.74 | 5.00 | 55.13 |

### Day type weekday (mean over 4 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.12 | 3.10 | 25.25 | 61.11 |
| fixed_tuned | 11.95 | 5.29 | 40.75 | 68.19 |
| predictive(w=0.25,h=5) | 6.97 | 3.02 | 25.50 | 60.52 |
| rl | 7.77 | 3.41 | 32.00 | 63.19 |
| rl_pred | 7.59 | 3.32 | 27.25 | 62.78 |

