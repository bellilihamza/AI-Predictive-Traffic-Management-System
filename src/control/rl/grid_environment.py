"""Multi-agent RL on a network: every junction is one agent of one shared PPO policy (milestone 5).

* One SUMO simulation of the whole network per worker process. All junctions step together on one
  clock: :class:`AlignedDecisionSchedule`, every ``decision_interval`` seconds while green.
* Each junction is one sub-environment of a stable-baselines3 ``VecEnv`` (``num_envs`` = workers x
  junctions), so a single policy learns from the experience of every junction (parameter sharing).
* Observation per junction: :func:`build_observation` of its own ``TrafficState`` plus "may act now"
  (:func:`with_act_flag`). When a junction may not act (yellow, all-red, before the minimum green) its
  action is ignored and it keeps its phase.
* Reward per junction: :func:`compute_reward` over its own states since the previous step. Agents only
  interact through the traffic they send each other (independent learners, shared parameters).
* Every signal change of every junction goes through that junction's own :class:`SafetyLayer`.
* Episodes as in :class:`SumoSignalEnv`: a random one-hour window of a random training-week day,
  random SUMO seed, the first ``warmup_seconds`` driven by the adaptive controller and not rewarded.
"""

from __future__ import annotations

import multiprocessing as mp
import os
import random
from datetime import date
from pathlib import Path
from typing import Any, Callable, Sequence

import numpy as np
from gymnasium import spaces
from stable_baselines3.common.vec_env.base_vec_env import VecEnv

from src.config import AppConfig, load_config
from src.control.adaptive import AdaptiveController
from src.control.base import ControlDecision
from src.control.rl.observation import (
    AlignedDecisionSchedule,
    build_observation,
    compute_reward,
    observation_size,
    with_act_flag,
)
from src.control.safety import SafetyLayer
from src.errors import ConfigurationError
from src.simulation.history import GENERATED_DIR, prepare_network_day
from src.simulation.sumo_client import SumoClient
from src.simulation.traci_adapter import TraciAdapter
from src.traffic.state import TrafficState

KEEP, SWITCH = 0, 1


def grid_observation_size() -> int:
    return observation_size(False) + 1


class GridEpisode:
    """One network simulation driven for all junctions at once (runs inside one worker process)."""

    def __init__(self, days: Sequence[str], cfg: AppConfig, *, episode_seconds: int | None = None,
                 warmup_seconds: int | None = None, decision_interval: float | None = None,
                 demand_seed: int = 2026, work_dir: Path | None = None) -> None:
        if not days:
            raise ValueError("GridEpisode needs at least one day")
        if len(cfg.net.ids) < 2:
            raise ConfigurationError("the multi-agent environment needs a multi-intersection network")
        self.cfg = cfg
        self.ids = list(cfg.net.ids)
        self.days = [date.fromisoformat(d) for d in days]
        self.episode_seconds = episode_seconds or cfg.rl.episode_seconds
        self.warmup_seconds = cfg.rl.warmup_seconds if warmup_seconds is None else warmup_seconds
        interval = decision_interval or cfg.controllers.rl.decision_interval
        gate = cfg.signal.min_green if cfg.controllers.rl.query_after_min_green else 0.0
        self.schedule = AlignedDecisionSchedule(interval, gate)   # stateless: one serves every junction
        self.demand_seed = demand_seed
        self.work_dir = work_dir or GENERATED_DIR / "rl_grid" / f"worker_{os.getpid()}"
        self._rng = random.Random()
        self._specs: dict[date, Any] = {}
        self._client: SumoClient | None = None
        self._adapters: dict[str, TraciAdapter] = {}
        self._safety: dict[str, SafetyLayer] = {}
        self._states: dict[str, TrafficState] = {}
        self._can: dict[str, bool] = {}
        self._end_time = 0.0
        self.episode_info: dict[str, Any] = {}
        # Per junction: (sim_time, phase, previous phase duration) for every signal change of the episode.
        self.phase_log: dict[str, list[tuple[float, str, float]]] = {}

    def seed(self, seed: int | None) -> None:
        if seed is not None:
            self._rng.seed(seed)

    # ------------------------------------------------------------------- episode
    def reset(self, options: dict | None = None) -> np.ndarray:
        options = options or {}
        self.close()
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
        for inter in self.cfg.net.intersections:
            adapter = TraciAdapter(self._client, inter, sim_epoch=spec.sim_epoch)
            adapter.initialise()
            safety = SafetyLayer(self.cfg.signal, start_time=float(begin))
            adapter.apply_signal(safety.phase)
            self._adapters[inter.id], self._safety[inter.id] = adapter, safety
            self.phase_log[inter.id] = [(float(begin), safety.phase.value, 0.0)]

        # Warm-up under one adaptive controller per junction, so the agents start from realistic queues.
        warmup = {i: AdaptiveController(self.cfg.controllers.adaptive, self.cfg.signal) for i in self.ids}
        states = self._advance()
        while self._now(states) < begin + self.warmup_seconds:
            for i in self.ids:
                self._apply(i, warmup[i].decide(states[i], None), self._now(states))
            states = self._advance()
        # Hand over on the first tick at which some junction may act.
        while not any((can := self._can_act(states)).values()):
            self._keep_all(states)
            states = self._advance()
        self._states, self._can = states, can
        self.episode_info = {"day": day.isoformat(), "begin": begin, "sumo_seed": sumo_seed,
                             "episode_return": {i: 0.0 for i in self.ids}, "steps": 0,
                             "decisions": {i: 0 for i in self.ids}, "agent_switches": {i: 0 for i in self.ids}}
        return self._obs()

    def step(self, actions: Sequence[int]) -> tuple[np.ndarray, np.ndarray, bool, list[dict[str, Any]]]:
        if self._client is None:
            raise RuntimeError("call reset() before step()")
        now = self._now(self._states)
        switched: dict[str, bool] = {}
        for k, i in enumerate(self.ids):
            requested = int(actions[k]) == SWITCH and self._can[i]
            decision = ControlDecision.switch(rule="marl") if requested else ControlDecision.keep(rule="marl")
            update = self._apply(i, decision, now)
            switched[i] = bool(update.changed and update.trigger == "controller")
            self.episode_info["decisions"][i] += int(self._can[i])
            self.episode_info["agent_switches"][i] += int(switched[i])

        windows: dict[str, list[TrafficState]] = {i: [] for i in self.ids}
        states = self._advance()
        for i in self.ids:
            windows[i].append(states[i])
        while not any((can := self._can_act(states)).values()) and self._now(states) < self._end_time:
            self._keep_all(states)
            states = self._advance()
            for i in self.ids:
                windows[i].append(states[i])
        self._states, self._can = states, can

        rewards = np.zeros(len(self.ids), dtype=np.float32)
        infos: list[dict[str, Any]] = []
        for k, i in enumerate(self.ids):
            rewards[k], terms = compute_reward(windows[i], switched[i], self.cfg.rl.reward,
                                               self.cfg.controllers.adaptive.max_red_wait)
            self.episode_info["episode_return"][i] += float(rewards[k])
            infos.append({"junction": i, "reward_terms": terms, "can_act": bool(can[i]),
                          "phase": states[i].intersection().signal_phase.value})
        self.episode_info["steps"] += 1
        done = self._now(states) >= self._end_time
        obs = self._obs()
        if done:
            for info in infos:
                info["episode_info"] = dict(self.episode_info)
            self.close()
        return obs, rewards, done, infos

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
        self._client = None
        self._adapters, self._safety = {}, {}

    # ------------------------------------------------------------------- helpers
    def _spec_for(self, day: date):
        if day not in self._specs:
            _, spec = prepare_network_day(day, self.demand_seed, self.cfg, out_dir=self.work_dir / day.isoformat())
            self._specs[day] = spec
        return self._specs[day]

    def _advance(self) -> dict[str, TrafficState]:
        self._client.step()
        return {i: self._adapters[i].get_traffic_state() for i in self.ids}

    @staticmethod
    def _now(states: dict[str, TrafficState]) -> float:
        return next(iter(states.values())).sim_time

    def _can_act(self, states: dict[str, TrafficState]) -> dict[str, bool]:
        return {i: self.schedule.should_query(states[i]) for i in self.ids}

    def _keep_all(self, states: dict[str, TrafficState]) -> None:
        now = self._now(states)
        for i in self.ids:
            self._apply(i, ControlDecision.keep(), now)

    def _apply(self, junction: str, decision: ControlDecision, now: float):
        update = self._safety[junction].update(now, decision)
        if update.changed:
            self._adapters[junction].apply_signal(update.phase)
            self.phase_log[junction].append((now, update.phase.value, update.previous_duration))
        return update

    def _obs(self) -> np.ndarray:
        return np.stack([with_act_flag(build_observation(self._states[i], None, self.cfg.signal.max_green, False),
                                       self._can.get(i, False)) for i in self.ids])


def _worker(remote, parent_remote, factory: Callable[[], GridEpisode]) -> None:
    """Worker process: owns one GridEpisode (one libsumo simulation) and serves the VecEnv's commands."""
    parent_remote.close()
    episode = factory()
    try:
        while True:
            cmd, data = remote.recv()
            if cmd == "reset":
                episode.seed(data.get("seed"))
                remote.send(episode.reset(data.get("options")))
            elif cmd == "step":
                obs, rewards, done, infos = episode.step(data)
                if done:   # VecEnv convention: return the next episode's first observation
                    for k, info in enumerate(infos):
                        info["terminal_observation"] = obs[k]
                    obs = episode.reset()
                remote.send((obs, rewards, done, infos))
            elif cmd == "ids":
                remote.send(episode.ids)
            elif cmd == "close":
                episode.close()
                remote.send(None)
                break
    finally:
        episode.close()
        remote.close()


class _InProcess:
    """Same protocol as a worker pipe, in this process (tests, single simulation)."""

    def __init__(self, factory: Callable[[], GridEpisode]) -> None:
        self.episode = factory()
        self._reply: Any = None

    def send(self, message) -> None:
        cmd, data = message
        if cmd == "reset":
            self.episode.seed(data.get("seed"))
            self._reply = self.episode.reset(data.get("options"))
        elif cmd == "step":
            obs, rewards, done, infos = self.episode.step(data)
            if done:
                for k, info in enumerate(infos):
                    info["terminal_observation"] = obs[k]
                obs = self.episode.reset()
            self._reply = (obs, rewards, done, infos)
        elif cmd == "ids":
            self._reply = self.episode.ids
        elif cmd == "close":
            self.episode.close()
            self._reply = None

    def recv(self):
        return self._reply


class GridSignalVecEnv(VecEnv):
    """``n_workers`` network simulations x J junctions as one stable-baselines3 VecEnv of J * n_workers agents."""

    def __init__(self, factory: Callable[[], GridEpisode], n_workers: int = 1, in_process: bool = False) -> None:
        if in_process and n_workers != 1:
            raise ValueError("in-process mode runs exactly one simulation")
        if in_process:
            self._remotes: list[Any] = [_InProcess(factory)]
            self._processes: list[mp.Process] = []
        else:
            ctx = mp.get_context("spawn")
            pipes = [ctx.Pipe() for _ in range(n_workers)]
            self._remotes = [parent for parent, _ in pipes]
            self._processes = []
            for parent, child in pipes:
                p = ctx.Process(target=_worker, args=(child, parent, factory), daemon=True)
                p.start()
                self._processes.append(p)
                child.close()
        for r in self._remotes:
            r.send(("ids", None))
        ids = [r.recv() for r in self._remotes]
        self.junctions = ids[0]
        self.n_workers = n_workers
        self._closed = False
        size = grid_observation_size()
        super().__init__(len(self.junctions) * n_workers, spaces.Box(0.0, 1.0, shape=(size,), dtype=np.float32),
                         spaces.Discrete(2))

    def _split(self, values: np.ndarray) -> list[np.ndarray]:
        j = len(self.junctions)
        return [values[w * j:(w + 1) * j] for w in range(self.n_workers)]

    def reset(self) -> np.ndarray:
        j = len(self.junctions)
        for w, r in enumerate(self._remotes):
            r.send(("reset", {"seed": self._seeds[w * j], "options": self._options[w * j] or None}))
        obs = np.concatenate([r.recv() for r in self._remotes])
        self._reset_seeds()
        self._reset_options()
        return obs

    def step_async(self, actions: np.ndarray) -> None:
        for r, a in zip(self._remotes, self._split(np.asarray(actions))):
            r.send(("step", a.tolist()))

    def step_wait(self):
        results = [r.recv() for r in self._remotes]
        obs = np.concatenate([o for o, _, _, _ in results])
        rewards = np.concatenate([rw for _, rw, _, _ in results])
        dones = np.concatenate([np.full(len(self.junctions), d) for _, _, d, _ in results])
        infos = [info for _, _, _, i in results for info in i]
        return obs, rewards, dones, infos

    def close(self) -> None:
        if self._closed:
            return
        for r in self._remotes:
            r.send(("close", None))
        for r in self._remotes:
            r.recv()
        for p in self._processes:
            p.join(timeout=30)
        self._closed = True

    def get_attr(self, attr_name: str, indices=None) -> list[Any]:
        if attr_name == "render_mode":
            return [None for _ in self._get_indices(indices)]
        raise AttributeError(f"GridSignalVecEnv does not expose {attr_name!r}")

    def set_attr(self, attr_name: str, value: Any, indices=None) -> None:
        raise AttributeError("GridSignalVecEnv has no settable attributes")

    def env_method(self, method_name: str, *method_args, indices=None, **method_kwargs) -> list[Any]:
        raise AttributeError("GridSignalVecEnv has no per-agent methods")

    def env_is_wrapped(self, wrapper_class, indices=None) -> list[bool]:
        return [False for _ in self._get_indices(indices)]


def make_grid_episode_factory(days: Sequence[str], cfg: AppConfig | None = None, **kwargs) -> Callable[[], GridEpisode]:
    """A picklable factory (for spawned worker processes)."""
    from functools import partial

    return partial(GridEpisode, list(days), cfg or load_config().with_network("grid"), **kwargs)
