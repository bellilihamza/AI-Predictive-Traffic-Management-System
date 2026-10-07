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
  average wait, slightly worse on travel time (+1.3 %, +0.2 %) and clearly **worse on maximum queue**
  (13.3 vs 8.7 and 14.0 vs 9.3 vehicles). Reacting only to the current state lets the dominant
  approach's queue grow before switching.
* Webster plans are less fair across directions (Jain 0.77–0.95) because they deliberately give
  minor approaches short greens; the adaptive controller keeps per-direction waits more even.

## Limitations

* 3 seeds per scenario, no confidence intervals or significance tests yet.
* One isolated intersection, passenger cars only, no pedestrians, permissive left turns.
* Synthetic demand with stationary rates inside each window.
* Adaptive weights are not tuned. The 30/30 fixed plan of section 1 is untuned; section 2 adds a Webster-tuned baseline.
* SUMO is a simulation and does not perfectly represent real driver behaviour.
