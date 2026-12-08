import {
  render,
  screen,
  fireEvent,
  waitFor,
  cleanup,
} from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import App from "./App";
// Synthetic UI fixture only; never persisted to the application database.
const fixture = {
  id: "fixture",
  name: "Synthetic Test Weapon",
  category: "Primary",
  description: "Test fixture",
  verification: "Documented",
  structured: {
    stats: { masteryReq: 2 },
    artwork: { credit: "Fixture" },
    extras: { type: "Rifle" },
    attacks: [],
    patch_history: [],
  },
};
beforeEach(() => {
  const values = new Map<string, string>();
  vi.stubGlobal("localStorage", {
    getItem: (key: string) => values.get(key) ?? null,
    setItem: (key: string, value: string) => values.set(key, value),
    clear: () => values.clear(),
  });
  vi.stubGlobal(
    "fetch",
    vi.fn(async (input) => ({
      ok: true,
      json: async () =>
        String(input).includes("/status")
          ? {
              counts: { Primary: 1 },
              sources: [],
              total_sources: 8,
              interval_hours: 6,
            }
          : String(input).includes("/items/fixture")
            ? { ...fixture, sources: [] }
            : { items: [fixture], total: 1 },
    })),
  );
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
it("renders source-backed records and opens detail", async () => {
  render(<App />);
  expect(
    await screen.findByRole("button", { name: /Synthetic Test Weapon/ }),
  ).toBeVisible();
  fireEvent.click(
    screen.getByRole("button", { name: /Synthetic Test Weapon/ }),
  );
  expect(
    await screen.findByRole("heading", { name: "Synthetic Test Weapon" }),
  ).toBeVisible();
  expect(screen.getByText("Documented")).toBeVisible();
});
it("shows errors and neutral empty states", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => ({
      ok: false,
      json: async () => ({ detail: "Fixture unavailable" }),
    })),
  );
  render(<App />);
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Fixture unavailable",
  );
});
it("switches theme and exposes mobile navigation", async () => {
  render(<App />);
  fireEvent.click(screen.getByRole("button", { name: "Toggle theme" }));
  expect(document.documentElement.dataset.theme).toBe("light");
  fireEvent.click(screen.getByRole("button", { name: "Open navigation" }));
  expect(screen.getByRole("complementary")).toHaveClass("open");
  await waitFor(() =>
    expect(screen.getByText("Synthetic Test Weapon")).toBeInTheDocument(),
  );
});
