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
