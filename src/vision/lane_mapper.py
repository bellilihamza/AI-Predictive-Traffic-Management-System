"""Tracks -> per-approach traffic measurements (spec sections 14-15).

Each track's ground point (bottom-centre of its box) is placed in an approach
zone. Definitions mirror the SUMO adapter as closely as a camera allows:

* ``vehicle_count``: tracked vehicles in the zone;
* ``arrivals``: vehicles that entered the zone since the previous observation
  (vehicles already there when the video starts count once, as in SUMO);
* ``throughput``: vehicles that crossed the zone's stop line (or, without a
  stop line, left the zone) since the previous observation;
* ``stopped_vehicles`` / ``queue_length``: vehicles in the zone slower than
  ``stopped_speed_kmh`` (speed over ``speed_window_s``);
* ``waiting_time``: mean accumulated time stopped while in the zone;
* ``average_speed``: mean speed in km/h - approximate, from a single
  metres-per-pixel scale (perspective is ignored);
* ``density``: vehicles / zone capacity, capped at 1.

A track unseen for ``lost_track_s`` leaves the measurements, but the tracker may
re-emit the same id after a short occlusion (ByteTrack keeps lost ids for ~30
frames). Such an id is the same vehicle: its arrivals, stop-line crossings and
waiting time are remembered, so each id counts once per zone over the video.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Iterable, Mapping

from src.config import VisionConfig
from src.traffic.state import Direction, DirectionState
from src.vision.camera import CameraConfig
from src.vision.geometry import Point, distance, ground_point, point_in_polygon, segments_intersect
from src.vision.tracker import Track


@dataclass
class _TrackState:
    cls: str
    last_seen: float
    positions: deque = field(default_factory=deque)     # (t, x, y)
    zone: Direction | None = None
    arrived: set = field(default_factory=set)
    departed: set = field(default_factory=set)
    speed_kmh: float | None = None
    stopped_s: float = 0.0


class ZoneMapper:
    def __init__(self, camera: CameraConfig, vision: VisionConfig | None = None) -> None:
        self.camera = camera
        self.cfg = vision or VisionConfig()
        self.tracks: dict[int, _TrackState] = {}
        self._lost: dict[int, _TrackState] = {}          # dropped tracks, in case the tracker re-emits the id
        self.now = 0.0
        self._arrivals = {d: 0 for d in Direction}
        self._throughput = {d: 0 for d in Direction}

    def zone_of(self, p: Point) -> Direction | None:
        for d, zone in self.camera.approaches.items():
            if point_in_polygon(p, zone.polygon):
                return d
        return None

    def update(self, t: float, tracks: Iterable[Track]) -> None:
        """Feed the tracks of one processed frame at video time ``t`` (seconds)."""
        self.now = t
        for track in tracks:
            p = ground_point(track.bbox)
            st = self.tracks.get(track.id)
            if st is None:
                st = self.tracks[track.id] = self._lost.pop(track.id, None) or _TrackState(track.cls, t)
            prev = (st.positions[-1][1], st.positions[-1][2]) if st.positions else None
            gap = t - st.last_seen
            st.last_seen, st.cls = t, track.cls
            st.positions.append((t, p[0], p[1]))
            while len(st.positions) > 2 and t - st.positions[1][0] >= self.cfg.speed_window_s:
                st.positions.popleft()
            t0, x0, y0 = st.positions[0]
            if t - t0 >= min(0.5, self.cfg.speed_window_s) and t > t0:
                st.speed_kmh = distance((x0, y0), p) * self.camera.metres_per_pixel / (t - t0) * 3.6

            zone = self.zone_of(p)
            old = st.zone
            if old is not None and prev is not None and old not in st.departed:
                line = self.camera.approaches[old].stop_line
                left = (segments_intersect(prev, p, *line) if line is not None else zone != old)
                if left:
                    self._throughput[old] += 1
                    st.departed.add(old)
            if zone is not None and zone not in st.arrived:
                self._arrivals[zone] += 1
                st.arrived.add(zone)
            if zone is not None and old == zone and self._stopped(st):
                st.stopped_s += gap
            st.zone = zone

        for track_id in [i for i, st in self.tracks.items() if t - st.last_seen > self.cfg.lost_track_s]:
            st = self.tracks.pop(track_id)
            st.positions.clear()                         # no displacement or crossing across the gap
            st.speed_kmh, st.zone = None, None
            self._lost[track_id] = st

    def _stopped(self, st: _TrackState) -> bool:
        return st.speed_kmh is not None and st.speed_kmh < self.cfg.stopped_speed_kmh

    def direction_states(self, time_since_green: Mapping[Direction, float] | None = None
                         ) -> dict[Direction, DirectionState]:
        """Measurements now; arrivals and throughput count since the previous call."""
        out = {}
        for d in Direction:
            zone = self.camera.approaches.get(d)
            present = [st for st in self.tracks.values() if st.zone is d]
            speeds = [st.speed_kmh for st in present if st.speed_kmh is not None]
            stopped = sum(1 for st in present if self._stopped(st))
            out[d] = DirectionState(
                vehicle_count=len(present),
                queue_length=stopped,
                density=min(1.0, len(present) / zone.capacity) if zone else 0.0,
                average_speed=sum(speeds) / len(speeds) if speeds else 0.0,
                waiting_time=sum(st.stopped_s for st in present) / len(present) if present else 0.0,
                stopped_vehicles=stopped,
                throughput=self._throughput[d],
                arrivals=self._arrivals[d],
                time_since_green=float((time_since_green or {}).get(d, 0.0)),
            )
        self._arrivals = {d: 0 for d in Direction}
        self._throughput = {d: 0 for d in Direction}
        return out
