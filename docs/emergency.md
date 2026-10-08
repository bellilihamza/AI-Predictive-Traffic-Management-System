# Emergency vehicle priority and green corridors (milestone 6)

Ambulances, fire trucks and police vehicles get a **proactive, safe green corridor**: the system
knows each vehicle's route and speed, predicts when it will reach every signalised junction ahead,
prepares those junctions before it arrives, releases priority once it has passed, and hands control
back to the normal controller, which then serves the traffic that was held. It is an extra decision
layer around the existing controllers, not a second signal system: every change still goes through
the same `SafetyLayer`. All data is **synthetic / simulated** (SUMO).

## 1. Where it sits

```text
                       TrafficState (per junction)              emergency observations
                                │                               (SUMO now; camera later)
              ┌─────────────────┴───────────────┐                         │
              ▼                                 │                         ▼
   normal controller.decide()                   │          EmergencyPriorityManager.update()
   fixed · fixed_tuned · coordinated ·          │          vehicles, routes, ETA per junction,
   adaptive · predictive · rl · rl_pred         │          corridor state machine, event log
              │  ControlDecision KEEP / SWITCH  │                         │
              └──────────────► EmergencyPriorityManager.arbitrate() ◄─────┘
                               normal decision unchanged, or an emergency KEEP / SWITCH
                                                │
                                                ▼
                                 SafetyLayer.update()   ← authoritative: min green, yellow 3 s,
                                                │          all-red 1 s, legal transitions
                                                ▼
                                 TraciAdapter.apply_signal() ─► SUMO
```

In code (`src/simulation/session.py`, one step):

```python
manager.update(now, source.observations(now))          # once per step, whole network
decision = node.controller.decide(state, prediction)   # unchanged controllers
decision = manager.arbitrate(node.id, state, decision, now)
update = node.safety.update(now, decision)              # the only place a signal changes
```

The same session runs the batch experiments and the live dashboard, so both use exactly this path.

## 2. Data model (`src/emergency/models.py`)

| Object | Content |
|---|---|
| `EmergencyVehicleObservation` | Source-agnostic input: id, type, speed, position, edge, lane, route, destination, confidence, source, and `upcoming`: the signalised junctions still ahead with the approach used and the distance to each stop line. |
| `EmergencyVehicle` | Tracked vehicle: + priority level, status (`detected`, `approaching`, `at_intersection`, `passing`, `completed`, `lost`), detection time, ETA per junction. |
| `GreenCorridor` | One per vehicle: state and an ordered `JunctionPlan` per junction (approach, phase group, ETA, `PLANNED → PREPARING → ACTIVE → PASSED / CANCELLED`, stops, predicted vs actual arrival). |
| `EmergencyEvent` | Log entry: time, kind (`detected`, `planned`, `preparing`, `active`, `conflict`, `passed`, `released`, `recovery`, `completed`, `cancelled`), junction, ETA, phase, message, details. |

Types are not separate controllers: `ambulance`, `fire_truck` and `police` differ only by their
configured **priority level** (`configs/default.yaml: emergency.priority`, 100 / 100 / 80). A new
type needs a priority entry and a SUMO vType prefix, nothing else.

## 3. Corridor state machine

```text
NONE ─► DETECTED ─► PLANNING ─► PREPARING ─► ACTIVE ─► PASSING ─► COMPLETED
                                                  └──────────────► CANCELLED (vehicle lost before passing)
```

* **DETECTED / PLANNING**: the vehicle appears; its route is turned into the list of junctions
  ahead (`A → B → D`).
* **PREPARING**: a junction whose ETA is below `prepare_horizon_s` (60 s) is prepared; downstream
  junctions are prepared at the same time as the first one, not one after the other.
* **ACTIVE**: priority is in force at a junction (green held, or the switch requested).
* **PASSED** (per junction) when the junction is no longer ahead of the vehicle; priority there is
  released immediately. **PASSING** after the last junction, **COMPLETED** when the vehicle arrives.
* **CANCELLED** when a vehicle disappears for `lost_after_s` (5 s) before passing its junctions;
  every junction it held is released.

## 4. Decision per junction (`EmergencyPriorityManager.arbitrate`)

ETA = distance to the stop line / max(current speed, `min_planning_speed_ms`), recomputed every
second from SUMO's knowledge of the vehicle (route, position on the route, speed). The needed phase
group is the group of the approach the vehicle arrives on.

| Situation | Proposal |
|---|---|
| No vehicle within the horizon | the normal controller's decision, **unchanged** |
| Needed group green, ETA ≤ return time (switch lead + min green + yellow + all-red = 29 s) | KEEP with `emergency_hold`: veto a switch away that could not come back in time |
| Needed group green, vehicle further away | normal decision (the controller may cycle and return) |
| Other group green, ETA ≤ switch lead (15 s) + minimum green still to run | SWITCH towards the vehicle |
| Yellow / all-red | normal decision; the SafetyLayer completes the change |
| Several vehicles | highest score `priority / (1 + ETA / 30 s)`, then lower ETA, wins; vehicles needing the same group are served together; a conflicting loser is queued (it wins once the winner has passed) and the conflict is logged with both scores. A plan already ACTIVE keeps its junction until its vehicle passes (no flip-flopping). |

The switch lead (yellow + all-red + time for the queue in front of the vehicle to start moving) is
why priority is requested **before** the vehicle arrives: the system acts on the predicted arrival,
not on the vehicle being already at the stop line.

## 5. Safety

The `SafetyLayer` stays the only component that changes a signal. An emergency proposal is an
ordinary `ControlDecision`, so:

* a switch requested before the minimum green has elapsed is deferred;
* every change goes GREEN → YELLOW (3 s) → ALL_RED (1 s) → GREEN of the other group; there is no
  path to two conflicting greens;
* the safety layer may delay priority, never the opposite.

One bounded extension: while a decision carries `emergency_hold`, the forced end of a green moves
from `max_green` (60 s) to `signal.priority_max_green` (90 s, validated ≥ max_green), so a green is
not cut by the fairness limit seconds before the vehicle arrives. Unit tests check that emergency
requests cannot skip yellow or all-red, cannot shorten minimum green, never produce GREEN → GREEN,
and that a hold ends at 90 s.

## 6. Recovery and fairness

Priority is released at each junction as soon as the vehicle has passed it; nothing is reset. The
manager records every priority window (start, end, the group held red, its queue at the start and at
release, and when that queue fell back to its starting level). With `recovery_compensation`, if the
approaches held red have waited longer than `recovery_wait_threshold_s` (30 s), the manager requests
their service once (a normal SWITCH through the safety layer) and then hands control back. After
that the normal controller decides as before: the adaptive and predictive controllers see the
accumulated queues and waiting times in the `TrafficState` and serve them; the fixed-time plan
simply continues its cycle.

## 7. Interaction with prediction and RL

* **Prediction**: forecasts keep running during an emergency and feed the predictive controller as
  usual. During the vehicle's approach the emergency proposal overrides normal optimisation at the
  affected junction only; other junctions and the time after release are fully predictive control.
  The emergency ETA itself is a short-term prediction of the vehicle's arrival; its error is measured
  (`ev_eta_abs_error`).
* **RL**: `rl` and `rl_pred` run unchanged behind the layer (RL proposes, the manager may replace,
  the safety layer validates). The policies were not retrained and never see emergency vehicles.
  Emergency-aware RL (observation: presence, type, priority, ETA, approach; reward: emergency delay
  against normal-traffic disruption) is documented as future work, not implemented.

## 8. SUMO integration

* `src/simulation/emergency_source.py`: `SumoEmergencySource` reads, every step, the vehicles whose
  vType id starts with a configured prefix, their route, `getRouteIndex`, lane position and speed,
  and computes the junctions ahead (route edges that are an approach of a network intersection) with
  distances from lane lengths. It works on the single intersection and on the grid.
* Vehicle types (`EMERGENCY_VTYPES`): `vClass="emergency"`, SUMO GUI shapes, speed factor 1.1–1.2.
  SUMO's `bluelight` device is **not** used: it lets vehicles drive through red lights, which would
  hide what the corridor does. Without it, emergency vehicles obey signals like everyone else, so
  every second they gain comes from this project's priority logic.
* `dispatch()` inserts a vehicle into a running simulation (used by `POST /api/emergency/register`).

### Scenarios (`configs/emergency.yaml`)

Each scenario reuses an existing base demand route file and adds a small emergency-vehicle file
(`sumo/scenarios/emergency/<name>.ev.rou.xml`), generated by
`python scripts/generate_scenarios.py --emergency`:

| Scenario | Network | Base demand | Vehicles |
|---|---|---|---|
| `ambulance_single` | single | normal | ambulance N → S |
| `firetruck_single` | single | morning_peak | fire truck E → W |
| `police_single` | single | evening_peak | police W → E |
| `emergency_during_peak` | single | morning_peak | ambulance S → N (light approach vs heavy north) |
| `emergency_during_congestion` | single | evening_peak | ambulance N → S |
| `emergency_severe_congestion` | single | severe_congestion | ambulance S → N |
| `multiple_emergency` | single | normal | ambulance N → S + fire truck E → W, same time |
| `emergency_multi_intersection` | grid | grid_normal | ambulance wA → A → B → D → sD |
| `multiple_emergency_grid` | grid | grid_normal | ambulance (as above) + police nB → B → D → sD |

```powershell
python -m src.simulation.scenario_runner --controller predictive --scenario ambulance_single --gui
python -m src.simulation.scenario_runner --controller predictive --scenario ambulance_single --no-emergency
python -m src.simulation.scenario_runner --network grid --controller adaptive --scenario emergency_multi_intersection --gui
```

## 9. Metrics and experiments

`src/evaluation/emergency.py`; normal-traffic metrics exclude emergency vehicles.

| Group | Metrics |
|---|---|
| Emergency vehicle | travel time, delay (SUMO `timeLoss`), waiting time, stops, stops at signalised junctions, corridor success rate (junctions passed without stopping), ETA error |
| Normal traffic | average wait, queue, travel time, throughput, maximum wait, Jain fairness, worst-approach wait; whole run and the 5 minutes after the emergency departure |
| Recovery | priority windows and seconds, queue held at release, queue recovery time |

Runs without priority still track the vehicles (observe-only manager), so both arms of a comparison
have the same emergency metrics. `scripts/evaluate_emergency.py` runs experiments A–J with paired
seeds; results and discussion: `docs/experiments.md` §6. In short: emergency delay falls from
8–24 s to 1–7 s in most experiments and junction stops mostly disappear; normal traffic changes by
−4 % to +3 % over a run in most cases but up to +7.6 % in the evening peak, and up to +12 % in the
five minutes around the emergency.

## 10. Storage, API, dashboard

* Database: `emergency_vehicles` (vehicle, type, priority, status, route, corridor, metrics) and
  `emergency_events` (every decision and transition with time, junction, ETA, phase and reason);
  priority-triggered signal changes stay in `signal_actions` (reason rule `emergency_priority`).
  Stored together with a run (`store_result`).
* API (`docs/api.md`): `GET /api/emergency/active`, `/vehicles`, `/events`, `/corridors`,
  `/api/emergency/{vehicle_id}`, and `POST /api/emergency/register`, which dispatches a vehicle into
  the running simulation. There is deliberately no endpoint that sets a signal.
* Dashboard: emergency panel (vehicle, priority, ETA, route with per-junction state, status),
  event log with clock times, dispatch form, emergency status in the signal card and junction table,
  green corridor drawn on the network diagram (`docs/screenshots/emergency.png`), and a switch to run
  without priority.

## 11. Real-world detection (not implemented)

`EmergencyVehicleObservation` is also the interface for a future camera source:
camera → YOLO → tracker → **emergency-vehicle classifier** → observation → manager. The COCO-trained
YOLO used in milestone 4 has no ambulance / fire-truck / police classes, so this needs a classifier
trained on suitable data (or V2X / dispatch-centre messages); nothing in this project claims to
detect emergency vehicles from video today.

## 12. Limitations

* Perfect knowledge of the vehicle's position, route and speed (SUMO); real systems have GPS / V2X
  latency and errors.
* One lead time (15 s) for every traffic level: in congestion the queue in front of the vehicle can
  need longer (experiment D).
* Conflicting vehicles at the same junction and moment: one waits (by design).
* Two-phase junctions only (no protected turns, no pedestrian phases to pre-empt).
* RL was not retrained with emergency information.
