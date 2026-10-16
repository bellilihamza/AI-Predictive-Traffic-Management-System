# AI methodology: historical data and prediction (milestone 2)

> Everything here is trained and evaluated on **synthetic / simulated** data
> (SUMO). Nothing has been validated on real traffic.

## 1. Synthetic history

`scripts/generate_history.py` simulates whole days (06:00–22:00) and stores them
in `datasets/traffic.db` (SQLite, git-ignored; `DATABASE_URL` overrides).

**Demand** (`configs/demand_profiles.yaml`, `src/simulation/demand.py`):

* Four day types with their own per-approach profiles: weekday (Mon–Thu), Friday, Saturday, Sunday.
  Weekday mornings follow PROJECT_SPEC §2: north peaks around 07:35, east around 07:40,
  west around 07:45, south stays light; Friday has a stronger east/west evening peak.
* Profiles are piecewise linear between anchor times, scaled ×1.2, in 5-minute bins.
* Noise per day: approach factor N(1, 0.08), whole-day time shift N(0, 5 min);
  per bin: N(1, 0.10).
* Incidents: with probability 0.3 per day, one approach gets a ×2–3.5 surge for
  10–30 min at a random time (07:00–20:00). Incidents are random, not calendar-driven,
  so a model cannot learn *when* they happen; they test reaction, not prediction.
* Arrivals are Bernoulli per second (`probability` flows), seeded per day.

Default dataset: 5 weeks starting Monday 2026-03-02, demand seed 2026, SUMO seed base 7,
simulated under the **adaptive** controller (35 days, ~134k minute rows,
≈ 200 s on 4 cores with the libsumo backend).

**Storage** (`src/database/`, spec §18): `intersections`, `simulation_runs`,
`traffic_observations` (one row per approach per minute), `traffic_predictions`,
`signal_actions`, `events` (the injected incidents), `model_versions`. Every run is
flagged `is_synthetic = true`; training refuses to mix real and synthetic rows.

**Minute aggregation** (`src/traffic/aggregation.py`) turns the per-second
`TrafficState` stream into rows with mean vehicle count, mean/max queue, density,
speed, waiting time, stopped vehicles, summed arrivals and departures, and seconds of
green. It is source-agnostic and is used both for storage and for online prediction.

## 2. Features and targets

`src/prediction/features.py`. With *t* = the last complete minute of one approach:

| Group | Features |
|---|---|
| Calendar | day of week, is_weekend, is_friday, minute of day, sin/cos of time of day |
| Approach | one-hot direction |
| Recent demand | arrivals in minute t, sums over the last 5 and 15 min, 5-min trend (last 5 − previous 5) |
| Recent state | vehicle count now / 5 / 15 min ago, queue now / mean of 5 min / 5 / 15 min ago, max queue over 5 min |
| Signal | share of green in the last 5 min |
| Neighbours | arrivals of the other three approaches and of the opposite approach (5 min) |

Targets for horizons h ∈ {5, 15} min: arrivals in minutes t+1 … t+h, and vehicle
count and queue during minute t+h.

Leakage rules (unit-tested): features only use minutes ≤ t; lags and targets never
cross a day boundary or a gap in the minutes; the online predictor calls the
**same** feature function as training (a test replays a minute stream and checks
the online forecast equals the offline one).

## 3. Split (spec §76)

Chronological by calendar date, whole days only:

| Set | Dates | Rows |
|---|---|---:|
| Train | 2026-03-02 … 2026-03-22 (3 weeks) | 78,120 |
| Validation | 2026-03-23 … 2026-03-29 (1 week) | 26,040 |
| Test | 2026-03-30 … 2026-04-05 (1 week) | 26,040 |

## 4. Models

`src/prediction/models/baseline.py`, all with one `fit` / `predict` interface:

* **persistence**: the next h minutes look like the last h minutes (current count/queue for levels);
* **historical_average**: training mean per (day kind, approach, 15-min slot of day). Needs no recent
  history, so it is also the online warm-up fallback;
* **ridge**: standardised linear regression (α = 1);
* **random_forest**: 100 trees, depth ≤ 14, min 5 samples per leaf, `random_state` 42.
* **lstm**, **gru**: recurrent models over the last 15 minutes plus the tabular features (section 10);
  candidates only when PyTorch is installed.

Selection: lowest validation *skill* = mean over the six targets of MAE / persistence MAE.
The selected model is refitted on train + validation and saved as a new version
(`models/prediction/<name>_v<N>/`, never overwritten; registered in `model_versions`).
Binaries are git-ignored; `metadata.json` and `report.md` are committed. Training is
deterministic, so `python -m src.prediction.train` on the same dataset recreates the model.

MAPE is computed only where the actual value is ≥ 1 (spec §61): queues are below 1
vehicle most of the time, so queue MAPE covers only ~14 % of the rows and is unstable.

## 5. Prediction results (test week, `random_forest_v1`)

Skill (lower is better, < 1 beats persistence), candidates fitted on the training weeks:

| Model | Validation skill | Test skill |
|---|---:|---:|
| persistence | 1.000 | 1.000 |
| historical_average | 0.834 | 0.947 |
| ridge | 0.881 | 0.882 |
| **random_forest** (selected) | **0.779** | **0.790** |

Final random forest (train + validation) on the test week:

| Target | MAE | RMSE | MAPE % | Mean actual |
|---|---:|---:|---:|---:|
| arrivals next 5 min | 5.11 | 6.92 | 21.3 | 30.2 |
| arrivals next 15 min | 10.81 | 16.03 | 13.6 | 90.7 |
| vehicle count at +5 min | 1.19 | 2.09 | 36.3 | 3.4 |
| vehicle count at +15 min | 1.28 | 2.60 | 37.9 | 3.4 |
| queue at +5 min | 0.38 | 0.81 | 50.0 | 0.66 |
| queue at +15 min | 0.42 | 1.06 | 56.6 | 0.65 |

Reading: arrival forecasts are useful (≈ 20 % lower error than persistence and better
than the calendar average, because they combine recent demand with the calendar).
Queue forecasts are weak in relative terms: queues are short at this intersection
most of the day and change within seconds with the signal. Full per-model tables:
`models/prediction/random_forest_v1/report.md`.

Note the historical average got worse from validation (0.83) to test (0.95). A likely
reason: the test week has three weekday incidents (surges it cannot know about), the
validation week two on the weekend, when demand is lower; models with recent-history
features partly adapt to surges.

## 6. Online use

`TrafficPredictor` (`src/prediction/inference.py`) aggregates the live stream into
minutes, and after every completed minute forecasts all four approaches for 5 and
15 minutes (≈ 60 ms per forecast for the random forest). Until 15 minutes of history
exist it uses the historical-average fallback and flags the forecast `warmup`.
The result is a `TrafficPrediction` (`src/traffic/prediction.py`): it carries no
confidence value, because the models are not calibrated (spec §49).

How the forecast is used by the controller and whether it helps control is
documented in `docs/experiments.md`. A good prediction model does not
automatically give a better controller (spec §77).

## 7. Reproduce

```powershell
python scripts/generate_history.py --weeks 5 --start 2026-03-02 --workers 4
python -m src.prediction.train
```

## 8. Limitations

* Demand is synthetic, with smooth calendar profiles and independent noise; real
  traffic has richer structure (weather, school holidays, events, correlated noise).
* The history was collected under the adaptive controller, so queue and vehicle-count
  features reflect that controller's behaviour.
* On the single intersection the "neighbour" features are the other approaches of the same
  junction; upstream junctions are only available on the grid (section 9).
* LSTM / GRU were evaluated (section 10): on this synthetic demand they match the random forest,
  and do not beat it.

## 9. Grid network: does upstream information help? (spec §24)

**Data.** 5 synthetic weeks on the 2×2 grid (`configs/networks/grid.yaml`), same calendar,
noise and incident model as the single intersection, demand entering at the 8 external arms and
routed origin → destination on fixed shortest paths; simulated under the adaptive controller and
stored per minute, junction and approach in `datasets/traffic_grid.db` (35 days × 15 360 rows,
10 days with an incident). Same chronological split: train 2026-03-02 … 03-22, validation
03-23 … 03-29, test 03-30 … 04-05 (one incident: entry `nA` ×2.56 on 04-02).

**Features.** Rows are built per (run, junction, approach), so lags never mix junctions. On a
network every row also gets a junction one-hot and a simple neighbour feature, as the spec asks:

| Feature | Internal approach (link from junction U) | External arm |
|---|---|---|
| `is_internal` | 1 | 0 |
| `upstream_arr_sum_5` | arrivals in the last 5 min on U's in-line approach (the stream that continues straight on towards this junction) | 0 |
| `upstream_queue_mean_5` | mean queue on that approach over 5 min | 0 |
| `upstream_green_share_5` | its share of green over 5 min | 0 |

Example: junction C's north approach is the link from A; its upstream features describe A's north
approach. Unit tests check the mapping, that external arms are flagged, and that changing A's
future minutes does not change C's features (`tests/unit/test_network_features.py`).

**Ablation.** Same rows for both models (rows are kept only where every feature, neighbour
features included, is present). Test week, skill vs persistence (lower is better):

| Model | Neighbour features | All approaches | Internal (8) | External (8) |
|---|---|---:|---:|---:|
| `random_forest_grid_v1` (selected on validation) | yes | **0.748** | **0.743** | **0.752** |
| `random_forest_grid_local_v1` (forced RF) | no | 0.754 | 0.747 | 0.761 |
| `historical_average_grid_local_v1` (selected on validation without neighbours) | – (calendar only) | 0.749 | 0.744 | 0.755 |

Arrival forecasts on internal approaches (MAE, vehicles; mean actual over 5 min = 21.8):

| Model | next 5 min | next 15 min |
|---|---:|---:|
| random forest with neighbours | 3.93 | 7.66 |
| random forest without | 3.98 | 7.84 |
| historical average | 3.94 | 7.62 |

**Reading.** Upstream information helps, but very little: on internal approaches the random
forest's 5-minute arrival error drops by 1.2 % and the 15-minute error by 2.3 %. External arms,
which receive no upstream information (all zeros), improved by about as much (4.01 → 3.97), so
part of the gain is the noise of refitting a forest, not the neighbour signal. Two reasons the
effect is small here:

1. **Lead time.** On a 300 m link at 50 km/h, traffic leaving U reaches the stop line in ≈ 22 s
   free-flow — far inside the 5-minute horizon. By the time a minute is aggregated, most of what
   U released is already counted in the approach's own recent arrivals.
2. **Demand is smooth and mostly calendar-driven.** Without neighbour features, validation picked
   the calendar-only historical average, which is as good as the forest. Synthetic per-bin noise
   is independent, so recent history has little to add except during surges (one incident in the
   test week).

Neighbour features are expected to matter more with longer links, shorter horizons (e.g. 1 minute)
or correlated, incident-heavy demand; none of this was tested. Whether forecasts help *control*
on the grid is in `docs/experiments.md` §5.

```powershell
python scripts/generate_history.py --network grid --weeks 5 --start 2026-03-02 --workers 4   # ~7 min
python -m src.prediction.train --network grid                                    # newest grid model is used
python -m src.prediction.train --network grid --no-neighbours                    # ablation (selection)
python -m src.prediction.train --network grid --no-neighbours --select random_forest   # like-for-like
```

## 10. LSTM and GRU (milestone 5)

**Model** (`src/prediction/models/lstm.py`, `RecurrentForecastModel`, cell `lstm` or `gru`):
* **Input:** the last 15 minutes as they are (arrivals, vehicle count, queue and green time per
  minute: the `seq_*` columns that `build_features` adds) run through a one-layer LSTM or GRU with
  32 units. Its state at the last minute is joined with the same standardised tabular features
  the regressors get, and a small output layer gives all six targets.
* **Rows:** the sequence length equals the existing 15-minute history window, so every candidate
  is compared on exactly the same rows.
* **Training:** MSE on standardised targets, Adam (learning rate 1e-3), batch 512, 10 epochs.
  The number of epochs was fixed before any result. Seed `random_state` = 42; outputs clipped at
  ≥ 0.
* **Optional:** both are added to the candidates only when PyTorch is installed
  (`requirements-rl.txt`).

Training, inference and the online `TrafficPredictor` are unchanged (training and live inference
use the same feature code). A saved model stores its weights as arrays and rebuilds the network
on load.

**Single intersection** (same split and rows as section 5; CPU fit times on a 4-core laptop):

| Model | Validation skill | Test skill | Fit time (s) |
|---|---:|---:|---:|
| persistence | 1.000 | 1.000 | 0 |
| historical_average | 0.834 | 0.947 | 0.1 |
| ridge | 0.881 | 0.882 | 0.1 |
| **random_forest** (selected) | **0.779** | **0.790** | 32.5 |
| lstm | 0.794 | 0.804 | 34.4 |
| gru | 0.795 | 0.804 | 51.1 |

Test MAE per target (vehicles):

| Target | random forest | LSTM | GRU |
|---|---:|---:|---:|
| arrivals next 5 min | 5.139 | **5.118** | 5.142 |
| arrivals next 15 min | **10.907** | 11.345 | 11.429 |
| vehicle count at +5 min | 1.200 | **1.180** | 1.181 |
| vehicle count at +15 min | **1.292** | 1.341 | 1.344 |
| queue at +5 min | 0.383 | 0.381 | **0.375** |
| queue at +15 min | **0.427** | 0.453 | 0.453 |

The recurrent models are slightly better at 5 minutes and have lower RMSE on the levels (vehicle
count, queue), but they are worse at 15 minutes. The random forest stays selected
(`random_forest_v3`, final test skill 0.784, the same as `random_forest_v1`: training is
reproducible).

**2×2 grid** (same split; 312 480 / 104 160 / 104 160 rows):

| Model | Validation skill | Test skill | Internal | External | Fit time (s) |
|---|---:|---:|---:|---:|---:|
| historical_average | 0.757 | 0.754 | 0.748 | 0.761 | 1.5 |
| ridge | 0.810 | 0.809 | 0.812 | 0.805 | 0.8 |
| random_forest | 0.754 | 0.751 | 0.746 | 0.756 | 241.8 |
| **lstm** (selected) | **0.748** | **0.748** | **0.744** | **0.752** | 180.4 |
| gru | 0.750 | 0.750 | 0.747 | 0.752 | 151.2 |

The LSTM wins validation by 0.006, and the selection rule saved it as `lstm_grid_v1`. After
refitting on train + validation, the final models are **practically identical**: test skill
0.7490 for `lstm_grid_v1` against 0.7494 for `random_forest_grid_v2`, refitted on the same local
grid history. (The 0.748 of `random_forest_grid_v1` in section 9 came from the cloud-generated
history, which differs slightly.)

**In the controller** (grid, test week, `docs/experiments.md` §5.5): the predictive controller
with the LSTM and with the random forest give the same results within day-to-day noise. Whole-day
mean wait is 10.14 s against 10.21 s, a paired difference of −0.7 % (LSTM lower on 5 of 7 days,
about 1.5 standard errors; 95 % interval −1.8 % … +0.4 %, equivalent within ±2 %). The evening
peak is −2.2 % (7/7 days), the morning peak +1.6 % (2/7). Both are the predictive controller:
plain adaptive control gave 10.17 s, and neither forecaster is distinguishable from it
(`docs/evidence.md`).

**Uncertainty of the skills.** No interval exists for the skill values above: per-row predictions
of the candidates are not stored. The differences of 0.001–0.015 skill between the random forest,
LSTM and GRU (and, on the grid, the historical average) are therefore not shown to exceed noise. On
the single intersection the historical average is much further behind (test skill 0.947 against
0.790), but no interval exists for that either (`docs/evidence.md` §3).

**Reading.** On this synthetic demand, a recurrent model over the last 15 minutes learns nothing
the engineered lags and calendar features do not already give the forest. This fits the
section 9 finding: demand is smooth, mostly calendar-driven, with independent per-minute noise.
LSTM / GRU might pay off with longer histories, richer real-world dynamics, or many more
junctions; none of that was tested.

**Notes.**
* On the grid, the default forecaster (`controllers.predictive.model: null`, the latest model)
  is now `lstm_grid_v1` on this machine. Model files are git-ignored; retraining on a fresh clone
  applies the same selection rule.
* PyTorch on CPU with a fixed seed reproduced the same numbers here. Bit-identical results
  across machines or library versions are not guaranteed.

```powershell
python -m src.prediction.train                   # single: compares 6 candidates (~3 min on CPU)
python -m src.prediction.train --network grid    # grid (~13 min)
python scripts/evaluate_days.py --network grid --split test --controllers adaptive predictive `
    --model random_forest_grid_v2 --compare-models lstm_grid_v1     # closed loop (~2 h with 4 workers)
```
