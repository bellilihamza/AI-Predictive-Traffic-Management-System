# Reinforcement learning (milestone 3)

> Optional layer (spec rule 7): install with `pip install -r requirements-rl.txt`.
> Everything else works without it. Trained and evaluated on **synthetic / simulated** data only.

## 1. Safety first

The agent never sets the lights itself (spec §40):

```text
RL policy ──► KEEP / SWITCH ──► SafetyLayer ──► validated phase ──► TraCI ──► SUMO
```

`SafetyLayer` (`src/control/safety.py`) is the same one every other controller uses: GREEN →
YELLOW (3 s) → ALL_RED (1 s) → GREEN, min green 10 s, max green 60 s. Tests drive the
environment with an agent that always presses SWITCH and one that always presses KEEP and
check that every logged phase sequence is legal and every green lasts 10–60 s
(`tests/simulation/test_rl.py`).

## 2. MDP

| Element | Definition | Code |
|---|---|---|
| Decision points | once a switch is allowed (green ≥ min green), then every 5 s while green; nothing is asked during yellow / all-red | `DecisionSchedule` |
| Actions | `Discrete(2)`: 0 = keep the current green, 1 = request a switch (spec §37) | `SumoSignalEnv` |
| Observation (`ppo`) | 23 values in [0, 1]: per approach queue/40, mean waiting/120 s, density, vehicles/80, time since green/120 s; NS-green and EW-green flags; time in phase / max green | `build_observation` |
| Observation (`ppo_pred`) | the above + predicted arrivals/min per approach over the next 5 min (/30, from `random_forest_v1`) + a "forecast available" flag (28 values) | `build_observation` |
| Reward per decision | − 1.0 · mean halted vehicles / 10 − 0.5 · mean waiting / 60 s + 0.2 · departures / 5 − 1.0 · [an approach with vehicles red > 90 s] − 0.05 · [agent-triggered switch] | `compute_reward` |
| Episode | random 1-hour window of a random **training-week** day, random SUMO seed; the preceding 5 min are driven by the adaptive controller (realistic start, not rewarded) | `SumoSignalEnv.reset` |

The observation and the decision schedule live in one module
(`src/control/rl/observation.py`) used by both the environment and the deployed
`RLController`, so the policy sees exactly the same inputs at the same moments in training
and in deployment. The observation is built from `TrafficState` only (spec rule 5).

## 3. Training protocol

* Algorithm: PPO (stable-baselines3), `MlpPolicy` 64×64, 4 parallel SUMO environments
  (libsumo, one per process), γ = 0.98 (one step ≈ 5 s, so ≈ 4 min effective horizon),
  learning rate 3e-4, n_steps 512, batch 256, 10 epochs, entropy 0.01, clip 0.2, seed 0.
* Observation and reward normalisation: `VecNormalize`; the observation statistics are
  stored next to the policy (`obs_normalization.json`) and applied by `RLController`.
* Data split shared with the prediction model: episodes come from the **training weeks**
  (2026-03-02 … 03-22); every 50k decisions the current policy drives two **validation**
  days (Mon 2026-03-23, Fri 2026-03-27) for the full 16 hours, and the checkpoint with the
  lowest average waiting time is kept. The **test week** is used only for the final comparison.
* Output: `models/rl/<ppo|ppo_pred>_v<N>/` with `model.zip`, `obs_normalization.json`,
  `metadata.json` (all settings, seeds, days, evaluations), `learning_curve.csv`,
  `evaluations.csv`. Versions are never overwritten. Policies are small (~170 KB) and committed.

```powershell
python -m src.control.rl.train --variant ppo
python -m src.control.rl.train --variant ppo_pred
python scripts/evaluate_days.py --split test --controllers fixed_tuned adaptive predictive rl rl_pred
python -m src.simulation.scenario_runner --controller rl --scenario morning_peak --gui   # watch it
```

## 4. First attempt (`ppo_v1`) and what changed

`ppo_v1` asked the agent every 5 s from the first green second and used raw (un-normalised)
observations and rewards. It collapsed to pressing SWITCH almost always (≈ 93–100 % of
decisions), i.e. cycling at the 10 s minimum green, and later in training became unstable
(validation wait 13.95 s at 150k decisions, 29 s at 300k). Two likely causes:

1. During the first 10 s of every green a SWITCH request has no effect (the safety layer
   defers it), so most decisions were meaningless and credit assignment was hard.
2. Observation values were tiny (most around 0.01–0.1) and reward magnitude varied strongly with
   the time of day.

`ppo_v2` onwards: the agent is asked only once a switch is possible, observations and rewards
are normalised, and the throughput weight was reduced from 0.5 to 0.2. `ppo_v1` is kept in
`models/rl/` for the record and is not used in the comparison.

## 5. Results (test week, details in `docs/experiments.md` section 4)

| Controller | Avg wait (s) | vs adaptive | PM peak wait | Incident windows wait | Worst dir wait |
|---|---:|---:|---:|---:|---:|
| adaptive | 6.44 | – | 8.54 | 14.07 | 7.18 |
| predictive | 6.30 | −2.1 % | 8.23 | 11.81 | 7.66 |
| rl (`ppo_v2`) | 6.77 | +5.2 % | 8.00 | 24.57 | 9.29 |
| rl_pred (`ppo_pred_v1`) | 6.62 | +2.8 % | 7.94 | 23.25 | 8.74 |

The learned policies are competitive in regular busy periods (best PM-peak and Friday results)
but generalise poorly to strong, rare surges and are less fair across directions. Overall they
do not beat the reactive adaptive controller in this setting. The two validation days
over-estimated RL (they contained no surge and a heavy Friday).

## 6. Limitations

* One isolated intersection with two phases; the action space is the simplest one (keep/switch).
* Trained on 21 synthetic days; the agent has not seen other demand patterns or networks.
* Checkpoint selection uses only two validation days.
* One training seed per variant: RL results vary between seeds, and that variance was not measured.
* Training and evaluation are in SUMO; a learned policy must never control real signals without
  certified hardware, independent safety systems and authorisation (spec §96).

## 7. Multi-agent RL on the 2×2 grid (`ppo_grid_v1`, milestone 5)

**Design.** One PPO policy is shared by the four junctions (parameter sharing), and each junction
is one agent:
* **Observation:** the usual 23 values of its own `TrafficState` plus a "may act now" flag
  (24 values).
* **Action:** keep / switch, through that junction's own `SafetyLayer`.
* **Reward:** `compute_reward` on its own states, with the same weights as above.
* **Clock:** all junctions step together on one network clock (`AlignedDecisionSchedule`: every
  5 s while a green may be ended). A junction that may not act (yellow, all-red, before the
  minimum green) gets flag 0 and keeps its phase. The flag is the lesson of `ppo_v1`, whose ignored
  actions carried no signal.
* **Deployment:** the `marl` controller (`build_controllers("marl")` on a network) creates one
  `RLController` per junction around one loaded copy of the policy, asked on the same clock with
  the flag set to 1. Controllers still see only their own junction's `TrafficState`.
* **Interaction:** agents interact only through the traffic they send each other. There is no
  communication and no neighbour reward.

**Training.**
* `python -m src.control.rl.train --variant ppo_grid`, with `src/control/rl/grid_environment.py`:
  4 SUMO grid simulations in worker processes × 4 junctions = 16 agents in one
  stable-baselines3 `VecEnv`.
* Episodes, PPO settings, `VecNormalize`, training days and the 2 validation days are the same as
  for `ppo_v2`.
* 1 204 224 junction steps (each junction sees about as much experience as `ppo_v2` had in total),
  1 900 junction-episodes, **50 min on a 4-core laptop CPU**. A 20 000-step pilot measured the
  speed first.

Validation (2 days) by checkpoint, mean wait in s:

| Checkpoint | 200k | 400k | 600k | 800k | 1.0M | 1.2M | final (selected) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Validation wait | 11.73 | **19.63** | 11.11 | 11.12 | 11.09 | 11.13 | **11.02** |

Training was unstable: the policy collapsed at 400k (worst-direction wait 39 s), then recovered
and stayed on a plateau of about 11.1 s.

**Test week** (grid, 7 held-out days, same seeds as `docs/experiments.md` §5.5; details in §5.6):

| Controller | Avg wait (s) | vs adaptive (paired) | Days lower | Incident window | Max queue | Worst dir wait | Jain |
|---|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 10.17 | – | – | 9.04 | 15.6 | 11.33 | 0.992 |
| **marl** (`ppo_grid_v1`) | 10.52 | **+3.4 %** | 1/7 | 10.26 | 17.6 | 11.79 | **0.994** |
| predictive (random forest) | 10.21 | +0.4 % | – | 9.27 | 14.7 | 12.67 | 0.980 |

**Reading.**
* **The shared multi-agent policy does not beat the adaptive controller.** It is +3.4 % on mean
  wait, worse on 6 of 7 days, with its largest losses on the quiet weekend days (Saturday +9.6 %, Sunday +11.1 %). It
  is close on weekdays (Friday −1.3 %). The 95 % paired interval is −0.0 % … +6.9 %, so "worse" is
  borderline (`docs/evidence.md`).
* That is the same picture as the single intersection (`rl` +5.2 %).
* It is worse in the one incident window (+13.5 %) and has longer maximum queues.
* It has the **highest fairness** (Jain 0.994), though not distinguishable from adaptive (+0.1 %,
  interval −0.4 % … +0.7 %). Its worst-served approach waits 6.5–7.0 % less than under either
  predictive variant.
* Learning from four junctions at once did not overcome the limits found in section 5.

**Limitations.**
* One training seed; checkpoint selection on 2 validation days (the instability at 400k shows
  how fragile one run is).
* Independent learners: no neighbour reward, no communication, no coordination signal.
* Synthetic demand, SUMO only. A learned policy must never control real signals (spec §96).
