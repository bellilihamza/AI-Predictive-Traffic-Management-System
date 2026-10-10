import pytest

from src.config import DEFAULT_CONFIG_PATH, load_config, load_scenarios
from src.errors import ConfigurationError


def test_default_config_loads():
    cfg = load_config(env={})
    assert cfg.signal.min_green == 10
    assert cfg.signal.max_green == 60
    assert cfg.signal.yellow == 3
    assert cfg.signal.all_red == 1
    assert cfg.intersection.approaches["north"] == "N_in"
    assert cfg.paths.network.is_file()


def test_env_overrides():
    cfg = load_config(env={"MIN_GREEN": "12", "MAX_GREEN": "45", "YELLOW_TIME": "4"})
    assert (cfg.signal.min_green, cfg.signal.max_green, cfg.signal.yellow) == (12, 45, 4)


def test_invalid_env_value():
    with pytest.raises(ConfigurationError):
        load_config(env={"MIN_GREEN": "ten"})


def test_missing_file(tmp_path):
    with pytest.raises(ConfigurationError):
        load_config(tmp_path / "missing.yaml", env={})


def test_unknown_key(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text(DEFAULT_CONFIG_PATH.read_text() + "\n" + "signal:\n  min_green: 10\n  bogus: 1\n")
    with pytest.raises(ConfigurationError):
        load_config(bad, env={})


def test_config_is_json_serialisable():
    import json
    json.dumps(load_config(env={}).to_dict())


def test_scenarios_cover_spec():
    names = set(load_scenarios()["scenarios"])
    assert {"normal", "morning_peak", "evening_peak", "weekend", "abnormal", "asymmetric"} <= names


def test_vision_overrides():
    from src.config import VisionConfig, vision_overrides

    base = VisionConfig()
    assert vision_overrides(base) is base
    assert vision_overrides(base, model=None, frame_stride=None) == base
    changed = vision_overrides(base, model="yolo11s.pt", frame_stride=2)
    assert (changed.model, changed.frame_stride) == ("yolo11s.pt", 2)
    assert changed.confidence == base.confidence and base.model == "yolo11n.pt"   # nothing else, original intact
    for bad in ({"frame_stride": 0}, {"model": " "}, {"device": " "}):
        with pytest.raises(ConfigurationError):
            vision_overrides(base, **bad)
    gpu = vision_overrides(base, device="cuda:0")
    assert (gpu.device, base.device, gpu.model) == ("cuda:0", "cpu", base.model)


def test_nested_box_suppression_setting(tmp_path):
    from src.config import VisionConfig

    assert load_config(env={}).vision.nested_box_suppression == 0.9 == VisionConfig().nested_box_suppression
    text = DEFAULT_CONFIG_PATH.read_text(encoding="utf-8").replace("nested_box_suppression: 0.9", "nested_box_suppression: null")
    off = tmp_path / "off.yaml"
    off.write_text(text, encoding="utf-8")
    assert load_config(off, env={}).vision.nested_box_suppression is None
