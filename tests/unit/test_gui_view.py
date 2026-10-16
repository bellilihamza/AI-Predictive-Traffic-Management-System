"""sumo-gui display settings (src/simulation/gui_view.py): display only, GUI runs only."""

import xml.dom.minidom

from src.config import load_config
from src.simulation.gui_view import BACKGROUND_ID, FOCUS_M, GUI_SETTINGS, SCHEME, GuiDecorator, car_colour


class FakeConnection:
    """Records the TraCI calls the decorator makes."""

    def __init__(self, junctions=None, departed=(), classes=None):
        self.calls = []
        self._junctions = junctions or {}
        self._departed = list(departed)
        self._classes = classes or {}
        outer = self

        class Simulation:
            def getNetBoundary(self):
                return (0.0, 0.0), (600.0, 600.0)

            def getDepartedIDList(self):
                return outer._departed

        class Polygon:
            def add(self, *args, **kwargs):
                outer.calls.append(("polygon.add", args, kwargs))

        class Gui:
            def setSchema(self, view, name):
                outer.calls.append(("gui.setSchema", view, name))

            def setBoundary(self, view, *box):
                outer.calls.append(("gui.setBoundary", view, box))

        class Junction:
            def getPosition(self, j):
                return outer._junctions[j]

        class Vehicle:
            def getVehicleClass(self, v):
                return outer._classes[v]

            def setColor(self, v, colour):
                outer.calls.append(("vehicle.setColor", v, colour))

        self.simulation, self.polygon, self.gui, self.junction, self.vehicle = (
            Simulation(), Polygon(), Gui(), Junction(), Vehicle())


def test_settings_file_is_valid_xml_with_the_real_world_scheme():
    doc = xml.dom.minidom.parse(str(GUI_SETTINGS))      # a "--" inside a comment would break it
    assert doc.getElementsByTagName("scheme")[0].getAttribute("name") == SCHEME == "real world"


def test_setup_draws_a_background_below_the_roads_and_centres_the_junction():
    conn = FakeConnection(junctions={"C": (300.0, 300.0)})
    GuiDecorator(conn, ["C"]).setup()
    (name, args, kwargs), schema, boundary = conn.calls
    assert name == "polygon.add" and args[0] == BACKGROUND_ID
    assert kwargs["layer"] < 0 and kwargs["fill"] is True                    # below the road network
    assert schema == ("gui.setSchema", "View #0", "real world")
    assert boundary == ("gui.setBoundary", "View #0", (300 - FOCUS_M, 300 - FOCUS_M, 300 + FOCUS_M, 300 + FOCUS_M))


def test_grid_view_frames_every_junction_and_no_junction_frames_the_network():
    conn = FakeConnection(junctions={"A": (0.0, 300.0), "B": (300.0, 300.0), "C": (0.0, 0.0), "D": (300.0, 0.0)})
    assert GuiDecorator(conn, list("ABCD")).view_box((0, 0, 600, 600)) == (-FOCUS_M, -FOCUS_M, 300 + FOCUS_M,
                                                                            300 + FOCUS_M)
    assert GuiDecorator(conn).view_box((0, 0, 600, 600)) == (-5, -5, 605, 605)


def test_only_ordinary_cars_are_recoloured():
    conn = FakeConnection(departed=["car_1", "amb_1"], classes={"car_1": "passenger", "amb_1": "emergency"})
    GuiDecorator(conn).step()
    assert conn.calls == [("vehicle.setColor", "car_1", car_colour("car_1"))]
    assert car_colour("car_1") == car_colour("car_1")                       # stable between runs


def test_gui_settings_only_for_gui_runs():
    from src.simulation.scenario_runner import build_controllers, scenario_spec
    from src.simulation.session import SimulationSession

    cfg = load_config(env={})
    spec = scenario_spec("normal", 60, cfg)
    ctrl = build_controllers("fixed", cfg, spec)
    headless = SimulationSession(spec, ctrl, "fixed", cfg).sumo_args()
    gui = SimulationSession(spec, ctrl, "fixed", cfg, gui=True).sumo_args()
    assert "--gui-settings-file" not in headless
    assert gui[gui.index("--gui-settings-file") + 1] == str(GUI_SETTINGS)
