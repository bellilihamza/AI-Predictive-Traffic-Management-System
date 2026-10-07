"""Aggregate experiment results into comparison tables."""

from __future__ import annotations

from typing import Iterable

import pandas as pd

# (metric key, column label, decimals, "lower"/"higher" is better)
SUMMARY_METRICS: list[tuple[str, str, int, str]] = [
    ("avg_waiting_time", "Avg wait (s)", 2, "lower"),
    ("avg_queue_length", "Avg queue (veh)", 2, "lower"),
    ("max_queue_length", "Max queue (veh)", 1, "lower"),
    ("avg_travel_time", "Travel time (s)", 2, "lower"),
    ("avg_stops", "Stops/veh", 2, "lower"),
    ("throughput_per_hour", "Throughput (veh/h)", 0, "higher"),
    ("avg_fuel_g", "Fuel/veh (g)", 2, "lower"),
    ("avg_co2_g", "CO2/veh (g)", 2, "lower"),
    ("fairness_jain_wait", "Fairness (Jain)", 3, "higher"),
    ("worst_direction_avg_wait", "Worst dir wait (s)", 2, "lower"),
    ("unfinished_vehicles", "Unfinished", 0, "lower"),
]


def results_frame(records: Iterable[dict]) -> pd.DataFrame:
    """One row per run: experiment metadata + flattened metrics."""
    rows = []
    for r in records:
        row = {k: r[k] for k in ("experiment_id", "controller", "scenario", "seed")}
        row.update(r["metrics"])
        rows.append(row)
    return pd.DataFrame(rows)


def summary_table(df: pd.DataFrame) -> pd.DataFrame:
    """Mean over seeds for each (scenario, controller)."""
    keys = [m for m, *_ in SUMMARY_METRICS if m in df.columns]
    grouped = df.groupby(["scenario", "controller"], sort=False)[keys].mean()
    grouped["runs"] = df.groupby(["scenario", "controller"], sort=False).size()
    return grouped.reset_index()


def to_markdown(summary: pd.DataFrame) -> str:
    """Render the summary as a markdown table per scenario."""
    lines: list[str] = []
    for scenario, part in summary.groupby("scenario", sort=False):
        lines.append(f"### {scenario}\n")
        cols = [(m, label, dec) for m, label, dec, _ in SUMMARY_METRICS if m in part.columns]
        lines.append("| Controller | Runs | " + " | ".join(label for _, label, _ in cols) + " |")
        lines.append("|---|---:|" + "---:|" * len(cols))
        for _, row in part.iterrows():
            cells = []
            for m, _, dec in cols:
                value = row[m]
                cells.append("n/a" if pd.isna(value) else f"{value:.{dec}f}")
            lines.append(f"| {row['controller']} | {int(row['runs'])} | " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines)


def relative_change(summary: pd.DataFrame, baseline: str, candidate: str, metric: str) -> pd.Series:
    """Percent change of ``candidate`` vs ``baseline`` per scenario (negative = lower)."""
    pivot = summary.pivot(index="scenario", columns="controller", values=metric)
    return (pivot[candidate] - pivot[baseline]) / pivot[baseline] * 100.0
