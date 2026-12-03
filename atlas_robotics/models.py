"""Typed data models shared by the simulator and API."""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Obstacle:
    id: str
    x: float
    y: float
    width: float
    depth: float
    height: float = 0.8

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class LidarRay:
    angle: float
    distance: float
    max_range: float

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


@dataclass
class RobotPose:
    x: float
    y: float
    yaw: float
    z: float = 0.0

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


@dataclass
class SimulationState:
    scenario: str
    status: str
    robot: RobotPose
    goal: tuple[float, float] | None
    path: list[tuple[float, float]]
    obstacles: list[Obstacle]
    lidar: list[LidarRay]
    simulation_time: float
    collisions: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "scenario": self.scenario,
            "status": self.status,
            "robot": self.robot.to_dict(),
            "goal": {"x": self.goal[0], "y": self.goal[1]} if self.goal else None,
            "path": [{"x": x, "y": y} for x, y in self.path],
            "obstacles": [obstacle.to_dict() for obstacle in self.obstacles],
            "lidar": [ray.to_dict() for ray in self.lidar],
            "simulation_time": round(self.simulation_time, 3),
            "collisions": self.collisions,
        }
