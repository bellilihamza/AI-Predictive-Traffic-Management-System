# Backend API and live dashboard

FastAPI app in `backend/app/` (spec §51–52), Next.js dashboard in `frontend/` (spec §45–50).
All data is **synthetic / simulated** (SUMO).

## Run

```powershell
pip install -r requirements.txt               # includes fastapi + uvicorn
uvicorn backend.app.main:app --port 8000      # API docs: http://localhost:8000/docs
cd frontend; npm install; npm run dev         # dashboard: http://localhost:3000
```

The forecaster (`python -m src.prediction.train`) and the RL extras are optional: controllers that need
them are listed as unavailable, with the reason, until they are installed/trained.

## Access control

Actions change the simulation: start / stop a run (`POST /api/simulations/run`, `/stop`), change its
speed (`/speed`), switch the controller (`/api/controllers/{name}/activate`), register an emergency
vehicle (`/api/emergency/register`). Implemented in `backend/app/security.py`.

* **No token set (default, local use):** actions are accepted only from the server's own machine
  (loopback clients); anything else gets `403`. Reads stay open. The dashboard and the Playwright
  tests on the same machine work unchanged.
* **Token set:** put a random token of at least 16 characters in the environment variable named
  by `dashboard.api_token_env` (default `TRAFFIC_API_TOKEN`) before starting the API. Every
  action, from any client, then needs `Authorization: Bearer <token>`; otherwise `401`. The
  dashboard has a 🔑 field in the header for it, kept for the browser tab only (sessionStorage).

  ```powershell
  $env:TRAFFIC_API_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(24))"
  uvicorn backend.app.main:app --port 8000
  ```
* **`dashboard.protect_reads: true`:** reads need the token too (or a local client without a token).
  The live WebSocket then takes it as `?token=`, because browsers cannot set WebSocket headers.
* `/api/health` is always open.
* Refused requests are logged with path, client and status, never with the token.
* A token over plain HTTP can be read on the network: serve the API behind HTTPS before exposing it
  beyond this machine.

Not in place: user accounts and roles, rate limiting, HTTPS (use a reverse proxy).

## Live simulation

One simulation runs at a time in a background thread of the API process (`backend/app/services/live.py`),
built on `SimulationSession` (`src/simulation/session.py`). All SUMO calls happen in that thread; the
API only reads snapshots and posts requests that the thread applies between steps.

* **Start** a named scenario or a synthetic day, optionally from a clock time (`start_time`), at a
  given speed (simulated seconds per wall second, `0` = as fast as possible), on a network
  (`network`: `single` by default, or `grid`). `gui: true` also opens sumo-gui (local machine only).
  Emergency scenarios (`configs/emergency.yaml`) are listed with `"emergency": true`;
  `emergency_priority: false` runs without priority (vehicles are still tracked).
* **Switch controller** while running: the new controller takes over at the next step; the
  `SafetyLayer` and its phase timers are kept, so a switch cannot shorten a green below the minimum or
  skip yellow / all-red (tested in `tests/simulation/test_end_to_end.py`).
* The forecaster runs alongside every controller when a trained model exists, so forecasts and
  alerts are shown even for controllers that do not use them.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | liveness |
| GET | `/api/networks` | available networks (`single`, `grid`, …) |
| GET | `/api/network?name=grid` | topology for drawing: junction and entry positions (SUMO metres), internal links |
| GET | `/api/intersections?network=`, `/api/intersections/{id}?network=` | intersection layout and signal limits |
| GET | `/api/simulations?network=` | run status, the network's scenarios, stored days (with train/val/test split), controllers and availability on that network |
| POST | `/api/simulations/run` | start: `{"controller", "network"?, "scenario" \| "day", "start_time"?, "duration"?, "seed"?, "speed"?, "gui"?}` |
| POST | `/api/simulations/stop` | stop the run |
| POST | `/api/simulations/speed` | `{"speed": 30}` |
| POST | `/api/controllers/{type}/activate` | hand the running simulation to another controller |
| GET | `/api/traffic/current` | latest snapshot (see below); 404 before the first step |
| GET | `/api/traffic/recent?seconds=300` | per-second queue/wait/vehicles per approach for charts |
| GET | `/api/traffic/history?network=` | stored days; `?run=HIST-2026-03-30` (`&intersection=C` on a network) → per-minute arrivals/queue/vehicles of one junction + offline forecast vs actual + injected incidents |
| GET | `/api/predictions` | latest forecast and congestion alerts |
| GET | `/api/signals` | current phase, explained decision, recent explained signal changes |
| GET | `/api/metrics` | running metrics of the live run |
| GET | `/api/emergency/active` | emergency vehicles with an unfinished green corridor in the live run |
| GET | `/api/emergency/vehicles`, `/api/emergency/corridors`, `/api/emergency/events?limit=` | all emergency vehicles, corridors (junction plans and states) and the event log of the live run |
| GET | `/api/emergency/{vehicle_id}` | one vehicle with its corridor and events |
| POST | `/api/emergency/register` | `{"type", "origin", "destination"}`: dispatch an emergency vehicle into the running simulation (it is then detected and prioritised like any other; no endpoint sets a signal) |
| GET | `/api/experiments` | day evaluations (`experiments/day_evaluation/*/runs.csv`) and scenario comparisons |
| GET | `/api/models` | prediction and RL model metadata |
| WS | `/ws/live` | `status` message on connect and when a run ends; `snapshot` messages (≤ 10/s) |

## Snapshot message

```json
{
  "type": "snapshot", "run_id": "LIVE-…", "controller": "predictive",
  "sim_time": 4800.0, "timestamp": "2026-03-30T07:20:00", "done": false,
  "directions": {"north": {"vehicle_count": 12, "queue_length": 5, "density": 0.15, "average_speed": 22.4,
                           "waiting_time": 8.1, "stopped_vehicles": 5, "throughput": 0, "arrivals": 1,
                           "time_since_green": 14.0}, "south": {…}, "east": {…}, "west": {…}},
  "signal": {"phase": "EW_GREEN", "time_in_phase": 12.0, "min_green": 10, "max_green": 60,
             "yellow": 3, "all_red": 1, "time_remaining": null},
  "decision": {"headline": "Holding EAST/WEST green: served pressure 6.1 vs waiting pressure 5.2.",
               "facts": ["queue on red side: 5 veh", "…"], "rule": "pressure"},
  "recent_actions": [{"sim_time": …, "phase": "NS_YELLOW", "previous_duration": 22.0, "action": "controller",
                      "controller_type": "predictive", "explanation": {"headline": "…", "facts": […]}}],
  "prediction": {"created_at": "2026-03-30T07:20:00", "model_version": "random_forest_v1", "warmup": false,
                 "horizons": {"5": {"north": {"arrivals": 61.2, "vehicle_count": 9.8, "queue": 2.1}, …}, "15": {…}}},
  "alerts": [{"direction": "north", "risk": "high", "horizon_min": 5, "expected_time": "…",
              "predicted_arrivals_per_min": 18.4, "confidence": "not available (model not calibrated)",
              "message": "Predicted high congestion on NORTH within 5 min (18.4 veh/min expected)"}],
  "metrics": {"avg_queue_length": 3.1, "max_queue_length": 14, "…": "…"},
  "data_label": "synthetic/simulated"
}
```

`time_remaining` is only known for fixed-time plans and yellow; sensing controllers decide every second.

On a network the snapshot also has `"network": "grid"` and `"intersections": {"A": {...}, …}` with,
per junction, `intersection_id`, `controller`, `directions`, `signal`, `decision`, `prediction` and
`alerts`; the top-level junction fields are those of the first junction. `recent_actions` carry
`intersection_id`, `metrics` sum queues over junctions (plus `avg_queue_<id>`), and
`/api/traffic/recent` keys are prefixed with the junction (`"C.north_queue"`, `"C.total_queue"`).

Every snapshot also carries `emergency` (vehicles with their corridors, the newest events with clock
times, `priority_enabled`) and, per junction, `emergency_status` (vehicle, state, ETA, movement, reason).

## Explanations and alerts

* `src/control/explain.py` turns each controller's decision reason into a sentence plus facts
  (spec §50): pressure comparison, minimum/maximum green, fairness limit, fixed plan, RL policy
  probability, and the forecast used by the predictive controller.
* `src/traffic/alerts.py` raises an alert when the forecast arrivals per minute on an approach reach
  `dashboard.alerts.medium` / `high` (configurable, default 12 / 18 veh/min). Alerts carry the risk level,
  expected time and predicted values. **No confidence is shown**: the models are not calibrated (spec §49).

## Dashboard pages

* **Live**: run controls (traffic source, start time, controller, speed, start/stop, switch), intersection
  diagram with queues and signal heads, current phase, congestion alerts, "why the lights are doing this"
  explanation feed, running metrics, per-approach cards, queue chart, forecast table. With the
  **network** selector set to `2×2 grid`, a network diagram (every junction's signal per approach,
  queues, vehicles on each link) and a junction table come first; clicking a junction shows all the
  panels above for that junction. RL controllers are listed as unavailable on the grid. The
  **emergency** section shows active emergency vehicles (priority, ETA, route with each junction's
  corridor state), the emergency event log and a dispatch form; the network diagram draws the green
  corridor.
* **History**: any stored day (and, on a network, any junction) with its split (train / validation / test). Forecast vs actual arrivals per
  approach (recomputed offline; in-sample on train/validation days, as the page states), incidents
  shaded, and queues over the day.
* **Experiments**: controller comparisons from `scripts/evaluate_days.py` (bar chart + full table).

Screenshots from the Playwright smoke test (`frontend/e2e/smoke.spec.ts`): `docs/screenshots/` (`live.png`, `network.png`, `emergency.png`, `history.png`, `experiments.png`).

## Tests

* `backend/tests/test_auth.py`: access control: without a token, actions only from loopback; with a token,
  every action needs it (wrong token, missing scheme, local clients too); reads open unless
  `protect_reads`; WebSocket token; short tokens refused; the token never logged.
* `backend/tests/test_api.py`: endpoints, validation, a live run over the API and the WebSocket,
  controller switch with a legal signal sequence, error reporting, network topology/options and a live
  grid run with legal sequences at every junction.
* `frontend`: `npm run lint`, `npm run build`, `npm run test:e2e` (Playwright: Live run + switch + stop,
  grid network view + junction selection, emergency dispatch and green corridor on the grid, History,
  Experiments).
