"""Safety audit of signal logs and signal programs (src/evaluation/safety_audit.py, scripts/audit_safety.py)."""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest

from src.config import PROJECT_ROOT, load_config
from src.evaluation.safety_audit import (
    JunctionMatrix, SignalLimits, adapter_states, audit_transitions, check_programs, check_state, log_coverage,
    recorded_teleports, report_markdown, run_audit,
)
from src.traffic.state import SignalPhase

LIMITS = SignalLimits()   # 10 / 60 / 3 / 1, emergency 90


def log(*phases, start=0.0, intersection="I", reasons=None):
    """Rows of a signal log for the phases (name, duration) in order, from NS_GREEN at ``start``."""
    rows, t = [], start
    for i, (name, duration) in enumerate(phases[:-1]):
        t += duration
        rows.append({"sim_time": t, "intersection_id": intersection, "phase": phases[i + 1][0],
                     "previous_phase": name, "previous_duration": duration, "action": "controller",
                     "reason": json.dumps((reasons or {}).get(i, {}))})
    return rows


CYCLE = [("NS_GREEN", 10), ("NS_YELLOW", 3), ("ALL_RED", 1), ("EW_GREEN", 60), ("EW_YELLOW", 3), ("ALL_RED", 1),
         ("NS_GREEN", 25), ("NS_YELLOW", 3)]


def kinds(audits):
    return sorted({v.kind for a in audits.values() for v in a.violations})


def test_legal_log_passes_and_red_times_are_measured():
    audit = audit_transitions(log(*CYCLE), LIMITS)["I"]
    assert audit.violations == [] and audit.changes == 7
    assert audit.greens == [10, 60, 25] and audit.yellows == [3, 3] and audit.all_reds == [1, 1]
    assert audit.max_red == {"EW": 14.0, "NS": 68.0}      # NS red = 3 + 1 + 60 + 3 + 1, the bound
    assert LIMITS.red_bound() == 68.0 and LIMITS.red_bound(emergency=True) == 98.0


@pytest.mark.parametrize("phases, expected", [
    ([("NS_GREEN", 8), ("NS_YELLOW", 3), ("ALL_RED", 1), ("EW_GREEN", 10)], ["green_below_min"]),
    ([("NS_GREEN", 61), ("NS_YELLOW", 3), ("ALL_RED", 1), ("EW_GREEN", 10)], ["green_above_max"]),
    ([("NS_GREEN", 10), ("NS_YELLOW", 2), ("ALL_RED", 1), ("EW_GREEN", 10)], ["yellow_duration"]),
    ([("NS_GREEN", 10), ("NS_YELLOW", 3), ("ALL_RED", 2), ("EW_GREEN", 10)], ["all_red_duration"]),
    ([("NS_GREEN", 10), ("EW_GREEN", 10)], ["illegal_transition"]),
    ([("NS_GREEN", 10), ("NS_YELLOW", 3), ("ALL_RED", 1), ("NS_GREEN", 10)], ["wrong_group"]),   # same group again
    # a green longer than max green also makes the other group's red exceed its bound
    ([("NS_GREEN", 10), ("NS_YELLOW", 3), ("ALL_RED", 1), ("EW_GREEN", 65), ("EW_YELLOW", 3), ("ALL_RED", 1),
      ("NS_GREEN", 10)], ["green_above_max", "red_above_bound"]),
])
def test_each_violation_is_detected(phases, expected):
    assert kinds(audit_transitions(log(*phases), LIMITS)) == expected


def test_emergency_hold_allows_a_longer_green_up_to_its_limit():
    held = log(("NS_GREEN", 85), ("NS_YELLOW", 3), ("ALL_RED", 1), ("EW_GREEN", 10),
               reasons={0: {"emergency_hold": True}})
    audit = audit_transitions(held, LIMITS)["I"]
    assert audit.violations == [] and audit.extended_greens == 1
    too_long = log(("NS_GREEN", 95), ("NS_YELLOW", 3), ("ALL_RED", 1), ("EW_GREEN", 10),
                   reasons={0: {"emergency_hold": True}})
    # beyond the emergency limit: the green, and with it the other group's red (99 s), are flagged
    assert kinds(audit_transitions(too_long, LIMITS)) == ["green_above_max", "red_above_bound"]


def test_inconsistent_records_and_open_phases_are_flagged():
    rows = log(*CYCLE)
    rows[3]["previous_phase"] = "NS_GREEN"                 # the log contradicts its own previous row
    assert "sequence" in kinds(audit_transitions(rows, LIMITS))
    rows = log(*CYCLE)
    rows[1]["previous_duration"] = 2.0                      # logged duration does not match the times
    assert kinds(audit_transitions(rows, LIMITS)) == ["duration_record"]
    rows = log(*CYCLE)                                      # ends in NS_YELLOW at t = 103
    assert kinds(audit_transitions(rows, LIMITS, end_time=103 + 4)) == []      # within one step
    assert kinds(audit_transitions(rows, LIMITS, end_time=103 + 5)) == ["open_phase_too_long"]


def test_shadow_log_format_and_several_intersections():
    shadow = [{"t": r["sim_time"] + 690.0, "phase": r["phase"], "previous_phase": r["previous_phase"],
               "action": r["action"]} for r in log(*CYCLE)]
    audit = audit_transitions(shadow, LIMITS, time_key="t", start_time=690.0, default_intersection="cam")["cam"]
    assert audit.violations == [] and audit.greens == [10, 60, 25]
    grid = log(*CYCLE, intersection="A") + log(*CYCLE, intersection="B")
    grid.sort(key=lambda r: r["sim_time"])
    audits = audit_transitions(grid, LIMITS)
    assert set(audits) == {"A", "B"} and kinds(audits) == []


NET = """<net>
  <junction id="J" type="traffic_light" intLanes=":J_0_0 :J_2_0">
    <request index="0" response="00" foes="10" cont="0"/>
    <request index="1" response="01" foes="01" cont="1"/>
  </junction>
  <connection from="a" to="b" fromLane="0" toLane="0" via=":J_0_0" tl="J" linkIndex="0" dir="s"/>
  <connection from="c" to="b" fromLane="0" toLane="0" via=":J_1_0" tl="J" linkIndex="1" dir="l"/>
  <connection from=":J_1" to="b" fromLane="0" toLane="0" via=":J_2_0" dir="l"/>
</net>"""


def test_conflict_matrix_and_state_check():
    matrix = JunctionMatrix(ET.fromstring(NET), "J")
    assert matrix.request == {0: 0, 1: 1}        # link 1 found through its internal junction lane :J_2_0
    assert matrix.foes(0, 1) and matrix.yields(1, 0) and not matrix.yields(0, 1)
    assert check_state(matrix, "Gg") == (1, [])                               # the permissive link gives way
    assert check_state(matrix, "GG")[1] == ["links 0 and 1 conflict and both have priority green"]
    assert check_state(matrix, "gG")[1] == ["permissive link 0 does not give way to link 1"]
    assert check_state(matrix, "Gr") == (0, [])
    assert "controls 2" in check_state(matrix, "G")[1][0]


def test_repository_signal_programs_have_no_conflicting_greens():
    cfg = load_config()
    sumo = PROJECT_ROOT / "sumo"
    single = check_programs(sumo / "networks" / "intersection.net.xml", cfg.net.intersections,
                            [sumo / "traffic_lights" / "signal_program.add.xml"])
    grid = check_programs(sumo / "networks" / "grid.net.xml", cfg.with_network("grid").net.intersections,
                          [sumo / "traffic_lights" / "grid_signal_program.add.xml"])
    assert [c.conflicts for c in single + grid if c.conflicts] == []
    greens = [c for c in single + grid if c.source == "adapter states" and c.phase.endswith("GREEN")]
    assert len(greens) == 10 and all(c.pairs_checked == 4 for c in greens)   # each permissive left vs 2 lanes
    # the rebuilt adapter states are the states of the network's own program
    root = ET.parse(sumo / "networks" / "intersection.net.xml").getroot()
    states = adapter_states(root, cfg.intersection.tls_id, cfg.intersection.approaches)
    program = [p.get("state") for p in root.find("tlLogic").iter("phase")]
    assert states[SignalPhase.NS_GREEN] == program[0] and states[SignalPhase.EW_GREEN] == program[2]


def write_log(path, rows, config=None, metrics=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = ["sim_time", "timestamp", "intersection_id", "phase", "previous_phase", "previous_duration", "action",
            "controller_type", "reason"]
    lines = [",".join(keys)] + [",".join(str(r.get(k, "")) if k != "reason" else '"{}"' for k in keys) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if config is not None:
        (path.parent / "config.json").write_text(json.dumps(config), encoding="utf-8")
    if metrics is not None:
        (path.parent / "metrics.json").write_text(json.dumps({"metrics": metrics}), encoding="utf-8")


def fake_experiments(root):
    run = root / "day_evaluation" / "20260101-test"
    (run / "runs.csv").parent.mkdir(parents=True)
    (run / "runs.csv").write_text("day,controller\nd1,adaptive\nd2,adaptive\n", encoding="utf-8")
    write_log(run / "runs" / "d1" / "adaptive" / "EVAL" / "signal_actions.csv", log(*CYCLE),
              config={"parameters": {"signal": {"min_green": 10, "max_green": 60, "yellow": 3, "all_red": 1}}},
              metrics={"simulated_seconds": 104})
    bad = log(("NS_GREEN", 8), ("NS_YELLOW", 3), ("ALL_RED", 1), ("EW_GREEN", 10))
    write_log(root / "adaptive" / "EXP-1" / "signal_actions.csv", bad)
    (root / "comparison" / "x").mkdir(parents=True)
    (root / "comparison" / "x" / "runs.csv").write_text("controller,teleports\nadaptive,0\n", encoding="utf-8")
    return root


def test_whole_audit_on_a_small_experiments_tree(tmp_path):
    root = fake_experiments(tmp_path / "experiments")
    report = run_audit(root, [], LIMITS)
    assert {c.runs_file.parent.name: (c.runs, c.logs) for c in log_coverage(root)} == {"20260101-test": (2, 1),
                                                                                       "x": (1, 0)}
    assert report.problems == 1                          # the 8 s green in the undocumented scenario run
    assert recorded_teleports(root) == {"files_checked": 3, "files_with_teleport_field": 1}
    text = report_markdown(report, ["hdr"], root)
    assert "1 of 3 documented runs have a per-run signal log" in text
    assert "green_below_min" in text and "scenario runs in experiments/adaptive/" in text


def test_script_check_and_outputs(tmp_path):
    root = fake_experiments(tmp_path / "experiments")
    script = str(PROJECT_ROOT / "scripts" / "audit_safety.py")
    done = subprocess.run([sys.executable, script, "--experiments", str(root), "--check"],
                          capture_output=True, text=True, cwd=PROJECT_ROOT)
    assert done.returncode == 1 and "1 problems" in done.stdout          # the injected violation
    out = tmp_path / "out"
    done = subprocess.run([sys.executable, script, "--experiments", str(root), "--out", str(out)],
                          capture_output=True, text=True, cwd=PROJECT_ROOT)
    assert done.returncode == 1, done.stderr
    assert {p.name for p in out.iterdir()} == {"safety_audit.md", "signal_logs.csv", "run.json"}
    assert json.loads((out / "run.json").read_text(encoding="utf-8"))["problems"] == 1
