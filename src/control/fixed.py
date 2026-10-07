"""Fixed-time controllers (spec section 32). No sensing of traffic."""

from __future__ import annotations

import bisect
from typing import Any, Mapping, Sequence

from src.config import FixedControllerConfig, SignalConfig
from src.control.base import ControlDecision, TrafficController, clamp_green
from src.traffic.state import PhaseGroup, TrafficState

# A schedule entry: (simulation time from which the plan applies, green per phase group).
PlanEntry = tuple[float, Mapping[PhaseGroup, float]]


class FixedTimeController(TrafficController):
    """Fixed green times, optionally changing by time of day.

    With only ``cfg`` it runs one plan all the time (the 30/30 baseline). A
    ``schedule`` gives time-of-day plans (e.g. hourly Webster plans), as real
    fixed-time controllers do; the plan in force is chosen from the state's
    simulation time, never from observed traffic.
    """

    name = "fixed"

    def __init__(self, cfg: FixedControllerConfig, signal: SignalConfig,
                 schedule: Sequence[PlanEntry] | None = None, name: str | None = None) -> None:
        if schedule is None:
            schedule = [(0.0, {PhaseGroup.NS: cfg.ns_green, PhaseGroup.EW: cfg.ew_green})]
        if not schedule:
            raise ValueError("schedule must not be empty")
        entries = sorted(schedule, key=lambda e: e[0])
        self._starts = [float(start) for start, _ in entries]
        self._plans = [
            {g: clamp_green(float(greens[g]), signal.min_green, signal.max_green) for g in PhaseGroup}
            for _, greens in entries
        ]
        if name:
            self.name = name

    def plan_at(self, sim_time: float) -> dict[PhaseGroup, float]:
        index = max(0, bisect.bisect_right(self._starts, sim_time) - 1)
        return self._plans[index]

    @property
    def green_times(self) -> dict[PhaseGroup, float]:
        """The first plan (kept for the single-plan case)."""
        return self._plans[0]

    def decide(self, state: TrafficState, prediction: Any | None = None) -> ControlDecision:
        inter = state.intersection()
        if not inter.signal_phase.is_green:
            return ControlDecision.keep(rule="transition_in_progress")
        target = self.plan_at(state.sim_time)[inter.signal_phase.group]
        if inter.time_in_phase >= target:
            return ControlDecision.switch(rule="fixed_cycle", green_duration=target)
        return ControlDecision.keep(rule="fixed_cycle", remaining=round(target - inter.time_in_phase, 1))
