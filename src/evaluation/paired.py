"""Paired comparisons of two controllers on identical days or seeds (docs/evidence.md).

Every comparison pairs runs that share their pairing unit (a test day, or a scenario seed), so
both controllers faced the same demand. For one metric, with d = candidate − baseline per unit:

* the mean difference and its share of the baseline mean (``mean(d) / mean(baseline)``, the
  relative change every ``summary.md`` reports);
* the paired t-interval of the mean difference: the **decision interval**;
* a bootstrap interval that resamples whole pairing units (percentile method), as a check;
* the Wilcoxon signed-rank test and the sign test (zero differences dropped);
* the effect size d_z = mean(d) / sd(d);
* a verdict against the smallest effect of practical interest, ``margin`` × |baseline mean|
  (±2 % by default, fixed before this analysis).

Verdicts, for a metric where lower is better (mirrored when higher is better), with the decision
interval [lo, hi] of d and the margin m:

* ``superior``: hi < 0. Statistically lower than the baseline. Then
  * ``superior_practical`` if, in addition, mean(d) ≤ −m (practically significant);
  * ``superior_within_margin`` if lo > −m (lower, but by less than the margin: practically
    equivalent);
  * otherwise plain ``superior`` (statistically lower, practical size not established);
* ``inferior`` and its two variants: the same with lo > 0;
* ``equivalent``: the interval contains 0 and lies inside (−m, +m);
* ``inconclusive``: the interval contains 0 and reaches beyond the margin;
* ``identical``: every difference is exactly 0;
* ``insufficient``: fewer than two pairs.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
import yaml
from scipy import stats

# Metrics where a larger value is the better one (everything else: lower is better).
HIGHER_IS_BETTER = frozenset({"throughput_per_hour", "fairness_jain_wait", "ev_corridor_success_rate",
                              "completed_trips"})
EXACT_WILCOXON_MAX_N = 25   # exact signed-rank distribution up to this many non-zero differences
BOOTSTRAP_MIN_N = 10        # below this, too few distinct resamples: the bootstrap is indicative only

VERDICT_TEXT = {
    "superior_practical": "superior, practically significant",
    "superior_within_margin": "superior, but within the margin (practically equivalent)",
    "superior": "superior, practical size not established",
    "equivalent": "equivalent within the margin",
    "inconclusive": "inconclusive",
    "inferior": "inferior, practical size not established",
    "inferior_within_margin": "inferior, but within the margin (practically equivalent)",
    "inferior_practical": "inferior, practically significant",
    "identical": "identical",
    "insufficient": "insufficient data",
}


@dataclass(frozen=True)
class Settings:
    confidence: float = 0.95
    margin: float = 0.02        # smallest effect of practical interest, share of the baseline mean
    resamples: int = 10_000
    seed: int = 20261016


@dataclass(frozen=True)
class PairedResult:
    metric: str
    n: int
    baseline_mean: float
    candidate_mean: float
    mean_diff: float                   # candidate − baseline, in the metric's unit
    sd_diff: float
    ci: tuple[float, float]            # paired t-interval of mean_diff (decision interval)
    bootstrap_ci: tuple[float, float]  # percentile bootstrap over pairing units
    wilcoxon_p: float | None
    wilcoxon_method: str | None
    sign_p: float | None
    dz: float | None
    candidate_lower: int
    candidate_higher: int
    ties: int
    margin_abs: float                  # NaN when the baseline mean is 0
    lower_is_better: bool
    verdict: str
    bootstrap_verdict: str

    @property
    def relative_pct(self) -> float:
        return pct(self.mean_diff, self.baseline_mean)

    @property
    def relative_ci(self) -> tuple[float, float]:
        return pct(self.ci[0], self.baseline_mean), pct(self.ci[1], self.baseline_mean)

    @property
    def relative_bootstrap_ci(self) -> tuple[float, float]:
        return pct(self.bootstrap_ci[0], self.baseline_mean), pct(self.bootstrap_ci[1], self.baseline_mean)

    @property
    def ci_beyond_margin(self) -> bool:
        """The whole decision interval lies beyond the margin (a stronger practical claim)."""
        lo, hi = self.ci
        if math.isnan(self.margin_abs):
            return False
        return hi < -self.margin_abs or lo > self.margin_abs


def pct(value: float, base: float) -> float:
    return value / base * 100 if base else float("nan")


def t_interval(d: np.ndarray, confidence: float) -> tuple[float, float]:
    """Paired t-interval of the mean difference (NaN below two pairs)."""
    n = d.size
    if n < 2:
        return float("nan"), float("nan")
    m = float(d.mean())
    half = float(stats.t.ppf(0.5 + confidence / 2, n - 1)) * float(d.std(ddof=1)) / math.sqrt(n)
    return m - half, m + half


def bootstrap_interval(d: np.ndarray, confidence: float, resamples: int, seed: int) -> tuple[float, float]:
    """Percentile interval of the mean difference, resampling whole pairing units with replacement."""
    n = d.size
    if n < 2:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = d[rng.integers(0, n, size=(resamples, n))].mean(axis=1)
    alpha = (1 - confidence) / 2
    lo, hi = np.quantile(means, [alpha, 1 - alpha])
    return float(lo), float(hi)


def sign_test(d: np.ndarray) -> float | None:
    """Two-sided exact sign test; zero differences are dropped (None if none are left)."""
    nonzero = d[d != 0]
    if nonzero.size == 0:
        return None
    return float(stats.binomtest(int((nonzero < 0).sum()), int(nonzero.size), 0.5).pvalue)


def wilcoxon_test(d: np.ndarray) -> tuple[float | None, str | None]:
    """Two-sided Wilcoxon signed-rank test on the non-zero differences: exact when there are at most
    ``EXACT_WILCOXON_MAX_N`` of them and no tied magnitudes, else the normal approximation."""
    nonzero = d[d != 0]
    if nonzero.size == 0:
        return None, None
    exact = nonzero.size <= EXACT_WILCOXON_MAX_N and np.unique(np.abs(nonzero)).size == nonzero.size
    method = "exact" if exact else "asymptotic"
    return float(stats.wilcoxon(nonzero, method=method).pvalue), method


def effect_size_dz(d: np.ndarray) -> float | None:
    if d.size < 2:
        return None
    sd = float(d.std(ddof=1))
    return float(d.mean()) / sd if sd > 0 else None


def classify(mean_diff: float, interval: tuple[float, float], margin_abs: float, lower_is_better: bool) -> str:
    """Verdict code for ``mean_diff`` (candidate − baseline) and its interval; see the module doc."""
    lo, hi = interval
    if math.isnan(lo) or math.isnan(hi):
        return "insufficient"
    if not lower_is_better:     # orient so that a negative difference means "candidate better"
        mean_diff, lo, hi = -mean_diff, -hi, -lo
    m = margin_abs
    if hi < 0:
        if math.isnan(m):
            return "superior"
        if mean_diff <= -m:
            return "superior_practical"
        return "superior_within_margin" if lo > -m else "superior"
    if lo > 0:
        if math.isnan(m):
            return "inferior"
        if mean_diff >= m:
            return "inferior_practical"
        return "inferior_within_margin" if hi < m else "inferior"
    if not math.isnan(m) and -m < lo and hi < m:
        return "equivalent"
    return "inconclusive"


def compare(baseline: Sequence[float], candidate: Sequence[float], *, metric: str = "value",
            lower_is_better: bool = True, settings: Settings = Settings()) -> PairedResult:
    """Paired comparison of ``candidate`` against ``baseline`` (same order of pairing units)."""
    b = np.asarray(baseline, dtype=float)
    c = np.asarray(candidate, dtype=float)
    if b.ndim != 1 or b.shape != c.shape:
        raise ValueError("baseline and candidate must be 1-D and of equal length")
    if b.size == 0:
        raise ValueError(f"{metric}: no paired observations")
    if np.isnan(b).any() or np.isnan(c).any():
        raise ValueError(f"{metric}: missing values; drop incomplete pairs first")
    d = c - b
    base_mean = float(b.mean())
    margin_abs = settings.margin * abs(base_mean) if base_mean else float("nan")
    ci = t_interval(d, settings.confidence)
    boot = bootstrap_interval(d, settings.confidence, settings.resamples, settings.seed)
    mean_diff = float(d.mean())
    if np.all(d == 0):
        verdict = boot_verdict = "identical"
    else:
        verdict = classify(mean_diff, ci, margin_abs, lower_is_better)
        boot_verdict = classify(mean_diff, boot, margin_abs, lower_is_better)
    w_p, w_method = wilcoxon_test(d)
    return PairedResult(
        metric=metric, n=int(d.size), baseline_mean=base_mean, candidate_mean=float(c.mean()),
        mean_diff=mean_diff, sd_diff=float(d.std(ddof=1)) if d.size > 1 else float("nan"), ci=ci,
        bootstrap_ci=boot, wilcoxon_p=w_p, wilcoxon_method=w_method, sign_p=sign_test(d),
        dz=effect_size_dz(d), candidate_lower=int((d < 0).sum()), candidate_higher=int((d > 0).sum()),
        ties=int((d == 0).sum()), margin_abs=margin_abs, lower_is_better=lower_is_better, verdict=verdict,
        bootstrap_verdict=boot_verdict)


# --- runs.csv files -------------------------------------------------------------------------------

@dataclass(frozen=True)
class Pairs:
    keys: list[tuple[str, ...]]
    baseline: np.ndarray
    candidate: np.ndarray
    seeds_match: bool | None        # None when the seed is a pairing key or a file has no seed column
    baseline_only: list[tuple[str, ...]] = field(default_factory=list)
    candidate_only: list[tuple[str, ...]] = field(default_factory=list)
    incomplete: list[tuple[str, ...]] = field(default_factory=list)   # a value is missing on one side


def load_runs(path: Path) -> pd.DataFrame:
    """A runs.csv file as text (filters compare strings; metrics are converted when paired)."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def select(runs: pd.DataFrame, where: Mapping[str, Any]) -> pd.DataFrame:
    mask = pd.Series(True, index=runs.index)
    for column, value in where.items():
        if column not in runs.columns:
            raise KeyError(f"column {column!r} is not in the runs file")
        mask &= runs[column] == str(value)
    return runs[mask]


def _keyed(rows: pd.DataFrame, keys: list[str], side: str) -> pd.DataFrame:
    if rows.empty:
        raise ValueError(f"no {side} rows")
    missing = [k for k in keys if k not in rows.columns]
    if missing:
        raise KeyError(f"{side}: pairing column(s) {missing} not in the runs file")
    duplicated = rows[rows.duplicated(subset=keys, keep=False)]
    if not duplicated.empty:
        raise ValueError(f"{side}: several rows per pairing unit {keys}: "
                         f"{sorted(set(map(tuple, duplicated[keys].values.tolist())))}")
    return rows.set_index(keys, drop=False)


def pair_runs(baseline_rows: pd.DataFrame, candidate_rows: pd.DataFrame, keys: list[str], metric: str) -> Pairs:
    """Pair two sets of runs on ``keys``; units missing on one side, or with an empty value, are reported."""
    b = _keyed(baseline_rows, keys, "baseline")
    c = _keyed(candidate_rows, keys, "candidate")
    for side, rows in (("baseline", b), ("candidate", c)):
        if metric not in rows.columns:
            raise KeyError(f"{side}: metric {metric!r} not in the runs file")

    def as_key(index_value: Any) -> tuple[str, ...]:
        return index_value if isinstance(index_value, tuple) else (index_value,)

    b_keys = {as_key(k) for k in b.index}
    c_keys = {as_key(k) for k in c.index}
    common = sorted(b_keys & c_keys)
    lookup = (lambda k: k) if len(keys) > 1 else (lambda k: k[0])
    kept, bv, cv, incomplete = [], [], [], []
    for k in common:
        x = pd.to_numeric(b.loc[lookup(k), metric], errors="coerce")
        y = pd.to_numeric(c.loc[lookup(k), metric], errors="coerce")
        if pd.isna(x) or pd.isna(y):
            incomplete.append(k)
            continue
        kept.append(k)
        bv.append(float(x))
        cv.append(float(y))
    seeds_match = None
    if "seed" not in keys and "seed" in b.columns and "seed" in c.columns and kept:
        seeds_match = all(b.loc[lookup(k), "seed"] == c.loc[lookup(k), "seed"] for k in kept)
    return Pairs(kept, np.array(bv), np.array(cv), seeds_match, sorted(b_keys - c_keys), sorted(c_keys - b_keys),
                 incomplete)


# --- comparison specs and the reproduction check --------------------------------------------------

DOCUMENTED_FIELDS = ("baseline", "candidate", "difference", "relative_pct", "sd", "lower")


@dataclass(frozen=True)
class Mismatch:
    field: str
    documented: str
    computed: str


@dataclass(frozen=True)
class Outcome:
    comparison_id: str
    title: str
    group: str | None
    doc: str | None
    notes: str | None
    baseline_label: str
    candidate_label: str
    pair_by: list[str]
    result: PairedResult | None
    pairs: Pairs | None
    checked: int
    mismatches: list[Mismatch]
    skipped: str | None = None       # why no result (e.g. the metric is empty for this group)


def decimals(text: str) -> int:
    return len(text.split(".", 1)[1]) if "." in text else 0


def check_documented(result: PairedResult, documented: Mapping[str, Any]) -> tuple[int, list[Mismatch]]:
    """Compare a result with the values the docs report. Documented values are strings, so their
    number of decimals sets the tolerance (half a unit of the last digit)."""
    computed = {"baseline": result.baseline_mean, "candidate": result.candidate_mean,
                "difference": result.mean_diff, "relative_pct": result.relative_pct, "sd": result.sd_diff}
    mismatches = []
    for name, value in documented.items():
        if name not in DOCUMENTED_FIELDS:
            raise ValueError(f"unknown documented field {name!r} (known: {DOCUMENTED_FIELDS})")
        if not isinstance(value, str):
            raise ValueError(f"documented {name} must be a quoted string, so its precision is kept: {value!r}")
        if name == "lower":
            got = f"{result.candidate_lower}/{result.n}"
            if got != value:
                mismatches.append(Mismatch(name, value, got))
            continue
        tolerance = 0.5 * 10 ** -decimals(value) + 1e-9
        if not abs(computed[name] - float(value)) <= tolerance:
            mismatches.append(Mismatch(name, value, f"{computed[name]:.{decimals(value) + 2}f}"))
    return len(documented), mismatches


def load_spec(path: Path) -> dict[str, Any]:
    spec = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(spec, dict) or not isinstance(spec.get("comparisons"), list):
        raise ValueError(f"{path}: expected a mapping with a 'comparisons' list")
    ids = [c.get("id") for c in spec["comparisons"]]
    if None in ids or len(ids) != len(set(ids)):
        raise ValueError(f"{path}: every comparison needs a unique id")
    return spec


def _label(side: Mapping[str, Any]) -> str:
    return ", ".join(f"{k}={v}" for k, v in side.items() if k != "runs")


def _metrics(comparison: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    metrics = comparison["metrics"]
    if isinstance(metrics, list):
        return {m: {} for m in metrics}
    return {m: (doc or {}) for m, doc in metrics.items()}


def run_comparison(comparison: Mapping[str, Any], root: Path, settings: Settings) -> list[Outcome]:
    """One spec entry: ``runs`` (a runs.csv), ``pair_by`` columns, ``baseline`` / ``candidate``
    filters (each may name its own ``runs`` file), ``metrics`` (a list, or metric -> documented
    values) and optionally ``expand`` (one comparison per value of that column, ``groups`` to
    choose them, ``documented`` per group)."""
    runs_path = root / comparison["runs"]
    runs = load_runs(runs_path)
    sides = {}
    for side in ("baseline", "candidate"):
        cfg = dict(comparison[side])
        sides[side] = (load_runs(root / cfg["runs"]) if "runs" in cfg else runs,
                       {k: v for k, v in cfg.items() if k != "runs"}, cfg)
    keys = list(comparison["pair_by"])
    expand = comparison.get("expand")
    groups: list[str | None] = [None]
    if expand:
        groups = [str(g) for g in comparison.get("groups") or sorted(runs[expand].unique())]
    documented_by = comparison.get("documented", {}) or {}
    if documented_by and not expand:
        raise ValueError(f"{comparison['id']}: 'documented' per group needs 'expand'")
    unknown_groups = set(map(str, documented_by)) - set(groups)
    unknown_metrics = {m for docs in documented_by.values() for m in (docs or {})} - set(_metrics(comparison))
    if unknown_groups or unknown_metrics:    # a typo would silently skip the reproduction check
        raise ValueError(f"{comparison['id']}: documented values for unknown groups {sorted(unknown_groups)} "
                         f"or metrics {sorted(unknown_metrics)}")
    higher = set(comparison.get("higher_is_better", [])) | HIGHER_IS_BETTER
    lower = set(comparison.get("lower_is_better", []))
    outcomes = []
    for group in groups:
        # The group filter applies to a side unless that side fixes the column itself (e.g. every
        # controller of a run against a fixed baseline controller).
        where_group = {expand: group} if expand else {}
        b_rows = select(sides["baseline"][0], {**where_group, **sides["baseline"][1]})
        c_rows = select(sides["candidate"][0], {**where_group, **sides["candidate"][1]})
        for metric, documented in _metrics(comparison).items():
            if expand:
                documented = (documented_by.get(group) or {}).get(metric, {})
            common = dict(comparison_id=comparison["id"], title=comparison.get("title", comparison["id"]),
                          group=group, doc=comparison.get("doc"), notes=comparison.get("notes"),
                          baseline_label=_label(sides["baseline"][2]) or f"{expand} per group",
                          candidate_label=_label(sides["candidate"][2]) or f"{expand} per group", pair_by=keys)
            pairs = pair_runs(b_rows, c_rows, keys, metric)
            if pairs.seeds_match is False and not comparison.get("allow_seed_mismatch"):
                raise ValueError(f"{comparison['id']}: paired runs have different seeds")
            if not pairs.keys:
                outcomes.append(Outcome(**common, result=None, pairs=pairs, checked=0, mismatches=[],
                                        skipped="no unit has a value on both sides"))
                continue
            result = compare(pairs.baseline, pairs.candidate, metric=metric,
                             lower_is_better=metric in lower or metric not in higher, settings=settings)
            checked, mismatches = check_documented(result, documented)
            outcomes.append(Outcome(**common, result=result, pairs=pairs, checked=checked, mismatches=mismatches))
    return outcomes


def run_spec(spec: Mapping[str, Any], root: Path, only: Sequence[str] | None = None) -> tuple[Settings, list[Outcome]]:
    settings = Settings(**(spec.get("settings") or {}))
    comparisons = spec["comparisons"]
    if only:
        unknown = set(only) - {c["id"] for c in comparisons}
        if unknown:
            raise ValueError(f"unknown comparison id(s): {sorted(unknown)}")
        comparisons = [c for c in comparisons if c["id"] in only]
    outcomes = []
    for comparison in comparisons:
        outcomes.extend(run_comparison(comparison, root, settings))
    return settings, outcomes


# --- output ---------------------------------------------------------------------------------------

CSV_COLUMNS = ["comparison_id", "group", "metric", "n", "baseline_mean", "candidate_mean", "mean_diff",
               "relative_pct", "ci_low", "ci_high", "ci_low_pct", "ci_high_pct", "bootstrap_low", "bootstrap_high",
               "wilcoxon_p", "wilcoxon_method", "sign_p", "dz", "candidate_lower", "candidate_higher", "ties",
               "margin_abs", "lower_is_better", "verdict", "bootstrap_verdict", "ci_beyond_margin", "seeds_match",
               "baseline", "candidate", "pair_by", "documented_checked", "documented_mismatches", "skipped"]


def to_records(outcomes: Sequence[Outcome]) -> list[dict[str, Any]]:
    records = []
    for o in outcomes:
        rec: dict[str, Any] = {c: None for c in CSV_COLUMNS}
        rec.update(comparison_id=o.comparison_id, group=o.group, baseline=o.baseline_label,
                   candidate=o.candidate_label, pair_by="+".join(o.pair_by), documented_checked=o.checked,
                   documented_mismatches=len(o.mismatches), skipped=o.skipped,
                   seeds_match=o.pairs.seeds_match if o.pairs else None)
        r = o.result
        if r is not None:
            rec.update(metric=r.metric, n=r.n, baseline_mean=r.baseline_mean, candidate_mean=r.candidate_mean,
                       mean_diff=r.mean_diff, relative_pct=r.relative_pct, ci_low=r.ci[0], ci_high=r.ci[1],
                       ci_low_pct=r.relative_ci[0], ci_high_pct=r.relative_ci[1], bootstrap_low=r.bootstrap_ci[0],
                       bootstrap_high=r.bootstrap_ci[1], wilcoxon_p=r.wilcoxon_p, wilcoxon_method=r.wilcoxon_method,
                       sign_p=r.sign_p, dz=r.dz, candidate_lower=r.candidate_lower,
                       candidate_higher=r.candidate_higher, ties=r.ties, margin_abs=r.margin_abs,
                       lower_is_better=r.lower_is_better, verdict=r.verdict, bootstrap_verdict=r.bootstrap_verdict,
                       ci_beyond_margin=r.ci_beyond_margin)
        records.append(rec)
    return records


def _num(x: float | None, digits: int = 2, signed: bool = False) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    return f"{x:+.{digits}f}" if signed else f"{x:.{digits}f}"


def _p(x: float | None) -> str:
    return "–" if x is None else f"{x:.3f}"


def verdict_text(code: str, margin: float) -> str:
    return VERDICT_TEXT[code].replace("the margin", f"±{margin * 100:g} %")


def to_markdown(outcomes: Sequence[Outcome], settings: Settings, header: Sequence[str] = ()) -> str:
    margin = settings.margin
    lines = ["# Paired comparisons", "", *header, ""]
    level = f"{settings.confidence * 100:g} %"
    lines += [
        f"Decision interval: {level} paired t-interval. Check: bootstrap over whole pairing units "
        f"({settings.resamples} resamples, seed {settings.seed}, percentile; indicative only below "
        f"{BOOTSTRAP_MIN_N} units). Wilcoxon signed-rank (exact up to {EXACT_WILCOXON_MAX_N} non-zero differences "
        "without ties) and sign test, zero differences dropped. d_z = mean / SD of the differences. "
        f"Smallest effect of practical interest: ±{margin * 100:g} % of the baseline mean.",
        "",
        "Small samples: with 3 pairs the exact tests cannot go below p = 0.25, with 5 pairs below 0.0625 and "
        "with 7 pairs below 0.016, so only the t-interval can exclude 0 there. When every pair has the same "
        "difference, the t-interval has zero width; that says nothing about the variability of a new sample.",
        "",
        "Δ = candidate − baseline (negative = candidate lower); Δ % = mean Δ / baseline mean. "
        "Verdicts: *superior* / *inferior* = the decision interval excludes 0; *practically significant* = "
        f"also |mean Δ| ≥ {margin * 100:g} %; *within the margin* = statistically different but by less than "
        f"{margin * 100:g} %; *equivalent* = the interval contains 0 and lies inside ±{margin * 100:g} %; "
        "*inconclusive* = the interval contains 0 and reaches beyond the margin. "
        "† = the bootstrap interval gives a different verdict. ‡ = the whole interval lies beyond the margin.",
        "",
    ]
    checked = sum(o.checked for o in outcomes)
    bad = [(o, m) for o in outcomes for m in o.mismatches]
    lines += ["## Reproduction of documented values", ""]
    if bad:
        lines += [f"{checked} documented values checked; **{len(bad)} not reproduced**:", "",
                  "| Comparison | Group | Metric | Field | Documented | Computed |", "|---|---|---|---|---:|---:|"]
        for o, m in bad:
            lines.append(f"| {o.comparison_id} | {o.group or ''} | {o.result.metric if o.result else ''} | "
                         f"{m.field} | {m.documented} | {m.computed} |")
    else:
        lines.append(f"All {checked} documented values checked were reproduced.")
    lines.append("")

    seen: dict[str, list[Outcome]] = {}
    for o in outcomes:
        seen.setdefault(o.comparison_id, []).append(o)
    for cid, items in seen.items():
        first = items[0]
        lines += [f"## {first.title}", ""]
        meta = [f"`{cid}`", f"candidate `{first.candidate_label}` vs baseline `{first.baseline_label}`",
                f"paired by {' + '.join(first.pair_by)}"]
        if first.doc:
            meta.append(f"documented in {first.doc}")
        lines += ["; ".join(meta) + ".", ""]
        seeds = {o.pairs.seeds_match for o in items if o.pairs is not None} - {None}
        if seeds:
            lines += [f"Seeds identical in every pair: {'yes' if seeds == {True} else 'NO'}.", ""]
        if first.notes:
            lines += [f"Note: {first.notes.strip()}", ""]
        grouped = any(o.group is not None for o in items)
        head = ("| Group " if grouped else "") + (f"| Metric | n | Baseline | Candidate | Δ | Δ % | {level} CI (Δ %) | "
                                                  "Bootstrap (Δ %) | Wilcoxon p | Sign p | d_z | Candidate lower | "
                                                  "Verdict |")
        lines += [head, "|" + "---|" * (head.count("|") - 1)]
        for o in items:
            g = f"| {o.group} " if grouped else ""
            r = o.result
            if r is None:
                lines.append(f"{g}| – | 0 | | | | | | | | | | | {o.skipped} |")
                continue
            marks = ("†" if r.bootstrap_verdict != r.verdict else "") + ("‡" if r.ci_beyond_margin else "")
            lo, hi = r.relative_ci
            blo, bhi = r.relative_bootstrap_ci
            lines.append(
                f"{g}| {r.metric} | {r.n} | {_num(r.baseline_mean)} | {_num(r.candidate_mean)} | "
                f"{_num(r.mean_diff, signed=True)} | {_num(r.relative_pct, 1, True)} | "
                f"{_num(lo, 1, True)} … {_num(hi, 1, True)} | {_num(blo, 1, True)} … {_num(bhi, 1, True)} | "
                f"{_p(r.wilcoxon_p)} | {_p(r.sign_p)} | {_num(r.dz)} | {r.candidate_lower}/{r.n} | "
                f"{verdict_text(r.verdict, margin)}{marks} |")
        lines.append("")
    return "\n".join(lines)
