# Experiments

> All data is **synthetic / simulated** (SUMO 1.27.1). These results describe this
> simulated intersection only and say nothing yet about real-world traffic.

## 1. Milestone 1: fixed (30/30) vs adaptive

### Protocol

* Network: one 4-arm intersection, 300 m approaches, 2 lanes, 50 km/h (`sumo/networks/`).
* Scenarios: `configs/scenarios.yaml` (6 scenarios, 3600 s demand period, random Bernoulli arrivals,
  turning split 15 % left / 70 % straight / 15 % right).
* Seeds 1, 2, 3 per scenario; **both controllers use the same seeds** so they face identical demand.
* After the demand period the simulation runs until the network is empty (drain limit 1800 s;
  no run hit the limit, so **unfinished = 0** everywhere).
* Signal constraints identical for both: min green 10 s, max green 60 s, yellow 3 s, all-red 1 s.
* Fixed controller: 30 s NS / 30 s EW (68 s cycle). It is a **simple untuned baseline**, not an
  optimised (e.g. Webster) fixed-time plan.
* Adaptive controller: default weights from `configs/default.yaml` (not tuned).

Reproduce:

```powershell
python scripts/compare_controllers.py --seeds 3
```

Raw per-run numbers: `experiments/comparison/20261007-124347/runs.csv`;
means: `summary.csv` / `summary.md` in the same folder.

### Results (mean of 3 seeds)

| Scenario | Controller | Avg wait (s) | Avg queue (veh) | Max queue (veh) | Travel time (s) | Stops/veh | Throughput (veh/h) | CO₂/veh (g) | Fairness (Jain) | Worst dir wait (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | fixed | 9.26 | 2.01 | 7.0 | 60.57 | 0.59 | 788 | 121.59 | 0.995 | 10.09 |
| normal | adaptive | 3.99 | 0.86 | 4.7 | 55.29 | 0.57 | 791 | 114.27 | 0.993 | 4.46 |
| morning_peak | fixed | 11.06 | 5.77 | 15.3 | 64.24 | 0.72 | 1934 | 129.73 | 0.995 | 12.30 |
| morning_peak | adaptive | 6.24 | 3.25 | 13.3 | 59.49 | 0.79 | 1940 | 123.55 | 0.986 | 6.69 |
| evening_peak | fixed | 85.09 | 54.66 | 64.0 | 169.09 | 4.37 | 2349 | 296.06 | 0.580 | 128.73 |
| evening_peak | adaptive | 12.99 | 8.49 | 16.3 | 69.42 | 1.27 | 2510 | 139.56 | 0.984 | 14.60 |
| weekend | fixed | 9.09 | 0.85 | 5.0 | 59.99 | 0.54 | 339 | 120.22 | 0.985 | 10.78 |
| weekend | adaptive | 3.23 | 0.30 | 2.7 | 53.66 | 0.43 | 339 | 109.58 | 0.976 | 3.75 |
| abnormal | fixed | 9.82 | 2.48 | 15.0 | 61.75 | 0.62 | 926 | 124.32 | 0.997 | 10.44 |
| abnormal | adaptive | 5.14 | 1.30 | 14.0 | 57.59 | 0.67 | 928 | 118.93 | 0.928 | 7.03 |
| asymmetric | fixed | 10.42 | 3.83 | 15.3 | 63.45 | 0.63 | 1332 | 128.64 | 0.980 | 13.05 |
| asymmetric | adaptive | 4.96 | 1.81 | 13.3 | 57.61 | 0.64 | 1333 | 119.84 | 0.964 | 5.68 |

Avg queue = mean number of halted vehicles at the whole intersection per second.
Max queue = longest queue on a single approach. Throughput = trips completed within the demand period.
Fairness = Jain's index over the four per-direction mean waiting times (1 = equal).

### Adaptive vs fixed (% change, negative = lower)

| Scenario | Avg wait | Avg queue | Travel time |
|---|---:|---:|---:|
| normal | −56.9 % | −57.3 % | −8.7 % |
| morning_peak | −43.6 % | −43.7 % | −7.4 % |
| evening_peak | −84.7 % | −84.5 % | −58.9 % |
| weekend | −64.5 % | −64.5 % | −10.5 % |
| abnormal | −47.6 % | −47.8 % | −6.7 % |
| asymmetric | −52.4 % | −52.7 % | −9.2 % |

### Observations

* In every scenario the adaptive controller had lower average waiting time and queue length
  than the 30/30 fixed plan.
* **evening_peak** shows the largest gap because the fixed 30/30 split is badly matched to its
  demand (E+W ≈ 1750 veh/h vs N+S ≈ 800 veh/h): the EW approaches build long queues under fixed
  control (fairness 0.58, worst-direction wait 129 s). A fixed plan with green times proportional
  to demand would narrow this gap considerably; the comparison is against an *untuned* baseline.
* **Fairness is slightly lower with adaptive control in every scenario** (Jain index), most
  noticeably in `abnormal` (0.928 vs 0.997): during the north surge the lightly loaded directions
  wait relatively longer. Their absolute waits are still lower than under fixed control
  (the worst-direction wait is lower everywhere), but the distribution is less even.
* **Stops per vehicle increased slightly** with adaptive control in `morning_peak` (0.79 vs 0.72),
  `abnormal` (0.67 vs 0.62) and `asymmetric` (0.64 vs 0.63); shorter greens served on demand mean
  more vehicles arrive at red.
* **Max queue barely changed in `abnormal`** (14.0 vs 15.0): the reactive controller only responds
  once the surge has already built a queue. This is the gap that predictive control (milestone 2)
  is meant to address; whether it actually helps must be shown by experiment.
* Throughput is essentially demand-limited in all scenarios except `evening_peak`, where fixed
  control could not serve all arriving demand within the hour.

## 2. Fair baseline: Webster-tuned fixed time (`fixed_tuned`)

The 30/30 baseline above is untuned. `fixed_tuned` computes a Webster plan
(`src/control/webster.py`) from each scenario's *expected* (time-averaged) demand:
saturation flow 1800 veh/h/lane, lost time = yellow + all-red per phase, cycle
clamped to [40, 120] s, greens clamped to [10, 60] s. A fixed plan cannot know about
the `abnormal` surge, so it uses that scenario's hour average.

| Scenario | NS green (s) | EW green (s) |
|---|---:|---:|
| normal | 16.0 | 16.0 |
| morning_peak | 18.3 | 13.7 |
| evening_peak | 11.4 | 20.6 |
| weekend | 14.5 | 17.5 |
| abnormal | 20.0 | 12.0 |
| asymmetric | 24.0 | 10.0 |

Same seeds (1–3) and protocol as section 1. Simulations were run with the libsumo
backend; it reproduces the TraCI numbers of section 1 exactly (and an integration test
checks both backends produce identical states). Full tables:
`experiments/comparison/20261007-131523/summary.md`.

| Scenario | Avg wait fixed / tuned / adaptive (s) | Max queue fixed / tuned / adaptive (veh) | Fairness tuned / adaptive |
|---|---|---|---|
| normal | 9.26 / 5.54 / 3.99 | 7.0 / 5.3 / 4.7 | 0.998 / 0.993 |
| morning_peak | 11.06 / 8.25 / 6.24 | 15.3 / 15.3 / 13.3 | 0.898 / 0.986 |
| evening_peak | 85.09 / 17.88 / 12.99 | 64.0 / 21.3 / 16.3 | 0.886 / 0.984 |
| weekend | 9.09 / 5.76 / 3.23 | 5.0 / 3.7 / 2.7 | 0.948 / 0.976 |
| abnormal | 9.82 / 5.76 / 5.14 | 15.0 / 9.3 / 14.0 | 0.907 / 0.928 |
| asymmetric | 10.42 / 5.10 / 4.96 | 15.3 / 8.7 / 13.3 | 0.766 / 0.964 |

Adaptive vs **tuned** fixed (% change in average wait): normal −28.0 %, morning_peak −24.4 %,
evening_peak −27.3 %, weekend −43.9 %, abnormal −10.7 %, asymmetric −2.8 %.

Observations:

* Tuning the fixed plan removes most of the apparent advantage seen in section 1
  (evening_peak: −85 % vs untuned, −27 % vs tuned). **`fixed_tuned` is the baseline used from now on.**
* In `asymmetric` and `abnormal` the adaptive controller is roughly on par with the tuned plan on
  average wait, slightly worse on travel time (+1.3 %, +0.2 %) and **worse on maximum queue** in all
  3 seeds (13.3 vs 8.7 and 14.0 vs 9.3 vehicles; with 3 seeds not statistically established,
  `docs/evidence.md`). Reacting only to the current state lets the dominant approach's queue grow
  before switching.
* Webster plans are less fair across directions (Jain 0.77–0.95) because they deliberately give
  minor approaches short greens; the adaptive controller keeps per-direction waits more even.

## 3. Milestone 2: predictive control on held-out synthetic days

Setup (details in `docs/ai.md`): 5 weeks of synthetic history simulated under the adaptive
controller; random forest `random_forest_v1` trained on weeks 1–3, selected on week 4
(validation), refitted on weeks 1–4. Controllers are evaluated on **whole days (06:00–22:00)**
of the validation week (tuning) and the test week (final), with SUMO seeds (base 101) that differ
from those used to build the history (base 7). The demand of each day is regenerated from its
seed, so it is the same demand realisation the model never saw during fitting.

* `fixed_tuned` uses hourly Webster plans computed from the noise-free calendar profile
  (a time-of-day plan, as a traffic engineer could build without sensors).
* `predictive` = adaptive rules + `prediction_weight × predicted arrivals/min` per phase group
  (`src/control/predictive.py`).

Reproduce: `python scripts/evaluate_days.py --split val --controllers adaptive predictive --weights 0 0.25 0.5 1 2 --horizons 5 15`
then `python scripts/evaluate_days.py --split test --controllers fixed fixed_tuned adaptive predictive`.

### 3.1 Tuning on the validation week (2026-03-23 … 03-29)

Full table: `experiments/day_evaluation/20261007-133053-val/summary.md`.

| Predictive weight | Horizon | Avg wait (s) | Avg queue | Max queue | Worst dir wait (s) | Fairness |
|---:|---:|---:|---:|---:|---:|---:|
| adaptive | – | 7.64 | 3.26 | 25.4 | 9.10 | 0.97 |
| 0 | 5 / 15 | 7.64 | 3.26 | 25.4 | 9.10 | 0.97 |
| **0.25** | **5** | **7.36** | **3.11** | 25.3 | 9.36 | 0.97 |
| 0.25 | 15 | 7.49 | 3.17 | 23.9 | 9.51 | 0.97 |
| 0.5 | 5 | 7.93 | 3.37 | 27.0 | 11.53 | 0.93 |
| 1 | 5 | 10.18 | 4.34 | 30.1 | 18.04 | 0.80 |
| 2 | 5 | 15.55 | 6.62 | 38.4 | 31.45 | 0.69 |

* Weight 0 reproduces adaptive exactly (sanity check of the implementation).
* Only a small weight helps; from 0.5 upwards the anticipation term adds so much inertia that the
  busier group keeps green too long, the other group waits longer and fairness drops sharply.
* Selected on validation average wait: **weight 0.25, horizon 5 min** (now the default in
  `configs/default.yaml`). The 5-minute horizon was slightly better than 15 minutes.

### 3.2 Final comparison on the test week (2026-03-30 … 04-05)

Full table: `experiments/day_evaluation/20261007-135433-test/summary.md`. Mean over 7 days
(4 weekdays, Friday, Saturday, Sunday; 3 days with an injected incident).

| Controller | Avg wait (s) | Avg queue | Max queue | Travel time (s) | Stops/veh | CO₂/veh (g) | Fairness | Worst dir wait (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed (30/30) | 19.63 | 8.23 | 40.6 | 76.21 | 1.16 | 147.7 | 0.90 | 25.90 |
| fixed_tuned (hourly Webster) | 10.67 | 4.37 | 32.9 | 65.96 | 1.02 | 132.0 | 0.91 | 15.46 |
| adaptive | 6.44 | 2.57 | 21.3 | 59.70 | 0.81 | 122.7 | 0.99 | 7.18 |
| predictive (w=0.25, h=5) | 6.30 | 2.50 | 22.6 | 59.22 | 0.77 | 121.7 | 0.98 | 7.66 |

Time windows (avg wait in s; max queue in vehicles):

| Window | fixed | fixed_tuned | adaptive | predictive |
|---|---:|---:|---:|---:|
| AM peak 07:00–09:30, wait | 13.94 | 15.54 | 7.28 | 7.38 |
| PM peak 16:00–19:00, wait | 39.18 | 12.97 | 8.54 | 8.23 |
| Incident windows (surge + 15 min), wait | 35.40 | 32.21 | 14.07 | 11.81 |
| Incident windows, max queue | 43.7 | 35.3 | 20.7 | 16.7 |

Predictive minus adaptive, per test day (negative = predictive lower):

| Metric | Days predictive better | Mean difference |
|---|---:|---:|
| Avg wait | 5 / 7 | −0.14 s (−2.1 %) |
| Avg queue | 6 / 7 | −0.06 veh (−2.5 %) |
| Max queue | 3 / 7 | +1.3 veh |
| Worst direction wait | 2 / 7 | +0.48 s |
| PM peak wait | 5 / 7 | −0.31 s |
| AM peak wait | 4 / 7 | +0.10 s |
| Incident window wait | 3 / 3 | −2.26 s |

### 3.3 What this does and does not show

> **Update 2026-10-17, pre-registered confirmation on 28 fresh days** (`docs/evidence.md` §8a):
> * predictive vs adaptive is −2.9 % (95 % CI −4.4 … −1.3 %), superior and practically significant
>   (P1): the small gain below is confirmed;
> * the fairness cost is confirmed too (worst direction +6.1 %);
> * under 1.5× demand predictive is worse (+3.5 %);
> * on the grid it is equivalent to adaptive within ±2 %.
>
> The test-week text below is kept as written.

* **Both sensing controllers clearly beat both fixed-time plans** on these synthetic days
  (adaptive −40 % average wait vs the hourly Webster plan).
* **Prediction adds only a small improvement over reactive control**: about 2 % lower average
  wait and queue, consistent on most days but small compared with day-to-day variation, and not
  statistically established with 7 days (a sign test on 5/7 or 6/7 days is not significant; the
  95 % paired interval of the wait difference is −4.9 % … +0.6 %, Wilcoxon p = 0.16,
  `docs/evidence.md`).
* The gain comes with a **cost in fairness and peak queues**: the worst-off direction waits a
  little longer on 5 of 7 days and the maximum queue is not reduced on average.
* The largest relative gains are in the **incident windows** (−16 % wait, −19 % max queue, all
  3 days), but that is only 3 events. The incidents are not predictable from the calendar; a
  plausible (unverified) explanation is that the recent-arrivals features pick up a surge's onset
  before long queues form, so the forecast term shifts green towards it a little earlier.
* The morning peak shows no benefit (+0.10 s), although it is the most regular, calendar-driven
  pattern. A likely reason is that the reactive controller already handles a smooth ramp-up well
  at this demand level (peaks at roughly 55–60 % of capacity).
* So the hypothesis (spec §80) is **only weakly supported** in this setting: prediction helps a
  little on average, not uniformly, and trades off some fairness. A good forecast (skill 0.78
  vs persistence) did not translate into a large control gain (spec §77).
* `fixed_tuned` is worse than the 30/30 plan in the morning peak. A likely cause (not verified in
  detail): hourly plans average a peak that is concentrated within ~30 minutes, and Webster's
  short 40 s cycles lose a larger share of time to the 8 s of intergreen than a 68 s cycle does,
  leaving less spare capacity for the peak.

Ideas worth testing next (not done): use predicted *queue growth* rather than arrivals, cap the
anticipation term relative to current pressure, make the fairness limit prediction-aware, evaluate
more days/seeds with confidence intervals, and test heavier demand where congestion builds up.

## 4. Milestone 3: reinforcement learning (PPO)

Setup in `docs/rl.md`. Two policies, both trained on 1-hour windows of the training weeks
(≈ 1,060 episodes, 300k decisions, 4 parallel SUMO environments) and selected on two
validation days (Mon 2026-03-23, Fri 2026-03-27):

| Policy | Observation | Training time | Selected checkpoint | Validation avg wait (2 days) |
|---|---|---:|---:|---:|
| `ppo_v2` (`rl`) | current state only | 23 min | 301k | 11.91 s |
| `ppo_pred_v1` (`rl_pred`) | + 5-min arrival forecasts | 87 min | 300k | 10.93 s |
| adaptive (reference, same days/seeds) | – | – | – | ≈ 12.8 s |

(`ppo_v1`, the first attempt, collapsed to near-constant switching and is not compared;
see `docs/rl.md` §4.)

### 4.1 Test week (2026-03-30 … 04-05)

Same days, demand and SUMO seeds as section 3. Full table:
`experiments/day_evaluation/20261007-170357-test/summary.md`.

| Controller | Avg wait (s) | Avg queue | Max queue | Travel time (s) | Stops/veh | Fairness | Worst dir wait (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| fixed_tuned | 10.67 | 4.37 | 32.9 | 65.96 | 1.02 | 0.91 | 15.46 |
| adaptive | 6.44 | 2.57 | 21.3 | 59.70 | 0.81 | 0.99 | 7.18 |
| predictive | **6.30** | **2.50** | 22.6 | **59.22** | **0.77** | 0.98 | 7.66 |
| rl (`ppo_v2`) | 6.77 | 2.72 | 24.0 | 60.88 | 0.88 | 0.95 | 9.29 |
| rl_pred (`ppo_pred_v1`) | 6.62 | 2.65 | 21.6 | 60.52 | 0.86 | 0.96 | 8.74 |

| Window (avg wait, s) | adaptive | predictive | rl | rl_pred |
|---|---:|---:|---:|---:|
| AM peak 07:00–09:30 | 7.28 | 7.38 | 7.69 | 7.47 |
| PM peak 16:00–19:00 | 8.54 | 8.23 | 8.00 | **7.94** |
| Incident windows (3 days) | 14.07 | **11.81** | 24.57 | 23.25 |
| Friday (whole day) | 8.44 | 8.26 | 7.92 | **7.70** |
| Weekdays Mon–Thu (4 days) | 7.12 | **6.97** | 7.77 | 7.59 |

Paired per day vs adaptive (negative = lower):

| Controller | Avg wait | Days lower | Worst dir wait | PM peak wait | Incident wait |
|---|---:|---:|---:|---:|---:|
| predictive | −2.1 % | 5/7 | +6.7 % | −3.6 % | −16.1 % (3/3 lower) |
| rl | +5.2 % | 2/7 | +29.4 % | −6.3 % | +74.6 % (0/3 lower) |
| rl_pred | +2.8 % | 2/7 | +21.7 % | −7.1 % | +65.2 % (1/3 lower) |

Incident windows per day (avg wait, s): north ×3.16 on 03-30: adaptive 11.3, predictive 7.4,
rl 33.6, rl_pred 32.2; east ×2.84 on 03-31: 6.6 / 5.9 / 6.9 / 5.9; south ×3.42 on 04-01:
24.4 / 22.2 / 33.3 / 31.6.

### 4.2 What this shows

* **RL does not beat the reactive adaptive controller overall** on the test week (+5.2 % wait
  for `rl`, +2.8 % for `rl_pred`), and on average it is behind the hand-designed predictive
  controller (+7.5 % and +5.0 %; with 7 days none of these differences is statistically
  established, `docs/evidence.md`). Both RL policies still beat the tuned fixed-time plan by a wide
  margin.
* **RL wins where it saw a lot of training data**: busy evening peaks (−6 to −7 % wait) and the
  Friday (−6 to −9 %), with smaller peak queues.
* **RL fails on strong surges**: +65–75 % waiting in the incident windows, and up to 44-vehicle
  queues on the south surge. Only 3 of the 21 training days contained a surge, so episodes
  overlapping one were rare; the policy did not learn to react to a sudden one-sided overload,
  which the adaptive rules handle by construction (queue pressure + max green).
* **Fairness is weaker**: the worst-off direction waits 22–29 % longer than under adaptive.
  The reward's starvation term only triggers after 90 s of red and does not otherwise reward
  equal treatment.
* **Forecasts help the agent slightly** (`rl_pred` ≤ `rl` on most metrics), consistent with
  section 3, but do not close the gap.
* **Validation was misleading**: on the two validation days RL looked ≈ 7–15 % better than
  adaptive, on the test week it is worse. The validation days (one regular Monday, one heavy
  Friday, no surges) favoured RL's strengths. Selecting checkpoints on two days is too little;
  a full validation week (including surge days) should be used.
* One training seed per policy, 7 test days: none of the differences is statistically
  established.

Ideas not tried: train on all days with surges oversampled, validate on the whole validation
week, add a fairness term (e.g. max waiting across approaches) to the reward, constrain RL to
adjust the adaptive controller rather than replace it (residual RL), several seeds per policy.

## 5. Multi-intersection: the 2×2 grid

Network, demand and controllers: `docs/architecture.md` ("Multi-intersection network"). Four
signalised junctions A (NW), B (NE), C (SW), D (SE), 300 m apart; demand enters at 8 arms and
travels origin → destination on fixed shortest paths, so congestion at one junction is passed on
to the next. Every controller runs **one independent instance per junction** behind its own
safety layer; `fixed_coordinated` adds a common cycle and green-wave offsets. RL is not run on the
grid (policies are single-intersection). Queues are **summed over the four junctions**; waits,
travel times and stops are per vehicle over whole trips through the network.

**Deviation from the plan.** On the grid, `fixed_tuned` (and `fixed_coordinated`) get their
time-of-day Webster plans from the **expected approach volumes of an origin–destination
assignment** of the calendar demand (what a planner's network model gives), not from historical
counts of the training weeks as planned. It is still a fair, demand-aware baseline: it knows the
calendar demand exactly, but not the noise or incidents of the day.

### 5.1 Scenarios (3 seeds each)

`python scripts/compare_controllers.py --network grid --seeds 3 --controllers fixed_tuned fixed_coordinated adaptive predictive`
→ `experiments/comparison/20261007-193056-grid/summary.md`. `grid_corridor_surge` sends
1 100 veh/h into entry `nA` (southbound corridor A → C) for 15 minutes.

| Scenario | Avg wait (s): fixed_tuned | fixed_coordinated | adaptive | predictive |
|---|---:|---:|---:|---:|
| grid_normal | 14.29 | 12.02 | 9.34 | 9.41 |
| grid_peak | 15.92 | 14.85 | 11.85 | 11.69 |
| grid_corridor_surge | 16.33 | 15.35 | 11.16 | **10.83** |

Coordination lowers the waiting time of the fixed-time plan by 6–16 % in these steady scenarios,
but the sensing controllers are still 20–35 % better than both fixed plans: 26–35 % against
`fixed_tuned` and 20–29 % against `fixed_coordinated` (corrected on 2026-10-16 from "25–35 % better
than both"; `docs/evidence.md`). Fairness (Jain index over approach waits) is lowest for
`fixed_coordinated` (0.92–0.96): the green wave favours the corridor.

The `predictive` column comes from scenario runs, whose clock starts at Thursday 00:00
(`SIM_EPOCH`), so the forecaster sees midnight calendar features whatever the scenario's demand.
Its scenario results are confounded by this; the day evaluations below are not (`docs/evidence.md`
§7).

### 5.2 Test week (2026-03-30 … 04-05)

Same held-out days, demand seed and SUMO seed base as sections 3–4, regenerated on the grid.
Predictive control uses the same weight (0.25) and horizon (5 min) as on the single intersection
(not re-tuned for the grid), once with `random_forest_grid_v1` (with neighbour features) and once
with `random_forest_grid_local_v1` (same random forest without them, `docs/ai.md` §9).
`python scripts/evaluate_days.py --network grid --split test --controllers fixed_tuned fixed_coordinated adaptive predictive --compare-models random_forest_grid_local_v1`
→ `experiments/day_evaluation/20261007-185805-grid-test/summary.md`.

| Controller | Avg wait (s) | Avg queue (veh, network) | Max queue | Travel time (s) | AM peak wait | PM peak wait | Worst approach wait | Jain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed_tuned | 14.35 | 7.42 | 22.4 | 97.15 | 17.69 | 14.79 | 18.98 | 0.96 |
| fixed_coordinated | 13.89 | 7.17 | 26.0 | 96.74 | 17.36 | 14.42 | 17.88 | 0.96 |
| adaptive | **10.13** | 5.24 | 15.4 | 92.59 | 11.46 | 11.50 | **11.15** | **0.99** |
| predictive, with neighbour features | 10.16 | **5.23** | 15.0 | **92.21** | **11.07** | **11.21** | 12.63 | 0.98 |
| predictive, without neighbour features | 10.17 | 5.24 | **14.7** | 92.23 | 11.12 | 11.29 | 12.70 | 0.98 |

Paired per day against `adaptive` (negative = lower):

| Controller | Whole-day wait | Days lower | AM peak wait | PM peak wait | Worst approach wait |
|---|---:|---:|---:|---:|---:|
| fixed_tuned | +41.8 % | 0/7 | +54.3 % | +28.5 % | +70.1 % |
| fixed_coordinated | +37.2 % | 0/7 | +51.4 % | +25.4 % | +60.3 % |
| predictive (neighbours) | +0.3 % | 4/7 | −3.4 % (5/7 days) | −2.5 % (5/7) | +13.2 % (0/7) |
| predictive (no neighbours) | +0.4 % | 3/7 | −3.0 % (5/7) | −1.9 % (4/7) | +13.8 % (0/7) |

Per junction (mean halted vehicles): the upstream corner A carries the most queue under every
controller (adaptive 1.81, fixed_tuned 2.53); C and D, fed partly through the network, have the
least.

### 5.3 Does a surge propagate?

The test week has one incident: entry `nA` ×2.56 on Thursday 04-02. Ratio of the incident window
to the 30 minutes before, on the surged entry approach (A north) and on the link straight
downstream (C north, from A):

| Controller | Entry arrivals | Entry queue | Downstream arrivals | Downstream queue |
|---|---:|---:|---:|---:|
| fixed_tuned | 2.14 | 3.63 | 1.62 | 2.72 |
| fixed_coordinated | 2.14 | 3.53 | 1.57 | 0.59 |
| adaptive | 2.14 | 3.17 | 1.52 | 1.38 |
| predictive (neighbours) | 2.14 | 2.90 | 1.55 | 1.86 |
| predictive (no neighbours) | 2.14 | 2.77 | 1.56 | 1.26 |

The surge clearly travels: arrivals at the next junction rise by 50–60 % (about half of `nA`'s
traffic continues straight on, the rest turns). Whether it builds a queue downstream depends on
the controller, but these queue ratios come from **one incident on one day** with small queues
before it (well under one vehicle per approach), so they are not evidence for any controller.

### 5.4 What this shows

* **Sensing beats fixed time on the network too**, by about 30 % average wait, in every scenario
  and on every test day — the same picture as on the single intersection, with independent
  per-junction controllers and no coordination between them.
* **Coordination helps fixed time only a little.** `fixed_coordinated` beats `fixed_tuned` by
  6–16 % in steady scenarios but only 3 % over whole days, and has longer maximum queues. With
  short (300 m) links and demand that changes during the day, one common cycle per hour and a
  wave on one corridor do not fit all four junctions; a sensing controller does better without
  any offsets.
* **Forecasts do not change control here.** Predictive is within 0.4 % of adaptive over whole
  days (95 % interval −1.8 % … +2.4 %: neither better nor shown equivalent within ±2 %); it is
  slightly better in the peaks (2–3 %, 5 of 7 days, not established) and worse for the
  worst-served approach (+13 %, interval +9 % … +17 %, worse on all 7 days: statistically
  established), the same trade-off as on the single intersection (section 3).
  With and without neighbour features the results are practically identical, consistent with the
  near-identical forecasts in `docs/ai.md` §9.
* Not tried: predictive weights tuned on the grid's validation week, coordination of the sensing
  controllers (e.g. passing upstream releases as a pressure term), multi-agent RL, longer links.

### 5.5 LSTM vs random forest as the predictive controller's forecaster (milestone 5)

Same grid test week (2026-03-30 … 04-05, 7 days, SUMO seed base 101, demand seed 2026). The
predictive controller (w = 0.25, h = 5) ran once with `random_forest_grid_v2` and once with
`lstm_grid_v1`, both trained on the same local grid history (`docs/ai.md` §10), plus `adaptive` as
the reference. Run: `experiments/day_evaluation/20261009-221003-grid-test/`.

| Controller | Avg wait (s) | Avg queue | Avg travel time (s) | AM peak wait | PM peak wait | Worst-direction wait |
|---|---:|---:|---:|---:|---:|---:|
| adaptive | 10.17 | 5.26 | 92.66 | 11.57 | 11.58 | 11.33 |
| predictive + LSTM | 10.14 | 5.23 | 92.20 | 11.32 | 11.16 | 12.60 |
| predictive + random forest | 10.21 | 5.26 | 92.29 | 11.14 | 11.41 | 12.67 |

Paired per day, LSTM − random forest:

| Metric | Mean difference | LSTM lower on | Day-to-day SD |
|---|---:|---:|---:|
| avg waiting time | −0.07 s (−0.7 %) | 5/7 | 0.13 s |
| avg queue length | −0.03 (−0.7 %) | 5/7 | 0.07 |
| avg travel time | −0.08 s (−0.1 %) | 5/7 | 0.18 s |
| AM peak waiting time | +0.18 s (+1.6 %) | 2/7 | 0.37 s |
| PM peak waiting time | −0.25 s (−2.2 %) | 7/7 | 0.17 s |
| worst-direction waiting time | −0.07 s (−0.5 %) | 4/7 | 0.27 s |

Both rows are the *predictive* controller; they differ only in the forecaster. Against `adaptive`
(10.17 s) the LSTM variant is −0.3 % (95 % interval −2.7 % … +2.1 %) and the random-forest variant
+0.4 % (−2.2 % … +3.0 %): both inconclusive. So "10.14 vs 10.21 s" is LSTM vs random forest, not
predictive vs adaptive (`docs/evidence.md`).

**What this shows.** The two forecasters give the same control result within day-to-day noise:
the whole-day difference is about 1.5 standard errors (95 % interval −1.8 % … +0.4 %: equivalent
within ±2 %). Only the evening peak favours the LSTM on
every day, while the morning peak goes the other way. As in §5.4, the predictive controller
stays within about ±0.5 % of plain adaptive control over the day, so a slightly different forecast
cannot change much. All data is synthetic / simulated.

### 5.6 Multi-agent RL (`marl`, shared policy `ppo_grid_v1`, milestone 5)

Same grid test week, demand seed 2026 and SUMO seed base 101 as §5.5, so the comparison with
adaptive and predictive is paired by day (seeds checked identical). Design and training are in
`docs/rl.md` §7. Run: `experiments/day_evaluation/20261010-014635-grid-test/`
(`python scripts/evaluate_days.py --network grid --split test --controllers marl --model random_forest_grid_v2`;
`--model` only sets where the test dates are read from, and `marl` uses no forecast).

| Controller | Avg wait (s) | Avg queue | Max queue | Travel time (s) | AM peak | PM peak | Incident window | Worst dir wait | Jain | Stops/veh |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 10.17 | 5.26 | 15.6 | 92.67 | 11.57 | 11.59 | 9.04 | 11.33 | 0.992 | 1.37 |
| **marl** | 10.52 | 5.40 | 17.6 | 92.64 | 11.79 | 11.57 | 10.26 | 11.79 | **0.994** | 1.33 |
| predictive + random forest | 10.21 | 5.26 | 14.7 | 92.29 | 11.14 | 11.41 | 9.27 | 12.67 | 0.980 | 1.32 |
| predictive + LSTM | 10.14 | 5.23 | 15.6 | 92.21 | 11.32 | 11.16 | 9.42 | 12.60 | 0.979 | 1.32 |

Paired per day, `marl` minus the other controller (negative = `marl` lower):

| vs | Avg wait | Days `marl` lower | AM peak | PM peak | Worst dir wait | Max queue |
|---|---:|---:|---:|---:|---:|---:|
| adaptive | +0.35 s (+3.4 %) | 1/7 | +1.9 % | −0.2 % | +4.0 % | +12.8 % |
| predictive + random forest | +0.31 s (+3.0 %) | 1/7 | +5.8 % | +1.4 % | −7.0 % (6/7) | +19.4 % |
| predictive + LSTM | +0.38 s (+3.7 %) | 0/7 | +4.1 % | +3.6 % | −6.5 % (6/7) | +12.8 % |

Per day (avg wait, s; adaptive → marl): Mon 9.88 → 10.23, Tue 11.65 → 11.80, Wed 11.24 → 11.27,
Thu (incident) 10.92 → 11.30, Fri 11.41 → 11.26, Sat 8.38 → 9.19, Sun 7.70 → 8.56. Per-junction
mean queues are within ±0.07 vehicles of adaptive.

**What this shows.**
* **Multi-agent RL does not beat the reactive adaptive controller on the grid** (+3.4 %, worse on
  6 of 7 days; 95 % interval −0.0 % … +6.9 %, so "worse" is borderline: Wilcoxon p = 0.047, sign
  test p = 0.125, `docs/evidence.md`). That matches the single-intersection result (§4: `rl`
  +5.2 %), and both hand-designed controllers stay ahead (MARL +3.0 % and +3.7 % against the two
  predictive variants, both statistically established).
* It loses most on quiet weekend days and in the incident window (+13.5 %, one incident), and
  it has longer maximum queues.
* It is close to adaptive on busy weekdays (Friday −1.3 %, PM peak −0.2 %).
* It treats approaches the most evenly of all four controllers (Jain 0.994), but that is not
  distinguishable from adaptive (Jain +0.1 %, interval −0.4 % … +0.7 %). Its worst-served approach
  waits 6.5–7 % less than under predictive control.
* With one training seed, 2 validation days and 7 test days, the differences to adaptive are not
  statistically established. Those to the two predictive variants are, but only for these 7 days and
  this one trained policy: another training seed could land elsewhere. The validation curve also
  shows one collapse during training (`docs/rl.md` §7).

## 6. Milestone 6: emergency vehicle priority and green corridors

Design: `docs/emergency.md`. Every experiment runs each seed twice with the same demand and SUMO
seed: **priority OFF** (the emergency vehicle drives through normal control; it is tracked, no
decision changes) and **priority ON**. 5 seeds, 1800 s of demand per run (vehicles depart at
600 s), same models as sections 3 and 5 (`random_forest_v1`, `random_forest_grid_v1`).
`python scripts/evaluate_emergency.py --controllers predictive adaptive rl --seeds 5` →
`experiments/emergency/20261007-235240/` (`summary.md` has every metric with paired
differences and "runs better / worse").

These are scenario runs, so their clock starts at Thursday 00:00 (`SIM_EPOCH`, see §5.1): the
predictive controller's forecasts are confounded in absolute terms. Priority on and off share the
same confound, and adaptive and RL use no forecast. Paired intervals per experiment:
`docs/evidence.md` §2.

Emergency-vehicle metrics: travel time; delay = SUMO `timeLoss` (time lost against driving the
route at its desired speed); stops at signalised junctions (speed < 0.5 m/s within 100 m of the
next stop line); corridor success = share of planned junctions passed without such a stop.
Normal traffic excludes emergency vehicles; "window" = normal vehicles departing in the 5 minutes
after the emergency departure.

### 6.1 Predictive vs predictive + emergency priority (mean of 5 seeds)

| Exp. | Scenario | EV travel time (s) | EV delay (s) | EV junction stops | Corridor success | Normal avg wait, whole run (s) | Normal avg wait, 5-min window (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| A | normal, **no** emergency vehicle | – | – | – | – | 4.12 → 4.12 (identical) | 4.32 → 4.32 |
| B | ambulance, normal traffic | 44.6 → **37.8** | 8.5 → **1.4** | 0.8 → **0.0** | 0.40 → **1.00** | 4.04 → 4.00 (−1.0 %) | 4.28 → 4.40 (+2.8 %) |
| C | fire truck, morning peak | 55.0 → **42.2** | 15.9 → **3.1** | 1.0 → **0.2** | 0.40 → **0.80** | 6.26 → 6.45 (+3.1 %) | 6.12 → 6.84 (+11.8 %) |
| D | police, congestion (evening peak) | 52.2 → **46.8** | 16.1 → **10.6** | 1.0 → **0.6** | 0.20 → **0.40** | 11.33 → 11.42 (+0.8 %) | 11.66 → 10.81 (−7.3 %) |
| E | ambulance, severe congestion | 50.0 → **37.2** | 14.1 → **1.1** | 0.8 → **0.0** | 0.20 → **1.00** | 38.05 → 37.78 (−0.7 %) | 35.79 → 32.78 (−8.4 %) |
| F | ambulance + fire truck, conflicting | 49.3 → **43.8** | 11.7 → **6.0** | 1.6 → **1.0** | 0.30 → **0.50** | 4.12 → 3.97 (−3.8 %) | 4.49 → 4.38 (−2.3 %) |
| G | ambulance across the grid A → B → D | 95.4 → **79.2** | 23.6 → **7.3** | 1.4 → **0.0** | 0.53 → **1.00** | 9.55 → 9.71 (+1.6 %) | 9.54 → 10.03 (+5.2 %) |
| H | ambulance from the light approach, morning peak | 41.4 → 37.0 | 5.3 → 0.7 | 0.4 → 0.0 | 0.60 → 1.00 | 6.15 → 6.19 (+0.6 %) | 5.98 → 6.24 (+4.4 %) |
| I | ambulance N → S, evening peak | 57.0 → 40.2 | 20.9 → 3.8 | 1.2 → 0.0 | 0.00 → 1.00 | 10.37 → 11.15 (**+7.6 %**, 5/5 seeds worse) | 10.81 → 11.89 (+10.0 %) |
| J | ambulance + police on the grid (meet at B, D) | 84.2 → 75.1 | 21.1 → 12.0 | 2.8 → 1.2 | 0.44 → 0.80 | 9.55 → 9.72 (+1.8 %) | 9.44 → 10.23 (+8.4 %) |

Adaptive and RL behind the same layer (whole-run normal wait change in brackets):

| Exp. | Adaptive: EV travel time, junction stops | RL (`ppo_v2`): EV travel time, junction stops |
|---|---|---|
| B | 45.4 → 37.0, 0.6 → 0.0 (+0.4 %) | 42.2 → 37.0, 0.4 → 0.0 (+1.6 %) |
| C | 59.4 → 42.2, 1.2 → 0.2 (+0.4 %) | 61.6 → 43.6, 1.4 → 0.2 (−1.2 %) |
| D | 62.2 → 50.0, 1.8 → 1.0 (−0.9 %) | 59.8 → 45.2, 1.2 → 0.6 (+4.9 %) |
| E | 48.4 → 40.6, 0.6 → 0.4 (+1.2 %) | 52.6 → 38.8, 1.2 → 0.2 (+3.3 %) |
| F | 44.4 → 42.9, 1.0 → 1.0 (+1.5 %) | 44.1 → 43.5, 1.0 → 1.0 (+0.0 %) |
| G | 105.8 → 79.0, 1.8 → 0.0 (+0.6 %) | – (policies are single-intersection) |
| I | 55.6 → 39.6, 1.2 → 0.0 (+2.0 %) | 46.8 → 40.8, 1.0 → 0.0 (+5.7 %) |

Recovery (priority ON): priority was in force 17–27 s per run on the single intersection (≈ 65 s in
total over the three grid junctions, ≈ 90 s with two vehicles in J); the queue held red returned to
its level at the start of the priority on average 2–10 s after release (adaptive in E: 19 s). The
exception is RL in severe congestion (E): 269 s on average.

### 6.2 What this shows

* **No emergency vehicle, no change.** Experiment A is identical with the layer on or off for all
  three controllers (also checked byte-for-byte in the test suite).
* **Emergency vehicles gain clearly.** With priority the vehicle's delay drops to about 1–4 s in
  most single-junction cases and its stops at lights disappear; across the grid (G) the ambulance
  saves 16 s (adaptive: 27 s) and passes all three junctions without stopping in every seed. The
  same holds for adaptive and RL, because the layer wraps whatever the controller proposes.
* **Where it does not fully work.** In congestion (D) the police vehicle still stops in 3 of 5
  seeds: the switch comes early enough, but the queue in front of it on its own approach takes
  longer to discharge than the 15 s lead. With two conflicting vehicles at the same moment (F)
  one of them has to wait — by design; the conflict is resolved by score and logged. Two vehicles
  meeting on the grid (J) still cost 1.2 junction stops.
* **Cost for normal traffic is small but not zero.** Whole-run waits change by −4 % to +3 % in
  most experiments, but up to **+7.6 %** (I, evening peak, every seed worse) and +5.7 % (RL in I);
  in the 5-minute window after the emergency departure the cost reaches +8 % to +12 % in peak
  traffic (C, I, J). Maximum waits of normal vehicles rise by a few seconds in most experiments.
  In severe congestion (E) the window wait even falls, because the corridor's long green also
  serves the heavy north-south flow.
* These are 5 seeds of one emergency vehicle per run on synthetic demand; differences of a few
  percent in normal traffic are within seed-to-seed variation unless the better / worse counts in
  `summary.md` are one-sided (as in I).

## 7. Predictive controller variants I1–I3

**Tuned on the validation week (7.2) and confirmed on fresh days (7.3): none is claimed to improve on
adaptive control.**

**Why** (sections 3.1, 3.3, 5.2–5.5):
* the original term adds the predicted arrival *level* to both phase groups;
* every weight above 0.25 made wait and fairness worse on the validation week;
* the worst-served approach waits longer on the grid (+13.2 %, established);
* a better forecaster did not change control (LSTM vs random forest equivalent within ±2 %).

**Options** (`controllers.predictive`, all off by default; `src/control/predictive.py`):

| Variant | Setting | Effect |
|---|---|---|
| `baseline` | none | the original controller |
| `i1_surge` | `anticipation: surge`, `surge_window_s: 300` | term = weight × Σ over the group's approaches of max(0, predicted − observed arrivals/min over the last 300 s); 0 until 300 s are observed |
| `i2_waiting_only` | `apply_to: waiting` | only the waiting group gets the term: a forecast can bring green earlier, never hold it longer |
| `i2_cap` | `cap_ratio: 0.5` | a group's term is at most 0.5 × its current pressure |
| `i3_guard` | `anticipation_max_wait_s: 30` | once a waiting approach's mean wait reaches 30 s, the served group's term is 0 |

**How the variants are run:**
* the exact settings are in `configs/controllers/predictive_variants.yaml`;
* each variant changes one option, so its effect can be measured on its own;
* a day evaluation records every variant's settings in its `config.json` and labels its runs
  `predictive(w=…,h=…)@<variant>`.

**Fixed before any variant is simulated:**
* the values above are untuned starting points;
* they are chosen (I4) on the validation week only, with forecasters fitted on the training weeks only (`docs/evidence.md` §7, item 4);
* never on the test week or on confirmation days.

### 7.1 Tuning plan (I4), fixed before any variant is simulated

**Why now:** the pre-registered confirmation (`docs/evidence.md` §8a) established both weak points these
variants target:
* the worst-direction wait is +6 % (single) and +9 % (grid);
* the controller is worse under 1.5× demand.

**Runner:** `scripts/run_tuning.py`, from `notebooks/tuning_colab.ipynb` on Colab (CPU). Its fixed values are
checked by `tests/unit/test_run_tuning.py`.

**Data and forecasters**
* The original history is rebuilt: 5 weeks from 2026-03-02, demand seed 2026, SUMO seed 7. Colab
  reproduced the local results to every digit (environment check, `docs/preregistration.md` Deviations).
* The forecasters are refitted with the same recipes on the **3 training weeks only**:
  `python -m src.prediction.train --fit-on train`, with `--select random_forest` for the single junction
  and `--network grid --select lstm` for the grid.
* The stage refuses any model whose metadata does not say so. The forecasts on the validation week are
  therefore out of sample, which fixes `docs/evidence.md` §7, item 4.

**Days:** the validation week only, 2026-03-23 to 03-29, with SUMO seed base 101 as in the original tuning.
The test week and the confirmation days are not simulated.

**Stage A (single):** per day, adaptive plus predictive at weights {0.25, 0.5, 1.0} × 8 settings:
* `baseline`;
* `i1_surge` (300 s) and `i1_surge_900`;
* `i2_waiting_only`;
* `i2_cap` (0.5) and `i2_cap_025`;
* `i3_guard` (30 s) and `i3_guard_15`.

That is 25 runs a day, 175 in total. The settings are in `configs/controllers/predictive_variants.yaml`.

**Selection rule** (`src/evaluation/tuning.py`)
* A configuration is eligible if its 7-day mean worst-direction wait is at most **2 %** above adaptive's.
* Among eligible configurations, the lowest 7-day mean waiting time is selected. Ties go to the simpler
  one: baseline first, then the lower weight.
* If none is eligible, nothing is selected and the confirmed controller (`0.25@baseline`) stays.

**Stage B (grid):** per day, adaptive, `0.25@baseline` and the stage A winner (`--configs`), on the grid's
validation week; the same rule picks between them. Only two predictive configurations, because a grid
predictive run takes about 25 core-minutes.

**What it can show:** which setting looks best on the validation week. Choosing among 24 settings on 7 days
favours the winner by chance, so **no improvement is claimed from this stage**. The winner then goes into a
second pre-registered confirmation on new days: winner vs adaptive, and winner vs the confirmed controller.

### 7.2 Tuning result (Colab, 2026-10-17/18, code `d491cd9`)

Files: `experiments/tuning/`:
* `select-single.md` / `select-grid.md` (the full tables);
* each day's `runs.csv`;
* the training records (`train/*.json`, model sha256);
* the manifests.

Both selections were recomputed locally from the day files: identical. Validation week only; forecasters
fitted on the training weeks only (`fitted_on: train`). The run was interrupted twice; finished days were
kept and none was re-run. The manifests' `prereg_commit` field (`80a571bc…`) is a wrong label. The tuning
was planned, not pre-registered (`docs/preregistration2.md`, Deviations, item 4).

**Stage A, single** (vs adaptive: mean wait 7.643 s, worst direction 9.099 s; 7 days):

| Configuration | Wait | Worst direction | Eligible |
|---|---:|---:|---|
| **`0.25@i1_surge` (selected)** | **−2.1 %** | **−3.0 %** | yes |
| `1@i1_surge` | −1.8 % | −2.3 % | yes |
| `0.25@i1_surge_900` | −1.3 % | −1.7 % | yes |
| `0.25@i3_guard_15` | −2.0 % | +3.0 % | no |
| `0.25@baseline` (the confirmed controller) | +0.4 % | +8.9 % | no |
| `0.25@i2_waiting_only` | +3.0 % | +4.1 % | no |
| `1@baseline` | +38.9 % | +107.2 % | no |

All 24 configurations are listed in `experiments/tuning/select-single.md`.

**Stage A observations:**
* 9 of 24 configurations were eligible; the three best are all surge settings.
* With an out-of-sample forecaster, the confirmed controller gains nothing on this week (+0.4 %). The
  original in-sample tuning showed −3.7 % for it (section 3.1), which suggests that partly in-sample
  forecasts flattered that tuning (`docs/evidence.md` §7, item 4).

**Stage B, grid** (vs adaptive: 10.113 s, worst direction 11.293 s; 7 days):

| Configuration | Wait | Worst direction | Eligible |
|---|---:|---:|---|
| `0.25@baseline` | −0.1 % | +10.0 % | no |
| `0.25@i1_surge` | +0.4 % | +2.2 % | no (margin 2 %) |

**Stage B result:** by the fixed rule, nothing is selected for the grid. Surge cuts the fairness cost from
+10 % to +2.2 % but does not lower the wait there.

**Reading:** a candidate, not an established improvement:
* single: `0.25@i1_surge` lowers the wait and removes the fairness cost;
* grid: no wait gain.

The second confirmation (`docs/preregistration2.md`) tests it on new days.

### 7.3 Second confirmation on fresh days (Colab, 2026-10-18, code `07e4594`)

Pre-registered in `docs/preregistration2.md` (frozen at `c3e1976`). Full tables in `docs/evidence.md` §8b;
files in `experiments/confirmation2/`. It used 28 new single days, 14 at ×1.5 demand and 7 grid days:
49 of 49 day-runs, 0 failed.

| Comparison (single, 28 days) | Mean wait | Worst direction |
|---|---|---|
| **surge vs adaptive (Q1, Q2)** | **−0.0 %**, CI −2.2 … +2.1 | **+0.5 %**, CI −2.8 … +3.7 |
| surge vs `0.25@baseline` | +3.8 %, CI +1.8 … +5.7 | −2.2 %, CI −4.4 … −0.1 |
| `0.25@baseline` vs adaptive | −3.7 %, CI −5.3 … −2.0 | +2.8 %, CI −1.3 … +6.8 |

**Result: the surge variant is not confirmed.**
* Q1 needed the wait interval below 0, and it is centred on 0.
* The −2.1 % it showed on the validation week is most likely a selection effect: the best of 24 settings on 7
  days.
* Surge behaves like adaptive control on every set: single, ×1.5 and grid.
* Against the confirmed controller it trades the mean-wait gain for a smaller worst-direction cost
  (grid: −11.3 %).
* The confirmed controller (`0.25@baseline`) repeated its gain on the new days (−3.7 %).
* Its worst-direction cost:
  * single: +2.8 %, with an interval that includes 0;
  * grid: +12.4 %, which replicates.

Keeping the wait gain without the worst-direction cost remains open.

## Limitations

* 3 seeds per scenario (sections 1–2), 7 days per split (sections 3–4), one training seed per RL policy. Paired confidence intervals and tests for every documented comparison: `docs/evidence.md` and `python scripts/paired_stats.py` (added 2026-10-16; smallest effect of practical interest ±2 %).
* Sections 1–4: one isolated intersection; section 5: a 2×2 grid with 300 m links and fixed routes. Passenger cars only, no pedestrians, permissive left turns.
* Synthetic demand: stationary rates inside each window (sections 1–2), smooth calendar profiles with independent noise (section 3).
* The history used to train the models was collected under the adaptive controller (on both networks).
* Predictive and adaptive weights were not re-tuned for the grid; one incident in the grid test week.
* Section 6: emergency vehicles have perfect position/route knowledge from SUMO, no `bluelight` device
  (they obey red lights), and a single lead time (15 s) for every traffic level.
* Adaptive weights are not tuned. The 30/30 fixed plan of section 1 is untuned; section 2 adds a Webster-tuned baseline.
* SUMO is a simulation and does not perfectly represent real driver behaviour.

Validity notes (found on 2026-10-16; details in `docs/evidence.md` §7):
* **Scenario clock**: scenario runs (sections 1–2, 5.1, 6) start at Thursday 00:00. That matters
  only where the predictive controller runs (sections 5.1 and 6): its calendar features are out of
  range there. Day evaluations (sections 3–4, 5.2–5.6) are not affected.
* **Test-week reuse**: sections 3.2, 4.1, 5.2, 5.5 and 5.6 all use the same 7 test days. No
  parameter was tuned on them, but they are no longer an untouched test set.
* **Environment drift**: grid `adaptive` on the same days and seeds gave 10.13 s in the cloud run
  and 10.17 s locally (5 of 7 days differ). Compare controllers only within one run.
* **Weight tuning**: the predictive weight was chosen on the validation week with a forecaster
  refitted on train + validation (partly in-sample forecasts).
