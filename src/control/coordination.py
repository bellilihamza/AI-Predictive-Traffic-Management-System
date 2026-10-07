"""Coordinated fixed-time control: a common cycle and offsets for a green wave (spec section 41).

For every planning interval:

1. each junction gets its Webster plan from its expected approach volumes;
2. all junctions use the longest of those cycles (a common cycle is what makes
   offsets meaningful), keeping each junction's own green split;
3. the busiest internal direction of travel (southbound, northbound, eastbound
   or westbound, by expected volume on the links between junctions) gets a
   green wave: a downstream junction starts that green one link travel time
   after its upstream neighbour.

The controller follows a cycle clock; it only *requests* switches, so the
SafetyLayer still enforces yellow, all-red and minimum/maximum green.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from src.config import NetworkConfig, SignalConfig
from src.control.base import ControlDecision, TrafficController
from src.control.webster import critical_lane_flows, webster_plan
from src.traffic.state import PhaseGroup, TrafficState

# Heading of travel on an internal approach: vehicles arriving from the north drive southbound, etc.
HEADING_OF_APPROACH = {"north": "southbound", "south": "northbound", "east": "westbound", "west": "eastbound"}
GROUP_OF_HEADING = {"southbound": PhaseGroup.NS, "northbound": PhaseGroup.NS,
                    "eastbound": PhaseGroup.EW, "westbound": PhaseGroup.EW}


@dataclass(frozen=True)
class CyclePlan:
    cycle: float
    greens: Mapping[PhaseGroup, float]
    offset: float          # seconds: when this junction's NS green starts within the common cycle
    intergreen: float

    def window(self, group: PhaseGroup) -> tuple[float, float]:
        """[start, end) of the group's green within the cycle (relative to the offset)."""
        ns = self.greens[PhaseGroup.NS]
        if group is PhaseGroup.NS:
            return 0.0, ns
        start = ns + self.intergreen
        return start, start + self.greens[PhaseGroup.EW]

    def group_due(self, t: float) -> PhaseGroup | None:
        """Group that should be green at time t (None during intergreen)."""
        p = (t - self.offset) % self.cycle
        for g in PhaseGroup:
            a, b = self.window(g)
            if a <= p < b:
                return g
        return None


def corridor_heading(volumes: Mapping[str, Mapping[str, float]], network: NetworkConfig) -> str | None:
    """Direction of travel with the largest expected flow on links between junctions."""
    totals: dict[str, float] = {}
    for junction in network.ids:
        for direction, vph in volumes.get(junction, {}).items():
            if network.upstream(junction, direction) is not None:
                heading = HEADING_OF_APPROACH[direction]
                totals[heading] = totals.get(heading, 0.0) + vph
    return max(totals, key=totals.get) if totals else None


def wave_offsets(network: NetworkConfig, heading: str | None, plans: Mapping[str, CyclePlan],
                 travel_time: float) -> dict[str, float]:
    """Offset per junction so the corridor's green starts one travel time later at each downstream junction."""
    offsets = {j: 0.0 for j in network.ids}
    if heading is None:
        return offsets
    group = GROUP_OF_HEADING[heading]
    arrive_from = {v: k for k, v in HEADING_OF_APPROACH.items()}[heading]   # e.g. southbound arrives from north
    # Walk upstream chains: a junction fed by `upstream` on the corridor approach starts later.
    depth: dict[str, int] = {}

    def chain(j: str) -> int:
        if j not in depth:
            up = network.upstream(j, arrive_from)
            depth[j] = 0 if up is None else chain(up) + 1
        return depth[j]

    for j in network.ids:
        plan = plans[j]
        green_start = plan.window(group)[0]
        # NS-green start such that the corridor group's green starts at depth * travel_time
        offsets[j] = (chain(j) * travel_time - green_start) % plan.cycle
    return offsets


def coordinated_plans(network: NetworkConfig, schedules: Mapping[str, Sequence[tuple[float, Mapping[str, float]]]],
                      signal: SignalConfig, tuned: Any, speed_ms: float = 13.89,
                      extra_offset_s: float = 0.0) -> dict[str, list[tuple[float, CyclePlan]]]:
    """Time-of-day coordinated plans per junction from per-junction expected volumes."""
    intergreen = signal.yellow + signal.all_red
    lost = 2 * intergreen
    travel_time = network.link_length_m / speed_ms + extra_offset_s
    starts = sorted({t for s in schedules.values() for t, _ in s})
    out: dict[str, list[tuple[float, CyclePlan]]] = {j: [] for j in network.ids}
    for start in starts:
        volumes = {j: dict(next((v for t, v in reversed(schedules[j]) if t <= start), schedules[j][0][1]))
                   for j in network.ids}
        webster = {j: webster_plan(critical_lane_flows(volumes[j], tuned.lanes_per_approach),
                                   saturation_flow=tuned.saturation_flow_per_lane, lost_time_per_phase=intergreen,
                                   min_green=signal.min_green, max_green=signal.max_green,
                                   min_cycle=tuned.min_cycle, max_cycle=tuned.max_cycle,
                                   max_flow_ratio=tuned.max_flow_ratio) for j in network.ids}
        cycle = max(p.cycle for p in webster.values())
        plans = {}
        for j, p in webster.items():
            total = sum(p.greens.values())
            available = cycle - lost
            ns = min(signal.max_green, max(signal.min_green, available * p.greens[PhaseGroup.NS] / total))
            ew = min(signal.max_green, max(signal.min_green, available - ns))
            plans[j] = CyclePlan(cycle=ns + ew + lost, greens={PhaseGroup.NS: round(ns, 1), PhaseGroup.EW: round(ew, 1)},
                                 offset=0.0, intergreen=intergreen)
        heading = corridor_heading(volumes, network)
        offsets = wave_offsets(network, heading, plans, travel_time)
        for j in network.ids:
            p = plans[j]
            out[j].append((start, CyclePlan(p.cycle, p.greens, round(offsets[j], 1), intergreen)))
    return out


class CoordinatedFixedController(TrafficController):
    """Follows a cycle clock with an offset; plans may change by time of day."""

    name = "fixed_coordinated"

    def __init__(self, schedule: Sequence[tuple[float, CyclePlan]]) -> None:
        if not schedule:
            raise ValueError("schedule must not be empty")
        self.schedule = sorted(schedule, key=lambda e: e[0])

    def plan_at(self, t: float) -> CyclePlan:
        plan = self.schedule[0][1]
        for start, p in self.schedule:
            if start <= t:
                plan = p
        return plan

    def decide(self, state: TrafficState, prediction: Any | None = None) -> ControlDecision:
        inter = state.intersection()
        if not inter.signal_phase.is_green:
            return ControlDecision.keep(rule="transition_in_progress")
        plan = self.plan_at(state.sim_time)
        due = plan.group_due(state.sim_time)
        served = inter.signal_phase.group
        reason = {"cycle": plan.cycle, "offset": plan.offset, "green_ns": plan.greens[PhaseGroup.NS],
                  "green_ew": plan.greens[PhaseGroup.EW], "cycle_position": round((state.sim_time - plan.offset) % plan.cycle, 1)}
        if due is served:
            return ControlDecision.keep(rule="coordinated_cycle", **reason)
        return ControlDecision.switch(rule="coordinated_cycle", **reason)
