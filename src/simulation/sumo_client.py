"""SUMO process management: locating binaries, starting and closing TraCI.

This module and :mod:`src.simulation.traci_adapter` are the only places that
import ``traci`` (spec rule 3).
"""

from __future__ import annotations

import contextlib
import io
import logging
import os
import shutil
import sys
from pathlib import Path
from typing import Sequence

from src.errors import SumoConnectionError, SumoNotFoundError

logger = logging.getLogger(__name__)

_EXE = ".exe" if sys.platform.startswith("win") else ""


def find_sumo_home(configured_home: str = "") -> Path | None:
    """Return the SUMO installation directory, or None if not found.

    Search order: explicit config value, ``SUMO_HOME`` env var, the ``sumo``
    pip package (``eclipse-sumo``), then the directory of ``sumo`` on PATH.
    """
    candidates: list[Path] = []
    if configured_home:
        candidates.append(Path(configured_home))
    if os.environ.get("SUMO_HOME"):
        candidates.append(Path(os.environ["SUMO_HOME"]))
    try:
        import sumo  # type: ignore[import-not-found]  # eclipse-sumo wheel

        candidates.append(Path(sumo.SUMO_HOME))
    except ImportError:
        pass
    on_path = shutil.which("sumo")
    if on_path:
        candidates.append(Path(on_path).resolve().parent.parent)

    for home in candidates:
        if (home / "bin" / f"sumo{_EXE}").is_file():
            return home
    return None


def find_binary(name: str, configured_home: str = "") -> str:
    """Absolute path of a SUMO tool (``sumo``, ``sumo-gui``, ``netconvert`` ...)."""
    home = find_sumo_home(configured_home)
    if home is not None:
        candidate = home / "bin" / f"{name}{_EXE}"
        if candidate.is_file():
            return str(candidate)
    on_path = shutil.which(name)
    if on_path:
        return on_path
    raise SumoNotFoundError(
        f"Could not find SUMO binary '{name}'. Install SUMO (https://sumo.dlr.de/docs/Downloads.php) "
        "and set SUMO_HOME, or `pip install eclipse-sumo`."
    )


def sumo_available(configured_home: str = "") -> bool:
    try:
        find_binary("sumo", configured_home)
        return True
    except SumoNotFoundError:
        return False


class SumoClient:
    """Owns one SUMO process and its TraCI connection.

    Use as a context manager so SUMO is always closed, even on errors::

        with SumoClient(cmd_args) as client:
            client.step()
    """

    _instances = 0

    def __init__(
        self,
        args: Sequence[str],
        *,
        gui: bool = False,
        sumo_home: str = "",
        port: int | None = None,
    ) -> None:
        self.binary = find_binary("sumo-gui" if gui else "sumo", sumo_home)
        self.args = list(args)
        self.port = port
        SumoClient._instances += 1
        self.label = f"sim{SumoClient._instances}"
        self._conn = None

    @property
    def connection(self):
        if self._conn is None:
            raise SumoConnectionError("SUMO is not running; call start() first")
        return self._conn

    def start(self) -> "SumoClient":
        import traci  # local import keeps the rest of the project importable without SUMO

        cmd = [self.binary, *self.args]
        logger.info("SUMO starting", extra={"cmd": " ".join(cmd)})
        captured = io.StringIO()
        try:
            # traci prints connection retries to stdout; keep stdout clean for CLI output.
            with contextlib.redirect_stdout(captured):
                traci.start(cmd, port=self.port, label=self.label)
        except Exception as exc:  # traci raises a range of exception types
            raise SumoConnectionError(f"Failed to start SUMO via TraCI: {exc}") from exc
        finally:
            if captured.getvalue().strip():
                logger.debug("traci output", extra={"output": captured.getvalue().strip()})
        self._conn = traci.getConnection(self.label)
        logger.info("SUMO started", extra={"label": self.label})
        return self

    def step(self) -> None:
        import traci

        try:
            self.connection.simulationStep()
        except traci.exceptions.FatalTraCIError as exc:
            self._conn = None
            raise SumoConnectionError(f"SUMO connection lost: {exc}") from exc

    def close(self) -> None:
        if self._conn is None:
            return
        try:
            self._conn.close()
            logger.info("SUMO closed", extra={"label": self.label})
        except Exception as exc:
            logger.warning("Error while closing SUMO", extra={"error": str(exc)})
        finally:
            self._conn = None

    def __enter__(self) -> "SumoClient":
        return self.start()

    def __exit__(self, *exc_info) -> None:
        self.close()
