from src.simulation.signal_states import ControlledLink, approach_for_edge, build_phase_states
from src.traffic.state import Direction as D, SignalPhase as P

LINKS = [
    ControlledLink(D.NORTH, "r"), ControlledLink(D.NORTH, "s"), ControlledLink(D.NORTH, "l"),
    ControlledLink(D.EAST, "s"), ControlledLink(D.EAST, "l"),
    ControlledLink(D.SOUTH, "s"), ControlledLink(D.WEST, "s"),
]


def test_phase_strings():
    s = build_phase_states(LINKS)
    assert s[P.NS_GREEN] == "GGgrrGr"
    assert s[P.NS_YELLOW] == "yyyrryr"
    assert s[P.EW_GREEN] == "rrrGgrG"
    assert s[P.EW_YELLOW] == "rrryyry"
    assert s[P.ALL_RED] == "rrrrrrr"


def test_no_conflicting_greens():
    s = build_phase_states(LINKS)
    for phase in (P.NS_GREEN, P.EW_GREEN):
        for link, char in zip(LINKS, s[phase]):
            if char in "Gg":
                assert link.approach in phase.group.directions


def test_all_phase_strings_unique():
    s = build_phase_states(LINKS)
    assert len(set(s.values())) == len(s)


def test_approach_for_edge():
    approaches = {"north": "N_in", "south": "S_in", "east": "E_in", "west": "W_in"}
    assert approach_for_edge("E_in", approaches) is D.EAST
    assert approach_for_edge("E_out", approaches) is None
