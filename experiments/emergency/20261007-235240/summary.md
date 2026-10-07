# Emergency priority experiments

SYNTHETIC / SIMULATED. Seeds 1..5, 1800 s of demand per run, controllers predictive, adaptive, rl. Parameters in config.json.
## A. Normal traffic, no emergency vehicle (behaviour must be unchanged) (`normal`, single)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 3.94 | 3.94 | 0.00 | 0 / 0 |
| avg_queue_length | 0.84 | 0.84 | 0.00 | 0 / 0 |
| avg_travel_time | 55.09 | 55.09 | 0.00 | 0 / 0 |
| throughput_per_hour | 782.40 | 782.40 | 0.00 | 0 / 0 |
| max_waiting_time | 18.60 | 18.60 | 0.00 | 0 / 0 |
| fairness_jain_wait | 0.98 | 0.98 | 0.00 | 0 / 0 |
| worst_direction_avg_wait | 4.68 | 4.68 | 0.00 | 0 / 0 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 3.99 | 3.99 | 0.00 | 0 / 0 |
| win_avg_queue | 0.84 | 0.84 | 0.00 | 0 / 0 |
| win_max_queue | 3.20 | 3.20 | 0.00 | 0 / 0 |
| *Recovery* | | | | |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 4.12 | 4.12 | 0.00 | 0 / 0 |
| avg_queue_length | 0.88 | 0.88 | 0.00 | 0 / 0 |
| avg_travel_time | 55.22 | 55.22 | 0.00 | 0 / 0 |
| throughput_per_hour | 781.20 | 781.20 | 0.00 | 0 / 0 |
| max_waiting_time | 22.00 | 22.00 | 0.00 | 0 / 0 |
| fairness_jain_wait | 0.97 | 0.97 | 0.00 | 0 / 0 |
| worst_direction_avg_wait | 4.94 | 4.94 | 0.00 | 0 / 0 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 4.32 | 4.32 | 0.00 | 0 / 0 |
| win_avg_queue | 0.95 | 0.95 | 0.00 | 0 / 0 |
| win_max_queue | 3.00 | 3.00 | 0.00 | 0 / 0 |
| *Recovery* | | | | |

**rl** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 3.86 | 3.86 | 0.00 | 0 / 0 |
| avg_queue_length | 0.82 | 0.82 | 0.00 | 0 / 0 |
| avg_travel_time | 55.07 | 55.07 | 0.00 | 0 / 0 |
| throughput_per_hour | 782.00 | 782.00 | 0.00 | 0 / 0 |
| max_waiting_time | 17.60 | 17.60 | 0.00 | 0 / 0 |
| fairness_jain_wait | 0.99 | 0.99 | 0.00 | 0 / 0 |
| worst_direction_avg_wait | 4.34 | 4.34 | 0.00 | 0 / 0 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 3.65 | 3.65 | 0.00 | 0 / 0 |
| win_avg_queue | 0.76 | 0.76 | 0.00 | 0 / 0 |
| win_max_queue | 3.20 | 3.20 | 0.00 | 0 / 0 |
| *Recovery* | | | | |

## B. One ambulance, normal traffic (`ambulance_single`, single)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 45.40 | 37.00 | -8.40 | 3 / 0 |
| ev_avg_delay | 9.11 | 0.72 | -8.39 | 3 / 0 |
| ev_avg_waiting_time | 5.00 | 0.00 | -5.00 | 3 / 0 |
| ev_total_stops | 0.60 | 0.00 | -0.60 | 3 / 0 |
| ev_junction_stops | 0.60 | 0.00 | -0.60 | 3 / 0 |
| ev_corridor_success_rate | 0.40 | 1.00 | 0.60 | 3 / 0 |
| ev_eta_abs_error | 7.62 | 1.02 | -6.60 | 3 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 3.96 | 3.97 | 0.02 | 1 / 2 |
| avg_queue_length | 0.85 | 0.85 | 0.00 | 1 / 2 |
| avg_travel_time | 55.11 | 55.10 | -0.00 | 2 / 1 |
| throughput_per_hour | 782.40 | 782.40 | 0.00 | 0 / 0 |
| max_waiting_time | 16.40 | 18.20 | 1.80 | 0 / 1 |
| fairness_jain_wait | 0.99 | 0.98 | -0.00 | 1 / 2 |
| worst_direction_avg_wait | 4.60 | 4.63 | 0.03 | 1 / 2 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 4.28 | 4.42 | 0.14 | 0 / 3 |
| win_avg_queue | 0.89 | 0.91 | 0.02 | 1 / 2 |
| win_max_queue | 3.40 | 3.20 | -0.20 | 1 / 0 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 17.00 | 17.00 | – |
| held_queue_at_release_max | – | 0.80 | – | – |
| queue_recovery_s_avg | – | 2.00 | – | – |
| queue_recovery_s_max | – | 2.00 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 44.60 | 37.80 | -6.80 | 4 / 0 |
| ev_avg_delay | 8.53 | 1.44 | -7.08 | 4 / 0 |
| ev_avg_waiting_time | 1.80 | 0.00 | -1.80 | 2 / 0 |
| ev_total_stops | 0.60 | 0.00 | -0.60 | 2 / 0 |
| ev_junction_stops | 0.80 | 0.00 | -0.80 | 3 / 0 |
| ev_corridor_success_rate | 0.40 | 1.00 | 0.60 | 3 / 0 |
| ev_eta_abs_error | 5.62 | 1.42 | -4.20 | 4 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 4.04 | 4.00 | -0.04 | 4 / 0 |
| avg_queue_length | 0.86 | 0.85 | -0.01 | 4 / 0 |
| avg_travel_time | 55.07 | 55.02 | -0.05 | 3 / 1 |
| throughput_per_hour | 782.00 | 781.20 | -0.80 | 0 / 1 |
| max_waiting_time | 23.20 | 24.80 | 1.60 | 2 / 2 |
| fairness_jain_wait | 0.98 | 0.98 | 0.00 | 2 / 2 |
| worst_direction_avg_wait | 4.86 | 4.72 | -0.14 | 4 / 0 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 4.28 | 4.40 | 0.12 | 1 / 3 |
| win_avg_queue | 0.94 | 0.94 | -0.00 | 2 / 2 |
| win_max_queue | 2.80 | 3.20 | 0.40 | 0 / 2 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 17.40 | 17.40 | – |
| held_queue_at_release_max | – | 1.00 | – | – |
| queue_recovery_s_avg | – | 4.00 | – | – |
| queue_recovery_s_max | – | 4.00 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**rl** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 42.20 | 37.00 | -5.20 | 2 / 0 |
| ev_avg_delay | 6.02 | 0.71 | -5.32 | 2 / 1 |
| ev_avg_waiting_time | 3.20 | 0.00 | -3.20 | 2 / 0 |
| ev_total_stops | 0.40 | 0.00 | -0.40 | 2 / 0 |
| ev_junction_stops | 0.40 | 0.00 | -0.40 | 2 / 0 |
| ev_corridor_success_rate | 0.60 | 1.00 | 0.40 | 2 / 0 |
| ev_eta_abs_error | 5.22 | 1.02 | -4.20 | 2 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 3.90 | 3.96 | 0.06 | 1 / 3 |
| avg_queue_length | 0.83 | 0.85 | 0.01 | 2 / 2 |
| avg_travel_time | 55.11 | 55.19 | 0.08 | 1 / 3 |
| throughput_per_hour | 782.00 | 781.60 | -0.40 | 0 / 1 |
| max_waiting_time | 18.80 | 19.00 | 0.20 | 3 / 1 |
| fairness_jain_wait | 0.99 | 0.99 | 0.00 | 1 / 3 |
| worst_direction_avg_wait | 4.34 | 4.45 | 0.11 | 1 / 3 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 3.68 | 3.76 | 0.08 | 2 / 2 |
| win_avg_queue | 0.78 | 0.80 | 0.02 | 2 / 2 |
| win_max_queue | 3.20 | 3.00 | -0.20 | 2 / 1 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 16.60 | 16.60 | – |
| held_queue_at_release_max | – | 0.20 | – | – |
| queue_recovery_s_avg | – | 1.80 | – | – |
| queue_recovery_s_max | – | 1.80 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

## C. Fire truck during the morning peak (`firetruck_single`, single)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 59.40 | 42.20 | -17.20 | 4 / 0 |
| ev_avg_delay | 20.07 | 3.03 | -17.04 | 5 / 0 |
| ev_avg_waiting_time | 11.20 | 0.40 | -10.80 | 4 / 0 |
| ev_total_stops | 1.20 | 0.20 | -1.00 | 4 / 0 |
| ev_junction_stops | 1.20 | 0.20 | -1.00 | 4 / 0 |
| ev_corridor_success_rate | 0.20 | 0.80 | 0.60 | 3 / 0 |
| ev_eta_abs_error | 16.51 | 2.31 | -14.20 | 4 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 6.29 | 6.32 | 0.03 | 1 / 4 |
| avg_queue_length | 3.25 | 3.26 | 0.01 | 2 / 3 |
| avg_travel_time | 59.56 | 59.60 | 0.04 | 2 / 3 |
| throughput_per_hour | 1921.60 | 1920.40 | -1.20 | 1 / 2 |
| max_waiting_time | 45.40 | 46.80 | 1.40 | 2 / 2 |
| fairness_jain_wait | 0.99 | 0.98 | -0.01 | 2 / 3 |
| worst_direction_avg_wait | 6.94 | 7.23 | 0.29 | 1 / 4 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 6.45 | 6.64 | 0.19 | 2 / 3 |
| win_avg_queue | 3.36 | 3.55 | 0.19 | 2 / 3 |
| win_max_queue | 7.20 | 8.80 | 1.60 | 0 / 3 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 18.20 | 18.20 | – |
| held_queue_at_release_max | – | 7.60 | – | – |
| queue_recovery_s_avg | – | 8.20 | – | – |
| queue_recovery_s_max | – | 8.20 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 55.00 | 42.20 | -12.80 | 3 / 0 |
| ev_avg_delay | 15.89 | 3.10 | -12.79 | 4 / 0 |
| ev_avg_waiting_time | 8.20 | 0.60 | -7.60 | 3 / 0 |
| ev_total_stops | 1.00 | 0.20 | -0.80 | 3 / 0 |
| ev_junction_stops | 1.00 | 0.20 | -0.80 | 3 / 0 |
| ev_corridor_success_rate | 0.40 | 0.80 | 0.40 | 2 / 0 |
| ev_eta_abs_error | 12.71 | 2.11 | -10.60 | 3 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 6.26 | 6.45 | 0.19 | 1 / 3 |
| avg_queue_length | 3.24 | 3.34 | 0.10 | 0 / 4 |
| avg_travel_time | 59.49 | 59.74 | 0.25 | 1 / 3 |
| throughput_per_hour | 1919.60 | 1918.80 | -0.80 | 1 / 2 |
| max_waiting_time | 42.60 | 52.40 | 9.80 | 1 / 3 |
| fairness_jain_wait | 0.98 | 0.98 | -0.00 | 1 / 3 |
| worst_direction_avg_wait | 6.86 | 7.24 | 0.38 | 0 / 4 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 6.12 | 6.84 | 0.72 | 0 / 4 |
| win_avg_queue | 3.26 | 3.70 | 0.44 | 0 / 4 |
| win_max_queue | 7.80 | 9.60 | 1.80 | 1 / 3 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 19.40 | 19.40 | – |
| held_queue_at_release_max | – | 7.60 | – | – |
| queue_recovery_s_avg | – | 6.40 | – | – |
| queue_recovery_s_max | – | 6.40 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**rl** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 61.60 | 43.60 | -18.00 | 4 / 0 |
| ev_avg_delay | 22.39 | 4.51 | -17.88 | 4 / 0 |
| ev_avg_waiting_time | 12.60 | 0.80 | -11.80 | 4 / 0 |
| ev_total_stops | 1.20 | 0.20 | -1.00 | 4 / 0 |
| ev_junction_stops | 1.40 | 0.20 | -1.20 | 4 / 0 |
| ev_corridor_success_rate | 0.00 | 0.80 | 0.80 | 4 / 0 |
| ev_eta_abs_error | 18.51 | 3.31 | -15.20 | 4 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 6.44 | 6.37 | -0.08 | 3 / 1 |
| avg_queue_length | 3.33 | 3.28 | -0.06 | 3 / 1 |
| avg_travel_time | 59.79 | 59.71 | -0.07 | 3 / 1 |
| throughput_per_hour | 1917.60 | 1918.80 | 1.20 | 1 / 0 |
| max_waiting_time | 46.40 | 45.00 | -1.40 | 2 / 2 |
| fairness_jain_wait | 0.98 | 0.98 | 0.00 | 1 / 3 |
| worst_direction_avg_wait | 7.16 | 7.18 | 0.02 | 3 / 1 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 6.97 | 6.21 | -0.76 | 3 / 1 |
| win_avg_queue | 3.69 | 3.39 | -0.30 | 3 / 1 |
| win_max_queue | 7.60 | 8.20 | 0.60 | 1 / 2 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 17.40 | 17.40 | – |
| held_queue_at_release_max | – | 6.20 | – | – |
| queue_recovery_s_avg | – | 8.80 | – | – |
| queue_recovery_s_max | – | 8.80 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

## D. Police vehicle during congestion (evening peak) (`police_single`, single)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 62.20 | 50.00 | -12.20 | 3 / 0 |
| ev_avg_delay | 26.06 | 14.01 | -12.05 | 3 / 0 |
| ev_avg_waiting_time | 9.80 | 2.20 | -7.60 | 3 / 0 |
| ev_total_stops | 1.80 | 1.00 | -0.80 | 3 / 0 |
| ev_junction_stops | 1.80 | 1.00 | -0.80 | 3 / 0 |
| ev_corridor_success_rate | 0.20 | 0.40 | 0.20 | 1 / 0 |
| ev_eta_abs_error | 21.78 | 10.78 | -11.00 | 3 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 12.19 | 12.07 | -0.11 | 2 / 1 |
| avg_queue_length | 7.95 | 7.86 | -0.09 | 2 / 1 |
| avg_travel_time | 68.37 | 68.10 | -0.26 | 2 / 1 |
| throughput_per_hour | 2476.80 | 2475.20 | -1.60 | 0 / 2 |
| max_waiting_time | 133.40 | 143.60 | 10.20 | 1 / 2 |
| fairness_jain_wait | 0.97 | 0.96 | -0.00 | 1 / 2 |
| worst_direction_avg_wait | 14.53 | 14.71 | 0.18 | 1 / 2 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 12.67 | 11.79 | -0.88 | 2 / 1 |
| win_avg_queue | 8.47 | 7.86 | -0.61 | 3 / 0 |
| win_max_queue | 11.20 | 11.40 | 0.20 | 1 / 2 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 27.40 | 27.40 | – |
| held_queue_at_release_max | – | 5.00 | – | – |
| queue_recovery_s_avg | – | 4.00 | – | – |
| queue_recovery_s_max | – | 4.00 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 52.20 | 46.80 | -5.40 | 1 / 0 |
| ev_avg_delay | 16.15 | 10.61 | -5.54 | 2 / 0 |
| ev_avg_waiting_time | 5.60 | 1.60 | -4.00 | 1 / 0 |
| ev_total_stops | 0.80 | 0.40 | -0.40 | 1 / 0 |
| ev_junction_stops | 1.00 | 0.60 | -0.40 | 1 / 0 |
| ev_corridor_success_rate | 0.20 | 0.40 | 0.20 | 1 / 0 |
| ev_eta_abs_error | 13.15 | 7.35 | -5.80 | 1 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 11.33 | 11.42 | 0.09 | 1 / 2 |
| avg_queue_length | 7.23 | 7.28 | 0.06 | 1 / 2 |
| avg_travel_time | 66.50 | 66.60 | 0.10 | 2 / 1 |
| throughput_per_hour | 2471.20 | 2470.00 | -1.20 | 1 / 2 |
| max_waiting_time | 130.80 | 121.00 | -9.80 | 2 / 0 |
| fairness_jain_wait | 0.98 | 0.97 | -0.00 | 1 / 2 |
| worst_direction_avg_wait | 14.03 | 14.48 | 0.45 | 1 / 2 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 11.66 | 10.81 | -0.85 | 3 / 0 |
| win_avg_queue | 7.75 | 7.41 | -0.35 | 3 / 0 |
| win_max_queue | 10.80 | 11.20 | 0.40 | 1 / 1 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 24.20 | 24.20 | – |
| held_queue_at_release_max | – | 6.20 | – | – |
| queue_recovery_s_avg | – | 9.80 | – | – |
| queue_recovery_s_max | – | 9.80 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**rl** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 59.80 | 45.20 | -14.60 | 5 / 0 |
| ev_avg_delay | 23.45 | 9.09 | -14.36 | 5 / 0 |
| ev_avg_waiting_time | 12.80 | 1.00 | -11.80 | 5 / 0 |
| ev_total_stops | 1.20 | 0.60 | -0.60 | 3 / 0 |
| ev_junction_stops | 1.20 | 0.60 | -0.60 | 3 / 0 |
| ev_corridor_success_rate | 0.00 | 0.60 | 0.60 | 3 / 0 |
| ev_eta_abs_error | 20.92 | 6.32 | -14.60 | 5 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 10.71 | 11.24 | 0.53 | 1 / 4 |
| avg_queue_length | 6.92 | 7.20 | 0.27 | 1 / 4 |
| avg_travel_time | 66.23 | 66.73 | 0.50 | 1 / 4 |
| throughput_per_hour | 2477.20 | 2477.20 | 0.00 | 2 / 3 |
| max_waiting_time | 111.00 | 122.80 | 11.80 | 2 / 3 |
| fairness_jain_wait | 0.98 | 0.98 | -0.00 | 2 / 3 |
| worst_direction_avg_wait | 12.29 | 13.38 | 1.09 | 1 / 4 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 10.26 | 11.07 | 0.81 | 2 / 3 |
| win_avg_queue | 7.11 | 7.29 | 0.18 | 2 / 3 |
| win_max_queue | 10.80 | 9.80 | -1.00 | 3 / 1 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 22.40 | 22.40 | – |
| held_queue_at_release_max | – | 6.00 | – | – |
| queue_recovery_s_avg | – | 7.40 | – | – |
| queue_recovery_s_max | – | 7.40 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

## E. Ambulance in severe congestion (`emergency_severe_congestion`, single)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 48.40 | 40.60 | -7.80 | 4 / 0 |
| ev_avg_delay | 12.20 | 4.40 | -7.80 | 4 / 1 |
| ev_avg_waiting_time | 5.80 | 1.00 | -4.80 | 2 / 0 |
| ev_total_stops | 0.60 | 0.40 | -0.20 | 1 / 0 |
| ev_junction_stops | 0.60 | 0.40 | -0.20 | 1 / 0 |
| ev_corridor_success_rate | 0.40 | 0.60 | 0.20 | 1 / 0 |
| ev_eta_abs_error | 9.22 | 3.22 | -6.00 | 3 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 37.34 | 37.80 | 0.46 | 4 / 1 |
| avg_queue_length | 29.67 | 30.06 | 0.40 | 4 / 1 |
| avg_travel_time | 114.25 | 114.82 | 0.57 | 3 / 2 |
| throughput_per_hour | 2936.00 | 2929.20 | -6.80 | 2 / 3 |
| max_waiting_time | 282.00 | 295.40 | 13.40 | 1 / 4 |
| fairness_jain_wait | 0.79 | 0.80 | 0.01 | 3 / 2 |
| worst_direction_avg_wait | 55.42 | 56.29 | 0.87 | 4 / 1 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 34.85 | 34.57 | -0.28 | 3 / 2 |
| win_avg_queue | 27.28 | 27.76 | 0.48 | 1 / 3 |
| win_max_queue | 24.00 | 22.40 | -1.60 | 4 / 1 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 18.20 | 18.20 | – |
| held_queue_at_release_max | – | 26.80 | – | – |
| queue_recovery_s_avg | – | 19.20 | – | – |
| queue_recovery_s_max | – | 19.20 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 50.00 | 37.20 | -12.80 | 4 / 0 |
| ev_avg_delay | 14.12 | 1.09 | -13.03 | 4 / 0 |
| ev_avg_waiting_time | 6.80 | 0.00 | -6.80 | 4 / 0 |
| ev_total_stops | 0.80 | 0.00 | -0.80 | 4 / 0 |
| ev_junction_stops | 0.80 | 0.00 | -0.80 | 4 / 0 |
| ev_corridor_success_rate | 0.20 | 1.00 | 0.80 | 4 / 0 |
| ev_eta_abs_error | 10.22 | 1.02 | -9.20 | 4 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 38.05 | 37.78 | -0.27 | 2 / 3 |
| avg_queue_length | 30.33 | 29.95 | -0.38 | 2 / 3 |
| avg_travel_time | 112.99 | 112.11 | -0.88 | 2 / 3 |
| throughput_per_hour | 2939.60 | 2933.20 | -6.40 | 2 / 3 |
| max_waiting_time | 318.60 | 326.60 | 8.00 | 3 / 2 |
| fairness_jain_wait | 0.79 | 0.79 | -0.00 | 1 / 4 |
| worst_direction_avg_wait | 58.59 | 58.02 | -0.57 | 2 / 3 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 35.79 | 32.78 | -3.00 | 3 / 2 |
| win_avg_queue | 28.06 | 25.73 | -2.33 | 4 / 1 |
| win_max_queue | 24.60 | 23.40 | -1.20 | 2 / 3 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 16.60 | 16.60 | – |
| held_queue_at_release_max | – | 25.40 | – | – |
| queue_recovery_s_avg | – | 9.80 | – | – |
| queue_recovery_s_max | – | 9.80 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**rl** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 52.60 | 38.80 | -13.80 | 5 / 0 |
| ev_avg_delay | 16.78 | 2.43 | -14.35 | 5 / 0 |
| ev_avg_waiting_time | 8.80 | 0.80 | -8.00 | 5 / 0 |
| ev_total_stops | 1.20 | 0.20 | -1.00 | 5 / 0 |
| ev_junction_stops | 1.20 | 0.20 | -1.00 | 5 / 0 |
| ev_corridor_success_rate | 0.00 | 0.80 | 0.80 | 4 / 0 |
| ev_eta_abs_error | 13.42 | 2.42 | -11.00 | 5 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 30.83 | 31.86 | 1.03 | 1 / 4 |
| avg_queue_length | 24.80 | 25.62 | 0.83 | 1 / 4 |
| avg_travel_time | 110.86 | 112.98 | 2.13 | 1 / 4 |
| throughput_per_hour | 2930.40 | 2920.80 | -9.60 | 1 / 4 |
| max_waiting_time | 188.80 | 189.40 | 0.60 | 2 / 2 |
| fairness_jain_wait | 0.79 | 0.79 | 0.00 | 2 / 3 |
| worst_direction_avg_wait | 46.41 | 48.38 | 1.97 | 1 / 4 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 31.51 | 32.80 | 1.29 | 1 / 4 |
| win_avg_queue | 25.17 | 26.05 | 0.88 | 2 / 3 |
| win_max_queue | 20.60 | 24.60 | 4.00 | 1 / 4 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 18.20 | 18.20 | – |
| held_queue_at_release_max | – | 34.00 | – | – |
| queue_recovery_s_avg | – | 269.20 | – | – |
| queue_recovery_s_max | – | 269.20 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

## F. Two emergency vehicles, conflicting directions (`multiple_emergency`, single)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 44.40 | 42.90 | -1.50 | 3 / 0 |
| ev_avg_delay | 6.70 | 5.14 | -1.56 | 4 / 0 |
| ev_avg_waiting_time | 2.80 | 1.10 | -1.70 | 4 / 0 |
| ev_total_stops | 1.00 | 1.00 | 0.00 | 0 / 0 |
| ev_junction_stops | 1.00 | 1.00 | 0.00 | 0 / 0 |
| ev_corridor_success_rate | 0.50 | 0.50 | 0.00 | 0 / 0 |
| ev_eta_abs_error | 5.07 | 3.27 | -1.80 | 4 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 3.91 | 3.97 | 0.06 | 1 / 3 |
| avg_queue_length | 0.84 | 0.85 | 0.01 | 1 / 3 |
| avg_travel_time | 55.07 | 55.10 | 0.03 | 1 / 3 |
| throughput_per_hour | 782.00 | 782.00 | 0.00 | 0 / 0 |
| max_waiting_time | 16.80 | 18.60 | 1.80 | 0 / 1 |
| fairness_jain_wait | 0.99 | 0.98 | -0.00 | 2 / 2 |
| worst_direction_avg_wait | 4.55 | 4.59 | 0.04 | 2 / 2 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 4.32 | 4.37 | 0.05 | 1 / 3 |
| win_avg_queue | 0.90 | 0.91 | 0.01 | 1 / 3 |
| win_max_queue | 3.40 | 3.20 | -0.20 | 1 / 0 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 2.00 | 2.00 | – |
| priority_seconds | 0.00 | 23.20 | 23.20 | – |
| held_queue_at_release_max | – | 0.80 | – | – |
| queue_recovery_s_avg | – | 1.00 | – | – |
| queue_recovery_s_max | – | 2.00 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 49.30 | 43.80 | -5.50 | 3 / 0 |
| ev_avg_delay | 11.73 | 5.98 | -5.75 | 4 / 0 |
| ev_avg_waiting_time | 5.30 | 1.70 | -3.60 | 4 / 0 |
| ev_total_stops | 1.40 | 1.00 | -0.40 | 1 / 0 |
| ev_junction_stops | 1.60 | 1.00 | -0.60 | 2 / 0 |
| ev_corridor_success_rate | 0.30 | 0.50 | 0.20 | 2 / 0 |
| ev_eta_abs_error | 8.57 | 3.97 | -4.60 | 4 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 4.12 | 3.97 | -0.16 | 4 / 0 |
| avg_queue_length | 0.88 | 0.85 | -0.03 | 4 / 0 |
| avg_travel_time | 55.24 | 55.02 | -0.22 | 4 / 0 |
| throughput_per_hour | 781.20 | 782.00 | 0.80 | 1 / 0 |
| max_waiting_time | 23.40 | 25.20 | 1.80 | 2 / 2 |
| fairness_jain_wait | 0.98 | 0.98 | 0.01 | 4 / 0 |
| worst_direction_avg_wait | 4.94 | 4.64 | -0.30 | 4 / 0 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 4.49 | 4.38 | -0.11 | 2 / 2 |
| win_avg_queue | 1.01 | 0.94 | -0.07 | 3 / 1 |
| win_max_queue | 3.00 | 3.20 | 0.20 | 1 / 2 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 2.00 | 2.00 | – |
| priority_seconds | 0.00 | 23.80 | 23.80 | – |
| held_queue_at_release_max | – | 1.00 | – | – |
| queue_recovery_s_avg | – | 2.00 | – | – |
| queue_recovery_s_max | – | 4.00 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**rl** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 44.10 | 43.50 | -0.60 | 2 / 2 |
| ev_avg_delay | 6.61 | 5.80 | -0.81 | 2 / 2 |
| ev_avg_waiting_time | 3.00 | 1.90 | -1.10 | 2 / 2 |
| ev_total_stops | 1.00 | 1.00 | 0.00 | 0 / 0 |
| ev_junction_stops | 1.00 | 1.00 | 0.00 | 0 / 0 |
| ev_corridor_success_rate | 0.50 | 0.50 | 0.00 | 0 / 0 |
| ev_eta_abs_error | 5.27 | 4.17 | -1.10 | 2 / 2 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 3.90 | 3.90 | 0.00 | 2 / 2 |
| avg_queue_length | 0.83 | 0.83 | -0.00 | 1 / 2 |
| avg_travel_time | 55.11 | 55.07 | -0.04 | 2 / 2 |
| throughput_per_hour | 782.00 | 782.40 | 0.40 | 1 / 0 |
| max_waiting_time | 18.80 | 18.40 | -0.40 | 3 / 1 |
| fairness_jain_wait | 0.99 | 0.99 | -0.00 | 1 / 3 |
| worst_direction_avg_wait | 4.33 | 4.44 | 0.11 | 1 / 3 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 3.71 | 3.95 | 0.24 | 1 / 3 |
| win_avg_queue | 0.80 | 0.80 | 0.00 | 1 / 3 |
| win_max_queue | 3.20 | 2.60 | -0.60 | 3 / 0 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 2.00 | 2.00 | – |
| priority_seconds | 0.00 | 24.20 | 24.20 | – |
| held_queue_at_release_max | – | 0.40 | – | – |
| queue_recovery_s_avg | – | 1.60 | – | – |
| queue_recovery_s_max | – | 2.00 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

## G. Ambulance across the 2x2 grid (A -> B -> D) (`emergency_multi_intersection`, grid)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 105.80 | 79.00 | -26.80 | 5 / 0 |
| ev_avg_delay | 34.03 | 6.78 | -27.26 | 5 / 0 |
| ev_avg_waiting_time | 18.00 | 0.00 | -18.00 | 5 / 0 |
| ev_total_stops | 1.80 | 0.00 | -1.80 | 5 / 0 |
| ev_junction_stops | 1.80 | 0.00 | -1.80 | 5 / 0 |
| ev_corridor_success_rate | 0.40 | 1.00 | 0.60 | 5 / 0 |
| ev_eta_abs_error | 24.00 | 6.20 | -17.80 | 5 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 9.27 | 9.33 | 0.06 | 3 / 2 |
| avg_queue_length | 5.67 | 5.70 | 0.03 | 3 / 2 |
| avg_travel_time | 91.18 | 91.23 | 0.05 | 3 / 2 |
| throughput_per_hour | 2265.20 | 2264.80 | -0.40 | 2 / 2 |
| max_waiting_time | 48.80 | 52.20 | 3.40 | 1 / 4 |
| fairness_jain_wait | 0.99 | 0.99 | 0.00 | 3 / 2 |
| worst_direction_avg_wait | 10.99 | 11.30 | 0.31 | 2 / 3 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 9.12 | 9.21 | 0.08 | 2 / 3 |
| win_avg_queue | 5.87 | 6.20 | 0.34 | 1 / 4 |
| win_max_queue | 5.40 | 5.00 | -0.40 | 2 / 0 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 3.00 | 3.00 | – |
| priority_seconds | 0.00 | 65.60 | 65.60 | – |
| held_queue_at_release_max | – | 7.20 | – | – |
| queue_recovery_s_avg | – | 6.20 | – | – |
| queue_recovery_s_max | – | 8.60 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 95.40 | 79.20 | -16.20 | 4 / 0 |
| ev_avg_delay | 23.64 | 7.25 | -16.39 | 5 / 0 |
| ev_avg_waiting_time | 8.60 | 0.00 | -8.60 | 4 / 0 |
| ev_total_stops | 1.20 | 0.00 | -1.20 | 4 / 0 |
| ev_junction_stops | 1.40 | 0.00 | -1.40 | 4 / 0 |
| ev_corridor_success_rate | 0.53 | 1.00 | 0.47 | 4 / 0 |
| ev_eta_abs_error | 17.47 | 6.47 | -11.00 | 4 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 9.55 | 9.71 | 0.16 | 2 / 3 |
| avg_queue_length | 5.82 | 5.92 | 0.10 | 1 / 4 |
| avg_travel_time | 91.52 | 91.59 | 0.07 | 2 / 3 |
| throughput_per_hour | 2262.40 | 2260.40 | -2.00 | 2 / 2 |
| max_waiting_time | 50.40 | 50.20 | -0.20 | 2 / 2 |
| fairness_jain_wait | 0.98 | 0.98 | -0.00 | 2 / 3 |
| worst_direction_avg_wait | 11.41 | 11.60 | 0.19 | 3 / 2 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 9.54 | 10.03 | 0.50 | 1 / 4 |
| win_avg_queue | 6.01 | 6.76 | 0.75 | 0 / 5 |
| win_max_queue | 5.60 | 6.40 | 0.80 | 1 / 3 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 3.00 | 3.00 | – |
| priority_seconds | 0.00 | 65.00 | 65.00 | – |
| held_queue_at_release_max | – | 7.60 | – | – |
| queue_recovery_s_avg | – | 6.80 | – | – |
| queue_recovery_s_max | – | 9.80 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

## H. Ambulance from the light approach during the morning peak (`emergency_during_peak`, single)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 40.80 | 38.80 | -2.00 | 2 / 0 |
| ev_avg_delay | 4.82 | 2.68 | -2.13 | 2 / 0 |
| ev_avg_waiting_time | 0.40 | 0.00 | -0.40 | 1 / 0 |
| ev_total_stops | 0.20 | 0.00 | -0.20 | 1 / 0 |
| ev_junction_stops | 0.20 | 0.00 | -0.20 | 1 / 0 |
| ev_corridor_success_rate | 0.80 | 1.00 | 0.20 | 1 / 0 |
| ev_eta_abs_error | 2.62 | 1.22 | -1.40 | 2 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 6.24 | 6.18 | -0.06 | 1 / 2 |
| avg_queue_length | 3.23 | 3.21 | -0.02 | 1 / 2 |
| avg_travel_time | 59.47 | 59.34 | -0.12 | 2 / 1 |
| throughput_per_hour | 1922.00 | 1921.60 | -0.40 | 2 / 1 |
| max_waiting_time | 42.20 | 43.20 | 1.00 | 2 / 1 |
| fairness_jain_wait | 0.98 | 0.98 | -0.00 | 1 / 2 |
| worst_direction_avg_wait | 6.93 | 6.98 | 0.05 | 1 / 2 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 6.49 | 6.34 | -0.15 | 2 / 1 |
| win_avg_queue | 3.36 | 3.37 | 0.01 | 2 / 1 |
| win_max_queue | 7.20 | 7.60 | 0.40 | 0 / 1 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 17.00 | 17.00 | – |
| held_queue_at_release_max | – | 4.00 | – | – |
| queue_recovery_s_avg | – | 3.40 | – | – |
| queue_recovery_s_max | – | 3.40 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 41.40 | 37.00 | -4.40 | 4 / 0 |
| ev_avg_delay | 5.28 | 0.75 | -4.53 | 4 / 0 |
| ev_avg_waiting_time | 1.80 | 0.00 | -1.80 | 2 / 0 |
| ev_total_stops | 0.40 | 0.00 | -0.40 | 2 / 0 |
| ev_junction_stops | 0.40 | 0.00 | -0.40 | 2 / 0 |
| ev_corridor_success_rate | 0.60 | 1.00 | 0.40 | 2 / 0 |
| ev_eta_abs_error | 4.22 | 1.02 | -3.20 | 3 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 6.15 | 6.19 | 0.03 | 3 / 2 |
| avg_queue_length | 3.18 | 3.19 | 0.02 | 3 / 2 |
| avg_travel_time | 59.34 | 59.38 | 0.05 | 3 / 2 |
| throughput_per_hour | 1920.40 | 1918.00 | -2.40 | 1 / 3 |
| max_waiting_time | 47.20 | 51.80 | 4.60 | 1 / 4 |
| fairness_jain_wait | 0.98 | 0.98 | -0.00 | 3 / 2 |
| worst_direction_avg_wait | 6.78 | 6.72 | -0.06 | 2 / 3 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 5.98 | 6.24 | 0.26 | 2 / 3 |
| win_avg_queue | 3.15 | 3.28 | 0.12 | 2 / 3 |
| win_max_queue | 8.60 | 8.00 | -0.60 | 2 / 1 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 18.00 | 18.00 | – |
| held_queue_at_release_max | – | 5.80 | – | – |
| queue_recovery_s_avg | – | 6.20 | – | – |
| queue_recovery_s_max | – | 6.20 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**rl** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 43.40 | 37.00 | -6.40 | 3 / 0 |
| ev_avg_delay | 7.23 | 0.56 | -6.67 | 3 / 0 |
| ev_avg_waiting_time | 2.00 | 0.00 | -2.00 | 1 / 0 |
| ev_total_stops | 0.20 | 0.00 | -0.20 | 1 / 0 |
| ev_junction_stops | 0.60 | 0.00 | -0.60 | 3 / 0 |
| ev_corridor_success_rate | 0.40 | 1.00 | 0.60 | 3 / 0 |
| ev_eta_abs_error | 4.82 | 1.02 | -3.80 | 3 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 6.45 | 6.58 | 0.12 | 1 / 2 |
| avg_queue_length | 3.34 | 3.40 | 0.05 | 1 / 2 |
| avg_travel_time | 59.85 | 59.99 | 0.14 | 1 / 2 |
| throughput_per_hour | 1916.40 | 1916.80 | 0.40 | 1 / 0 |
| max_waiting_time | 44.40 | 50.40 | 6.00 | 0 / 2 |
| fairness_jain_wait | 0.98 | 0.98 | -0.00 | 2 / 1 |
| worst_direction_avg_wait | 7.40 | 7.53 | 0.14 | 1 / 2 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 6.63 | 6.72 | 0.09 | 2 / 1 |
| win_avg_queue | 3.52 | 3.62 | 0.09 | 2 / 1 |
| win_max_queue | 7.80 | 8.00 | 0.20 | 0 / 1 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 16.60 | 16.60 | – |
| held_queue_at_release_max | – | 6.20 | – | – |
| queue_recovery_s_avg | – | 7.40 | – | – |
| queue_recovery_s_max | – | 7.40 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

## I. Ambulance north -> south during the evening peak (`emergency_during_congestion`, single)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 55.60 | 39.60 | -16.00 | 5 / 0 |
| ev_avg_delay | 19.28 | 3.58 | -15.70 | 5 / 0 |
| ev_avg_waiting_time | 9.80 | 0.00 | -9.80 | 4 / 0 |
| ev_total_stops | 0.80 | 0.00 | -0.80 | 4 / 0 |
| ev_junction_stops | 1.20 | 0.00 | -1.20 | 5 / 0 |
| ev_corridor_success_rate | 0.00 | 1.00 | 1.00 | 5 / 0 |
| ev_eta_abs_error | 15.62 | 1.42 | -14.20 | 5 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 12.60 | 12.85 | 0.25 | 1 / 4 |
| avg_queue_length | 8.15 | 8.30 | 0.16 | 1 / 4 |
| avg_travel_time | 68.88 | 69.09 | 0.21 | 1 / 4 |
| throughput_per_hour | 2467.60 | 2474.00 | 6.40 | 3 / 2 |
| max_waiting_time | 152.60 | 153.20 | 0.60 | 2 / 3 |
| fairness_jain_wait | 0.96 | 0.97 | 0.01 | 4 / 1 |
| worst_direction_avg_wait | 15.60 | 15.62 | 0.02 | 2 / 3 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 12.63 | 13.09 | 0.45 | 2 / 3 |
| win_avg_queue | 8.60 | 8.72 | 0.13 | 2 / 3 |
| win_max_queue | 11.60 | 13.40 | 1.80 | 0 / 4 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 17.00 | 17.00 | – |
| held_queue_at_release_max | – | 14.80 | – | – |
| queue_recovery_s_avg | – | 9.20 | – | – |
| queue_recovery_s_max | – | 9.20 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 57.00 | 40.20 | -16.80 | 5 / 0 |
| ev_avg_delay | 20.92 | 3.85 | -17.07 | 5 / 0 |
| ev_avg_waiting_time | 11.20 | 0.00 | -11.20 | 5 / 0 |
| ev_total_stops | 1.20 | 0.00 | -1.20 | 5 / 0 |
| ev_junction_stops | 1.20 | 0.00 | -1.20 | 5 / 0 |
| ev_corridor_success_rate | 0.00 | 1.00 | 1.00 | 5 / 0 |
| ev_eta_abs_error | 17.22 | 2.02 | -15.20 | 5 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 10.37 | 11.15 | 0.79 | 0 / 5 |
| avg_queue_length | 6.66 | 7.14 | 0.49 | 0 / 5 |
| avg_travel_time | 65.15 | 66.18 | 1.04 | 0 / 5 |
| throughput_per_hour | 2476.00 | 2477.20 | 1.20 | 3 / 2 |
| max_waiting_time | 112.00 | 116.40 | 4.40 | 1 / 3 |
| fairness_jain_wait | 0.97 | 0.97 | 0.00 | 3 / 2 |
| worst_direction_avg_wait | 13.36 | 14.25 | 0.89 | 1 / 4 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 10.81 | 11.89 | 1.08 | 2 / 3 |
| win_avg_queue | 7.11 | 8.09 | 0.97 | 0 / 5 |
| win_max_queue | 10.20 | 12.00 | 1.80 | 1 / 3 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 17.00 | 17.00 | – |
| held_queue_at_release_max | – | 16.00 | – | – |
| queue_recovery_s_avg | – | 8.00 | – | – |
| queue_recovery_s_max | – | 8.00 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**rl** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 46.80 | 40.80 | -6.00 | 5 / 0 |
| ev_avg_delay | 10.69 | 4.69 | -6.00 | 5 / 0 |
| ev_avg_waiting_time | 1.60 | 0.00 | -1.60 | 3 / 0 |
| ev_total_stops | 1.00 | 0.00 | -1.00 | 3 / 0 |
| ev_junction_stops | 1.00 | 0.00 | -1.00 | 3 / 0 |
| ev_corridor_success_rate | 0.40 | 1.00 | 0.60 | 3 / 0 |
| ev_eta_abs_error | 7.22 | 2.42 | -4.80 | 5 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 10.50 | 11.09 | 0.60 | 1 / 4 |
| avg_queue_length | 6.75 | 7.12 | 0.36 | 1 / 4 |
| avg_travel_time | 65.92 | 66.71 | 0.79 | 0 / 5 |
| throughput_per_hour | 2473.60 | 2473.60 | 0.00 | 1 / 3 |
| max_waiting_time | 116.00 | 112.40 | -3.60 | 3 / 2 |
| fairness_jain_wait | 0.97 | 0.98 | 0.01 | 3 / 2 |
| worst_direction_avg_wait | 12.78 | 12.96 | 0.18 | 2 / 3 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 10.25 | 10.68 | 0.44 | 2 / 3 |
| win_avg_queue | 7.10 | 7.35 | 0.25 | 2 / 3 |
| win_max_queue | 10.20 | 11.60 | 1.40 | 1 / 3 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 1.00 | 1.00 | – |
| priority_seconds | 0.00 | 16.80 | 16.80 | – |
| held_queue_at_release_max | – | 11.00 | – | – |
| queue_recovery_s_avg | – | 9.40 | – | – |
| queue_recovery_s_max | – | 9.40 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

## J. Ambulance and police meeting at B and D on the grid (`multiple_emergency_grid`, grid)

**adaptive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 87.40 | 75.80 | -11.60 | 5 / 0 |
| ev_avg_delay | 24.33 | 12.60 | -11.73 | 5 / 0 |
| ev_avg_waiting_time | 11.90 | 3.60 | -8.30 | 5 / 0 |
| ev_total_stops | 2.80 | 1.00 | -1.80 | 5 / 0 |
| ev_junction_stops | 3.00 | 1.20 | -1.80 | 5 / 0 |
| ev_corridor_success_rate | 0.40 | 0.80 | 0.40 | 5 / 0 |
| ev_eta_abs_error | 16.13 | 11.13 | -5.00 | 5 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 9.32 | 9.62 | 0.30 | 1 / 4 |
| avg_queue_length | 5.68 | 5.90 | 0.22 | 1 / 4 |
| avg_travel_time | 91.26 | 91.52 | 0.26 | 1 / 4 |
| throughput_per_hour | 2263.20 | 2262.80 | -0.40 | 2 / 2 |
| max_waiting_time | 51.80 | 54.40 | 2.60 | 2 / 3 |
| fairness_jain_wait | 0.98 | 0.99 | 0.00 | 5 / 0 |
| worst_direction_avg_wait | 11.25 | 11.25 | 0.00 | 3 / 2 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 9.21 | 9.84 | 0.63 | 2 / 3 |
| win_avg_queue | 5.88 | 6.80 | 0.92 | 1 / 4 |
| win_max_queue | 5.80 | 6.20 | 0.40 | 2 / 2 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 4.80 | 4.80 | – |
| priority_seconds | 0.00 | 93.20 | 93.20 | – |
| held_queue_at_release_max | – | 8.00 | – | – |
| queue_recovery_s_avg | – | 8.08 | – | – |
| queue_recovery_s_max | – | 19.40 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

**predictive** — mean over seeds 1, 2, 3, 4, 5 (paired: same seed and demand in both arms)

| Metric | Priority OFF | Priority ON | Paired difference | Runs better / worse |
|---|---:|---:|---:|---:|
| *Emergency vehicle* | | | | |
| ev_avg_travel_time | 84.20 | 75.10 | -9.10 | 5 / 0 |
| ev_avg_delay | 21.15 | 12.04 | -9.10 | 5 / 0 |
| ev_avg_waiting_time | 9.00 | 3.50 | -5.50 | 5 / 0 |
| ev_total_stops | 2.40 | 1.20 | -1.20 | 4 / 0 |
| ev_junction_stops | 2.80 | 1.20 | -1.60 | 4 / 0 |
| ev_corridor_success_rate | 0.44 | 0.80 | 0.36 | 4 / 0 |
| ev_eta_abs_error | 16.11 | 10.35 | -5.76 | 5 / 0 |
| *Normal traffic, whole run* | | | | |
| avg_waiting_time | 9.55 | 9.72 | 0.17 | 1 / 4 |
| avg_queue_length | 5.80 | 5.94 | 0.14 | 1 / 4 |
| avg_travel_time | 91.49 | 91.58 | 0.09 | 1 / 4 |
| throughput_per_hour | 2262.80 | 2266.40 | 3.60 | 3 / 1 |
| max_waiting_time | 51.00 | 56.20 | 5.20 | 2 / 2 |
| fairness_jain_wait | 0.99 | 0.99 | 0.00 | 2 / 3 |
| worst_direction_avg_wait | 11.35 | 11.27 | -0.08 | 3 / 2 |
| *Normal traffic, 5 min after the emergency departure* | | | | |
| win_avg_waiting_time | 9.44 | 10.23 | 0.79 | 1 / 4 |
| win_avg_queue | 5.93 | 6.99 | 1.06 | 0 / 5 |
| win_max_queue | 5.60 | 6.40 | 0.80 | 1 / 3 |
| *Recovery* | | | | |
| priority_windows | 0.00 | 4.60 | 4.60 | – |
| priority_seconds | 0.00 | 89.60 | 89.60 | – |
| held_queue_at_release_max | – | 8.60 | – | – |
| queue_recovery_s_avg | – | 9.80 | – | – |
| queue_recovery_s_max | – | 22.40 | – | – |
| windows_not_recovered | 0.00 | 0.00 | 0.00 | – |

