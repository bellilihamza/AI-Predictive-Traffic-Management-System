"""RL environment and training smoke tests (need SUMO + gymnasium + stable-baselines3)."""

import csv
import json

import numpy as np
import pytest

from src.control.safety import validate_sequence
from src.traffic.state import SignalPhase

pytestmark = [pytest.mark.sumo, pytest.mark.rl]

DAY = "2026-03-03"


@pytest.fixture
def env(tmp_path):
    from src.control.rl.environment import SumoSignalEnv

    e = SumoSignalEnv([DAY], episode_seconds=300, warmup_seconds=60, work_dir=tmp_path)
    yield e
    e.close()


def test_gymnasium_api(env):
    from gymnasium.utils.env_checker import check_env

    check_env(env, skip_render_check=True)


def test_same_seed_same_episode(env):
    def run(seed):
        obs, info = env.reset(seed=seed)
        rewards, done = [], False
        while not done:
            obs, r, done, _, _ = env.step(env.action_space.sample())
            rewards.append(round(r, 6))
        return info["begin"], rewards

    env.action_space.seed(3)
    first = run(7)
    env.action_space.seed(3)
    assert run(7) == first


@pytest.mark.parametrize("action", [0, 1])
def test_agent_cannot_break_signal_safety(env, action):
    """Always KEEP (max green must still force switches) or always SWITCH (min green must hold)."""
    env.reset(seed=1)
    done = False
    while not done:
        _, _, done, _, _ = env.step(action)
    phases = [SignalPhase(p) for _, p, _ in env.phase_log]
    validate_sequence(phases)
    for (_, phase, _), (_, _, duration) in zip(env.phase_log, env.phase_log[1:]):
        if SignalPhase(phase).is_green:
            assert 10 <= duration <= 60
        elif SignalPhase(phase).is_yellow:
            assert duration == 3


def test_tiny_training_run_and_controller(tmp_path):
    """Train a few PPO updates, save the policy, and run it as a controller in the standard loop."""
    from stable_baselines3 import PPO

    from src.config import load_config
    from src.control.rl.agent import RLController
    from src.control.rl.environment import SumoSignalEnv
    from src.simulation.scenario_runner import run_experiment

    env = SumoSignalEnv([DAY], episode_seconds=300, warmup_seconds=60, work_dir=tmp_path / "env")
    model = PPO("MlpPolicy", env, n_steps=64, batch_size=32, n_epochs=1, seed=0, device="cpu", verbose=0)
    model.learn(total_timesteps=128)
    env.close()
    model.save(tmp_path / "model.zip")

    cfg = load_config(env={})
    controller = RLController(PPO.load(tmp_path / "model.zip", device="cpu"), use_prediction=False,
                              max_green=cfg.signal.max_green, decision_interval=5, name="rl", model_version="tiny")
    result = run_experiment("rl", "normal", seed=1, duration=300, drain_limit=300, output_root=tmp_path,
                            experiment_id="EXP-RL", controller=controller, cfg=cfg)
    assert result.metrics["completed_trips"] > 0 and result.metrics["unfinished_vehicles"] == 0
    with (result.output_dir / "signal_actions.csv").open() as f:
        parsed = list(csv.DictReader(f))
    assert parsed
    validate_sequence([SignalPhase.NS_GREEN] + [SignalPhase(r["phase"]) for r in parsed])
    assert any("p_switch" in json.loads(r["reason"]) for r in parsed if r["reason"] not in ("", "{}"))


@pytest.fixture
def grid_episode(tmp_path):
    from src.config import load_config
    from src.control.rl.grid_environment import GridEpisode

    e = GridEpisode([DAY], load_config(env={}).with_network("grid"), episode_seconds=300, warmup_seconds=60,
                    work_dir=tmp_path)
    yield e
    e.close()


@pytest.mark.parametrize("action", [0, 1])
def test_grid_agents_cannot_break_signal_safety(grid_episode, action):
    """Four agents always KEEP (max green must still switch) or always SWITCH (min green must hold)."""
    from src.control.rl.grid_environment import grid_observation_size

    grid_episode.seed(1)
    obs = grid_episode.reset()
    assert obs.shape == (4, grid_observation_size())
    done, steps = False, 0
    while not done:
        assert obs[:, -1].any()                          # every step: some junction may act
        can = obs[:, -1].astype(bool)
        before = dict(grid_episode.episode_info["agent_switches"])
        obs, rewards, done, infos = grid_episode.step([action] * 4)
        steps += 1
        assert rewards.shape == (4,) and np.isfinite(rewards).all()
        for k, j in enumerate(grid_episode.ids):          # an agent that may not act never switches
            if not can[k]:
                assert grid_episode.episode_info["agent_switches"][j] == before[j]
    assert steps > 0 and "episode_info" in infos[0]
    for j, log in grid_episode.phase_log.items():
        validate_sequence([SignalPhase(p) for _, p, _ in log])
        for (_, phase, _), (_, _, duration) in zip(log, log[1:]):
            if SignalPhase(phase).is_green:
                assert 10 <= duration <= 60, j
            elif SignalPhase(phase).is_yellow:
                assert duration == 3, j


def test_grid_vecenv_tiny_training_and_marl_controllers(tmp_path):
    """Shared policy over 4 junction agents: a few PPO updates, saved, then deployed as `marl` on the grid."""
    from functools import partial

    from stable_baselines3 import PPO

    from src.config import load_config
    from src.control.rl.grid_environment import GridEpisode, GridSignalVecEnv
    from src.errors import ConfigurationError
    from src.simulation.scenario_runner import build_controllers, run_experiment, scenario_spec

    cfg = load_config(env={}).with_network("grid")
    venv = GridSignalVecEnv(partial(GridEpisode, [DAY], cfg, episode_seconds=120, warmup_seconds=60,
                                    work_dir=tmp_path / "env"), in_process=True)
    assert venv.num_envs == 4 and venv.junctions == ["A", "B", "C", "D"]
    model = PPO("MlpPolicy", venv, n_steps=32, batch_size=64, n_epochs=1, seed=0, device="cpu", verbose=0)
    model.learn(total_timesteps=256)                      # crosses at least one episode end (auto-reset)
    venv.close()

    policy_dir = tmp_path / "rl" / "ppo_grid_v1"
    policy_dir.mkdir(parents=True)
    model.save(policy_dir / "model.zip")
    (policy_dir / "metadata.json").write_text(json.dumps({
        "model_id": "ppo_grid_v1", "use_prediction": False, "decision_interval": 5, "min_green_gate": 10,
        "schedule": "aligned", "network": "grid"}), encoding="utf-8")
    import dataclasses

    cfg = dataclasses.replace(cfg, rl=dataclasses.replace(cfg.rl, models_dir=tmp_path / "rl"))
    spec = scenario_spec("grid_normal", 300, cfg)
    controllers = build_controllers("marl", cfg, spec)
    assert set(controllers) == {"A", "B", "C", "D"}
    assert len({id(c.policy) for c in controllers.values()}) == 1    # one shared policy
    assert all(c.aligned for c in controllers.values())
    result = run_experiment("marl", "grid_normal", seed=1, duration=300, drain_limit=300, cfg=cfg,
                            output_root=tmp_path / "runs", experiment_id="EXP-MARL")
    assert result.metrics["completed_trips"] > 0
    for j in "ABCD":
        rows = [a for a in result.actions if a["intersection_id"] == j]
        validate_sequence([SignalPhase.NS_GREEN] + [SignalPhase(a["phase"]) for a in rows])
    with pytest.raises(ConfigurationError):
        build_controllers("marl", load_config(env={}), scenario_spec("normal", 300, load_config(env={})))
