# Day evaluation: val days 2026-03-24..2026-03-24

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) lstm_grid_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 11.00 | 6.48 | 18.00 | 94.30 | 1.47 | 2243.56 | 200.03 | 0.99 | 12.78 |
| predictive(w=0.25,h=5)@baseline | 11.07 | 6.52 | 19.00 | 93.79 | 1.39 | 2243.50 | 198.34 | 0.98 | 13.85 |
| predictive(w=0.25,h=5)@i1_surge | 11.31 | 6.67 | 23.00 | 94.77 | 1.50 | 2243.50 | 200.83 | 0.99 | 13.19 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 12.93 | 9.22 | 18.00 | 98.03 |
| predictive(w=0.25,h=5)@baseline | 13.58 | 9.70 | 19.00 | 98.23 |
| predictive(w=0.25,h=5)@i1_surge | 14.15 | 10.12 | 23.00 | 99.78 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 13.17 | 10.57 | 15.00 | 97.88 |
| predictive(w=0.25,h=5)@baseline | 12.61 | 10.14 | 13.00 | 96.21 |
| predictive(w=0.25,h=5)@i1_surge | 13.38 | 10.75 | 17.00 | 98.19 |

### Incident windows (surge + 15 min) (mean over 1 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 8.96 | 5.12 | 9.00 | 91.17 |
| predictive(w=0.25,h=5)@baseline | 10.00 | 5.76 | 6.00 | 92.26 |
| predictive(w=0.25,h=5)@i1_surge | 9.17 | 5.25 | 7.00 | 91.49 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| adaptive | 2.25 | 1.98 | 1.15 | 1.10 |
| predictive(w=0.25,h=5)@baseline | 2.24 | 1.97 | 1.21 | 1.11 |
| predictive(w=0.25,h=5)@i1_surge | 2.33 | 2.04 | 1.18 | 1.11 |

### Surge propagation: incident window / 30 min before (entry vs downstream link) (mean over 1 days)

| Controller | propagation_entry_arrivals_ratio | propagation_entry_queue_length_ratio | propagation_downstream_arrivals_ratio | propagation_downstream_queue_length_ratio |
|---|---:|---:|---:|---:|
| adaptive | 2.39 | 2.73 | 2.30 | 1.81 |
| predictive(w=0.25,h=5)@baseline | 2.39 | 2.28 | 2.30 | 3.09 |
| predictive(w=0.25,h=5)@i1_surge | 2.39 | 2.52 | 2.37 | 3.45 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 0/1 | +0.07 | +0.6% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 0/1 | +0.04 | +0.7% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 0/1 | +1.00 | +5.6% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +1.07 | +8.4% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 0/1 | +0.65 | +5.0% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 1/1 | -0.55 | -4.2% |
| predictive(w=0.25,h=5)@baseline | incident_avg_waiting_time | 0/1 | +1.05 | +11.7% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.31 | +2.8% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.19 | +3.0% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 0/1 | +5.00 | +27.8% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.42 | +3.3% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +1.21 | +9.4% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.21 | +1.6% |
| predictive(w=0.25,h=5)@i1_surge | incident_avg_waiting_time | 0/1 | +0.21 | +2.4% |

### Day type weekday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.00 | 6.48 | 18.00 | 94.30 |
| predictive(w=0.25,h=5)@baseline | 11.07 | 6.52 | 19.00 | 93.79 |
| predictive(w=0.25,h=5)@i1_surge | 11.31 | 6.67 | 23.00 | 94.77 |

