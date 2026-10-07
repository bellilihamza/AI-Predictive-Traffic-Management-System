"""Controller interface shared by all traffic-light controllers (spec section 31)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from src.traffic.state import TrafficState


class Action(str, Enum):
    KEEP = "KEEP"      # keep the current green
    SWITCH = "SWITCH"  # end the current green and serve the other phase group


@dataclass(frozen=True)
class ControlDecision:
    """What a controller would like to happen. The SafetyLayer decides what actually happens."""

    action: Action
    reason: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def keep(cls, **reason: Any) -> "ControlDecision":
        return cls(Action.KEEP, reason)

    @classmethod
    def switch(cls, **reason: Any) -> "ControlDecision":
        return cls(Action.SWITCH, reason)


class TrafficController(ABC):
    """Consumes a TrafficState (never raw SUMO/YOLO objects) and proposes an action."""

    name: str = "base"

    @abstractmethod
    def decide(self, state: TrafficState, prediction: Any | None = None) -> ControlDecision:
        """Propose an action for the current step.

        ``prediction`` is reserved for the predictive controller (milestone 2);
        controllers that do not use it must ignore it.
        """

    def reset(self) -> None:
        """Clear any internal state before a new simulation run."""


def clamp_green(duration: float, min_green: float, max_green: float) -> float:
    """Clamp a requested green duration into the configured safe range."""
    return max(min_green, min(max_green, duration))
