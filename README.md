# 🚦 AI Predictive Traffic Management System (`PredictiveTrafficAI`)

An AI traffic-light system that learns historical traffic patterns, predicts
congestion and adjusts signal timing proactively, within safety and fairness
constraints. The full specification is in [`PROJECT_SPEC.md`](PROJECT_SPEC.md).

The project is built in milestones (spec §88–92). **Current status: milestone 1 complete.**

| Milestone | Content | Status |
|---|---|---|
| 1 | SUMO intersection + TraCI + `TrafficState` + fixed & adaptive controllers + safety layer + metrics | ✅ done |
| 2 | Historical data + prediction model + predictive controller | not started |
| 3 | RL controller + comparison | not started |
| 4 | YOLO + tracking → `TrafficState` from video | not started |
| 5 | Dashboard + multi-intersection + advanced prediction | not started |

## Quick start

Windows (PowerShell), with SUMO installed from <https://sumo.dlr.de/docs/Downloads.php>:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt pytest

# Watch Python drive the traffic lights in SUMO-GUI
python -m src.simulation.scenario_runner --controller adaptive --scenario morning_peak --gui

# Run the tests
python -m pytest
```

Linux / CI: `pip install -r requirements-dev.txt` (bundles SUMO via `eclipse-sumo`).
See [`docs/setup.md`](docs/setup.md) for details.

## What milestone 1 contains

```text
SUMO ─TraCI─► TraciAdapter ─► TrafficState ─► Controller ─► SafetyLayer ─► TraciAdapter ─► SUMO
                                                   (fixed | adaptive)    (yellow, all-red,
                                                                          min/max green)
```

* **SUMO network**: one 4-arm signalised intersection, 300 m approaches, 2 lanes each, 50 km/h.
* **6 synthetic scenarios**: normal, morning_peak, evening_peak, weekend, abnormal (sudden north surge), asymmetric.
* **`TrafficState`**: the common abstraction that SUMO produces today and the vision pipeline will produce later.
* **Controllers**: `FixedTimeController` (30 s / 30 s) and `AdaptiveController` (queue + waiting time + density pressure, hysteresis, starvation guard).
* **Safety layer**: every signal change goes GREEN → YELLOW (3 s) → ALL_RED (1 s) → GREEN; min green 10 s, max green 60 s.
* **Metrics**: waiting time, queue length (avg / max), travel time, stops, throughput, fuel, CO₂, fairness (Jain index over per-direction waits).
* **Reproducible experiments**: experiment IDs, seeds, full parameter dump, per-step time series and an explained signal-action log.

See [`docs/architecture.md`](docs/architecture.md) for the design and
[`docs/experiments.md`](docs/experiments.md) for the measured fixed-vs-adaptive results.

## Repository layout

```text
configs/            default.yaml (all parameters), scenarios.yaml (synthetic demand)
sumo/               networks/, traffic_lights/, scenarios/ (*.rou.xml), configurations/ (*.sumocfg)
scripts/            build_network.py, generate_scenarios.py, compare_controllers.py
src/traffic/        TrafficState, feature maths, per-step metrics
src/simulation/     SUMO client, TraCI adapter, scenario runner
src/control/        controller interface, safety layer, fixed and adaptive controllers
src/evaluation/     trip metrics, fairness, comparison reports
tests/              unit/, integration/ (TraCI), simulation/ (end-to-end)
experiments/        run outputs (per-run folders git-ignored) and comparison summaries
docs/               architecture, setup, experiments
```

## Data and claims

All traffic data in this repository is **synthetic / simulated** (SUMO).
Results are produced by the scripts in this repository; none are invented.
SUMO is a simulation and does not perfectly represent real traffic; this is an
experimental research system and must not control real traffic lights.
