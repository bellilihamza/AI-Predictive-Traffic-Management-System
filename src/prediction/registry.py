"""Versioned storage of trained prediction models (spec section 71: never overwrite)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import joblib

from src.prediction.models.baseline import ForecastModel

_VERSION_RE = re.compile(r"^(?P<name>.+)_v(?P<version>\d+)$")


def next_version(models_dir: Path, name: str) -> int:
    versions = [int(m["version"]) for p in models_dir.glob(f"{name}_v*")
                if (m := _VERSION_RE.match(p.name)) and m["name"] == name]
    return max(versions, default=0) + 1


def save_model(model: ForecastModel, models_dir: Path, metadata: dict[str, Any]) -> tuple[str, Path]:
    """Save under ``<name>_v<N>/`` with a new N; an existing directory is never reused."""
    models_dir.mkdir(parents=True, exist_ok=True)
    version = next_version(models_dir, model.name)
    model_id = f"{model.name}_v{version}"
    path = models_dir / model_id
    path.mkdir(exist_ok=False)
    joblib.dump(model, path / "model.joblib")
    (path / "metadata.json").write_text(json.dumps({"model_id": model_id, "name": model.name, "version": version,
                                                    **metadata}, indent=2, default=str), encoding="utf-8")
    return model_id, path


def resolve_model_path(models_dir: Path, model_id: str | None = None, network: str = "single") -> Path:
    """Directory of ``model_id``, or of the most recently created model trained on ``network`` when None."""
    if model_id:
        path = models_dir / model_id
        if not (path / "model.joblib").is_file():
            raise FileNotFoundError(f"Model {model_id} not found in {models_dir} (train it with src.prediction.train)")
        return path
    candidates = [p.parent for p in sorted(models_dir.glob("*/model.joblib"), key=lambda p: p.stat().st_mtime)
                  if _network_of(p.parent) == network]
    if not candidates:
        hint = "" if network == "single" else f" --network {network}"
        raise FileNotFoundError(f"No model trained on network {network!r} in {models_dir}; "
                                f"run `python -m src.prediction.train{hint}`")
    return candidates[-1]


def _network_of(path: Path) -> str:
    try:
        return json.loads((path / "metadata.json").read_text(encoding="utf-8")).get("network", "single")
    except (OSError, ValueError):
        return "single"


def load_model(path: Path) -> tuple[ForecastModel, dict[str, Any]]:
    model = joblib.load(path / "model.joblib")
    metadata = json.loads((path / "metadata.json").read_text(encoding="utf-8"))
    return model, metadata
