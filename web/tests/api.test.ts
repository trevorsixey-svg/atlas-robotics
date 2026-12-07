import { afterEach, describe, expect, it, vi } from "vitest";

import { atlasApi } from "../lib/api";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("ATLAS API client", () => {
  it("requests current state without using the browser cache", async () => {
    const state = { scenario: "warehouse", status: "idle" };
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(state), {
        status: 200,
        headers: { "Content-Type": "application/json" }
      })
    );
    vi.stubGlobal("fetch", fetchMock);

    await expect(atlasApi.state()).resolves.toEqual(state);
    expect(fetchMock).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/state",
      expect.objectContaining({ cache: "no-store" })
    );
  });

  it("sends goal coordinates as a JSON POST request", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ status: "navigating", waypoints: 4 }), {
        status: 200,
        headers: { "Content-Type": "application/json" }
      })
    );
    vi.stubGlobal("fetch", fetchMock);

    await expect(atlasApi.goal(-2.4, -3.6)).resolves.toEqual({
      status: "navigating",
      waypoints: 4
    });
    expect(fetchMock).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/goal",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ x: -2.4, y: -3.6 })
      })
    );
  });

  it("surfaces structured API errors to the console", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: "goal position is occupied" }), {
        status: 422,
        headers: { "Content-Type": "application/json" }
      })
    );
    vi.stubGlobal("fetch", fetchMock);

    await expect(atlasApi.goal(0.55, 1.45)).rejects.toThrow(
      "goal position is occupied"
    );
  });
});
