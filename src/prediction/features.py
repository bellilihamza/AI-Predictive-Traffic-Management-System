"""Feature and target construction from one-minute observations.

The same function builds training rows from the database and the live
feature row inside :class:`src.prediction.inference.TrafficPredictor`, so
training and inference cannot drift apart.

Conventions (per run, intersection and approach; minute index t = the last complete minute):
* features only use minutes <= t;
* ``y_arrivals_{h}`` = arrivals in minutes t+1 .. t+h (demand over the next h minutes);
* ``y_vehicle_count_{h}`` / ``y_queue_{h}`` = mean value during minute t+h.
Lags and targets never cross a run (day) boundary.

On a multi-intersection network (``network`` given) every row also gets a
one-hot of its junction and a simple neighbour feature (spec section 24): for
an internal approach (a link from another junction U) the recent arrivals,
queue and green share of U's in-line approach - the stream that continues
straight on towards this junction. External arms get ``is_internal = 0`` and
zeros.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Sequence

import numpy as np
import pandas as pd

from src.traffic.state import Direction

if TYPE_CHECKING:
    from src.config import NetworkConfig

DIRECTIONS = [d.value for d in Direction]
TARGET_KINDS = ("arrivals", "vehicle_count", "queue")
CALENDAR_COLUMNS = ["dow", "is_weekend", "is_friday", "minute_of_day", "tod_sin", "tod_cos"]
DIRECTION_COLUMNS = [f"dir_{d}" for d in DIRECTIONS]
LAG_COLUMNS = [
    "arr_now", "arr_sum_5", "arr_sum_15", "arr_trend_5",
    "veh_now", "veh_lag_5", "veh_lag_15",
    "queue_now", "queue_mean_5", "queue_lag_5", "queue_lag_15", "max_queue_5",
    "green_share_5", "others_arr_sum_5", "opposite_arr_sum_5",
]
FEATURE_COLUMNS = CALENDAR_COLUMNS + DIRECTION_COLUMNS + LAG_COLUMNS
NEIGHBOUR_COLUMNS = ["is_internal", "upstream_arr_sum_5", "upstream_queue_mean_5", "upstream_green_share_5"]
# Raw per-minute history for sequence models (src/prediction/models/lstm.py); not used by the tabular models.
SEQUENCE_CHANNELS = ("arrivals", "vehicle_count", "queue_length", "green_duration")
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}
KEYS = ["run_id", "intersection_id", "direction"]


def is_network(network: "NetworkConfig | None") -> bool:
    return network is not None and len(network.ids) > 1


def junction_columns(network: "NetworkConfig | None") -> list[str]:
    return [f"junction_{i}" for i in network.ids] if is_network(network) else []


def feature_columns(network: "NetworkConfig | None" = None, neighbours: bool = True) -> list[str]:
    """Model inputs: FEATURE_COLUMNS on one intersection; plus junction one-hot (and neighbour features) on a network."""
    if not is_network(network):
        return list(FEATURE_COLUMNS)
    return FEATURE_COLUMNS + junction_columns(network) + (NEIGHBOUR_COLUMNS if neighbours else [])


def sequence_columns(length: int) -> list[str]:
    """``seq_<channel>_<k>``: the channel's value k minutes before minute t (k = 0 is minute t itself)."""
    return [f"seq_{c}_{k}" for c in SEQUENCE_CHANNELS for k in range(length)]


def target_columns(horizons: Sequence[int]) -> list[str]:
    return [f"y_{kind}_{h}" for kind in TARGET_KINDS for h in horizons]


def calendar_features(timestamps: pd.Series) -> pd.DataFrame:
    ts = pd.to_datetime(timestamps)
    minute_of_day = ts.dt.hour * 60 + ts.dt.minute
    angle = 2 * np.pi * minute_of_day / 1440.0
    return pd.DataFrame({
        "dow": ts.dt.dayofweek,
        "is_weekend": (ts.dt.dayofweek >= 5).astype(int),
        "is_friday": (ts.dt.dayofweek == 4).astype(int),
        "minute_of_day": minute_of_day,
        "tod_sin": np.sin(angle),
        "tod_cos": np.cos(angle),
    }, index=timestamps.index)


def build_features(obs: pd.DataFrame, horizons: Sequence[int] = (5, 15), with_targets: bool = True,
                   history_minutes: int = 15, network: "NetworkConfig | None" = None) -> pd.DataFrame:
    """Features (and optionally targets) for every observation row.

    ``obs`` needs columns run_id, timestamp, direction, arrivals, vehicle_count,
    queue_length, max_queue, green_duration (and intersection_id on a network).
    Rows without enough history get NaN lag features; drop them with
    :func:`complete_rows`.
    """
    required = {"run_id", "timestamp", "direction", "arrivals", "vehicle_count", "queue_length",
                "max_queue", "green_duration"}
    missing = required - set(obs.columns)
    if missing:
        raise ValueError(f"observations are missing columns: {sorted(missing)}")
    if "intersection_id" not in obs.columns:
        if is_network(network):
            raise ValueError("observations of a network need an intersection_id column")
        obs = obs.assign(intersection_id="")

    df = obs.sort_values(KEYS + ["timestamp"]).reset_index(drop=True)
    g = df.groupby(KEYS, sort=False)

    # Detect gaps: lags are only valid when consecutive rows are exactly one minute apart.
    gap = g["timestamp"].diff() != pd.Timedelta(minutes=1)
    df["_segment"] = gap.groupby([df[k] for k in KEYS]).cumsum()
    seg = df.groupby(KEYS + ["_segment"], sort=False)

    def roll_sum(col: str, window: int) -> pd.Series:
        return seg[col].transform(lambda s: s.rolling(window, min_periods=window).sum())

    def lag(col: str, k: int) -> pd.Series:
        return seg[col].shift(k)

    out = pd.DataFrame(index=df.index)
    out[["run_id", "intersection_id", "timestamp", "direction"]] = df[["run_id", "intersection_id", "timestamp",
                                                                     "direction"]]
    out = pd.concat([out, calendar_features(df["timestamp"])], axis=1)
    for d in DIRECTIONS:
        out[f"dir_{d}"] = (df["direction"] == d).astype(int)

    position = seg.cumcount()
    enough = position >= history_minutes
    out["arr_now"] = df["arrivals"]
    out["arr_sum_5"] = roll_sum("arrivals", 5)
    out["arr_sum_15"] = roll_sum("arrivals", 15)
    # Arrivals in the last 5 minutes minus the 5 minutes before: is demand rising?
    out["arr_trend_5"] = out["arr_sum_5"] - out["arr_sum_5"].groupby([df[k] for k in KEYS + ["_segment"]]).shift(5)
    out["veh_now"] = df["vehicle_count"]
    out["veh_lag_5"] = lag("vehicle_count", 5)
    out["veh_lag_15"] = lag("vehicle_count", 15)
    out["queue_now"] = df["queue_length"]
    out["queue_mean_5"] = seg["queue_length"].transform(lambda s: s.rolling(5, min_periods=5).mean())
    out["queue_lag_5"] = lag("queue_length", 5)
    out["queue_lag_15"] = lag("queue_length", 15)
    out["max_queue_5"] = seg["max_queue"].transform(lambda s: s.rolling(5, min_periods=5).max())
    out["green_share_5"] = roll_sum("green_duration", 5) / 300.0

    # Neighbour features: demand on the other approaches of the same intersection at the same minute.
    wide = out.pivot_table(index=["run_id", "intersection_id", "timestamp"], columns="direction", values="arr_sum_5")
    total = wide.sum(axis=1, min_count=len(DIRECTIONS))
    key = pd.MultiIndex.from_frame(out[["run_id", "intersection_id", "timestamp"]])
    out["others_arr_sum_5"] = total.reindex(key).to_numpy() - out["arr_sum_5"].to_numpy()
    opp_values = np.full(len(out), np.nan)
    for d, o in OPPOSITE.items():
        mask = (out["direction"] == d).to_numpy()
        if o in wide.columns:
            opp_values[mask] = wide[o].reindex(key[mask]).to_numpy()
    out["opposite_arr_sum_5"] = opp_values

    if is_network(network):
        _add_network_features(out, network)

    # The last ``history_minutes`` minutes as they are, for sequence models (same rows as every other model).
    seq_cols = sequence_columns(history_minutes)
    out = pd.concat([out, pd.DataFrame({f"seq_{c}_{k}": lag(c, k) for c in SEQUENCE_CHANNELS
                                        for k in range(history_minutes)}, index=df.index)], axis=1)

    out.loc[~enough, LAG_COLUMNS + seq_cols] = np.nan

    if with_targets:
        for h in horizons:
            future_arr = sum(seg["arrivals"].shift(-k) for k in range(1, h + 1))
            out[f"y_arrivals_{h}"] = future_arr
            out[f"y_vehicle_count_{h}"] = seg["vehicle_count"].shift(-h)
            out[f"y_queue_{h}"] = seg["queue_length"].shift(-h)
    return out


def _add_network_features(out: pd.DataFrame, network: "NetworkConfig") -> None:
    """Junction one-hot and the upstream (in-line approach of the feeding junction) features, in place."""
    for col, i in zip(junction_columns(network), network.ids):
        out[col] = (out["intersection_id"] == i).astype(int)
    upstream_of = {(j, d): network.upstream(j, d) for j in network.ids for d in DIRECTIONS}
    upstream = [upstream_of.get((j, d)) for j, d in zip(out["intersection_id"], out["direction"])]
    internal = np.array([u is not None for u in upstream])
    out["is_internal"] = internal.astype(int)
    source = out.set_index(KEYS + ["timestamp"])[["arr_sum_5", "queue_mean_5", "green_share_5"]]
    key = pd.MultiIndex.from_arrays([out["run_id"], [u or "" for u in upstream], out["direction"], out["timestamp"]])
    values = source.reindex(key)
    for col in ("arr_sum_5", "queue_mean_5", "green_share_5"):
        out[f"upstream_{col}"] = np.where(internal, values[col].to_numpy(), 0.0)


def complete_rows(features: pd.DataFrame, columns: Sequence[str]) -> pd.DataFrame:
    """Rows where all given columns are present."""
    return features.dropna(subset=list(columns)).reset_index(drop=True)


def split_by_date(df: pd.DataFrame, train_weeks: int, val_weeks: int, test_weeks: int
                  ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, list[str]]]:
    """Chronological split by calendar date: oldest -> train, then validation, newest -> test.

    Whole days stay together, so no minute of a test day is ever seen in training.
    """
    dates = sorted(pd.to_datetime(df["timestamp"]).dt.date.unique())
    n_train, n_val, n_test = train_weeks * 7, val_weeks * 7, test_weeks * 7
    if len(dates) < n_train + n_val + n_test:
        raise ValueError(f"Need {n_train + n_val + n_test} days of history, found {len(dates)}")
    dates = dates[-(n_train + n_val + n_test):]
    train_d, val_d, test_d = dates[:n_train], dates[n_train:n_train + n_val], dates[n_train + n_val:]
    day = pd.to_datetime(df["timestamp"]).dt.date
    window = {"train": [str(d) for d in train_d], "val": [str(d) for d in val_d], "test": [str(d) for d in test_d]}
    return df[day.isin(train_d)], df[day.isin(val_d)], df[day.isin(test_d)], window
