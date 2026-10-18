# 🚦 AI Predictive Traffic Management System (`PredictiveTrafficAI`)

An AI traffic-light system that learns historical traffic patterns, predicts
congestion and adjusts signal timing proactively, within safety and fairness
constraints. The full specification is in [`PROJECT_SPEC.md`](PROJECT_SPEC.md).

**Continuing development?** Start with [`docs/PROJECT_HANDOFF.md`](docs/PROJECT_HANDOFF.md): current status,
where work stopped, local setup and optional next work.

The project is built in milestones (spec §0, §88–92a). **Current status: all six milestones complete; milestone 4 (vision) with limitations, and milestone 6 in simulation only.**

| Milestone | Content | Status |
|---|---|---|
| 1 | SUMO intersection + TraCI + `TrafficState` + fixed & adaptive controllers + safety layer + metrics | ✅ done |
| 2 | Tuned fixed baseline + synthetic history (SQLite) + prediction models + predictive controller | ✅ done |
| 3 | PPO controllers (`rl`, `rl_pred`) behind the safety layer + comparison | ✅ done |
| 4 | YOLO + tracking → `TrafficState` from video | ✅ done, with limitations: accuracy measured on one labelled minute only (real AI City cam_5 sample: 82 of 96 vehicles counted, error 24 = 25.0 %, RMSE 0.59; our simplified measure, not the official AI City score); cam_7, cam_5 dawn / rain and 5 more daytime minutes of cam_5 checked for plausibility only (no ground truth, no accuracy claim); known misses at the east signal pole and in the far north queue (`docs/vision.md` §6) |
| 5 | Dashboard + API ✅ · 2×2 multi-intersection grid with coordination and neighbour features ✅ · LSTM/GRU prediction ✅ (ties the random forest on synthetic demand) · multi-agent RL ✅ (shared policy on the grid; does not beat adaptive) | ✅ done |
| 6 | Emergency vehicle priority & green corridors (ambulance, fire truck, police) through the safety layer, single intersection and grid | ✅ done in simulation (emergency-aware RL and camera detection: not done) |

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

# Dashboard: API (terminal 1) + web app (terminal 2), then open http://localhost:3000
uvicorn backend.app.main:app --port 8000
cd frontend; npm install; npm run dev

# Milestone 2 pipeline
python scripts/generate_history.py --weeks 5 --workers 4      # ~4 min, synthetic history -> datasets/traffic.db
python -m src.prediction.train                                # trains and versions the forecast model
python scripts/evaluate_days.py --split test --controllers fixed fixed_tuned adaptive predictive

# 2x2 grid network (every script takes --network grid)
python -m src.simulation.scenario_runner --network grid --controller fixed_coordinated --scenario grid_peak --gui
python scripts/generate_history.py --network grid --weeks 5 --workers 4  # -> datasets/traffic_grid.db
python -m src.prediction.train --network grid                             # with neighbour features
```

Linux / CI: `pip install -r requirements-dev.txt -c requirements-lock.txt` (bundles SUMO via `eclipse-sumo`;
`requirements-lock.txt` pins the exact versions behind the documented results). GitHub Actions
(`.github/workflows/ci.yml`) runs the tests and the dashboard lint / build / production audit on every push.
See [`docs/setup.md`](docs/setup.md) for details.

`--gui` opens `sumo-gui` zoomed on the junction(s), with the "real world" scheme (car shapes, lane
arrows), a green background and varied car colours (`src/simulation/gui_view.py`, `sumo/gui/view.xml`).
Display only: GUI and headless runs give the same results.

## What milestone 1 contains

```text
SUMO ─TraCI─► TraciAdapter ─► TrafficState ─► Controller ─► SafetyLayer ─► TraciAdapter ─► SUMO
                                                   (fixed | adaptive)    (yellow, all-red,
                                                                          min/max green)
```

* **SUMO network**: one 4-arm signalised intersection, 300 m approaches, 2 lanes each, 50 km/h.
* **6 synthetic scenarios**: normal, morning_peak, evening_peak, weekend, abnormal (sudden north surge), asymmetric.
* **`TrafficState`**: the common abstraction produced by SUMO and, since milestone 4, by the vision pipeline from video.
* **Controllers**: `FixedTimeController` (30 s / 30 s) and `AdaptiveController` (queue + waiting time + density pressure, hysteresis, starvation guard).
* **Safety layer**: every signal change goes GREEN → YELLOW (3 s) → ALL_RED (1 s) → GREEN; min green 10 s, max green 60 s.
* **Metrics**: waiting time, queue length (avg / max), travel time, stops, throughput, fuel, CO₂, fairness (Jain index over per-direction waits).
* **Reproducible experiments**: experiment IDs, seeds, full parameter dump, per-step time series and an explained signal-action log.

Milestone 2 adds:

* **`fixed_tuned`**: Webster fixed-time plans from expected demand (a fair baseline), hourly on full days.
* **Synthetic history**: 5 simulated weeks of calendar-driven demand with noise and random incidents,
  stored per minute in SQLite (`scripts/generate_history.py`, `src/database/`).
* **Prediction** (`src/prediction/`): persistence, historical average, ridge and random forest
  forecasting arrivals, vehicle count and queue 5 and 15 minutes ahead; chronological split, versioned models.
* **`PredictiveController`**: adaptive rules plus the forecast; weight tuned on validation days only.
* **libsumo backend**: ~20× faster headless simulations with identical results.

Results in short (synthetic SUMO demand):
* both sensing controllers beat both fixed-time plans clearly (about 30–40 % lower wait);
* in a pre-registered confirmation on 28 fresh days, prediction lowered the average wait against
  reactive control by 2.9 % on the single intersection (95 % paired interval −4.4 % … −1.3 %), and by
  3.7 % on a second set of 28 fresh days (−5.3 % … −2.0 %);
* it made no practical difference on the 2×2 grid, and made things worse under 1.5× demand;
* it costs fairness: the worst-served direction waits longer (6–9 % in the first confirmation; 12 % on
  the grid in the second);
* a tuned variant meant to remove that cost (`i1_surge`) was **not** confirmed: on fresh days it performed
  like reactive control.

See [`docs/evidence.md`](docs/evidence.md) §8a–8b. See [`docs/experiments.md`](docs/experiments.md) for all numbers and caveats,
[`docs/ai.md`](docs/ai.md) for the data and models, and [`docs/architecture.md`](docs/architecture.md)
for the design.

Milestone 3 adds an optional RL layer (`pip install -r requirements-rl.txt`): a gymnasium
SUMO environment, PPO policies (with and without forecasts) that only propose KEEP / SWITCH
through the same safety layer, and their comparison. On the synthetic test week the policies
win in regular busy periods but lose overall to the adaptive controller, mainly because they
handle rare traffic surges poorly. See [`docs/rl.md`](docs/rl.md).

The **dashboard** (FastAPI backend + Next.js) runs a live simulation you can start, speed up and
hand to another controller, and shows the intersection, signal phase, per-approach traffic,
forecasts, congestion alerts and a plain-language explanation of every signal change, plus stored
history (forecast vs actual) and experiment results. Actions are accepted from the server's own machine
only, unless an API token is set (`TRAFFIC_API_TOKEN`); see [`docs/api.md`](docs/api.md), "Access control".

The **2×2 grid** (four signalised junctions, 300 m links) runs every non-RL controller with one
instance per junction, adds `fixed_coordinated` (common cycle + green-wave offsets) and a forecaster
with upstream (neighbour) features. On the synthetic grid, knowing upstream traffic barely improves
forecasts (≈ 1–2 % lower arrival error on internal links, see [`docs/ai.md`](docs/ai.md) §9).
On the grid's test week the per-junction sensing controllers again beat both fixed-time plans by
≈ 30 % average wait; coordination improves fixed time by only 3 % over whole days, and forecasts
(with or without neighbour features) do not change the result
([`docs/experiments.md`](docs/experiments.md) §5). The dashboard shows the network and lets you
inspect each junction.

**Vision (milestone 4)** (`pip install -r requirements-vision.txt`): recorded video → YOLO →
ByteTrack → hand-drawn approach zones → the same `TrafficState` (source `CAMERA`), with AI City
Challenge-style vehicle counting per movement. The real signal in a video is not observed, so a
controller runs in advisory *shadow mode* on the camera stream. Two AI City 2021 Track 1 cameras
are configured (`configs/cameras/aicity21_*.yaml`). On the real cam_5 1-minute ground-truth sample
it counts 82 of 96 vehicles, with a 25.0 % per-movement error, on a laptop CPU at about 4–12 frames/s
depending on machine load; trucks
and some lanes are still missed. See [`docs/vision.md`](docs/vision.md) §6 for the results and failure cases.

**Emergency priority (milestone 6)**: ambulances, fire trucks and police vehicles get a proactive
green corridor. The system predicts each vehicle's arrival at every junction on its route, prepares
them before it arrives (A → B → D on the grid), requests changes only through the existing safety
layer (yellow and all-red always kept), releases priority when the vehicle has passed and lets the
normal controller recover the held queues. It wraps every controller, fixed to RL. In paired
experiments emergency delay falls from 8–24 s to 1–7 s in most scenarios, at a cost for normal
traffic between −4 % and +8 % average wait. See [`docs/emergency.md`](docs/emergency.md) and
[`docs/experiments.md`](docs/experiments.md) §6.

```powershell
python scripts/generate_scenarios.py --emergency
python -m src.simulation.scenario_runner --controller predictive --scenario ambulance_single --gui
python scripts/evaluate_emergency.py --controllers predictive adaptive --seeds 5
```

![Live dashboard](docs/screenshots/live.png)

![Network view](docs/screenshots/network.png)

![Emergency green corridor](docs/screenshots/emergency.png)

## Repository layout

```text
configs/            default.yaml (all parameters), scenarios.yaml (synthetic demand), networks/grid.yaml, emergency.yaml
sumo/               networks/, traffic_lights/, scenarios/ (*.rou.xml), configurations/ (*.sumocfg)
backend/            FastAPI app: live simulation service, REST + WebSocket API (docs/api.md)
frontend/           Next.js + TypeScript + Tailwind + Recharts dashboard
scripts/            build_network.py, generate_scenarios.py, compare_controllers.py,
                    generate_history.py, evaluate_days.py
src/traffic/        TrafficState, feature maths, per-step metrics, minute aggregation, TrafficPrediction
src/simulation/     SUMO client (traci/libsumo), TraCI adapter, session/runner, demand (+ network OD demand), history
src/control/        controller interface, safety layer, fixed / Webster / coordinated, adaptive, predictive controllers
src/control/rl/     RL observation/reward, gymnasium environment, PPO training, RLController
src/emergency/      emergency vehicle model and EmergencyPriorityManager (green corridors)
src/vision/         video -> YOLO + ByteTrack -> approach zones -> TrafficState (optional extras)
src/database/       SQLAlchemy models and repository (SQLite by default)
src/prediction/     features, models, training, evaluation, model registry, online predictor
src/evaluation/     trip metrics, fairness, window metrics, comparison reports
models/prediction/  trained model metadata and reports (binaries git-ignored, reproducible)
models/rl/          trained PPO policies (small, committed) with metadata and learning curves
tests/              unit/, integration/ (TraCI), simulation/ (end-to-end)
experiments/        run outputs (per-run folders git-ignored) and comparison summaries
docs/               architecture, setup, ai, rl, experiments, api, vision, emergency (+ screenshots)
```

## Data and claims

All traffic data in this repository is **synthetic / simulated** (SUMO).
Results are produced by the scripts in this repository; none are invented.
[`docs/evidence.md`](docs/evidence.md) traces every documented number to its source run, with paired
confidence intervals (`python scripts/paired_stats.py`), and lists what must not be claimed.
SUMO is a simulation and does not perfectly represent real traffic; this is an
experimental research system and must not control real traffic lights.
