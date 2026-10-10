# Setup

## Windows (target environment)

1. **Install SUMO** with the official Windows installer:
   <https://sumo.dlr.de/docs/Downloads.php>. The installer sets `SUMO_HOME`
   (typically `C:\Program Files (x86)\Eclipse\Sumo`). Open a new terminal afterwards.
2. **Install Python 3.11+** and **Git**.
3. Verify:

   ```powershell
   sumo --version
   sumo-gui --version
   python --version
   echo $env:SUMO_HOME
   ```

4. Create a virtual environment and install dependencies:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   pip install pytest
   ```

   (`requirements-dev.txt` also installs `eclipse-sumo`, which bundles SUMO
   binaries; on Windows this is optional if SUMO is already installed.)

   To get exactly the versions behind the documented results, add the constraints file to every
   install: `pip install -r requirements.txt -c requirements-lock.txt` (likewise for the dev, RL and
   vision requirements). It pins what is installed and installs nothing by itself.

   If `PYTHONPATH` points at a system SUMO's `tools` folder (the Windows installer can set it),
   `traci` and `sumolib` are imported from that SUMO, not from the pip packages. Check with
   `python -c "import traci; print(traci.__file__)"`.

Optional reinforcement-learning extras (milestone 3):

```powershell
pip install -r requirements-rl.txt   # gymnasium, stable-baselines3, torch (CPU build on Windows)
```

Optional vision extras (milestone 4, `docs/vision.md`):

```powershell
pip install -r requirements-vision.txt   # ultralytics (YOLO + ByteTrack), OpenCV
```

Dashboard (needs Node.js 20+):

```powershell
uvicorn backend.app.main:app --port 8000     # terminal 1, repository root
cd frontend; npm install; npm run dev        # terminal 2 -> http://localhost:3000
```

## Linux / CI

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt   # includes eclipse-sumo (sumo, sumo-gui, netconvert)
```

## SUMO lookup order

`configs/default.yaml: sumo.home` → `SUMO_HOME` env var → `eclipse-sumo` pip
package → `sumo` on `PATH`. If none is found, a `SumoNotFoundError` explains
how to install it.

## Regenerating SUMO files

The network, signal program and scenario route files are committed, so this is
only needed after editing `sumo/networks/*.nod.xml|*.edg.xml` or `configs/scenarios.yaml`:

```powershell
python scripts/build_network.py
python scripts/generate_scenarios.py
# 2x2 grid (configs/networks/grid.yaml, sumo/networks/grid.*.xml)
python scripts/build_network.py --network grid
python scripts/generate_scenarios.py --network grid
```

## Running

```powershell
# Standalone SUMO with the static fixed-time program (no Python control)
sumo-gui -c sumo\configurations\simulation.sumocfg

# Python-controlled (watch the phases change in the GUI)
python -m src.simulation.scenario_runner --controller adaptive --scenario morning_peak --gui
python -m src.simulation.scenario_runner --controller fixed --scenario morning_peak --gui

# Headless experiment
python -m src.simulation.scenario_runner --controller adaptive --scenario abnormal --seed 7

# Full comparison (all scenarios, seeds 1..3)
python scripts/compare_controllers.py --seeds 3

# 2x2 grid: one controller per junction; fixed_coordinated adds green-wave offsets
python -m src.simulation.scenario_runner --network grid --controller fixed_coordinated --scenario grid_peak --gui
python -m src.simulation.scenario_runner --network grid --controller adaptive --scenario grid_corridor_surge
```

In SUMO-GUI, press the green ▶ button if the simulation does not start, and use
the delay slider to slow it down.

## Tests

```powershell
python -m pytest
```

Tests marked `sumo` (integration and end-to-end) are skipped automatically when
SUMO cannot be found.
