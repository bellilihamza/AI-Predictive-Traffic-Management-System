# Day evaluation: val days 2026-03-27..2026-03-27

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) lstm_grid_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 11.67 | 7.21 | 18.00 | 95.25 | 1.53 | 2356.00 | 201.83 | 0.99 | 13.67 |
| predictive(w=0.25,h=5)@baseline | 11.33 | 7.00 | 16.00 | 94.10 | 1.40 | 2356.12 | 199.04 | 0.98 | 13.95 |
| predictive(w=0.25,h=5)@i1_surge | 11.70 | 7.23 | 20.00 | 95.30 | 1.53 | 2356.12 | 201.98 | 0.99 | 14.11 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 12.12 | 8.00 | 17.00 | 96.35 |
| predictive(w=0.25,h=5)@baseline | 12.24 | 8.09 | 14.00 | 95.92 |
| predictive(w=0.25,h=5)@i1_surge | 12.18 | 8.05 | 18.00 | 96.37 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 15.27 | 13.17 | 18.00 | 101.53 |
| predictive(w=0.25,h=5)@baseline | 14.16 | 12.17 | 16.00 | 98.87 |
| predictive(w=0.25,h=5)@i1_surge | 15.51 | 13.38 | 20.00 | 101.77 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| adaptive | 2.49 | 2.25 | 1.28 | 1.19 |
| predictive(w=0.25,h=5)@baseline | 2.33 | 2.15 | 1.31 | 1.21 |
| predictive(w=0.25,h=5)@i1_surge | 2.49 | 2.23 | 1.31 | 1.20 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 1/1 | -0.34 | -2.9% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 1/1 | -0.22 | -3.0% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 1/1 | -2.00 | -11.1% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +0.28 | +2.1% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.11 | +0.9% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 1/1 | -1.11 | -7.3% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.03 | +0.3% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.02 | +0.3% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 0/1 | +2.00 | +11.1% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.44 | +3.2% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.05 | +0.4% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.24 | +1.6% |

### Day type friday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.67 | 7.21 | 18.00 | 95.25 |
| predictive(w=0.25,h=5)@baseline | 11.33 | 7.00 | 16.00 | 94.10 |
| predictive(w=0.25,h=5)@i1_surge | 11.70 | 7.23 | 20.00 | 95.30 |

