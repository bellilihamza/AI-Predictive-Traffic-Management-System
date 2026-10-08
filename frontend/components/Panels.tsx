import { Alert, clock, CONTROLLER_LABEL, Direction, DIRECTION_COLOR, DIRECTIONS, Snapshot } from "@/lib/api";
import { EmergencyBadge } from "./EmergencyPanel";

const PHASE_LABEL: Record<string, string> = {
  NS_GREEN: "NORTH/SOUTH GREEN",
  NS_YELLOW: "NORTH/SOUTH YELLOW",
  EW_GREEN: "EAST/WEST GREEN",
  EW_YELLOW: "EAST/WEST YELLOW",
  ALL_RED: "ALL RED",
};

function Swatch({ d }: { d: Direction }) {
  return <span aria-hidden className="inline-block h-2.5 w-2.5 rounded-full" style={{ background: DIRECTION_COLOR[d] }} />;
}

export function SignalCard({ snap }: { snap: Snapshot | null }) {
  const s = snap?.signal;
  const green = s?.phase.endsWith("GREEN");
  const pct = s && green ? Math.min(100, (s.time_in_phase / s.max_green) * 100) : 0;
  const minPct = s ? (s.min_green / s.max_green) * 100 : 0;
  return (
    <section className="card p-4" aria-label="Signal status">
      <h2 className="text-xs text-muted">Current phase</h2>
      <p className="mt-1 text-xl font-semibold">{s ? PHASE_LABEL[s.phase] ?? s.phase : "–"}</p>
      <dl className="mt-2 grid grid-cols-2 gap-y-1 text-sm">
        <dt className="text-ink-2">Time in phase</dt>
        <dd className="tabular text-right">{s ? `${s.time_in_phase.toFixed(0)} s` : "–"}</dd>
        <dt className="text-ink-2">Time remaining</dt>
        <dd className="tabular text-right" title="Known only for fixed-time plans and yellow; sensing controllers decide each second">
          {s?.time_remaining != null ? `${s.time_remaining.toFixed(0)} s` : "decided live"}
        </dd>
        <dt className="text-ink-2">Controller</dt>
        <dd className="text-right">{snap ? CONTROLLER_LABEL[snap.controller] ?? snap.controller : "–"}</dd>
        <dt className="text-ink-2">Clock</dt>
        <dd className="tabular text-right">{clock(snap?.timestamp)}</dd>
      </dl>
      {snap?.emergency_status && (
        <div className="mt-2 border-t border-line pt-2 text-sm" aria-label="Emergency priority at this junction">
          <p className="text-xs text-muted">Emergency</p>
          <EmergencyBadge status={snap.emergency_status} />
          <p className="text-xs text-ink-2">
            Movement: from {snap.emergency_status.movement} ({snap.emergency_status.group} group) ·{" "}
            {snap.emergency_status.reason}
          </p>
        </div>
      )}
      {s && green && (
        <div className="mt-3" aria-label={`Green time ${s.time_in_phase.toFixed(0)} of max ${s.max_green} seconds`}>
          <div className="relative h-2 rounded-full" style={{ background: "var(--surface-2)" }}>
            <div className="h-2 rounded-full" style={{ width: `${pct}%`, background: "var(--accent)" }} />
            <div className="absolute top-[-3px] h-[14px] w-px" style={{ left: `${minPct}%`, background: "var(--text-secondary)" }} />
          </div>
          <p className="mt-1 flex justify-between text-[11px] text-muted"><span>0</span><span>min {s.min_green}s</span><span>max {s.max_green}s</span></p>
        </div>
      )}
    </section>
  );
}

export function DirectionCards({ snap }: { snap: Snapshot | null }) {
  return (
    <section className="grid grid-cols-2 gap-3 lg:grid-cols-4" aria-label="Traffic per approach">
      {DIRECTIONS.map((d) => {
        const v = snap?.directions[d];
        const rows: [string, string][] = v
          ? [
              ["Vehicles", `${v.vehicle_count}`],
              ["Queue", `${v.queue_length}`],
              ["Density", `${(v.density * 100).toFixed(0)} %`],
              ["Avg speed", `${v.average_speed.toFixed(0)} km/h`],
              ["Mean wait", `${v.waiting_time.toFixed(0)} s`],
              ["Red for", v.time_since_green > 0 ? `${v.time_since_green.toFixed(0)} s` : "green"],
            ]
          : [];
        return (
          <article key={d} className="card p-3">
            <h3 className="flex items-center gap-2 text-sm font-semibold"><Swatch d={d} />{d.toUpperCase()}</h3>
            <dl className="mt-2 grid grid-cols-2 gap-y-0.5 text-sm">
              {rows.length ? rows.map(([k, val]) => (
                <div key={k} className="contents">
                  <dt className="text-ink-2">{k}</dt>
                  <dd className="tabular text-right">{val}</dd>
                </div>
              )) : <dd className="col-span-2 text-muted">No data</dd>}
            </dl>
          </article>
        );
      })}
    </section>
  );
}

export function ForecastPanel({ snap }: { snap: Snapshot | null }) {
  const p = snap?.prediction;
  const horizons = p ? Object.keys(p.horizons).sort((a, b) => Number(a) - Number(b)) : [];
  return (
    <section className="card p-4" aria-label="Traffic forecast">
      <h2 className="text-sm font-semibold">Forecast</h2>
      <p className="text-xs text-muted">
        {p ? `${p.model_version}${p.warmup ? " · calendar average while history builds up" : ""} · made at ${clock(p.created_at)}`
           : "No forecast yet (first minute, or no trained model)."}
      </p>
      {p && (
        <table className="mt-2 w-full text-sm tabular">
          <thead className="text-xs text-muted">
            <tr>
              <th className="text-left font-normal">Approach</th>
              <th className="text-right font-normal">Queue now</th>
              {horizons.map((h) => <th key={h} className="text-right font-normal">Arrivals/min +{h}</th>)}
              {horizons.map((h) => <th key={`v${h}`} className="text-right font-normal">Vehicles +{h}</th>)}
            </tr>
          </thead>
          <tbody>
            {DIRECTIONS.map((d) => (
              <tr key={d} className="border-t border-line">
                <td className="py-1"><span className="flex items-center gap-2"><Swatch d={d} />{d}</span></td>
                <td className="text-right">{snap?.directions[d].queue_length ?? "–"}</td>
                {horizons.map((h) => <td key={h} className="text-right">{(p.horizons[h][d].arrivals / Number(h)).toFixed(1)}</td>)}
                {horizons.map((h) => <td key={`v${h}`} className="text-right">{p.horizons[h][d].vehicle_count.toFixed(1)}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <p className="mt-2 text-[11px] text-muted">No confidence shown: the forecasting model is not calibrated.</p>
    </section>
  );
}

const RISK_STYLE: Record<Alert["risk"], { color: string; icon: string; label: string }> = {
  medium: { color: "var(--serious)", icon: "▲", label: "Medium risk" },
  high: { color: "var(--critical)", icon: "⬣", label: "High risk" },
};

export function AlertsPanel({ snap }: { snap: Snapshot | null }) {
  const alerts = snap?.alerts ?? [];
  return (
    <section className="card p-4" aria-label="Congestion alerts">
      <h2 className="text-sm font-semibold">Congestion alerts</h2>
      {alerts.length === 0 ? (
        <p className="mt-1 text-sm text-ink-2"><span style={{ color: "var(--good)" }} aria-hidden>●</span> No predicted congestion.</p>
      ) : (
        <ul className="mt-2 space-y-2">
          {alerts.map((a) => (
            <li key={`${a.direction}-${a.horizon_min}`} className="flex gap-2 text-sm">
              <span aria-hidden style={{ color: RISK_STYLE[a.risk].color }}>{RISK_STYLE[a.risk].icon}</span>
              <div>
                <p><strong>{RISK_STYLE[a.risk].label}</strong> · {a.message}</p>
                <p className="text-xs text-muted tabular">
                  expected by {clock(a.expected_time)} · ~{a.predicted_vehicles.toFixed(0)} vehicles on approach · confidence: not available
                  {a.warmup ? " · calendar-average forecast" : ""}
                </p>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export function DecisionFeed({ snap }: { snap: Snapshot | null }) {
  const d = snap?.decision;
  return (
    <section className="card p-4" aria-label="Controller explanation">
      <h2 className="text-sm font-semibold">Why the lights are doing this</h2>
      <p className="mt-1 text-sm">{d?.headline ?? "Start a simulation to see the controller's reasoning."}</p>
      {d && d.facts.length > 0 && (
        <ul className="mt-1 list-disc pl-5 text-sm text-ink-2">{d.facts.map((f) => <li key={f}>{f}</li>)}</ul>
      )}
      <h3 className="mt-3 text-xs text-muted">Recent signal changes</h3>
      <ol className="mt-1 max-h-60 space-y-1 overflow-auto text-sm">
        {(snap?.recent_actions ?? []).filter((a) => a.phase.endsWith("YELLOW")).slice(0, 6).map((a) => (
          <li key={a.sim_time} className="border-t border-line pt-1">
            <span className="tabular text-muted">{clock(a.timestamp)}</span>{" "}
            <span className="text-xs text-muted">[{CONTROLLER_LABEL[a.controller_type] ?? a.controller_type}]</span>{" "}
            {a.explanation.headline}
            {a.explanation.facts.length > 0 && (
              <span className="block text-xs text-ink-2">{a.explanation.facts.join(" · ")}</span>
            )}
          </li>
        ))}
      </ol>
    </section>
  );
}

export function MetricTiles({ snap }: { snap: Snapshot | null }) {
  const m = snap?.metrics ?? {};
  const junctions = snap?.intersections ? Object.values(snap.intersections) : [];
  const network = junctions.length > 1;
  const haltedNow = network
    ? junctions.reduce((s, j) => s + DIRECTIONS.reduce((t, d) => t + j.directions[d].queue_length, 0), 0)
    : snap ? DIRECTIONS.reduce((s, d) => s + snap.directions[d].queue_length, 0) : null;
  const tiles: [string, string][] = [
    [network ? "Avg halted vehicles (network)" : "Avg halted vehicles",
     m.avg_queue_length != null ? m.avg_queue_length.toFixed(1) : "–"],
    [network ? "Longest queue so far (any approach)" : "Longest queue so far",
     m.max_queue_length != null ? `${m.max_queue_length}` : "–"],
    [network ? "Halted now (network)" : "Halted now", haltedNow != null ? `${haltedNow}` : "–"],
  ];
  return (
    <section className="grid grid-cols-3 gap-3" aria-label="Running metrics">
      {tiles.map(([label, value]) => (
        <div key={label} className="card p-3">
          <p className="text-xs text-muted">{label}</p>
          <p className="mt-1 text-2xl font-semibold">{value}</p>
        </div>
      ))}
    </section>
  );
}
