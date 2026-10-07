import pytest

from src.config import SignalConfig
from src.control.base import ControlDecision
from src.control.safety import SafetyLayer, is_allowed_transition, validate_sequence
from src.errors import ConfigurationError, InvalidSignalTransitionError
from src.traffic.state import PhaseGroup, SignalPhase as P

KEEP = ControlDecision.keep()
SWITCH = ControlDecision.switch(rule="test")


def run(layer: SafetyLayer, decisions: dict[int, ControlDecision], until: int) -> list[tuple[int, P]]:
    """Step the layer each second; return (time, phase) for every change."""
    changes = []
    for t in range(1, until + 1):
        update = layer.update(t, decisions.get(t, KEEP))
        if update.changed:
            changes.append((t, update.phase))
    return changes


def test_switch_goes_through_yellow_and_all_red(signal_cfg):
    layer = SafetyLayer(signal_cfg)
    changes = run(layer, {20: SWITCH}, 30)
    assert changes == [(20, P.NS_YELLOW), (23, P.ALL_RED), (24, P.EW_GREEN)]


def test_switch_before_min_green_is_deferred(signal_cfg):
    layer = SafetyLayer(signal_cfg)
    for t in range(1, 10):
        assert not layer.update(t, SWITCH).changed
    assert layer.update(10, SWITCH).phase is P.NS_YELLOW


def test_max_green_forces_switch(signal_cfg):
    layer = SafetyLayer(signal_cfg)
    changes = run(layer, {}, 61)
    assert changes[0] == (60, P.NS_YELLOW)


def test_requests_ignored_during_transition(signal_cfg):
    layer = SafetyLayer(signal_cfg)
    layer.update(15, SWITCH)  # -> yellow at 15
    assert not layer.update(16, SWITCH).changed
    assert layer.phase is P.NS_YELLOW


def test_alternates_groups(signal_cfg):
    layer = SafetyLayer(signal_cfg)
    changes = run(layer, {10: SWITCH, 30: SWITCH}, 40)
    greens = [p for _, p in changes if p.is_green]
    assert greens == [P.EW_GREEN, P.NS_GREEN]
    validate_sequence([P.NS_GREEN] + [p for _, p in changes])


def test_without_all_red_yellow_goes_to_other_green():
    cfg = SignalConfig(min_green=5, max_green=30, yellow=2, all_red=0)
    layer = SafetyLayer(cfg)
    changes = run(layer, {5: SWITCH}, 10)
    assert changes == [(5, P.NS_YELLOW), (7, P.EW_GREEN)]


def test_time_since_green_tracking(signal_cfg):
    layer = SafetyLayer(signal_cfg)
    assert layer.time_since_green(PhaseGroup.NS, 5) == 0.0
    assert layer.time_since_green(PhaseGroup.EW, 5) == 5.0
    layer.update(12, SWITCH)
    assert layer.time_since_green(PhaseGroup.NS, 14) == 2.0


@pytest.mark.parametrize("current,new,ok", [
    (P.NS_GREEN, P.NS_YELLOW, True),
    (P.NS_GREEN, P.EW_GREEN, False),   # never green -> green
    (P.NS_GREEN, P.ALL_RED, False),
    (P.NS_GREEN, P.EW_YELLOW, False),
    (P.NS_YELLOW, P.ALL_RED, True),
    (P.NS_YELLOW, P.EW_GREEN, False),  # all-red required
    (P.ALL_RED, P.EW_GREEN, True),
    (P.ALL_RED, P.NS_YELLOW, False),
])
def test_transition_rules(current, new, ok):
    assert is_allowed_transition(current, new) is ok


def test_validate_sequence_detects_green_to_green():
    with pytest.raises(InvalidSignalTransitionError):
        validate_sequence([P.NS_GREEN, P.EW_GREEN])


def test_initial_phase_must_be_green():
    with pytest.raises(InvalidSignalTransitionError):
        SafetyLayer(SignalConfig(initial_phase="ALL_RED"))


def test_signal_config_validation():
    with pytest.raises(ConfigurationError):
        SignalConfig(min_green=30, max_green=20)
