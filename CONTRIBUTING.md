# Contributing

## Development process

1. Open an issue describing the simulation, planning, sensing or engineering change.
2. Create a focused branch.
3. Add or update tests for path planning, collision handling, physics state, sensor output or API validation.
4. Update architecture and safety documentation when assumptions or operating boundaries change.
5. Submit a pull request with tests, scenario details and known limitations.

## Local validation

Python simulation engine:

```powershell
python -m pip install -e ".[dev]"
python -m pip check
ruff check atlas_robotics tests
pytest
```

Next.js 3D console:

```powershell
cd web
npm install
npm run typecheck
npm run build
```

## Safety and data requirements

- Keep the current release simulation-only.
- Do not connect the API to real motors, actuators or machinery.
- Do not describe simulation tests as proof of physical-world safety.
- Preserve bounded goal coordinates, bounded simulation steps and collision-aware path planning.
- Do not commit credentials, personal information or confidential telemetry.
- Any future hardware bridge requires independent emergency-stop circuitry, hardware-enforced limits, human-supervised testing and a formal safety review.

Pull requests should explain affected physics or control assumptions, test coverage and safety implications.
