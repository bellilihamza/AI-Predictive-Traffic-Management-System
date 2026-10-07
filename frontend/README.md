# Dashboard (Next.js)

Live view of the SUMO simulation, forecasts, controller explanations, stored history and
experiment results. Talks to the FastAPI backend in `../backend`. All data is synthetic / simulated.

```powershell
# terminal 1, repository root
uvicorn backend.app.main:app --port 8000
# terminal 2, this folder
npm install
npm run dev          # http://localhost:3000
```

Set `NEXT_PUBLIC_API_URL` (see `.env.example`) if the API is not on `http://localhost:8000`.

Checks: `npm run lint`, `npm run build`, and the end-to-end smoke test
`npm run test:e2e` (Playwright; starts both servers if they are not running; set `PYTHON=python3`
if needed). See `../docs/api.md` for the API and WebSocket message format.
