# ATLAS ROBOTICS simulation safety and scope

## Release 0.1

ATLAS-D1 is a simulated differential-drive robot in a PyBullet DIRECT world. No physical robot, actuator, camera, microphone or external sensor is connected.

The API accepts bounded goal coordinates and bounded simulation step counts. The A* planner inflates obstacles by the configured robot radius and rejects goals that are occupied or outside the planning bounds.

## Do not use for physical control

Simulation output is not a safety certification. Do not connect this API to real motors or machinery. Any future hardware bridge must be a separate, explicitly enabled subsystem with:

- Independent emergency-stop circuitry.
- Hardware-enforced speed, acceleration and workspace limits.
- Collision and sensor-failure handling independent of the AI/controller.
- Human-supervised tests in a controlled area.
- A documented risk assessment and safety review.

## Data and privacy

The current release does not collect user accounts or upload data to an external service. Simulation state is held in process memory and resets when the API restarts.
