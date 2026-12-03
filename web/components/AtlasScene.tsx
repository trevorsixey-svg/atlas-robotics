"use client";

import { Canvas } from "@react-three/fiber";
import { Grid, Line, OrbitControls } from "@react-three/drei";
import type { AtlasState } from "@/lib/types";

function Robot({ state }: { state: AtlasState }) {
  const { x, y, yaw } = state.robot;
  return (
    <group position={[x, 0.16, y]} rotation={[0, -yaw, 0]}>
      <mesh castShadow>
        <boxGeometry args={[0.42, 0.18, 0.30]} />
        <meshStandardMaterial color="#20b9ad" metalness={0.35} roughness={0.38} />
      </mesh>
      <mesh position={[0.10, 0.115, 0]}>
        <boxGeometry args={[0.15, 0.055, 0.18]} />
        <meshStandardMaterial color="#d8f5f1" />
      </mesh>
      <mesh position={[0.22, 0.02, 0]}>
        <boxGeometry args={[0.07, 0.07, 0.07]} />
        <meshStandardMaterial color="#f4c66a" emissive="#8a5816" />
      </mesh>
      {[-0.155, 0.155].map((side) => (
        <mesh key={side} position={[-0.015, -0.055, side]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.075, 0.075, 0.045, 24]} />
          <meshStandardMaterial color="#18232d" roughness={0.9} />
        </mesh>
      ))}
    </group>
  );
}

function World({ state }: { state: AtlasState }) {
  return (
    <>
      <Grid
        position={[0, 0, 0]}
        args={[20, 20]}
        cellSize={0.5}
        cellThickness={0.6}
        cellColor="#244052"
        sectionSize={2.5}
        sectionThickness={1.1}
        sectionColor="#367080"
        fadeDistance={24}
        infiniteGrid
      />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.025, 0]} receiveShadow>
        <planeGeometry args={[20, 20]} />
        <meshStandardMaterial color="#091725" roughness={0.92} />
      </mesh>

      {state.obstacles.map((obstacle) => (
        <mesh
          key={obstacle.id}
          position={[obstacle.x, obstacle.height / 2, obstacle.y]}
          castShadow
          receiveShadow
        >
          <boxGeometry args={[obstacle.width, obstacle.height, obstacle.depth]} />
          <meshStandardMaterial color="#35556a" metalness={0.18} roughness={0.7} />
        </mesh>
      ))}

      {state.path.length > 1 && (
        <Line
          points={state.path.map((point) => [point.x, 0.045, point.y] as [number, number, number])}
          color="#35d6c5"
          lineWidth={2.5}
          dashed={false}
        />
      )}

      {state.goal && (
        <mesh position={[state.goal.x, 0.10, state.goal.y]}>
          <sphereGeometry args={[0.12, 18, 18]} />
          <meshStandardMaterial color="#f5c66d" emissive="#7a531c" />
        </mesh>
      )}

      {state.lidar.map((ray, index) => {
        const endX = state.robot.x + Math.cos(ray.angle) * ray.distance;
        const endY = state.robot.y + Math.sin(ray.angle) * ray.distance;
        return (
          <Line
            key={index}
            points={[
              [state.robot.x, 0.10, state.robot.y],
              [endX, 0.10, endY]
            ]}
            color={ray.distance < 1.0 ? "#f17d79" : "#4a9ca8"}
            lineWidth={0.7}
            transparent
            opacity={0.28}
          />
        );
      })}

      <Robot state={state} />
    </>
  );
}

export default function AtlasScene({ state }: { state: AtlasState | null }) {
  return (
    <div className="scene-canvas">
      <Canvas
        shadows
        dpr={[1, 1.5]}
        camera={{ position: [8.5, 8.0, 8.5], fov: 42, near: 0.1, far: 100 }}
        gl={{ antialias: true, powerPreference: "low-power" }}
      >
        <color attach="background" args={["#07111c"]} />
        <ambientLight intensity={1.0} />
        <directionalLight position={[5, 9, 4]} intensity={2.0} castShadow />
        <pointLight position={[-5, 4, -5]} intensity={0.7} color="#2e9caa" />
        {state && <World state={state} />}
        <OrbitControls makeDefault target={[0, 0, 0]} maxPolarAngle={Math.PI / 2.05} />
      </Canvas>
      {!state && (
        <div className="scene-overlay">
          <span className="pulse-dot" />
          Waiting for simulation engine
        </div>
      )}
    </div>
  );
}
