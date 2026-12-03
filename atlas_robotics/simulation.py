"""PyBullet DIRECT simulation for a differential-drive mobile robot."""

from __future__ import annotations

import math
from pathlib import Path

import pybullet as bullet
import pybullet_data

from atlas_robotics.models import LidarRay, Obstacle, RobotPose, SimulationState
from atlas_robotics.planning import plan_path

TIME_STEP = 1.0 / 120.0
MAX_LIDAR_RANGE = 4.0
LIDAR_RAYS = 48
WHEEL_RADIUS = 0.075
WHEEL_BASE = 0.31
ROBOT_RADIUS = 0.22
MAX_LINEAR_SPEED = 0.65
MAX_ANGULAR_SPEED = 1.5

SCENARIOS: dict[str, list[Obstacle]] = {
    "warehouse": [
        Obstacle("shelf-west", -1.55, 0.65, 1.65, 0.48, 0.85),
        Obstacle("shelf-centre", 0.55, 1.45, 0.52, 1.75, 0.85),
        Obstacle("crate-east", 2.45, -1.35, 0.90, 0.90, 0.65),
        Obstacle("barrier-south", -2.35, -1.90, 1.35, 0.34, 0.72),
        Obstacle("workbench", 2.55, 2.35, 1.25, 0.52, 0.78),
    ],
    "obstacle-course": [
        Obstacle("gate-west", -1.75, 0.0, 0.45, 2.5, 0.75),
        Obstacle("gate-centre", 0.15, 1.45, 2.8, 0.42, 0.75),
        Obstacle("gate-east", 1.95, -0.55, 0.45, 2.4, 0.75),
        Obstacle("block-south", -0.65, -2.25, 1.6, 0.5, 0.75),
    ],
}


class RoboticsSimulation:
    """A headless PyBullet world with A* navigation and 2D LiDAR."""

    def __init__(self, scenario: str = "warehouse") -> None:
        self.client = -1
        self.scenario = ""
        self.obstacles: list[Obstacle] = []
        self.obstacle_bodies: list[int] = []
        self.robot_id = -1
        self.wheel_joints: tuple[int, int] = (-1, -1)
        self.path: list[tuple[float, float]] = []
        self.path_index = 0
        self.goal: tuple[float, float] | None = None
        self.status = "idle"
        self.simulation_time = 0.0
        self.collisions = 0
        self.reset(scenario)

    def reset(self, scenario: str = "warehouse") -> None:
        if scenario not in SCENARIOS:
            raise ValueError(f"unknown scenario: {scenario}")
        if self.client >= 0:
            bullet.disconnect(self.client)

        self.client = bullet.connect(bullet.DIRECT)
        bullet.setAdditionalSearchPath(pybullet_data.getDataPath(), physicsClientId=self.client)
        bullet.resetSimulation(physicsClientId=self.client)
        bullet.setGravity(0, 0, -9.81, physicsClientId=self.client)
        bullet.setTimeStep(TIME_STEP, physicsClientId=self.client)
        bullet.setPhysicsEngineParameter(
            fixedTimeStep=TIME_STEP,
            numSolverIterations=80,
            physicsClientId=self.client,
        )
        bullet.loadURDF("plane.urdf", physicsClientId=self.client)

        self.scenario = scenario
        self.obstacles = list(SCENARIOS[scenario])
        self.obstacle_bodies = []
        for obstacle in self.obstacles:
            half_extents = [
                obstacle.width / 2,
                obstacle.depth / 2,
                obstacle.height / 2,
            ]
            collision = bullet.createCollisionShape(
                bullet.GEOM_BOX, halfExtents=half_extents, physicsClientId=self.client
            )
            visual = bullet.createVisualShape(
                bullet.GEOM_BOX,
                halfExtents=half_extents,
                rgbaColor=[0.24, 0.39, 0.48, 1],
                physicsClientId=self.client,
            )
            body = bullet.createMultiBody(
                baseMass=0,
                baseCollisionShapeIndex=collision,
                baseVisualShapeIndex=visual,
                basePosition=[obstacle.x, obstacle.y, obstacle.height / 2],
                physicsClientId=self.client,
            )
            self.obstacle_bodies.append(body)

        robot_urdf = (
            Path(__file__).resolve().parent.parent
            / "assets" / "robots" / "differential_drive.urdf"
        )
        self.robot_id = bullet.loadURDF(
            str(robot_urdf),
            basePosition=[-3.6, -3.6, 0.13],
            useFixedBase=False,
            flags=bullet.URDF_USE_INERTIA_FROM_FILE,
            physicsClientId=self.client,
        )
        joint_map: dict[str, int] = {}
        for index in range(bullet.getNumJoints(self.robot_id, physicsClientId=self.client)):
            info = bullet.getJointInfo(self.robot_id, index, physicsClientId=self.client)
            joint_map[info[1].decode("utf-8")] = index
        if "left_wheel_joint" not in joint_map or "right_wheel_joint" not in joint_map:
            raise RuntimeError("differential-drive URDF is missing wheel joints")
        self.wheel_joints = (joint_map["left_wheel_joint"], joint_map["right_wheel_joint"])
        for joint in self.wheel_joints:
            bullet.setJointMotorControl2(
                self.robot_id, joint, bullet.VELOCITY_CONTROL,
                targetVelocity=0, force=12, physicsClientId=self.client,
            )
        bullet.changeDynamics(
            self.robot_id, -1, lateralFriction=1.2,
            spinningFriction=0.02, rollingFriction=0.001,
            physicsClientId=self.client,
        )
        for _ in range(30):
            bullet.stepSimulation(physicsClientId=self.client)

        self.path = []
        self.path_index = 0
        self.goal = None
        self.status = "idle"
        self.simulation_time = 0.0
        self.collisions = 0

    def _pose(self) -> RobotPose:
        position, orientation = bullet.getBasePositionAndOrientation(
            self.robot_id, physicsClientId=self.client
        )
        yaw = bullet.getEulerFromQuaternion(orientation)[2]
        return RobotPose(float(position[0]), float(position[1]), float(yaw), float(position[2]))

    @staticmethod
    def _wrap_angle(angle: float) -> float:
        return (angle + math.pi) % (2 * math.pi) - math.pi

    def _set_wheel_speeds(self, left: float, right: float) -> None:
        for joint, speed in zip(self.wheel_joints, (left, right), strict=True):
            bullet.setJointMotorControl2(
                self.robot_id, joint, bullet.VELOCITY_CONTROL,
                targetVelocity=speed / WHEEL_RADIUS, force=12,
                physicsClientId=self.client,
            )

    def _stop(self) -> None:
        self._set_wheel_speeds(0.0, 0.0)

    def set_goal(self, x: float, y: float) -> list[tuple[float, float]]:
        pose = self._pose()
        goal = (float(x), float(y))
        path = plan_path((pose.x, pose.y), goal, self.obstacles, robot_radius=ROBOT_RADIUS)
        self.goal = goal
        self.path = path
        self.path_index = min(1, len(path) - 1)
        self.status = "navigating"
        return path

    def _obstacle_collision(self) -> bool:
        contacts = bullet.getContactPoints(bodyA=self.robot_id, physicsClientId=self.client)
        obstacle_ids = set(self.obstacle_bodies)
        return any(contact[2] in obstacle_ids for contact in contacts)

    def _navigation_command(self) -> None:
        pose = self._pose()
        if not self.path:
            self._stop()
            return

        while self.path_index < len(self.path) - 1:
            waypoint = self.path[self.path_index]
            if math.hypot(waypoint[0] - pose.x, waypoint[1] - pose.y) > 0.24:
                break
            self.path_index += 1

        target = self.path[self.path_index]
        dx, dy = target[0] - pose.x, target[1] - pose.y
        distance = math.hypot(dx, dy)
        if self.path_index == len(self.path) - 1 and distance < 0.20:
            self.status = "reached"
            self._stop()
            return

        heading_error = self._wrap_angle(math.atan2(dy, dx) - pose.yaw)
        linear = min(MAX_LINEAR_SPEED, distance * 1.1)
        if abs(heading_error) > 1.0:
            linear *= 0.25
        angular = max(-MAX_ANGULAR_SPEED, min(MAX_ANGULAR_SPEED, 2.2 * heading_error))
        left = linear - angular * WHEEL_BASE / 2
        right = linear + angular * WHEEL_BASE / 2
        self._set_wheel_speeds(left, right)

    def step(self, count: int = 1) -> None:
        if not 1 <= count <= 1000:
            raise ValueError("step count must be between 1 and 1000")
        for _ in range(count):
            if self.status == "navigating":
                self._navigation_command()
            else:
                self._stop()
            bullet.stepSimulation(physicsClientId=self.client)
            self.simulation_time += TIME_STEP
            if self._obstacle_collision():
                self.collisions += 1
                self.status = "blocked"
                self._stop()
            if self.status == "navigating" and self.goal:
                pose = self._pose()
                if math.hypot(self.goal[0] - pose.x, self.goal[1] - pose.y) < 0.20:
                    self.status = "reached"
                    self._stop()

    def _lidar(self, pose: RobotPose) -> list[LidarRay]:
        starts, ends, angles = [], [], []
        for index in range(LIDAR_RAYS):
            angle = pose.yaw + 2 * math.pi * index / LIDAR_RAYS
            angles.append(angle)
            starts.append([
                pose.x + math.cos(angle) * (ROBOT_RADIUS + 0.03),
                pose.y + math.sin(angle) * (ROBOT_RADIUS + 0.03),
                0.20,
            ])
            ends.append([
                pose.x + math.cos(angle) * MAX_LIDAR_RANGE,
                pose.y + math.sin(angle) * MAX_LIDAR_RANGE,
                0.20,
            ])
        hits = bullet.rayTestBatch(starts, ends, physicsClientId=self.client)
        return [
            LidarRay(angle, MAX_LIDAR_RANGE * float(hit[2]), MAX_LIDAR_RANGE)
            for angle, hit in zip(angles, hits, strict=True)
        ]

    def state(self) -> SimulationState:
        pose = self._pose()
        return SimulationState(
            scenario=self.scenario,
            status=self.status,
            robot=pose,
            goal=self.goal,
            path=list(self.path),
            obstacles=list(self.obstacles),
            lidar=self._lidar(pose),
            simulation_time=self.simulation_time,
            collisions=self.collisions,
        )

    def close(self) -> None:
        if self.client >= 0:
            bullet.disconnect(self.client)
            self.client = -1
