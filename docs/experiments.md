# Experiments — milestone 1: fixed vs adaptive

> All data is **synthetic / simulated** (SUMO 1.27.1). These results describe this
> simulated intersection only and say nothing yet about real-world traffic.

## Protocol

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

## Results (mean of 3 seeds)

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

## Observations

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

## Limitations

* 3 seeds per scenario, no confidence intervals or significance tests yet.
* One isolated intersection, passenger cars only, no pedestrians, permissive left turns.
* Synthetic demand with stationary rates inside each window.
* Adaptive weights and fixed-time splits are not tuned; a tuned fixed plan is a fairer baseline
  and should be added before drawing conclusions about predictive control.
* SUMO is a simulation and does not perfectly represent real driver behaviour.
