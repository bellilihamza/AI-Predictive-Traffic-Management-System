# Forecasters on fresh days (grid)

Generated 2026-10-17 11:29 UTC from git `22c9c55dee0a486d79a58f60f1c462ecfe15ca90`. Inference only: nothing was fitted. SYNTHETIC / SIMULATED.

Data: `sqlite:////content/repo/datasets/traffic_grid_confirm.db`, 14 days (2026-04-06 … 2026-04-19), 208320 rows. Leakage check passed: exactly the expected days, none in any model's data window.

Candidates: `persistence`; `lstm_grid_v1` (sha256 9a316ff73c3c…); `lstm_grid_v1/fallback` (sha256 287e02bac261…); `random_forest_grid_v2` (sha256 fd68086bbc9c…); `random_forest_grid_v2/fallback` (sha256 287e02bac261…).

## Comparisons on the primary metric (MAE of `y_arrivals_5`)

Day-level block bootstrap (10000 resamples, seed 20261016). *Better* = at least 3 % lower MAE and the interval below 0 (docs/preregistration.md §6).

| Role | A | B | MAE A | MAE B | A − B (%) | 95 % interval (%) | Verdict |
|---|---|---|---:|---:|---:|---|---|
| primary | `lstm_grid_v1` | `lstm_grid_v1/fallback` | 3.959 | 4.100 | -3.5 | -5.2 … -1.8 | better |
| secondary | `random_forest_grid_v2` | `random_forest_grid_v2/fallback` | 4.033 | 4.100 | -1.6 | -3.2 … -0.3 | not better |
| secondary | `lstm_grid_v1` | `random_forest_grid_v2` | 3.959 | 4.033 | -1.8 | -2.3 … -1.4 | not better |
| secondary | `lstm_grid_v1` | `persistence` | 3.959 | 5.174 | -23.5 | -25.3 … -21.5 | better |
| secondary | `random_forest_grid_v2` | `persistence` | 4.033 | 5.174 | -22.1 | -23.9 … -20.1 | better |
| secondary | `lstm_grid_v1/fallback` | `persistence` | 4.100 | 5.174 | -20.8 | -23.0 … -18.6 | better |

## MAE per target (all rows) and skill against persistence

| Candidate | y_arrivals_5 | y_arrivals_15 | y_vehicle_count_5 | y_vehicle_count_15 | y_queue_5 | y_queue_15 | Skill |
|---|---:|---:|---:|---:|---:|---:|---:|
| `persistence` | 5.174 | 10.403 | 1.101 | 1.141 | 0.289 | 0.304 | 1.000 |
| `lstm_grid_v1` | 3.959 | 7.973 | 0.815 | 0.835 | 0.221 | 0.229 | 0.753 |
| `lstm_grid_v1/fallback` | 4.100 | 8.282 | 0.830 | 0.830 | 0.225 | 0.225 | 0.765 |
| `random_forest_grid_v2` | 4.033 | 8.178 | 0.825 | 0.831 | 0.225 | 0.228 | 0.762 |
| `random_forest_grid_v2/fallback` | 4.100 | 8.282 | 0.830 | 0.830 | 0.225 | 0.225 | 0.765 |

Skill on internal approaches: `persistence` 1.000, `lstm_grid_v1` 0.748, `lstm_grid_v1/fallback` 0.761, `random_forest_grid_v2` 0.761, `random_forest_grid_v2/fallback` 0.761.

Skill on external approaches: `persistence` 1.000, `lstm_grid_v1` 0.758, `lstm_grid_v1/fallback` 0.769, `random_forest_grid_v2` 0.762, `random_forest_grid_v2/fallback` 0.769.
