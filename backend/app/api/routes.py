"""REST and WebSocket endpoints (spec sections 51-52)."""

from __future__ import annotations

import asyncio
import importlib.util
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request, WebSocket, WebSocketDisconnect

from backend.app.schemas import Message, RunRequest, RunStatus, SpeedRequest
from src.simulation.scenario_runner import CONTROLLERS

router = APIRouter(prefix="/api")
ws_router = APIRouter()


def _live(request: Request):
    return request.app.state.live


def _data(request: Request):
    return request.app.state.data


def controller_availability(request: Request) -> list[dict[str, Any]]:
    """Which controllers can run here (some need trained models or optional packages)."""
    cfg = request.app.state.cfg
    out = []
    has_forecaster = any(cfg.prediction.models_dir.glob("*/model.joblib"))
    has_rl = importlib.util.find_spec("stable_baselines3") is not None
    for name in CONTROLLERS:
        available, reason = True, ""
        if name in ("predictive", "rl_pred") and not has_forecaster:
            available, reason = False, "needs a trained prediction model (python -m src.prediction.train)"
        if name in ("rl", "rl_pred"):
            prefix = "ppo_pred_v" if name == "rl_pred" else "ppo_v"
            if not has_rl:
                available, reason = False, "needs pip install -r requirements-rl.txt"
            elif not [p for p in cfg.rl.models_dir.glob(f"{prefix}*/model.zip")
                      if p.parent.name[len(prefix):].isdigit()]:
                available, reason = False, "needs a trained policy (python -m src.control.rl.train)"
        out.append({"name": name, "available": available, "reason": reason})
    return out


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/intersections")
def intersections(request: Request) -> list[dict[str, Any]]:
    return _data(request).intersections()


@router.get("/intersections/{intersection_id}")
def intersection(intersection_id: str, request: Request) -> dict[str, Any]:
    for i in _data(request).intersections():
        if i["id"] == intersection_id:
            return i
    raise HTTPException(404, f"Unknown intersection {intersection_id}")


@router.get("/traffic/current")
def traffic_current(request: Request) -> dict[str, Any]:
    live = _live(request)
    if live.latest is None:
        raise HTTPException(404, "No live simulation data yet; start one with POST /api/simulations/run")
    return live.latest


@router.get("/traffic/recent")
def traffic_recent(request: Request, seconds: int = Query(300, ge=1, le=3600)) -> list[dict[str, Any]]:
    return list(_live(request).history)[-seconds:]


@router.get("/traffic/history")
def traffic_history(request: Request, run: str | None = None) -> dict[str, Any]:
    data = _data(request)
    if run is None:
        return {"days": data.history_days()}
    try:
        return data.history(run)
    except KeyError:
        raise HTTPException(404, f"No stored observations for run {run}") from None


@router.get("/predictions")
def predictions(request: Request) -> dict[str, Any]:
    latest = _live(request).latest or {}
    return {"prediction": latest.get("prediction"), "alerts": latest.get("alerts", [])}


@router.get("/signals")
def signals(request: Request) -> dict[str, Any]:
    live = _live(request)
    latest = live.latest or {}
    return {"signal": latest.get("signal"), "decision": latest.get("decision"),
            "recent_actions": list(live.recent_actions)}


@router.get("/metrics")
def metrics(request: Request) -> dict[str, Any]:
    latest = _live(request).latest or {}
    return {"metrics": latest.get("metrics", {}), "sim_time": latest.get("sim_time")}


@router.get("/simulations")
def simulations(request: Request) -> dict[str, Any]:
    data = _data(request)
    return {"status": RunStatus(**_status(request)).model_dump(), "scenarios": data.scenarios(),
            "days": data.history_days(), "controllers": controller_availability(request)}


def _status(request: Request) -> dict[str, Any]:
    allowed = RunStatus.model_fields.keys()
    return {k: v for k, v in _live(request).status.items() if k in allowed}


@router.post("/simulations/run", response_model=RunStatus)
def run_simulation(body: RunRequest, request: Request) -> dict[str, Any]:
    names = {c["name"]: c for c in controller_availability(request)}
    if body.controller not in names:
        raise HTTPException(422, f"Unknown controller {body.controller}")
    if not names[body.controller]["available"]:
        raise HTTPException(409, f"{body.controller} is not available: {names[body.controller]['reason']}")
    _live(request).start(body)
    return _status(request)


@router.post("/simulations/stop", response_model=RunStatus)
def stop_simulation(request: Request) -> dict[str, Any]:
    live = _live(request)
    live.stop()
    return _status(request)


@router.post("/simulations/speed", response_model=Message)
def set_speed(body: SpeedRequest, request: Request) -> Message:
    _live(request).set_speed(body.speed)
    return Message(detail=f"speed set to {body.speed:g}x")


@router.post("/controllers/{controller}/activate", response_model=Message)
def activate_controller(controller: str, request: Request) -> Message:
    names = {c["name"]: c for c in controller_availability(request)}
    if controller not in names:
        raise HTTPException(404, f"Unknown controller {controller}")
    if not names[controller]["available"]:
        raise HTTPException(409, f"{controller} is not available: {names[controller]['reason']}")
    try:
        _live(request).activate_controller(controller)
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from None
    return Message(detail=f"{controller} will take over at the next simulation step; "
                          "the safety layer keeps the current phase timing")


@router.get("/experiments")
def experiments(request: Request) -> dict[str, Any]:
    return _data(request).experiments()


@router.get("/models")
def models(request: Request) -> dict[str, Any]:
    return _data(request).models()


@ws_router.websocket("/ws/live")
async def live_feed(websocket: WebSocket) -> None:
    """Pushes a snapshot message (≈10/s at most) and a status message when a run ends.

    The handler also watches the socket, so a client that disconnects while no
    simulation is publishing is noticed immediately (no leaked subscribers), and
    it ends when the service closes its subscribers on shutdown.
    """
    await websocket.accept()
    live = websocket.app.state.live
    queue = live.subscribe()
    disconnected = asyncio.create_task(_wait_for_disconnect(websocket))
    try:
        await websocket.send_json({"type": "status", "status": dict(live.status)})
        if live.latest is not None:
            await websocket.send_json(live.latest)
        while True:
            next_message = asyncio.create_task(queue.get())
            done, _ = await asyncio.wait({next_message, disconnected}, return_when=asyncio.FIRST_COMPLETED)
            if disconnected in done:
                next_message.cancel()
                break
            message = next_message.result()
            if message is None:   # service shutting down
                await websocket.close()
                break
            await websocket.send_json(message)
    except (WebSocketDisconnect, asyncio.CancelledError, RuntimeError):
        pass
    finally:
        disconnected.cancel()
        live.unsubscribe(queue)


async def _wait_for_disconnect(websocket: WebSocket) -> None:
    """Consume client messages until the client goes away (clients send nothing meaningful)."""
    try:
        while True:
            await websocket.receive_text()
    except (WebSocketDisconnect, RuntimeError):
        return
