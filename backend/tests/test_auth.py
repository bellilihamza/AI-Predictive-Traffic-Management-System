"""API access control (backend/app/security.py): token for actions, local-only without a token."""

from __future__ import annotations

import logging
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from backend.app.main import create_app
from src.config import load_config
from src.errors import ConfigurationError

TOKEN = "s3cret-token-for-tests-0123"
LOCAL, REMOTE = ("127.0.0.1", 50000), ("203.0.113.7", 50000)


def make_client(tmp_path, env, client=REMOTE, protect_reads=False) -> TestClient:
    cfg = load_config(env={})
    cfg = replace(cfg, dashboard=replace(cfg.dashboard, protect_reads=protect_reads))
    app = create_app(cfg, database_url=f"sqlite:///{tmp_path / 'api.db'}", env=env)
    return TestClient(app, client=client)


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_without_a_token_actions_are_local_only(tmp_path):
    with make_client(tmp_path, env={}) as remote:
        assert remote.get("/api/networks").status_code == 200               # reads stay open
        r = remote.post("/api/simulations/stop")
        assert r.status_code == 403 and "server's own machine" in r.json()["detail"]
        assert remote.post("/api/simulations/speed", json={"speed": 5}).status_code == 403
        assert remote.post("/api/controllers/adaptive/activate").status_code == 403
        assert remote.post("/api/emergency/register",
                           json={"type": "police", "origin": "west", "destination": "east"}).status_code == 403
    with make_client(tmp_path, env={}, client=LOCAL) as local:
        assert local.post("/api/simulations/stop").status_code == 200


def test_with_a_token_every_action_needs_it(tmp_path, caplog):
    env = {"TRAFFIC_API_TOKEN": TOKEN}
    for client in (REMOTE, LOCAL):                                          # local clients too
        with make_client(tmp_path, env=env, client=client) as c:
            r = c.post("/api/simulations/stop")
            assert r.status_code == 401 and r.headers["www-authenticate"] == "Bearer"
            assert c.post("/api/simulations/stop", headers=bearer("wrong-token-0123456789")).status_code == 401
            assert c.post("/api/simulations/stop", headers={"Authorization": TOKEN}).status_code == 401  # no scheme
            assert c.post("/api/simulations/stop", headers=bearer(TOKEN)).status_code == 200
            assert c.get("/api/networks").status_code == 200                # reads open unless protect_reads
    with caplog.at_level(logging.WARNING):
        with make_client(tmp_path, env=env) as c:
            c.post("/api/simulations/stop", headers=bearer("wrong-token-0123456789"))
    assert "API request refused" in caplog.text and TOKEN not in caplog.text and "wrong-token" not in caplog.text


def test_protect_reads(tmp_path):
    with make_client(tmp_path, env={"TRAFFIC_API_TOKEN": TOKEN}, protect_reads=True) as c:
        assert c.get("/api/health").status_code == 200                      # always open
        assert c.get("/api/networks").status_code == 401
        assert c.get("/api/networks", headers=bearer(TOKEN)).status_code == 200
        with pytest.raises(WebSocketDisconnect):
            with c.websocket_connect("/ws/live") as ws:
                ws.receive_json()
        with c.websocket_connect(f"/ws/live?token={TOKEN}") as ws:
            assert ws.receive_json()["type"] == "status"
    with make_client(tmp_path, env={}, protect_reads=True) as remote:       # no token: reads local-only too
        assert remote.get("/api/networks").status_code == 403
    with make_client(tmp_path, env={}, client=LOCAL, protect_reads=True) as local:
        assert local.get("/api/networks").status_code == 200


def test_short_tokens_are_refused(tmp_path):
    with pytest.raises(ConfigurationError, match="at least 16"):
        make_client(tmp_path, env={"TRAFFIC_API_TOKEN": "short"})
    with make_client(tmp_path, env={"TRAFFIC_API_TOKEN": "   "}, client=LOCAL) as c:   # blank = no token
        assert c.post("/api/simulations/stop").status_code == 200
