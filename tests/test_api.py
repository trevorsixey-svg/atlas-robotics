from fastapi.testclient import TestClient

from atlas_robotics.api import app


def test_health_endpoint_reports_pybullet_mode():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "atlas-robotics-engine"
    assert response.json()["mode"] == "pybullet-direct"


def test_state_endpoint_exposes_lidar_and_obstacles():
    client = TestClient(app)
    response = client.get("/api/state")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["lidar"]) == 48
    assert len(payload["obstacles"]) >= 4


def test_step_endpoint_advances_simulation():
    client = TestClient(app)
    response = client.post("/api/step", json={"steps": 5})
    assert response.status_code == 200
    assert response.json()["simulation_time"] > 0


def test_goal_endpoint_rejects_out_of_range_coordinates():
    client = TestClient(app)
    response = client.post("/api/goal", json={"x": 20, "y": 20})
    assert response.status_code == 422



def test_scenarios_endpoint_lists_both_supported_worlds():
    response = TestClient(app).get("/api/scenarios")
    assert response.status_code == 200
    assert {item["id"] for item in response.json()} == {"warehouse", "obstacle-course"}


def test_goal_endpoint_accepts_clear_route_and_rejects_occupied_goal():
    client = TestClient(app)
    valid = client.post("/api/goal", json={"x": -2.4, "y": -3.6})
    assert valid.status_code == 200
    assert valid.json()["status"] == "navigating"
    assert valid.json()["waypoints"] >= 2

    occupied = client.post("/api/goal", json={"x": 0.55, "y": 1.45})
    assert occupied.status_code == 422
    client.post("/api/reset", json={"scenario": "warehouse"})


def test_goal_endpoint_rejects_non_finite_coordinates():
    response = TestClient(app).post(
        "/api/goal",
        content='{"x": "Infinity", "y": 0.0}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422


def test_step_endpoint_rejects_excessive_step_counts():
    response = TestClient(app).post("/api/step", json={"steps": 1001})
    assert response.status_code == 422


def test_reset_endpoint_switches_scenario_and_rejects_unknown_values():
    client = TestClient(app)
    changed = client.post("/api/reset", json={"scenario": "obstacle-course"})
    assert changed.status_code == 200
    assert changed.json()["scenario"] == "obstacle-course"

    invalid = client.post("/api/reset", json={"scenario": "unknown-world"})
    assert invalid.status_code == 404
    client.post("/api/reset", json={"scenario": "warehouse"})
