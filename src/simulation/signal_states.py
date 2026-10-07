"""Translate logical SignalPhase values into SUMO red/yellow/green state strings.

The strings are derived from the actual controlled links of the traffic light,
so the phase logic never depends on hard-coded link indices.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from src.traffic.state import Direction, SignalPhase


@dataclass(frozen=True)
class ControlledLink:
    """One signal link: which approach it belongs to and which way it turns.

    ``turn`` uses SUMO's link direction codes: ``s`` straight, ``l`` left,
    ``r`` right, ``t`` turnaround, ``L``/``R`` partial left/right.
    ``approach`` is None for links that do not start on a known approach.
    """

    approach: Direction | None
    turn: str


def build_phase_states(links: Sequence[ControlledLink]) -> dict[SignalPhase, str]:
    """State string for every SignalPhase.

    Served left turns get a lowercase ``g`` (permissive: they must yield to the
    opposing straight flow); everything else served gets ``G``.
    """
    if not links:
        raise ValueError("Traffic light has no controlled links")
    states: dict[SignalPhase, str] = {}
    for phase in SignalPhase:
        group = phase.group
        chars = []
        for link in links:
            served = group is not None and link.approach in group.directions
            if not served:
                chars.append("r")
            elif phase.is_yellow:
                chars.append("y")
            else:
                chars.append("g" if link.turn in ("l", "L", "t") else "G")
        states[phase] = "".join(chars)
    return states


def approach_for_edge(edge_id: str, approaches: Mapping[str, str]) -> Direction | None:
    """Map a SUMO edge id back to the configured approach direction."""
    for direction, edge in approaches.items():
        if edge == edge_id:
            return Direction(direction)
    return None
