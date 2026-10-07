"""Read-only access to stored history, models and experiment results.

Every network keeps its own history database (datasets/traffic.db for the
single intersection, datasets/traffic_<network>.db otherwise) and its own
forecast model, so the methods take a ``network`` name.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import PROJECT_ROOT, AppConfig, available_networks, load_emergency_scenarios, load_scenarios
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
    def __init__(self, cfg: AppConfig, database_url: str | None = None,
                 network_urls: dict[str, str] | None = None) -> None:
        """``database_url`` is the single intersection's database; ``network_urls`` overrides others (tests)."""
        self.cfg = cfg
        self._urls = {"single": database_url, **(network_urls or {})}
        self._repos: dict[str, TrafficRepository] = {}
        self.repo = self.repository("single")

    def repository(self, network: str = "single") -> TrafficRepository:
        if network not in self._repos:
            engine = get_engine(self._urls.get(network), network)
            init_db(engine)
            self._repos[network] = TrafficRepository(engine)
        return self._repos[network]

    def network_cfg(self, network: str = "single") -> AppConfig:
        """Config running on ``network``; raises ConfigurationError for an unknown name."""
        return self.cfg.with_network(network)

    # ------------------------------------------------------------ intersections
    def networks(self) -> list[str]:
        return available_networks()

    def intersections(self, network: str = "single") -> list[dict[str, Any]]:
        cfg = self.network_cfg(network)
        name = ("Synthetic 4-arm intersection (SUMO)" if network == "single"
                else "Synthetic 4-arm intersection {} of network {} (SUMO)")
        return [{"id": c.id, "name": name.format(c.id, network), "tls_id": c.tls_id, "network": cfg.net.name,
                 "approaches": dict(c.approaches), "lanes_per_approach": self.cfg.controllers.fixed_tuned.lanes_per_approach,
                 "signal": {"min_green": self.cfg.signal.min_green, "max_green": self.cfg.signal.max_green,
                            "yellow": self.cfg.signal.yellow, "all_red": self.cfg.signal.all_red},
                 "data_label": "synthetic/simulated"} for c in cfg.intersections]

    def network(self, name: str = "single") -> dict[str, Any]:
        """Topology for drawing: junction and entry positions (SUMO coordinates, metres) and internal links."""
        net = self.network_cfg(name).net
        sumo_net = _sumo_net(str(net.net_file))

        def coord(node_id: str) -> dict[str, float]:
            x, y = sumo_net.getNode(node_id).getCoord()
            return {"x": round(x, 1), "y": round(y, 1)}

        junctions = [{"id": i.id, **coord(sumo_net.getEdge(next(iter(i.approaches.values()))).getToNode().getID()),
                      "approaches": dict(i.approaches)} for i in net.intersections]
        links = [{"from": up, "to": j, "direction": d}
                 for j in net.ids for d in i_dirs(net, j) if (up := net.upstream(j, d)) is not None]
        entries = [{"name": k, "junction": e.junction, "direction": e.direction,
                    **coord(sumo_net.getEdge(e.in_edge).getFromNode().getID())} for k, e in net.entries.items()]
        return {"name": net.name, "junctions": junctions, "links": links, "entries": entries,
                "link_length_m": net.link_length_m, "data_label": "synthetic/simulated"}

    def scenarios(self, network: str = "single") -> list[dict[str, Any]]:
        """Demand scenarios of the network, then its emergency scenarios (``emergency: true``)."""
        if network == "single":
            data = load_scenarios()["scenarios"]
        else:
            from src.simulation.network_demand import network_demand_config

            data = network_demand_config(self.network_cfg(network).net).get("scenarios", {})
        out = [{"name": n, "description": s.get("description", ""), "emergency": False} for n, s in data.items()]
        out += [{"name": n, "description": s.get("description", ""), "emergency": True}
                for n, s in load_emergency_scenarios().items() if s["network"] == network]
        return out

    def emergency_options(self, network: str = "single") -> dict[str, Any]:
        """Vehicle types (with priority) and entry/exit points for dispatching an emergency vehicle."""
        from src.simulation.emergency_source import EMERGENCY_VTYPES, entry_points

        cfg = self.network_cfg(network)
        return {"types": [{"type": t, "priority": cfg.emergency.priority.get(t)} for t in EMERGENCY_VTYPES],
                "endpoints": sorted(entry_points(cfg.net)), "enabled": cfg.emergency.enabled}

    # ------------------------------------------------------------------ models
    def prediction_meta(self, network: str = "single") -> dict[str, Any] | None:
        """Metadata of the network's forecast model: the configured one, else the newest trained on that network."""
        cfg = self.network_cfg(network)
        configured = cfg.net.prediction_model if network != "single" else cfg.controllers.predictive.model
        metas = [m for m in self._model_metas(self.cfg.prediction.models_dir)
                 if m.get("network", "single") == network]
        for m in metas:
            if m["model_id"] == configured:
                return m
        return metas[-1] if metas else None

    def forecaster_available(self, network: str = "single") -> bool:
        meta = self.prediction_meta(network)
        return meta is not None and (self.cfg.prediction.models_dir / meta["model_id"] / "model.joblib").is_file()

    def prediction_split(self, network: str = "single") -> dict[str, str]:
        """date -> train | val | test for the network's prediction model (empty if none)."""
        meta = self.prediction_meta(network)
        if not meta:
            return {}
        return {d: split for split, days in meta["data_window"].items() for d in days}

    @staticmethod
    def _model_metas(directory: Path) -> list[dict[str, Any]]:
        metas = []
        for f in sorted(directory.glob("*/metadata.json"), key=lambda p: p.stat().st_mtime):
            metas.append(json.loads(f.read_text(encoding="utf-8")))
        return metas

    def models(self) -> dict[str, Any]:
        prediction = [{
            "model_id": m["model_id"], "name": m["name"], "created_at": m.get("created_at"),
            "network": m.get("network", "single"), "neighbour_features": m.get("neighbour_features", False),
            "test_skill_vs_persistence": m.get("test_skill"), "test_metrics": m.get("test_metrics"),
            "test_skill_by_group": m.get("test_skill_by_group"),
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
    def history_days(self, network: str = "single") -> list[dict[str, Any]]:
        runs = self.repository(network).runs("history")
        if runs.empty:
            return []
        split = self.prediction_split(network)
        runs = runs.sort_values("start_time")
        return [{"run_id": r.id, "date": str(pd.Timestamp(r.start_time).date()), "day_type": r.day_type,
                 "split": split.get(str(pd.Timestamp(r.start_time).date()), "unused"),
                 "avg_waiting_time": (r.metrics or {}).get("avg_waiting_time")} for r in runs.itertuples()]

    def history(self, run_id: str, network: str = "single", intersection: str | None = None) -> dict[str, Any]:
        """One stored day of one junction (default: the network's first), with the offline forecast."""
        cfg = self.network_cfg(network)
        intersection = intersection or cfg.net.ids[0]
        if intersection not in cfg.net.ids:
            raise KeyError(intersection)
        all_obs = self.repository(network).observations(None, run_ids=[run_id])
        if all_obs.empty:
            raise KeyError(run_id)
        obs = all_obs[all_obs["intersection_id"] == intersection] if network != "single" else all_obs
        if obs.empty:
            raise KeyError(intersection)
        series = obs.pivot_table(index="timestamp", columns="direction",
                                 values=["arrivals", "queue_length", "vehicle_count"], aggfunc="first")
        series.columns = [f"{d}_{m}" for m, d in series.columns]
        series = series.reset_index()
        forecast = self._offline_forecast(all_obs, network, intersection)
        if forecast is not None:
            series = series.merge(forecast, on="timestamp", how="left")
        day = str(pd.Timestamp(obs["timestamp"].min()).date())
        events = self.repository(network).events()
        if not events.empty:
            events = events[(events["run_id"] == run_id) & (events["intersection_id"] == intersection)]
        return {
            "run_id": run_id, "network": network, "intersection_id": intersection, "date": day,
            "split": self.prediction_split(network).get(day, "unused"),
            "data_label": "synthetic/simulated",
            "forecast_note": ("Forecasts recomputed offline with the current model. On 'train'/'val' days they are "
                              "in-sample and look better than on unseen 'test' days."),
            "rows": _records(series),
            "events": _records(events[["direction", "kind", "start", "end", "magnitude"]]) if not events.empty else [],
        }

    def _offline_forecast(self, obs: pd.DataFrame, network: str, intersection: str) -> pd.DataFrame | None:
        """Model forecast of arrivals over the next 5 minutes vs what actually arrived (one junction)."""
        meta = self.prediction_meta(network)
        model = _load_forecaster(str(self.cfg.prediction.models_dir), meta["model_id"]) if meta else None
        if model is None:
            return None
        from src.prediction.features import FEATURE_COLUMNS, build_features

        net = self.network_cfg(network).net if network != "single" else None
        features = list(getattr(model, "features", FEATURE_COLUMNS))
        feats = build_features(obs, (5,), with_targets=True, history_minutes=self.cfg.prediction.history_minutes,
                               network=net)
        if net is not None:
            feats = feats[feats["intersection_id"] == intersection]
        ok = feats[features].notna().all(axis=1)
        if not ok.any():
            return None
        pred = model.predict(feats.loc[ok])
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
            config = d.parent / "config.json"
            network = json.loads(config.read_text(encoding="utf-8")).get("network", "single") if config.is_file() \
                else "single"
            days.append({"id": d.parent.name, "split": d.parent.name.rsplit("-", 1)[-1], "network": network,
                         "days": sorted(runs["day"].unique().tolist()), "summary": _records(summary)})
        scenarios = []
        for f in sorted(SCENARIO_EVAL_DIR.glob("*/summary.csv")):
            scenarios.append({"id": f.parent.name, "summary": _records(pd.read_csv(f))})
        return {"data_label": "synthetic/simulated", "day_evaluations": days, "scenario_comparisons": scenarios}


def i_dirs(net: Any, junction: str) -> list[str]:
    return list(net.intersection(junction).approaches)


@lru_cache(maxsize=4)
def _sumo_net(net_file: str):
    import sumolib

    return sumolib.net.readNet(net_file)


@lru_cache(maxsize=4)
def _load_forecaster(models_dir: str, model_id: str):
    from src.prediction.registry import load_model, resolve_model_path

    try:
        model, _ = load_model(resolve_model_path(Path(models_dir), model_id))
    except FileNotFoundError:
        return None
    estimator = getattr(model, "estimator", None)
    if estimator is not None and "n_jobs" in estimator.get_params():
        estimator.set_params(n_jobs=1)
    return model
