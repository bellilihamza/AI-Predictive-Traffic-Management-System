# Day evaluation: val days 2026-03-28..2026-03-28

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) lstm_grid_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 8.53 | 3.28 | 7.00 | 89.67 | 1.21 | 1440.81 | 190.98 | 1.00 | 9.05 |
| predictive(w=0.25,h=5)@baseline | 8.72 | 3.36 | 7.00 | 89.75 | 1.19 | 1440.88 | 190.78 | 0.99 | 10.26 |
| predictive(w=0.25,h=5)@i1_surge | 8.54 | 3.28 | 8.00 | 89.72 | 1.22 | 1440.94 | 191.17 | 1.00 | 9.33 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 7.60 | 1.78 | 5.00 | 87.04 |
| predictive(w=0.25,h=5)@baseline | 7.72 | 1.81 | 5.00 | 87.22 |
| predictive(w=0.25,h=5)@i1_surge | 7.74 | 1.81 | 5.00 | 87.28 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.60 | 3.80 | 7.00 | 89.86 |
| predictive(w=0.25,h=5)@baseline | 8.81 | 3.90 | 7.00 | 89.94 |
| predictive(w=0.25,h=5)@i1_surge | 8.80 | 3.88 | 7.00 | 90.16 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| adaptive | 0.99 | 0.91 | 0.72 | 0.66 |
| predictive(w=0.25,h=5)@baseline | 1.02 | 0.95 | 0.73 | 0.66 |
| predictive(w=0.25,h=5)@i1_surge | 1.01 | 0.89 | 0.71 | 0.67 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 0/1 | +0.19 | +2.2% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 0/1 | +0.08 | +2.4% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 0/1 | +0.00 | +0.0% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +1.21 | +13.4% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.12 | +1.6% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 0/1 | +0.21 | +2.4% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.01 | +0.1% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.00 | +0.1% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 0/1 | +1.00 | +14.3% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.28 | +3.1% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.14 | +1.8% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.20 | +2.3% |

### Day type saturday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.53 | 3.28 | 7.00 | 89.67 |
| predictive(w=0.25,h=5)@baseline | 8.72 | 3.36 | 7.00 | 89.75 |
| predictive(w=0.25,h=5)@i1_surge | 8.54 | 3.28 | 8.00 | 89.72 |

