# Safety audit

Generated 2026-10-16 15:33 UTC from git `e95b73098d4312de150fa1f5ec8b2aa690f8ff95`. Read-only: no simulation was run.

SUMO runs are SYNTHETIC / SIMULATED; video logs are the advisory shadow controller.

Limits checked: min green 10 s, max green 60 s (emergency hold 90 s), yellow 3 s, all-red 1 s; longest possible red of a phase group 68 s (98 s with an emergency hold). Method: `src/evaluation/safety_audit.py`.

## 1. Signal programs against the junction conflict matrices

| Network | Traffic light | Program | States | Conflicting green pairs | Problems |
|---|---|---|---:|---:|---:|
| single | C | adapter states | 5 | 8 | 0 |
| single | C | intersection.net.xml tlLogic 0 | 4 | 8 | 0 |
| single | C | signal_program.add.xml fixed_time | 6 | 8 | 0 |
| grid | A | adapter states | 5 | 8 | 0 |
| grid | A | grid.net.xml tlLogic 0 | 4 | 8 | 0 |
| grid | A | grid_signal_program.add.xml fixed_time | 6 | 8 | 0 |
| grid | B | adapter states | 5 | 8 | 0 |
| grid | B | grid.net.xml tlLogic 0 | 4 | 8 | 0 |
| grid | B | grid_signal_program.add.xml fixed_time | 6 | 8 | 0 |
| grid | C | adapter states | 5 | 8 | 0 |
| grid | C | grid.net.xml tlLogic 0 | 4 | 8 | 0 |
| grid | C | grid_signal_program.add.xml fixed_time | 6 | 8 | 0 |
| grid | D | adapter states | 5 | 8 | 0 |
| grid | D | grid.net.xml tlLogic 0 | 4 | 8 | 0 |
| grid | D | grid_signal_program.add.xml fixed_time | 6 | 8 | 0 |

Conflicting green pairs are pairs of links that cross or merge and are green together; each must have one link that gives way (a permissive `g` left turn). Two conflicting priority greens (`G`) would be a failure.

## 2. Signal logs

| Logs from | Logs | Signal changes | Greens (s) | Yellows (s) | All-reds (s) | Longest red (s) | Ended by max green | Emergency-extended greens | Violations |
|---|---:|---:|---|---|---|---:|---:|---:|---:|
| scenario runs in experiments/adaptive/ (not documented results) | 1 | 198 | 66 × 10–27 | 66 × 3–3 | 66 × 1–1 | 31 | 0 | 0 | 0 |
| day evaluation 20261009-022906-grid-test (interrupted, no runs.csv; not cited) | 10 | 410536 | 136846 × 10–60 | 136845 × 3–3 | 136845 × 1–1 | 68 | 494 | 0 | 0 |
| day evaluation 20261009-221003-grid-test | 21 | 827378 | 275796 × 10–60 | 275792 × 3–3 | 275790 × 1–1 | 68 | 2327 | 0 | 0 |
| day evaluation 20261010-014635-grid-test | 7 | 283243 | 94416 × 10–60 | 94415 × 3–3 | 94412 × 1–1 | 68 | 633 | 0 | 0 |
| scenario runs in experiments/marl/ (not documented results) | 1 | 742 | 248 × 10–60 | 247 × 3–3 | 247 × 1–1 | 68 | 1 | 0 | 0 |
| video shadow controller (advisory) | 45 | 222 | 74 × 10–60 | 74 × 3–3 | 74 × 1–1 | 68 | 5 | 0 | 0 |

Signal settings used: default config (not recorded by the run); run config.json.

No violation in any log.

## 3. Documented runs without a signal log

| Results file | Runs | Runs with a signal log | Missing |
|---|---:|---:|---:|
| `comparison/20261007-124347/runs.csv` | 36 | 0 | 36 |
| `comparison/20261007-131523/runs.csv` | 54 | 0 | 54 |
| `comparison/20261007-193056-grid/runs.csv` | 36 | 0 | 36 |
| `day_evaluation/20261007-133053-val/runs.csv` | 77 | 0 | 77 |
| `day_evaluation/20261007-135433-test/runs.csv` | 28 | 0 | 28 |
| `day_evaluation/20261007-170357-test/runs.csv` | 35 | 0 | 35 |
| `day_evaluation/20261007-185805-grid-test/runs.csv` | 35 | 0 | 35 |
| `day_evaluation/20261009-221003-grid-test/runs.csv` | 21 | 21 | 0 |
| `day_evaluation/20261010-014635-grid-test/runs.csv` | 7 | 7 | 0 |
| `emergency/20261007-235240/runs.csv` | 280 | 0 | 280 |

28 of 609 documented runs have a per-run signal log; the others were run in the cloud or their per-run folders were not kept (git-ignored), so their signal sequences cannot be audited.

## 4. Teleports and collisions

50 result files checked (`metrics.json`, `runs.csv`); 0 record teleports or collisions. No run before this audit counted them, so teleports (vehicles SUMO removes after 300 s stuck, which can hide gridlock) and collisions cannot be ruled out for any existing result. From now on every run records `teleports`, `colliding_vehicles` and `emergency_stops` (`src/simulation/session.py`), and day evaluations write them to `runs.csv`.

## 5. What this does not show

* The logs record what the safety layer commanded. SUMO's displayed signal state was not logged; the adapter applies every change (`src/simulation/session.py`), and the end-to-end tests check the sequence on short runs.
* Video logs are the advisory shadow controller: nothing was actuated, and the real signal in the video was not observed.
* No log contains an emergency hold, so the 90 s extension is covered by unit tests only.
* Only two phase groups, permissive left turns and no pedestrian phases are modelled; the conflict check relies on the junction matrices SUMO's netconvert computed.
* SUMO checks collisions on lanes by default, not inside junctions.
