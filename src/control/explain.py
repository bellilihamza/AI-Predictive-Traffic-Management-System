"""Human-readable explanations of controller decisions (spec section 50).

Turns the ``reason`` dictionaries that every controller attaches to its
decisions (and the SafetyLayer trigger) into one headline plus short facts,
for the dashboard and for logs.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any, Mapping

GROUP_NAMES = {"NS": "NORTH/SOUTH", "EW": "EAST/WEST"}
OTHER = {"NS": "EW", "EW": "NS"}


@dataclass(frozen=True)
class Explanation:
    headline: str
    facts: list[str] = field(default_factory=list)
    rule: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _group_of(phase: str | None) -> str | None:
    if not phase:
        return None
    return phase.split("_")[0] if phase.split("_")[0] in GROUP_NAMES else None


def _fmt(value: Any, unit: str = "") -> str:
    if isinstance(value, float):
        value = f"{value:.1f}".rstrip("0").rstrip(".")
    return f"{value}{unit}"


def _common_facts(reason: Mapping[str, Any]) -> list[str]:
    facts = []
    if "served_queue" in reason:
        facts.append(f"queue on green side: {reason['served_queue']} veh")
    if "waiting_queue" in reason:
        facts.append(f"queue on red side: {reason['waiting_queue']} veh")
    if "waiting_max_wait" in reason:
        facts.append(f"longest mean wait on red side: {_fmt(reason['waiting_max_wait'], ' s')}")
    if "waiting_red_time" in reason:
        facts.append(f"red side without green for {_fmt(reason['waiting_red_time'], ' s')}")
    if "served_predicted_arrivals_per_min" in reason:
        warm = " (calendar average, warming up)" if reason.get("served_prediction_warmup") else ""
        facts.append(
            f"forecast next {reason.get('served_prediction_horizon_min', '?')} min: "
            f"{_fmt(reason['served_predicted_arrivals_per_min'])} veh/min on green side, "
            f"{_fmt(reason.get('waiting_predicted_arrivals_per_min', 0))} veh/min on red side{warm}")
    if "p_switch" in reason:
        facts.append(f"policy {reason.get('model', '')}: P(switch) = {reason['p_switch']:.2f}")
    if reason.get("rule") == "emergency_priority":
        facts.append(f"priority level {_fmt(reason.get('priority'))}, score {_fmt(reason.get('score'))}; "
                     "the safety layer still applies yellow, all-red and minimum green")
    return facts


def explain_decision(reason: Mapping[str, Any], phase: str | None = None) -> Explanation:
    """Why the controller is holding the current phase (or asking to switch) right now."""
    rule = reason.get("rule")
    group = reason.get("served") or _group_of(phase)
    name = GROUP_NAMES.get(group, group or "current phase")
    facts = _common_facts(reason)

    if rule == "transition_in_progress":
        return Explanation("Signal is changing (yellow / all-red); no decision needed.", facts, rule)
    if rule == "min_green":
        return Explanation(f"Holding {name} green: minimum green time not reached yet.", facts, rule)
    if rule == "no_competing_demand":
        return Explanation(f"Holding {name} green: no vehicles waiting on the other approaches.", facts, rule)
    if rule == "fairness_max_red_wait":
        return Explanation(f"Ending {name} green: the other side has waited too long (fairness limit).",
                           facts, rule)
    if rule == "pressure":
        sp, wp = reason.get("served_pressure"), reason.get("waiting_pressure")
        if sp is not None and wp is not None and wp > sp:
            head = f"Ending {name} green: waiting pressure {_fmt(wp)} outweighs served pressure {_fmt(sp)}."
        else:
            head = f"Holding {name} green: served pressure {_fmt(sp)} vs waiting pressure {_fmt(wp)}."
        return Explanation(head, facts, rule)
    if rule == "fixed_cycle":
        if "remaining" in reason:
            return Explanation(f"Fixed-time plan: {name} green for another {_fmt(reason['remaining'], ' s')}.",
                               facts, rule)
        return Explanation(f"Fixed-time plan: {name} green of {_fmt(reason.get('green_duration'), ' s')} finished.",
                           facts, rule)
    if rule == "coordinated_cycle":
        return Explanation(f"Coordinated plan: cycle {_fmt(reason.get('cycle'), ' s')}, offset "
                           f"{_fmt(reason.get('offset'), ' s')}, at {_fmt(reason.get('cycle_position'), ' s')} "
                           f"in the cycle (NS {_fmt(reason.get('green_ns'), ' s')} / EW "
                           f"{_fmt(reason.get('green_ew'), ' s')} green).", facts, rule)
    if rule == "emergency_priority":
        who = f"{str(reason.get('vehicle_type', 'emergency vehicle')).replace('_', ' ')} {reason.get('vehicle', '')}".strip()
        eta = f", ETA {_fmt(reason.get('eta'), ' s')}" if reason.get("eta") is not None else ""
        source = f" from the {reason.get('movement')}" if reason.get("movement") else ""
        if reason.get("action") == "hold_green":
            return Explanation(f"Emergency priority: holding {name} green for {who}{source}{eta}.", facts, rule)
        return Explanation(f"Emergency priority: ending {name} green so {who}{source} gets green{eta}.", facts, rule)
    if rule == "emergency_recovery":
        return Explanation(f"Recovery after emergency priority: serving the approaches held red for "
                           f"{reason.get('vehicle', 'the emergency vehicle')} ({reason.get('queued')} vehicles waiting).",
                           facts, rule)
    if rule == "rl":
        verb = "Ending" if reason.get("rl_action") == "SWITCH" else "Holding"
        return Explanation(f"{verb} {name} green: decision of the learned policy.", facts, rule)
    if rule == "rl_wait":
        return Explanation(f"Holding {name} green until the policy's next decision point.", facts, rule)
    return Explanation(f"Holding {name}." if rule is None else f"{name}: {rule}", facts, rule)


def explain_action(action: Mapping[str, Any]) -> Explanation:
    """Explain one logged signal change (a row of ``signal_actions``)."""
    phase = action.get("phase", "")
    previous = action.get("previous_phase", "")
    duration = action.get("previous_duration")
    trigger = action.get("action")
    reason = action.get("reason") or {}
    if isinstance(reason, str):
        reason = json.loads(reason) if reason else {}

    if phase.endswith("YELLOW"):
        group = _group_of(previous)
        name = GROUP_NAMES.get(group, previous)
        lasted = f" after {_fmt(duration, ' s')}" if duration is not None else ""
        if trigger == "max_green":
            return Explanation(f"{name} green ended{lasted}: maximum green time reached (safety rule).",
                               _common_facts(reason), "max_green")
        base = explain_decision(reason, previous)
        return Explanation(f"{name} green ended{lasted}. {base.headline}", base.facts, base.rule)
    if phase == "ALL_RED":
        return Explanation("All-red clearance interval.", [], "all_red")
    if phase.endswith("GREEN"):
        group = _group_of(phase)
        return Explanation(f"{GROUP_NAMES.get(group, phase)} green started (after yellow and all-red).", [], "green")
    return Explanation(f"Signal changed to {phase}.", [], None)
