"""Safety / constraint layer (spec sections 28-30, 40).

Owns the signal state machine. Controllers only *propose* actions; this layer
guarantees that every signal change follows

    GREEN -> YELLOW -> ALL_RED -> GREEN (other group)

and that minimum and maximum green times are respected, whatever controller
(fixed, adaptive, predictive or RL) is plugged in - with or without the
emergency priority layer, whose proposals pass through here like any other
(the only difference: a green held for an emergency vehicle may last up to
``priority_max_green`` instead of ``max_green``).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Iterable

from src.config import SignalConfig
from src.control.base import Action, ControlDecision
from src.errors import InvalidSignalTransitionError
from src.traffic.state import PhaseGroup, SignalPhase

logger = logging.getLogger(__name__)


def is_allowed_transition(current: SignalPhase, new: SignalPhase, all_red_enabled: bool = True) -> bool:
    """Whether ``current -> new`` is a legal single signal change."""
    if current.is_green:
        return new == current.group.yellow
    if current.is_yellow:
        if all_red_enabled:
            return new == SignalPhase.ALL_RED
        return new.is_green and new.group is not current.group
    # ALL_RED may only be followed by a green.
    return new.is_green


def validate_sequence(phases: Iterable[SignalPhase], all_red_enabled: bool = True) -> None:
    """Raise InvalidSignalTransitionError on the first illegal change in a phase sequence."""
    phases = list(phases)
    for prev, new in zip(phases, phases[1:]):
        if prev != new and not is_allowed_transition(prev, new, all_red_enabled):
            raise InvalidSignalTransitionError(f"Illegal transition {prev.value} -> {new.value}")


@dataclass(frozen=True)
class SignalUpdate:
    """Result of one SafetyLayer step."""

    phase: SignalPhase
    changed: bool
    previous_phase: SignalPhase | None = None
    previous_duration: float = 0.0
    trigger: str | None = None
    reason: dict[str, Any] = field(default_factory=dict)


class SafetyLayer:
    def __init__(self, signal: SignalConfig, start_time: float = 0.0) -> None:
        self.cfg = signal
        initial = SignalPhase(signal.initial_phase)
        if not initial.is_green:
            raise InvalidSignalTransitionError("initial_phase must be a green phase")
        self.phase = initial
        self.phase_start = start_time
        self._next_group: PhaseGroup | None = None
        self.last_green_end: dict[PhaseGroup, float] = {g: start_time for g in PhaseGroup}

    def time_in_phase(self, now: float) -> float:
        return now - self.phase_start

    def time_since_green(self, group: PhaseGroup, now: float) -> float:
        if self.phase == group.green:
            return 0.0
        return now - self.last_green_end[group]

    def update(self, now: float, decision: ControlDecision) -> SignalUpdate:
        """Advance the state machine at time ``now`` given the controller's proposal."""
        elapsed = self.time_in_phase(now)

        if self.phase.is_green:
            # A green held for an approaching emergency vehicle may last up to priority_max_green;
            # everything else (min green, yellow, all-red, legal transitions) is unchanged.
            limit = self.cfg.priority_max_green if decision.reason.get("emergency_hold") else self.cfg.max_green
            if elapsed >= limit:
                return self._transition(now, self.phase.group.yellow, "max_green", decision.reason)
            if decision.action is Action.SWITCH:
                if elapsed >= self.cfg.min_green:
                    return self._transition(now, self.phase.group.yellow, "controller", decision.reason)
                # Requests before min green are deferred, not executed.
            return SignalUpdate(self.phase, changed=False)

        if self.phase.is_yellow:
            if elapsed >= self.cfg.yellow:
                if self.cfg.all_red > 0:
                    return self._transition(now, SignalPhase.ALL_RED, "yellow_elapsed")
                return self._transition(now, self._pending_group().green, "yellow_elapsed")
            return SignalUpdate(self.phase, changed=False)

        # ALL_RED
        if elapsed >= self.cfg.all_red:
            return self._transition(now, self._pending_group().green, "all_red_elapsed")
        return SignalUpdate(self.phase, changed=False)

    def _pending_group(self) -> PhaseGroup:
        if self._next_group is None:
            raise InvalidSignalTransitionError("No pending phase group after yellow")
        return self._next_group

    def _transition(self, now: float, new: SignalPhase, trigger: str,
                    reason: dict[str, Any] | None = None) -> SignalUpdate:
        if not is_allowed_transition(self.phase, new, self.cfg.all_red > 0):
            raise InvalidSignalTransitionError(f"Illegal transition {self.phase.value} -> {new.value}")
        previous, duration = self.phase, self.time_in_phase(now)
        if previous.is_green:
            self.last_green_end[previous.group] = now
            self._next_group = previous.group.other
        if new.is_green:
            self._next_group = None
        self.phase = new
        self.phase_start = now
        logger.debug("Signal changed", extra={"t": now, "from": previous.value, "to": new.value, "trigger": trigger})
        return SignalUpdate(new, True, previous, duration, trigger, dict(reason or {}))
