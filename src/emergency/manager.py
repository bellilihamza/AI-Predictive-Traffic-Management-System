"""EmergencyPriorityManager: route- and ETA-aware priority on top of the normal controllers.

The manager never touches a signal. Each step it

1. ``update``: turns observations into tracked vehicles and one green corridor per vehicle
   (upcoming junctions, ETA = distance / speed, corridor and junction states, event log);
2. ``arbitrate``: per junction, takes the normal controller's ``ControlDecision`` and returns
   it unchanged, or replaces it with an emergency KEEP / SWITCH proposal.

The returned decision then goes through the junction's ``SafetyLayer`` as always, so yellow,
all-red, minimum green and the legal transition table still apply: priority can be delayed
by safety, never bypass it. The only safety-layer extension is that a green held for an
emergency vehicle (reason ``emergency_hold``) may last up to ``signal.priority_max_green``.

Corridor states: DETECTED -> PLANNING -> PREPARING -> ACTIVE -> PASSING -> COMPLETED,
or CANCELLED when the vehicle disappears before passing its junctions.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Iterable

from src.config import EmergencyConfig, SignalConfig
from src.control.base import ControlDecision
from src.emergency.models import (
    CorridorState,
    EmergencyEvent,
    EmergencyStatus,
    EmergencyVehicle,
    EmergencyVehicleObservation,
    GreenCorridor,
    JunctionPlan,
    JunctionPriority,
)
from src.traffic.state import IntersectionState, PhaseGroup, TrafficState

logger = logging.getLogger(__name__)

ICON = {"ambulance": "🚑", "fire_truck": "🚒", "police": "🚓"}
LABEL = {"ambulance": "Ambulance", "fire_truck": "Fire truck", "police": "Police vehicle"}
AT_INTERSECTION_M = 30.0


def label(vehicle_type: str) -> str:
    return LABEL.get(vehicle_type, vehicle_type.replace("_", " ").capitalize())


@dataclass
class PriorityWindow:
    """One period of priority at one junction, kept to measure the impact on held approaches."""

    junction_id: str
    vehicle_id: str
    start: float
    held_group: PhaseGroup                # the group kept red / switched away from for the vehicle
    held_queue_start: int
    end: float | None = None
    held_queue_at_release: int | None = None
    recovered_at: float | None = None     # first time the held queue fell back to its level at the start

    def to_dict(self) -> dict[str, Any]:
        return {"junction_id": self.junction_id, "vehicle_id": self.vehicle_id, "start": self.start, "end": self.end,
                "duration_s": None if self.end is None else self.end - self.start,
                "held_group": self.held_group.value, "held_queue_start": self.held_queue_start,
                "held_queue_at_release": self.held_queue_at_release, "recovered_at": self.recovered_at,
                "recovery_s": None if self.recovered_at is None or self.end is None else self.recovered_at - self.end}


class EmergencyPriorityManager:
    """``act=False`` = observe only: vehicles, ETAs, corridors and stops are tracked (for metrics of a
    no-priority baseline) but every controller decision is returned unchanged."""

    def __init__(self, cfg: EmergencyConfig, signal: SignalConfig, act: bool = True) -> None:
        self.cfg = cfg
        self.signal = signal
        self.act = act
        self.vehicles: dict[str, EmergencyVehicle] = {}
        self.corridors: dict[str, GreenCorridor] = {}
        self.events: list[EmergencyEvent] = []
        self.windows: list[PriorityWindow] = []
        self._recovery: dict[str, PriorityWindow] = {}
        self._conflicts: set[tuple[str, str, str]] = set()
        # Keep a green this close to arrival: switching away and back would not fit.
        self.return_time = cfg.switch_lead_s + signal.min_green + signal.yellow + signal.all_red

    # ------------------------------------------------------------------ helpers
    def priority_of(self, vehicle_type: str) -> float:
        try:
            return float(self.cfg.priority[vehicle_type])
        except KeyError:
            raise ValueError(f"Unknown emergency vehicle type {vehicle_type!r}; configure emergency.priority") from None

    def score(self, vehicle: EmergencyVehicle, plan: JunctionPlan) -> float:
        eta = plan.eta if plan.eta is not None else self.cfg.prepare_horizon_s
        return vehicle.priority_level / (1.0 + max(0.0, eta) / self.cfg.eta_scale_s)

    @property
    def active(self) -> bool:
        return any(not c.state.finished for c in self.corridors.values()) or bool(self._recovery)

    def _event(self, t: float, kind: str, v: EmergencyVehicle, junction: str | None = None, eta: float | None = None,
               phase: str | None = None, message: str = "", **detail: Any) -> None:
        event = EmergencyEvent(t, kind, v.id, v.type, junction, eta, phase,
                               message or f"{ICON.get(v.type, '')} {v.id} {kind}".strip(), detail)
        self.events.append(event)
        logger.info("Emergency event", extra={"t": t, "kind": kind, "vehicle": v.id, "intersection": junction,
                                              "eta": eta})

    # ------------------------------------------------------------------ update
    def update(self, t: float, observations: Iterable[EmergencyVehicleObservation]) -> None:
        seen = set()
        for obs in observations:
            seen.add(obs.id)
            vehicle = self.vehicles.get(obs.id)
            if vehicle is None:
                vehicle = self._register(t, obs)
            if not self.corridors[obs.id].state.finished:
                self._observe(t, vehicle, obs)
        for vid, vehicle in self.vehicles.items():
            corridor = self.corridors[vid]
            if vid in seen or corridor.state.finished:
                continue
            if not any(p.state.open for p in corridor.junctions):
                self._finish(t, vehicle, CorridorState.COMPLETED, "arrived")
            elif t - vehicle.last_seen >= self.cfg.lost_after_s:
                self._finish(t, vehicle, CorridorState.CANCELLED, "vehicle lost before passing its junctions")

    def _register(self, t: float, obs: EmergencyVehicleObservation) -> EmergencyVehicle:
        vehicle = EmergencyVehicle(obs.id, obs.type, self.priority_of(obs.type), detected_at=t, last_seen=t,
                                   source=obs.source)
        self.vehicles[obs.id] = vehicle
        corridor = GreenCorridor(obs.id, created_at=t)
        self.corridors[obs.id] = corridor
        self._event(t, "detected", vehicle, message=f"{ICON.get(obs.type, '')} {label(obs.type)} {obs.id} detected",
                    priority=vehicle.priority_level, source=obs.source)
        corridor.junctions = [JunctionPlan(u.junction_id, u.direction) for u in obs.upcoming]
        corridor.state = CorridorState.PLANNING
        route = " → ".join(p.junction_id for p in corridor.junctions) or "no signalised junction"
        self._event(t, "planned", vehicle, message=f"Green corridor planned for {obs.id}: {route}",
                    route=[p.junction_id for p in corridor.junctions], destination=obs.destination)
        return vehicle

    def _observe(self, t: float, v: EmergencyVehicle, obs: EmergencyVehicleObservation) -> None:
        v.last_seen, v.speed, v.position = t, obs.speed, obs.position
        v.current_edge, v.current_lane, v.route, v.destination = (obs.current_edge, obs.current_lane, obs.route,
                                                                  obs.destination)
        speed = max(obs.speed, self.cfg.min_planning_speed_ms)
        v.eta = {u.junction_id: u.distance_m / speed for u in obs.upcoming}
        v.direction = obs.upcoming[0].direction if obs.upcoming else None
        corridor = self.corridors[v.id]
        upcoming = {u.junction_id: u for u in obs.upcoming}
        known = {p.junction_id for p in corridor.junctions}
        for u in obs.upcoming:   # route changed: plan the new junctions too
            if u.junction_id not in known:
                corridor.junctions.append(JunctionPlan(u.junction_id, u.direction))
                self._event(t, "planned", v, u.junction_id, message=f"{u.junction_id} added to the corridor of {v.id}")
        nxt = obs.upcoming[0].junction_id if obs.upcoming else None
        for plan in corridor.junctions:
            if not plan.state.open:
                continue
            u = upcoming.get(plan.junction_id)
            if u is None:
                self._pass(t, v, plan)
                continue
            plan.eta, plan.distance_m = v.eta[plan.junction_id], u.distance_m
            if plan.state is JunctionPriority.PLANNED and plan.eta <= self.cfg.prepare_horizon_s:
                plan.state = JunctionPriority.PREPARING
                plan.predicted_arrival = t + plan.eta
                self._event(t, "preparing", v, plan.junction_id, plan.eta,
                            message=f"Intersection {plan.junction_id} priority prepared (ETA {plan.eta:.0f} s)")
            if plan.junction_id == nxt and obs.speed < self.cfg.stop_speed_ms and u.distance_m <= self.cfg.stop_distance_m:
                if not plan.stopped:
                    plan.stops += 1
                    plan.stopped = True
            elif obs.speed >= self.cfg.stop_speed_ms:
                plan.stopped = False
        if not obs.upcoming:
            v.status = EmergencyStatus.PASSING if corridor.junctions else EmergencyStatus.APPROACHING
        elif obs.upcoming[0].distance_m <= AT_INTERSECTION_M:
            v.status = EmergencyStatus.AT_INTERSECTION
        else:
            v.status = EmergencyStatus.APPROACHING
        corridor.state = self._corridor_state(corridor)

    @staticmethod
    def _corridor_state(c: GreenCorridor) -> CorridorState:
        open_plans = [p for p in c.junctions if p.state.open]
        if not open_plans:
            return CorridorState.PASSING if c.junctions else CorridorState.PLANNING
        if any(p.state is JunctionPriority.ACTIVE for p in open_plans):
            return CorridorState.ACTIVE
        if any(p.state is JunctionPriority.PREPARING for p in open_plans):
            return CorridorState.PREPARING
        return CorridorState.PLANNING

    def _pass(self, t: float, v: EmergencyVehicle, plan: JunctionPlan) -> None:
        plan.state, plan.passed_at, plan.eta = JunctionPriority.PASSED, t, None
        error = None if plan.predicted_arrival is None else t - plan.predicted_arrival
        self._event(t, "passed", v, plan.junction_id, message=f"{ICON.get(v.type, '')} {v.id} passed {plan.junction_id}",
                    eta_error_s=error, stops=plan.stops)
        self._release(t, plan.junction_id, v)

    def _finish(self, t: float, v: EmergencyVehicle, state: CorridorState, why: str) -> None:
        corridor = self.corridors[v.id]
        for plan in corridor.junctions:
            if plan.state.open:
                plan.state = JunctionPriority.CANCELLED
                self._release(t, plan.junction_id, v)
        corridor.state, corridor.finished_at = state, t
        v.status = EmergencyStatus.COMPLETED if state is CorridorState.COMPLETED else EmergencyStatus.LOST
        v.completed_at, v.eta = t, {}
        kind = "completed" if state is CorridorState.COMPLETED else "cancelled"
        self._event(t, kind, v, message=f"Emergency priority {kind} for {v.id} ({why})")

    def _release(self, t: float, junction_id: str, v: EmergencyVehicle) -> None:
        window = next((w for w in reversed(self.windows) if w.junction_id == junction_id and w.vehicle_id == v.id
                       and w.end is None), None)
        if window is None:
            return
        window.end = t
        self._event(t, "released", v, junction_id, message=f"Intersection {junction_id} priority released")
        if self.cfg.recovery_compensation:
            self._recovery[junction_id] = window

    # ---------------------------------------------------------------- decide
    def arbitrate(self, junction_id: str, state: TrafficState, decision: ControlDecision, t: float) -> ControlDecision:
        """The normal controller's decision, or an emergency proposal that replaces it (then: SafetyLayer)."""
        if not self.act or (not self.corridors and not self._recovery):
            return decision
        inter = state.intersections[junction_id] if junction_id in state.intersections else state.intersection()
        self._track_recovery(junction_id, inter, t)
        requests = [(self.vehicles[vid], plan) for vid, c in self.corridors.items() if not c.state.finished
                    for plan in [c.plan(junction_id)]
                    if plan is not None and plan.state.open and plan.eta is not None
                    and (plan.state is JunctionPriority.ACTIVE or plan.eta <= self.cfg.prepare_horizon_s)]
        if not requests:
            return self._recovery_decision(junction_id, inter, decision, t)
        # A plan already in force keeps the junction until its vehicle passes (no flip-flopping between
        # vehicles); otherwise the highest score wins, then the lower ETA.
        ranked = sorted(requests, key=lambda r: (r[1].state is not JunctionPriority.ACTIVE, -self.score(*r), r[1].eta))
        vehicle, plan = ranked[0]
        for other, other_plan in ranked[1:]:
            if other_plan.group is not plan.group:
                self._log_conflict(t, junction_id, vehicle, plan, other, other_plan)

        phase, elapsed = inter.signal_phase, inter.time_in_phase
        reason = {"rule": "emergency_priority", "vehicle": vehicle.id, "vehicle_type": vehicle.type,
                  "priority": vehicle.priority_level, "eta": round(plan.eta, 1), "score": round(self.score(vehicle, plan), 1),
                  "movement": plan.direction.value, "group": plan.group.value}
        if phase.is_green and phase.group is plan.group:
            if plan.state is JunctionPriority.ACTIVE or plan.eta <= self.return_time:
                self._activate(t, vehicle, plan, junction_id, inter)
                return ControlDecision.keep(emergency_hold=True, action="hold_green", **reason)
            return decision
        if phase.is_green:
            remaining_min = max(0.0, self.signal.min_green - elapsed)
            if plan.state is JunctionPriority.ACTIVE or plan.eta <= self.cfg.switch_lead_s + remaining_min:
                self._activate(t, vehicle, plan, junction_id, inter)
                return ControlDecision.switch(action="switch_for_emergency", **reason)
            return decision
        return decision   # yellow / all-red: the SafetyLayer completes the change on its own

    def _activate(self, t: float, v: EmergencyVehicle, plan: JunctionPlan, junction_id: str,
                  inter: IntersectionState) -> None:
        if plan.state is JunctionPriority.ACTIVE:
            return
        plan.state, plan.active_since = JunctionPriority.ACTIVE, t
        held = plan.group.other
        queue = sum(inter[d].queue_length for d in held.directions)
        self.windows.append(PriorityWindow(junction_id, v.id, t, held, queue))
        self._event(t, "active", v, junction_id, plan.eta, inter.signal_phase.value,
                    message=f"Intersection {junction_id} green corridor active for {v.id} (from {plan.direction.value})",
                    group=plan.group.value, held_queue=queue)
        self.corridors[v.id].state = CorridorState.ACTIVE

    def _log_conflict(self, t: float, junction_id: str, winner: EmergencyVehicle, wplan: JunctionPlan,
                      loser: EmergencyVehicle, lplan: JunctionPlan) -> None:
        key = (junction_id, winner.id, loser.id)
        if key in self._conflicts:
            return
        self._conflicts.add(key)
        self._event(t, "conflict", winner, junction_id, wplan.eta,
                    message=(f"Conflict at {junction_id}: {winner.id} (score {self.score(winner, wplan):.1f}) served "
                             f"before {loser.id} (score {self.score(loser, lplan):.1f})"),
                    winner=winner.id, loser=loser.id, winner_score=self.score(winner, wplan),
                    loser_score=self.score(loser, lplan), winner_eta=wplan.eta, loser_eta=lplan.eta)

    # -------------------------------------------------------------- recovery
    def _track_recovery(self, junction_id: str, inter: IntersectionState, t: float) -> None:
        for w in self.windows:
            if w.junction_id != junction_id or w.end is None or w.recovered_at is not None:
                continue
            queue = sum(inter[d].queue_length for d in w.held_group.directions)
            if w.held_queue_at_release is None:
                w.held_queue_at_release = queue
            if queue <= w.held_queue_start:
                w.recovered_at = t

    def _recovery_decision(self, junction_id: str, inter: IntersectionState, decision: ControlDecision,
                           t: float) -> ControlDecision:
        window = self._recovery.get(junction_id)
        if window is None:
            return decision
        phase, held = inter.signal_phase, window.held_group
        if not phase.is_green:
            return decision
        if phase.group is held:
            del self._recovery[junction_id]       # the held approaches are being served
            return decision
        waited = max(inter[d].time_since_green for d in held.directions)
        queued = sum(inter[d].queue_length for d in held.directions)
        if waited < self.cfg.recovery_wait_threshold_s or queued == 0:
            del self._recovery[junction_id]       # not starved: the normal controller decides
            return decision
        if inter.time_in_phase < self.signal.min_green:
            return decision
        del self._recovery[junction_id]
        v = self.vehicles[window.vehicle_id]
        self._event(t, "recovery", v, junction_id, phase=phase.value,
                    message=f"Intersection {junction_id}: serving approaches held for {v.id} ({queued} queued, "
                            f"red for {waited:.0f} s)", held_group=held.value, queued=queued, waited_s=waited)
        return ControlDecision.switch(rule="emergency_recovery", vehicle=v.id, held_group=held.value,
                                      queued=queued, waited_s=round(waited, 1))

    # -------------------------------------------------------------- reports
    def junction_status(self, junction_id: str) -> dict[str, Any] | None:
        """The vehicle currently relevant to a junction (highest score), for dashboards."""
        best = None
        for vid, c in self.corridors.items():
            if c.state.finished:
                continue
            plan = c.plan(junction_id)
            if plan is None or not plan.state.open:
                continue
            v = self.vehicles[vid]
            if best is None or self.score(v, plan) > self.score(*best):
                best = (v, plan)
        if best is None:
            return None
        v, plan = best
        return {"vehicle_id": v.id, "vehicle_type": v.type, "label": label(v.type), "icon": ICON.get(v.type, ""),
                "priority": v.priority_level, "state": plan.state.value,
                "eta": round(plan.eta, 1) if plan.eta is not None else None,
                "movement": plan.direction.value, "group": plan.group.value,
                "reason": f"{label(v.type)} approaching from {plan.direction.value}"}

    def snapshot(self, t: float, keep_finished_s: float = 60.0, max_events: int = 40) -> dict[str, Any]:
        vehicles = []
        for vid, v in self.vehicles.items():
            c = self.corridors[vid]
            if c.state.finished and c.finished_at is not None and t - c.finished_at > keep_finished_s:
                continue
            vehicles.append({**v.to_dict(), "label": label(v.type), "icon": ICON.get(v.type, ""),
                             "corridor": c.to_dict()})
        return {"vehicles": vehicles, "events": [e.to_dict() for e in self.events[-max_events:]][::-1],
                "active": sum(1 for c in self.corridors.values() if not c.state.finished)}

    def summary(self) -> dict[str, Any]:
        """Everything needed for the emergency metrics of a finished run."""
        return {"vehicles": [{**v.to_dict(), "corridor": self.corridors[vid].to_dict()}
                             for vid, v in self.vehicles.items()],
                "windows": [w.to_dict() for w in self.windows],
                "events": [e.to_dict() for e in self.events]}
