// Typed client for the FastAPI backend (backend/app). All data is synthetic / simulated.

export const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");
export const WS_URL = API_URL.replace(/^http/, "ws") + "/ws/live";

/* API token (backend/app/security.py). Needed only when the server sets TRAFFIC_API_TOKEN; kept for this
   browser tab only (sessionStorage) and sent as a Bearer token. Browser storage can be unavailable. */
const TOKEN_KEY = "trafficApiToken";
export const TOKEN_EVENT = "traffic-api-token";

export function getApiToken(): string {
  try {
    return typeof window === "undefined" ? "" : window.sessionStorage.getItem(TOKEN_KEY) ?? "";
  } catch {
    return "";
  }
}

export function setApiToken(token: string): void {
  try {
    if (token) window.sessionStorage.setItem(TOKEN_KEY, token);
    else window.sessionStorage.removeItem(TOKEN_KEY);
  } catch {
    /* storage blocked: the token is simply not kept */
  }
  window.dispatchEvent(new Event(TOKEN_EVENT));
}

/** Live feed URL, with the token as a query parameter (browsers cannot set WebSocket headers). */
export function liveFeedUrl(): string {
  const token = getApiToken();
  return token ? `${WS_URL}?token=${encodeURIComponent(token)}` : WS_URL;
}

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
  intersection_id?: string;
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

export interface SignalInfo {
  phase: string;
  time_in_phase: number;
  min_green: number;
  max_green: number;
  yellow: number;
  all_red: number;
  time_remaining: number | null;
}

/** Emergency vehicle relevant to one junction (highest priority score), if any. */
export interface EmergencyJunctionStatus {
  vehicle_id: string;
  vehicle_type: string;
  label: string;
  icon: string;
  priority: number;
  state: "PLANNED" | "PREPARING" | "ACTIVE" | "PASSED" | "CANCELLED";
  eta: number | null;
  movement: Direction;
  group: "NS" | "EW";
  reason: string;
}

export interface CorridorJunction {
  junction_id: string;
  direction: Direction;
  movement: string;
  group: "NS" | "EW";
  state: EmergencyJunctionStatus["state"];
  eta: number | null;
  distance_m: number | null;
  passed_at: number | null;
  stops: number;
}

export interface EmergencyVehicleView {
  id: string;
  type: string;
  label: string;
  icon: string;
  priority_level: number;
  status: string;
  speed: number;
  direction: Direction | null;
  eta: Record<string, number>;
  corridor: { state: string; route: string[]; junctions: CorridorJunction[] };
}

export interface EmergencyEvent {
  t: number;
  timestamp?: string;
  kind: string;
  vehicle_id: string;
  vehicle_type: string;
  intersection_id: string | null;
  eta: number | null;
  phase: string | null;
  message: string;
}

export interface EmergencySnapshot {
  vehicles: EmergencyVehicleView[];
  events: EmergencyEvent[];
  active: number;
  priority_enabled: boolean;
}

/** Priority level -> label (levels are configured in configs/default.yaml: emergency.priority). */
export function priorityLabel(level: number): string {
  if (level >= 100) return "VERY HIGH";
  if (level >= 80) return "HIGH";
  if (level >= 50) return "MEDIUM";
  return "LOW";
}

/** Live state of one junction. */
export interface JunctionState {
  intersection_id: string;
  controller: string;
  directions: Record<Direction, DirectionState>;
  signal: SignalInfo;
  decision: Explanation;
  prediction: Prediction | null;
  alerts: Alert[];
  emergency_status?: EmergencyJunctionStatus | null;
}

/** Top-level junction fields describe the first junction; `intersections` holds all of them. */
export interface Snapshot {
  type: "snapshot";
  run_id: string;
  network?: string;
  controller: string;
  sim_time: number;
  timestamp: string;
  done: boolean;
  intersection_id: string;
  directions: Record<Direction, DirectionState>;
  signal: SignalInfo;
  decision: Explanation;
  recent_actions: SignalAction[];
  prediction: Prediction | null;
  alerts: Alert[];
  intersections?: Record<string, JunctionState>;
  emergency_status?: EmergencyJunctionStatus | null;
  emergency?: EmergencySnapshot | null;
  metrics: Record<string, number>;
  data_label: string;
}

export function junctionIds(s: Snapshot | null): string[] {
  return s?.intersections ? Object.keys(s.intersections) : [];
}

/** The snapshot as seen from one junction (its state, forecast and signal changes). */
export function junctionView(s: Snapshot | null, id: string | null): Snapshot | null {
  if (!s || !id || !s.intersections?.[id] || junctionIds(s).length < 2) return s;
  const j = s.intersections[id];
  return {
    ...s,
    ...j,
    controller: j.controller,
    recent_actions: s.recent_actions.filter((a) => a.intersection_id === id),
  };
}

export interface NetworkTopology {
  name: string;
  junctions: { id: string; x: number; y: number; approaches: Record<Direction, string> }[];
  links: { from: string; to: string; direction: Direction }[];
  entries: { name: string; junction: string; direction: Direction; x: number; y: number }[];
  link_length_m: number;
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
  network?: string | null;
  emergency_priority?: boolean | null;
}

export interface SimulationOptions {
  status: RunStatus;
  network: string;
  networks: string[];
  intersections: string[];
  scenarios: { name: string; description: string; emergency?: boolean }[];
  emergency?: { types: { type: string; priority: number | null }[]; endpoints: string[]; enabled: boolean };
  days: { run_id: string; date: string; day_type: string; split: string; avg_waiting_time: number | null }[];
  controllers: { name: string; available: boolean; reason: string }[];
}

export interface RunRequest {
  controller: string;
  network?: string;
  scenario?: string;
  day?: string;
  start_time?: string;
  duration?: number;
  seed?: number;
  speed?: number;
  emergency_priority?: boolean;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(API_URL + path, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(getApiToken() ? { Authorization: `Bearer ${getApiToken()}` } : {}),
      ...(init?.headers ?? {}),
    },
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
    if (res.status === 401) detail += " Enter the API token in the header (🔑).";
    throw new Error(`${res.status}: ${detail}`);
  }
  return res.json() as Promise<T>;
}

const q = encodeURIComponent;

export const api = {
  options: (network = "single") => request<SimulationOptions>(`/api/simulations?network=${q(network)}`),
  network: (name: string) => request<NetworkTopology>(`/api/network?name=${q(name)}`),
  run: (body: RunRequest) => request<RunStatus>("/api/simulations/run", { method: "POST", body: JSON.stringify(body) }),
  stop: () => request<RunStatus>("/api/simulations/stop", { method: "POST" }),
  speed: (speed: number) => request("/api/simulations/speed", { method: "POST", body: JSON.stringify({ speed }) }),
  activate: (controller: string) => request<{ detail: string }>(`/api/controllers/${controller}/activate`, { method: "POST" }),
  registerEmergency: (body: { type: string; origin: string; destination: string }) =>
    request<{ detail: string; data: { vehicle_id: string; edges: string[] } }>("/api/emergency/register",
      { method: "POST", body: JSON.stringify(body) }),
  recent: (seconds = 600) => request<HistoryPoint[]>(`/api/traffic/recent?seconds=${seconds}`),
  historyDays: (network = "single") =>
    request<{ days: SimulationOptions["days"] }>(`/api/traffic/history?network=${q(network)}`),
  history: (run: string, network = "single", intersection?: string) =>
    request<HistoryDay>(`/api/traffic/history?run=${q(run)}&network=${q(network)}` +
      (intersection ? `&intersection=${q(intersection)}` : "")),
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
  network?: string;
  intersection_id?: string;
  date: string;
  split: string;
  data_label: string;
  forecast_note: string;
  rows: Record<string, number | string | null>[];
  events: { direction: string; kind: string; start: string; end: string; magnitude: number }[];
}

export interface Experiments {
  data_label: string;
  day_evaluations: { id: string; split: string; network?: string; days: string[]; summary: Record<string, number | string | null>[] }[];
  scenario_comparisons: { id: string; summary: Record<string, number | string | null>[] }[];
}

export const CONTROLLER_LABEL: Record<string, string> = {
  fixed: "Fixed 30/30",
  fixed_tuned: "Fixed (Webster)",
  fixed_coordinated: "Fixed (coordinated)",
  adaptive: "Adaptive",
  predictive: "Predictive",
  rl: "RL (PPO)",
  rl_pred: "RL + forecast",
};

export const EMERGENCY_TYPE_LABEL: Record<string, string> = {
  ambulance: "🚑 Ambulance",
  fire_truck: "🚒 Fire truck",
  police: "🚓 Police",
};

export const NETWORK_LABEL: Record<string, string> = {
  single: "Single intersection",
  grid: "2×2 grid",
};

export function clock(ts: string | null | undefined): string {
  if (!ts) return "–";
  const t = ts.split("T")[1] ?? ts;
  return t.slice(0, 8);
}
