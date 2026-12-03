# ATLAS ROBOTICS architecture

## System boundary

Release 0.1 is a local simulation system. The browser console is a visualisation and operator-control client; the Python API owns the simulation state. PyBullet DIRECT advances the rigid-body world, while a separate A* planner computes collision-inflated grid paths.

## Data flow

1. The browser requests \`GET /api/state\`.
2. FastAPI reads the current simulation snapshot under a re-entrant lock.
3. PyBullet supplies the robot pose and 48 LiDAR ray results.
4. The API serialises robot, obstacle, goal, path and sensor data as JSON.
5. The browser updates the 3D scene and telemetry.
6. A goal request invokes A* and stores the resulting waypoints.
7. Step requests advance the physics engine and differential-drive wheel controller.

## Core components

- \`models.py\`: serialisable world, pose, obstacle and sensor models.
- \`planning.py\`: 8-connected A* search with inflated rectangular obstacles and diagonal corner-cut prevention.
- \`simulation.py\`: PyBullet world lifecycle, URDF loading, wheel control, contact detection and LiDAR.
- \`api.py\`: HTTP boundary, input validation, CORS and serialised simulation access.
- \`web/components/AtlasScene.tsx\`: planned Three.js digital twin.

## Limitations

- The planner uses a known static map; this is not SLAM.
- LiDAR rays are simulated from known PyBullet geometry.
- The controller is a simple waypoint tracker, not a learned policy.
- The current API stores one simulation in process memory.
- Multi-user sessions, persistence, authentication and hardware control are not included.
