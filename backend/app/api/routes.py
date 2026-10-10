"""REST and WebSocket endpoints (spec sections 51-52)."""

from __future__ import annotations

import asyncio
import importlib.util
import json
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, WebSocket, WebSocketDisconnect, status

from backend.app.schemas import EmergencyRegisterRequest, Message, RunRequest, RunStatus, SpeedRequest
from backend.app.security import require_read, require_write
from src.errors import ConfigurationError
from src.simulation.scenario_runner import CONTROLLERS

# Reads are open unless dashboard.protect_reads; actions need a token or a local client (backend/app/security.py).
router = APIRouter(prefix="/api", dependencies=[Depends(require_read)])
WRITE = [Depends(require_write)]
ws_router = APIRouter()


def _live(request: Request):
    return request.app.state.live


def _data(request: Request):
    return request.app.state.data


def _network(request: Request, network: str) -> str:
    """Validated network name (404 for an unknown one)."""
    try:
        _data(request).network_cfg(network)
    except ConfigurationError as exc:
        raise HTTPException(404, str(exc)) from None
    return network


def _has_grid_policy(models_dir, network: str) -> bool:
    """A shared multi-agent policy (ppo_grid_v<N>) trained on ``network``."""
    for p in models_dir.glob("ppo_grid_v*/metadata.json"):
        try:
            if (p.parent.name[len("ppo_grid_v"):].isdigit() and (p.parent / "model.zip").is_file()
                    and json.loads(p.read_text(encoding="utf-8")).get("network") == network):
                return True
        except (OSError, ValueError):
            continue
    return False


def controller_availability(request: Request, network: str = "single") -> list[dict[str, Any]]:
    """Which controllers can run on this network here (some need trained models or optional packages)."""
    cfg = request.app.state.cfg
    out = []
    has_forecaster = _data(request).forecaster_available(network)
    has_rl = importlib.util.find_spec("stable_baselines3") is not None
    train_hint = "python -m src.prediction.train" + ("" if network == "single" else f" --network {network}")
    for name in CONTROLLERS:
        available, reason = True, ""
        if name in ("predictive", "rl_pred") and not has_forecaster:
            available, reason = False, f"needs a trained prediction model ({train_hint})"
        if name in ("rl", "rl_pred") and network != "single":
            available, reason = False, "RL policies are trained for the single intersection only"
        elif name in ("rl", "rl_pred"):
            prefix = "ppo_pred_v" if name == "rl_pred" else "ppo_v"
            if not has_rl:
                available, reason = False, "needs pip install -r requirements-rl.txt"
            elif not [p for p in cfg.rl.models_dir.glob(f"{prefix}*/model.zip")
                      if p.parent.name[len(prefix):].isdigit()]:
                available, reason = False, "needs a trained policy (python -m src.control.rl.train)"
        if name == "marl":
            if network == "single":
                available, reason = False, "multi-agent RL needs a multi-intersection network"
            elif not has_rl:
                available, reason = False, "needs pip install -r requirements-rl.txt"
            elif not _has_grid_policy(cfg.rl.models_dir, network):
                available, reason = False, ("needs a trained policy (python -m src.control.rl.train --variant ppo_grid "
                                            f"--network {network})")
        out.append({"name": name, "available": available, "reason": reason})
    return out


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/networks")
def networks(request: Request) -> dict[str, Any]:
    return {"networks": _data(request).networks()}


@router.get("/network")
def network(request: Request, name: str = "single") -> dict[str, Any]:
    """Topology of a network (junction and entry positions, internal links) for drawing it."""
    return _data(request).network(_network(request, name))


@router.get("/intersections")
def intersections(request: Request, network: str = "single") -> list[dict[str, Any]]:
    return _data(request).intersections(_network(request, network))


@router.get("/intersections/{intersection_id}")
def intersection(intersection_id: str, request: Request, network: str = "single") -> dict[str, Any]:
    for i in _data(request).intersections(_network(request, network)):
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
def traffic_history(request: Request, run: str | None = None, network: str = "single",
                    intersection: str | None = None) -> dict[str, Any]:
    data = _data(request)
    network = _network(request, network)
    if run is None:
        return {"days": data.history_days(network)}
    try:
        return data.history(run, network, intersection)
    except KeyError as exc:
        raise HTTPException(404, f"No stored observations for run {run} ({exc.args[0]})") from None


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
def simulations(request: Request, network: str = "single") -> dict[str, Any]:
    """Run status plus what can be started on ``network``: scenarios, stored days, controllers."""
    data = _data(request)
    network = _network(request, network)
    return {"status": RunStatus(**_status(request)).model_dump(), "network": network,
            "networks": data.networks(), "intersections": data.network_cfg(network).net.ids,
            "scenarios": data.scenarios(network), "days": data.history_days(network),
            "controllers": controller_availability(request, network),
            "emergency": data.emergency_options(network)}


def _status(request: Request) -> dict[str, Any]:
    allowed = RunStatus.model_fields.keys()
    return {k: v for k, v in _live(request).status.items() if k in allowed}


@router.post("/simulations/run", response_model=RunStatus, dependencies=WRITE)
def run_simulation(body: RunRequest, request: Request) -> dict[str, Any]:
    try:
        _data(request).network_cfg(body.network)
    except ConfigurationError as exc:
        raise HTTPException(422, str(exc)) from None
    if body.scenario and body.scenario not in {s["name"] for s in _data(request).scenarios(body.network)}:
        raise HTTPException(422, f"Unknown scenario {body.scenario} for network {body.network}")
    names = {c["name"]: c for c in controller_availability(request, body.network)}
    if body.controller not in names:
        raise HTTPException(422, f"Unknown controller {body.controller}")
    if not names[body.controller]["available"]:
        raise HTTPException(409, f"{body.controller} is not available: {names[body.controller]['reason']}")
    _live(request).start(body)
    return _status(request)


@router.post("/simulations/stop", response_model=RunStatus, dependencies=WRITE)
def stop_simulation(request: Request) -> dict[str, Any]:
    live = _live(request)
    live.stop()
    return _status(request)


@router.post("/simulations/speed", response_model=Message, dependencies=WRITE)
def set_speed(body: SpeedRequest, request: Request) -> Message:
    _live(request).set_speed(body.speed)
    return Message(detail=f"speed set to {body.speed:g}x")


@router.post("/controllers/{controller}/activate", response_model=Message, dependencies=WRITE)
def activate_controller(controller: str, request: Request) -> Message:
    names = {c["name"]: c for c in controller_availability(request, _live(request).status.get("network") or "single")}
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


# ----------------------------------------------------------------- emergency
def _emergency(request: Request):
    manager = _live(request).emergency
    if manager is None:
        raise HTTPException(404, "No simulation has run yet; start one with POST /api/simulations/run")
    return manager


@router.get("/emergency/active")
def emergency_active(request: Request) -> dict[str, Any]:
    """Emergency vehicles with an unfinished green corridor in the live run."""
    latest = (_live(request).latest or {}).get("emergency") or {"vehicles": []}
    active = [v for v in latest["vehicles"] if v["corridor"]["state"] not in ("COMPLETED", "CANCELLED")]
    return {"vehicles": active, "priority_enabled": latest.get("priority_enabled")}


@router.get("/emergency/vehicles")
def emergency_vehicles(request: Request) -> dict[str, Any]:
    manager = _emergency(request)
    return {"vehicles": [{**v.to_dict(), "corridor_state": manager.corridors[v.id].state.value}
                         for v in manager.vehicles.values()]}


@router.get("/emergency/events")
def emergency_events(request: Request, limit: int = Query(100, ge=1, le=1000)) -> dict[str, Any]:
    events = _emergency(request).events
    return {"events": [e.to_dict() for e in events[-limit:]]}


@router.get("/emergency/corridors")
def emergency_corridors(request: Request) -> dict[str, Any]:
    return {"corridors": [c.to_dict() for c in _emergency(request).corridors.values()]}


@router.post("/emergency/register", response_model=Message, dependencies=WRITE)
def emergency_register(body: EmergencyRegisterRequest, request: Request) -> Message:
    """Dispatch an emergency vehicle into the running simulation. It is then detected, planned and
    prioritised like any other; no endpoint sets a signal directly."""
    live = _live(request)
    if body.type not in request.app.state.cfg.emergency.priority:
        raise HTTPException(422, f"Unknown emergency vehicle type {body.type}")
    try:
        result = live.dispatch_emergency(body.type, body.origin, body.destination, body.vehicle_id)
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from None
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    return Message(detail=f"{body.type} {result['vehicle_id']} dispatched from {body.origin} to {body.destination}",
                   data=result)


@router.get("/emergency/{vehicle_id}")
def emergency_vehicle(vehicle_id: str, request: Request) -> dict[str, Any]:
    manager = _emergency(request)
    vehicle = manager.vehicles.get(vehicle_id)
    if vehicle is None:
        raise HTTPException(404, f"Unknown emergency vehicle {vehicle_id}")
    return {"vehicle": vehicle.to_dict(), "corridor": manager.corridors[vehicle_id].to_dict(),
            "events": [e.to_dict() for e in manager.events if e.vehicle_id == vehicle_id]}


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
    if not websocket.app.state.auth.websocket_allowed(websocket):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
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
