# 🚦 AI Predictive Traffic Management System

## Complete Project Specification for Claude Code

> **Purpose:** This document is the single source of truth for designing, implementing, testing, and documenting the project.
>
> **Target environment:** Windows
>
> **Main idea:** Build an AI-powered traffic management system that does not only react to current congestion, but learns historical traffic patterns, predicts future congestion, and proactively adjusts traffic-light timing while respecting safety and fairness constraints.

---

# 0. Current Implementation Status

> Updated with every milestone. "Done" means implemented, tested and documented in this
> repository; "not done" items are not implemented. All control results are from SUMO simulations
> with synthetic demand; the vision counting results are on real AI City Challenge video.

| Milestone | Content | Status |
|---|---|---|
| 1 | SUMO intersection + TraCI + `TrafficState` + fixed & adaptive controllers + safety layer + metrics | **COMPLETE** |
| 2 | Webster-tuned fixed baseline + synthetic history (SQLite) + prediction models + predictive controller | **COMPLETE** |
| 3 | PPO controllers `rl` and `rl_pred` behind the safety layer + comparison | **COMPLETE** |
| 4 | YOLO + ByteTrack → approach zones → `TrafficState` from recorded video | **COMPLETE, with limitations** — pipeline built and tested. Accuracy is measured on the single labelled 1-minute cam_5 sample only: 82 of 96 vehicles counted, absolute per-movement error 24 (25.0 %), segment RMSE 0.59, `yolo11n` on CPU (AI City 2021 Track 1; our simplified measure, not the official AI City score; `docs/vision.md` §6). The other clips below were checked for plausibility only, without ground truth, and do not establish accuracy. Known failure cases: vehicles missed or occluded at the east signal pole (with inflated east arrivals and id switches) and under-detection in the far north queue. Details: cam_7 (no ground truth) checked for plausibility on 5 minutes: main-road counts plausible, approach measurements unreliable (§6.4); cam_5 dawn / rain (no ground truth): same pattern, 30–34 % of tracks unassigned against 22 % by day (§6.5); 5 more daytime minutes of cam_5 (frames 6900–9900, no ground truth): same pattern, 25 % unassigned (§6.7); cam_5 frames 9901–17 999 reserved as a held-out test (10 windows frozen, labels pending; `docs/vision.md` §6.8) |
| 5 | Dashboard + API; 2×2 multi-intersection grid with coordination and neighbour features | **COMPLETE** — dashboard, API and grid complete; LSTM/GRU prediction done and evaluated (on synthetic demand it matches the random forest and does not beat it, in forecasting and in closed-loop control; `docs/ai.md` §10, `docs/experiments.md` §5.5); multi-agent RL done and evaluated (`marl`: one PPO policy shared by the 4 grid junctions; +3.4 % wait vs adaptive on the test week, highest Jain index but not distinguishable from adaptive; `docs/rl.md` §7, `docs/experiments.md` §5.6). Confidence intervals for every documented comparison: `docs/evidence.md` |
| 6 | Emergency vehicle priority & green corridor (section 99) | **COMPLETE in simulation** — see below |

Milestone 6 in detail:

| Item | Status |
|---|---|
| Ambulance, fire truck, police simulated in SUMO (dedicated vTypes, 9 scenarios incl. the 2×2 grid) | done |
| Generic `EmergencyVehicle` model, configurable priority levels, registration / tracking | done |
| Route identification, upcoming junctions, ETA per junction | done (from SUMO / TraCI) |
| Green corridor planning and state machine (DETECTED … COMPLETED / CANCELLED) | done |
| Priority activation through the existing safety layer; release after passing; recovery | done |
| Multiple vehicles and conflict resolution (logged) | done |
| Works with fixed, Webster, coordinated, adaptive, predictive, RL and RL + prediction | done |
| Emergency and normal-traffic metrics, recovery, experiments A–J (paired seeds) | done (`docs/experiments.md` §6) |
| Database tables, API endpoints, dashboard panel / event log / corridor overlay / dispatch | done |
| Emergency-aware RL (observation / reward with emergency information) | **not done** (future work) |
| Detection of emergency vehicles from camera video | **not done** — interface only (`EmergencyVehicleObservation`); COCO YOLO has no such classes |
| Real GPS / V2X input, hardware integration | **not done** |

Documentation: `docs/PROJECT_HANDOFF.md` (where work stopped, how to continue locally), `README.md`, `docs/architecture.md`, `docs/ai.md`, `docs/rl.md`, `docs/vision.md`,
`docs/emergency.md`, `docs/experiments.md`, `docs/api.md`.

---

# 1. Project Overview

## 1.1 Project name

**AI Predictive Traffic Management System**

Possible short name:

`PredictiveTrafficAI`

---

## 1.2 Main objective

The system must intelligently control traffic lights using:

1. Current traffic conditions.
2. Historical traffic patterns.
3. Future traffic predictions.
4. Safety and fairness constraints.
5. Optional Reinforcement Learning for advanced optimization.

The system should answer:

> "What is happening now?"

but also:

> "What is likely to happen in the next 5, 15, or 30 minutes?"

and finally:

> "What should the traffic light do now to prevent or reduce that future congestion?"

---

# 2. Problem Statement

Traditional traffic lights commonly use:

- fixed schedules,
- predefined green durations,
- simple sensor-based rules,
- or reactive adaptive control.

A major limitation of purely reactive systems is that they react after congestion has already started.

Example:

### Monday 07:30

Historical data shows that:

- North road becomes increasingly busy around 07:35.
- East road starts becoming busy around 07:40.
- South road remains relatively empty.
- West road becomes busy around 07:45.

A normal reactive controller waits until the queue becomes large.

Our system should learn this historical pattern and start preparing earlier.

For example:

```text
07:30
Current traffic:
North = medium
East = low
South = low
West = medium

Prediction:
North = high in 5 min
East = high in 10 min
South = low
West = high in 15 min

Controller:
Increase priority for North
Prepare East
Keep South green shorter
Coordinate future phases
```

The system therefore becomes **predictive instead of purely reactive**.

---

# 3. Main Concept

The complete pipeline is:

```text
                    REAL WORLD
                        │
                        ▼
                    Cameras
                        │
                        ▼
                     YOLO
                        │
                        ▼
              Vehicle Detection
                        │
                        ▼
             ByteTrack / BoT-SORT
                        │
                        ▼
               Traffic State
                        │
                        ▼
              Historical Database
                        │
                        ▼
             Prediction AI Model
                        │
                        ▼
          Future Traffic Prediction
                        │
                        ▼
        Adaptive Traffic Controller
                        │
             ┌──────────┴──────────┐
             │                     │
             ▼                     ▼
       Rule-based Control          RL
             │                     │
             └──────────┬──────────┘
                        ▼
                  Traffic Lights
                        │
                        ▼
                  Traffic Flow
                        │
                        ▼
                  New Traffic State
                        │
                        └──────────────► Feedback
```

During development, the real-world camera layer is replaced by SUMO:

```text
SUMO Simulation
      │
      ▼
SUMO Traffic State
      │
      ▼
TrafficState Interface
      │
      ▼
Prediction
      │
      ▼
Controller
      │
      ▼
TraCI
      │
      ▼
SUMO Traffic Lights
```

This allows the AI/controller to be tested safely before using real cameras.

---

# 4. Core Design Principle

## One common TrafficState interface

The system must not make the AI depend directly on YOLO or SUMO.

Create a common abstraction:

```python
TrafficState
```

Both:

```text
SUMO
```

and:

```text
YOLO + Tracking
```

must produce the same logical traffic state.

Example:

```python
traffic_state = {
    "timestamp": "...",

    "north": {
        "vehicle_count": 25,
        "queue_length": 18,
        "density": 0.72,
        "average_speed": 18.5,
        "waiting_time": 42.0
    },

    "south": {
        "vehicle_count": 5,
        "queue_length": 3,
        "density": 0.15,
        "average_speed": 42.0,
        "waiting_time": 8.0
    },

    "east": {
        "vehicle_count": 17,
        "queue_length": 11,
        "density": 0.48,
        "average_speed": 27.0,
        "waiting_time": 23.0
    },

    "west": {
        "vehicle_count": 30,
        "queue_length": 24,
        "density": 0.81,
        "average_speed": 15.0,
        "waiting_time": 55.0
    }
}
```

This abstraction is extremely important.

It means:

```text
SUMO → TrafficState
YOLO → TrafficState
```

and then both can use:

```text
Prediction → Control → Evaluation
```

without changing the rest of the architecture.

---

# 5. System Architecture

## 5.1 High-level architecture

```text
┌─────────────────────────────────────────────┐
│                DATA SOURCES                 │
├──────────────────────┬──────────────────────┤
│ SUMO Simulation      │ Real Camera / Video  │
└──────────┬───────────┴──────────┬───────────┘
           │                      │
           ▼                      ▼
      SUMO Adapter          YOLO Detector
           │                      │
           │                ByteTrack
           │                      │
           └──────────┬───────────┘
                      ▼
              TrafficState
                      │
                      ▼
             Feature Extraction
                      │
             ┌────────┴────────┐
             ▼                 ▼
       Historical DB      Real-time State
             │                 │
             └────────┬────────┘
                      ▼
              Prediction Model
                      │
                      ▼
             Future Traffic State
                      │
                      ▼
             Control Engine
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
   Rule-based Controller      RL Controller
          │                       │
          └───────────┬───────────┘
                      ▼
              Signal Controller
                      │
                      ▼
                   TraCI
                      │
                      ▼
                     SUMO
                      │
                      ▼
                Evaluation
                      │
                      ▼
                 Dashboard
```

---

# 6. Technology Stack

## 6.1 Core

Recommended:

- Python 3.11+
- SUMO
- TraCI
- OpenCV
- NumPy
- Pandas
- Scikit-learn
- PyTorch
- YOLO
- ByteTrack or BoT-SORT

---

## 6.2 Backend

Recommended:

- FastAPI
- Pydantic
- SQLAlchemy

Possible database:

- PostgreSQL for the complete system
- SQLite for the first prototype

---

## 6.3 Frontend

Recommended:

- Next.js
- React
- TypeScript
- Tailwind CSS
- Recharts or another charting library

---

## 6.4 AI

### Computer Vision

- YOLO

### Tracking

- ByteTrack
- or BoT-SORT

### Prediction

Start with:

- baseline statistical model
- Random Forest / XGBoost

Then evaluate:

- LSTM
- GRU

Advanced:

- Temporal Transformer
- Spatio-temporal model

### Reinforcement Learning

Possible:

- Stable-Baselines3
- PPO
- DQN for simpler discrete action spaces

For multi-intersection advanced work:

- Multi-agent RL can be considered later.

---

# 7. SUMO

## 7.1 What is SUMO?

SUMO means:

**Simulation of Urban MObility**

It is an open-source traffic simulator.

It allows the project to simulate:

- roads,
- intersections,
- vehicles,
- traffic lights,
- traffic demand,
- queues,
- congestion,
- multiple intersections.

It provides a visual interface:

```text
SUMO-GUI
```

where we can see the simulated vehicles moving.

---

# 8. Why SUMO is Important

Real traffic-light experiments are dangerous and expensive.

SUMO gives us a safe laboratory.

We can test:

```text
Fixed Traffic Light
        VS
Adaptive Traffic Light
        VS
Predictive Traffic AI
        VS
Predictive AI + RL
```

using exactly the same traffic scenarios.

---

# 9. TraCI

## 9.1 What is TraCI?

TraCI is the interface between Python and SUMO.

Python can:

- start SUMO,
- read vehicles,
- read queues,
- read traffic lights,
- change traffic-light phases,
- control simulation steps,
- collect metrics.

Conceptually:

```text
Python AI
   │
   │ TraCI
   ▼
SUMO
```

Example:

```python
import traci

traci.start(["sumo-gui", "-c", "simulation.sumocfg"])

while traci.simulation.getMinExpectedNumber() > 0:
    traci.simulationStep()

traci.close()
```

The final implementation should wrap TraCI in a clean adapter rather than spreading raw TraCI calls throughout the project.

---

# 10. SUMO Project Structure

Suggested:

```text
sumo/
├── networks/
│   └── intersection.net.xml
│
├── routes/
│   ├── traffic.rou.xml
│   ├── vehicles.rou.xml
│   └── demand.rou.xml
│
├── traffic_lights/
│   └── signal_program.add.xml
│
├── configurations/
│   └── simulation.sumocfg
│
└── scenarios/
    ├── normal.rou.xml
    ├── morning_peak.rou.xml
    ├── evening_peak.rou.xml
    ├── weekend.rou.xml
    └── abnormal.rou.xml
```

---

# 11. Traffic Scenarios

Create multiple scenarios.

## Scenario 1 — Normal

Balanced traffic:

```text
North: 20
South: 20
East: 20
West: 20
```

---

## Scenario 2 — Monday Morning

Example:

```text
North: 80
East: 60
South: 15
West: 40
```

---

## Scenario 3 — Friday Evening

Example:

```text
North: 50
East: 90
South: 30
West: 85
```

---

## Scenario 4 — Sunday

Low traffic:

```text
North: 10
East: 8
South: 5
West: 12
```

---

## Scenario 5 — Sudden Event

Simulate an unexpected traffic increase.

Example:

```text
North suddenly increases from 20 → 100 vehicles
```

This tests whether the controller can recover.

---

# 12. Computer Vision Module

## 12.1 YOLO

YOLO is responsible for object detection.

Possible classes:

- car
- bus
- truck
- motorcycle
- bicycle

YOLO should answer:

```text
What vehicles are visible?
Where are they?
What class are they?
```

YOLO itself does NOT predict future traffic.

Important distinction:

```text
YOLO = perception
Prediction model = future traffic prediction
Controller = traffic-light decision
```

---

# 13. Vehicle Tracking

Detection alone can count the same vehicle multiple times.

Use:

- ByteTrack
- or BoT-SORT

Example:

```text
Frame 1:
car detected → ID 12

Frame 2:
same car → ID 12

Frame 3:
same car → ID 12
```

Therefore:

```text
1 vehicle
```

instead of:

```text
3 vehicles
```

---

# 14. Lane and Direction Detection

The system should determine:

- North
- South
- East
- West

and preferably individual lanes.

Possible approach:

```text
Camera
   ↓
YOLO
   ↓
Tracker
   ↓
Region of Interest
   ↓
Lane / Direction classification
```

For the first version, use predefined polygons/ROIs.

Later, improve lane detection if needed.

---

# 15. Real-Time Traffic Features

For each lane/direction calculate:

### Vehicle count

```text
number of active vehicles
```

### Queue length

Approximate physical or vehicle-based queue size.

### Density

Example:

```text
density = vehicles / road_capacity
```

Normalize to:

```text
0 → empty
1 → maximum expected density
```

### Average speed

```text
average speed of vehicles
```

### Waiting time

Estimate how long vehicles have been waiting.

### Number of stopped vehicles

Count vehicles with speed below a threshold.

### Throughput

Number of vehicles successfully passing the intersection.

---

# 16. Historical Traffic Database

The system must store historical observations.

Example record:

```json
{
  "timestamp": "2026-10-07T07:30:00",
  "intersection_id": "I01",
  "direction": "north",
  "vehicle_count": 45,
  "queue_length": 30,
  "density": 0.72,
  "average_speed": 19.2,
  "waiting_time": 41.5,
  "stopped_vehicles": 18,
  "green_duration": 35,
  "signal_phase": "NS_GREEN"
}
```

---

# 17. Historical Features

At minimum store:

- timestamp
- date
- day of week
- hour
- minute
- intersection
- lane
- direction
- vehicle count
- queue length
- density
- average speed
- waiting time
- stopped vehicles
- throughput
- current signal phase
- previous green duration
- previous traffic state

Optional:

- weather
- holidays
- events
- road incidents

Do not make external data mandatory for the first version.

---

# 18. Database Design

Suggested tables:

```text
intersections
traffic_observations
traffic_predictions
signal_actions
simulation_runs
model_versions
```

---

## 18.1 intersections

```text
id
name
latitude
longitude
configuration
```

---

## 18.2 traffic_observations

```text
id
timestamp
intersection_id
direction
lane_id
vehicle_count
queue_length
density
average_speed
waiting_time
stopped_vehicles
throughput
signal_phase
green_duration
source
```

`source`:

```text
SUMO
CAMERA
```

---

## 18.3 traffic_predictions

```text
id
created_at
target_timestamp
intersection_id
direction
predicted_vehicle_count
predicted_queue_length
predicted_density
predicted_waiting_time
model_version
```

---

## 18.4 signal_actions

```text
id
timestamp
intersection_id
phase
action
green_duration
reason
controller_type
```

Example:

```text
controller_type = predictive
reason = predicted_high_north_traffic
```

---

# 19. Prediction AI

## 19.1 Goal

The prediction model must answer:

> Given current and historical traffic information, what will traffic look like in the future?

Possible horizons:

```text
5 minutes
15 minutes
30 minutes
```

Start with 5 and 15 minutes.

Add 30 minutes if useful.

---

# 20. Prediction Inputs

Possible features:

```text
current vehicle count
current queue
current density
current average speed
current waiting time

previous 5-minute traffic
previous 10-minute traffic
previous 15-minute traffic

day of week
hour
minute

previous signal state
previous green duration

neighboring intersection traffic
```

---

# 21. Prediction Targets

Predict:

```text
future vehicle count
future queue length
future density
future waiting time
```

For the first implementation, prioritize:

```text
future vehicle count
future queue length
```

---

# 22. Prediction Models

## Phase 1 — Baseline

Use:

- Linear Regression
- Random Forest
- XGBoost if available

The purpose is to create a measurable baseline.

---

## Phase 2 — Time Series

Evaluate:

- LSTM
- GRU

These can learn temporal patterns.

Example:

```text
07:00 → 20 cars
07:05 → 25 cars
07:10 → 32 cars
07:15 → 40 cars
07:20 → 52 cars
```

Model learns that traffic is increasing.

---

## Phase 3 — Advanced

Consider:

- Temporal Transformer
- Spatio-temporal Transformer
- Graph Neural Network

Only implement these if justified by project complexity and dataset size.

---

# 23. Important Prediction Requirement

The model must learn periodic patterns.

Examples:

```text
Monday 07:30
Monday 08:00

Friday 17:00
Friday 18:00

Sunday 11:00
```

Use calendar features:

```text
day_of_week
hour
minute
is_weekend
```

Optionally:

```text
is_holiday
```

---

# 24. Multi-Intersection Prediction

Traffic at one intersection may influence another.

Example:

```text
Intersection A
     ↓
cars leave A
     ↓
Road segment
     ↓
Intersection B
     ↓
traffic increases at B
```

The system should eventually model:

```text
A → B
B → C
```

This allows prediction of congestion propagation.

For the first version, implement a simple neighbor feature.

Later, consider graph-based models.

---

# 25. Adaptive Traffic Controller

The controller receives:

```text
CurrentTrafficState
+
PredictedTrafficState
+
SafetyConstraints
```

and determines:

```text
which phase should be active
how long it should remain green
```

---

# 26. Basic Adaptive Logic

Example:

```python
if north_queue > east_queue:
    give_more_green_to_north()
```

But the project must go beyond this.

The controller should consider:

```text
current traffic
+
future traffic
+
waiting time
+
queue length
+
density
+
fairness
```

---

# 27. Example Predictive Decision

Current:

```text
North = 30 vehicles
East = 20 vehicles
South = 5 vehicles
West = 25 vehicles
```

Prediction:

```text
North in 10 min = 70
East in 10 min = 50
South in 10 min = 10
West in 10 min = 30
```

The controller should not simply select the road with the biggest current queue.

It should consider future congestion.

---

# 28. Green-Time Calculation

Define configurable limits:

```text
MIN_GREEN = 10 seconds
MAX_GREEN = 60 seconds
YELLOW = 3 seconds
ALL_RED = 1 second
```

These are example values and must be configurable.

Never hard-code assumptions throughout the project.

---

# 29. Fairness Constraints

The controller must avoid starving a direction.

Rules:

```text
Every direction must eventually receive green.
```

Track:

```text
maximum waiting time
time since last green
```

If a road has waited too long:

```text
force service / increase priority
```

This prevents:

```text
busy road = always green
small road = never green
```

---

# 30. Safety Constraints

The controller must never create unsafe signal transitions.

Use:

```text
GREEN
  ↓
YELLOW
  ↓
ALL_RED
  ↓
GREEN
```

Never directly switch:

```text
North GREEN → East GREEN
```

without the required transition phase.

---

# 31. Controller Architecture

Create an interface:

```python
class TrafficController:
    def decide(self, state, prediction):
        ...
```

Implement:

```text
FixedTimeController
AdaptiveController
PredictiveController
RLController
```

This makes comparison easy.

---

# 32. Fixed-Time Controller

Baseline.

Example:

```text
North/South = 30 sec
East/West = 30 sec
```

No AI.

This is required for comparison.

---

# 33. Adaptive Controller

Uses only current traffic.

Example:

```text
queue North = 50
queue East = 10

→ North receives longer green
```

No future prediction.

---

# 34. Predictive Controller

Uses:

```text
current state
+
predicted future state
```

Example:

```text
Current North = 20
Predicted North = 80

→ increase North priority before queue becomes critical
```

---

# 35. Reinforcement Learning

RL is an advanced layer.

The RL agent learns:

```text
state → action → reward
```

---

# 36. RL State

Possible state:

```text
north_queue
south_queue
east_queue
west_queue

north_wait
south_wait
east_wait
west_wait

north_density
south_density
east_density
west_density

current_phase
time_in_phase

predicted_north_queue
predicted_south_queue
predicted_east_queue
predicted_west_queue
```

Normalize features before feeding them to the RL model.

---

# 37. RL Actions

Possible discrete actions:

```text
KEEP_CURRENT_PHASE
EXTEND_GREEN
SWITCH_PHASE
```

Alternative:

```text
increase green by 5 sec
decrease green by 5 sec
keep
switch
```

Start with a simple discrete action space.

---

# 38. RL Reward

The reward should encourage:

- low waiting time
- short queues
- high throughput
- low number of stops
- fairness
- stable signal operation

Example conceptual reward:

```text
reward =
    - waiting_time
    - queue_length
    + throughput
    - starvation_penalty
```

Avoid designing a reward that only minimizes one metric.

---

# 39. RL Training Environment

The environment should expose:

```text
reset()
step(action)
state
reward
done
```

Conceptually:

```text
RL Agent
   ↓ action
Traffic Environment
   ↓
SUMO
   ↓
Traffic State
   ↓
Reward
   ↓
RL Agent
```

---

# 40. RL Safety

RL must never directly bypass safety constraints.

Architecture:

```text
RL Agent
   ↓
Proposed Action
   ↓
Safety / Constraint Layer
   ↓
Validated Action
   ↓
SUMO
```

The safety layer can reject invalid actions.

---

# 41. Multi-Intersection Control

The advanced system should support:

```text
Intersection A
Intersection B
Intersection C
Intersection D
```

and road connections.

Example:

```text
A ───── B
│       │
│       │
C ───── D
```

The system can learn:

```text
A congestion
→ B future congestion
```

and coordinate signals.

---

# 42. Simulation Scenarios

At minimum:

```text
1. Balanced traffic
2. Morning peak
3. Evening peak
4. Weekend
5. Sudden traffic increase
6. Asymmetric traffic
7. Multi-intersection traffic
```

---

# 43. Evaluation Metrics

Every controller must be evaluated with the same scenarios.

Metrics:

## Average Waiting Time

Lower is better.

---

## Average Queue Length

Lower is better.

---

## Maximum Queue Length

Important for detecting extreme congestion.

---

## Travel Time

Lower is better.

---

## Number of Stops

Lower is generally better.

---

## Throughput

Higher is better.

---

## Fuel Consumption

Lower is better.

---

## CO₂ Emissions

Lower is better.

---

## Fairness

Measure whether some direction is consistently disadvantaged.

---

# 44. Experimental Comparison

The project must compare:

```text
A. Fixed Traffic Lights
B. Adaptive Control
C. Predictive AI
D. Predictive AI + RL
```

Example results table:

| Controller | Avg Wait | Avg Queue | Travel Time | Throughput |
|---|---:|---:|---:|---:|
| Fixed | ... | ... | ... | ... |
| Adaptive | ... | ... | ... | ... |
| Predictive | ... | ... | ... | ... |
| Predictive + RL | ... | ... | ... | ... |

The exact numbers must come from experiments.

Never invent results.

---

# 45. Dashboard

Build a web dashboard.

## Main page

Display:

```text
Current Traffic
```

For each direction:

```text
Vehicle Count
Queue
Density
Average Speed
Waiting Time
```

---

# 46. Traffic Visualization

Show:

```text
        NORTH
          ↑
          │
WEST ← INTERSECTION → EAST
          │
          ↓
        SOUTH
```

Each direction can display:

```text
vehicles
queue
density
signal state
```

---

# 47. Signal Status

Display:

```text
Current Phase:
NORTH/SOUTH GREEN

Time Remaining:
17 sec
```

---

# 48. Prediction Dashboard

Example:

```text
Current North Queue:
25

Predicted in 5 min:
38

Predicted in 15 min:
67
```

Display charts:

```text
Historical Traffic
vs
Predicted Traffic
```

---

# 49. Congestion Alert

If prediction exceeds threshold:

```text
⚠ Predicted congestion on NORTH in 10 minutes
```

Show:

```text
risk level
predicted queue
confidence
expected time
```

Do not display fake confidence if the model does not provide calibrated confidence.

---

# 50. Controller Explanation

The dashboard should explain why a decision was made.

Example:

```text
North green extended by 10 seconds.

Reasons:
- current queue: 32
- predicted queue: 61
- waiting time: 44 sec
- east traffic: low
```

This improves explainability.

---

# 51. Backend API

Recommended endpoints:

```text
GET /api/intersections
GET /api/intersections/{id}
GET /api/traffic/current
GET /api/traffic/history
GET /api/predictions
GET /api/signals
GET /api/metrics
GET /api/simulations
POST /api/simulations/run
POST /api/controllers/{type}/activate
```

For the first prototype, keep the API small.

---

# 52. Real-Time Communication

For live dashboard updates use:

- WebSocket

or:

- Server-Sent Events

Possible stream:

```text
SUMO
 ↓
Python
 ↓
FastAPI
 ↓
WebSocket
 ↓
Next.js Dashboard
```

---

# 53. Suggested Repository Structure

```text
predictive-traffic-ai/
│
├── README.md
├── PROJECT_SPEC.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── sumo/
│   ├── networks/
│   ├── routes/
│   ├── traffic_lights/
│   ├── configurations/
│   └── scenarios/
│
├── src/
│   ├── simulation/
│   │   ├── sumo_client.py
│   │   ├── traci_adapter.py
│   │   └── scenario_runner.py
│   │
│   ├── traffic/
│   │   ├── state.py
│   │   ├── features.py
│   │   ├── metrics.py
│   │   └── lane.py
│   │
│   ├── vision/
│   │   ├── detector.py
│   │   ├── tracker.py
│   │   ├── lane_mapper.py
│   │   └── video_processor.py
│   │
│   ├── prediction/
│   │   ├── dataset.py
│   │   ├── features.py
│   │   ├── train.py
│   │   ├── evaluate.py
│   │   ├── inference.py
│   │   └── models/
│   │       ├── baseline.py
│   │       ├── lstm.py
│   │       └── transformer.py
│   │
│   ├── control/
│   │   ├── base.py
│   │   ├── fixed.py
│   │   ├── adaptive.py
│   │   ├── predictive.py
│   │   ├── safety.py
│   │   └── rl/
│   │       ├── environment.py
│   │       ├── agent.py
│   │       └── train.py
│   │
│   ├── database/
│   │   ├── models.py
│   │   ├── repository.py
│   │   └── database.py
│   │
│   └── evaluation/
│       ├── evaluator.py
│       ├── metrics.py
│       └── reports.py
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── services/
│   │   └── schemas/
│   └── tests/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── lib/
│   └── hooks/
│
├── models/
│   ├── prediction/
│   └── rl/
│
├── datasets/
│   ├── raw/
│   ├── processed/
│   └── generated/
│
├── experiments/
│   ├── fixed/
│   ├── adaptive/
│   ├── predictive/
│   └── rl/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── simulation/
│
└── docs/
    ├── architecture.md
    ├── setup.md
    ├── ai.md
    ├── experiments.md
    └── api.md
```

---

# 54. Development Phases

Do NOT implement everything at once.

The project must be built incrementally.

---

## Phase 0 — Environment

Install:

```text
Python
SUMO
Git
Node.js
```

Verify:

```powershell
sumo --version
sumo-gui --version
python --version
node --version
```

Create Python virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

---

# 55. Phase 1 — SUMO Baseline

Goal:

Create one intersection with traffic lights.

Implement:

```text
network
routes
traffic lights
simulation config
```

Run:

```powershell
sumo-gui -c sumo/configurations/simulation.sumocfg
```

Success criteria:

- vehicles appear,
- traffic lights work,
- simulation completes,
- queues can be visually observed.

---

# 56. Phase 2 — TraCI Integration

Create:

```text
src/simulation/traci_adapter.py
```

Python should:

1. Start SUMO.
2. Advance simulation.
3. Read vehicles.
4. Read traffic-light state.
5. Read queue information.
6. Change traffic-light phases.
7. Close SUMO safely.

Success criteria:

```text
Python successfully controls SUMO.
```

---

# 57. Phase 3 — TrafficState

Create the common traffic abstraction.

Implement:

```python
TrafficState
DirectionState
IntersectionState
```

The SUMO adapter must produce this structure.

Success criteria:

```text
SUMO → TrafficState
```

with no controller-specific logic inside the SUMO adapter.

---

# 58. Phase 4 — Fixed Controller

Implement:

```text
FixedTimeController
```

Example:

```text
NS green = 30 sec
EW green = 30 sec
```

Record metrics.

This becomes the baseline.

---

# 59. Phase 5 — Adaptive Controller

Implement:

```text
AdaptiveController
```

Use:

```text
queue
density
waiting time
```

The controller dynamically changes green duration.

Compare:

```text
Fixed
vs
Adaptive
```

---

# 60. Phase 6 — Historical Data

Store traffic observations.

Run many simulations.

Generate a dataset.

Example:

```text
100 simulation runs
```

with different:

- days
- times
- traffic demand
- directions

Do not create fake "real-world" data and present it as real.

Clearly label generated data as:

```text
synthetic / simulated
```

---

# 61. Phase 7 — Prediction Model

Train the first prediction model.

Start simple:

```text
XGBoost / Random Forest
```

or another reliable tabular baseline.

Then test:

```text
LSTM / GRU
```

Compare model errors.

Metrics:

```text
MAE
RMSE
MAPE
```

Be careful with MAPE when actual values are near zero.

---

# 62. Phase 8 — Predictive Controller

Connect:

```text
Prediction
+
Current State
```

to:

```text
PredictiveController
```

Test:

```text
Adaptive
vs
Predictive
```

The prediction model must influence the controller.

It must not exist only for visualization.

---

# 63. Phase 9 — RL

Only after the predictive controller works.

Implement:

```text
SUMOEnvironment
```

Train RL.

Start with:

```text
PPO
```

or another suitable algorithm.

Compare:

```text
Predictive Controller
vs
Predictive + RL
```

---

# 64. Phase 10 — Computer Vision

After the simulation/control pipeline works.

Implement:

```text
video
 ↓
YOLO
 ↓
tracker
 ↓
lane mapper
 ↓
TrafficState
```

Use recorded videos first.

Do not require live cameras at the beginning.

---

# 65. Phase 11 — Common Interface

Verify that:

```text
SUMO Adapter
```

and:

```text
Vision Adapter
```

both generate:

```text
TrafficState
```

Then:

```text
same prediction model
same controller
same evaluation pipeline
```

can consume both.

---

# 66. Phase 12 — Dashboard

Implement dashboard after backend data structures stabilize.

Show:

- current traffic
- historical traffic
- prediction
- signal state
- controller action
- metrics
- alerts

---

# 67. Phase 13 — Multi-Intersection

Extend SUMO network.

Add:

```text
A
B
C
D
```

Implement:

```text
neighbor traffic features
```

Then optionally:

```text
graph-based prediction
multi-agent RL
```

---

# 68. Testing Strategy

The project must have automated tests.

---

## Unit Tests

Test:

```text
TrafficState
feature calculations
queue calculation
density calculation
green-time calculation
fairness rules
safety rules
prediction preprocessing
metric calculations
```

---

## Integration Tests

Test:

```text
Python → TraCI → SUMO
```

Test:

```text
Prediction → Controller
```

Test:

```text
Controller → SUMO
```

---

## End-to-End Test

Run:

```text
SUMO
→ TrafficState
→ Prediction
→ Controller
→ TraCI
→ SUMO
→ Metrics
```

and verify the complete loop.

---

# 69. Reproducibility

Experiments must be reproducible.

Use:

```text
random seeds
configuration files
model versioning
scenario IDs
experiment IDs
```

Every result should record:

```text
controller
scenario
seed
model version
simulation duration
parameters
metrics
```

---

# 70. Experiment Management

Each experiment should have a unique ID.

Example:

```text
EXP-2026-001
```

Record:

```json
{
  "experiment_id": "EXP-2026-001",
  "controller": "predictive",
  "scenario": "morning_peak",
  "seed": 42,
  "duration_seconds": 3600,
  "prediction_model": "lstm_v1"
}
```

---

# 71. Model Versioning

Prediction models:

```text
baseline_v1
lstm_v1
gru_v1
transformer_v1
```

RL models:

```text
ppo_v1
ppo_v2
```

Never silently overwrite the only trained model.

---

# 72. Configuration

Use configuration files/environment variables.

Example:

```env
SUMO_HOME=C:\Program Files (x86)\Eclipse\Sumo
DATABASE_URL=...
API_PORT=8000
FRONTEND_PORT=3000
PREDICTION_HORIZON=15
MIN_GREEN=10
MAX_GREEN=60
YELLOW_TIME=3
```

Never commit secrets.

Provide:

```text
.env.example
```

---

# 73. Logging

Every important component should log.

Examples:

```text
SUMO started
Simulation step
Traffic state generated
Prediction generated
Controller decision
Signal changed
Experiment completed
```

Use structured logging where possible.

---

# 74. Error Handling

The system must handle:

- SUMO not installed
- SUMO process crash
- TraCI connection failure
- missing model
- invalid traffic state
- missing database
- invalid signal transition
- corrupted video
- YOLO model unavailable

Do not silently ignore errors.

---

# 75. Performance

Do not optimize prematurely.

First prioritize:

```text
correctness
reproducibility
clear architecture
```

Then optimize:

- inference speed
- database writes
- dashboard updates
- SUMO step performance
- batch prediction

---

# 76. Data Leakage Prevention

Very important for prediction evaluation.

Do NOT randomly split time-series data in a way that allows future information into training.

Prefer:

```text
Past → Train
Later period → Validation
Newest period → Test
```

Example:

```text
January–August → Train
September → Validation
October → Test
```

For simulated data, create separate seeds/scenarios where appropriate.

---

# 77. Prediction Evaluation

The model should be evaluated separately from traffic-light performance.

First:

```text
How accurately can we predict traffic?
```

Then:

```text
Does prediction improve traffic control?
```

This distinction is important.

A good prediction model does not automatically mean a good traffic controller.

---

# 78. Controller Evaluation

Measure:

```text
Does predictive control reduce waiting?
Does it reduce queue length?
Does it increase throughput?
Does it reduce stops?
Does it maintain fairness?
```

Compare all controllers under identical conditions.

---

# 79. Main Research Question

The project can be framed around:

> Can historical traffic patterns and short-term traffic prediction improve traffic-light control compared with fixed-time and purely reactive adaptive control?

Secondary questions:

1. How much does prediction improve average waiting time?
2. Does prediction reduce maximum queue length?
3. Does predictive control react earlier to recurring congestion?
4. Can the system maintain fairness between directions?
5. Does RL outperform rule-based predictive control?
6. How does performance change under unexpected traffic conditions?

---

# 80. Main Hypothesis

Hypothesis:

> A traffic-light controller that combines current traffic conditions with short-term traffic predictions can reduce congestion and waiting time more effectively than fixed-time and purely reactive control.

This must be validated experimentally.

Do not assume the hypothesis is true before experiments.

---

# 81. Innovation Positioning

Do NOT claim:

> "Nobody has ever done this."

The general combination of:

- computer vision,
- traffic prediction,
- adaptive traffic lights,
- reinforcement learning,
- SUMO

already exists in research.

The project should instead emphasize its specific contribution:

```text
Historical pattern learning
+
Short-term prediction
+
Proactive signal control
+
Fairness constraints
+
Multi-intersection propagation
+
Unified SUMO / YOLO architecture
+
Experimental comparison
```

The exact novelty claim should only be made after a literature review.

---

# 82. Real-World Deployment Architecture

Final conceptual architecture:

```text
              REAL CAMERA
                   │
                   ▼
                  YOLO
                   │
                   ▼
                Tracker
                   │
                   ▼
             TrafficState
                   │
                   ├───────────────► Database
                   │
                   ▼
              Prediction
                   │
                   ▼
          Predictive Controller
                   │
                   ▼
           Safety Constraint
                   │
                   ▼
          Traffic Light API
                   │
                   ▼
          Physical Controller
```

SUMO remains the development/simulation environment.

---

# 83. Simulation vs Real World

Important distinction:

## SUMO

Used for:

- development
- testing
- training
- benchmarking
- RL
- experiments

## YOLO + Camera

Used for:

- real traffic perception
- vehicle detection
- real-time traffic state

## Traffic Controller

Can be shared between both environments.

This is the key architecture.

---

# 84. Suggested Claude Code Workflow

Claude Code should NOT generate the entire project in one uncontrolled operation.

Use this order:

```text
1. Inspect environment
2. Create project skeleton
3. Install dependencies
4. Create SUMO intersection
5. Verify SUMO manually
6. Implement TraCI adapter
7. Implement TrafficState
8. Implement FixedController
9. Implement metrics
10. Implement AdaptiveController
11. Generate historical data
12. Train prediction baseline
13. Implement PredictiveController
14. Evaluate
15. Implement RL
16. Add YOLO
17. Add dashboard
18. Add multi-intersection
19. Add documentation
20. Run complete test suite
```

After every phase:

```text
run tests
verify output
document result
```

Do not proceed if a foundational phase is broken.

---

# 85. Claude Code Rules

Claude Code must follow these rules:

### Rule 1

Do not invent experimental results.

### Rule 2

Do not claim AI improves traffic until experiments prove it.

### Rule 3

Keep SUMO-specific code inside the simulation adapter.

### Rule 4

Keep YOLO-specific code inside the vision module.

### Rule 5

Controllers consume `TrafficState`, not raw SUMO or YOLO objects.

### Rule 6

Prediction is a separate module.

### Rule 7

RL is optional/advanced and must not break the baseline system.

### Rule 8

All important parameters must be configurable.

### Rule 9

Every controller must respect safety constraints.

### Rule 10

Every experiment must be reproducible.

### Rule 11

Generated traffic data must be labeled as synthetic/simulated.

### Rule 12

Do not over-engineer before the basic system works.

---

# 86. Definition of Done

The project is considered successful when:

## Simulation

- SUMO runs successfully.
- Vehicles move.
- Traffic lights operate.
- Python controls SUMO through TraCI.

## Traffic Analysis

- TrafficState is generated.
- Vehicle counts are available.
- Queue lengths are available.
- Density is available.
- Waiting time is available.

## Controllers

- Fixed controller works.
- Adaptive controller works.
- Predictive controller works.
- RL controller works if implemented.

## Prediction

- Historical data is collected.
- Prediction model is trained.
- Prediction metrics are reported.
- Future traffic can be predicted.

## Computer Vision

- YOLO detects vehicles.
- Tracker maintains vehicle IDs.
- TrafficState can be produced from video.

## Evaluation

- All controllers are compared.
- Metrics are stored.
- Results are reproducible.
- No results are fabricated.

## Dashboard

- Current traffic is displayed.
- Prediction is displayed.
- Signal state is displayed.
- Historical charts are displayed.
- Controller decisions are explainable.

---

# 87. Final End-to-End Flow

The final system should behave like this:

```text
                    ┌─────────────────┐
                    │  SUMO / CAMERA  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Vehicle Detection│
                    │     YOLO         │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │    Tracking     │
                    │ ByteTrack/BoT   │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  TrafficState   │
                    └────────┬────────┘
                             │
                 ┌───────────┴───────────┐
                 ▼                       ▼
          Historical DB             Current State
                 │                       │
                 └───────────┬───────────┘
                             ▼
                    ┌─────────────────┐
                    │ Prediction Model│
                    └────────┬────────┘
                             │
                             ▼
                 Future Traffic State
                             │
                             ▼
                    ┌─────────────────┐
                    │ Control Engine  │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
           Adaptive      Predictive         RL
              │              │              │
              └──────────────┼──────────────┘
                             ▼
                    ┌─────────────────┐
                    │ Safety Layer    │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Traffic Lights │
                    └────────┬────────┘
                             │
                             ▼
                       Traffic Flow
                             │
                             └──────► Feedback
```

---

# 88. Recommended First Milestone

Do NOT start with YOLO, LSTM, Transformers, RL, and dashboard simultaneously.

The first milestone should be:

```text
SUMO
+
One intersection
+
Python
+
TraCI
+
TrafficState
+
Fixed Controller
+
Adaptive Controller
+
Metrics
```

The first visible success should be:

> Open SUMO-GUI, see vehicles moving, and watch Python dynamically change the traffic-light phases based on traffic conditions.

Only after this works should prediction be added.

---

# 89. Recommended Second Milestone

Add:

```text
Historical Data
+
Prediction Model
+
Predictive Controller
```

The visible success should be:

> The system predicts increasing traffic and changes signal priority before the queue becomes large.

---

# 90. Recommended Third Milestone

Add:

```text
RL
+
Safety Layer
+
Comparison
```

The visible success should be:

> RL learns a signal policy that can be objectively compared against fixed, adaptive, and predictive controllers.

---

# 91. Recommended Fourth Milestone

Add:

```text
YOLO
+
Tracking
+
Real Video
```

The visible success should be:

> A real video is converted into the same TrafficState representation used by SUMO.

---

# 92. Recommended Fifth Milestone

Add:

```text
Dashboard
+
Multi-Intersection
+
Advanced Prediction
```

This produces the complete demonstrable project.

---

# 92a. Sixth Milestone — Emergency Vehicle Priority & Green Corridor

Add:

```text
Emergency vehicles (ambulance, fire truck, police)
+
Route- and ETA-aware priority
+
Green corridor over several intersections
+
Safety-layer integration
+
Recovery of normal traffic
+
Evaluation (emergency AND normal traffic)
```

The visible success should be:

> An ambulance approaching the 2×2 grid is detected, its route A → B → D is planned, B and D are
> prepared before it reaches A, every junction turns green for it through yellow and all-red, and
> normal control resumes and serves the held queues after it has passed.

Implemented in this repository; design and results in section 99, `docs/emergency.md` and
`docs/experiments.md` §6.

---

# 93. Final Project Philosophy

The project is NOT simply:

```text
YOLO → traffic light
```

It is:

```text
PERCEPTION
    ↓
UNDERSTANDING
    ↓
HISTORICAL LEARNING
    ↓
PREDICTION
    ↓
DECISION
    ↓
CONTROL
    ↓
EVALUATION
    ↓
LEARNING FROM FEEDBACK
```

The central idea is:

> **Do not wait for traffic congestion to happen. Learn its patterns, predict it, and act early while maintaining safe and fair traffic-light operation.**

---

# 94. Claude Code Initial Instruction

When starting implementation, Claude Code should read this document completely and then:

1. Inspect the Windows environment.
2. Check whether Python and SUMO are installed.
3. Check the SUMO version.
4. Create the repository structure.
5. Create a minimal one-intersection SUMO simulation.
6. Run it in SUMO-GUI.
7. Implement the TraCI adapter.
8. Implement the common TrafficState model.
9. Implement the fixed-time baseline.
10. Implement the adaptive controller.
11. Add metrics.
12. Run tests.
13. Stop and report the completed milestone before moving to prediction.

Claude must not skip directly to advanced AI.

The implementation should always follow:

```text
BUILD
→ TEST
→ VERIFY
→ DOCUMENT
→ NEXT PHASE
```

---

# 95. Final Deliverables

The final project should contain:

### Software

- SUMO simulation
- Python traffic engine
- Prediction models
- Traffic controllers
- RL environment/model
- YOLO pipeline
- Backend API
- Dashboard

### Data

- Synthetic traffic datasets
- Processed datasets
- Experiment results
- Prediction evaluation results

### Documentation

- Architecture
- Installation
- SUMO setup
- AI methodology
- Prediction methodology
- RL methodology
- API documentation
- Experiment methodology
- Results
- Limitations
- Future work

### Academic outputs

- Problem statement
- Research questions
- Hypothesis
- State of the art / literature review
- Methodology
- Experimental protocol
- Results
- Discussion
- Conclusion

---

# 96. Important Limitations to Document

The final report must clearly mention limitations such as:

- SUMO is a simulation and does not perfectly represent real traffic.
- Synthetic traffic demand may differ from real-world traffic.
- Camera quality affects YOLO performance.
- Occlusion can reduce vehicle detection/tracking accuracy.
- Prediction quality depends on historical data.
- RL can require significant training time.
- A model that performs well in one traffic scenario may not generalize to another.
- Real-world traffic-light integration requires certified hardware, safety systems, and authorization.
- Real deployment must never rely solely on an experimental AI controller.

---

# 97. Future Work

Possible future extensions:

- Real city traffic data.
- Weather-aware prediction.
- Accident/event detection.
- Public transport priority.
- Emergency vehicle priority from real inputs (V2X, dispatch centre, camera classifier) and
  emergency-aware RL; the simulated priority layer exists (section 99).
- Pedestrian-aware control.
- Advanced spatio-temporal models.
- Graph Neural Networks.
- Multi-agent reinforcement learning.
- Edge AI deployment.
- Real-time camera deployment.
- Hardware traffic-light integration.
- Digital twin of a real city.
- Mobile/web operator application.

---

# 98. Summary

The complete project combines:

```text
YOLO
+
Vehicle Tracking
+
Traffic Analysis
+
Historical Data
+
Time-Series Prediction
+
Adaptive Traffic Control
+
Safety/Fairness Constraints
+
Reinforcement Learning
+
SUMO
+
TraCI
+
Multi-Intersection Coordination
+
Dashboard
+
Experimental Evaluation
```

The main objective is to build a system that can:

```text
SEE traffic
    ↓
UNDERSTAND traffic
    ↓
LEARN traffic patterns
    ↓
PREDICT future congestion
    ↓
ACT before congestion
    ↓
MEASURE the result
    ↓
IMPROVE the controller
```

**Core principle:**

> **Predict first. Control intelligently. Measure objectively.**

---

# 99. Emergency Vehicle Priority & Green Corridor

## 99.1 Why

Normal optimisation (fixed, adaptive, predictive, RL) minimises the delay of all vehicles. An
ambulance, fire truck or police vehicle needs the opposite trade-off for a short time: its delay
matters far more than a few seconds for everyone else. The system therefore adds an **emergency
priority layer** that, like the rest of the project, acts on predictions: it uses the vehicle's
route and speed to predict its arrival at every junction ahead and prepares them before it arrives.

## 99.2 Architecture

```text
NORMAL TRAFFIC
      ↓
Prediction + Adaptive / Predictive / RL control ──► normal ControlDecision
      │                                                   │
      ├── no emergency ──────────────────────────────────┤ (decision unchanged)
      │                                                   │
      └── emergency detected                              │
              ↓                                           │
      EmergencyPriorityManager                            │
      (route, ETA per junction, corridor state,  ─────────┤ (emergency KEEP / SWITCH replaces it
       conflicts, release, recovery)                      │  at the affected junction only)
                                                          ▼
                                                    Safety Layer  (min green, yellow, all-red,
                                                          ↓        legal transitions — authoritative)
                                                    Traffic lights
                                                          ↓
                                                    Traffic flow → TrafficState (feedback)
```

* One generic `EmergencyVehicle` abstraction; ambulance, fire truck and police differ only by a
  configurable priority level (no per-type controllers).
* `EmergencyPriorityManager.arbitrate(junction, state, normal_decision)` is the only coupling point:
  it returns the normal decision unchanged when no emergency vehicle is relevant (runs without
  emergency vehicles are byte-identical with the layer on or off), otherwise a KEEP (hold the green
  the vehicle needs) or a SWITCH (request it early enough, i.e. ETA ≤ lead time + remaining minimum
  green).
* The safety layer stays authoritative: it may delay priority but nothing bypasses yellow, all-red,
  minimum green or the transition rules. Its single extension is a capped longer green
  (`priority_max_green`, 90 s instead of 60 s) while a green is held for an approaching vehicle.
* Green corridor: every junction on the route is PLANNED → PREPARING (ETA within 60 s) → ACTIVE →
  PASSED; downstream junctions are prepared when the vehicle is still upstream.
* Several vehicles: score = priority / (1 + ETA / 30 s); same-direction vehicles are served
  together, conflicting ones in score order, a junction already given to one vehicle keeps it until
  it passes, and every conflict decision is logged.
* Recovery: priority is released at each junction as soon as the vehicle has passed; the queue held
  red is measured, served once if it waited too long, and the normal (predictive / adaptive / RL)
  controller resumes — no hard reset.
* Prediction: forecasts and the predictive controller keep running; emergency priority overrides
  them only at the affected junction and only during the approach.
* RL: policies run unchanged behind the layer (RL → manager → safety layer → SUMO); emergency-aware
  RL training is future work.

## 99.3 Evaluation

Every scenario is run with paired seeds with priority off and on, and the report separates
emergency-vehicle metrics (travel time, delay, stops at junctions, corridor success, ETA error) from
normal-traffic metrics (wait, queue, travel time, throughput, maximum wait, fairness, recovery).
Results: `docs/experiments.md` §6 — e.g. on the grid the ambulance's delay falls from 23.6 s to 7.3 s
and it no longer stops at any junction, at a cost of about +1.6 % average wait for normal traffic;
the cost reaches +7.6 % in the evening peak.

