# ATLAS ROBOTICS

**Autonomous Robotics Simulation & Intelligence Platform**

ATLAS ROBOTICS is a simulation-first engineering platform for developing and evaluating autonomous mobile-robot behaviours. The first release focuses on a differential-drive robot operating in a physics-based PyBullet world, with A* path planning, 360-degree LiDAR sensing and a browser-based 3D digital twin.

> **Current scope:** ATLAS-D1 is a simulated robot. The project does not connect to physical hardware, operate real robots or claim that simulation results prove real-world safety. Hardware integration, ROS 2, computer vision and learning-based control are planned extensions.

## Release 0.1 — working foundation

- **PyBullet DIRECT physics:** headless rigid-body simulation with a URDF differential-drive robot, wheel joints, ground contact and static obstacles.
- **A* navigation:** 8-connected occupancy-grid planning with robot-radius obstacle inflation, diagonal corner-cut prevention and explicit unreachable-goal errors.
- **360-degree LiDAR:** 48 ray casts per state update, with range values exposed through the API.
- **Differential-drive controller:** waypoint tracking with bounded linear/angular commands and wheel-velocity control.
- **Scenario environments:** warehouse and obstacle-course layouts.
- **FastAPI engine:** health, scenario, state, goal, step and reset endpoints.
- **Three.js digital twin:** interactive browser-based 3D world with robot, obstacles, planned route, LiDAR rays and mission controls.
- **Automated checks:** Python lint/tests and Next.js production build through GitHub Actions.

## Architecture

```text
Next.js + React Three Fiber web console
                |
                | HTTP / JSON
                v
          FastAPI service
                |
                v
       RoboticsSimulation
          /          \
         v            v
   PyBullet DIRECT   A* Planner
   URDF robot        Occupancy grid
   Physics world     Waypoint path
   LiDAR ray casts
```

## Repository layout

```text
atlas-robotics/
├── atlas_robotics/
│   ├── api.py
│   ├── main.py
│   ├── models.py
│   ├── planning.py
│   └── simulation.py
├── assets/robots/differential_drive.urdf
├── tests/
├── web/
├── docs/
├── .github/workflows/ci.yml
├── pyproject.toml
└── README.md
```

## Run locally

Python 3.11 is recommended. Node.js 22 is recommended for the web console.

### 1. Install and start the simulation API

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m atlas_robotics.main
```

The API listens on `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

### 2. Start the 3D web console

In a second terminal:

```powershell
cd web
npm install
npm run dev
```

Open `http://localhost:3000`.

If the API is hosted elsewhere, set `NEXT_PUBLIC_ATLAS_API_URL` in `web/.env.local` and set `ATLAS_CORS_ORIGINS` on the API to the exact frontend origin.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Engine health and simulation mode |
| GET | `/api/scenarios` | Available simulation scenarios |
| GET | `/api/state` | Robot, path, obstacles and LiDAR state |
| POST | `/api/goal` | Plan a route to an X/Y target |
| POST | `/api/step` | Advance the physics simulation |
| POST | `/api/reset` | Reset the world to a scenario |

## Tests

```powershell
python -m pip install -e ".[dev]"
ruff check atlas_robotics tests
pytest
```

Frontend production build:

```powershell
cd web
npm install
npm run build
```

## Engineering checks

The Python CI job runs Ruff, dependency consistency checks and backend tests with a 90% coverage floor. The backend coverage report excludes only the `main.py` process-launch entrypoint; the API, planner and simulation modules remain measured. Resource warnings fail the test suite.

The web-console CI job runs TypeScript, ESLint, Vitest, a high-severity npm audit and a production build. Next.js and React are pinned to patched release lines rather than floating across an unverified major upgrade.

Run all local checks:

```bash
python -m pip install -e ".[dev]"
python -m pip check
ruff check atlas_robotics tests
pytest --cov=atlas_robotics --cov-report=term-missing

cd web
npm install
npm audit --audit-level=high
npm run typecheck
npm run lint
npm test
npm run build
```

## Resource-conscious design

The engine runs PyBullet in DIRECT mode and does not require a local GPU or graphical desktop. The browser handles 3D rendering. This keeps the initial development stack suitable for ordinary laptops; simulation speed depends on CPU performance and browser graphics support.

## Roadmap

- [x] PyBullet differential-drive simulation foundation
- [x] A* occupancy-grid path planning
- [x] 360-degree LiDAR ray casting
- [x] FastAPI simulation interface
- [x] Interactive Three.js digital-twin console
- [ ] Multi-robot coordination and collision avoidance
- [ ] Mapping and SLAM evaluation
- [ ] Camera sensor and computer-vision perception
- [ ] ROS 2 bridge and hardware abstraction layer
- [ ] Reinforcement-learning experiments with reproducible evaluation
- [ ] Persistent experiment runs, metrics and downloadable reports

## Responsible use

All environments in this release are simulated. Do not use this project to control physical machinery or robots. Before any hardware integration, add independent emergency-stop controls, hardware interlocks, validated speed and workspace limits, human-supervised testing and a formal safety review.
