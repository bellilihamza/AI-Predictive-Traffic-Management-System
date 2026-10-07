import pytest

from src.config import available_networks, load_config, load_network
from src.errors import ConfigurationError


def test_single_network_is_the_default():
    cfg = load_config(env={})
    assert cfg.net.name == "single" and cfg.net.ids == [cfg.intersection.id]
    assert cfg.with_network("single") is cfg
    assert cfg.net.upstream(cfg.intersection.id, "north") is None


def test_grid_network_loads_with_topology():
    cfg = load_config(env={}).with_network("grid")
    net = cfg.net
    assert net.name == "grid" and net.ids == ["A", "B", "C", "D"]
    assert cfg.intersection.id == "A" and cfg.paths.network.name == "grid.net.xml"
    assert cfg.intersections[0].vehicle_spacing_m == 7.5     # inherited from the main config
    assert net.upstream("A", "east") == "B" and net.upstream("A", "south") == "C"
    assert net.upstream("D", "west") == "C" and net.upstream("D", "north") == "B"
    assert net.upstream("A", "north") is None and net.upstream("B", "east") is None
    assert net.downstream_direction("A", "B") == "west"      # A -> B traffic arrives on B's west approach
    assert net.downstream_direction("A", "D") is None
    assert len(net.entries) == 8
    for entry in net.entries.values():
        assert net.intersection(entry.junction).approaches[entry.direction] == entry.in_edge
        assert net.upstream(entry.junction, entry.direction) is None
    internal = sum(net.upstream(i, d) is not None for i in net.ids for d in ("north", "south", "east", "west"))
    assert internal == 8


def test_unknown_network():
    assert "grid" in available_networks() and "single" in available_networks()
    with pytest.raises(ConfigurationError):
        load_network("moon_base")


def test_config_with_network_is_json_serialisable():
    import json
    json.dumps(load_config(env={}).with_network("grid").to_dict())
