"""Saved forecasters on days they have never seen: inference only (docs/preregistration.md §6).

Nothing is fitted. Rows are built with the training code (``prepare_dataset``), so they are exactly
the rows a test week gets. Candidates:
* each saved model (``model.joblib``) and the historical average stored with it (``fallback.joblib``,
  fitted on train + validation like the model);
* persistence, which has no parameters.

Before scoring, the data must hold exactly the expected days, none of which may be in any model's
``data_window`` (train / validation / test), and the model files may be checked against their
pre-registered sha256.

Primary metric: MAE of the arrivals in the next 5 minutes (``y_arrivals_5``). The difference
between two candidates gets a day-level block bootstrap interval: whole days are resampled and the
pooled MAEs recomputed. Decision rule: candidate A is **better** than B only if A's MAE is at least
``BETTER_BY`` (3 %) lower *and* the interval of A − B lies below 0; otherwise "not better".
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

import joblib
import numpy as np
import pandas as pd

from src.prediction.evaluate import evaluate_model, skill
from src.prediction.models.baseline import PersistenceModel
from src.prediction.registry import load_model

PRIMARY_TARGET = "y_arrivals_5"
BETTER_BY = 0.03


class LeakageError(ValueError):
    """The evaluation data overlap the models' own data, or are not the expected days."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


@dataclass
class Candidate:
    label: str                     # model id, "<model id>/fallback" or "persistence"
    model: Any
    columns: list[str]
    sha256: str | None
    metadata: dict[str, Any] | None = None


def load_candidates(models_dir: Path, model_ids: Sequence[str], targets: Sequence[str]) -> list[Candidate]:
    """The saved models, their stored historical averages, and persistence. Nothing is fitted
    (persistence only records the target names)."""
    persistence = PersistenceModel().fit(pd.DataFrame(), pd.DataFrame(columns=list(targets)))
    out = [Candidate("persistence", persistence, [], None)]
    for model_id in model_ids:
        path = Path(models_dir) / model_id
        model, meta = load_model(path)
        features = list(meta["features"])
        out.append(Candidate(model_id, model, model.input_columns(features), sha256_file(path / "model.joblib"), meta))
        fallback = path / "fallback.joblib"
        if fallback.is_file():
            fb = joblib.load(fallback)
            out.append(Candidate(f"{model_id}/fallback", fb, fb.input_columns(features), sha256_file(fallback), meta))
    return out


def check_checksums(candidates: Sequence[Candidate], expected: dict[str, str]) -> None:
    by_label = {c.label: c for c in candidates}
    for label, digest in expected.items():
        if label not in by_label:
            raise LeakageError(f"no candidate {label!r} to check against its pre-registered sha256")
        if by_label[label].sha256 != digest.lower():
            raise LeakageError(f"{label}: sha256 {by_label[label].sha256} differs from the pre-registered {digest}")


def data_days(data: pd.DataFrame) -> list[str]:
    return sorted({d.isoformat() for d in pd.to_datetime(data["timestamp"]).dt.date})


def check_no_leakage(data: pd.DataFrame, candidates: Sequence[Candidate], expected_days: Sequence[str] | None) -> None:
    days = set(data_days(data))
    if expected_days is not None and days != set(expected_days):
        extra, missing = sorted(days - set(expected_days)), sorted(set(expected_days) - days)

        def span(d: list[str]) -> str:
            return "none" if not d else d[0] if len(d) == 1 else f"{d[0]} to {d[-1]}"   # ASCII: console message

        raise LeakageError(f"the data are not exactly the expected days: {len(extra)} unexpected ({span(extra)}), "
                           f"{len(missing)} missing ({span(missing)})")
    for c in candidates:
        if c.metadata is None:
            continue
        seen = {d for split in (c.metadata.get("data_window") or {}).values() for d in split}
        overlap = sorted(days & seen)
        if overlap:
            raise LeakageError(f"{c.label} was trained, validated or tested on {overlap[:5]}")


def predict_all(data: pd.DataFrame, candidates: Sequence[Candidate], targets: Sequence[str]) -> dict[str, pd.DataFrame]:
    preds = {}
    for c in candidates:
        p = c.model.predict(data[c.columns] if c.columns else data)
        preds[c.label] = pd.DataFrame(np.asarray(p[list(targets)], dtype=float), columns=list(targets), index=data.index)
    return preds


def metrics(data: pd.DataFrame, preds: dict[str, pd.DataFrame], targets: Sequence[str],
            mape_min_actual: float = 1.0) -> dict[str, dict[str, Any]]:
    """Per candidate: metrics per target and skill against persistence (mean MAE ratio over targets)."""
    table = {label: evaluate_model(p, data[list(targets)], mape_min_actual) for label, p in preds.items()}
    reference = table["persistence"]
    return {label: {"targets": m, "skill": skill(m, reference)} for label, m in table.items()}


def day_errors(data: pd.DataFrame, preds: dict[str, pd.DataFrame], target: str = PRIMARY_TARGET) -> pd.DataFrame:
    """Sum of absolute errors and row count per day, for every candidate (columns '<label>' and 'n')."""
    day = pd.to_datetime(data["timestamp"]).dt.date.map(lambda d: d.isoformat())
    frame = pd.DataFrame({label: (p[target] - data[target]).abs() for label, p in preds.items()})
    frame["n"] = 1
    return frame.groupby(day.values).sum().sort_index()


def compare(per_day: pd.DataFrame, a: str, b: str, *, resamples: int = 10_000, seed: int = 20261016,
            better_by: float = BETTER_BY, confidence: float = 0.95) -> dict[str, Any]:
    """Pooled MAE of a and b, their difference a − b, a day-level bootstrap interval and the verdict."""
    sa, sb, n = (per_day[c].to_numpy(dtype=float) for c in (a, b, "n"))
    mae_a, mae_b = sa.sum() / n.sum(), sb.sum() / n.sum()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(n), size=(resamples, len(n)))
    diffs = (sa[idx].sum(axis=1) - sb[idx].sum(axis=1)) / n[idx].sum(axis=1)
    alpha = (1 - confidence) / 2
    lo, hi = (float(x) for x in np.quantile(diffs, [alpha, 1 - alpha]))
    rel = (mae_a - mae_b) / mae_b * 100 if mae_b else float("nan")
    better = rel <= -better_by * 100 and hi < 0
    return {"a": a, "b": b, "days": int(len(n)), "rows": int(n.sum()), "mae_a": mae_a, "mae_b": mae_b,
            "difference": mae_a - mae_b, "relative_pct": rel, "ci_low": lo, "ci_high": hi,
            "ci_low_pct": lo / mae_b * 100 if mae_b else float("nan"),
            "ci_high_pct": hi / mae_b * 100 if mae_b else float("nan"),
            "interval_excludes_0": hi < 0 or lo > 0, "verdict": "better" if better else "not better"}


def planned_comparisons(model_ids: Sequence[str]) -> list[tuple[str, str, str]]:
    """(role, a, b): the first model against its stored historical average is primary; every other
    pair is secondary (docs/preregistration.md §4, F1-F3)."""
    out = []
    for i, m in enumerate(model_ids):
        out.append(("primary" if i == 0 else "secondary", m, f"{m}/fallback"))
    for i, m in enumerate(model_ids):
        for other in model_ids[i + 1:]:
            out.append(("secondary", m, other))
    for m in model_ids:
        out.append(("secondary", m, "persistence"))
    out.append(("secondary", f"{model_ids[0]}/fallback", "persistence"))
    return out


def group_masks(data: pd.DataFrame) -> dict[str, pd.Series]:
    """Internal approaches vs external arms on a network (as in src/prediction/train.py)."""
    if "is_internal" not in data.columns:
        return {}
    return {"internal": data["is_internal"] == 1, "external": data["is_internal"] == 0}
