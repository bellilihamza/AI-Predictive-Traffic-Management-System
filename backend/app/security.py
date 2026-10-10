"""Access control for the API (docs/api.md, "Access control").

* With a token (the env var named by ``dashboard.api_token_env``, at least 16 characters), every
  action needs ``Authorization: Bearer <token>``; reads too when ``dashboard.protect_reads``.
* Without a token, actions are accepted only from this machine (loopback clients), so a local
  dashboard keeps working and remote control is off by default.

Actions are the requests that change the simulation: start / stop a run, change its speed, switch
the controller, register an emergency vehicle. ``/api/health`` is always open. The token is never
logged. It travels in clear text over plain HTTP: put the API behind HTTPS before exposing it.
"""

from __future__ import annotations

import logging
import os
import secrets
from dataclasses import dataclass
from typing import Mapping

from fastapi import HTTPException, Request, WebSocket

from src.config import DashboardConfig
from src.errors import ConfigurationError

logger = logging.getLogger(__name__)

MIN_TOKEN_LENGTH = 16
LOOPBACK = frozenset({"127.0.0.1", "::1", "localhost"})
OPEN_PATHS = frozenset({"/api/health"})


@dataclass(frozen=True)
class ApiAuth:
    token: str | None
    protect_reads: bool = False

    @classmethod
    def from_config(cls, dashboard: DashboardConfig, env: Mapping[str, str] | None = None) -> "ApiAuth":
        env = os.environ if env is None else env
        token = (env.get(dashboard.api_token_env) or "").strip() or None
        if token is not None and len(token) < MIN_TOKEN_LENGTH:
            raise ConfigurationError(f"{dashboard.api_token_env} must be at least {MIN_TOKEN_LENGTH} characters")
        return cls(token, dashboard.protect_reads)

    @property
    def mode(self) -> str:
        return "token" if self.token else "local-only"

    def _allowed(self, host: str | None, supplied: str | None, write: bool) -> tuple[bool, int, str]:
        needs_check = write or self.protect_reads
        if not needs_check:
            return True, 200, ""
        if self.token is None:
            if host in LOOPBACK:
                return True, 200, ""
            return False, 403, ("This action is only accepted from the server's own machine. To control it remotely, "
                                "set an API token on the server and send it as a Bearer token.")
        if supplied and secrets.compare_digest(supplied.encode(), self.token.encode()):
            return True, 200, ""
        return False, 401, "Missing or wrong API token (Authorization: Bearer <token>)."

    def check(self, request: Request, write: bool) -> None:
        if request.url.path in OPEN_PATHS:
            return
        header = request.headers.get("authorization", "")
        supplied = header[7:].strip() if header[:7].lower() == "bearer " else None
        host = request.client.host if request.client else None
        ok, status, reason = self._allowed(host, supplied, write)
        if not ok:
            logger.warning("API request refused", extra={"path": request.url.path, "client": host, "status": status})
            raise HTTPException(status, reason, headers={"WWW-Authenticate": "Bearer"} if status == 401 else None)

    def websocket_allowed(self, websocket: WebSocket) -> bool:
        """Browsers cannot set headers on a WebSocket, so the token comes as ``?token=`` there."""
        host = websocket.client.host if websocket.client else None
        ok, _, _ = self._allowed(host, websocket.query_params.get("token"), write=False)
        if not ok:
            logger.warning("WebSocket refused", extra={"client": host})
        return ok


def require_read(request: Request) -> None:
    request.app.state.auth.check(request, write=False)


def require_write(request: Request) -> None:
    request.app.state.auth.check(request, write=True)
