"""Grid-based A* planner for a differential-drive robot."""

from __future__ import annotations

import heapq
import math
from collections.abc import Iterable

from atlas_robotics.models import Obstacle

Bounds = tuple[float, float, float, float]


def _blocked(
    point: tuple[float, float],
    obstacles: Iterable[Obstacle],
    robot_radius: float,
    bounds: Bounds,
) -> bool:
    x, y = point
    min_x, min_y, max_x, max_y = bounds
    if not (min_x + robot_radius <= x <= max_x - robot_radius):
        return True
    if not (min_y + robot_radius <= y <= max_y - robot_radius):
        return True
    return any(
        abs(x - obstacle.x) <= obstacle.width / 2 + robot_radius
        and abs(y - obstacle.y) <= obstacle.depth / 2 + robot_radius
        for obstacle in obstacles
    )


def plan_path(
    start: tuple[float, float],
    goal: tuple[float, float],
    obstacles: list[Obstacle],
    *,
    bounds: Bounds = (-5.0, -5.0, 5.0, 5.0),
    resolution: float = 0.25,
    robot_radius: float = 0.22,
) -> list[tuple[float, float]]:
    """Return an 8-connected A* path in world coordinates, including both endpoints."""
    if not all(math.isfinite(value) for value in (*start, *goal)):
        raise ValueError("start and goal coordinates must be finite")
    if not math.isfinite(resolution) or resolution <= 0:
        raise ValueError("resolution must be finite and greater than zero")
    if not math.isfinite(robot_radius) or robot_radius < 0:
        raise ValueError("robot_radius must be finite and non-negative")
    if not all(math.isfinite(value) for value in bounds):
        raise ValueError("planning bounds must be finite")

    min_x, min_y, max_x, max_y = bounds
    if min_x >= max_x or min_y >= max_y:
        raise ValueError("planning bounds must have positive width and height")
    if not (min_x <= start[0] <= max_x and min_y <= start[1] <= max_y):
        raise ValueError("start lies outside the planning bounds")
    if not (min_x <= goal[0] <= max_x and min_y <= goal[1] <= max_y):
        raise ValueError("goal lies outside the planning bounds")

    def to_cell(point: tuple[float, float]) -> tuple[int, int]:
        return round((point[0] - min_x) / resolution), round((point[1] - min_y) / resolution)

    def to_world(cell: tuple[int, int]) -> tuple[float, float]:
        return min_x + cell[0] * resolution, min_y + cell[1] * resolution

    start_cell, goal_cell = to_cell(start), to_cell(goal)

    def is_blocked(cell: tuple[int, int]) -> bool:
        return _blocked(to_world(cell), obstacles, robot_radius, bounds)

    if is_blocked(start_cell):
        raise ValueError("start position is occupied")
    if is_blocked(goal_cell):
        raise ValueError("goal position is occupied")

    def heuristic(cell: tuple[int, int]) -> float:
        dx, dy = abs(cell[0] - goal_cell[0]), abs(cell[1] - goal_cell[1])
        return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)

    directions = (
        (1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
        (1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)),
        (-1, 1, math.sqrt(2)), (-1, -1, math.sqrt(2)),
    )
    frontier: list[tuple[float, int, tuple[int, int]]] = []
    sequence = 0
    heapq.heappush(frontier, (heuristic(start_cell), sequence, start_cell))
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start_cell: None}
    cost_so_far = {start_cell: 0.0}

    while frontier:
        _, _, current = heapq.heappop(frontier)
        if current == goal_cell:
            cells: list[tuple[int, int]] = []
            cursor: tuple[int, int] | None = current
            while cursor is not None:
                cells.append(cursor)
                cursor = came_from[cursor]
            cells.reverse()
            path = [to_world(cell) for cell in cells]
            path[0], path[-1] = start, goal
            return path

        for dx, dy, move_cost in directions:
            neighbour = (current[0] + dx, current[1] + dy)
            if is_blocked(neighbour):
                continue
            if dx and dy and (
                is_blocked((current[0] + dx, current[1]))
                or is_blocked((current[0], current[1] + dy))
            ):
                continue
            new_cost = cost_so_far[current] + move_cost
            if new_cost >= cost_so_far.get(neighbour, math.inf):
                continue
            cost_so_far[neighbour] = new_cost
            came_from[neighbour] = current
            sequence += 1
            heapq.heappush(frontier, (new_cost + heuristic(neighbour), sequence, neighbour))

    raise ValueError("no collision-free path exists for the selected goal")
