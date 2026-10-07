"""Generate the SYNTHETIC historical dataset: simulate whole days and store them in the DB.

Usage:
    python scripts/generate_history.py --weeks 5 --start 2026-03-02 --workers 4
    python scripts/generate_history.py --weeks 1 --start 2026-04-06 --replace

Each day (06:00-22:00 by default, configs/demand_profiles.yaml) is simulated
under the adaptive controller. One-minute observations per approach, signal
actions and injected incidents are written to the database
(datasets/traffic.db unless DATABASE_URL is set). Days run in parallel worker
processes; only the main process writes to the database.
"""

from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import load_config  # noqa: E402
from src.database.database import get_engine, init_db  # noqa: E402
from src.database.repository import TrafficRepository  # noqa: E402
from src.logging_config import setup_logging  # noqa: E402
from src.simulation.history import GENERATED_DIR, day_seed, prepare_any_day, store_result  # noqa: E402
from src.simulation.scenario_runner import run_simulation  # noqa: E402

CONTROLLER = "adaptive"


def run_id(network: str, day_iso: str) -> str:
    return f"HIST-{day_iso}" if network == "single" else f"HIST-{network}-{day_iso}"


def simulate_day(day_iso: str, demand_seed: int, sumo_seed_base: int, network: str = "single"):
    cfg = load_config().with_network(network)
    day = date.fromisoformat(day_iso)
    demand, spec = prepare_any_day(day, demand_seed, cfg)
    seed = day_seed(sumo_seed_base, day)
    out = GENERATED_DIR / day_iso if network == "single" else GENERATED_DIR / network / day_iso
    result = run_simulation(CONTROLLER, spec, seed=seed, cfg=cfg, output_root=out,
                            experiment_id=run_id(network, day_iso), keep_tripinfo=False, write_timeseries=False)
    return demand, spec, result, seed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--start", default="2026-03-02", help="first date (ISO); 2026-03-02 is a Monday")
    parser.add_argument("--weeks", type=int, default=5)
    parser.add_argument("--days", type=int, default=None, help="overrides --weeks")
    parser.add_argument("--demand-seed", type=int, default=2026)
    parser.add_argument("--sumo-seed", type=int, default=7)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--network", default="single", help="single or a network in configs/networks/")
    parser.add_argument("--database", default=None,
                        help="SQLAlchemy URL (default: datasets/traffic.db, or datasets/traffic_<network>.db)")
    parser.add_argument("--replace", action="store_true", help="overwrite days already in the database")
    args = parser.parse_args()

    setup_logging("WARNING")
    cfg = load_config().with_network(args.network)
    engine = get_engine(args.database, args.network)
    init_db(engine)
    repo = TrafficRepository(engine)
    for inter in cfg.intersections:
        repo.ensure_intersection(inter.id, f"Synthetic 4-arm intersection {inter.id} ({cfg.net.name}, SUMO)",
                                 {"approaches": dict(inter.approaches), "tls_id": inter.tls_id,
                                  "network": cfg.net.name})

    start = date.fromisoformat(args.start)
    n_days = args.days or args.weeks * 7
    days = [start + timedelta(days=i) for i in range(n_days)]
    existing = set(repo.runs("history")["id"]) if not args.replace else set()
    todo = [d for d in days if run_id(args.network, d.isoformat()) not in existing]
    print(f"{len(days)} days requested, {len(days) - len(todo)} already stored, simulating {len(todo)} "
          f"with {args.workers} workers")

    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(simulate_day, d.isoformat(), args.demand_seed, args.sumo_seed, args.network): d
                   for d in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            demand, spec, result, seed = fut.result()
            store_result(repo, result, spec, "history", seed, demand=demand, replace=args.replace)
            inc = ", ".join(f"{x['entry']} x{x['multiplier']}" if isinstance(x, dict) else
                            f"{x.direction.value} x{x.multiplier}" for x in demand.incidents) or "-"
            print(f"[{i}/{len(todo)}] {demand.day} {demand.day_type:<8} trips={result.metrics['completed_trips']:>6} "
                  f"wait={result.metrics['avg_waiting_time']:5.1f}s rows={len(result.minute_rows)} incidents={inc} "
                  f"({result.metrics['wall_clock_seconds']:.0f}s)", flush=True)
    print(f"Done in {time.perf_counter() - t0:.0f}s. Database: {engine.url}")


if __name__ == "__main__":
    main()
