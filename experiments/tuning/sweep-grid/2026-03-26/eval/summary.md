# Day evaluation: val days 2026-03-26..2026-03-26

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) lstm_grid_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 10.60 | 6.06 | 19.00 | 93.53 | 1.44 | 2176.06 | 198.97 | 0.99 | 12.03 |
| predictive(w=0.25,h=5)@baseline | 10.47 | 6.00 | 18.00 | 92.88 | 1.35 | 2176.12 | 197.30 | 0.98 | 13.35 |
| predictive(w=0.25,h=5)@i1_surge | 10.62 | 6.08 | 18.00 | 93.54 | 1.44 | 2176.12 | 199.03 | 0.99 | 12.09 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 12.20 | 8.63 | 19.00 | 96.73 |
| predictive(w=0.25,h=5)@baseline | 12.11 | 8.57 | 18.00 | 96.08 |
| predictive(w=0.25,h=5)@i1_surge | 12.29 | 8.71 | 18.00 | 96.80 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 12.57 | 9.84 | 16.00 | 96.95 |
| predictive(w=0.25,h=5)@baseline | 11.82 | 9.30 | 13.00 | 95.20 |
| predictive(w=0.25,h=5)@i1_surge | 12.54 | 9.82 | 15.00 | 96.86 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| adaptive | 2.08 | 1.76 | 1.17 | 1.05 |
| predictive(w=0.25,h=5)@baseline | 2.00 | 1.74 | 1.19 | 1.07 |
| predictive(w=0.25,h=5)@i1_surge | 2.07 | 1.75 | 1.19 | 1.07 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 1/1 | -0.13 | -1.2% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 1/1 | -0.06 | -1.0% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 1/1 | -1.00 | -5.3% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +1.32 | +10.9% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 1/1 | -0.09 | -0.8% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 1/1 | -0.75 | -6.0% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.03 | +0.3% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.02 | +0.3% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 1/1 | -1.00 | -5.3% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.06 | +0.5% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.09 | +0.8% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -0.03 | -0.3% |

### Day type weekday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 10.60 | 6.06 | 19.00 | 93.53 |
| predictive(w=0.25,h=5)@baseline | 10.47 | 6.00 | 18.00 | 92.88 |
| predictive(w=0.25,h=5)@i1_surge | 10.62 | 6.08 | 18.00 | 93.54 |

