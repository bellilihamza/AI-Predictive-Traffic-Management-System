"""Nicer sumo-gui display for ``--gui`` runs. Display only: nothing here changes the simulation.

* the "real world" view scheme (car shapes, lane arrows, markings) from ``sumo/gui/view.xml``;
* a green background below the road network (a polygon on a negative layer, drawn under the
  roads and ignored by the simulation);
* the view fitted to the network when the run starts;
* varied colours for ordinary cars (a vehicle's colour has no effect on how it drives); emergency
  vehicles keep their own colours and shapes.

Headless runs never use this module, so their results stay byte-identical.
"""

from __future__ import annotations

import zlib
from typing import Any

from src.config import PROJECT_ROOT

GUI_SETTINGS = PROJECT_ROOT / "sumo" / "gui" / "view.xml"
VIEW = "View #0"
SCHEME = "real world"     # built-in sumo-gui scheme: car shapes, lane arrows and markings
BACKGROUND_ID = "decor_background"
GRASS = (62, 128, 52, 255)
MARGIN_M = 40.0
# Car colours, picked from the vehicle id so a vehicle keeps its colour between runs.
CAR_COLOURS = [(205, 40, 40, 255), (235, 120, 30, 255), (245, 190, 40, 255), (60, 120, 210, 255),
               (230, 230, 230, 255), (110, 110, 115, 255), (35, 150, 85, 255), (25, 25, 30, 255)]


def car_colour(vehicle_id: str) -> tuple[int, int, int, int]:
    return CAR_COLOURS[zlib.crc32(vehicle_id.encode()) % len(CAR_COLOURS)]


FOCUS_M = 60.0           # the view shows this much around the signalised junction(s)


class GuiDecorator:
    """Applies the display settings to a running sumo-gui (TraCI connection).

    ``junctions`` are the signalised junctions to centre the view on (the whole network if none).
    """

    def __init__(self, connection: Any, junctions: list[str] | None = None) -> None:
        self.conn = connection
        self.junctions = list(junctions or [])

    def setup(self) -> None:
        (xmin, ymin), (xmax, ymax) = self.conn.simulation.getNetBoundary()
        m = MARGIN_M
        shape = [(xmin - m, ymin - m), (xmax + m, ymin - m), (xmax + m, ymax + m), (xmin - m, ymax + m)]
        self.conn.polygon.add(BACKGROUND_ID, shape, GRASS, fill=True, polygonType="decoration", layer=-1)
        self.conn.gui.setSchema(VIEW, SCHEME)
        self.conn.gui.setBoundary(VIEW, *self.view_box((xmin, ymin, xmax, ymax)))

    def view_box(self, network: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
        if not self.junctions:
            xmin, ymin, xmax, ymax = network
            return xmin - 5, ymin - 5, xmax + 5, ymax + 5
        xs, ys = zip(*(self.conn.junction.getPosition(j) for j in self.junctions))
        return min(xs) - FOCUS_M, min(ys) - FOCUS_M, max(xs) + FOCUS_M, max(ys) + FOCUS_M

    def step(self) -> None:
        for vid in self.conn.simulation.getDepartedIDList():
            if self.conn.vehicle.getVehicleClass(vid) == "passenger":
                self.conn.vehicle.setColor(vid, car_colour(vid))
