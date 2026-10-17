# Safety audit

Generated 2026-10-17 11:20 UTC from git `22c9c55dee0a486d79a58f60f1c462ecfe15ca90`. Read-only: no simulation was run.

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
| runs of grid/runs.csv | 42 | 1603056 | 534362 × 10–60 | 534350 × 3–3 | 534344 × 1–1 | 68 | 2822 | 0 | 0 |
| runs of single/runs.csv | 84 | 849661 | 283222 × 10–60 | 283220 × 3–3 | 283219 × 1–1 | 68 | 467 | 0 | 0 |
| runs of single-scale-1.25/runs.csv | 28 | 298224 | 99408 × 10–60 | 99408 × 3–3 | 99408 × 1–1 | 68 | 167 | 0 | 0 |
| runs of single-scale-1.50/runs.csv | 28 | 271791 | 90597 × 10–60 | 90597 × 3–3 | 90597 × 1–1 | 68 | 189 | 0 | 0 |

Signal settings used: run config.json.

No violation in any log.

## 3. Documented runs without a signal log

| Results file | Runs | Runs with a signal log | Missing |
|---|---:|---:|---:|
| `grid/runs.csv` | 42 | 42 | 0 |
| `single/runs.csv` | 84 | 84 | 0 |
| `single-scale-1.25/runs.csv` | 28 | 28 | 0 |
| `single-scale-1.50/runs.csv` | 28 | 28 | 0 |

182 of 182 documented runs have a per-run signal log; the others were run in the cloud or their per-run folders were not kept (git-ignored), so their signal sequences cannot be audited.

## 4. Teleports and collisions

186 result files checked (`metrics.json`, `runs.csv`); 186 record teleports or collisions. No run before this audit counted them, so teleports (vehicles SUMO removes after 300 s stuck, which can hide gridlock) and collisions cannot be ruled out for any existing result. From now on every run records `teleports`, `colliding_vehicles` and `emergency_stops` (`src/simulation/session.py`), and day evaluations write them to `runs.csv`.

## 5. What this does not show

* The logs record what the safety layer commanded. SUMO's displayed signal state was not logged; the adapter applies every change (`src/simulation/session.py`), and the end-to-end tests check the sequence on short runs.
* Video logs are the advisory shadow controller: nothing was actuated, and the real signal in the video was not observed.
* No log contains an emergency hold, so the 90 s extension is covered by unit tests only.
* Only two phase groups, permissive left turns and no pedestrian phases are modelled; the conflict check relies on the junction matrices SUMO's netconvert computed.
* SUMO checks collisions on lanes by default, not inside junctions.
