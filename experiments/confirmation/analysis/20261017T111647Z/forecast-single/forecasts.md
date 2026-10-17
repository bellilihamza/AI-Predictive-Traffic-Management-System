# Forecasters on fresh days (single)

Generated 2026-10-17 11:29 UTC from git `22c9c55dee0a486d79a58f60f1c462ecfe15ca90`. Inference only: nothing was fitted. SYNTHETIC / SIMULATED.

Data: `sqlite:////content/repo/datasets/traffic_confirm.db`, 28 days (2026-04-06 … 2026-05-03), 104160 rows. Leakage check passed: exactly the expected days, none in any model's data window.

Candidates: `persistence`; `random_forest_v3` (sha256 8bd74cd485fa…); `random_forest_v3/fallback` (sha256 f77f886096b1…).

## Comparisons on the primary metric (MAE of `y_arrivals_5`)

Day-level block bootstrap (10000 resamples, seed 20261016). *Better* = at least 3 % lower MAE and the interval below 0 (docs/preregistration.md §6).

| Role | A | B | MAE A | MAE B | A − B (%) | 95 % interval (%) | Verdict |
|---|---|---|---:|---:|---:|---|---|
| primary | `random_forest_v3` | `random_forest_v3/fallback` | 5.111 | 5.412 | -5.6 | -7.8 … -3.6 | better |
| secondary | `random_forest_v3` | `persistence` | 5.111 | 6.495 | -21.3 | -22.8 … -19.7 | better |
| secondary | `random_forest_v3/fallback` | `persistence` | 5.412 | 6.495 | -16.7 | -19.1 … -14.1 | better |

## MAE per target (all rows) and skill against persistence

| Candidate | y_arrivals_5 | y_arrivals_15 | y_vehicle_count_5 | y_vehicle_count_15 | y_queue_5 | y_queue_15 | Skill |
|---|---:|---:|---:|---:|---:|---:|---:|
| `persistence` | 6.495 | 13.526 | 1.546 | 1.715 | 0.478 | 0.556 | 1.000 |
| `random_forest_v3` | 5.111 | 10.463 | 1.194 | 1.276 | 0.386 | 0.427 | 0.775 |
| `random_forest_v3/fallback` | 5.412 | 11.427 | 1.497 | 1.498 | 0.555 | 0.556 | 0.947 |
