# Day evaluation: val days 2026-03-23..2026-03-23

SYNTHETIC / SIMULATED. Network grid. Prediction model(s) lstm_grid_v1. SUMO seed base 101, demand seed 2026.
### Whole day (06:00-22:00) (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time | avg_stops | throughput_per_hour | avg_co2_g | fairness_jain_wait | worst_direction_avg_wait |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 9.97 | 5.46 | 15.00 | 92.47 | 1.37 | 2075.00 | 196.95 | 1.00 | 10.76 |
| predictive(w=0.25,h=5)@baseline | 10.04 | 5.50 | 14.00 | 92.27 | 1.34 | 2075.00 | 196.14 | 0.98 | 12.27 |
| predictive(w=0.25,h=5)@i1_surge | 10.13 | 5.55 | 14.00 | 92.66 | 1.38 | 2074.94 | 197.21 | 0.99 | 11.33 |

### am_peak (07:00-09:30) (mean over 1 days)

| Controller | am_peak_avg_waiting_time | am_peak_avg_queue | am_peak_max_queue | am_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.41 | 7.73 | 15.00 | 95.53 |
| predictive(w=0.25,h=5)@baseline | 11.33 | 7.66 | 14.00 | 94.97 |
| predictive(w=0.25,h=5)@i1_surge | 11.50 | 7.79 | 14.00 | 95.47 |

### pm_peak (16:00-19:00) (mean over 1 days)

| Controller | pm_peak_avg_waiting_time | pm_peak_avg_queue | pm_peak_max_queue | pm_peak_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 11.20 | 8.30 | 11.00 | 94.39 |
| predictive(w=0.25,h=5)@baseline | 11.12 | 8.21 | 11.00 | 93.92 |
| predictive(w=0.25,h=5)@i1_surge | 11.55 | 8.54 | 12.00 | 94.84 |

### Incident windows (surge + 15 min) (mean over 1 days)

| Controller | incident_avg_waiting_time | incident_avg_queue | incident_max_queue | incident_avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 12.13 | 10.30 | 10.00 | 95.95 |
| predictive(w=0.25,h=5)@baseline | 11.95 | 10.02 | 11.00 | 95.35 |
| predictive(w=0.25,h=5)@i1_surge | 12.67 | 10.77 | 12.00 | 96.70 |

### Mean queue per junction (halted vehicles, all approaches) (mean over 1 days)

| Controller | avg_queue_A | avg_queue_B | avg_queue_C | avg_queue_D |
|---|---:|---:|---:|---:|
| adaptive | 1.75 | 1.50 | 1.20 | 1.01 |
| predictive(w=0.25,h=5)@baseline | 1.75 | 1.52 | 1.21 | 1.03 |
| predictive(w=0.25,h=5)@i1_surge | 1.76 | 1.51 | 1.23 | 1.05 |

### Surge propagation: incident window / 30 min before (entry vs downstream link) (mean over 1 days)

| Controller | propagation_entry_arrivals_ratio | propagation_entry_queue_length_ratio | propagation_downstream_arrivals_ratio | propagation_downstream_queue_length_ratio |
|---|---:|---:|---:|---:|
| adaptive | 1.64 | 1.51 | 1.11 | 1.40 |
| predictive(w=0.25,h=5)@baseline | 1.64 | 2.21 | 1.07 | 1.31 |
| predictive(w=0.25,h=5)@i1_surge | 1.64 | 1.25 | 1.14 | 1.39 |

### Paired per-day difference vs adaptive (negative = lower)

| Controller | Metric | Days lower | Mean difference | Relative |
|---|---|---:|---:|---:|
| predictive(w=0.25,h=5)@baseline | avg_waiting_time | 0/1 | +0.07 | +0.7% |
| predictive(w=0.25,h=5)@baseline | avg_queue_length | 0/1 | +0.04 | +0.7% |
| predictive(w=0.25,h=5)@baseline | max_queue_length | 1/1 | -1.00 | -6.7% |
| predictive(w=0.25,h=5)@baseline | worst_direction_avg_wait | 0/1 | +1.51 | +14.1% |
| predictive(w=0.25,h=5)@baseline | am_peak_avg_waiting_time | 1/1 | -0.08 | -0.7% |
| predictive(w=0.25,h=5)@baseline | pm_peak_avg_waiting_time | 1/1 | -0.08 | -0.7% |
| predictive(w=0.25,h=5)@baseline | incident_avg_waiting_time | 1/1 | -0.18 | -1.4% |
| predictive(w=0.25,h=5)@i1_surge | avg_waiting_time | 0/1 | +0.16 | +1.6% |
| predictive(w=0.25,h=5)@i1_surge | avg_queue_length | 0/1 | +0.09 | +1.6% |
| predictive(w=0.25,h=5)@i1_surge | max_queue_length | 1/1 | -1.00 | -6.7% |
| predictive(w=0.25,h=5)@i1_surge | worst_direction_avg_wait | 0/1 | +0.57 | +5.3% |
| predictive(w=0.25,h=5)@i1_surge | am_peak_avg_waiting_time | 0/1 | +0.10 | +0.9% |
| predictive(w=0.25,h=5)@i1_surge | pm_peak_avg_waiting_time | 0/1 | +0.34 | +3.1% |
| predictive(w=0.25,h=5)@i1_surge | incident_avg_waiting_time | 0/1 | +0.54 | +4.5% |

### Day type weekday (mean over 1 days)

| Controller | avg_waiting_time | avg_queue_length | max_queue_length | avg_travel_time |
|---|---:|---:|---:|---:|
| adaptive | 9.97 | 5.46 | 15.00 | 92.47 |
| predictive(w=0.25,h=5)@baseline | 10.04 | 5.50 | 14.00 | 92.27 |
| predictive(w=0.25,h=5)@i1_surge | 10.13 | 5.55 | 14.00 | 92.66 |

