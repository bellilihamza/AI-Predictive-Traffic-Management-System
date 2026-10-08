"use client";

import { useEffect, useState } from "react";
import { api, Direction, DIRECTION_COLOR, DIRECTIONS, EmergencySnapshot, JunctionState, NetworkTopology } from "@/lib/api";
import { EmergencyBadge } from "./EmergencyPanel";
import { lightFor } from "./IntersectionDiagram";

const SIZE = 600;
const MARGIN = 24;
const BOX = 20; // half size of a junction box
const QUEUE_SCALE = 30; // halted vehicles that fill an arm, as in the single-intersection diagram
const LIGHT_FILL = { G: "var(--good)", Y: "var(--warning)", R: "var(--critical)" } as const;
const LIGHT_NAME = { G: "green", Y: "yellow", R: "red" } as const;

// Unit vector (SVG coordinates, y down) from a junction towards where an approach's vehicles come from,
// and the lane offset (right-hand traffic: vehicles from the north drive on the west half of the arm).
const ARM: Record<Direction, { v: [number, number]; lane: [number, number] }> = {
  north: { v: [0, -1], lane: [-7, 0] },
  south: { v: [0, 1], lane: [7, 0] },
  east: { v: [1, 0], lane: [0, -7] },
  west: { v: [-1, 0], lane: [0, 7] },
};

function useTopology(name: string | undefined) {
  const [topology, setTopology] = useState<NetworkTopology | null>(null);
  useEffect(() => {
    if (!name) return;
    let cancelled = false;
    api.network(name).then((t) => { if (!cancelled) setTopology(t); }).catch(() => undefined);
    return () => { cancelled = true; };
  }, [name]);
  return topology?.name === name ? topology : null;
}

/** 2×2 (or any) network: junction phases, queues per approach, vehicles on the links; click a junction to inspect it. */
export function NetworkDiagram({ network, junctions, selected, onSelect, emergency }: {
  network: string;
  junctions: Record<string, JunctionState>;
  selected: string;
  onSelect: (id: string) => void;
  emergency?: EmergencySnapshot | null;
}) {
  const topology = useTopology(network);
  if (!topology) {
    return <figure className="card p-3 text-sm text-muted" aria-label="Network diagram">Loading network…</figure>;
  }
  const points = [...topology.junctions, ...topology.entries];
  const xs = points.map((p) => p.x);
  const ys = points.map((p) => p.y);
  const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)) || 1;
  const scale = (SIZE - 2 * MARGIN) / span;
  const pos = (p: { x: number; y: number }): [number, number] =>
    [MARGIN + (p.x - Math.min(...xs)) * scale, MARGIN + (Math.max(...ys) - p.y) * scale];
  const at = Object.fromEntries(topology.junctions.map((j) => [j.id, pos(j)]));

  // Where each approach comes from: the upstream junction or the entry point.
  const origin = (id: string, d: Direction): [number, number] | null => {
    const link = topology.links.find((l) => l.to === id && l.direction === d);
    if (link) return at[link.from];
    const entry = topology.entries.find((e) => e.junction === id && e.direction === d);
    return entry ? pos(entry) : null;
  };
  const roads: [number, number, number, number][] = [];
  for (const j of topology.junctions) {
    for (const d of DIRECTIONS) {
      const o = origin(j.id, d);
      if (o) roads.push([at[j.id][0], at[j.id][1], o[0], o[1]]);
    }
  }
  // One label per internal link: vehicles on it in both directions.
  const linkLabels = topology.links
    .filter((l) => l.from < l.to)
    .map((l) => {
      const back = topology.links.find((b) => b.from === l.to && b.to === l.from);
      const vehicles = (junctions[l.to]?.directions[l.direction].vehicle_count ?? 0) +
        (back ? junctions[back.to]?.directions[back.direction].vehicle_count ?? 0 : 0);
      const [x1, y1] = at[l.from];
      const [x2, y2] = at[l.to];
      return { key: `${l.from}-${l.to}`, x: (x1 + x2) / 2, y: (y1 + y2) / 2, vertical: x1 === x2, vehicles };
    });
  // Green corridors: from where each active emergency vehicle enters through the junctions on its route.
  const corridors = (emergency?.vehicles ?? [])
    .filter((v) => !["COMPLETED", "CANCELLED"].includes(v.corridor.state) && v.corridor.junctions.length > 0)
    .map((v) => {
      const first = v.corridor.junctions[0];
      const start = origin(first.junction_id, first.direction);
      const points = [...(start ? [start] : []), ...v.corridor.junctions.map((j) => at[j.junction_id]).filter(Boolean)];
      return { id: v.id, icon: v.icon, points: points.map(([x, y]) => `${x},${y}`).join(" ") };
    });

  return (
    <figure className="card p-3" aria-label="Network diagram">
      <svg viewBox={`0 0 ${SIZE} ${SIZE}`} className="mx-auto h-auto w-full max-w-[460px]" role="group"
           aria-label="Network of signalised junctions with queues and signal states">
        {roads.map(([x1, y1, x2, y2], i) => (
          <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} style={{ stroke: "var(--surface-2)" }} strokeWidth="30"
                pointerEvents="none" />
        ))}
        {corridors.map((c) => (
          <polyline key={c.id} points={c.points} fill="none" style={{ stroke: "var(--critical)" }} strokeWidth="8"
                    strokeOpacity="0.45" strokeDasharray="14 8" strokeLinejoin="round" pointerEvents="none">
            <title>{`Green corridor for ${c.id}`}</title>
          </polyline>
        ))}
        {linkLabels.map((l) => (
          <text key={l.key} x={l.vertical ? l.x + 22 : l.x} y={l.vertical ? l.y + 4 : l.y - 22}
                textAnchor={l.vertical ? "start" : "middle"} fontSize="12" className="tabular"
                style={{ fill: "var(--text-secondary)" }}>
            {l.vehicles} veh
          </text>
        ))}
        {topology.junctions.map((j) => {
          const state = junctions[j.id];
          const [cx, cy] = at[j.id];
          return (
            <g key={`arms-${j.id}`}>
              {DIRECTIONS.map((d) => {
                const o = origin(j.id, d);
                const q = state?.directions[d].queue_length ?? 0;
                if (!o) return null;
                const arm = ARM[d];
                const length = Math.hypot(o[0] - cx, o[1] - cy) - 2 * BOX;
                const frac = Math.min(1, q / QUEUE_SCALE);
                const x1 = cx + arm.v[0] * BOX + arm.lane[0];
                const y1 = cy + arm.v[1] * BOX + arm.lane[1];
                const light = state ? lightFor(d, state.signal.phase) : "R";
                return (
                  <g key={d}>
                    {frac > 0 && (
                      <line x1={x1} y1={y1} x2={x1 + arm.v[0] * length * frac} y2={y1 + arm.v[1] * length * frac}
                            style={{ stroke: DIRECTION_COLOR[d] }} strokeWidth="10">
                        <title>{`${j.id} ${d}: ${q} halted vehicles`}</title>
                      </line>
                    )}
                    <circle cx={x1 + arm.v[0] * 3} cy={y1 + arm.v[1] * 3} r="5"
                            style={{ fill: LIGHT_FILL[light], stroke: "var(--surface)" }} strokeWidth="1.5">
                      <title>{`${j.id} ${d} signal: ${LIGHT_NAME[light]}`}</title>
                    </circle>
                  </g>
                );
              })}
            </g>
          );
        })}
        {topology.junctions.map((j) => {
          const state = junctions[j.id];
          const [cx, cy] = at[j.id];
          const isSelected = j.id === selected;
          const halted = state ? DIRECTIONS.reduce((s, d) => s + state.directions[d].queue_length, 0) : 0;
          return (
            <g key={j.id}>
              <g role="button" tabIndex={0} aria-pressed={isSelected} className="cursor-pointer"
                 aria-label={`Junction ${j.id}: ${halted} halted vehicles${isSelected ? " (selected)" : ""}`}
                 onClick={() => onSelect(j.id)}
                 onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onSelect(j.id); } }}>
                <rect x={cx - BOX} y={cy - BOX} width={2 * BOX} height={2 * BOX} rx="4"
                      style={{ fill: "var(--surface)", stroke: isSelected ? "var(--accent)" : "var(--axis)" }}
                      strokeWidth={isSelected ? 3 : 1} />
                <text x={cx} y={cy + 5} textAnchor="middle" fontSize="15" fontWeight="700"
                      style={{ fill: "var(--text-primary)" }}>{j.id}</text>
              </g>
              <text x={cx + BOX + 6} y={cy + BOX + 14} fontSize="12" className="tabular" aria-hidden
                    style={{ fill: "var(--text-secondary)" }}>{state ? `${halted} halted` : "–"}</text>
              {state?.emergency_status && (
                <text x={cx + BOX + 6} y={cy + BOX + 29} fontSize="12" fontWeight="700" aria-hidden
                      style={{ fill: "var(--text-primary)" }}>
                  {`${state.emergency_status.icon} ${state.emergency_status.state}`}
                </text>
              )}
            </g>
          );
        })}
      </svg>
      <figcaption className="mt-1 text-center text-xs text-muted">
        Click a junction to inspect it. Bars: halted vehicles per approach (full arm ≈ {QUEUE_SCALE}); dots: signal per
        approach (green · yellow · red, hover for the name); labels: vehicles on each link; dashed red path: emergency
        green corridor, with each junction&apos;s corridor state under it.
      </figcaption>
    </figure>
  );
}

/** Compact per-junction overview next to the network diagram. */
export function JunctionTable({ junctions, selected, onSelect }: {
  junctions: Record<string, JunctionState>;
  selected: string;
  onSelect: (id: string) => void;
}) {
  return (
    <section className="card p-4" aria-label="Junctions">
      <h2 className="text-sm font-semibold">Junctions</h2>
      <table className="mt-2 w-full text-sm">
        <thead className="text-xs text-muted">
          <tr>
            <th className="pr-3 text-left font-normal">Junction</th>
            <th className="text-left font-normal">Phase</th>
            <th className="text-right font-normal">Halted</th>
            <th className="text-left font-normal pl-3">Last decision</th>
            <th className="text-left font-normal pl-3">Emergency</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(junctions).map(([id, j]) => (
            <tr key={id} className="border-t border-line align-top">
              <td className="py-1">
                <button className="rounded px-1.5 font-semibold hover:bg-surface-2" aria-pressed={id === selected}
                        style={id === selected ? { outline: "2px solid var(--accent)" } : undefined}
                        onClick={() => onSelect(id)}>
                  {id}
                </button>
              </td>
              <td className="py-1 text-xs">{j.signal.phase.replace("_", " ")} · {j.signal.time_in_phase.toFixed(0)} s</td>
              <td className="py-1 text-right tabular">{DIRECTIONS.reduce((s, d) => s + j.directions[d].queue_length, 0)}</td>
              <td className="py-1 pl-3 text-xs text-ink-2">{j.decision.headline}</td>
              <td className="py-1 pl-3">{j.emergency_status ? <EmergencyBadge status={j.emergency_status} /> : <span className="text-xs text-muted">–</span>}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
