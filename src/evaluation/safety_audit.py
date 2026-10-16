"""Safety audit of recorded signal logs and of the signal programs (docs/evidence.md).

Read-only; nothing is simulated. Three parts:

1. **Signal logs.** Every ``signal_actions.csv`` (SUMO runs) and ``shadow_actions.csv`` (video
   shadow controller, advisory) is replayed phase by phase, per intersection:
   * each change starts from the phase the previous change ended in, and the logged
     ``previous_duration`` equals the time since that change;
   * every change is legal (green → its yellow → all-red → the *other* group's green;
     ``src/control/safety.py``);
   * green ≥ min green and ≤ max green (≤ the emergency limit only when the change records an
     emergency hold), yellow and all-red exactly as configured;
   * the longest red per phase group, from the end of its green to its next green, against
     yellow + all-red + max green + yellow + all-red.
2. **Missing logs.** Documented runs (rows of a committed ``runs.csv``) without a per-run signal log.
3. **Signal programs.** The state strings the adapter applies are rebuilt from each network file
   with ``build_phase_states`` (the function ``TraciAdapter`` uses) and checked against the
   junction's conflict matrix (``<request foes response>``): no two conflicting links may both have
   priority green ``G``, and of two conflicting green links one must yield. The networks' own
   ``tlLogic`` programs and ``sumo/traffic_lights/*.add.xml`` are checked the same way.

What this cannot show: SUMO's own signal state was never logged, so the logs show what the safety
layer commanded, not what SUMO displayed; teleports and collisions were not recorded by any run
before this audit (``teleports``, ``colliding_vehicles`` and ``emergency_stops`` are recorded from
now on, ``src/simulation/session.py``).
"""

from __future__ import annotations

import csv
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from src.control.safety import is_allowed_transition
from src.simulation.signal_states import ControlledLink, approach_for_edge, build_phase_states
from src.traffic.state import PhaseGroup, SignalPhase

TOLERANCE = 1e-6
OPEN_PHASE_STEP = 1.0     # simulation step (configs/default.yaml sumo.step_length) and camera state interval


@dataclass(frozen=True)
class SignalLimits:
    min_green: float = 10.0
    max_green: float = 60.0
    yellow: float = 3.0
    all_red: float = 1.0
    priority_max_green: float = 90.0
    initial_phase: str = "NS_GREEN"

    @classmethod
    def from_mapping(cls, values: Mapping[str, Any]) -> "SignalLimits":
        names = cls.__dataclass_fields__
        return cls(**{k: (v if k == "initial_phase" else float(v)) for k, v in values.items() if k in names})

    def red_bound(self, emergency: bool = False) -> float:
        """Longest possible red of one group: its yellow + all-red, the other group's longest green,
        that green's yellow + all-red."""
        green = self.priority_max_green if emergency else self.max_green
        return 2 * (self.yellow + self.all_red) + green


@dataclass(frozen=True)
class Violation:
    intersection: str
    time: float
    kind: str
    detail: str


@dataclass
class IntersectionAudit:
    intersection: str
    changes: int = 0
    greens: list[float] = field(default_factory=list)
    yellows: list[float] = field(default_factory=list)
    all_reds: list[float] = field(default_factory=list)
    max_red: dict[str, float] = field(default_factory=dict)        # phase group -> longest closed red
    max_green_switches: int = 0
    extended_greens: int = 0                                        # > max green under an emergency hold
    violations: list[Violation] = field(default_factory=list)

    def flag(self, time: float, kind: str, detail: str) -> None:
        self.violations.append(Violation(self.intersection, time, kind, detail))


def _emergency_hold(reason: Any) -> bool:
    if not reason:
        return False
    if isinstance(reason, str):
        try:
            reason = json.loads(reason)
        except ValueError:
            return "emergency_hold" in reason
    return bool(isinstance(reason, dict) and reason.get("emergency_hold"))


def audit_transitions(rows: Iterable[Mapping[str, Any]], limits: SignalLimits, *, time_key: str = "sim_time",
                      start_time: float | None = None, end_time: float | None = None,
                      default_intersection: str = "") -> dict[str, IntersectionAudit]:
    """Replay one signal log (rows in time order) and check it; see the module doc.

    ``start_time``: when the first phase began (default: inferred from the first logged
    ``previous_duration``, else 0). ``end_time``: when the run stopped; the phase still open then is
    checked against the upper limits (plus one 1-s step) but not counted as a completed phase.
    """
    by_intersection: dict[str, list[Mapping[str, Any]]] = {}
    for row in rows:
        by_intersection.setdefault(str(row.get("intersection_id") or default_intersection), []).append(row)
    audits = {}
    for inter, items in by_intersection.items():
        audits[inter] = _audit_one(inter, items, limits, time_key, start_time, end_time)
    return audits


def _audit_one(inter: str, rows: list[Mapping[str, Any]], limits: SignalLimits, time_key: str,
               start_time: float | None, end_time: float | None) -> IntersectionAudit:
    audit = IntersectionAudit(inter)
    first = rows[0]
    if start_time is None:
        recorded = first.get("previous_duration")
        start_time = float(first[time_key]) - float(recorded) if recorded not in (None, "") else 0.0
    current = SignalPhase(limits.initial_phase)
    phase_start = start_time
    pending: PhaseGroup | None = None              # the group that must get the next green
    green_end: dict[PhaseGroup, float] = {g: start_time for g in PhaseGroup if g is not current.group}
    for row in rows:
        t = float(row[time_key])
        prev, new = SignalPhase(row["previous_phase"]), SignalPhase(row["phase"])
        audit.changes += 1
        if prev != current:
            audit.flag(t, "sequence", f"log says previous phase {prev.value}, replay has {current.value}")
        duration = t - phase_start
        recorded = row.get("previous_duration")
        if recorded not in (None, "") and abs(float(recorded) - duration) > TOLERANCE:
            audit.flag(t, "duration_record", f"logged previous_duration {recorded}, replay {duration:g} s")
        if not is_allowed_transition(prev, new, limits.all_red > 0):
            audit.flag(t, "illegal_transition", f"{prev.value} -> {new.value}")
        if prev.is_green:
            audit.greens.append(duration)
            if duration < limits.min_green - TOLERANCE:
                audit.flag(t, "green_below_min", f"{prev.value} lasted {duration:g} s < {limits.min_green:g} s")
            if duration > limits.max_green + TOLERANCE:
                if _emergency_hold(row.get("reason")) and duration <= limits.priority_max_green + TOLERANCE:
                    audit.extended_greens += 1
                else:
                    audit.flag(t, "green_above_max", f"{prev.value} lasted {duration:g} s > {limits.max_green:g} s")
            if row.get("action") == "max_green":
                audit.max_green_switches += 1
            green_end[prev.group] = t
            pending = prev.group.other
        elif prev.is_yellow:
            audit.yellows.append(duration)
            if abs(duration - limits.yellow) > TOLERANCE:
                audit.flag(t, "yellow_duration", f"{prev.value} lasted {duration:g} s, configured {limits.yellow:g} s")
        else:
            audit.all_reds.append(duration)
            if abs(duration - limits.all_red) > TOLERANCE:
                audit.flag(t, "all_red_duration", f"ALL_RED lasted {duration:g} s, configured {limits.all_red:g} s")
        if new.is_green:
            if pending is not None and new.group is not pending:
                audit.flag(t, "wrong_group", f"{new.value} after {pending.other.value} ended; expected {pending.value}")
            if new.group in green_end:
                red = t - green_end.pop(new.group)
                key = new.group.value
                audit.max_red[key] = max(audit.max_red.get(key, 0.0), red)
                bound = limits.red_bound(emergency=audit.extended_greens > 0)
                if red > bound + TOLERANCE:
                    audit.flag(t, "red_above_bound", f"{key} red for {red:g} s > {bound:g} s")
            pending = None
        current, phase_start = new, t
    if end_time is not None:      # the phase still open when the run stopped: upper limits only
        open_for = end_time - phase_start
        if current.is_green:
            limit = limits.priority_max_green if audit.extended_greens else limits.max_green
        elif current.is_yellow:
            limit = limits.yellow
        else:
            limit = limits.all_red
        if open_for > limit + OPEN_PHASE_STEP + TOLERANCE:   # the run may stop one step into a change
            audit.flag(end_time, "open_phase_too_long", f"{current.value} open for {open_for:g} s at the end")
    return audit


# --- log files ------------------------------------------------------------------------------------

@dataclass
class LogAudit:
    path: Path
    kind: str                           # "sumo" or "shadow (advisory)"
    limits_source: str
    rows: int
    audits: dict[str, IntersectionAudit]
    end_time: float | None

    @property
    def violations(self) -> list[Violation]:
        return [v for a in self.audits.values() for v in a.violations]


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _json(path: Path) -> dict[str, Any] | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def audit_log_file(path: Path, default_limits: SignalLimits) -> LogAudit:
    """Audit one log with the signal settings recorded next to it (config.json), else the defaults."""
    folder = path.parent
    rows = _read_csv(path)
    if path.name == "shadow_actions.csv":
        summary = _json(folder / "summary.json") or {}
        start = float(summary.get("start_seconds", 0.0))
        end = start + float(summary["video_seconds"]) if "video_seconds" in summary else None
        audits = audit_transitions(rows, default_limits, time_key="t", start_time=start, end_time=end,
                                   default_intersection=str(summary.get("camera", "camera")))
        return LogAudit(path, "shadow (advisory)", "default config (not recorded by the run)", len(rows), audits, end)
    config = _json(folder / "config.json") or {}
    signal = (config.get("parameters") or {}).get("signal")
    limits = SignalLimits.from_mapping(signal) if signal else default_limits
    metrics = (_json(folder / "metrics.json") or {}).get("metrics") or {}
    end = float(metrics["simulated_seconds"]) if "simulated_seconds" in metrics else None
    audits = audit_transitions(rows, limits, end_time=end) if rows else {}
    return LogAudit(path, "sumo", "run config.json" if signal else "default config", len(rows), audits, end)


def discover_logs(experiments: Path) -> list[Path]:
    return sorted([*experiments.rglob("signal_actions.csv"), *experiments.rglob("shadow_actions.csv")])


@dataclass(frozen=True)
class LogCoverage:
    runs_file: Path
    runs: int
    logs: int


def log_coverage(experiments: Path) -> list[LogCoverage]:
    """For every runs.csv (a documented set of runs, at any depth): how many of its runs have a per-run
    signal log on disk, under the runs/ folder next to it."""
    out = []
    files = (p for p in experiments.rglob("runs.csv") if "runs" not in p.relative_to(experiments).parts[:-1])
    for runs_file in sorted(files):
        runs = len(_read_csv(runs_file))
        logs = len(list((runs_file.parent / "runs").rglob("signal_actions.csv"))) if (runs_file.parent / "runs").is_dir() else 0
        out.append(LogCoverage(runs_file, runs, logs))
    return out


# --- signal programs against the junction conflict matrix -----------------------------------------

@dataclass(frozen=True)
class ProgramCheck:
    source: str                         # e.g. "adapter states" or "net tlLogic 0"
    tls_id: str
    phase: str
    state: str
    pairs_checked: int
    conflicts: list[str]                # empty = safe


def _bit(mask: str, index: int) -> bool:
    return mask[len(mask) - 1 - index] == "1"


class JunctionMatrix:
    """Conflict and right-of-way matrix of the junction a traffic light controls, by link index."""

    def __init__(self, root: ET.Element, tls_id: str) -> None:
        conns = {int(c.get("linkIndex")): c for c in root.iter("connection") if c.get("tl") == tls_id}
        if not conns:
            raise ValueError(f"no connections controlled by traffic light {tls_id!r}")
        self.size = max(conns) + 1
        self.connections = conns
        vias = {k: c.get("via") for k, c in conns.items()}
        junction_id = next(iter(vias.values()))[1:].rsplit("_", 2)[0]
        junction = root.find(f"junction[@id='{junction_id}']")
        if junction is None:
            raise ValueError(f"junction {junction_id!r} of traffic light {tls_id!r} not found")
        lanes = junction.get("intLanes", "").split()
        # Internal lanes that continue onto another internal lane (a left turn waiting inside the
        # junction): the junction lists the last one, so follow each chain to its end.
        onward = {f"{c.get('from')}_{c.get('fromLane')}": c.get("via") for c in root.iter("connection")
                  if c.get("from", "").startswith(":") and c.get("via")}

        def last_lane(lane: str) -> str:
            seen = set()
            while lane in onward and lane not in seen:
                seen.add(lane)
                lane = onward[lane]
            return lane

        self.request = {k: lanes.index(last_lane(v)) for k, v in vias.items()}   # link index -> request index
        self.requests = {int(r.get("index")): (r.get("response"), r.get("foes")) for r in junction.iter("request")}

    def foes(self, i: int, j: int) -> bool:
        ri, rj = self.request[i], self.request[j]
        return _bit(self.requests[ri][1], rj) or _bit(self.requests[rj][1], ri)

    def yields(self, i: int, j: int) -> bool:
        """Link i must give way to link j."""
        return _bit(self.requests[self.request[i]][0], self.request[j])


def check_state(matrix: JunctionMatrix, state: str) -> tuple[int, list[str]]:
    """(conflicting pairs that are both green, problems) for one state string."""
    if len(state) != matrix.size:
        return 0, [f"state has {len(state)} links, the traffic light controls {matrix.size}"]
    pairs, problems = 0, []
    for i in range(matrix.size):
        for j in range(i + 1, matrix.size):
            if state[i] not in "Gg" or state[j] not in "Gg" or not matrix.foes(i, j):
                continue
            pairs += 1
            if state[i] == "G" and state[j] == "G":
                problems.append(f"links {i} and {j} conflict and both have priority green")
            elif not (matrix.yields(i, j) or matrix.yields(j, i)):
                problems.append(f"links {i} and {j} conflict, both green, neither gives way")
            elif state[i] == "g" and state[j] == "G" and not matrix.yields(i, j):
                problems.append(f"permissive link {i} does not give way to link {j}")
            elif state[j] == "g" and state[i] == "G" and not matrix.yields(j, i):
                problems.append(f"permissive link {j} does not give way to link {i}")
    return pairs, problems


def adapter_states(root: ET.Element, tls_id: str, approaches: Mapping[str, str]) -> dict[SignalPhase, str]:
    """The states TraciAdapter builds for this traffic light, rebuilt from the network file
    (controlled links by link index, their approach and turn direction)."""
    matrix = JunctionMatrix(root, tls_id)
    links = []
    for k in range(matrix.size):
        c = matrix.connections.get(k)
        links.append(ControlledLink(approach_for_edge(c.get("from"), approaches), c.get("dir", "s")) if c is not None
                     else ControlledLink(None, "s"))
    return build_phase_states(links)


def check_programs(net_file: Path, intersections: Sequence[Any], extra_programs: Sequence[Path] = ()) -> list[ProgramCheck]:
    """Adapter states, the network's own tlLogic programs and extra program files, per traffic light."""
    root = ET.parse(net_file).getroot()
    checks = []
    for inter in intersections:
        matrix = JunctionMatrix(root, inter.tls_id)
        for phase, state in adapter_states(root, inter.tls_id, inter.approaches).items():
            pairs, problems = check_state(matrix, state)
            checks.append(ProgramCheck("adapter states", inter.tls_id, phase.value, state, pairs, problems))
        sources = [(f"{net_file.name} tlLogic", root)] + [(p.name, ET.parse(p).getroot()) for p in extra_programs]
        for name, tree in sources:
            for logic in tree.iter("tlLogic"):
                if logic.get("id") != inter.tls_id:
                    continue
                for n, ph in enumerate(logic.iter("phase")):
                    pairs, problems = check_state(matrix, ph.get("state"))
                    checks.append(ProgramCheck(f"{name} {logic.get('programID')}", inter.tls_id,
                                               ph.get("name") or f"phase {n}", ph.get("state"), pairs, problems))
    return checks


def recorded_teleports(experiments: Path) -> dict[str, int]:
    """How many result files record teleports or collisions at all (before this audit: none)."""
    counts = {"files_checked": 0, "files_with_teleport_field": 0}
    for path in [*experiments.rglob("metrics.json"), *experiments.rglob("runs.csv")]:
        counts["files_checked"] += 1
        if path.suffix == ".json":
            head = path.read_text(encoding="utf-8")
        else:
            with path.open(encoding="utf-8") as f:
                head = f.readline()
        if "teleport" in head or "colliding" in head:
            counts["files_with_teleport_field"] += 1
    return counts


# --- whole audit and report -----------------------------------------------------------------------

def log_group(path: Path, experiments: Path) -> str:
    """Where a log comes from: a documented day evaluation, an undocumented run, or the video."""
    parts = path.relative_to(experiments).parts
    if parts[0] == "vision":
        return "video shadow controller (advisory)"
    for folder in path.parents:               # the nearest folder with a runs.csv documents this run
        if folder == experiments or experiments not in folder.parents:
            break
        if (folder / "runs.csv").is_file():
            name = folder.relative_to(experiments).as_posix()
            return f"day evaluation {folder.name}" if parts[0] == "day_evaluation" else f"runs of {name}/runs.csv"
    if parts[0] == "day_evaluation":
        return f"day evaluation {parts[1]} (interrupted, no runs.csv; not cited)"
    return f"scenario runs in experiments/{parts[0]}/ (not documented results)"


@dataclass
class GroupSummary:
    group: str
    logs: int = 0
    changes: int = 0
    greens: list[float] = field(default_factory=list)
    yellows: list[float] = field(default_factory=list)
    all_reds: list[float] = field(default_factory=list)
    max_red: float = 0.0
    max_green_switches: int = 0
    extended_greens: int = 0
    violations: int = 0
    limits_sources: set[str] = field(default_factory=set)

    def add(self, log: LogAudit) -> None:
        self.logs += 1
        self.limits_sources.add(log.limits_source)
        self.violations += len(log.violations)
        for a in log.audits.values():
            self.changes += a.changes
            self.greens += a.greens
            self.yellows += a.yellows
            self.all_reds += a.all_reds
            self.max_red = max([self.max_red, *a.max_red.values()])
            self.max_green_switches += a.max_green_switches
            self.extended_greens += a.extended_greens


@dataclass
class AuditReport:
    logs: list[LogAudit]
    groups: dict[str, GroupSummary]
    coverage: list[LogCoverage]
    programs: list[tuple[str, ProgramCheck]]       # (network name, check)
    teleport_records: dict[str, int]
    limits: SignalLimits

    @property
    def problems(self) -> int:
        return sum(len(log.violations) for log in self.logs) + sum(len(c.conflicts) for _, c in self.programs)


def run_audit(experiments: Path, networks: Sequence[tuple[str, Path, Sequence[Any], Sequence[Path]]],
              limits: SignalLimits) -> AuditReport:
    """``networks``: (name, net file, intersection configs, extra program files)."""
    logs, groups = [], {}
    for path in discover_logs(experiments):
        log = audit_log_file(path, limits)
        logs.append(log)
        group = log_group(path, experiments)
        groups.setdefault(group, GroupSummary(group)).add(log)
    programs = [(name, check) for name, net, inters, extra in networks for check in check_programs(net, inters, extra)]
    return AuditReport(logs, groups, log_coverage(experiments), programs, recorded_teleports(experiments), limits)


def _range(values: list[float]) -> str:
    return f"{min(values):g}–{max(values):g}" if values else "–"


def report_markdown(report: AuditReport, header: Sequence[str] = (), experiments: Path | None = None) -> str:
    lim = report.limits
    lines = ["# Safety audit", "", *header, "",
             f"Limits checked: min green {lim.min_green:g} s, max green {lim.max_green:g} s (emergency hold "
             f"{lim.priority_max_green:g} s), yellow {lim.yellow:g} s, all-red {lim.all_red:g} s; longest possible red "
             f"of a phase group {lim.red_bound():g} s ({lim.red_bound(True):g} s with an emergency hold). "
             "Method: `src/evaluation/safety_audit.py`.", ""]

    lines += ["## 1. Signal programs against the junction conflict matrices", "",
              "| Network | Traffic light | Program | States | Conflicting green pairs | Problems |",
              "|---|---|---|---:|---:|---:|"]
    seen: dict[tuple[str, str, str], list[ProgramCheck]] = {}
    for name, check in report.programs:
        seen.setdefault((name, check.tls_id, check.source), []).append(check)
    for (name, tls, source), checks in seen.items():
        lines.append(f"| {name} | {tls} | {source} | {len(checks)} | {sum(c.pairs_checked for c in checks)} | "
                     f"{sum(len(c.conflicts) for c in checks)} |")
    bad = [(n, c) for n, c in report.programs if c.conflicts]
    lines += ["", "Conflicting green pairs are pairs of links that cross or merge and are green together; each must "
              "have one link that gives way (a permissive `g` left turn). Two conflicting priority greens (`G`) "
              "would be a failure.", ""]
    for n, c in bad:
        lines.append(f"* **{n} {c.tls_id} {c.source} {c.phase}** `{c.state}`: {'; '.join(c.conflicts)}")
    if bad:
        lines.append("")

    lines += ["## 2. Signal logs", "",
              "| Logs from | Logs | Signal changes | Greens (s) | Yellows (s) | All-reds (s) | Longest red (s) | "
              "Ended by max green | Emergency-extended greens | Violations |",
              "|---|---:|---:|---|---|---|---:|---:|---:|---:|"]
    for g in report.groups.values():
        lines.append(f"| {g.group} | {g.logs} | {g.changes} | {len(g.greens)} × {_range(g.greens)} | "
                     f"{len(g.yellows)} × {_range(g.yellows)} | {len(g.all_reds)} × {_range(g.all_reds)} | "
                     f"{g.max_red:g} | {g.max_green_switches} | {g.extended_greens} | {g.violations} |")
    sources = sorted({s for g in report.groups.values() for s in g.limits_sources})
    lines += ["", f"Signal settings used: {'; '.join(sources)}.", ""]
    violations = [(log, v) for log in report.logs for v in log.violations]
    if violations:
        lines += ["| Log | Intersection | Time (s) | Kind | Detail |", "|---|---|---:|---|---|"]
        for log, v in violations[:100]:
            lines.append(f"| `{log.path.as_posix()}` | {v.intersection} | {v.time:g} | {v.kind} | {v.detail} |")
        lines.append("")
    else:
        lines += ["No violation in any log.", ""]

    lines += ["## 3. Documented runs without a signal log", "",
              "| Results file | Runs | Runs with a signal log | Missing |", "|---|---:|---:|---:|"]
    for c in report.coverage:
        shown = c.runs_file.relative_to(experiments).as_posix() if experiments else c.runs_file.as_posix()
        lines.append(f"| `{shown}` | {c.runs} | {c.logs} | {max(0, c.runs - c.logs)} |")
    total = sum(c.runs for c in report.coverage)
    covered = sum(min(c.logs, c.runs) for c in report.coverage)
    lines += ["", f"{covered} of {total} documented runs have a per-run signal log; the others were run in the cloud "
              "or their per-run folders were not kept (git-ignored), so their signal sequences cannot be audited.", ""]

    t = report.teleport_records
    lines += ["## 4. Teleports and collisions", "",
              f"{t['files_checked']} result files checked (`metrics.json`, `runs.csv`); "
              f"{t['files_with_teleport_field']} record teleports or collisions. No run before this audit counted them, "
              "so teleports (vehicles SUMO removes after 300 s stuck, which can hide gridlock) and collisions cannot be "
              "ruled out for any existing result. From now on every run records `teleports`, `colliding_vehicles` "
              "and `emergency_stops` (`src/simulation/session.py`), and day evaluations write them to `runs.csv`.", ""]

    lines += ["## 5. What this does not show", "",
              "* The logs record what the safety layer commanded. SUMO's displayed signal state was not logged; "
              "the adapter applies every change (`src/simulation/session.py`), and the end-to-end tests check the "
              "sequence on short runs.",
              "* Video logs are the advisory shadow controller: nothing was actuated, and the real signal in the "
              "video was not observed.",
              "* No log contains an emergency hold, so the 90 s extension is covered by unit tests only.",
              "* Only two phase groups, permissive left turns and no pedestrian phases are modelled; the conflict "
              "check relies on the junction matrices SUMO's netconvert computed.",
              "* SUMO checks collisions on lanes by default, not inside junctions.", ""]
    return "\n".join(lines)


LOG_CSV_COLUMNS = ["log", "group", "kind", "limits", "rows", "intersections", "changes", "greens", "green_min",
                   "green_max", "yellow_min", "yellow_max", "all_red_min", "all_red_max", "longest_red",
                   "max_green_switches", "extended_greens", "violations"]


def log_records(report: AuditReport, experiments: Path) -> list[dict[str, Any]]:
    out = []
    for log in report.logs:
        a = list(log.audits.values())
        greens = [x for i in a for x in i.greens]
        yellows = [x for i in a for x in i.yellows]
        reds = [x for i in a for x in i.all_reds]
        longest = max((r for i in a for r in i.max_red.values()), default=None)
        out.append({"log": log.path.relative_to(experiments).as_posix(), "group": log_group(log.path, experiments),
                    "kind": log.kind, "limits": log.limits_source, "rows": log.rows, "intersections": len(a),
                    "changes": sum(i.changes for i in a), "greens": len(greens),
                    "green_min": min(greens, default=None), "green_max": max(greens, default=None),
                    "yellow_min": min(yellows, default=None), "yellow_max": max(yellows, default=None),
                    "all_red_min": min(reds, default=None), "all_red_max": max(reds, default=None),
                    "longest_red": longest, "max_green_switches": sum(i.max_green_switches for i in a),
                    "extended_greens": sum(i.extended_greens for i in a), "violations": len(log.violations)})
    return out
