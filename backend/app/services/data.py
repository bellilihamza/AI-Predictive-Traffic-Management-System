"""Read-only access to stored history, models and experiment results."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import PROJECT_ROOT, AppConfig, load_scenarios
from src.database.database import get_engine, init_db
from src.database.repository import TrafficRepository

DAY_EVAL_DIR = PROJECT_ROOT / "experiments" / "day_evaluation"
SCENARIO_EVAL_DIR = PROJECT_ROOT / "experiments" / "comparison"
EVAL_METRICS = ["avg_waiting_time", "avg_queue_length", "max_queue_length", "avg_travel_time", "avg_stops",
                "fairness_jain_wait", "worst_direction_avg_wait", "am_peak_avg_waiting_time",
                "pm_peak_avg_waiting_time", "incident_avg_waiting_time"]


def _records(df: pd.DataFrame) -> list[dict[str, Any]]:
    """JSON-safe records (NaN -> None)."""
    return json.loads(df.to_json(orient="records", date_format="iso"))


class DataService:
    def __init__(self, cfg: AppConfig, database_url: str | None = None) -> None:
        self.cfg = cfg
        self.engine = get_engine(database_url)
        init_db(self.engine)
        self.repo = TrafficRepository(self.engine)

    # ------------------------------------------------------------ intersections
    def intersections(self) -> list[dict[str, Any]]:
        c = self.cfg.intersection
        return [{"id": c.id, "name": "Synthetic 4-arm intersection (SUMO)", "tls_id": c.tls_id,
                 "approaches": dict(c.approaches), "lanes_per_approach": self.cfg.controllers.fixed_tuned.lanes_per_approach,
                 "signal": {"min_green": self.cfg.signal.min_green, "max_green": self.cfg.signal.max_green,
                            "yellow": self.cfg.signal.yellow, "all_red": self.cfg.signal.all_red},
                 "data_label": "synthetic/simulated"}]

    def scenarios(self) -> list[dict[str, Any]]:
        data = load_scenarios()
        return [{"name": n, "description": s.get("description", "")} for n, s in data["scenarios"].items()]

    # ------------------------------------------------------------------ models
    def prediction_split(self) -> dict[str, str]:
        """date -> train | val | test for the newest prediction model (empty if none)."""
        meta = self._latest_prediction_meta()
        if not meta:
            return {}
        return {d: split for split, days in meta["data_window"].items() for d in days}

    def _latest_prediction_meta(self) -> dict[str, Any] | None:
        metas = self._model_metas(self.cfg.prediction.models_dir)
        return metas[-1] if metas else None

    @staticmethod
    def _model_metas(directory: Path) -> list[dict[str, Any]]:
        metas = []
        for f in sorted(directory.glob("*/metadata.json"), key=lambda p: p.stat().st_mtime):
            metas.append(json.loads(f.read_text(encoding="utf-8")))
        return metas

    def models(self) -> dict[str, Any]:
        prediction = [{
            "model_id": m["model_id"], "name": m["name"], "created_at": m.get("created_at"),
            "test_skill_vs_persistence": m.get("test_skill"), "test_metrics": m.get("test_metrics"),
            "data_window": {k: [v[0], v[-1]] for k, v in m.get("data_window", {}).items()},
            "available": (self.cfg.prediction.models_dir / m["model_id"] / "model.joblib").is_file(),
        } for m in self._model_metas(self.cfg.prediction.models_dir)]
        rl = [{
            "model_id": m["model_id"], "variant": m.get("variant"), "use_prediction": m.get("use_prediction"),
            "timesteps": m.get("timesteps"), "training_seconds": m.get("training_seconds"),
            "evaluations": m.get("evaluations"),
        } for m in self._model_metas(self.cfg.rl.models_dir)]
        return {"prediction": prediction, "rl": rl}

    # ---------------------------------------------------------------- history
    def history_days(self) -> list[dict[str, Any]]:
        runs = self.repo.runs("history")
        if runs.empty:
            return []
        split = self.prediction_split()
        runs = runs.sort_values("start_time")
        return [{"run_id": r.id, "date": str(pd.Timestamp(r.start_time).date()), "day_type": r.day_type,
                 "split": split.get(str(pd.Timestamp(r.start_time).date()), "unused"),
                 "avg_waiting_time": (r.metrics or {}).get("avg_waiting_time")} for r in runs.itertuples()]

    def history(self, run_id: str) -> dict[str, Any]:
        obs = self.repo.observations(None, run_ids=[run_id])
        if obs.empty:
            raise KeyError(run_id)
        series = obs.pivot_table(index="timestamp", columns="direction",
                                 values=["arrivals", "queue_length", "vehicle_count"], aggfunc="first")
        series.columns = [f"{d}_{m}" for m, d in series.columns]
        series = series.reset_index()
        forecast = self._offline_forecast(obs)
        if forecast is not None:
            series = series.merge(forecast, on="timestamp", how="left")
        day = str(pd.Timestamp(obs["timestamp"].min()).date())
        events = self.repo.events()
        events = events[events["run_id"] == run_id] if not events.empty else events
        return {
            "run_id": run_id, "date": day, "split": self.prediction_split().get(day, "unused"),
            "data_label": "synthetic/simulated",
            "forecast_note": ("Forecasts recomputed offline with the current model. On 'train'/'val' days they are "
                              "in-sample and look better than on unseen 'test' days."),
            "rows": _records(series),
            "events": _records(events[["direction", "kind", "start", "end", "magnitude"]]) if not events.empty else [],
        }

    def _offline_forecast(self, obs: pd.DataFrame) -> pd.DataFrame | None:
        """Model forecast of arrivals over the next 5 minutes vs what actually arrived."""
        model = _load_forecaster(str(self.cfg.prediction.models_dir))
        if model is None:
            return None
        from src.prediction.features import FEATURE_COLUMNS, build_features

        feats = build_features(obs, (5,), with_targets=True, history_minutes=self.cfg.prediction.history_minutes)
        ok = feats[FEATURE_COLUMNS].notna().all(axis=1)
        if not ok.any():
            return None
        pred = model.predict(feats.loc[ok, FEATURE_COLUMNS])
        if "y_arrivals_5" not in pred.columns:
            return None
        feats.loc[ok, "pred"] = pred["y_arrivals_5"].to_numpy()
        out = feats.pivot_table(index="timestamp", columns="direction", values=["pred", "y_arrivals_5"])
        out.columns = [f"{d}_{'forecast' if m == 'pred' else 'actual'}_arrivals_next5" for m, d in out.columns]
        return out.reset_index()

    # ------------------------------------------------------------ experiments
    def experiments(self) -> dict[str, Any]:
        days = []
        for d in sorted(DAY_EVAL_DIR.glob("*/runs.csv")):
            runs = pd.read_csv(d)
            cols = [c for c in EVAL_METRICS if c in runs.columns]
            summary = runs.groupby("controller", sort=False)[cols].mean().reset_index()
            days.append({"id": d.parent.name, "split": d.parent.name.rsplit("-", 1)[-1],
                         "days": sorted(runs["day"].unique().tolist()), "summary": _records(summary)})
        scenarios = []
        for f in sorted(SCENARIO_EVAL_DIR.glob("*/summary.csv")):
            scenarios.append({"id": f.parent.name, "summary": _records(pd.read_csv(f))})
        return {"data_label": "synthetic/simulated", "day_evaluations": days, "scenario_comparisons": scenarios}


@lru_cache(maxsize=2)
def _load_forecaster(models_dir: str):
    from src.prediction.registry import load_model, resolve_model_path

    try:
        model, _ = load_model(resolve_model_path(Path(models_dir)))
    except FileNotFoundError:
        return None
    estimator = getattr(model, "estimator", None)
    if estimator is not None and "n_jobs" in estimator.get_params():
        estimator.set_params(n_jobs=1)
    return model
