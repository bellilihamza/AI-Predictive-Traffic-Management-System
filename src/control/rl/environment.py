"""Gymnasium environment: one signalised intersection in SUMO (spec section 39).

* Action ``Discrete(2)``: 0 = keep the current green, 1 = request a switch.
  Every request goes through the :class:`SafetyLayer` (spec section 40), so
  yellow, all-red, minimum and maximum green are always enforced; a switch
  requested before the minimum green is simply not executed.
* The agent is queried at the first green second of each phase and then every
  ``decision_interval`` seconds while green (:class:`DecisionSchedule`); during
  yellow / all-red the simulation advances without asking.
* Observation: :func:`build_observation` (optionally with forecasts).
* Reward: :func:`compute_reward` over the seconds following a decision.
* Episode: a random window of a random day (default: training-week days), the
  first ``warmup_seconds`` driven by the adaptive controller and not rewarded.
"""

from __future__ import annotations

import os
import random
from datetime import date
from pathlib import Path
from typing import Any, Sequence

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from src.config import AppConfig, load_config
from src.control.adaptive import AdaptiveController
from src.control.base import ControlDecision
from src.control.rl.observation import DecisionSchedule, build_observation, compute_reward, observation_size
from src.control.safety import SafetyLayer
from src.simulation.history import GENERATED_DIR, prepare_day
from src.simulation.sumo_client import SumoClient
from src.simulation.traci_adapter import TraciAdapter
from src.traffic.state import TrafficState

KEEP, SWITCH = 0, 1


class SumoSignalEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(
        self,
        days: Sequence[str],
        *,
        cfg: AppConfig | None = None,
        use_prediction: bool = False,
        prediction_model: str | None = None,
        episode_seconds: int | None = None,
        warmup_seconds: int | None = None,
        decision_interval: float | None = None,
        demand_seed: int = 2026,
        work_dir: Path | None = None,
    ) -> None:
        super().__init__()
        if not days:
            raise ValueError("SumoSignalEnv needs at least one day")
        self.cfg = cfg or load_config()
        self.days = [date.fromisoformat(d) for d in days]
        self.use_prediction = use_prediction
        self.prediction_model = prediction_model
        self.episode_seconds = episode_seconds or self.cfg.rl.episode_seconds
        self.warmup_seconds = self.cfg.rl.warmup_seconds if warmup_seconds is None else warmup_seconds
        self.decision_interval = decision_interval or self.cfg.controllers.rl.decision_interval
        self.demand_seed = demand_seed
        self.work_dir = work_dir or GENERATED_DIR / "rl" / f"worker_{os.getpid()}"
        self.observation_space = spaces.Box(0.0, 1.0, shape=(observation_size(use_prediction),), dtype=np.float32)
        self.action_space = spaces.Discrete(2)

        self._rng = random.Random()
        self._specs: dict[date, Any] = {}
        self._client: SumoClient | None = None
        self._adapter: TraciAdapter | None = None
        self._safety: SafetyLayer | None = None
        self._predictor = None
        self._prediction = None
        gate = self.cfg.signal.min_green if self.cfg.controllers.rl.query_after_min_green else 0.0
        self._schedule = DecisionSchedule(self.decision_interval, gate)
        self._state: TrafficState | None = None
        self._end_time = 0.0
        self.episode_info: dict[str, Any] = {}
        # (sim_time, phase, previous phase duration) for every signal change of the episode.
        self.phase_log: list[tuple[float, str, float]] = []

    # ----------------------------------------------------------------- gym API
    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)
        if seed is not None:
            self._rng.seed(seed)
        options = options or {}
        self._close_sim()

        day = date.fromisoformat(options["day"]) if "day" in options else self._rng.choice(self.days)
        spec = self._spec_for(day)
        latest_start = max(0, int(spec.duration) - self.episode_seconds - self.warmup_seconds)
        begin = int(options.get("begin", self._rng.randint(0, latest_start)))
        sumo_seed = int(options.get("sumo_seed", self._rng.randint(1, 2**31 - 2)))
        self._end_time = begin + self.warmup_seconds + self.episode_seconds

        self._client = SumoClient(
            ["-c", str(spec.sumocfg), "--begin", str(begin), "--end", str(self._end_time + 1),
             "--seed", str(sumo_seed), "--no-step-log", "true", "--no-warnings", "true",
             "--time-to-teleport", "300"],
            sumo_home=self.cfg.sumo.home, backend=self.cfg.sumo.backend,
        ).start()
        self._adapter = TraciAdapter(self._client, self.cfg.intersection, sim_epoch=spec.sim_epoch)
        self._adapter.initialise()
        self._safety = SafetyLayer(self.cfg.signal, start_time=float(begin))
        self._adapter.apply_signal(self._safety.phase)
        self.phase_log = [(float(begin), self._safety.phase.value, 0.0)]
        self._schedule.reset()
        if self.use_prediction:
            self._ensure_predictor()
            self._predictor.reset()
        self._prediction = None

        # Warm-up under the adaptive controller so the agent starts from realistic queues.
        warmup = AdaptiveController(self.cfg.controllers.adaptive, self.cfg.signal)
        state = self._advance()
        while state.sim_time < begin + self.warmup_seconds:
            self._apply(warmup.decide(state, self._prediction), state.sim_time)
            state = self._advance()
        # Hand over at the first moment the agent is allowed to decide.
        while not self._schedule.should_query(state):
            self._apply(ControlDecision.keep(), state.sim_time)
            state = self._advance()
        self._state = state
        self.episode_info = {"day": day.isoformat(), "begin": begin, "sumo_seed": sumo_seed,
                             "episode_return": 0.0, "decisions": 0, "agent_switches": 0}
        return self._obs(), dict(self.episode_info)

    def step(self, action: int):
        if self._state is None or self._safety is None:
            raise RuntimeError("call reset() before step()")
        decision = ControlDecision.switch(rule="rl") if int(action) == SWITCH else ControlDecision.keep(rule="rl")
        update = self._apply(decision, self._state.sim_time)
        agent_switched = bool(update.changed and update.trigger == "controller")

        window: list[TrafficState] = []
        state = self._advance()
        window.append(state)
        while not self._schedule.should_query(state) and state.sim_time < self._end_time:
            self._apply(ControlDecision.keep(), state.sim_time)
            state = self._advance()
            window.append(state)
        self._state = state

        reward, terms = compute_reward(window, agent_switched, self.cfg.rl.reward,
                                       self.cfg.controllers.adaptive.max_red_wait)
        terminated = state.sim_time >= self._end_time
        self.episode_info["episode_return"] += reward
        self.episode_info["decisions"] += 1
        self.episode_info["agent_switches"] += int(agent_switched)
        info = {"reward_terms": terms, "sim_time": state.sim_time, "phase": state.intersection().signal_phase.value}
        if terminated:
            info["episode"] = dict(self.episode_info)
            self._close_sim()
        return self._obs(), reward, terminated, False, info

    def close(self) -> None:
        self._close_sim()

    # ---------------------------------------------------------------- helpers
    def _spec_for(self, day: date):
        if day not in self._specs:
            _, spec = prepare_day(day, self.demand_seed, self.cfg, out_dir=self.work_dir / day.isoformat())
            self._specs[day] = spec
        return self._specs[day]

    def _ensure_predictor(self) -> None:
        if self._predictor is None:
            from src.simulation.scenario_runner import load_predictor

            self._predictor = load_predictor(self.cfg, self.prediction_model)

    def _advance(self) -> TrafficState:
        self._client.step()
        state = self._adapter.get_traffic_state()
        if self._predictor is not None:
            new = self._predictor.update(state)
            if new is not None:
                self._prediction = new
        return state

    def _apply(self, decision: ControlDecision, now: float):
        update = self._safety.update(now, decision)
        if update.changed:
            self._adapter.apply_signal(update.phase)
            self.phase_log.append((now, update.phase.value, update.previous_duration))
        return update

    def _obs(self) -> np.ndarray:
        return build_observation(self._state, self._prediction, self.cfg.signal.max_green, self.use_prediction)

    def _close_sim(self) -> None:
        if self._client is not None:
            self._client.close()
        self._client = None
        self._adapter = None
