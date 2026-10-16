"""Reactive adaptive controller (spec section 33).

Uses only the *current* traffic state: queue length, waiting time and density.
No prediction. Green is extended while the served approaches carry more
"pressure" than the waiting ones, and handed over when the waiting side's
pressure is clearly larger (hysteresis), when the served side is empty, or
when the waiting side has been red for too long (fairness).
"""

from __future__ import annotations

from typing import Any

from src.config import AdaptiveControllerConfig, SignalConfig
from src.control.base import ControlDecision, TrafficController
from src.traffic.state import IntersectionState, PhaseGroup, TrafficState


class AdaptiveController(TrafficController):
    name = "adaptive"

    def __init__(self, cfg: AdaptiveControllerConfig, signal: SignalConfig) -> None:
        self.cfg = cfg
        self.min_green = signal.min_green

    def pressure(self, inter: IntersectionState, group: PhaseGroup) -> float:
        """Weighted demand of a phase group's approaches."""
        total = 0.0
        for direction in group.directions:
            d = inter[direction]
            total += (
                self.cfg.queue_weight * d.queue_length
                + self.cfg.wait_weight * d.waiting_time
                + self.cfg.density_weight * d.density
            )
        return total

    def anticipation(self, group: PhaseGroup, prediction: Any | None) -> tuple[float, dict[str, Any]]:
        """Extra pressure from forecasts. The reactive controller ignores predictions."""
        return 0.0, {}

    def anticipate(self, inter: IntersectionState, served: PhaseGroup, waiting: PhaseGroup,
                   prediction: Any | None) -> tuple[float, dict[str, Any], float, dict[str, Any]]:
        """Extra pressure (and reason details) for the served and the waiting group."""
        a_served, served_info = self.anticipation(served, prediction)
        a_waiting, waiting_info = self.anticipation(waiting, prediction)
        return a_served, served_info, a_waiting, waiting_info

    def decide(self, state: TrafficState, prediction: Any | None = None) -> ControlDecision:
        inter = state.intersection()
        phase = inter.signal_phase
        if not phase.is_green:
            return ControlDecision.keep(rule="transition_in_progress")

        served, waiting = phase.group, phase.group.other
        a_served, served_info, a_waiting, waiting_info = self.anticipate(inter, served, waiting, prediction)
        p_served = self.pressure(inter, served) + a_served
        p_waiting = self.pressure(inter, waiting) + a_waiting
        waiting_has_demand = any(inter[d].vehicle_count > 0 for d in waiting.directions)
        red_time = max(inter[d].time_since_green for d in waiting.directions)

        reason = {
            "served": served.value,
            "served_pressure": round(p_served, 2),
            "waiting_pressure": round(p_waiting, 2),
            "served_queue": sum(inter[d].queue_length for d in served.directions),
            "waiting_queue": sum(inter[d].queue_length for d in waiting.directions),
            "waiting_max_wait": round(max(inter[d].waiting_time for d in waiting.directions), 1),
            "waiting_red_time": round(red_time, 1),
            "time_in_phase": round(inter.time_in_phase, 1),
        }
        if served_info or waiting_info:
            reason.update({f"served_{k}": v for k, v in served_info.items()})
            reason.update({f"waiting_{k}": v for k, v in waiting_info.items()})

        if inter.time_in_phase < self.min_green:
            return ControlDecision.keep(rule="min_green", **reason)
        if not waiting_has_demand:
            return ControlDecision.keep(rule="no_competing_demand", **reason)
        if red_time >= self.cfg.max_red_wait:
            return ControlDecision.switch(rule="fairness_max_red_wait", **reason)
        if p_waiting > p_served * self.cfg.hysteresis:
            return ControlDecision.switch(rule="pressure", **reason)
        return ControlDecision.keep(rule="pressure", **reason)
