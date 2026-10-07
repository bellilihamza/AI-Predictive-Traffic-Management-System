"""Pydantic request/response models of the API."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class RunRequest(BaseModel):
    """Start a live simulation: either a named scenario or a synthetic day."""

    controller: str = Field("adaptive", description="fixed | fixed_tuned | fixed_coordinated | adaptive | predictive "
                                                    "| rl | rl_pred")
    network: str = Field("single", description="single or a network in configs/networks/ (e.g. grid)")
    scenario: str | None = Field(None, description="named scenario of the network (configs/scenarios.yaml for "
                                                  "single, configs/networks/<name>.yaml otherwise)")
    day: str | None = Field(None, description="synthetic day (ISO date), 06:00-22:00")
    start_time: str | None = Field(None, description="for a day: clock time to start at, e.g. '07:00'")
    duration: float | None = Field(None, gt=0, description="for a scenario: demand period in seconds")
    seed: int = 42
    speed: float = Field(10.0, ge=0, description="simulated seconds per wall-clock second; 0 = as fast as possible")
    gui: bool = Field(False, description="also open sumo-gui (local machine only)")

    @model_validator(mode="after")
    def _one_source(self) -> "RunRequest":
        if (self.scenario is None) == (self.day is None):
            raise ValueError("give exactly one of 'scenario' or 'day'")
        return self


class SpeedRequest(BaseModel):
    speed: float = Field(..., ge=0)


class RunStatus(BaseModel):
    status: Literal["idle", "starting", "running", "finished", "stopped", "error"]
    run_id: str | None = None
    controller: str | None = None
    source: str | None = None
    seed: int | None = None
    speed: float | None = None
    network: str | None = None
    sim_time: float | None = None
    timestamp: str | None = None
    error: str | None = None
    prediction_model: str | None = None


class Message(BaseModel):
    ok: bool = True
    detail: str = ""
    data: dict[str, Any] | None = None
