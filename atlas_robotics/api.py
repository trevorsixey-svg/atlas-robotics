"""FastAPI service exposing the ATLAS ROBOTICS simulation."""

from __future__ import annotations

import os
import threading

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from atlas_robotics.simulation import SCENARIOS, RoboticsSimulation

app = FastAPI(
    title="ATLAS ROBOTICS API",
    description="Physics-based mobile robotics simulation, A* navigation and LiDAR telemetry.",
    version="0.1.0",
)

origins = [
    origin.strip()
    for origin in os.getenv("ATLAS_CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

simulation_lock = threading.RLock()
simulation = RoboticsSimulation()


class GoalRequest(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    x: float = Field(ge=-4.7, le=4.7)
    y: float = Field(ge=-4.7, le=4.7)


class StepRequest(BaseModel):
    steps: int = Field(default=120, ge=1, le=1000)


class ResetRequest(BaseModel):
    scenario: str = Field(default="warehouse", min_length=1, max_length=40)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "atlas-robotics-engine", "mode": "pybullet-direct"}


@app.get("/api/scenarios")
def scenarios() -> list[dict[str, str]]:
    return [{"id": key, "name": key.replace("-", " ").title()} for key in SCENARIOS]


@app.get("/api/state")
def get_state() -> dict:
    with simulation_lock:
        return simulation.state().to_dict()


@app.post("/api/goal")
def set_goal(request: GoalRequest) -> dict:
    with simulation_lock:
        try:
            path = simulation.set_goal(request.x, request.y)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return {
            "status": "navigating",
            "waypoints": len(path),
            "path": [{"x": x, "y": y} for x, y in path],
        }


@app.post("/api/step")
def step_simulation(request: StepRequest) -> dict:
    with simulation_lock:
        try:
            simulation.step(request.steps)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return simulation.state().to_dict()


@app.post("/api/reset")
def reset_simulation(request: ResetRequest) -> dict:
    with simulation_lock:
        if request.scenario not in SCENARIOS:
            raise HTTPException(
                status_code=404,
                detail=f"Unknown scenario. Available: {', '.join(SCENARIOS)}",
            )
        simulation.reset(request.scenario)
        return simulation.state().to_dict()
