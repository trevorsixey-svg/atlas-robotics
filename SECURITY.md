# Security Policy

## Scope

ATLAS ROBOTICS is a simulation-first research project. ATLAS-D1 runs in a PyBullet DIRECT world and does not connect to physical robots, actuators or external sensors. Simulation output is not a safety certification. Review [docs/SAFETY.md](docs/SAFETY.md) before using or extending the project.

Do not commit credentials, personal information, confidential datasets or private telemetry. Do not connect the current API to physical machinery or expose it as an unauthenticated public robot-control service.

## Reporting a vulnerability

Do not publish exploit details, secrets or sensitive data in a public issue. If GitHub private vulnerability reporting is available, use the repository Security tab. Otherwise, contact the maintainer privately through the GitHub profile with the affected component, impact and safe reproduction steps.

## Supported versions

Security fixes are applied to the latest code on the default branch. This is a simulation research prototype, not a certified robotics control system.
