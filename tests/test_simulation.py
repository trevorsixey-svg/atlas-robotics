from atlas_robotics.simulation import RoboticsSimulation


def test_simulation_starts_with_robot_obstacles_and_lidar():
    simulation = RoboticsSimulation()
    try:
        state = simulation.state().to_dict()
        assert state["scenario"] == "warehouse"
        assert state["status"] == "idle"
        assert len(state["obstacles"]) >= 4
        assert len(state["lidar"]) == 48
        assert state["robot"]["z"] > 0
    finally:
        simulation.close()


def test_goal_generates_path_and_steps_advance_simulation_time():
    simulation = RoboticsSimulation()
    try:
        path = simulation.set_goal(-1.0, 3.5)
        assert len(path) >= 2
        assert simulation.status == "navigating"
        simulation.step(12)
        assert simulation.simulation_time > 0
        assert len(simulation.state().lidar) == 48
    finally:
        simulation.close()


def test_unknown_scenario_is_rejected():
    simulation = RoboticsSimulation()
    try:
        try:
            simulation.reset("not-a-scenario")
        except ValueError as error:
            assert "unknown scenario" in str(error)
        else:
            raise AssertionError("unknown scenario should be rejected")
    finally:
        simulation.close()

def test_differential_drive_moves_towards_a_clear_goal():
    simulation = RoboticsSimulation()
    try:
        start_x = simulation.state().robot.x
        simulation.set_goal(-2.4, -3.6)
        simulation.step(600)
        state = simulation.state()
        assert state.robot.x > start_x + 0.25
        assert state.status in {"navigating", "reached"}
    finally:
        simulation.close()

