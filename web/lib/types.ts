export interface Point2D {
  x: number;
  y: number;
}

export interface Obstacle {
  id: string;
  x: number;
  y: number;
  width: number;
  depth: number;
  height: number;
}

export interface LidarRay {
  angle: number;
  distance: number;
  max_range: number;
}

export interface RobotPose {
  x: number;
  y: number;
  yaw: number;
  z: number;
}

export interface AtlasState {
  scenario: string;
  status: "idle" | "navigating" | "reached" | "blocked";
  robot: RobotPose;
  goal: Point2D | null;
  path: Point2D[];
  obstacles: Obstacle[];
  lidar: LidarRay[];
  simulation_time: number;
  collisions: number;
}
