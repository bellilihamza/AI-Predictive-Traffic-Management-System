"""TraCI adapter: SUMO -> TrafficState and SignalPhase -> SUMO.

All SUMO-specific reading/writing for an intersection lives here. The adapter
contains no control logic (spec phase 3).
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from src.config import IntersectionConfig
from src.errors import InvalidTrafficStateError, SumoConnectionError
from src.simulation.signal_states import ControlledLink, approach_for_edge, build_phase_states
from src.simulation.sumo_client import SumoClient
from src.traffic import features
from src.traffic.state import Direction, DirectionState, IntersectionState, SignalPhase, TrafficState

logger = logging.getLogger(__name__)

# Simulation time 0 is mapped to this wall-clock instant for the timestamp field.
SIM_EPOCH = datetime(2026, 1, 1, tzinfo=timezone.utc)


class TraciAdapter:
    def __init__(self, client: SumoClient, cfg: IntersectionConfig, sim_epoch: datetime = SIM_EPOCH) -> None:
        self.client = client
        self.cfg = cfg
        self.sim_epoch = sim_epoch
        self._lanes: dict[Direction, list[str]] = {}
        self._capacity: dict[Direction, float] = {}
        self._phase_states: dict[SignalPhase, str] = {}
        self._state_to_phase: dict[str, SignalPhase] = {}
        self._prev_ids: dict[Direction, set[str]] = {d: set() for d in Direction}
        self._observed_phase: SignalPhase | None = None
        self._phase_since = 0.0
        self._last_green: dict[Direction, float] = {d: 0.0 for d in Direction}
        self._initialised = False
        self._backlog: set[str] | None = None
        self.removed_vehicles: set[str] = set()

    @property
    def conn(self):
        return self.client.connection

    # ------------------------------------------------------------------ setup
    def initialise(self) -> None:
        """Discover lanes and controlled links. Call once after SUMO started."""
        conn = self.conn
        tls_ids = conn.trafficlight.getIDList()
        if self.cfg.tls_id not in tls_ids:
            raise SumoConnectionError(f"Traffic light {self.cfg.tls_id!r} not found in network (have {tls_ids})")

        for direction in Direction:
            edge = self.cfg.approaches[direction.value]
            n_lanes = conn.edge.getLaneNumber(edge)
            lanes = [f"{edge}_{i}" for i in range(n_lanes)]
            self._lanes[direction] = lanes
            self._capacity[direction] = features.approach_capacity(
                (conn.lane.getLength(lane) for lane in lanes), self.cfg.vehicle_spacing_m
            )

        links: list[ControlledLink] = []
        for link_group in conn.trafficlight.getControlledLinks(self.cfg.tls_id):
            if not link_group:
                links.append(ControlledLink(None, "s"))
                continue
            in_lane, out_lane, _via = link_group[0]
            turn = "s"
            for link in conn.lane.getLinks(in_lane):
                if link[0] == out_lane:
                    turn = link[6]
                    break
            edge = conn.lane.getEdgeID(in_lane)
            links.append(ControlledLink(approach_for_edge(edge, self.cfg.approaches), turn))
        self._phase_states = build_phase_states(links)
        self._state_to_phase = {s: p for p, s in self._phase_states.items()}
        # Runs may start mid-day (--begin): count red time from the simulation start, not from 0.
        start = conn.simulation.getTime()
        self._last_green = {d: start for d in Direction}
        self._phase_since = start
        self._initialised = True
        logger.info("Adapter initialised", extra={"tls": self.cfg.tls_id, "links": len(links)})

    def phase_state_string(self, phase: SignalPhase) -> str:
        self._require_init()
        return self._phase_states[phase]

    # --------------------------------------------------------------- control
    def apply_signal(self, phase: SignalPhase) -> None:
        """Set the traffic light to the given logical phase."""
        self._require_init()
        self.conn.trafficlight.setRedYellowGreenState(self.cfg.tls_id, self._phase_states[phase])
        # The new state is in force from the current instant, so time the phase from now
        # rather than from the next observation (which would lag by one step).
        if phase != self._observed_phase:
            self._observed_phase = phase
            self._phase_since = self.sim_time()

    # ----------------------------------------------------------- observation
    def sim_time(self) -> float:
        return self.conn.simulation.getTime()

    def running_vehicles(self) -> int:
        """Vehicles currently driving in the network."""
        return self.conn.vehicle.getIDCount()

    def block_new_arrivals(self) -> int:
        """Remove vehicles generated after the demand period ended.

        The first call snapshots the insertion backlog (vehicles that were
        generated during the demand period but are still waiting to enter);
        those are real demand and are kept. Any vehicle generated later is
        removed before it enters the network, so the network can drain even
        when the run is shorter than the scenario's flow definitions.
        Returns how many vehicles were removed.
        """
        conn = self.conn
        pending = set(conn.simulation.getPendingVehicles())
        if self._backlog is None:
            self._backlog = pending
            return 0
        # Flow vehicles are usually loaded and inserted within the same step.
        new = (pending - self._backlog) | set(conn.simulation.getLoadedIDList())
        for veh in new:
            conn.vehicle.remove(veh)
        self.removed_vehicles |= new
        return len(new)

    def current_phase(self) -> SignalPhase:
        state = self.conn.trafficlight.getRedYellowGreenState(self.cfg.tls_id)
        try:
            return self._state_to_phase[state]
        except KeyError:
            raise InvalidTrafficStateError(f"Unrecognised signal state {state!r}") from None

    def get_traffic_state(self) -> TrafficState:
        """Read the current SUMO state and convert it into a TrafficState."""
        self._require_init()
        conn = self.conn
        now = self.sim_time()

        phase = self.current_phase()
        if phase != self._observed_phase:
            self._observed_phase = phase
            self._phase_since = now
        served = phase.group.directions if phase.is_green else ()
        for d in served:
            self._last_green[d] = now

        directions: dict[Direction, DirectionState] = {}
        for direction, lanes in self._lanes.items():
            ids: list[str] = []
            for lane in lanes:
                ids.extend(conn.lane.getLastStepVehicleIDs(lane))
            speeds = [conn.vehicle.getSpeed(v) for v in ids]
            waits = [conn.vehicle.getAccumulatedWaitingTime(v) for v in ids]
            queue = sum(conn.lane.getLastStepHaltingNumber(lane) for lane in lanes)
            current_ids = set(ids)
            directions[direction] = DirectionState(
                vehicle_count=len(ids),
                queue_length=min(queue, len(ids)),
                density=features.density(len(ids), self._capacity[direction]),
                average_speed=features.ms_to_kmh(features.mean_or_zero(speeds)),
                waiting_time=features.mean_or_zero(waits),
                stopped_vehicles=features.count_stopped(speeds, self.cfg.stopped_speed_threshold_ms),
                throughput=features.departed_vehicles(self._prev_ids[direction], current_ids),
                arrivals=features.arrived_vehicles(self._prev_ids[direction], current_ids),
                time_since_green=0.0 if direction in served else now - self._last_green[direction],
            )
            self._prev_ids[direction] = current_ids

        intersection = IntersectionState(
            intersection_id=self.cfg.id,
            directions=directions,
            signal_phase=phase,
            time_in_phase=now - self._phase_since,
        )
        return TrafficState(
            timestamp=(self.sim_epoch + timedelta(seconds=now)).isoformat(),
            sim_time=now,
            intersections={self.cfg.id: intersection},
            source="SUMO",
        )

    def _require_init(self) -> None:
        if not self._initialised:
            raise SumoConnectionError("TraciAdapter.initialise() must be called first")
