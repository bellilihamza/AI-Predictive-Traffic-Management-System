"""Configuration loading.

Values come from ``configs/default.yaml`` (or a file passed explicitly) and can
be overridden by environment variables, so no timing or weight is hard-coded
elsewhere in the project (spec rule 8).
"""

from __future__ import annotations

import os
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any, Mapping

import yaml

from src.errors import ConfigurationError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "default.yaml"
SCENARIOS_CONFIG_PATH = PROJECT_ROOT / "configs" / "scenarios.yaml"
EMERGENCY_SCENARIOS_PATH = PROJECT_ROOT / "configs" / "emergency.yaml"


@dataclass(frozen=True)
class SumoConfig:
    home: str = ""
    backend: str = "auto"  # auto | traci | libsumo
    step_length: float = 1.0
    port: int | None = None
    extra_args: tuple[str, ...] = ()


@dataclass(frozen=True)
class PathsConfig:
    network: Path = PROJECT_ROOT / "sumo/networks/intersection.net.xml"
    scenarios_dir: Path = PROJECT_ROOT / "sumo/scenarios"
    experiments_dir: Path = PROJECT_ROOT / "experiments"


@dataclass(frozen=True)
class IntersectionConfig:
    id: str = "I01"
    tls_id: str = "C"
    approaches: Mapping[str, str] = field(
        default_factory=lambda: {"north": "N_in", "south": "S_in", "east": "E_in", "west": "W_in"}
    )
    vehicle_spacing_m: float = 7.5
    stopped_speed_threshold_ms: float = 0.1


@dataclass(frozen=True)
class EntryConfig:
    """An external entry/exit arm of a network (where demand enters and leaves)."""

    junction: str
    direction: str
    in_edge: str
    out_edge: str


@dataclass(frozen=True)
class NetworkConfig:
    """One or more signalised intersections that share a SUMO network.

    ``single`` is built from the top-level ``intersection`` section; other
    networks come from ``configs/networks/<name>.yaml``.
    """

    name: str
    net_file: Path
    intersections: tuple[IntersectionConfig, ...]
    signal_program: Path
    node_file: str = "intersection.nod.xml"
    edge_file: str = "intersection.edg.xml"
    entries: Mapping[str, EntryConfig] = field(default_factory=dict)
    link_length_m: float = 300.0
    prediction_model: str | None = None   # default forecast model trained on this network

    def __post_init__(self) -> None:
        if not self.intersections:
            raise ConfigurationError(f"Network {self.name} has no intersections")
        ids = [i.id for i in self.intersections]
        if len(set(ids)) != len(ids):
            raise ConfigurationError(f"Duplicate intersection ids in network {self.name}: {ids}")

    @property
    def ids(self) -> list[str]:
        return [i.id for i in self.intersections]

    def intersection(self, intersection_id: str) -> IntersectionConfig:
        for i in self.intersections:
            if i.id == intersection_id:
                return i
        raise KeyError(intersection_id)

    def upstream(self, intersection_id: str, direction: str) -> str | None:
        """Junction that feeds this approach (internal link), or None for an external arm.

        Edge ids are "<from>_<to>", so an approach edge whose origin is another
        intersection of this network is an internal link from that intersection.
        """
        edge = self.intersection(intersection_id).approaches[direction]
        origin = edge.rsplit("_", 1)[0]
        return origin if origin in self.ids and origin != intersection_id else None

    def downstream_direction(self, from_id: str, to_id: str) -> str | None:
        """Approach of ``to_id`` that receives traffic leaving ``from_id`` (None if not neighbours)."""
        for direction in self.intersection(to_id).approaches:
            if self.upstream(to_id, direction) == from_id:
                return direction
        return None


@dataclass(frozen=True)
class SignalConfig:
    min_green: float = 10.0
    max_green: float = 60.0
    yellow: float = 3.0
    all_red: float = 1.0
    initial_phase: str = "NS_GREEN"
    # Longest green while an emergency vehicle is about to use it (decision reason "emergency_hold");
    # every other rule (min green, yellow, all-red, legal transitions) is unchanged.
    priority_max_green: float = 90.0

    def __post_init__(self) -> None:
        if self.min_green <= 0 or self.yellow <= 0 or self.all_red < 0:
            raise ConfigurationError("min_green and yellow must be > 0 and all_red >= 0")
        if self.max_green < self.min_green:
            raise ConfigurationError(
                f"max_green ({self.max_green}) must be >= min_green ({self.min_green})"
            )
        if self.priority_max_green < self.max_green:
            raise ConfigurationError(
                f"priority_max_green ({self.priority_max_green}) must be >= max_green ({self.max_green})"
            )


@dataclass(frozen=True)
class FixedControllerConfig:
    ns_green: float = 30.0
    ew_green: float = 30.0


@dataclass(frozen=True)
class FixedTunedControllerConfig:
    """Webster time-of-day plans computed from expected demand."""

    saturation_flow_per_lane: float = 1800.0
    lanes_per_approach: int = 2
    min_cycle: float = 40.0
    max_cycle: float = 120.0
    max_flow_ratio: float = 0.9
    plan_interval: float = 3600.0  # seconds between time-of-day plans on full-day runs


@dataclass(frozen=True)
class CoordinatedControllerConfig:
    """Green wave on the busiest corridor between junctions (multi-intersection networks)."""

    speed_ms: float = 13.89        # progression speed for offsets (the speed limit)
    extra_offset_s: float = 0.0    # added to the link travel time (e.g. start-up delay)


@dataclass(frozen=True)
class AdaptiveControllerConfig:
    queue_weight: float = 1.0
    wait_weight: float = 0.1
    density_weight: float = 5.0
    hysteresis: float = 1.3
    max_red_wait: float = 90.0


ANTICIPATION_MODES = ("level", "surge")
ANTICIPATION_TARGETS = ("both", "waiting")


@dataclass(frozen=True)
class PredictiveControllerConfig:
    prediction_weight: float = 0.25  # pressure added per predicted arrival/minute of a phase group
    horizon_min: int = 5             # which forecast horizon to use
    use_warmup: bool = True          # also use historical-average forecasts during warm-up
    model: str | None = None         # model id under models/prediction; None = most recent
    # Optional variants (src/control/predictive.py). The defaults are the original controller.
    anticipation: str = "level"      # I1: "level" = predicted rate; "surge" = predicted rate above the observed one
    surge_window_s: float = 300.0    # I1: seconds of observed arrivals the surge is measured against
    apply_to: str = "both"           # I2: "both" phase groups, or only the "waiting" one
    cap_ratio: float | None = None   # I2: anticipation of a group at most cap_ratio x its current pressure
    anticipation_max_wait_s: float | None = None  # I3: no served-group term once a waiting approach's mean wait reaches it

    def __post_init__(self) -> None:
        if self.anticipation not in ANTICIPATION_MODES:
            raise ConfigurationError(f"predictive.anticipation must be one of {ANTICIPATION_MODES}, "
                                     f"got {self.anticipation!r}")
        if self.apply_to not in ANTICIPATION_TARGETS:
            raise ConfigurationError(f"predictive.apply_to must be one of {ANTICIPATION_TARGETS}, got {self.apply_to!r}")
        if not self.surge_window_s > 0:
            raise ConfigurationError(f"predictive.surge_window_s must be > 0, got {self.surge_window_s}")
        if self.cap_ratio is not None and not self.cap_ratio >= 0:
            raise ConfigurationError(f"predictive.cap_ratio must be >= 0 or null, got {self.cap_ratio}")
        if self.anticipation_max_wait_s is not None and not self.anticipation_max_wait_s > 0:
            raise ConfigurationError(f"predictive.anticipation_max_wait_s must be > 0 or null, "
                                     f"got {self.anticipation_max_wait_s}")


@dataclass(frozen=True)
class RLControllerConfig:
    model: str | None = None         # policy id under models/rl for `rl`; None = latest ppo_v*
    model_pred: str | None = None    # policy id for `rl_pred`; None = latest ppo_pred_v*
    model_grid: str | None = None    # shared multi-agent policy for `marl` on a network; None = latest ppo_grid_v*
    decision_interval: float = 5.0   # seconds between agent decisions while green
    query_after_min_green: bool = True  # only ask the agent once a switch is allowed


@dataclass(frozen=True)
class ControllersConfig:
    fixed: FixedControllerConfig = field(default_factory=FixedControllerConfig)
    fixed_tuned: FixedTunedControllerConfig = field(default_factory=FixedTunedControllerConfig)
    fixed_coordinated: CoordinatedControllerConfig = field(default_factory=CoordinatedControllerConfig)
    adaptive: AdaptiveControllerConfig = field(default_factory=AdaptiveControllerConfig)
    predictive: PredictiveControllerConfig = field(default_factory=PredictiveControllerConfig)
    rl: RLControllerConfig = field(default_factory=RLControllerConfig)


@dataclass(frozen=True)
class PredictionConfig:
    horizons: tuple[int, ...] = (5, 15)       # minutes ahead
    history_minutes: int = 15                 # longest lag used by the features
    train_weeks: int = 3                      # chronological split of the history
    val_weeks: int = 1
    test_weeks: int = 1
    mape_min_actual: float = 1.0              # MAPE only where |actual| >= this
    random_state: int = 42
    models_dir: Path = PROJECT_ROOT / "models/prediction"
    random_forest: Mapping[str, Any] = field(default_factory=lambda: {"n_estimators": 100, "max_depth": 14,
                                                                       "min_samples_leaf": 5})
    ridge_alpha: float = 1.0


@dataclass(frozen=True)
class RLConfig:
    """Reward weights, episode set-up and PPO hyper-parameters (src/control/rl)."""

    models_dir: Path = PROJECT_ROOT / "models/rl"
    reward: Mapping[str, float] = field(default_factory=lambda: {
        "queue": 1.0, "wait": 0.5, "throughput": 0.2, "starvation": 1.0, "switch": 0.05})
    episode_seconds: int = 3600
    warmup_seconds: int = 300
    total_timesteps: int = 300_000
    n_envs: int = 4
    eval_every: int = 50_000
    eval_days: tuple[str, ...] = ("2026-03-23", "2026-03-27")
    seed: int = 0
    ppo: Mapping[str, Any] = field(default_factory=lambda: {
        "learning_rate": 3e-4, "n_steps": 512, "batch_size": 256, "n_epochs": 10, "gamma": 0.98,
        "gae_lambda": 0.95, "ent_coef": 0.01, "clip_range": 0.2, "net_arch": [64, 64]})


@dataclass(frozen=True)
class EmergencyConfig:
    """Emergency vehicle priority and green corridors (src/emergency, docs/emergency.md)."""

    enabled: bool = True
    # Priority level per emergency vehicle type; adding a type here (and a SUMO vType) is enough.
    priority: Mapping[str, float] = field(default_factory=lambda: {"ambulance": 100.0, "fire_truck": 100.0,
                                                                   "police": 80.0})
    # SUMO vType id prefix -> emergency type (vType "ambulance" or "ambulance_fast" -> ambulance).
    vtype_prefixes: Mapping[str, str] = field(default_factory=lambda: {"ambulance": "ambulance",
                                                                       "fire_truck": "fire_truck",
                                                                       "police": "police"})
    prepare_horizon_s: float = 60.0      # junctions whose ETA is below this are prepared (shown as PREPARING)
    switch_lead_s: float = 15.0          # request the switch this long before arrival (change interval + queue clearance)
    eta_scale_s: float = 30.0            # score = priority / (1 + ETA / eta_scale)
    min_planning_speed_ms: float = 5.0   # ETA uses max(current speed, this) so a stopped vehicle still gets an ETA
    stop_speed_ms: float = 0.5           # slower than this near a junction counts as a stop
    stop_distance_m: float = 100.0       # ... when closer than this to the next junction
    lost_after_s: float = 5.0            # an unfinished vehicle unseen this long -> corridor CANCELLED
    recovery_compensation: bool = True   # after release, serve the approaches held red once if they waited long
    recovery_wait_threshold_s: float = 30.0

    def __post_init__(self) -> None:
        if not self.priority:
            raise ConfigurationError("emergency.priority needs at least one vehicle type")
        unknown = set(self.vtype_prefixes.values()) - set(self.priority)
        if unknown:
            raise ConfigurationError(f"emergency.vtype_prefixes map to types without a priority: {sorted(unknown)}")
        if self.prepare_horizon_s < self.switch_lead_s:
            raise ConfigurationError("emergency.prepare_horizon_s must be >= switch_lead_s")


@dataclass(frozen=True)
class VisionConfig:
    """Video perception settings (src/vision; optional extras in requirements-vision.txt)."""

    model: str = "yolo11n.pt"               # ultralytics weights name or path
    models_dir: Path = PROJECT_ROOT / "models" / "vision"
    classes: tuple[str, ...] = ("car", "motorcycle", "bus", "truck")
    confidence: float = 0.3
    image_size: int = 640
    device: str = "cpu"
    tracker: str = "bytetrack.yaml"         # ultralytics tracker config
    frame_stride: int = 1                   # process every n-th frame
    nested_box_suppression: float | None = 0.9   # drop a tracked box lying this much inside another; None = off
    stopped_speed_kmh: float = 5.0          # below this a tracked vehicle counts as stopped
    speed_window_s: float = 1.0             # displacement window for speed estimates
    lost_track_s: float = 1.0               # a track unseen this long is dropped
    cameras_dir: Path = PROJECT_ROOT / "configs" / "cameras"


def vision_overrides(vision: VisionConfig, *, model: str | None = None,
                     frame_stride: int | None = None, device: str | None = None) -> VisionConfig:
    """``vision`` with a different model, frame stride and/or device (e.g. from a CLI option); None keeps the value.

    ``device`` is passed to ultralytics as is: "cpu", "cuda", "0", "cuda:0", "mps", ...
    """
    if model is not None and not model.strip():
        raise ConfigurationError("vision model must not be empty")
    if frame_stride is not None and frame_stride < 1:
        raise ConfigurationError(f"frame_stride must be >= 1, got {frame_stride}")
    if device is not None and not device.strip():
        raise ConfigurationError("vision device must not be empty")
    changes = {k: v for k, v in (("model", model), ("frame_stride", frame_stride), ("device", device))
               if v is not None}
    return replace(vision, **changes) if changes else vision


@dataclass(frozen=True)
class DashboardConfig:
    """Live dashboard / API settings (backend/app)."""

    alerts: Mapping[str, float] = field(default_factory=lambda: {"medium": 12.0, "high": 18.0})
    max_messages_per_second: float = 10.0   # WebSocket snapshot rate limit
    history_seconds: int = 900              # recent snapshots kept for charts
    cors_origins: tuple[str, ...] = ("http://localhost:3000", "http://127.0.0.1:3000")
    api_token_env: str = "TRAFFIC_API_TOKEN"   # env var holding the API token (never put the token in a file here)
    protect_reads: bool = False             # also require the token (or a local client) to read data


@dataclass(frozen=True)
class AppConfig:
    sumo: SumoConfig = field(default_factory=SumoConfig)
    paths: PathsConfig = field(default_factory=PathsConfig)
    intersection: IntersectionConfig = field(default_factory=IntersectionConfig)
    signal: SignalConfig = field(default_factory=SignalConfig)
    controllers: ControllersConfig = field(default_factory=ControllersConfig)
    prediction: PredictionConfig = field(default_factory=PredictionConfig)
    rl: RLConfig = field(default_factory=RLConfig)
    dashboard: DashboardConfig = field(default_factory=DashboardConfig)
    vision: VisionConfig = field(default_factory=VisionConfig)
    emergency: EmergencyConfig = field(default_factory=EmergencyConfig)
    log_level: str = "INFO"
    network: NetworkConfig | None = None

    @property
    def net(self) -> NetworkConfig:
        """The active network (the single intersection unless :meth:`with_network` was used)."""
        if self.network is not None:
            return self.network
        return NetworkConfig("single", self.paths.network, (self.intersection,),
                             PROJECT_ROOT / "sumo/traffic_lights/signal_program.add.xml")

    @property
    def intersections(self) -> tuple[IntersectionConfig, ...]:
        return self.net.intersections

    def with_network(self, name: str | None) -> "AppConfig":
        """Copy of this config running on another network ("single" or a configs/networks/<name>.yaml)."""
        if name in (None, "", "single"):
            return self
        network = load_network(name, self.intersection)
        return replace(self, network=network, intersection=network.intersections[0],
                       paths=replace(self.paths, network=network.net_file))

    def to_dict(self) -> dict[str, Any]:
        """JSON-serialisable view, used to record experiment parameters."""
        return _jsonable(asdict(self))


# Environment variable -> (section, key, type)
ENV_OVERRIDES: dict[str, tuple[str, str, type]] = {
    "SUMO_HOME": ("sumo", "home", str),
    "SUMO_STEP_LENGTH": ("sumo", "step_length", float),
    "SUMO_BACKEND": ("sumo", "backend", str),
    "MIN_GREEN": ("signal", "min_green", float),
    "MAX_GREEN": ("signal", "max_green", float),
    "YELLOW_TIME": ("signal", "yellow", float),
    "ALL_RED_TIME": ("signal", "all_red", float),
    "LOG_LEVEL": ("logging", "level", str),
}


def load_config(path: str | Path | None = None, env: Mapping[str, str] | None = None) -> AppConfig:
    """Load configuration from YAML and apply environment overrides."""
    env = os.environ if env is None else env
    config_path = Path(path) if path else DEFAULT_CONFIG_PATH
    if not config_path.is_file():
        raise ConfigurationError(f"Configuration file not found: {config_path}")
    try:
        raw: dict[str, Any] = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise ConfigurationError(f"Invalid YAML in {config_path}: {exc}") from exc

    for var, (section, key, cast) in ENV_OVERRIDES.items():
        value = env.get(var)
        if value not in (None, ""):
            try:
                raw.setdefault(section, {})[key] = cast(value)
            except ValueError as exc:
                raise ConfigurationError(f"Invalid value for {var}: {value!r}") from exc

    try:
        sumo_raw = raw.get("sumo", {}) or {}
        controllers_raw = raw.get("controllers", {}) or {}
        return AppConfig(
            sumo=SumoConfig(
                home=sumo_raw.get("home") or "",
                backend=sumo_raw.get("backend", "auto"),
                step_length=float(sumo_raw.get("step_length", 1.0)),
                port=sumo_raw.get("port"),
                extra_args=tuple(sumo_raw.get("extra_args") or ()),
            ),
            paths=PathsConfig(
                **{k: _resolve(v) for k, v in (raw.get("paths") or {}).items()}
            ),
            intersection=IntersectionConfig(**(raw.get("intersection") or {})),
            signal=SignalConfig(**(raw.get("signal") or {})),
            controllers=ControllersConfig(
                fixed=FixedControllerConfig(**(controllers_raw.get("fixed") or {})),
                fixed_tuned=FixedTunedControllerConfig(**(controllers_raw.get("fixed_tuned") or {})),
                fixed_coordinated=CoordinatedControllerConfig(**(controllers_raw.get("fixed_coordinated") or {})),
                adaptive=AdaptiveControllerConfig(**(controllers_raw.get("adaptive") or {})),
                predictive=PredictiveControllerConfig(**(controllers_raw.get("predictive") or {})),
                rl=RLControllerConfig(**(controllers_raw.get("rl") or {})),
            ),
            prediction=_prediction_config(raw.get("prediction") or {}),
            rl=_rl_config(raw.get("rl") or {}),
            dashboard=_dashboard_config(raw.get("dashboard") or {}),
            vision=_vision_config(raw.get("vision") or {}),
            emergency=_emergency_config(raw.get("emergency") or {}),
            log_level=(raw.get("logging") or {}).get("level", "INFO"),
        )
    except TypeError as exc:
        raise ConfigurationError(f"Unknown or missing configuration key in {config_path}: {exc}") from exc


def _prediction_config(raw: dict[str, Any]) -> PredictionConfig:
    raw = dict(raw)
    if "horizons" in raw:
        raw["horizons"] = tuple(int(h) for h in raw["horizons"])
    if "models_dir" in raw:
        raw["models_dir"] = _resolve(raw["models_dir"])
    return PredictionConfig(**raw)


def _rl_config(raw: dict[str, Any]) -> RLConfig:
    raw = dict(raw)
    if "models_dir" in raw:
        raw["models_dir"] = _resolve(raw["models_dir"])
    if "eval_days" in raw:
        raw["eval_days"] = tuple(str(d) for d in raw["eval_days"])
    return RLConfig(**raw)


def _emergency_config(raw: dict[str, Any]) -> EmergencyConfig:
    raw = dict(raw)
    if "priority" in raw:
        raw["priority"] = {str(k): float(v) for k, v in raw["priority"].items()}
    if "vtype_prefixes" in raw:
        raw["vtype_prefixes"] = {str(k): str(v) for k, v in raw["vtype_prefixes"].items()}
    return EmergencyConfig(**raw)


def _vision_config(raw: dict[str, Any]) -> VisionConfig:
    raw = dict(raw)
    for key in ("models_dir", "cameras_dir"):
        if key in raw:
            raw[key] = _resolve(raw[key])
    if "classes" in raw:
        raw["classes"] = tuple(raw["classes"])
    return VisionConfig(**raw)


def _dashboard_config(raw: dict[str, Any]) -> DashboardConfig:
    raw = dict(raw)
    if "cors_origins" in raw:
        raw["cors_origins"] = tuple(raw["cors_origins"])
    return DashboardConfig(**raw)


NETWORKS_DIR = PROJECT_ROOT / "configs" / "networks"


def available_networks() -> list[str]:
    return ["single"] + sorted(p.stem for p in NETWORKS_DIR.glob("*.yaml"))


def load_network(name: str, template: IntersectionConfig | None = None) -> NetworkConfig:
    """Network definition from configs/networks/<name>.yaml.

    Per-intersection settings not given in the file (vehicle spacing, stopped
    speed threshold) are taken from ``template`` (the main config's intersection).
    """
    path = NETWORKS_DIR / f"{name}.yaml"
    if not path.is_file():
        raise ConfigurationError(f"Unknown network {name!r}; available: {available_networks()}")
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    template = template or IntersectionConfig()
    try:
        intersections = tuple(
            IntersectionConfig(**{"vehicle_spacing_m": template.vehicle_spacing_m,
                                  "stopped_speed_threshold_ms": template.stopped_speed_threshold_ms, **i})
            for i in raw["intersections"])
        return NetworkConfig(
            name=raw.get("name", name),
            net_file=_resolve(raw["net_file"]),
            intersections=intersections,
            signal_program=_resolve(raw["signal_program"]),
            node_file=raw.get("node_file", f"{name}.nod.xml"),
            edge_file=raw.get("edge_file", f"{name}.edg.xml"),
            entries={k: EntryConfig(**v) for k, v in (raw.get("entries") or {}).items()},
            link_length_m=float(raw.get("link_length_m", 300.0)),
            prediction_model=raw.get("prediction_model"),
        )
    except (KeyError, TypeError) as exc:
        raise ConfigurationError(f"Invalid network file {path}: {exc}") from exc


def load_emergency_scenarios(path: str | Path | None = None) -> dict[str, Any]:
    """Emergency scenarios (configs/emergency.yaml): base demand scenario + emergency vehicles."""
    p = Path(path) if path else EMERGENCY_SCENARIOS_PATH
    if not p.is_file():
        raise ConfigurationError(f"Emergency scenario file not found: {p}")
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    defaults = data.get("defaults", {})
    out = {}
    for name, spec in (data.get("scenarios") or {}).items():
        if not spec.get("base") or not spec.get("vehicles"):
            raise ConfigurationError(f"Emergency scenario {name} needs 'base' and 'vehicles'")
        for v in spec["vehicles"]:
            missing = {"id", "type", "depart", "edges"} - set(v)
            if missing:
                raise ConfigurationError(f"Emergency scenario {name}: vehicle without {sorted(missing)}")
        out[name] = {"network": "single", "duration": defaults.get("duration"), **spec}
    return out


def load_scenarios(path: str | Path | None = None) -> dict[str, Any]:
    """Load the scenario demand definitions."""
    scenario_path = Path(path) if path else SCENARIOS_CONFIG_PATH
    if not scenario_path.is_file():
        raise ConfigurationError(f"Scenario file not found: {scenario_path}")
    data = yaml.safe_load(scenario_path.read_text(encoding="utf-8")) or {}
    if "scenarios" not in data:
        raise ConfigurationError(f"{scenario_path} has no 'scenarios' section")
    return data


def _resolve(value: str | Path) -> Path:
    p = Path(value)
    return p if p.is_absolute() else PROJECT_ROOT / p


def _jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, Path):
        try:
            return value.relative_to(PROJECT_ROOT).as_posix()
        except ValueError:
            return str(value)
    return value
