# Prediction model comparison

SYNTHETIC / SIMULATED data. Chronological split: train 2026-03-02..2026-03-22, validation 2026-03-23..2026-03-29, test 2026-03-30..2026-04-05. Rows: {'train': 78120, 'val': 26040, 'test': 26040}.

Skill = mean over targets of MAE / persistence MAE (lower is better, < 1 beats persistence). All candidates fitted on the training weeks only.

| Model | Val skill | Test skill |
|---|---:|---:|
| persistence | 1.000 | 1.000 |
| historical_average | 0.834 | 0.947 |
| ridge | 0.881 | 0.882 |
| random_forest **(selected)** | 0.779 | 0.790 |

## Test metrics per target (models fitted on training weeks)

| Target | Model | MAE | RMSE | MAPE % (rows used) | Mean actual |
|---|---|---:|---:|---:|---:|
| y_arrivals_5 | persistence | 6.384 | 8.440 | 25.8 (26030) | 30.22 |
| y_arrivals_5 | historical_average | 5.497 | 7.943 | 22.5 (26030) | 30.22 |
| y_arrivals_5 | ridge | 5.387 | 7.303 | 22.6 (26030) | 30.22 |
| y_arrivals_5 | random_forest | 5.139 | 6.960 | 21.5 (26030) | 30.22 |
| y_arrivals_15 | persistence | 14.006 | 20.920 | 16.6 (26040) | 90.66 |
| y_arrivals_15 | historical_average | 11.941 | 18.526 | 14.8 (26040) | 90.66 |
| y_arrivals_15 | ridge | 12.905 | 18.791 | 16.9 (26040) | 90.66 |
| y_arrivals_15 | random_forest | 10.907 | 16.133 | 13.8 (26040) | 90.66 |
| y_vehicle_count_5 | persistence | 1.538 | 2.407 | 48.5 (22802) | 3.41 |
| y_vehicle_count_5 | historical_average | 1.482 | 3.280 | 41.8 (22802) | 3.41 |
| y_vehicle_count_5 | ridge | 1.278 | 2.145 | 39.4 (22802) | 3.41 |
| y_vehicle_count_5 | random_forest | 1.200 | 2.095 | 36.3 (22802) | 3.41 |
| y_vehicle_count_15 | persistence | 1.690 | 3.164 | 51.2 (22795) | 3.41 |
| y_vehicle_count_15 | historical_average | 1.484 | 3.284 | 41.7 (22795) | 3.41 |
| y_vehicle_count_15 | ridge | 1.450 | 2.745 | 44.2 (22795) | 3.41 |
| y_vehicle_count_15 | random_forest | 1.292 | 2.633 | 38.1 (22795) | 3.41 |
| y_queue_5 | persistence | 0.473 | 0.944 | 63.7 (3685) | 0.66 |
| y_queue_5 | historical_average | 0.533 | 1.598 | 78.9 (3685) | 0.66 |
| y_queue_5 | ridge | 0.422 | 0.863 | 52.9 (3685) | 0.66 |
| y_queue_5 | random_forest | 0.383 | 0.836 | 50.0 (3685) | 0.66 |
| y_queue_15 | persistence | 0.534 | 1.238 | 71.5 (3683) | 0.65 |
| y_queue_15 | historical_average | 0.534 | 1.603 | 78.8 (3683) | 0.65 |
| y_queue_15 | ridge | 0.506 | 1.110 | 58.2 (3683) | 0.65 |
| y_queue_15 | random_forest | 0.427 | 1.100 | 57.2 (3683) | 0.65 |

## Final model: random_forest refitted on train + validation

Test skill vs persistence: 0.784

| Target | MAE | RMSE | MAPE % |
|---|---:|---:|---:|
| y_arrivals_5 | 5.114 | 6.923 | 21.3 |
| y_arrivals_15 | 10.808 | 16.028 | 13.6 |
| y_vehicle_count_5 | 1.194 | 2.086 | 36.3 |
| y_vehicle_count_15 | 1.284 | 2.602 | 37.9 |
| y_queue_5 | 0.380 | 0.811 | 50.0 |
| y_queue_15 | 0.423 | 1.062 | 56.6 |
