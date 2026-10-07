"""Origin-destination demand for multi-intersection networks (SYNTHETIC / SIMULATED).

Demand enters at the network's external entries. Each origin-destination pair
travels on one fixed shortest path (written explicitly into the route file),
so the expected volume on every junction approach can be computed by summing
the OD flows whose path uses that approach - the same assignment a traffic
planner would do with a network model. Those expected volumes feed the
fixed-time (Webster) plans; controllers that sense traffic never see them.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml

from src.config import NETWORKS_DIR, NetworkConfig
from src.simulation.demand import Incident, _minutes, day_type_of, interpolate, load_demand_config
from src.traffic.state import Direction


def network_demand_config(network: NetworkConfig) -> dict[str, Any]:
    raw = yaml.safe_load((NETWORKS_DIR / f"{network.name}.yaml").read_text(encoding="utf-8")) or {}
    if "demand" not in raw:
        raise ValueError(f"Network {network.name} has no demand section")
    return raw


@dataclass(frozen=True)
class ODPair:
    origin: str
    destination: str
    share: float                       # fraction of the origin's flow
    edges: tuple[str, ...]             # route
    approaches: tuple[tuple[str, str], ...]   # (junction, direction) passed, in order


@lru_cache(maxsize=4)
def _net(net_file: str):
    import sumolib

    return sumolib.net.readNet(net_file)


def od_pairs(network: NetworkConfig) -> list[ODPair]:
    """All origin-destination pairs with their share and fixed shortest path."""
    demand = network_demand_config(network)["demand"]
    through, through_share = demand["through"], float(demand["through_share"])
    net = _net(str(network.net_file))
    approach_of = {inter.approaches[d.value]: (inter.id, d.value) for inter in network.intersections for d in Direction}
    entries = network.entries
    pairs = []
    for origin, entry in entries.items():
        others = [e for e in entries if e != origin]
        rest = [e for e in others if e != through.get(origin)]
        for dest in others:
            share = through_share if dest == through.get(origin) else (1 - through_share) / len(rest)
            path, _ = net.getShortestPath(net.getEdge(entry.in_edge), net.getEdge(entries[dest].out_edge))
            if path is None:
                raise ValueError(f"No route from {origin} to {dest}")
            edges = tuple(e.getID() for e in path)
            pairs.append(ODPair(origin, dest, share, edges, tuple(approach_of[e] for e in edges if e in approach_of)))
    return pairs


def approach_volumes(entry_vph: Mapping[str, float], pairs: Sequence[ODPair]) -> dict[str, dict[str, float]]:
    """Expected veh/h on every junction approach for the given entry flows: {junction: {direction: vph}}."""
    out: dict[str, dict[str, float]] = {}
    for pair in pairs:
        flow = float(entry_vph.get(pair.origin, 0.0)) * pair.share
        for junction, direction in pair.approaches:
            out.setdefault(junction, {d.value: 0.0 for d in Direction})[direction] += flow
    return out


def build_network_route_file(name: str, windows: Sequence[Mapping[str, float]], pairs: Sequence[ODPair],
                             comments: Sequence[str] = ()) -> str:
    """Route file with one fixed route per OD pair and Bernoulli flows per window."""
    from src.simulation.routes import VTYPE

    lines = ['<?xml version="1.0" encoding="UTF-8"?>']
    lines += [f"<!-- {c} -->" for c in comments]
    lines += ["<routes>", VTYPE]
    for p in pairs:
        lines.append(f'    <route id="{p.origin}_{p.destination}" edges="{" ".join(p.edges)}"/>')
    flows = []
    for w_idx, window in enumerate(windows):
        for p in pairs:
            prob = float(window.get(p.origin, 0.0)) * p.share / 3600.0
            if prob <= 0:
                continue
            if prob > 1:
                raise ValueError(f"{name}: demand from {p.origin} to {p.destination} exceeds 1 veh/s")
            flows.append((window["begin"], f'    <flow id="w{w_idx}_{p.origin}_{p.destination}" type="car" '
                          f'route="{p.origin}_{p.destination}" begin="{window["begin"]}" end="{window["end"]}" '
                          f'probability="{prob:.6f}" departLane="best" departSpeed="max"/>'))
    flows.sort(key=lambda f: f[0])
    lines += [f for _, f in flows]
    lines += ["</routes>", ""]
    return "\n".join(lines)


def schedule_from_windows(windows: Sequence[Mapping[str, float]], pairs: Sequence[ODPair],
                          interval_s: float, duration_s: float) -> dict[str, list[tuple[float, dict[str, float]]]]:
    """Per junction: [(start_s, expected approach veh/h), ...] averaged over each planning interval."""
    out: dict[str, list[tuple[float, dict[str, float]]]] = {}
    t = 0.0
    while t < duration_s:
        end = min(t + interval_s, duration_s)
        span, entry_avg = 0.0, {}
        for w in windows:
            overlap = min(end, float(w["end"])) - max(t, float(w["begin"]))
            if overlap <= 0:
                continue
            span += overlap
            for k, v in w.items():
                if k not in ("begin", "end"):
                    entry_avg[k] = entry_avg.get(k, 0.0) + float(v) * overlap
        if span > 0:
            entry_avg = {k: v / span for k, v in entry_avg.items()}
            for junction, vols in approach_volumes(entry_avg, pairs).items():
                out.setdefault(junction, []).append((t, vols))
        t = end
    return out


# ------------------------------------------------------------------ synthetic days
@dataclass
class NetworkDayDemand:
    day: date
    day_type: str
    start: datetime
    duration_s: int
    seed: int
    windows: list[dict[str, float]]          # realised entry flows
    expected: list[dict[str, float]]         # noise-free calendar entry flows
    incidents: list[dict[str, Any]] = field(default_factory=list)   # {"entry", "start_s", "end_s", "multiplier"}


def generate_network_day(day: date, seed: int, network: NetworkConfig,
                         config: Mapping[str, Any] | None = None) -> NetworkDayDemand:
    """Calendar demand at every entry, with the same noise and incident model as the single intersection."""
    config = config or load_demand_config()
    demand = network_demand_config(network)["demand"]
    sim, noise, inc_cfg = config["simulation"], config.get("noise", {}), config.get("incidents", {})
    start_min, end_min = _minutes(sim["start"]), _minutes(sim["end"])
    bin_minutes, scale = int(sim.get("bin_minutes", 5)), float(sim.get("scale", 1.0))
    day_type = day_type_of(day, config["day_types"])
    profile = config["profiles"][day_type]
    rng = random.Random(f"{network.name}-{seed}-{day.isoformat()}")

    entries = list(network.entries)
    shift = rng.gauss(0.0, float(noise.get("time_shift_sigma_min", 0.0)))
    day_factor = {e: max(0.0, rng.gauss(1.0, float(noise.get("day_factor_sigma", 0.0)))) for e in entries}
    incidents = []
    if rng.random() < float(inc_cfg.get("probability_per_day", 0.0)):
        lo, hi = _minutes(inc_cfg.get("earliest", sim["start"])), _minutes(inc_cfg.get("latest", sim["end"]))
        begin_min = rng.uniform(lo, hi)
        duration = rng.uniform(*inc_cfg.get("duration_min", [10, 30]))
        incidents.append({"entry": rng.choice(entries), "start_s": round((begin_min - start_min) * 60),
                          "end_s": round((begin_min + duration - start_min) * 60),
                          "multiplier": round(rng.uniform(*inc_cfg.get("multiplier", [2.0, 3.0])), 2)})

    bin_sigma = float(noise.get("bin_sigma", 0.0))
    windows, expected = [], []
    t = start_min
    while t < end_min:
        t_end = min(t + bin_minutes, end_min)
        base = {"begin": (t - start_min) * 60, "end": (t_end - start_min) * 60}
        w, e = dict(base), dict(base)
        for entry in entries:
            side = demand["profile_side"][entry]
            factor = scale * float(demand["factor"][entry])
            e[entry] = round(factor * interpolate(profile[side], (t + t_end) / 2), 1)
            value = factor * interpolate(profile[side], (t + t_end) / 2 - shift)
            value *= day_factor[entry] * max(0.0, rng.gauss(1.0, bin_sigma))
            for inc in incidents:
                if inc["entry"] == entry and base["begin"] < inc["end_s"] and base["end"] > inc["start_s"]:
                    value *= inc["multiplier"]
            w[entry] = round(value, 1)
        windows.append(w)
        expected.append(e)
        t = t_end
    start = datetime.combine(day, time(0, 0)) + timedelta(minutes=start_min)
    return NetworkDayDemand(day, day_type, start, int((end_min - start_min) * 60), seed, windows, expected, incidents)


def incident_as_single(inc: Mapping[str, Any], network: NetworkConfig) -> Incident:
    """Express an entry incident as a (junction approach) Incident for storage/analysis."""
    entry = network.entries[inc["entry"]]
    return Incident(Direction(entry.direction), inc["start_s"], inc["end_s"], inc["multiplier"])


def write_network_sumocfg(route_file: Path, network: NetworkConfig, end: int, cfg_dir: Path) -> str:
    from src.simulation.routes import build_sumocfg

    return build_sumocfg(route_file, network.net_file, network.signal_program, end, cfg_dir,
                         generator="src/simulation/network_demand.py")
