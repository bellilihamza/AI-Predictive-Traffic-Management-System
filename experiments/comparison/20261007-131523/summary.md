# Controller comparison (2026-10-07)

SYNTHETIC / SIMULATED data (SUMO). Mean over seeds 1, 2, 3.

### normal

| Controller | Runs | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | Fuel/veh (g) | CO2/veh (g) | Fairness (Jain) | Worst dir wait (s) | Unfinished |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 3 | 9.26 | 2.01 | 7.0 | 60.57 | 0.59 | 788 | 39.42 | 121.59 | 0.995 | 10.09 | 0 |
| fixed_tuned | 3 | 5.54 | 1.19 | 5.3 | 56.88 | 0.58 | 790 | 37.78 | 116.53 | 0.998 | 5.87 | 0 |
| adaptive | 3 | 3.99 | 0.86 | 4.7 | 55.29 | 0.57 | 791 | 37.05 | 114.27 | 0.993 | 4.46 | 0 |

### morning_peak

| Controller | Runs | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | Fuel/veh (g) | CO2/veh (g) | Fairness (Jain) | Worst dir wait (s) | Unfinished |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 3 | 11.06 | 5.77 | 15.3 | 64.24 | 0.72 | 1934 | 42.06 | 129.73 | 0.995 | 12.30 | 0 |
| fixed_tuned | 3 | 8.25 | 4.27 | 15.3 | 61.47 | 0.77 | 1940 | 40.83 | 125.93 | 0.898 | 11.33 | 0 |
| adaptive | 3 | 6.24 | 3.25 | 13.3 | 59.49 | 0.79 | 1940 | 40.05 | 123.55 | 0.986 | 6.69 | 0 |

### evening_peak

| Controller | Runs | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | Fuel/veh (g) | CO2/veh (g) | Fairness (Jain) | Worst dir wait (s) | Unfinished |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 3 | 85.09 | 54.66 | 64.0 | 169.09 | 4.37 | 2349 | 95.98 | 296.06 | 0.580 | 128.73 | 0 |
| fixed_tuned | 3 | 17.88 | 11.86 | 21.3 | 77.89 | 1.71 | 2505 | 49.57 | 152.91 | 0.886 | 22.77 | 0 |
| adaptive | 3 | 12.99 | 8.49 | 16.3 | 69.42 | 1.27 | 2510 | 45.24 | 139.56 | 0.984 | 14.60 | 0 |

### weekend

| Controller | Runs | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | Fuel/veh (g) | CO2/veh (g) | Fairness (Jain) | Worst dir wait (s) | Unfinished |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 3 | 9.09 | 0.85 | 5.0 | 59.99 | 0.54 | 339 | 38.98 | 120.22 | 0.985 | 10.78 | 0 |
| fixed_tuned | 3 | 5.76 | 0.54 | 3.7 | 56.73 | 0.54 | 339 | 37.60 | 115.97 | 0.948 | 7.92 | 0 |
| adaptive | 3 | 3.23 | 0.30 | 2.7 | 53.66 | 0.43 | 339 | 35.53 | 109.58 | 0.976 | 3.75 | 0 |

### abnormal

| Controller | Runs | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | Fuel/veh (g) | CO2/veh (g) | Fairness (Jain) | Worst dir wait (s) | Unfinished |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 3 | 9.82 | 2.48 | 15.0 | 61.75 | 0.62 | 926 | 40.30 | 124.32 | 0.997 | 10.44 | 0 |
| fixed_tuned | 3 | 5.76 | 1.45 | 9.3 | 57.50 | 0.58 | 928 | 38.31 | 118.18 | 0.907 | 8.15 | 0 |
| adaptive | 3 | 5.14 | 1.30 | 14.0 | 57.59 | 0.67 | 928 | 38.55 | 118.93 | 0.928 | 7.03 | 0 |

### asymmetric

| Controller | Runs | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | Fuel/veh (g) | CO2/veh (g) | Fairness (Jain) | Worst dir wait (s) | Unfinished |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 3 | 10.42 | 3.83 | 15.3 | 63.45 | 0.63 | 1332 | 41.70 | 128.64 | 0.980 | 13.05 | 0 |
| fixed_tuned | 3 | 5.10 | 1.85 | 8.7 | 56.88 | 0.52 | 1335 | 38.03 | 117.31 | 0.766 | 11.83 | 0 |
| adaptive | 3 | 4.96 | 1.81 | 13.3 | 57.61 | 0.64 | 1333 | 38.85 | 119.84 | 0.964 | 5.68 | 0 |

### adaptive vs fixed (% change, negative = lower)

| Scenario | Avg wait | Avg queue | Travel time |
|---|---:|---:|---:|
| normal | -56.9% | -57.3% | -8.7% |
| morning_peak | -43.6% | -43.7% | -7.4% |
| evening_peak | -84.7% | -84.5% | -58.9% |
| weekend | -64.5% | -64.5% | -10.5% |
| abnormal | -47.6% | -47.8% | -6.7% |
| asymmetric | -52.4% | -52.7% | -9.2% |

### adaptive vs fixed_tuned (% change, negative = lower)

| Scenario | Avg wait | Avg queue | Travel time |
|---|---:|---:|---:|
| normal | -28.0% | -28.3% | -2.8% |
| morning_peak | -24.4% | -24.0% | -3.2% |
| evening_peak | -27.3% | -28.4% | -10.9% |
| weekend | -43.9% | -43.8% | -5.4% |
| abnormal | -10.7% | -10.5% | +0.2% |
| asymmetric | -2.8% | -2.2% | +1.3% |

