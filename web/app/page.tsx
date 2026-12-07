"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import dynamic from "next/dynamic";
import {
  Activity,
  Bot,
  Crosshair,
  Gauge,
  Radio,
  RotateCcw,
  Route,
  ShieldCheck,
  Wifi,
  WifiOff
} from "lucide-react";
import { atlasApi } from "@/lib/api";
import type { AtlasState } from "@/lib/types";

const AtlasScene = dynamic(() => import("@/components/AtlasScene"), {
  ssr: false,
  loading: () => <div className="scene-loading">INITIALISING 3D SIMULATION…</div>
});

export default function Home() {
  const [state, setState] = useState<AtlasState | null>(null);
  const [connection, setConnection] = useState<"connecting" | "online" | "offline">("connecting");
  const [error, setError] = useState("");
  const [goalX, setGoalX] = useState("4.0");
  const [goalY, setGoalY] = useState("3.8");
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(async () => {
    try {
      const next = await atlasApi.state();
      setState(next);
      setConnection("online");
      setError("");
    } catch (reason) {
      setConnection("offline");
      setError(reason instanceof Error ? reason.message : "Simulation engine unavailable");
    }
  }, []);

  useEffect(() => {
    const initial = window.setTimeout(() => void refresh(), 0);
    const timer = window.setInterval(() => void refresh(), 1000);
    return () => {
      window.clearTimeout(initial);
      window.clearInterval(timer);
    };
  }, [refresh]);

  const minimumLidar = useMemo(() => {
    if (!state?.lidar.length) return null;
    return Math.min(...state.lidar.map((ray) => ray.distance));
  }, [state]);

  async function runStep() {
    setBusy(true);
    try {
      const next = await atlasApi.step(120);
      setState(next);
      setConnection("online");
      setError("");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to advance simulation");
      setConnection("offline");
    } finally {
      setBusy(false);
    }
  }

  async function navigate() {
    setBusy(true);
    try {
      await atlasApi.goal(Number(goalX), Number(goalY));
      await refresh();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to plan route");
    } finally {
      setBusy(false);
    }
  }

  async function reset(scenario: string) {
    setBusy(true);
    try {
      const next = await atlasApi.reset(scenario);
      setState(next);
      setError("");
      setConnection("online");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to reset simulation");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <Link className="brand" href="/">
          <span className="brand-mark"><Bot size={22} /></span>
          <span className="brand-name">ATLAS<span> ROBOTICS</span><small>AUTONOMOUS SYSTEMS LAB</small></span>
        </Link>
        <div className="topbar-right">
          <span className={`connection ${connection}`}>
            {connection === "online" ? <Wifi size={14} /> : <WifiOff size={14} />}
            {connection === "online" ? "ENGINE CONNECTED" : connection.toUpperCase()}
          </span>
          <span className="build-tag">RESEARCH BUILD 0.1.0</span>
        </div>
      </header>

      <section className="hero">
        <div>
          <div className="eyebrow"><span /> ROBOTICS / SIMULATION / INTELLIGENCE</div>
          <h1>Autonomy, <em>engineered.</em></h1>
          <p>
            A physics-based robotics laboratory for autonomous navigation,
            spatial perception and intelligent motion planning.
          </p>
        </div>
        <div className="hero-side">
          <div className="hero-icon"><Bot size={30} /></div>
          <div><strong>ATLAS-D1</strong><small>DIFFERENTIAL DRIVE PLATFORM</small></div>
        </div>
      </section>

      {error && (
        <div className="notice">
          <WifiOff size={16} />
          <span><strong>Simulation engine unavailable.</strong> {error} Start the Python API on port 8000.</span>
        </div>
      )}

      <section className="workspace">
        <div className="scene-panel">
          <div className="panel-heading">
            <div><span className="eyebrow">01 / DIGITAL TWIN</span><h2>Simulation environment</h2></div>
            <div className="scene-tools"><span>3D PHYSICS WORLD</span><span>PYBULLET DIRECT</span></div>
          </div>
          <AtlasScene state={state} />
          <div className="scene-footer">
            <span><i className="legend-robot" /> ATLAS-D1</span>
            <span><i className="legend-obstacle" /> STATIC OBSTACLE</span>
            <span><i className="legend-path" /> PLANNED PATH</span>
            <span><i className="legend-lidar" /> LIDAR SCAN</span>
          </div>
        </div>

        <aside className="control-column">
          <div className="panel control-panel">
            <div className="panel-heading compact"><div><span className="eyebrow">02 / MISSION CONTROL</span><h2>Navigation</h2></div><Crosshair size={19} /></div>
            <label className="field-label">TARGET COORDINATES</label>
            <div className="coordinate-grid">
              <label><span>X AXIS</span><input value={goalX} onChange={(event) => setGoalX(event.target.value)} inputMode="decimal" /></label>
              <label><span>Y AXIS</span><input value={goalY} onChange={(event) => setGoalY(event.target.value)} inputMode="decimal" /></label>
            </div>
            <button className="primary-button" onClick={() => void navigate()} disabled={busy || connection !== "online"}>
              <Route size={16} /> SET NAVIGATION GOAL
            </button>
            <div className="control-divider" />
            <label className="field-label">SIMULATION SCENARIO</label>
            <div className="scenario-buttons">
              <button className={state?.scenario === "warehouse" ? "scenario active" : "scenario"} onClick={() => void reset("warehouse")} disabled={busy}>Warehouse</button>
              <button className={state?.scenario === "obstacle-course" ? "scenario active" : "scenario"} onClick={() => void reset("obstacle-course")} disabled={busy}>Obstacle course</button>
            </div>
            <button className="secondary-button" onClick={() => void runStep()} disabled={busy || connection !== "online"}>
              <Activity size={15} /> {busy ? "PROCESSING…" : "ADVANCE 1 SECOND"}
            </button>
            <button className="text-button" onClick={() => void reset(state?.scenario ?? "warehouse")} disabled={busy}>
              <RotateCcw size={14} /> Reset simulation
            </button>
          </div>

          <div className="panel telemetry-panel">
            <div className="panel-heading compact"><div><span className="eyebrow">03 / LIVE TELEMETRY</span><h2>Robot diagnostics</h2></div><Radio size={18} /></div>
            <div className="telemetry-grid">
              <Telemetry label="POSITION X" value={state ? state.robot.x.toFixed(2) + " m" : "—"} />
              <Telemetry label="POSITION Y" value={state ? state.robot.y.toFixed(2) + " m" : "—"} />
              <Telemetry label="HEADING" value={state ? (state.robot.yaw * 180 / Math.PI).toFixed(1) + "°" : "—"} />
              <Telemetry label="LIDAR MIN" value={minimumLidar !== null ? minimumLidar.toFixed(2) + " m" : "—"} />
              <Telemetry label="SIM TIME" value={state ? state.simulation_time.toFixed(2) + " s" : "—"} />
              <Telemetry label="COLLISIONS" value={state ? String(state.collisions) : "—"} />
            </div>
            <div className="robot-status"><span className={`status-dot ${state?.status ?? "idle"}`} /><span>MISSION STATUS</span><strong>{state?.status?.toUpperCase() ?? "WAITING"}</strong></div>
          </div>
        </aside>
      </section>

      <section className="bottom-grid">
        <div className="panel metric-card"><Gauge size={18} /><div><span>PATH WAYPOINTS</span><strong>{state?.path.length ?? "—"}</strong></div><small>A* PLANNER</small></div>
        <div className="panel metric-card"><Radio size={18} /><div><span>RANGE SENSORS</span><strong>{state?.lidar.length ?? "—"}</strong></div><small>360° LIDAR</small></div>
        <div className="panel metric-card"><ShieldCheck size={18} /><div><span>COLLISION STATUS</span><strong>{state?.collisions === 0 ? "CLEAR" : state?.collisions ?? "—"}</strong></div><small>PHYSICS CONTACTS</small></div>
      </section>

      <footer><span>ATLAS ROBOTICS / AUTONOMOUS SYSTEMS LAB</span><span>PYBULLET · A* PATH PLANNING · 2D LIDAR · THREE.JS</span></footer>
    </main>
  );
}

function Telemetry({ label, value }: { label: string; value: string }) {
  return <div className="telemetry-item"><span>{label}</span><strong>{value}</strong></div>;
}
