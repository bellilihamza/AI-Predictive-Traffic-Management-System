import { expect, test } from "@playwright/test";

const shots = process.env.SCREENSHOT_DIR;

test("live dashboard runs a simulation and explains decisions", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Live intersection" })).toBeVisible();
  await expect(page.getByRole("status").filter({ hasText: /connected$/ })).toBeVisible({ timeout: 20_000 });

  // Start a synthetic test day at 07:15 with the predictive controller, fast.
  await page.getByLabel("Traffic", { exact: true }).selectOption("day");
  await page.getByLabel("Start at", { exact: true }).fill("07:15");
  await page.getByLabel("Controller", { exact: true }).selectOption("predictive");
  await page.getByLabel("Speed", { exact: true }).selectOption("60");
  await page.getByRole("button", { name: "Start" }).click();

  await expect(page.getByText(/Status: running/)).toBeVisible({ timeout: 30_000 });
  await expect(page.getByLabel("Intersection diagram")).toContainText("queue");
  await expect(page.getByLabel("Signal status")).toContainText(/GREEN|YELLOW|ALL RED/);
  await expect(page.getByLabel("Controller explanation").locator("p").first()).not.toHaveText(/Start a simulation/);
  await expect(page.getByLabel("Traffic forecast")).toContainText("random_forest", { timeout: 90_000 });
  await expect(page.getByLabel("Queue per approach over time").getByRole("application")).toBeVisible({ timeout: 30_000 });
  await expect(page.getByLabel("Controller explanation")).toContainText("green ended", { timeout: 60_000 });
  if (shots) await page.screenshot({ path: `${shots}/live.png`, fullPage: true });

  // Hand over to the adaptive controller while running.
  await page.getByLabel("Controller", { exact: true }).selectOption("adaptive");
  await page.getByRole("button", { name: "Switch" }).click();
  await expect(page.getByLabel("Signal status")).toContainText("Adaptive", { timeout: 30_000 });

  await page.getByRole("button", { name: "Stop" }).click();
  await expect(page.getByText(/Status: stopped/)).toBeVisible({ timeout: 30_000 });
});

test("network view shows every junction of the grid", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("status").filter({ hasText: /connected$/ })).toBeVisible({ timeout: 20_000 });
  await page.getByLabel("Network", { exact: true }).selectOption("grid");
  await expect(page.getByLabel("Scenario", { exact: true }).or(page.getByLabel("Day", { exact: true }))).toBeVisible();
  await expect(page.getByLabel("Controller", { exact: true }).locator("option[value=rl]")).toHaveText(/unavailable/);
  await page.getByLabel("Traffic", { exact: true }).selectOption("day");
  await page.getByLabel("Start at", { exact: true }).fill("07:15");
  await page.getByLabel("Controller", { exact: true }).selectOption("predictive");
  await page.getByLabel("Speed", { exact: true }).selectOption("60");
  await page.getByRole("button", { name: "Start" }).click();

  await expect(page.getByRole("heading", { name: /Live network/ })).toBeVisible({ timeout: 30_000 });
  const diagram = page.getByLabel("Network diagram");
  for (const j of ["A", "B", "C", "D"]) await expect(diagram.getByRole("button", { name: new RegExp(`^Junction ${j}`) })).toBeVisible();
  await expect(page.getByLabel("Junctions", { exact: true })).toContainText(/GREEN|YELLOW|ALL RED/);
  await diagram.getByRole("button", { name: /^Junction C/ }).click();
  await expect(page.getByRole("heading", { name: "Junction C" })).toBeVisible();
  await expect(page.getByLabel("Signal status")).toContainText("Predictive");
  await expect(page.getByLabel("Traffic forecast")).toContainText("random_forest_grid", { timeout: 90_000 });
  await expect(page.getByLabel("Queue per approach over time").getByRole("application")).toBeVisible({ timeout: 30_000 });
  if (shots) await page.screenshot({ path: `${shots}/network.png`, fullPage: true });

  await page.getByRole("button", { name: "Stop" }).click();
  await expect(page.getByText(/Status: stopped/)).toBeVisible({ timeout: 30_000 });
});

test("history shows forecast vs actual with the data split", async ({ page }) => {
  await page.goto("/history");
  await expect(page.getByRole("heading", { name: "Historical traffic" })).toBeVisible();
  await expect(page.getByText(/test day — never used for fitting/)).toBeVisible({ timeout: 30_000 });
  await expect(page.getByLabel("north: forecast versus actual arrivals").getByRole("application")).toBeVisible();
  if (shots) await page.screenshot({ path: `${shots}/history.png`, fullPage: true });
});

test("experiments compares controllers", async ({ page }) => {
  await page.goto("/experiments");
  await expect(page.getByRole("heading", { name: "Experiments" })).toBeVisible();
  await expect(page.getByLabel("All metrics per controller")).toContainText("Adaptive", { timeout: 30_000 });
  await expect(page.getByLabel("Average waiting time per vehicle (s, lower is better)").getByRole("application")).toBeVisible();
  if (shots) await page.screenshot({ path: `${shots}/experiments.png`, fullPage: true });
});
