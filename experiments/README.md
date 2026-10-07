# Experiments

Every run of `python -m src.simulation.scenario_runner` writes
`experiments/<controller>/<EXP-id>/`:

| File | Content |
|---|---|
| `config.json` | experiment ID, controller, scenario, seed, duration, all parameters |
| `metrics.json` | the same plus run-level metrics |
| `timeseries.csv` | one row per simulated second: per-direction vehicles, queue, density, speed, wait |
| `signal_actions.csv` | every signal change with trigger, previous phase duration and the controller's reason |
| `tripinfo.xml` | raw SUMO per-vehicle trip output |

These per-run folders are git-ignored. `scripts/compare_controllers.py` writes
`experiments/comparison/<timestamp>/` (`runs.csv`, `summary.csv`, `summary.md`), which are committed.

All data is **synthetic / simulated** (SUMO).
