"""RL environment and training smoke tests (need SUMO + gymnasium + stable-baselines3)."""

import csv
import json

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
