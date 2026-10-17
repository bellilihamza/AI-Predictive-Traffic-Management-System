"""Optional predictive-controller variants I1-I3 (src/control/predictive.py). Nothing is simulated."""

import dataclasses
import importlib.util
import itertools
import sys
from datetime import datetime
from typing import Any

import pytest
import yaml

from src.config import PROJECT_ROOT, ConfigurationError, PredictiveControllerConfig, load_config
from src.control.adaptive import AdaptiveController
from src.control.base import Action
from src.control.predictive import PredictiveController
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction, PhaseGroup
from src.traffic.state import SignalPhase as P
from tests.conftest import make_state

DIRECTIONS = ("north", "south", "east", "west")


def prediction(rates_per_min: dict[str, float], horizon: int = 5, warmup: bool = False) -> TrafficPrediction:
    values = {horizon: {Direction(d): {"arrivals": rates_per_min.get(d, 0.0) * horizon, "vehicle_count": 0.0,
                                       "queue": 0.0} for d in DIRECTIONS}}
    return TrafficPrediction(datetime(2026, 3, 2, 7, 30), values, "test_v1", warmup)


def predictive(adaptive_cfg, signal_cfg, weight=1.0, **options) -> PredictiveController:
    return PredictiveController(adaptive_cfg, PredictiveControllerConfig(prediction_weight=weight, horizon_min=5,
                                                                         **options), signal_cfg)


def at(state, sim_time: float, arrivals: dict[str, int] | None = None):
    """``state`` at ``sim_time``, with the given arrivals on its approaches."""
    inter = state.intersection()
    dirs = {d: dataclasses.replace(s, arrivals=(arrivals or {}).get(d.value, 0)) for d, s in inter.directions.items()}
    inter = dataclasses.replace(inter, directions=dirs)
    return dataclasses.replace(state, sim_time=float(sim_time), intersections={inter.intersection_id: inter})


def feed(controller, state, seconds: int, every: dict[str, int], start: int = 0, pred=None):
    """Call decide once per second from ``start`` to ``start + seconds`` inclusive; direction d gets one arrival
    every ``every[d]`` seconds. Returns the last decision."""
    decision = None
    for t in range(start, start + seconds + 1):
        arrivals = {d: 1 for d, k in every.items() if t % k == 0}
        decision = controller.decide(at(state, t, arrivals), pred)
    return decision


# The original predictive controller (commit 22c9c55), kept verbatim as the reference for the default-off checks.
class OriginalPredictive(AdaptiveController):
    def __init__(self, cfg, predictive_cfg, signal) -> None:
        super().__init__(cfg, signal)
        self.predictive = predictive_cfg

    def anticipation(self, group: PhaseGroup, prediction: Any | None) -> tuple[float, dict[str, Any]]:
        if not isinstance(prediction, TrafficPrediction):
            return 0.0, {}
        if prediction.warmup and not self.predictive.use_warmup:
            return 0.0, {}
        h = self.predictive.horizon_min
        if h not in prediction.horizons:
            raise ValueError(f"Prediction has horizons {prediction.horizons}, controller needs {h}")
        rate = prediction.group_arrival_rate(group, h)
        return self.predictive.prediction_weight * rate, {
            "predicted_arrivals_per_min": round(rate, 2),
            "prediction_horizon_min": h,
            "prediction_warmup": prediction.warmup,
        }


QUEUES = (0, 2, 5, 12)
GRID_STATES = [make_state(phase, t, north={"vehicle_count": n, "queue_length": n, "waiting_time": 3.0 * n},
                          east={"vehicle_count": e, "queue_length": e, "density": e / 40, "waiting_time": 4.0 * e},
                          west={"vehicle_count": 1, "queue_length": 0, "time_since_green": red})
               for phase, t, n, e, red in itertools.product((P.NS_GREEN, P.EW_GREEN, P.NS_YELLOW), (5, 15, 40),
                                                          QUEUES, QUEUES, (0, 95))]
GRID_PREDICTIONS = [None, prediction({"north": 8, "east": 1}), prediction({"east": 15, "south": 2}),
                    prediction({"north": 3, "east": 3}, warmup=True)]


# --- default off ----------------------------------------------------------------------------------

def test_defaults_are_the_original_controller():
    cfg = PredictiveControllerConfig()
    assert (cfg.anticipation, cfg.apply_to, cfg.cap_ratio, cfg.anticipation_max_wait_s) == ("level", "both", None, None)
    assert load_config().controllers.predictive == PredictiveControllerConfig()   # default.yaml switches them off


@pytest.mark.parametrize("weight", [0.0, 0.25, 1.0])
@pytest.mark.parametrize("use_warmup", [True, False])
def test_default_decisions_and_reasons_equal_the_original(adaptive_cfg, signal_cfg, weight, use_warmup):
    cfg = PredictiveControllerConfig(prediction_weight=weight, horizon_min=5, use_warmup=use_warmup)
    new, original = PredictiveController(adaptive_cfg, cfg, signal_cfg), OriginalPredictive(adaptive_cfg, cfg, signal_cfg)
    for state, p in itertools.product(GRID_STATES, GRID_PREDICTIONS):
        assert new.decide(state, p) == original.decide(state, p)        # same action and the same logged reason


@pytest.mark.parametrize("state", GRID_STATES[::7])
def test_adaptive_is_unchanged_by_the_hook(adaptive_cfg, signal_cfg, state):
    adaptive = AdaptiveController(adaptive_cfg, signal_cfg)
    assert adaptive.anticipate(state.intersection(), PhaseGroup.NS, PhaseGroup.EW, prediction({"north": 9})) == \
        (0.0, {}, 0.0, {})
    assert adaptive.decide(state, prediction({"north": 9})) == adaptive.decide(state, None)


# --- validation ----------------------------------------------------------------------------------

@pytest.mark.parametrize("options", [{"anticipation": "trend"}, {"apply_to": "served"}, {"surge_window_s": 0},
                                     {"cap_ratio": -0.1}, {"anticipation_max_wait_s": 0},
                                     {"anticipation_max_wait_s": -5}])
def test_invalid_options_are_refused(options):
    with pytest.raises(ConfigurationError):
        PredictiveControllerConfig(**options)


# --- I1: surge ------------------------------------------------------------------------------------

SERVED_SMALL = make_state(P.NS_GREEN, 15, north={"vehicle_count": 2, "queue_length": 2},
                          east={"vehicle_count": 4, "queue_length": 4})   # adaptive switches (4 > 2 x 1.3)


def test_surge_is_zero_until_a_full_window_is_observed(adaptive_cfg, signal_cfg):
    c = predictive(adaptive_cfg, signal_cfg, anticipation="surge")
    adaptive = AdaptiveController(adaptive_cfg, signal_cfg)
    d = feed(c, SERVED_SMALL, 299, {}, pred=prediction({"north": 10}))
    assert d.action is adaptive.decide(SERVED_SMALL).action is Action.SWITCH
    assert d.reason["served_observed_arrivals_per_min"] is None and d.reason["served_anticipation"] == 0
    d = c.decide(at(SERVED_SMALL, 300), prediction({"north": 10}))   # window now full, nothing observed: +10/min
    assert d.reason["served_observed_arrivals_per_min"] == 0 and d.reason["served_predicted_increase_per_min"] == 10
    assert d.action is Action.KEEP


def test_surge_uses_only_the_predicted_increase(adaptive_cfg, signal_cfg):
    level = predictive(adaptive_cfg, signal_cfg)
    assert level.decide(SERVED_SMALL, prediction({"north": 10})).action is Action.KEEP   # level holds green
    steady = predictive(adaptive_cfg, signal_cfg, anticipation="surge")
    d = feed(steady, SERVED_SMALL, 300, {"north": 6}, pred=prediction({"north": 10}))     # observed 10/min
    assert d.reason["served_observed_arrivals_per_min"] == 10 and d.reason["served_anticipation"] == 0
    assert d.action is Action.SWITCH                                                    # = adaptive
    rising = predictive(adaptive_cfg, signal_cfg, anticipation="surge")
    d = feed(rising, SERVED_SMALL, 300, {"north": 30}, pred=prediction({"north": 10}))    # observed 2/min
    assert d.reason["served_predicted_increase_per_min"] == 8 and d.reason["served_anticipation"] == 8
    assert d.action is Action.KEEP


def test_surge_is_never_negative(adaptive_cfg, signal_cfg):
    c = predictive(adaptive_cfg, signal_cfg, anticipation="surge")
    d = feed(c, SERVED_SMALL, 300, {"north": 2, "east": 2}, pred=prediction({"north": 1, "east": 1}))  # 30/min seen
    assert d.reason["served_anticipation"] == 0 and d.reason["waiting_anticipation"] == 0
    assert d.reason["served_predicted_increase_per_min"] == 0                      # 1 - 30 clipped, not -29
    assert d.action is AdaptiveController(adaptive_cfg, signal_cfg).decide(SERVED_SMALL).action


def test_surge_window_slides_and_resets(adaptive_cfg, signal_cfg):
    c = predictive(adaptive_cfg, signal_cfg, anticipation="surge", surge_window_s=60)
    feed(c, SERVED_SMALL, 60, {"north": 1})
    assert c.observed_rate(Direction.NORTH) == 60
    feed(c, SERVED_SMALL, 59, {}, start=61)                          # the arrivals leave the 60 s window
    assert c.observed_rate(Direction.NORTH) == 0
    c.reset()
    assert c.observed_rate(Direction.NORTH) is None


def test_surge_observes_during_yellow(adaptive_cfg, signal_cfg):
    c = predictive(adaptive_cfg, signal_cfg, anticipation="surge", surge_window_s=60)
    d = feed(c, make_state(P.NS_YELLOW, 1), 60, {"east": 2})
    assert d.reason["rule"] == "transition_in_progress"
    assert c.observed_rate(Direction.EAST) == 30


# --- I2: waiting only, cap ------------------------------------------------------------------------

def test_waiting_only_never_holds_green(adaptive_cfg, signal_cfg):
    c = predictive(adaptive_cfg, signal_cfg, apply_to="waiting")
    d = c.decide(SERVED_SMALL, prediction({"north": 10}))
    assert d.action is Action.SWITCH and d.reason["served_anticipation"] == 0     # level would keep (see above)
    surge_waiting = make_state(P.NS_GREEN, 15, north={"vehicle_count": 6, "queue_length": 5},
                               east={"vehicle_count": 4, "queue_length": 4})       # adaptive keeps
    d = c.decide(surge_waiting, prediction({"east": 12, "north": 1}))
    assert d.action is Action.SWITCH and d.reason["waiting_anticipation"] == 12


@pytest.mark.parametrize("state", GRID_STATES[::5])
def test_cap_zero_is_adaptive(adaptive_cfg, signal_cfg, state):
    c = predictive(adaptive_cfg, signal_cfg, cap_ratio=0.0)
    adaptive = AdaptiveController(adaptive_cfg, signal_cfg)
    for p in GRID_PREDICTIONS:
        assert c.decide(state, p).action is adaptive.decide(state, p).action


def test_cap_limits_the_term_to_a_share_of_current_pressure(adaptive_cfg, signal_cfg):
    state = make_state(P.NS_GREEN, 15, north={"vehicle_count": 6, "queue_length": 5},
                       east={"vehicle_count": 4, "queue_length": 4})
    assert predictive(adaptive_cfg, signal_cfg).decide(state, prediction({"east": 12, "north": 1})).action is Action.SWITCH
    d = predictive(adaptive_cfg, signal_cfg, cap_ratio=0.5).decide(state, prediction({"east": 12, "north": 1}))
    assert d.reason["waiting_anticipation"] == 2 and d.reason["waiting_anticipation_capped"] is True   # 0.5 x 4
    assert d.reason["served_anticipation"] == 1 and "served_anticipation_capped" not in d.reason       # 1 < 0.5 x 5
    assert d.action is Action.KEEP                                                                     # 6 < 6 x 1.3


def test_cap_gives_an_empty_group_no_term(adaptive_cfg, signal_cfg):
    state = make_state(P.NS_GREEN, 15, north={"vehicle_count": 3, "queue_length": 3},
                       east={"vehicle_count": 1, "queue_length": 0})     # east has a vehicle, but no pressure
    d = predictive(adaptive_cfg, signal_cfg, cap_ratio=2.0).decide(state, prediction({"east": 20}))
    assert d.reason["waiting_anticipation"] == 0 and d.action is Action.KEEP


# --- I3: guard ------------------------------------------------------------------------------------

def test_guard_stops_the_forecast_holding_green_against_a_long_wait(adaptive_cfg, signal_cfg):
    def state(east_wait):
        return make_state(P.NS_GREEN, 15, north={"vehicle_count": 2, "queue_length": 2},
                          east={"vehicle_count": 4, "queue_length": 4, "waiting_time": east_wait})
    c = predictive(adaptive_cfg, signal_cfg, anticipation_max_wait_s=30)
    below = c.decide(state(29.9), prediction({"north": 10}))
    assert below.action is Action.KEEP and "served_anticipation_dropped" not in below.reason   # forecast holds
    for wait in (30.0, 45.0):                                                             # limit inclusive
        d = c.decide(state(wait), prediction({"north": 10}))
        assert d.reason["served_anticipation_dropped"] is True and d.reason["served_anticipation"] == 0
        assert d.action is AdaptiveController(adaptive_cfg, signal_cfg).decide(state(wait)).action


def test_guard_keeps_the_waiting_side_term(adaptive_cfg, signal_cfg):
    state = make_state(P.NS_GREEN, 15, north={"vehicle_count": 6, "queue_length": 5},
                       east={"vehicle_count": 4, "queue_length": 4, "waiting_time": 50})
    d = predictive(adaptive_cfg, signal_cfg, anticipation_max_wait_s=30).decide(state, prediction({"east": 12,
                                                                                                    "north": 3}))
    assert d.reason["served_anticipation_dropped"] is True and d.reason["served_anticipation"] == 0
    assert d.reason["waiting_anticipation"] == 12 and "waiting_anticipation_dropped" not in d.reason
    assert d.action is Action.SWITCH


# --- every variant keeps the safety and fairness rules ---------------------------------------------

ALL_VARIANTS = [{}, {"anticipation": "surge", "surge_window_s": 60}, {"apply_to": "waiting"}, {"cap_ratio": 0.5},
                {"anticipation_max_wait_s": 30},
                {"anticipation": "surge", "surge_window_s": 60, "apply_to": "waiting", "cap_ratio": 0.5,
                 "anticipation_max_wait_s": 30}]


@pytest.mark.parametrize("options", ALL_VARIANTS)
def test_min_green_and_max_red_wait_still_apply(adaptive_cfg, signal_cfg, options):
    c = predictive(adaptive_cfg, signal_cfg, weight=10.0, **options)
    early = make_state(P.NS_GREEN, 5, east={"vehicle_count": 4, "queue_length": 4})
    assert feed(c, early, 61, {"east": 1}, pred=prediction({"east": 50})).reason["rule"] == "min_green"
    starving = make_state(P.NS_GREEN, 30, north={"vehicle_count": 30, "queue_length": 30},
                          west={"vehicle_count": 1, "queue_length": 1, "time_since_green": 95})
    d = feed(c, starving, 61, {}, start=100, pred=prediction({"north": 50}))
    assert d.action is Action.SWITCH and d.reason["rule"] == "fairness_max_red_wait"
    idle = make_state(P.NS_GREEN, 30, north={"vehicle_count": 5, "queue_length": 5})
    assert c.decide(idle, prediction({"east": 50})).reason["rule"] == "no_competing_demand"


@pytest.mark.parametrize("options", ALL_VARIANTS[1:])
def test_variants_without_a_usable_forecast_are_adaptive(adaptive_cfg, signal_cfg, options):
    adaptive = AdaptiveController(adaptive_cfg, signal_cfg)
    c = predictive(adaptive_cfg, signal_cfg, use_warmup=False, **options)
    for state in GRID_STATES[::4]:
        assert c.decide(state, None) == adaptive.decide(state, None)
        assert c.decide(state, prediction({"north": 9}, warmup=True)) == adaptive.decide(state)
    with pytest.raises(ValueError):
        c.decide(SERVED_SMALL, prediction({"north": 1}, horizon=15))


# --- the variants file and evaluate_days ------------------------------------------------------------

def evaluate_days():
    spec = importlib.util.spec_from_file_location("evaluate_days", PROJECT_ROOT / "scripts" / "evaluate_days.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["evaluate_days"] = module
    spec.loader.exec_module(module)
    return module


# One improvement each: I1 (its window only matters in surge mode), I2 waiting-only, I2 cap, I3 guard.
IMPROVEMENTS = ({"anticipation", "surge_window_s"}, {"apply_to"}, {"cap_ratio"}, {"anticipation_max_wait_s"})


def test_each_variant_changes_one_improvement_and_baseline_none():
    ed = evaluate_days()
    variants = ed.load_variants()
    assert variants["baseline"] == {}
    assert set(variants) == {"baseline", "i1_surge", "i2_waiting_only", "i2_cap", "i3_guard",
                             "i1_surge_900", "i2_cap_025", "i3_guard_15"}
    default = PredictiveControllerConfig()
    for name, options in variants.items():
        resolved = dataclasses.replace(default, **options)                 # also validates the values
        changed = {f for f in ed.VARIANT_FIELDS if getattr(resolved, f) != getattr(default, f)}
        if name == "baseline":
            assert not changed
        else:
            assert changed and sum(changed <= group for group in IMPROVEMENTS) == 1, (name, changed)
            assert "anticipation" in changed or "surge_window_s" not in changed   # a window needs surge mode


def test_labels_without_a_variant_are_unchanged():
    ed = evaluate_days()
    assert ed.variant_label("predictive", 0.25, 5) == "predictive(w=0.25,h=5)"      # as in confirmation.yaml
    assert ed.variant_label("predictive", 0.25, 5, "lstm_grid_v1") == "predictive(w=0.25,h=5)[lstm_grid_v1]"
    assert ed.variant_label("adaptive", None, None) == "adaptive"
    assert ed.variant_label("predictive", 0.25, 5, None, "i1_surge") == "predictive(w=0.25,h=5)@i1_surge"


def test_variants_file_may_only_set_variant_fields(tmp_path):
    ed = evaluate_days()
    bad = tmp_path / "variants.yaml"
    bad.write_text(yaml.safe_dump({"variants": {"x": {"prediction_weight": 1.0}}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="prediction_weight"):
        ed.load_variants(bad)


@pytest.mark.parametrize("args, message", [
    (["--variants", "baseline", "i9_nope"], "Unknown variant(s) ['i9_nope']"),
    (["--variants", "baseline", "baseline"], "lists a variant twice"),
    (["--controllers", "adaptive", "--variants", "i1_surge"], "add predictive to --controllers"),
    (["--configs", "0.5"], "expected WEIGHT@VARIANT"),
    (["--configs", "half@baseline"], "expected WEIGHT@VARIANT"),
    (["--configs", "0.5@i9_nope"], "Unknown variant(s) ['i9_nope']"),
    (["--configs", "0.5@baseline", "0.5@baseline"], "lists a configuration twice"),
    (["--configs", "0.5@baseline", "--weights", "1"], "--configs replaces --weights and --variants"),
    (["--controllers", "adaptive", "--configs", "0.5@baseline"], "add predictive to --controllers"),
])
def test_bad_variant_requests_are_refused_before_any_run(args, message):
    import subprocess

    out = subprocess.run([sys.executable, "scripts/evaluate_days.py", "--split", "val", *args], capture_output=True,
                         text=True, cwd=PROJECT_ROOT)
    assert out.returncode != 0 and message in out.stderr


def test_with_predictive_applies_the_options():
    ed = evaluate_days()
    cfg = ed.with_predictive(load_config(), 0.5, 15, {"apply_to": "waiting"}).controllers.predictive
    assert (cfg.prediction_weight, cfg.horizon_min, cfg.apply_to, cfg.anticipation) == (0.5, 15, "waiting", "level")
    assert ed.with_predictive(load_config(), 0.25, 5).controllers.predictive == PredictiveControllerConfig()
