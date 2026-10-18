# Day evaluation: val days 2026-03-29..2026-03-29

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) lstm_grid_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 7.76 | 2.10 | 6.00 | 88.23 | 1.08 | 1001.81 | 187.16 | 1.00 | 8.23 |
| predictive(w=0.25,h=5)@baseline | 8.00 | 2.16 | 6.00 | 88.54 | 1.11 | 1001.75 | 187.79 | 0.99 | 9.58 |
| predictive(w=0.25,h=5)@i1_surge | 7.81 | 2.11 | 7.00 | 88.40 | 1.10 | 1001.69 | 187.72 | 1.00 | 8.49 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 6.21 | 0.98 | 5.00 | 85.80 |
| predictive(w=0.25,h=5)@baseline | 6.73 | 1.05 | 5.00 | 86.83 |
| predictive(w=0.25,h=5)@i1_surge | 6.81 | 1.08 | 4.00 | 86.86 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.28 | 2.74 | 6.00 | 89.32 |
| predictive(w=0.25,h=5)@baseline | 8.16 | 2.71 | 5.00 | 89.04 |
| predictive(w=0.25,h=5)@i1_surge | 8.03 | 2.65 | 7.00 | 89.15 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| adaptive | 0.66 | 0.56 | 0.45 | 0.42 |
| predictive(w=0.25,h=5)@baseline | 0.67 | 0.58 | 0.49 | 0.42 |
| predictive(w=0.25,h=5)@i1_surge | 0.66 | 0.55 | 0.48 | 0.42 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 0/1 | +0.24 | +3.1% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 0/1 | +0.06 | +3.1% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +1.35 | +16.4% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.52 | +8.3% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 1/1 | -0.12 | -1.4% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.05 | +0.6% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.01 | +0.5% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 0/1 | +1.00 | +16.7% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.25 | +3.1% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.60 | +9.7% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -0.25 | -3.0% |

### Day type sunday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.76 | 2.10 | 6.00 | 88.23 |
| predictive(w=0.25,h=5)@baseline | 8.00 | 2.16 | 6.00 | 88.54 |
| predictive(w=0.25,h=5)@i1_surge | 7.81 | 2.11 | 7.00 | 88.40 |

