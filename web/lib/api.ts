import type { AtlasState } from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_ATLAS_API_URL ?? "http://127.0.0.1:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      ...init?.headers
    }
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail ?? `Atlas API returned ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export const atlasApi = {
  state: () => request<AtlasState>("/api/state"),
  step: (steps = 120) =>
    request<AtlasState>("/api/step", {
      method: "POST",
      body: JSON.stringify({ steps })
    }),
  goal: (x: number, y: number) =>
    request<{ status: string; waypoints: number }>("/api/goal", {
      method: "POST",
      body: JSON.stringify({ x, y })
    }),
  reset: (scenario: string) =>
    request<AtlasState>("/api/reset", {
      method: "POST",
      body: JSON.stringify({ scenario })
    })
};
