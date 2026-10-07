# Prediction model comparison

SYNTHETIC / SIMULATED data. Chronological split: train 2026-03-02..2026-03-22, validation 2026-03-23..2026-03-29, test 2026-03-30..2026-04-05. Rows: {'train': 312480, 'val': 104160, 'test': 104160}.

Skill = mean over targets of MAE / persistence MAE (lower is better, < 1 beats persistence). All candidates fitted on the training weeks only.

| Model | Val skill | Test skill |
|---|---:|---:|
| persistence | 1.000 | 1.000 |
| historical_average | 0.756 | 0.753 |
| ridge | 0.810 | 0.808 |
| random_forest **(selected)** | 0.754 | 0.750 |

## Test metrics per target (models fitted on training weeks)

| Target | Model | MAE | RMSE | MAPE % (rows used) | Mean actual |
|---|---|---:|---:|---:|---:|
| y_arrivals_5 | persistence | 5.157 | 6.806 | 33.0 (103997) | 20.97 |
| y_arrivals_5 | historical_average | 4.006 | 5.321 | 26.7 (103997) | 20.97 |
| y_arrivals_5 | ridge | 4.233 | 5.610 | 28.3 (103997) | 20.97 |
| y_arrivals_5 | random_forest | 3.964 | 5.240 | 26.7 (103997) | 20.97 |
| y_arrivals_15 | persistence | 10.122 | 14.031 | 18.8 (104160) | 62.91 |
| y_arrivals_15 | historical_average | 7.883 | 10.688 | 15.4 (104160) | 62.91 |
| y_arrivals_15 | ridge | 9.508 | 13.015 | 19.1 (104160) | 62.91 |
| y_arrivals_15 | random_forest | 7.892 | 10.606 | 15.6 (104160) | 62.91 |
| y_vehicle_count_5 | persistence | 1.079 | 1.518 | 48.5 (74677) | 2.13 |
| y_vehicle_count_5 | historical_average | 0.799 | 1.182 | 33.5 (74677) | 2.13 |
| y_vehicle_count_5 | ridge | 0.817 | 1.182 | 34.4 (74677) | 2.13 |
| y_vehicle_count_5 | random_forest | 0.791 | 1.148 | 32.9 (74677) | 2.13 |
| y_vehicle_count_15 | persistence | 1.105 | 1.627 | 49.3 (74601) | 2.13 |
| y_vehicle_count_15 | historical_average | 0.797 | 1.177 | 33.5 (74601) | 2.13 |
| y_vehicle_count_15 | ridge | 0.847 | 1.288 | 35.6 (74601) | 2.13 |
| y_vehicle_count_15 | random_forest | 0.797 | 1.182 | 33.1 (74601) | 2.13 |
| y_queue_5 | persistence | 0.276 | 0.471 | 59.3 (5617) | 0.33 |
| y_queue_5 | historical_average | 0.211 | 0.390 | 49.0 (5617) | 0.33 |
| y_queue_5 | ridge | 0.216 | 0.380 | 49.0 (5617) | 0.33 |
| y_queue_5 | random_forest | 0.209 | 0.374 | 48.8 (5617) | 0.33 |
| y_queue_15 | persistence | 0.285 | 0.529 | 63.7 (5614) | 0.33 |
| y_queue_15 | historical_average | 0.210 | 0.387 | 48.8 (5614) | 0.33 |
| y_queue_15 | ridge | 0.223 | 0.428 | 49.9 (5614) | 0.33 |
| y_queue_15 | random_forest | 0.211 | 0.392 | 48.8 (5614) | 0.33 |

## Final model: random_forest refitted on train + validation

Test skill vs persistence: 0.748

| Target | MAE | RMSE | MAPE % |
|---|---:|---:|---:|
| y_arrivals_5 | 3.951 | 5.219 | 26.7 |
| y_arrivals_15 | 7.831 | 10.521 | 15.6 |
| y_vehicle_count_5 | 0.790 | 1.141 | 32.8 |
| y_vehicle_count_15 | 0.796 | 1.180 | 33.0 |
| y_queue_5 | 0.208 | 0.370 | 48.5 |
| y_queue_15 | 0.210 | 0.391 | 48.4 |

## Test error by approach type (final model)

Internal = link from another junction of the network; external = entry arm.

| Group | Skill vs persistence | MAE y_arrivals_5 | MAE y_arrivals_15 | MAE y_vehicle_count_5 | MAE y_vehicle_count_15 | MAE y_queue_5 | MAE y_queue_15 |
|---|---:|---:|---:|---:|---:|---:|---:|
| internal | 0.743 | 3.929 | 7.658 | 0.805 | 0.810 | 0.226 | 0.228 |
| external | 0.752 | 3.973 | 8.004 | 0.775 | 0.782 | 0.191 | 0.193 |

Candidates (fitted on training weeks), test skill by group:

| Model | internal | external |
|---|---:|---:|
| persistence | 1.000 | 1.000 |
| historical_average | 0.747 | 0.760 |
| ridge | 0.811 | 0.805 |
| random_forest | 0.745 | 0.755 |
