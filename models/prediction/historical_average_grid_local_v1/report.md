# Prediction model comparison

SYNTHETIC / SIMULATED data. Chronological split: train 2026-03-02..2026-03-22, validation 2026-03-23..2026-03-29, test 2026-03-30..2026-04-05. Rows: {'train': 312480, 'val': 104160, 'test': 104160}.

Skill = mean over targets of MAE / persistence MAE (lower is better, < 1 beats persistence). All candidates fitted on the training weeks only.

| Model | Val skill | Test skill |
|---|---:|---:|
| persistence | 1.000 | 1.000 |
| historical_average **(selected)** | 0.756 | 0.753 |
| ridge | 0.811 | 0.809 |
| random_forest | 0.760 | 0.756 |

## Test metrics per target (models fitted on training weeks)

| Target | Model | MAE | RMSE | MAPE % (rows used) | Mean actual |
|---|---|---:|---:|---:|---:|
| y_arrivals_5 | persistence | 5.157 | 6.806 | 33.0 (103997) | 20.97 |
| y_arrivals_5 | historical_average | 4.006 | 5.321 | 26.7 (103997) | 20.97 |
| y_arrivals_5 | ridge | 4.243 | 5.625 | 28.4 (103997) | 20.97 |
| y_arrivals_5 | random_forest | 4.006 | 5.296 | 26.9 (103997) | 20.97 |
| y_arrivals_15 | persistence | 10.122 | 14.031 | 18.8 (104160) | 62.91 |
| y_arrivals_15 | historical_average | 7.883 | 10.688 | 15.4 (104160) | 62.91 |
| y_arrivals_15 | ridge | 9.531 | 13.059 | 19.1 (104160) | 62.91 |
| y_arrivals_15 | random_forest | 8.066 | 10.840 | 15.9 (104160) | 62.91 |
| y_vehicle_count_5 | persistence | 1.079 | 1.518 | 48.5 (74677) | 2.13 |
| y_vehicle_count_5 | historical_average | 0.799 | 1.182 | 33.5 (74677) | 2.13 |
| y_vehicle_count_5 | ridge | 0.817 | 1.183 | 34.5 (74677) | 2.13 |
| y_vehicle_count_5 | random_forest | 0.794 | 1.152 | 33.0 (74677) | 2.13 |
| y_vehicle_count_15 | persistence | 1.105 | 1.627 | 49.3 (74601) | 2.13 |
| y_vehicle_count_15 | historical_average | 0.797 | 1.177 | 33.5 (74601) | 2.13 |
| y_vehicle_count_15 | ridge | 0.847 | 1.289 | 35.5 (74601) | 2.13 |
| y_vehicle_count_15 | random_forest | 0.801 | 1.189 | 33.2 (74601) | 2.13 |
| y_queue_5 | persistence | 0.276 | 0.471 | 59.3 (5617) | 0.33 |
| y_queue_5 | historical_average | 0.211 | 0.390 | 49.0 (5617) | 0.33 |
| y_queue_5 | ridge | 0.216 | 0.381 | 49.1 (5617) | 0.33 |
| y_queue_5 | random_forest | 0.210 | 0.376 | 48.9 (5617) | 0.33 |
| y_queue_15 | persistence | 0.285 | 0.529 | 63.7 (5614) | 0.33 |
| y_queue_15 | historical_average | 0.210 | 0.387 | 48.8 (5614) | 0.33 |
| y_queue_15 | ridge | 0.223 | 0.428 | 50.1 (5614) | 0.33 |
| y_queue_15 | random_forest | 0.212 | 0.396 | 48.7 (5614) | 0.33 |

## Final model: historical_average refitted on train + validation

Test skill vs persistence: 0.749

| Target | MAE | RMSE | MAPE % |
|---|---:|---:|---:|
| y_arrivals_5 | 3.972 | 5.269 | 26.6 |
| y_arrivals_15 | 7.753 | 10.482 | 15.2 |
| y_vehicle_count_5 | 0.798 | 1.180 | 33.3 |
| y_vehicle_count_15 | 0.795 | 1.172 | 33.3 |
| y_queue_5 | 0.211 | 0.389 | 48.9 |
| y_queue_15 | 0.210 | 0.386 | 48.6 |

## Test error by approach type (final model)

Internal = link from another junction of the network; external = entry arm.

| Group | Skill vs persistence | MAE y_arrivals_5 | MAE y_arrivals_15 | MAE y_vehicle_count_5 | MAE y_vehicle_count_15 | MAE y_queue_5 | MAE y_queue_15 |
|---|---:|---:|---:|---:|---:|---:|---:|
| internal | 0.744 | 3.944 | 7.621 | 0.810 | 0.808 | 0.228 | 0.227 |
| external | 0.755 | 4.001 | 7.885 | 0.785 | 0.782 | 0.194 | 0.193 |

Candidates (fitted on training weeks), test skill by group:

| Model | internal | external |
|---|---:|---:|
| persistence | 1.000 | 1.000 |
| historical_average | 0.747 | 0.760 |
| ridge | 0.809 | 0.809 |
| random_forest | 0.750 | 0.763 |
