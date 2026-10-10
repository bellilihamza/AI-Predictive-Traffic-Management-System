"""Observation, reward and decision timing shared by the RL environment and the deployed controller.

Pure Python + NumPy: no SUMO, no torch. Using the same code in training and in
deployment guarantees the agent sees identical inputs in both (spec rule 5:
built from TrafficState only).
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import numpy as np

from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction, SignalPhase, TrafficState

# Normalisation constants (values above are clipped to 1).
QUEUE_NORM = 40.0          # vehicles per approach
WAIT_NORM = 120.0          # seconds
COUNT_NORM = 80.0          # vehicles per approach (about the jam capacity of 2 x 300 m)
RED_NORM = 120.0           # seconds since green
ARRIVAL_RATE_NORM = 30.0   # predicted arrivals per minute per approach
PREDICTION_HORIZON = 5     # minutes; the forecast horizon used in the observation

# Reward normalisation: each term is roughly O(1) at busy times.
REWARD_QUEUE_NORM = 10.0
REWARD_WAIT_NORM = 60.0
REWARD_THROUGHPUT_NORM = 5.0

PER_APPROACH = ("queue", "waiting", "density", "vehicles", "red_time")


def observation_size(use_prediction: bool) -> int:
    base = len(Direction) * len(PER_APPROACH) + 3          # + NS green, EW green, time in phase
    return base + (len(Direction) + 1 if use_prediction else 0)  # + predicted rates, forecast available


def observation_names(use_prediction: bool) -> list[str]:
    names = [f"{d.value}_{f}" for d in Direction for f in PER_APPROACH] + ["ns_green", "ew_green", "time_in_phase"]
    if use_prediction:
        names += [f"{d.value}_predicted_rate" for d in Direction] + ["forecast_available"]
    return names


def build_observation(state: TrafficState, prediction: TrafficPrediction | None, max_green: float,
                      use_prediction: bool) -> np.ndarray:
    """Normalised observation vector in [0, 1] (spec section 36)."""
    inter = state.intersection()
    values: list[float] = []
    for d in Direction:
        ds = inter[d]
        values += [
            ds.queue_length / QUEUE_NORM,
            ds.waiting_time / WAIT_NORM,
            ds.density,
            ds.vehicle_count / COUNT_NORM,
            ds.time_since_green / RED_NORM,
        ]
    phase = inter.signal_phase
    values += [float(phase == SignalPhase.NS_GREEN), float(phase == SignalPhase.EW_GREEN),
               inter.time_in_phase / max_green]
    if use_prediction:
        usable = isinstance(prediction, TrafficPrediction) and PREDICTION_HORIZON in prediction.horizons
        for d in Direction:
            values.append(prediction.arrival_rate(d, PREDICTION_HORIZON) / ARRIVAL_RATE_NORM if usable else 0.0)
        values.append(float(usable))
    return np.clip(np.asarray(values, dtype=np.float32), 0.0, 1.0)


def compute_reward(states: Sequence[TrafficState], agent_switched: bool, weights: Mapping[str, float],
                   max_red_wait: float) -> tuple[float, dict[str, float]]:
    """Reward for the seconds that followed one agent decision (spec section 38).

    reward = - w_queue * mean halted vehicles / 10
             - w_wait * mean waiting time over approaches / 60
             + w_throughput * vehicles that left the approaches / 5
             - w_starvation * [an approach with vehicles red > max_red_wait at the end]
             - w_switch * [the agent requested a switch that the safety layer executed]
    """
    if not states:
        raise ValueError("compute_reward needs at least one state")
    inters = [s.intersection() for s in states]
    queue = float(np.mean([sum(i[d].queue_length for d in Direction) for i in inters]))
    wait = float(np.mean([np.mean([i[d].waiting_time for d in Direction]) for i in inters]))
    throughput = float(sum(i[d].throughput for i in inters for d in Direction))
    last = inters[-1]
    starving = float(any(last[d].vehicle_count > 0 and last[d].time_since_green > max_red_wait for d in Direction))
    terms = {
        "queue": -weights.get("queue", 0.0) * queue / REWARD_QUEUE_NORM,
        "wait": -weights.get("wait", 0.0) * wait / REWARD_WAIT_NORM,
        "throughput": weights.get("throughput", 0.0) * throughput / REWARD_THROUGHPUT_NORM,
        "starvation": -weights.get("starvation", 0.0) * starving,
        "switch": -weights.get("switch", 0.0) * float(agent_switched),
    }
    return float(sum(terms.values())), terms


class DecisionSchedule:
    """When the agent is asked: as soon as a green phase may be ended, then every ``interval`` s while green.

    With ``min_green`` > 0 the agent is only queried once the safety layer
    would actually allow a switch, so every decision it makes has an effect.
    Used by both the environment and :class:`RLController`, so the deployed
    agent is queried at exactly the moments it was trained on.
    """

    def __init__(self, interval: float, min_green: float = 0.0) -> None:
        if interval <= 0:
            raise ValueError("decision interval must be positive")
        self.interval = interval
        self.min_green = min_green
        self.reset()

    def reset(self) -> None:
        self._was_eligible = False
        self._next_query = float("-inf")

    def should_query(self, state: TrafficState) -> bool:
        inter = state.intersection()
        if not inter.signal_phase.is_green or inter.time_in_phase < self.min_green:
            self._was_eligible = False
            return False
        due = (not self._was_eligible) or state.sim_time >= self._next_query
        self._was_eligible = True
        if due:
            self._next_query = state.sim_time + self.interval
        return due


class AlignedDecisionSchedule(DecisionSchedule):
    """Like :class:`DecisionSchedule`, but on one clock shared by all junctions of a network.

    A junction may act at every multiple of ``interval`` seconds while its green may be ended. The
    multi-agent grid environment steps all junctions together on that clock, and the deployed
    ``marl`` controller uses the same schedule, so each junction is asked at identical moments in
    training and in use.
    """

    def should_query(self, state: TrafficState) -> bool:
        inter = state.intersection()
        if not inter.signal_phase.is_green or inter.time_in_phase < self.min_green:
            return False
        ticks = state.sim_time / self.interval
        return abs(ticks - round(ticks)) < 1e-6


def with_act_flag(obs: np.ndarray, can_act: bool) -> np.ndarray:
    """Observation for the shared multi-agent policy: the usual vector + 1 if this junction may act now."""
    return np.append(obs, np.float32(can_act)).astype(np.float32)


class ObservationNormalizer:
    """Running-statistics normalisation saved from training (stable-baselines3 VecNormalize)."""

    def __init__(self, mean, var, clip: float = 10.0, epsilon: float = 1e-8) -> None:
        self.mean = np.asarray(mean, dtype=np.float32)
        self.var = np.asarray(var, dtype=np.float32)
        self.clip = clip
        self.epsilon = epsilon

    def __call__(self, obs: np.ndarray) -> np.ndarray:
        return np.clip((obs - self.mean) / np.sqrt(self.var + self.epsilon), -self.clip, self.clip).astype(np.float32)

    def to_dict(self) -> dict[str, Any]:
        return {"mean": self.mean.tolist(), "var": self.var.tolist(), "clip": self.clip, "epsilon": self.epsilon}

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> "ObservationNormalizer":
        return cls(d["mean"], d["var"], d.get("clip", 10.0), d.get("epsilon", 1e-8))


def action_reason(probabilities: Any, action: int) -> dict[str, Any]:
    return {"rl_action": "SWITCH" if action == 1 else "KEEP",
            "p_keep": round(float(probabilities[0]), 3), "p_switch": round(float(probabilities[1]), 3)}


