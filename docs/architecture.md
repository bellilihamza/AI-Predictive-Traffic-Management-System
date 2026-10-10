# Architecture (milestone 1)

## Closed loop

```text
SUMO (sumo / sumo-gui)
   │  TraCI
   ▼
TraciAdapter.get_traffic_state()        src/simulation/traci_adapter.py
   │  TrafficState                       src/traffic/state.py
   ▼
TrafficController.decide(state)         src/control/{fixed,adaptive}.py
   │  ControlDecision (KEEP / SWITCH + reason)
   ▼
SafetyLayer.update(now, decision)       src/control/safety.py
   │  SignalPhase (validated)
   ▼
TraciAdapter.apply_signal(phase)
   │  setRedYellowGreenState
   ▼
SUMO ──► tripinfo.xml ──► evaluation    src/evaluation/metrics.py
```

`src/simulation/scenario_runner.py` runs this loop once per simulated second.

## Module responsibilities

| Module | Responsibility | May import SUMO? |
|---|---|---|
| `src/traffic/state.py` | `TrafficState`, `IntersectionState`, `DirectionState`, `SignalPhase`, `PhaseGroup`. Validates values. | no |
| `src/traffic/features.py` | Pure feature maths (capacity, density, stopped count, throughput). | no |
| `src/traffic/metrics.py` | Per-step collector of queue/wait statistics from `TrafficState`. | no |
| `src/control/base.py` | `TrafficController` interface, `ControlDecision`. | no |
| `src/control/safety.py` | Signal state machine: GREEN → YELLOW → ALL_RED → GREEN, min/max green. | no |
| `src/control/fixed.py` | Fixed-time baseline. | no |
| `src/control/adaptive.py` | Reactive controller using current queue / waiting time / density, with fairness guard. | no |
| `src/simulation/sumo_client.py` | Locate SUMO, start/close the process, TraCI connection errors. | **yes** |
| `src/simulation/traci_adapter.py` | SUMO → `TrafficState`; `SignalPhase` → SUMO. No control logic. | **yes** |
| `src/simulation/signal_states.py` | Builds red/yellow/green strings from the traffic light's controlled links. | no |
| `src/simulation/scenario_runner.py` | Experiment orchestration and output files. | via adapter |
| `src/evaluation/` | Tripinfo parsing, run metrics, fairness, comparison tables. | no |

Controllers never see SUMO or YOLO objects, only `TrafficState` (spec rule 5),
so the same controllers will later run on camera-derived states.

## TrafficState

Directions are **approaches**: `north` = vehicles coming *from* the north arm.
Per direction:

| Field | Unit | Definition (SUMO source) |
|---|---|---|
| `vehicle_count` | veh | vehicles on the approach's lanes |
| `queue_length` | veh | halted vehicles (speed < 0.1 m/s) on the approach |
| `density` | 0–1 | `vehicle_count / (lane length × lanes / 7.5 m)` |
| `average_speed` | km/h | mean speed of vehicles on the approach (0 when empty) |
| `waiting_time` | s | mean accumulated waiting time of vehicles on the approach (SUMO `--waiting-time-memory`, default 100 s) |
| `stopped_vehicles` | veh | vehicles below the stopped-speed threshold |
| `throughput` | veh | vehicles that left the approach since the previous observation |
| `time_since_green` | s | time since the approach last had green (0 while green) |

## Signal phases and safety

Two phase groups: NS (north + south) and EW (east + west). Left turns are
permissive (`g`, they yield to opposing straight traffic). The SUMO state strings
are derived at start-up from `trafficlight.getControlledLinks`, so no link index
is hard-coded.

The `SafetyLayer` is the only component that changes the signal:

* GREEN can only become the same group's YELLOW.
* YELLOW lasts `yellow` seconds, then ALL_RED for `all_red` seconds, then the other group's GREEN.
* A SWITCH request before `min_green` is deferred; at `max_green` a switch is forced.
* Requests during YELLOW / ALL_RED are ignored.

`validate_sequence()` checks a recorded phase log; the end-to-end tests use it on
every run's `signal_actions.csv`.

## Controllers

**FixedTimeController** — NS 30 s / EW 30 s (configurable, clamped to [min, max] green).
Cycle: 30 + 3 + 1 + 30 + 3 + 1 = 68 s.

**AdaptiveController** — current state only (no prediction). Pressure of a group:

```text
pressure = Σ_approaches ( queue_weight·queue + wait_weight·waiting_time + density_weight·density )
```

After `min_green`, the controller requests a switch when, in this order:

1. the waiting group has no vehicles → keep green (`no_competing_demand`);
2. a waiting approach has been red for ≥ `max_red_wait` s → switch (`fairness_max_red_wait`);
3. waiting pressure > served pressure × `hysteresis` → switch (`pressure`).

`max_green` is enforced by the safety layer regardless. Every decision carries a
`reason` dict (pressures, queues, waits, rule), stored in `signal_actions.csv`
for explainability.

## Configuration

All parameters are in `configs/default.yaml` (timings, weights, approach-edge
mapping, paths) and `configs/scenarios.yaml` (demand). Environment variables
`SUMO_HOME`, `MIN_GREEN`, `MAX_GREEN`, `YELLOW_TIME`, `ALL_RED_TIME`, `LOG_LEVEL`
override the YAML.

## Errors

`src/errors.py` defines `SumoNotFoundError`, `SumoConnectionError`,
`InvalidTrafficStateError`, `InvalidSignalTransitionError`, `ConfigurationError`.
They are raised, never swallowed.

## Milestone 2 additions

```text
SUMO ─► TraciAdapter ─► TrafficState ─┬─► MinuteAggregator ─► SQLite (history)          src/database/
                                      │
                                      └─► TrafficPredictor ─► TrafficPrediction           src/prediction/inference.py
                                            (same features as training)   │
                                      TrafficState + TrafficPrediction ───┴─► PredictiveController ─► SafetyLayer
```

| Module | Responsibility |
|---|---|
| `src/control/webster.py` | Webster cycle/green calculation for the `fixed_tuned` baseline (time-of-day plans). |
| `src/control/predictive.py` | Adaptive rules + `prediction_weight × predicted arrivals/min` per phase group. |
| `src/traffic/aggregation.py` | Per-second `TrafficState` → one-minute rows per approach (source-agnostic). |
| `src/traffic/prediction.py` | `TrafficPrediction`: model-independent forecast object passed to controllers. |
| `src/simulation/demand.py`, `history.py`, `routes.py` | Calendar demand profiles, day files, simulate + store days. |
| `src/database/` | SQLAlchemy models (spec §18 tables + `events`) and repository; SQLite by default. |
| `src/prediction/` | Features/targets, chronological split, models, training, metrics, versioned registry, online predictor. |

`SumoClient` has two backends: `traci` (socket, needed for sumo-gui) and `libsumo`
(in-process, ~20× faster, headless only); `auto` picks libsumo for headless runs when
installed. An integration test checks both produce identical states.

`DirectionState` gained `arrivals` (vehicles entering the approach since the previous
observation), a demand signal that depends much less on the controller than queues do.

The controller interface did not change: `decide(state, prediction=None)`. The
predictive controller receives a `TrafficPrediction`; all other controllers ignore it,
and every controller still goes through the `SafetyLayer`.

## Milestone 3 additions (optional RL layer)

```text
TrafficState (+ TrafficPrediction) ─► build_observation ─► PPO policy ─► KEEP / SWITCH ─► SafetyLayer ─► TraCI
```

| Module | Responsibility |
|---|---|
| `src/control/rl/observation.py` | Observation, reward, decision schedule, observation normaliser (shared by training and deployment; NumPy only). |
| `src/control/rl/environment.py` | `SumoSignalEnv` (gymnasium): episodes on synthetic days, every action through the `SafetyLayer`. |
| `src/control/rl/train.py` | PPO training (stable-baselines3), checkpoint selection on validation days, versioned output in `models/rl/`. |
| `src/control/rl/agent.py` | `RLController`: loads a policy and plugs into the standard controller interface (`rl`, `rl_pred`). |

RL dependencies are imported lazily, so the rest of the project runs without them (spec rule 7).

## Dashboard and API

```text
Next.js dashboard ──HTTP / WebSocket──► FastAPI (backend/app)
                                          ├─ LiveSimulationService ─► SimulationSession (src/simulation/session.py)
                                          │                            └─ same loop as the batch runner
                                          └─ DataService ─► SQLite history, models/, experiments/
```

`SimulationSession` is the closed loop extracted from `run_simulation` (verified to give identical
results), steppable and with a controller hot-swap that keeps the `SafetyLayer`. Decision
explanations (`src/control/explain.py`) and congestion alerts (`src/traffic/alerts.py`) are plain
functions shared by the API and any other consumer. Details: `docs/api.md`.

## Multi-intersection network (2×2 grid)

```text
         nA        nB
          |         |
    wA -- A ------- B -- eB        4 signalised junctions, 300 m links, 2 lanes, 50 km/h
          |         |              8 entry/exit arms (300 m)
    wC -- C ------- D -- eD        configs/networks/grid.yaml
          |         |
         sC        sD
```

A network is a `NetworkConfig` (`src/config.py`): its junctions (each an `IntersectionConfig`
with its own approach → edge mapping), entry arms, link length and default forecast model.
`single` is the original intersection; other networks come from `configs/networks/<name>.yaml`
(`AppConfig.with_network(name)`, `--network` on every script). Edge ids are `<from>_<to>`, so the
junction feeding an internal approach (`NetworkConfig.upstream`) is read off the edge id.

| Module | Responsibility |
|---|---|
| `scripts/build_network.py --network grid` | netconvert + one two-phase `tlLogic` per junction; checks every link maps to an approach. |
| `src/simulation/network_demand.py` | Origin–destination demand between entry arms on fixed shortest paths; expected approach volumes by OD assignment; synthetic calendar days and scenarios for networks. |
| `src/simulation/session.py` | One adapter, safety layer, controller, aggregator and metrics collector **per junction** on one SUMO process. Controllers get their own junction's `TrafficState`; predictors get the whole network state. |
| `src/control/coordination.py` | `fixed_coordinated`: common cycle, per-junction Webster splits, green-wave offsets on the busiest internal corridor. |
| `src/prediction/features.py` | Junction one-hot and upstream (neighbour) features on networks. |

Controllers are unchanged: on a network, `fixed`, `fixed_tuned`, `adaptive` and `predictive` run
one independent instance per junction, each behind its own `SafetyLayer`. The single-intersection RL
policies (`rl`, `rl_pred`) stay single-intersection; on a network, `marl` runs one `RLController`
per junction around one shared multi-agent policy (`ppo_grid`, `docs/rl.md` §7). Single-intersection runs were verified to be
byte-identical before and after the session generalisation.

Each network has its own history database (`datasets/traffic_<network>.db`) and forecast models
(metadata `network` field); loading a model on another network is refused.

## Vision (milestone 4)

```text
recorded video ─► YoloTracker (YOLO + ByteTrack) ─► ZoneMapper ─► TrafficState(source=CAMERA)
                                                                        │
                                       ShadowSignal (controller + SafetyLayer, advisory) ◄┘
```

`src/vision/` is the only code that knows about YOLO, OpenCV or pixels; it produces ordinary
`TrafficState`s, so controllers, `MinuteAggregator` and storage are reused unchanged. Details,
definitions and the shadow mode: `docs/vision.md`.

## Emergency priority (milestone 6)

```text
controller.decide ─► EmergencyPriorityManager.arbitrate ─► SafetyLayer.update ─► SUMO
                            ▲
SumoEmergencySource ─► EmergencyVehicleObservation (route, junctions ahead, distances, speed)
```

`src/emergency/` holds the source-agnostic model (`EmergencyVehicle`, `GreenCorridor`, events) and
the `EmergencyPriorityManager`, which tracks vehicles, predicts their arrival at every junction on
their route, and per junction either passes the controller's decision through unchanged or replaces
it with a KEEP / SWITCH proposal. The `SafetyLayer` stays authoritative (one bounded extension:
`priority_max_green` while a green is held for a vehicle). `SimulationSession` calls the manager for
every controller and network, so batch runs and the live dashboard share it. Details:
`docs/emergency.md`.

## Not in this milestone

Live cameras, a dashboard video view, multi-agent RL on the network, emergency-aware RL training and
camera-based emergency-vehicle detection.
