"""FastAPI application.

Run:
    uvicorn backend.app.main:app --port 8000
then open the dashboard (frontend/, `npm run dev`) at http://localhost:3000.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Mapping

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.routes import router, ws_router
from backend.app.security import ApiAuth
from backend.app.services.data import DataService
from backend.app.services.live import LiveSimulationService
from src.config import AppConfig, load_config
from src.logging_config import setup_logging


def create_app(cfg: AppConfig | None = None, database_url: str | None = None,
               live: LiveSimulationService | None = None, network_urls: dict[str, str] | None = None,
               env: Mapping[str, str] | None = None) -> FastAPI:
    """``env`` is where the API token is read from (default: the process environment)."""
    cfg = cfg or load_config()
    setup_logging(cfg.log_level)
    auth = ApiAuth.from_config(cfg.dashboard, env)
    logging.getLogger(__name__).info("API access control", extra={"mode": auth.mode,
                                                                  "protect_reads": auth.protect_reads})

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        app.state.live.stop()                 # never leave a SUMO process behind
        app.state.live.close_subscribers()    # let open WebSocket handlers finish

    app = FastAPI(title="AI Predictive Traffic Management API", version="0.1.0",
                  description="Live SUMO simulation, forecasts, explanations and experiment results. "
                              "All data is synthetic / simulated.", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=list(cfg.dashboard.cors_origins),
                       allow_methods=["*"], allow_headers=["*"])
    app.state.cfg = cfg
    app.state.auth = auth
    app.state.data = DataService(cfg, database_url, network_urls)
    app.state.live = live or LiveSimulationService(cfg)
    app.include_router(router)
    app.include_router(ws_router)
    return app


app = create_app()
