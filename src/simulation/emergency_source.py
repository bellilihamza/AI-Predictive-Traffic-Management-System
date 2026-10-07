"""Emergency vehicle observations from SUMO (TraCI / libsumo).

SUMO gives perfect knowledge of each emergency vehicle: its type (by vType id
prefix, ``emergency.vtype_prefixes``), route, position on the route and speed.
The signalised junctions still ahead are the route edges that are an approach of
a network intersection; the distance to each stop line is summed from lane
lengths. Everything leaves this module as source-agnostic
``EmergencyVehicleObservation``s - a camera-based source would produce the same.

The vehicle types used by the scenarios are defined once in ``EMERGENCY_VTYPES``
(written into the scenario route files and created on the fly when a vehicle is
dispatched into a running simulation). SUMO's ``bluelight`` device is not used:
it lets vehicles drive through red lights, which would hide what the green
corridor does; priority is decided by this project's own logic.
"""

from __future__ import annotations

from typing import Any, Mapping

from src.config import EmergencyConfig, NetworkConfig
from src.emergency.models import EmergencyVehicleObservation, UpcomingJunction
from src.traffic.state import Direction

# vType id -> SUMO attributes (vClass emergency; speeds within reason for a 50 km/h urban network).
EMERGENCY_VTYPES: dict[str, dict[str, str]] = {
    "ambulance": {"vClass": "emergency", "guiShape": "emergency", "length": "6.5", "minGap": "2.5",
                  "accel": "2.6", "decel": "4.5", "sigma": "0.2", "maxSpeed": "19.44", "speedFactor": "1.2",
                  "color": "1,1,1"},
    "fire_truck": {"vClass": "emergency", "guiShape": "firebrigade", "length": "10", "minGap": "2.5",
                   "accel": "1.6", "decel": "4.0", "sigma": "0.2", "maxSpeed": "16.67", "speedFactor": "1.1",
                   "color": "1,0,0"},
    "police": {"vClass": "emergency", "guiShape": "police", "length": "5", "minGap": "2.5",
               "accel": "3.0", "decel": "4.5", "sigma": "0.2", "maxSpeed": "22.22", "speedFactor": "1.2",
               "color": "0,0,1"},
}


def vtype_xml(type_id: str) -> str:
    attrs = " ".join(f'{k}="{v}"' for k, v in EMERGENCY_VTYPES[type_id].items())
    return f'    <vType id="{type_id}" {attrs}/>'


def emergency_type_of(vtype: str, prefixes: Mapping[str, str]) -> str | None:
    """Emergency type of a SUMO vType id, or None for normal traffic."""
    for prefix, kind in prefixes.items():
        if vtype == prefix or vtype.startswith(prefix + "_"):
            return kind
    return None


class SumoEmergencySource:
    """``observations(t)`` -> one EmergencyVehicleObservation per emergency vehicle in the simulation."""

    def __init__(self, client: Any, network: NetworkConfig, cfg: EmergencyConfig) -> None:
        self.client = client
        self.cfg = cfg
        self.approach = {edge: (inter.id, Direction(d)) for inter in network.intersections
                         for d, edge in inter.approaches.items()}
        self._length: dict[str, float] = {}
        self._types: dict[str, str] = {}       # vehicle id -> emergency type, for vehicles on the network
        self._initialised = False

    @property
    def conn(self):
        return self.client.connection

    def _edge_length(self, edge: str) -> float:
        if edge not in self._length:
            self._length[edge] = float(self.conn.lane.getLength(f"{edge}_0"))
        return self._length[edge]

    def _refresh(self) -> None:
        conn = self.conn
        new = list(conn.vehicle.getIDList()) if not self._initialised else list(conn.simulation.getDepartedIDList())
        self._initialised = True
        for vid in new:
            kind = emergency_type_of(conn.vehicle.getTypeID(vid), self.cfg.vtype_prefixes)
            if kind is not None:
                self._types[vid] = kind
        for vid in conn.simulation.getArrivedIDList():
            self._types.pop(vid, None)

    def observations(self, t: float | None = None) -> list[EmergencyVehicleObservation]:
        self._refresh()
        conn = self.conn
        out = []
        for vid, kind in list(self._types.items()):
            try:
                route = tuple(conn.vehicle.getRoute(vid))
                index = conn.vehicle.getRouteIndex(vid)
                road = conn.vehicle.getRoadID(vid)
                lane = conn.vehicle.getLaneID(vid)
                lane_pos = conn.vehicle.getLanePosition(vid)
                speed = conn.vehicle.getSpeed(vid)
                x, y = conn.vehicle.getPosition(vid)
            except Exception:   # vehicle left between the departed/arrived lists and now (teleport, removal)
                self._types.pop(vid, None)
                continue
            if index < 0:       # not yet inserted
                continue
            out.append(EmergencyVehicleObservation(
                id=vid, type=kind, speed=float(speed), upcoming=self.upcoming(route, index, road, lane_pos),
                position=(float(x), float(y)), current_edge=road, current_lane=lane, route=route,
                destination=route[-1] if route else "", source="SUMO"))
        return out

    def upcoming(self, route: tuple[str, ...], index: int, road: str, lane_pos: float) -> tuple[UpcomingJunction, ...]:
        """Signalised junctions still ahead on the route, with the distance to each stop line."""
        on_internal = road.startswith(":") or road != route[index]
        ahead, distance = [], 0.0
        for i in range(index, len(route)):
            edge = route[i]
            if i == index:
                if on_internal:          # already inside the junction at the end of this edge
                    continue
                distance = self._edge_length(edge) - lane_pos
            else:
                distance += self._edge_length(edge)
            if edge in self.approach:
                junction, direction = self.approach[edge]
                ahead.append(UpcomingJunction(junction, direction, max(0.0, distance)))
        return tuple(ahead)


def ensure_vtype(conn: Any, type_id: str) -> None:
    """Create an emergency vType in a running simulation if the loaded route files lack it."""
    if type_id in conn.vehicletype.getIDList():
        return
    spec = EMERGENCY_VTYPES[type_id]
    conn.vehicletype.copy("DEFAULT_VEHTYPE", type_id)
    conn.vehicletype.setVehicleClass(type_id, spec["vClass"])
    conn.vehicletype.setShapeClass(type_id, spec["guiShape"])
    conn.vehicletype.setLength(type_id, float(spec["length"]))
    conn.vehicletype.setMaxSpeed(type_id, float(spec["maxSpeed"]))
    conn.vehicletype.setSpeedFactor(type_id, float(spec["speedFactor"]))
    conn.vehicletype.setAccel(type_id, float(spec["accel"]))
    conn.vehicletype.setDecel(type_id, float(spec["decel"]))
    conn.vehicletype.setImperfection(type_id, float(spec["sigma"]))


def dispatch(conn: Any, vehicle_id: str, type_id: str, from_edge: str, to_edge: str) -> list[str]:
    """Insert an emergency vehicle now, on the fastest route from ``from_edge`` to ``to_edge``."""
    if type_id not in EMERGENCY_VTYPES:
        raise ValueError(f"Unknown emergency vehicle type {type_id!r}; known: {sorted(EMERGENCY_VTYPES)}")
    ensure_vtype(conn, type_id)
    edges = list(conn.simulation.findRoute(from_edge, to_edge, vType=type_id).edges)
    if not edges:
        raise ValueError(f"No route from {from_edge} to {to_edge}")
    route_id = f"route_{vehicle_id}"
    conn.route.add(route_id, edges)
    conn.vehicle.add(vehicle_id, route_id, typeID=type_id, depart="now", departLane="best", departSpeed="max")
    return edges


def entry_points(network: NetworkConfig) -> dict[str, tuple[str, str]]:
    """Where an emergency vehicle can enter / leave: name -> (in edge, out edge).

    Single intersection: the four approaches; a network: its external entry arms.
    """
    if network.entries:
        return {name: (e.in_edge, e.out_edge) for name, e in network.entries.items()}
    from src.simulation.routes import exit_edge

    inter = network.intersections[0]
    return {d: (edge, exit_edge(Direction(d))) for d, edge in inter.approaches.items()}
