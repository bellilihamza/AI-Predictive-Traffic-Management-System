# Controller comparison (2026-10-07)

SYNTHETIC / SIMULATED data (SUMO), network grid. Mean over seeds 1, 2, 3.

### grid_normal

| Controller | Runs | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | Fuel/veh (g) | CO2/veh (g) | Fairness (Jain) | Worst dir wait (s) | Unfinished |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed_tuned | 3 | 14.29 | 8.95 | 8.3 | 96.81 | 1.45 | 2316 | 66.10 | 203.88 | 0.991 | 16.47 | 0 |
| fixed_coordinated | 3 | 12.02 | 7.45 | 8.3 | 93.64 | 1.30 | 2318 | 63.75 | 196.63 | 0.962 | 15.37 | 0 |
| adaptive | 3 | 9.34 | 5.77 | 7.7 | 91.33 | 1.32 | 2320 | 63.10 | 194.65 | 0.994 | 10.39 | 0 |
| predictive | 3 | 9.41 | 5.79 | 7.7 | 91.38 | 1.33 | 2318 | 63.13 | 194.73 | 0.993 | 10.45 | 0 |

### grid_peak

| Controller | Runs | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | Fuel/veh (g) | CO2/veh (g) | Fairness (Jain) | Worst dir wait (s) | Unfinished |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed_tuned | 3 | 15.92 | 12.47 | 14.3 | 99.78 | 1.58 | 2909 | 67.93 | 209.53 | 0.947 | 20.88 | 0 |
| fixed_coordinated | 3 | 14.85 | 11.54 | 16.7 | 98.34 | 1.51 | 2908 | 66.61 | 205.48 | 0.921 | 22.58 | 0 |
| adaptive | 3 | 11.85 | 9.22 | 14.0 | 95.60 | 1.55 | 2912 | 65.70 | 202.65 | 0.977 | 14.73 | 0 |
| predictive | 3 | 11.69 | 9.03 | 11.7 | 94.91 | 1.46 | 2916 | 65.04 | 200.63 | 0.971 | 14.18 | 0 |

### grid_corridor_surge

| Controller | Runs | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | Fuel/veh (g) | CO2/veh (g) | Fairness (Jain) | Worst dir wait (s) | Unfinished |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed_tuned | 3 | 16.33 | 11.11 | 25.7 | 101.40 | 1.64 | 2508 | 68.58 | 211.53 | 0.941 | 23.71 | 0 |
| fixed_coordinated | 3 | 15.35 | 10.38 | 22.0 | 100.07 | 1.58 | 2507 | 67.30 | 207.60 | 0.921 | 22.87 | 0 |
| adaptive | 3 | 11.16 | 7.48 | 17.7 | 95.02 | 1.49 | 2509 | 65.25 | 201.28 | 0.968 | 15.73 | 0 |
| predictive | 3 | 10.83 | 7.24 | 16.7 | 94.15 | 1.43 | 2511 | 64.66 | 199.46 | 0.985 | 12.70 | 0 |

### fixed_coordinated vs fixed_tuned (% change, negative = lower)

| Scenario | Avg wait | Avg queue | Travel time |
|---|---:|---:|---:|
| grid_normal | -15.8% | -16.7% | -3.3% |
| grid_peak | -6.7% | -7.5% | -1.4% |
| grid_corridor_surge | -6.0% | -6.7% | -1.3% |

### adaptive vs fixed_tuned (% change, negative = lower)

| Scenario | Avg wait | Avg queue | Travel time |
|---|---:|---:|---:|
| grid_normal | -34.6% | -35.5% | -5.7% |
| grid_peak | -25.6% | -26.1% | -4.2% |
| grid_corridor_surge | -31.7% | -32.7% | -6.3% |

### predictive vs fixed_tuned (% change, negative = lower)

| Scenario | Avg wait | Avg queue | Travel time |
|---|---:|---:|---:|
| grid_normal | -34.2% | -35.3% | -5.6% |
| grid_peak | -26.6% | -27.6% | -4.9% |
| grid_corridor_surge | -33.7% | -34.9% | -7.2% |

