import math

import pytest

from atlas_robotics.models import Obstacle
from atlas_robotics.planning import plan_path


def test_astar_returns_start_and_goal_and_avoids_obstacle():
    obstacle = Obstacle("wall", 0.0, 0.0, 1.0, 2.0)
    path = plan_path((-2.0, 0.0), (2.0, 0.0), [obstacle], robot_radius=0.2)
    assert path[0] == (-2.0, 0.0)
    assert path[-1] == (2.0, 0.0)
    assert len(path) > 2
    assert all(
        not (
            abs(x - obstacle.x) <= obstacle.width / 2 + 0.2
            and abs(y - obstacle.y) <= obstacle.depth / 2 + 0.2
        )
        for x, y in path[1:-1]
    )


def test_astar_rejects_goal_inside_obstacle():
    obstacle = Obstacle("crate", 1.0, 1.0, 1.0, 1.0)
    try:
        plan_path((0.0, 0.0), (1.0, 1.0), [obstacle])
    except ValueError as error:
        assert "goal position is occupied" in str(error)
    else:
        raise AssertionError("occupied goal should be rejected")


def test_astar_rejects_out_of_bounds_goal():
    try:
        plan_path((0.0, 0.0), (8.0, 0.0), [])
    except ValueError as error:
        assert "outside the planning bounds" in str(error)
    else:
        raise AssertionError("out-of-bounds goal should be rejected")



def test_astar_rejects_non_finite_coordinates_and_parameters():
    with pytest.raises(ValueError, match="coordinates must be finite"):
        plan_path((math.nan, 0.0), (1.0, 1.0), [])
    with pytest.raises(ValueError, match="resolution must be finite"):
        plan_path((0.0, 0.0), (1.0, 1.0), [], resolution=math.inf)
    with pytest.raises(ValueError, match="robot_radius must be finite"):
        plan_path((0.0, 0.0), (1.0, 1.0), [], robot_radius=-0.1)
    with pytest.raises(ValueError, match="positive width and height"):
        plan_path((0.0, 0.0), (1.0, 1.0), [], bounds=(1.0, 0.0, -1.0, 2.0))
