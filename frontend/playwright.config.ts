import { defineConfig } from "@playwright/test";

// Starts (or reuses) the FastAPI backend and the Next.js app, then runs the dashboard smoke test.
// Set PYTHON if your interpreter is not on PATH as `python` (e.g. PYTHON=python3).
export default defineConfig({
  testDir: "./e2e",
  timeout: 120_000,
  use: {
    baseURL: "http://localhost:3000",
    launchOptions: process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {},
  },
  webServer: [
    {
      command: `${process.env.PYTHON ?? "python"} -m uvicorn backend.app.main:app --port 8000`,
      cwd: "..",
      url: "http://localhost:8000/api/health",
      reuseExistingServer: true,
      timeout: 60_000,
    },
    {
      command: "npm run build && npm run start -- -p 3000",
      url: "http://localhost:3000",
      reuseExistingServer: true,
      timeout: 180_000,
    },
  ],
});
