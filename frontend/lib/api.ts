// Typed client for the FastAPI backend (backend/app). All data is synthetic / simulated.

export const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");
export const WS_URL = API_URL.replace(/^http/, "ws") + "/ws/live";

export const DIRECTIONS = ["north", "south", "east", "west"] as const;
export type Direction = (typeof DIRECTIONS)[number];
/** Categorical slot per approach: fixed order, so a direction keeps its colour everywhere. */
export const DIRECTION_COLOR: Record<Direction, string> = {
  north: "var(--series-1)",
  south: "var(--series-2)",
  east: "var(--series-3)",
  west: "var(--series-4)",
};

export interface DirectionState {
  vehicle_count: number;
  queue_length: number;
  density: number;
  average_speed: number;
  waiting_time: number;
  stopped_vehicles: number;
  throughput: number;
  arrivals: number;
  time_since_green: number;
}

export interface Explanation {
  headline: string;
  facts: string[];
  rule: string | null;
}

export interface SignalAction {
  sim_time: number;
  timestamp: string;
  phase: string;
  previous_phase: string;
  previous_duration: number;
  action: string;
  controller_type: string;
  explanation: Explanation;
}

export interface Alert {
  direction: Direction;
  risk: "medium" | "high";
  horizon_min: number;
  expected_time: string;
  predicted_arrivals_per_min: number;
  predicted_vehicles: number;
  predicted_queue: number;
  model_version: string;
  warmup: boolean;
  confidence: string;
  message: string;
}

export interface Prediction {
  created_at: string;
  model_version: string;
  warmup: boolean;
  horizons: Record<string, Record<Direction, { arrivals: number; vehicle_count: number; queue: number }>>;
}

export interface Snapshot {
  type: "snapshot";
  run_id: string;
  controller: string;
  sim_time: number;
  timestamp: string;
  done: boolean;
  intersection_id: string;
  directions: Record<Direction, DirectionState>;
  signal: {
    phase: string;
    time_in_phase: number;
    min_green: number;
    max_green: number;
    yellow: number;
    all_red: number;
    time_remaining: number | null;
  };
  decision: Explanation;
  recent_actions: SignalAction[];
  prediction: Prediction | null;
  alerts: Alert[];
  metrics: Record<string, number>;
  data_label: string;
}

export interface RunStatus {
  status: "idle" | "starting" | "running" | "finished" | "stopped" | "error";
  run_id?: string | null;
  controller?: string | null;
  source?: string | null;
  seed?: number | null;
  speed?: number | null;
  sim_time?: number | null;
  timestamp?: string | null;
  error?: string | null;
  prediction_model?: string | null;
}

export interface SimulationOptions {
  status: RunStatus;
  scenarios: { name: string; description: string }[];
  days: { run_id: string; date: string; day_type: string; split: string; avg_waiting_time: number | null }[];
  controllers: { name: string; available: boolean; reason: string }[];
}

export interface RunRequest {
  controller: string;
  scenario?: string;
  day?: string;
  start_time?: string;
  duration?: number;
  seed?: number;
  speed?: number;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(API_URL + path, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    cache: "no-store",
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      /* keep statusText */
    }
    throw new Error(`${res.status}: ${detail}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  options: () => request<SimulationOptions>("/api/simulations"),
  run: (body: RunRequest) => request<RunStatus>("/api/simulations/run", { method: "POST", body: JSON.stringify(body) }),
  stop: () => request<RunStatus>("/api/simulations/stop", { method: "POST" }),
  speed: (speed: number) => request("/api/simulations/speed", { method: "POST", body: JSON.stringify({ speed }) }),
  activate: (controller: string) => request<{ detail: string }>(`/api/controllers/${controller}/activate`, { method: "POST" }),
  recent: (seconds = 600) => request<HistoryPoint[]>(`/api/traffic/recent?seconds=${seconds}`),
  historyDays: () => request<{ days: SimulationOptions["days"] }>("/api/traffic/history"),
  history: (run: string) => request<HistoryDay>(`/api/traffic/history?run=${encodeURIComponent(run)}`),
  experiments: () => request<Experiments>("/api/experiments"),
};

export interface HistoryPoint {
  sim_time: number;
  timestamp: string;
  phase: string;
  total_queue: number;
  [key: string]: number | string;
}

export interface HistoryDay {
  run_id: string;
  date: string;
  split: string;
  data_label: string;
  forecast_note: string;
  rows: Record<string, number | string | null>[];
  events: { direction: string; kind: string; start: string; end: string; magnitude: number }[];
}

export interface Experiments {
  data_label: string;
  day_evaluations: { id: string; split: string; days: string[]; summary: Record<string, number | string | null>[] }[];
  scenario_comparisons: { id: string; summary: Record<string, number | string | null>[] }[];
}

export const CONTROLLER_LABEL: Record<string, string> = {
  fixed: "Fixed 30/30",
  fixed_tuned: "Fixed (Webster)",
  adaptive: "Adaptive",
  predictive: "Predictive",
  rl: "RL (PPO)",
  rl_pred: "RL + forecast",
};

export function clock(ts: string | null | undefined): string {
  if (!ts) return "–";
  const t = ts.split("T")[1] ?? ts;
  return t.slice(0, 8);
}
