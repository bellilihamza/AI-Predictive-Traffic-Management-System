"""Deployed RL controller: a trained policy behind the standard controller interface."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.config import AppConfig
from src.control.base import ControlDecision, TrafficController
from src.control.rl.observation import (
    AlignedDecisionSchedule,
    DecisionSchedule,
    ObservationNormalizer,
    action_reason,
    build_observation,
    with_act_flag,
)
from src.traffic.state import TrafficState

VARIANTS = {"rl": "ppo", "rl_pred": "ppo_pred", "marl": "ppo_grid"}


def resolve_policy_path(models_dir: Path, variant: str, model_id: str | None = None) -> Path:
    """Directory of ``model_id``, or the highest version of ``<variant>_v<N>``."""
    if model_id:
        path = models_dir / model_id
        if not (path / "model.zip").is_file():
            raise FileNotFoundError(f"RL policy {model_id} not found in {models_dir}")
        return path
    candidates = []
    for p in models_dir.glob(f"{variant}_v*"):
        suffix = p.name[len(variant) + 2:]
        if suffix.isdigit() and (p / "model.zip").is_file():
            candidates.append((int(suffix), p))
    if not candidates:
        raise FileNotFoundError(f"No trained {variant} policy in {models_dir}; run `python -m src.control.rl.train`")
    return max(candidates)[1]


class RLController(TrafficController):
    """Queries the policy at the same moments as during training; the SafetyLayer still decides.

    The policy only proposes KEEP or SWITCH. Its action probabilities are put
    in the decision reason for explainability.
    """

    def __init__(self, policy: Any, *, use_prediction: bool, max_green: float, decision_interval: float,
                 min_green_gate: float = 0.0, normalizer: ObservationNormalizer | None = None,
                 name: str = "rl", model_version: str = "unknown", aligned: bool = False) -> None:
        self.policy = policy
        self.use_prediction = use_prediction
        self.needs_prediction = use_prediction
        self.max_green = max_green
        self.normalizer = normalizer
        self.name = name
        self.model_version = model_version
        # Multi-agent policy (``marl``): asked on the network-wide clock, with a "may act now" flag (always 1 here,
        # since the controller is only queried when it may act), exactly as in the grid training environment.
        self.aligned = aligned
        self._schedule = (AlignedDecisionSchedule if aligned else DecisionSchedule)(decision_interval, min_green_gate)

    @classmethod
    def from_registry(cls, cfg: AppConfig, controller_name: str, model_id: str | None = None) -> "RLController":
        from stable_baselines3 import PPO  # optional dependency

        path = resolve_policy_path(cfg.rl.models_dir, VARIANTS[controller_name], model_id)
        meta = json.loads((path / "metadata.json").read_text(encoding="utf-8"))
        policy = PPO.load(path / "model.zip", device="cpu")
        return cls.from_policy(cfg, policy, meta, path, controller_name)

    @classmethod
    def from_policy(cls, cfg: AppConfig, policy: Any, meta: dict[str, Any], path: Path,
                    controller_name: str) -> "RLController":
        """A controller around an already loaded policy (one policy shared by every junction for ``marl``)."""
        norm_path = path / "obs_normalization.json"
        normalizer = (ObservationNormalizer.from_dict(json.loads(norm_path.read_text(encoding="utf-8")))
                      if norm_path.is_file() else None)
        return cls(policy, use_prediction=meta["use_prediction"], max_green=cfg.signal.max_green,
                   decision_interval=meta["decision_interval"], min_green_gate=meta.get("min_green_gate", 0.0),
                   normalizer=normalizer, name=controller_name, model_version=meta["model_id"],
                   aligned=meta.get("schedule") == "aligned")

    def reset(self) -> None:
        self._schedule.reset()

    def decide(self, state: TrafficState, prediction: Any | None = None) -> ControlDecision:
        if not self._schedule.should_query(state):
            return ControlDecision.keep(rule="rl_wait")
        obs = build_observation(state, prediction, self.max_green, self.use_prediction)
        if self.aligned:
            obs = with_act_flag(obs, True)
        if self.normalizer is not None:
            obs = self.normalizer(obs)
        action, probabilities = self._act(obs)
        reason = {"rule": "rl", "model": self.model_version, **action_reason(probabilities, action)}
        return ControlDecision.switch(**reason) if action == 1 else ControlDecision.keep(**reason)

    def _act(self, obs) -> tuple[int, Any]:
        action, _ = self.policy.predict(obs, deterministic=True)
        tensor, _ = self.policy.policy.obs_to_tensor(obs)
        probs = self.policy.policy.get_distribution(tensor).distribution.probs.detach().cpu().numpy()[0]
        return int(action), probs
