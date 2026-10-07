"""Webster's method for demand-tuned fixed-time signal plans.

Used to build a *fair* fixed-time baseline: green splits and cycle length are
derived from the expected demand instead of an arbitrary 30/30 split.

Reference: F. V. Webster, "Traffic Signal Settings", Road Research Technical
Paper 39, 1958. Optimum cycle C0 = (1.5 L + 5) / (1 - Y), effective green
split proportional to each phase's critical flow ratio y_i = q_i / s.

Simplifications (documented in docs/experiments.md):
* lost time per phase = yellow + all-red (the intergreen);
* displayed green = effective green;
* critical flow of a phase group = the busier approach's flow per lane;
* permissive left turns are not penalised in the saturation flow.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from src.control.base import clamp_green
from src.traffic.state import Direction, PhaseGroup


@dataclass(frozen=True)
class WebsterPlan:
    cycle: float
    greens: dict[PhaseGroup, float]
    flow_ratios: dict[PhaseGroup, float]
    oversaturated: bool


def critical_lane_flows(approach_vph: Mapping[str, float], lanes_per_approach: int) -> dict[PhaseGroup, float]:
    """Critical per-lane flow (veh/h) of each phase group."""
    if lanes_per_approach <= 0:
        raise ValueError("lanes_per_approach must be positive")
    return {
        g: max(float(approach_vph.get(d.value, 0.0)) for d in g.directions) / lanes_per_approach
        for g in PhaseGroup
    }


def webster_plan(
    critical_flows: Mapping[PhaseGroup, float],
    *,
    saturation_flow: float = 1800.0,
    lost_time_per_phase: float = 4.0,
    min_green: float = 10.0,
    max_green: float = 60.0,
    min_cycle: float = 40.0,
    max_cycle: float = 120.0,
    max_flow_ratio: float = 0.9,
) -> WebsterPlan:
    """Cycle length and green per phase group.

    When the sum of flow ratios reaches ``max_flow_ratio`` the intersection is
    treated as (near-)oversaturated: the maximum cycle is used and greens are
    still split by flow ratio.
    """
    if saturation_flow <= 0:
        raise ValueError("saturation_flow must be positive")
    ratios = {g: max(0.0, float(critical_flows.get(g, 0.0))) / saturation_flow for g in PhaseGroup}
    total_ratio = sum(ratios.values())
    lost = lost_time_per_phase * len(PhaseGroup)

    oversaturated = total_ratio >= max_flow_ratio
    if oversaturated:
        cycle = max_cycle
    else:
        cycle = min(max_cycle, max(min_cycle, (1.5 * lost + 5.0) / (1.0 - total_ratio)))

    effective = cycle - lost
    if total_ratio == 0:
        greens = {g: effective / len(PhaseGroup) for g in PhaseGroup}
    else:
        greens = {g: effective * ratios[g] / total_ratio for g in PhaseGroup}
    greens = {g: round(clamp_green(v, min_green, max_green), 1) for g, v in greens.items()}
    return WebsterPlan(cycle=round(sum(greens.values()) + lost, 1), greens=greens,
                       flow_ratios=ratios, oversaturated=oversaturated)


def average_window_demand(windows: list[Mapping], begin: float = 0.0, end: float | None = None) -> dict[str, float]:
    """Time-weighted mean veh/h per approach over scenario windows in [begin, end)."""
    end = end if end is not None else max(float(w["end"]) for w in windows)
    totals = {d.value: 0.0 for d in Direction}
    span = 0.0
    for w in windows:
        overlap = min(end, float(w["end"])) - max(begin, float(w["begin"]))
        if overlap <= 0:
            continue
        span += overlap
        for d in Direction:
            totals[d.value] += float(w.get(d.value, 0.0)) * overlap
    if span == 0:
        return totals
    return {k: v / span for k, v in totals.items()}
