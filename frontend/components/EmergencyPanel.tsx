"use client";

import { useState } from "react";
import {
  api, clock, EMERGENCY_TYPE_LABEL, EmergencyJunctionStatus, EmergencySnapshot, priorityLabel, SimulationOptions,
} from "@/lib/api";

/** State chip: colour plus the state's name, never colour alone. */
const STATE_STYLE: Record<string, { color: string; label: string }> = {
  ACTIVE: { color: "var(--critical)", label: "ACTIVE" },
  PREPARING: { color: "var(--warning)", label: "PREPARING" },
  PLANNED: { color: "var(--text-muted)", label: "PLANNED" },
  PASSED: { color: "var(--good)", label: "PASSED" },
  CANCELLED: { color: "var(--text-muted)", label: "CANCELLED" },
};

export function StateChip({ state }: { state: string }) {
  const style = STATE_STYLE[state] ?? { color: "var(--text-muted)", label: state };
  return (
    <span className="inline-flex items-center gap-1 rounded-full border border-line px-1.5 text-[11px] font-semibold">
      <span aria-hidden className="inline-block h-2 w-2 rounded-full" style={{ background: style.color }} />
      {style.label}
    </span>
  );
}

/** One line for a junction's emergency status (signal card, junction table). */
export function EmergencyBadge({ status }: { status: EmergencyJunctionStatus }) {
  return (
    <span className="inline-flex flex-wrap items-center gap-1 text-xs">
      <span aria-hidden>{status.icon}</span>
      <strong>{status.vehicle_id}</strong>
      <StateChip state={status.state} />
      {status.eta != null && <span className="tabular text-muted">ETA {status.eta.toFixed(0)} s</span>}
    </span>
  );
}

export function EmergencyPanel({ emergency, running, options }: {
  emergency: EmergencySnapshot | null | undefined;
  running: boolean;
  options: SimulationOptions["emergency"] | undefined;
}) {
  const vehicles = (emergency?.vehicles ?? []).filter((v) => !["COMPLETED", "CANCELLED"].includes(v.corridor.state));
  const finished = (emergency?.vehicles ?? []).filter((v) => ["COMPLETED", "CANCELLED"].includes(v.corridor.state));
  return (
    <section className="card p-4" aria-label="Emergency vehicles">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-sm font-semibold">Emergency vehicles</h2>
        {emergency && (
          <span className="text-xs text-muted">
            priority {emergency.priority_enabled ? "ON" : "OFF (tracked only)"} · safety layer always applies
          </span>
        )}
      </div>
      {vehicles.length === 0 ? (
        <p className="mt-1 text-sm text-ink-2">No active emergency vehicle.</p>
      ) : (
        <ul className="mt-2 space-y-3">
          {vehicles.map((v) => {
            const next = v.corridor.junctions.find((j) => j.state !== "PASSED" && j.state !== "CANCELLED");
            return (
              <li key={v.id} className="border-t border-line pt-2 text-sm">
                <p className="font-semibold"><span aria-hidden>{v.icon}</span> {v.label} {v.id}</p>
                <dl className="mt-1 grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5">
                  <dt className="text-ink-2">Priority</dt>
                  <dd>{priorityLabel(v.priority_level)} ({v.priority_level})</dd>
                  <dt className="text-ink-2">ETA</dt>
                  <dd className="tabular">{next?.eta != null ? `${next.eta.toFixed(0)} s to ${next.junction_id}` : "–"}</dd>
                  <dt className="text-ink-2">Route</dt>
                  <dd className="flex flex-wrap items-center gap-1">
                    {v.corridor.junctions.map((j, i) => (
                      <span key={j.junction_id} className="inline-flex items-center gap-1">
                        {i > 0 && <span aria-hidden className="text-muted">→</span>}
                        <span className="font-semibold">{j.junction_id}</span>
                        <StateChip state={j.state} />
                      </span>
                    ))}
                    {v.corridor.junctions.length === 0 && <span className="text-muted">no signalised junction</span>}
                  </dd>
                  <dt className="text-ink-2">Status</dt>
                  <dd>{v.status.replace("_", " ").toUpperCase()} · corridor {v.corridor.state}</dd>
                </dl>
              </li>
            );
          })}
        </ul>
      )}
      {finished.length > 0 && (
        <p className="mt-2 text-xs text-muted">
          Finished: {finished.map((v) => `${v.icon} ${v.id} (${v.corridor.state.toLowerCase()})`).join(", ")}
        </p>
      )}
      {running && options && <DispatchForm options={options} />}
    </section>
  );
}

function DispatchForm({ options }: { options: NonNullable<SimulationOptions["emergency"]> }) {
  const [type, setType] = useState(options.types[0]?.type ?? "ambulance");
  const [origin, setOrigin] = useState(options.endpoints[0] ?? "");
  const [destination, setDestination] = useState(options.endpoints[1] ?? "");
  const [message, setMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const input = "rounded-md border border-line bg-surface px-2 py-1 text-sm";
  const send = async () => {
    setBusy(true);
    try {
      const r = await api.registerEmergency({ type, origin, destination });
      setMessage(r.detail);
    } catch (e) {
      setMessage(`⚠ ${(e as Error).message}`);
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="mt-3 border-t border-line pt-3">
      <p className="text-xs text-muted">Dispatch an emergency vehicle into the running simulation (it is then detected
        and prioritised like any other; signals are never set directly).</p>
      <div className="mt-2 flex flex-wrap items-end gap-2">
        <label className="text-xs text-muted">Type
          <select aria-label="Emergency type" className={`${input} ml-1`} value={type} onChange={(e) => setType(e.target.value)}>
            {options.types.map((t) => <option key={t.type} value={t.type}>{EMERGENCY_TYPE_LABEL[t.type] ?? t.type}</option>)}
          </select>
        </label>
        <label className="text-xs text-muted">From
          <select aria-label="Emergency origin" className={`${input} ml-1`} value={origin} onChange={(e) => setOrigin(e.target.value)}>
            {options.endpoints.map((p) => <option key={p} value={p}>{p}</option>)}
          </select>
        </label>
        <label className="text-xs text-muted">To
          <select aria-label="Emergency destination" className={`${input} ml-1`} value={destination}
                  onChange={(e) => setDestination(e.target.value)}>
            {options.endpoints.map((p) => <option key={p} value={p}>{p}</option>)}
          </select>
        </label>
        <button className="rounded-md border border-line px-3 py-1 text-sm hover:bg-surface-2 disabled:opacity-50"
                disabled={busy || origin === destination} onClick={send}>
          Dispatch
        </button>
      </div>
      {message && <p className="mt-1 text-xs" role="status">{message}</p>}
    </div>
  );
}

export function EmergencyLog({ emergency }: { emergency: EmergencySnapshot | null | undefined }) {
  const events = emergency?.events ?? [];
  return (
    <section className="card p-4" aria-label="Emergency event log">
      <h2 className="text-sm font-semibold">Emergency event log</h2>
      {events.length === 0 ? (
        <p className="mt-1 text-sm text-ink-2">No emergency events yet.</p>
      ) : (
        <ol className="mt-2 max-h-72 space-y-1 overflow-auto text-sm">
          {events.map((e, i) => (
            <li key={`${e.t}-${e.kind}-${e.vehicle_id}-${e.intersection_id}-${i}`} className="border-t border-line pt-1">
              <span className="tabular text-muted">{clock(e.timestamp)}</span>{" "}
              <span className="text-xs text-muted">[{e.kind}]</span> {e.message}
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
