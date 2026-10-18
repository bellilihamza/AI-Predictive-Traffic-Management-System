# Day evaluation: val days 2026-03-25..2026-03-25

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) lstm_grid_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 11.25 | 6.60 | 21.00 | 94.75 | 1.50 | 2220.88 | 200.89 | 0.99 | 12.54 |
| predictive(w=0.25,h=5)@baseline | 11.06 | 6.49 | 19.00 | 94.03 | 1.42 | 2220.81 | 199.19 | 0.98 | 13.67 |
| predictive(w=0.25,h=5)@i1_surge | 10.98 | 6.43 | 20.00 | 94.37 | 1.47 | 2220.88 | 200.26 | 0.99 | 12.28 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 14.44 | 10.75 | 21.00 | 100.60 |
| predictive(w=0.25,h=5)@baseline | 13.58 | 10.09 | 19.00 | 98.63 |
| predictive(w=0.25,h=5)@i1_surge | 14.07 | 10.47 | 20.00 | 99.89 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 12.93 | 10.34 | 17.00 | 97.57 |
| predictive(w=0.25,h=5)@baseline | 12.60 | 10.03 | 17.00 | 96.53 |
| predictive(w=0.25,h=5)@i1_surge | 12.59 | 10.04 | 18.00 | 97.11 |

### Incident windows (surge + 15 min) (mean over 1 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 13.96 | 11.59 | 19.00 | 101.00 |
| predictive(w=0.25,h=5)@baseline | 13.02 | 10.63 | 15.00 | 98.35 |
| predictive(w=0.25,h=5)@i1_surge | 14.59 | 11.97 | 17.00 | 102.05 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| adaptive | 2.31 | 1.83 | 1.37 | 1.08 |
| predictive(w=0.25,h=5)@baseline | 2.26 | 1.78 | 1.37 | 1.07 |
| predictive(w=0.25,h=5)@i1_surge | 2.24 | 1.74 | 1.41 | 1.04 |

### Surge propagation: incident window / 30 min before (entry vs downstream link) (mean over 1 days)

| Controller | propagation_entry_arrivals_ratio | propagation_entry_queue_length_ratio | propagation_downstream_arrivals_ratio | propagation_downstream_queue_length_ratio |
|---|---:|---:|---:|---:|
| adaptive | 1.42 | 2.09 | 1.59 | 1.54 |
| predictive(w=0.25,h=5)@baseline | 1.42 | 1.60 | 1.52 | 2.23 |
| predictive(w=0.25,h=5)@i1_surge | 1.42 | 2.11 | 1.55 | 1.08 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 1/1 | -0.19 | -1.7% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 1/1 | -0.11 | -1.7% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 1/1 | -2.00 | -9.5% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +1.13 | +9.0% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 1/1 | -0.86 | -5.9% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 1/1 | -0.33 | -2.6% |
| predictive(w=0.25,h=5)@baseline | incident_avg_waiting_time | 1/1 | -0.95 | -6.8% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 1/1 | -0.27 | -2.4% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 1/1 | -0.17 | -2.5% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 1/1 | -1.00 | -4.8% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 1/1 | -0.27 | -2.1% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 1/1 | -0.37 | -2.6% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 1/1 | -0.34 | -2.6% |
| predictive(w=0.25,h=5)@i1_surge | incident_avg_waiting_time | 0/1 | +0.63 | +4.5% |

### Day type weekday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.25 | 6.60 | 21.00 | 94.75 |
| predictive(w=0.25,h=5)@baseline | 11.06 | 6.49 | 19.00 | 94.03 |
| predictive(w=0.25,h=5)@i1_surge | 10.98 | 6.43 | 20.00 | 94.37 |

