"""Fixed-time baseline controller (spec section 32). No AI, no sensing."""

from __future__ import annotations

from typing import Any

from src.config import FixedControllerConfig, SignalConfig
from src.control.base import ControlDecision, TrafficController, clamp_green
from src.traffic.state import PhaseGroup, TrafficState


class FixedTimeController(TrafficController):
    name = "fixed"

    def __init__(self, cfg: FixedControllerConfig, signal: SignalConfig) -> None:
        self.green_times = {
            PhaseGroup.NS: clamp_green(cfg.ns_green, signal.min_green, signal.max_green),
            PhaseGroup.EW: clamp_green(cfg.ew_green, signal.min_green, signal.max_green),
        }

    def decide(self, state: TrafficState, prediction: Any | None = None) -> ControlDecision:
        inter = state.intersection()
        if not inter.signal_phase.is_green:
            return ControlDecision.keep(rule="transition_in_progress")
        target = self.green_times[inter.signal_phase.group]
        if inter.time_in_phase >= target:
            return ControlDecision.switch(rule="fixed_cycle", green_duration=target)
        return ControlDecision.keep(rule="fixed_cycle", remaining=round(target - inter.time_in_phase, 1))
