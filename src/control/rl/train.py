"""Train a PPO signal policy in SUMO (spec sections 35-39, 63).

Usage:
    python -m src.control.rl.train --variant ppo          # observation without forecasts
    python -m src.control.rl.train --variant ppo_pred     # observation includes forecasts (Predictive + RL)
    python -m src.control.rl.train --variant ppo --timesteps 20000   # quick run
    python -m src.control.rl.train --variant ppo_grid     # multi-agent: one shared policy for every grid junction

``ppo_grid`` (milestone 5) trains one policy on all junctions of a network at once
(src/control/rl/grid_environment.py); its timesteps count junction steps (agent samples).

Episodes are random one-hour windows of the *training-week* days (same split as
the prediction model). Every ``eval_every`` steps the current policy controls
whole validation-week days (``rl.eval_days``); the checkpoint with the lowest
average waiting time is kept. Output: models/rl/<variant>_v<N>/ with
model.zip, metadata.json, learning_curve.csv and evaluations.csv. Existing
versions are never overwritten.
"""

from __future__ import annotations

import argparse
import json
import shutil
import tempfile
import time
from datetime import date, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import AppConfig, load_config
from src.control.rl.agent import RLController
from src.control.rl.observation import ObservationNormalizer, observation_names
from src.logging_config import setup_logging
from src.prediction.registry import load_model, next_version, resolve_model_path
from src.simulation.history import GENERATED_DIR, prepare_any_day
from src.simulation.scenario_runner import load_predictor, run_simulation


def training_days(cfg: AppConfig, prediction_model: str | None) -> tuple[list[str], str]:
    """Training dates of the prediction model, so RL and prediction share one split."""
    network = cfg.net.name if len(cfg.net.ids) > 1 else "single"
    _, meta = load_model(resolve_model_path(cfg.prediction.models_dir, prediction_model, network))
    return list(meta["data_window"]["train"]), meta["model_id"]


def min_green_gate(cfg: AppConfig) -> float:
    return cfg.signal.min_green if cfg.controllers.rl.query_after_min_green else 0.0


def evaluate_policy(model: Any, cfg: AppConfig, use_prediction: bool, prediction_model: str | None,
                    days: list[str], out_dir: Path, normalizer: ObservationNormalizer | None = None,
                    demand_seed: int = 2026, sumo_seed: int = 101) -> dict[str, float]:
    """Run the policy on whole days; returns mean metrics over the days."""
    from src.simulation.history import day_seed

    def make(name: str) -> RLController:
        return RLController(model, use_prediction=use_prediction, max_green=cfg.signal.max_green,
                            decision_interval=cfg.controllers.rl.decision_interval,
                            min_green_gate=min_green_gate(cfg), normalizer=normalizer, name=name,
                            aligned=len(cfg.net.ids) > 1)

    # On a network: one controller per junction around the same (shared) policy.
    controller = make("rl_eval") if len(cfg.net.ids) == 1 else {i: make("marl_eval") for i in cfg.net.ids}
    rows = []
    for d in days:
        day = date.fromisoformat(d)
        _, spec = prepare_any_day(day, demand_seed, cfg, out_dir=out_dir / "demand" / d)
        predictor = load_predictor(cfg, prediction_model) if use_prediction else None
        r = run_simulation("rl_eval", spec, seed=day_seed(sumo_seed, day), cfg=cfg, output_root=out_dir,
                           controller=controller, predictor=predictor, keep_tripinfo=False, write_timeseries=False)
        rows.append(r.metrics)
    df = pd.DataFrame(rows)
    keys = ["avg_waiting_time", "avg_queue_length", "max_queue_length", "avg_travel_time", "worst_direction_avg_wait"]
    return {k: float(df[k].mean()) for k in keys}


def main(argv: list[str] | None = None) -> None:
    from stable_baselines3 import PPO
    from stable_baselines3.common.callbacks import BaseCallback
    from stable_baselines3.common.monitor import Monitor
    from stable_baselines3.common.vec_env import SubprocVecEnv, VecNormalize

    from src.control.rl.environment import SumoSignalEnv

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--variant", choices=["ppo", "ppo_pred", "ppo_grid"], required=True)
    parser.add_argument("--network", default=None, help="network for ppo_grid (default: grid)")
    parser.add_argument("--timesteps", type=int, default=None)
    parser.add_argument("--n-envs", type=int, default=None)
    parser.add_argument("--eval-every", type=int, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--prediction-model", default=None)
    parser.add_argument("--config", default=None)
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    grid = args.variant == "ppo_grid"
    if grid:
        cfg = cfg.with_network(args.network or "grid")
        if len(cfg.net.ids) < 2:
            raise SystemExit("ppo_grid needs a multi-intersection network")
    elif args.network:
        raise SystemExit("--network only applies to --variant ppo_grid")
    setup_logging("WARNING")
    rl = cfg.rl
    use_prediction = args.variant == "ppo_pred"
    timesteps = args.timesteps or rl.total_timesteps
    n_envs = args.n_envs or rl.n_envs
    eval_every = args.eval_every or rl.eval_every
    seed = rl.seed if args.seed is None else args.seed
    days, pred_model_id = training_days(cfg, args.prediction_model or (None if grid else cfg.controllers.predictive.model))
    if set(days) & set(rl.eval_days):
        raise SystemExit("Evaluation days overlap the training days")

    scratch = GENERATED_DIR / "rl_training"
    scratch.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=f"{args.variant}_", dir=scratch))
    ppo_kwargs = dict(rl.ppo)
    net_arch = ppo_kwargs.pop("net_arch", [64, 64])

    def make_env(rank: int):
        def _init():
            env = SumoSignalEnv(days, cfg=cfg, use_prediction=use_prediction, prediction_model=pred_model_id,
                                work_dir=work / f"env_{rank}")
            return Monitor(env, filename=str(work / f"monitor_{rank}"))
        return _init

    if grid:
        from stable_baselines3.common.vec_env import VecMonitor

        from src.control.rl.grid_environment import GridSignalVecEnv, make_grid_episode_factory

        # n_envs network simulations x 4 junctions = 4 * n_envs agents sharing one policy.
        raw_env = VecMonitor(GridSignalVecEnv(make_grid_episode_factory(days, cfg), n_workers=n_envs),
                             filename=str(work / "monitor_grid"))
    else:
        raw_env = SubprocVecEnv([make_env(i) for i in range(n_envs)])
    raw_env.seed(seed)
    # Observations and rewards differ a lot in scale over the day; running normalisation stabilises PPO.
    vec_env = VecNormalize(raw_env, norm_obs=True, norm_reward=True, clip_obs=10.0, gamma=ppo_kwargs.get("gamma", 0.99))
    model = PPO("MlpPolicy", vec_env, seed=seed, device="cpu", verbose=0,
                policy_kwargs={"net_arch": list(net_arch)}, **ppo_kwargs)

    evaluations: list[dict[str, Any]] = []
    best = {"avg_waiting_time": float("inf"), "path": None}

    class EvalCallback(BaseCallback):
        def __init__(self) -> None:
            super().__init__()
            self.next_eval = eval_every

        def _on_step(self) -> bool:
            if self.num_timesteps >= self.next_eval:
                self.next_eval += eval_every
                run_eval(self.num_timesteps)
            return True

    def run_eval(step: int) -> None:
        t = time.perf_counter()
        normalizer = ObservationNormalizer(vec_env.obs_rms.mean, vec_env.obs_rms.var, vec_env.clip_obs, vec_env.epsilon)
        metrics = evaluate_policy(model, cfg, use_prediction, pred_model_id, list(rl.eval_days), work / "eval",
                                  normalizer)
        ckpt = work / f"checkpoint_{step}.zip"
        model.save(ckpt)
        (work / f"checkpoint_{step}.norm.json").write_text(json.dumps(normalizer.to_dict()), encoding="utf-8")
        evaluations.append({"timesteps": step, **metrics, "eval_seconds": round(time.perf_counter() - t, 1)})
        print(f"[eval] step={step} " + " ".join(f"{k}={v:.2f}" for k, v in metrics.items()), flush=True)
        if metrics["avg_waiting_time"] < best["avg_waiting_time"]:
            best.update(avg_waiting_time=metrics["avg_waiting_time"], path=ckpt, step=step)

    t0 = time.perf_counter()
    print(f"Training {args.variant}: {timesteps} {'junction steps' if grid else 'decisions'}, {n_envs} "
          f"{'network simulations' if grid else 'envs'}, {len(days)} training days, "
          f"eval on {list(rl.eval_days)} every {eval_every}", flush=True)
    model.learn(total_timesteps=timesteps, callback=EvalCallback())
    if not evaluations or evaluations[-1]["timesteps"] < model.num_timesteps:
        run_eval(model.num_timesteps)
    train_seconds = time.perf_counter() - t0
    vec_env.close()

    rl.models_dir.mkdir(parents=True, exist_ok=True)
    version = next_version(rl.models_dir, args.variant)
    model_id = f"{args.variant}_v{version}"
    out = rl.models_dir / model_id
    out.mkdir(exist_ok=False)
    shutil.copy(best["path"], out / "model.zip")
    shutil.copy(best["path"].with_suffix(".norm.json"), out / "obs_normalization.json")
    curves = []
    for f in sorted(work.glob("monitor_*.monitor.csv")):
        df = pd.read_csv(f, skiprows=1)
        df["env"] = f.name.split(".")[0]
        curves.append(df)
    curve = pd.concat(curves).sort_values("t") if curves else pd.DataFrame()
    curve.to_csv(out / "learning_curve.csv", index=False)
    pd.DataFrame(evaluations).to_csv(out / "evaluations.csv", index=False)
    metadata = {
        "model_id": model_id,
        "variant": args.variant,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "data_label": "synthetic/simulated",
        "use_prediction": use_prediction,
        "prediction_model": pred_model_id if use_prediction else None,
        "observation": observation_names(use_prediction) + (["can_act"] if grid else []),
        "network": cfg.net.name if grid else "single",
        "schedule": "aligned" if grid else "per_junction",
        "agents": list(cfg.net.ids) if grid else None,
        "actions": ["KEEP", "SWITCH"],
        "decision_interval": cfg.controllers.rl.decision_interval,
        "min_green_gate": min_green_gate(cfg),
        "normalization": "VecNormalize (observations and rewards); observation stats in obs_normalization.json",
        "reward_weights": dict(rl.reward),
        "episode_seconds": rl.episode_seconds,
        "warmup_seconds": rl.warmup_seconds,
        "training_days": days,
        "eval_days": list(rl.eval_days),
        "timesteps": model.num_timesteps,
        "n_envs": n_envs,
        "seed": seed,
        "ppo": {**dict(rl.ppo)},
        "selected_checkpoint_timesteps": best.get("step"),
        "selected_by": "lowest mean avg_waiting_time on eval_days (validation week)",
        "evaluations": evaluations,
        "episodes": int(len(curve)),
        "training_seconds": round(train_seconds, 1),
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    shutil.rmtree(work, ignore_errors=True)
    print(f"Saved {model_id} (checkpoint at {best.get('step')} steps) to {out} in {train_seconds/60:.1f} min")


if __name__ == "__main__":
    main()
