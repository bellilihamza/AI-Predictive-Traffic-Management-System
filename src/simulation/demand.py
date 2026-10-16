"""Synthetic daily demand: calendar profiles + noise + random incidents.

Everything here is SYNTHETIC / SIMULATED. Given a date and a seed, the result
is fully deterministic, so the historical dataset can be regenerated exactly.
"""

from __future__ import annotations

import copy
import random
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any, Mapping

import yaml

from src.config import PROJECT_ROOT
from src.errors import ConfigurationError
from src.traffic.state import Direction

DEMAND_PROFILES_PATH = PROJECT_ROOT / "configs" / "demand_profiles.yaml"


def load_demand_config(path: str | Path | None = None) -> dict[str, Any]:
    path = Path(path) if path else DEMAND_PROFILES_PATH
    if not path.is_file():
        raise ConfigurationError(f"Demand profile file not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    for key in ("simulation", "day_types", "profiles"):
        if key not in data:
            raise ConfigurationError(f"{path} is missing the '{key}' section")
    return data


def scaled_demand_config(config: Mapping[str, Any], factor: float) -> dict[str, Any]:
    """A copy of ``config`` with every profile value multiplied by ``factor`` (on top of its own
    ``simulation.scale``). The random draws of a day (noise, incidents) depend only on its seed and
    date, so a scaled day is the same day with more (or less) traffic. Used for demand-stress runs
    (docs/preregistration.md §2)."""
    if not factor > 0:
        raise ConfigurationError(f"demand scale must be > 0, got {factor}")
    scaled = copy.deepcopy(dict(config))
    sim = scaled.setdefault("simulation", {})
    sim["scale"] = float(sim.get("scale", 1.0)) * float(factor)
    return scaled


def _minutes(hhmm: str) -> float:
    h, m = str(hhmm).split(":")
    return int(h) * 60 + int(m)


def day_type_of(day: date, day_types: Mapping[str, list[int]]) -> str:
    for name, weekdays in day_types.items():
        if day.weekday() in weekdays:
            return name
    raise ConfigurationError(f"No day type covers weekday {day.weekday()}")


def interpolate(anchors: Mapping[str, float], minute_of_day: float) -> float:
    """Piecewise-linear demand (veh/h) at a clock time given "HH:MM" anchors."""
    points = sorted((_minutes(k), float(v)) for k, v in anchors.items())
    if minute_of_day <= points[0][0]:
        return points[0][1]
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if minute_of_day <= t1:
            return v0 + (v1 - v0) * (minute_of_day - t0) / (t1 - t0)
    return points[-1][1]


@dataclass(frozen=True)
class Incident:
    direction: Direction
    start_s: float          # simulation seconds
    end_s: float
    multiplier: float


@dataclass
class DayDemand:
    """Demand for one simulated day. ``windows`` feed the route file."""

    day: date
    day_type: str
    start: datetime                     # clock time of simulation second 0
    duration_s: int
    seed: int
    windows: list[dict[str, float]]     # realised demand (noise + incidents)
    expected: list[dict[str, float]]    # noise-free calendar profile (what a planner could know)
    incidents: list[Incident] = field(default_factory=list)


def expected_windows(profiles: Mapping[str, Any], day_type: str, start_min: float, end_min: float,
                     bin_minutes: int, shift_min: float = 0.0, scale: float = 1.0) -> list[dict[str, float]]:
    """Noise-free 5-min windows from the calendar profile (bin midpoints)."""
    profile = profiles[day_type]
    windows = []
    t = start_min
    while t < end_min:
        t_end = min(t + bin_minutes, end_min)
        mid = (t + t_end) / 2 - shift_min
        w: dict[str, float] = {"begin": (t - start_min) * 60, "end": (t_end - start_min) * 60}
        for d in Direction:
            w[d.value] = scale * interpolate(profile[d.value], mid)
        windows.append(w)
        t = t_end
    return windows


def generate_day(day: date, seed: int, config: Mapping[str, Any] | None = None) -> DayDemand:
    """Realised demand for ``day``. Same (day, seed) -> same demand."""
    config = config or load_demand_config()
    sim = config["simulation"]
    noise = config.get("noise", {})
    inc_cfg = config.get("incidents", {})
    start_min, end_min = _minutes(sim["start"]), _minutes(sim["end"])
    bin_minutes = int(sim.get("bin_minutes", 5))
    day_type = day_type_of(day, config["day_types"])
    rng = random.Random(f"{seed}-{day.isoformat()}")

    shift = rng.gauss(0.0, float(noise.get("time_shift_sigma_min", 0.0)))
    day_factor = {d: max(0.0, rng.gauss(1.0, float(noise.get("day_factor_sigma", 0.0)))) for d in Direction}
    scale = float(sim.get("scale", 1.0))
    expected = expected_windows(config["profiles"], day_type, start_min, end_min, bin_minutes, scale=scale)
    shifted = expected_windows(config["profiles"], day_type, start_min, end_min, bin_minutes, shift, scale)

    incidents: list[Incident] = []
    if rng.random() < float(inc_cfg.get("probability_per_day", 0.0)):
        lo, hi = _minutes(inc_cfg.get("earliest", sim["start"])), _minutes(inc_cfg.get("latest", sim["end"]))
        begin_min = rng.uniform(lo, hi)
        duration = rng.uniform(*inc_cfg.get("duration_min", [10, 30]))
        incidents.append(Incident(
            direction=rng.choice(list(Direction)),
            start_s=round((begin_min - start_min) * 60),
            end_s=round((begin_min + duration - start_min) * 60),
            multiplier=round(rng.uniform(*inc_cfg.get("multiplier", [2.0, 3.0])), 2),
        ))

    windows = []
    bin_sigma = float(noise.get("bin_sigma", 0.0))
    for w in shifted:
        realised = {"begin": w["begin"], "end": w["end"]}
        for d in Direction:
            value = w[d.value] * day_factor[d] * max(0.0, rng.gauss(1.0, bin_sigma))
            for inc in incidents:
                if inc.direction is d and w["begin"] < inc.end_s and w["end"] > inc.start_s:
                    value *= inc.multiplier
            realised[d.value] = round(value, 1)
        windows.append(realised)

    start = datetime.combine(day, time(0, 0)) + timedelta(minutes=start_min)
    return DayDemand(day=day, day_type=day_type, start=start, duration_s=int((end_min - start_min) * 60),
                     seed=seed, windows=windows, expected=expected, incidents=incidents)


def hourly_expected_demand(demand: DayDemand, interval_s: float = 3600.0) -> list[tuple[float, dict[str, float]]]:
    """Mean expected veh/h per approach for each planning interval: [(start_s, {dir: vph}), ...]."""
    out = []
    t = 0.0
    while t < demand.duration_s:
        ws = [w for w in demand.expected if w["begin"] >= t and w["begin"] < t + interval_s]
        if ws:
            out.append((t, {d.value: sum(w[d.value] for w in ws) / len(ws) for d in Direction}))
        t += interval_s
    return out
