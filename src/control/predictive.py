"""Predictive controller (spec section 34): current state + short-term forecast.

Same rules and safety constraints as the adaptive controller, but each phase
group's pressure gets an anticipation term:

    pressure += prediction_weight * expected arrivals per minute over the next H minutes

so green is held longer when the served side is about to get busier, and
handed over earlier when the waiting side is about to surge. Without a usable
forecast (none yet, or warm-up when ``use_warmup`` is false) it behaves
exactly like the adaptive controller; ``prediction_weight = 0`` is the same as
adaptive by construction.

Optional variants (``controllers.predictive`` in the config; every default is the
original controller above, so existing results are unchanged). They are hypotheses
to be tested on validation days, not established improvements:

* I1 ``anticipation: surge``: the term uses, per approach, only the part of the
  predicted rate above the rate observed over the last ``surge_window_s`` seconds,
  ``max(0, predicted - observed)``, summed over the group. The level of demand is
  already in the current queues; this keeps only the predicted increase. Until a
  full window has been observed the term is 0 (adaptive behaviour).
* I2 ``apply_to: waiting``: only the waiting group gets the term, so a forecast can
  hand green over earlier but never hold it longer. ``cap_ratio``: a group's term
  is at most ``cap_ratio`` x its current (adaptive) pressure.
* I3 ``anticipation_max_wait_s``: once the mean wait on any waiting approach
  reaches this many seconds, the served group's term is dropped, so a forecast
  can no longer hold green against an approach that has waited that long (the
  waiting group's term, which can only bring its green earlier, is kept).

The options combine in this order: term (I1), waiting only and cap (I2), guard (I3).
"""

from __future__ import annotations

from collections import deque
from typing import Any

from src.config import AdaptiveControllerConfig, PredictiveControllerConfig, SignalConfig
from src.control.adaptive import AdaptiveController
from src.control.base import ControlDecision
from src.traffic.prediction import TrafficPrediction
from src.traffic.state import Direction, IntersectionState, PhaseGroup, TrafficState


class PredictiveController(AdaptiveController):
    name = "predictive"
    needs_prediction = True

    def __init__(self, cfg: AdaptiveControllerConfig, predictive: PredictiveControllerConfig,
                 signal: SignalConfig) -> None:
        super().__init__(cfg, signal)
        self.predictive = predictive
        self._observed: deque[tuple[float, dict[Direction, int]]] = deque()   # (sim_time, arrivals) per step
        self._observed_sum: dict[Direction, int] = {d: 0 for d in Direction}
        self._first_seen: float | None = None

    def reset(self) -> None:
        self._observed.clear()
        self._observed_sum = {d: 0 for d in Direction}
        self._first_seen = None

    def decide(self, state: TrafficState, prediction: Any | None = None) -> ControlDecision:
        if self.predictive.anticipation == "surge":
            self.observe(state)          # every step, also during yellow / all-red
        return super().decide(state, prediction)

    # --- I1: observed arrivals ----------------------------------------------------------------------

    def observe(self, state: TrafficState) -> None:
        """Record this step's arrivals per approach, keeping the last ``surge_window_s`` seconds."""
        inter = state.intersection()
        now = state.sim_time
        if self._first_seen is None:
            self._first_seen = now
        arrivals = {d: inter[d].arrivals for d in Direction if d in inter.directions}
        self._observed.append((now, arrivals))
        for d, n in arrivals.items():
            self._observed_sum[d] += n
        while self._observed and self._observed[0][0] <= now - self.predictive.surge_window_s:
            _, old = self._observed.popleft()
            for d, n in old.items():
                self._observed_sum[d] -= n

    def observed_rate(self, direction: Direction) -> float | None:
        """Observed arrivals per minute over the last window; None until a full window is observed."""
        window = self.predictive.surge_window_s
        if self._first_seen is None or not self._observed or self._observed[-1][0] - self._first_seen < window:
            return None
        return self._observed_sum[direction] / window * 60

    # --- anticipation -------------------------------------------------------------------------------

    def usable(self, prediction: Any | None) -> bool:
        if not isinstance(prediction, TrafficPrediction):
            return False
        if prediction.warmup and not self.predictive.use_warmup:
            return False
        h = self.predictive.horizon_min
        if h not in prediction.horizons:
            raise ValueError(f"Prediction has horizons {prediction.horizons}, controller needs {h}")
        return True

    def anticipation(self, group: PhaseGroup, prediction: Any | None) -> tuple[float, dict[str, Any]]:
        """The original term: prediction_weight x predicted arrivals/min of the group."""
        if not self.usable(prediction):
            return 0.0, {}
        h = self.predictive.horizon_min
        rate = prediction.group_arrival_rate(group, h)
        return self.predictive.prediction_weight * rate, {
            "predicted_arrivals_per_min": round(rate, 2),
            "prediction_horizon_min": h,
            "prediction_warmup": prediction.warmup,
        }

    def surge(self, group: PhaseGroup, prediction: TrafficPrediction) -> tuple[float, dict[str, Any]]:
        """I1: prediction_weight x sum over the group's approaches of max(0, predicted - observed)."""
        h = self.predictive.horizon_min
        observed = {d: self.observed_rate(d) for d in group.directions}
        if any(v is None for v in observed.values()):
            increase = 0.0
            info: dict[str, Any] = {"observed_arrivals_per_min": None}
        else:
            increase = sum(max(0.0, prediction.arrival_rate(d, h) - observed[d]) for d in group.directions)
            info = {"observed_arrivals_per_min": round(sum(observed.values()), 2)}
        info["predicted_increase_per_min"] = round(increase, 2)
        return self.predictive.prediction_weight * increase, info

    def variant_active(self) -> bool:
        p = self.predictive
        return (p.anticipation != "level" or p.apply_to != "both" or p.cap_ratio is not None
                or p.anticipation_max_wait_s is not None)

    def anticipate(self, inter: IntersectionState, served: PhaseGroup, waiting: PhaseGroup,
                   prediction: Any | None) -> tuple[float, dict[str, Any], float, dict[str, Any]]:
        a_served, served_info = self.anticipation(served, prediction)
        a_waiting, waiting_info = self.anticipation(waiting, prediction)
        if not self.variant_active() or not served_info:     # original controller, or no usable forecast
            return a_served, served_info, a_waiting, waiting_info
        p = self.predictive
        terms = {served: a_served, waiting: a_waiting}
        infos = {served: dict(served_info), waiting: dict(waiting_info)}
        for group in (served, waiting):
            if p.anticipation == "surge":                                         # I1
                terms[group], extra = self.surge(group, prediction)
                infos[group].update(extra)
            if p.apply_to == "waiting" and group is served:                       # I2
                terms[group] = 0.0
            if p.cap_ratio is not None:                                           # I2
                cap = p.cap_ratio * self.pressure(inter, group)
                if terms[group] > cap:
                    terms[group] = cap
                    infos[group]["anticipation_capped"] = True
        if p.anticipation_max_wait_s is not None:                                 # I3
            longest = max(inter[d].waiting_time for d in waiting.directions)
            if longest >= p.anticipation_max_wait_s and terms[served] > 0:
                terms[served] = 0.0
                infos[served]["anticipation_dropped"] = True
        for group in (served, waiting):
            infos[group]["anticipation"] = round(terms[group], 2)
        return terms[served], infos[served], terms[waiting], infos[waiting]
