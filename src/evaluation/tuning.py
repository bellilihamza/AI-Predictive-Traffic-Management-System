"""Selection rule for tuning the predictive controller on the validation week (I4).

Fixed before any variant was simulated (docs/experiments.md section 7.1):

* every configuration is run on the same validation days, with the same seeds, as adaptive control;
* a predictive configuration is **eligible** if its mean worst-direction wait over those days is at
  most ``fairness_margin`` (2 %) above adaptive's: the forecast may not buy average wait with the
  worst-served approach;
* among eligible configurations the one with the lowest mean waiting time is selected; ties go to the
  earlier configuration in ``preference`` (simpler first);
* if none is eligible, nothing is selected and the original controller stays.

Only the validation week may be passed in; the test week and confirmation days are never used to tune.
"""

from __future__ import annotations

import re
from typing import Any, Sequence

import pandas as pd

WAIT = "avg_waiting_time"
FAIRNESS = "worst_direction_avg_wait"
FAIRNESS_MARGIN = 0.02


def variant_of(label: str) -> str:
    """'predictive(w=0.5,h=5)@i2_cap_025' -> 'i2_cap_025'; labels without a variant are the baseline."""
    return label.split("@", 1)[1] if "@" in label else "baseline"


def family_of(label: str) -> str:
    """The improvement a configuration belongs to: baseline, i1, i2 or i3."""
    m = re.match(r"(i\d)", variant_of(label))
    return m.group(1) if m else "baseline"


def weight_of(label: str) -> float | None:
    m = re.search(r"\(w=([0-9.]+)", label)
    return float(m.group(1)) if m else None


def select(runs: pd.DataFrame, reference: str = "adaptive", preference: Sequence[str] | None = None,
           fairness_margin: float = FAIRNESS_MARGIN) -> dict[str, Any]:
    """Rank every predictive configuration in ``runs`` (one row per day and controller) and apply the rule."""
    if reference not in set(runs["controller"]):
        raise ValueError(f"no {reference!r} runs to compare with")
    days = {c: frozenset(g["day"]) for c, g in runs.groupby("controller")}
    if len(set(days.values())) != 1:
        raise ValueError("every configuration must have run on the same days: "
                         + ", ".join(f"{c}: {len(d)}" for c, d in sorted(days.items())))
    if runs.duplicated(["day", "controller"]).any():
        raise ValueError("a (day, controller) pair appears twice")
    means = runs.groupby("controller")[[WAIT, FAIRNESS]].mean()
    ref = means.loc[reference]
    candidates = [c for c in means.index if c != reference and c.startswith("predictive")]
    order = list(preference) if preference else sorted(candidates, key=lambda c: (family_of(c) != "baseline",
                                                                                  weight_of(c) or 0, c))
    rank = {c: order.index(c) if c in order else len(order) for c in candidates}
    rows = []
    for c in candidates:
        wait, fair = means.loc[c, WAIT], means.loc[c, FAIRNESS]
        rows.append({"controller": c, "variant": variant_of(c), "family": family_of(c), "weight": weight_of(c),
                     "avg_waiting_time": wait, "wait_vs_reference_pct": (wait / ref[WAIT] - 1) * 100,
                     "worst_direction_avg_wait": fair, "fairness_vs_reference_pct": (fair / ref[FAIRNESS] - 1) * 100,
                     "eligible": bool(fair <= ref[FAIRNESS] * (1 + fairness_margin))})
    table = sorted(rows, key=lambda r: (not r["eligible"], r["avg_waiting_time"], rank[r["controller"]]))
    eligible = [r for r in table if r["eligible"]]
    return {
        "reference": reference, "days": sorted(next(iter(days.values()))),
        "reference_avg_waiting_time": float(ref[WAIT]), "reference_worst_direction_avg_wait": float(ref[FAIRNESS]),
        "fairness_margin": fairness_margin,
        "selected": eligible[0]["controller"] if eligible else None,
        "table": table,
    }


def to_markdown(result: dict[str, Any], title: str) -> str:
    lines = [f"# {title}", "",
             f"Validation days {result['days'][0]} to {result['days'][-1]} ({len(result['days'])}). Reference "
             f"{result['reference']}: mean wait {result['reference_avg_waiting_time']:.3f} s, worst direction "
             f"{result['reference_worst_direction_avg_wait']:.3f} s. Eligible = worst-direction wait at most "
             f"{result['fairness_margin']:.0%} above the reference. Selected: "
             f"**{result['selected'] or 'none (the original controller stays)'}**.", "",
             "| Configuration | Wait (s) | vs reference | Worst direction (s) | vs reference | Eligible |",
             "|---|---:|---:|---:|---:|---|"]
    for r in result["table"]:
        lines.append(f"| {r['controller']} | {r['avg_waiting_time']:.3f} | {r['wait_vs_reference_pct']:+.1f} % | "
                     f"{r['worst_direction_avg_wait']:.3f} | {r['fairness_vs_reference_pct']:+.1f} % | "
                     f"{'yes' if r['eligible'] else 'no'} |")
    return "\n".join(lines) + "\n"
