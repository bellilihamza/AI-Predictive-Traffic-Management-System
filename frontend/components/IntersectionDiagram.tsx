import { Direction, DIRECTION_COLOR, DirectionState } from "@/lib/api";

type Light = "G" | "Y" | "R";

export function lightFor(direction: Direction, phase: string): Light {
  const ns = direction === "north" || direction === "south";
  const served = phase.startsWith(ns ? "NS_" : "EW_");
  if (!served) return "R";
  return phase.endsWith("GREEN") ? "G" : "Y";
}

const LIGHT_STYLE: Record<Light, { fill: string; label: string }> = {
  G: { fill: "var(--good)", label: "green" },
  Y: { fill: "var(--warning)", label: "yellow" },
  R: { fill: "var(--critical)", label: "red" },
};

// Geometry: 400x400 viewBox, junction box 140..260. Inbound lanes are on the driver's right
// (right-hand traffic): vehicles from the north drive down on the west half of the north arm.
const ARMS: Record<Direction, { lane: [number, number, number, number]; signal: [number, number]; label: [number, number]; anchor: "start" | "middle" | "end" }> = {
  north: { lane: [170, 112, 170, 0], signal: [170, 126], label: [210, 22], anchor: "start" },
  south: { lane: [230, 288, 230, 400], signal: [230, 274], label: [190, 366], anchor: "end" },
  east: { lane: [288, 170, 400, 170], signal: [274, 170], label: [388, 205], anchor: "end" },
  west: { lane: [112, 230, 0, 230], signal: [126, 230], label: [12, 205], anchor: "start" },
};
const QUEUE_SCALE = 30; // vehicles that fill the drawn arm (2 lanes x 300 m is ~80 at jam density)

export function IntersectionDiagram({ directions, phase }: { directions: Record<Direction, DirectionState> | null; phase: string | null }) {
  return (
    <figure className="card p-3" aria-label="Intersection diagram">
      <svg viewBox="0 0 400 400" className="mx-auto h-auto w-full max-w-[420px]" role="img"
           aria-label="Four-arm intersection with queues and signal states">
        {/* roads */}
        <rect x="140" y="0" width="120" height="400" style={{ fill: "var(--surface-2)" }} />
        <rect x="0" y="140" width="400" height="120" style={{ fill: "var(--surface-2)" }} />
        <line x1="200" y1="0" x2="200" y2="140" style={{ stroke: "var(--axis)" }} strokeWidth="1" />
        <line x1="200" y1="260" x2="200" y2="400" style={{ stroke: "var(--axis)" }} strokeWidth="1" />
        <line x1="0" y1="200" x2="140" y2="200" style={{ stroke: "var(--axis)" }} strokeWidth="1" />
        <line x1="260" y1="200" x2="400" y2="200" style={{ stroke: "var(--axis)" }} strokeWidth="1" />
        {(Object.keys(ARMS) as Direction[]).map((d) => {
          const arm = ARMS[d];
          const state = directions?.[d];
          const [x1, y1, x2, y2] = arm.lane;
          const frac = Math.min(1, (state?.queue_length ?? 0) / QUEUE_SCALE);
          const qx = x1 + (x2 - x1) * frac;
          const qy = y1 + (y2 - y1) * frac;
          const light = phase ? lightFor(d, phase) : "R";
          return (
            <g key={d}>
              {/* queue: thick bar from the stop line outwards, in the approach's identity colour */}
              {frac > 0 && (
                <line x1={x1} y1={y1} x2={qx} y2={qy} style={{ stroke: DIRECTION_COLOR[d] }} strokeWidth="18"
                      strokeLinecap="butt">
                  <title>{`${d}: ${state?.queue_length ?? 0} halted vehicles`}</title>
                </line>
              )}
              {/* signal head: status colour + letter, never colour alone */}
              <circle cx={arm.signal[0]} cy={arm.signal[1]} r="11" style={{ fill: LIGHT_STYLE[light].fill, stroke: "var(--surface)" }} strokeWidth="2">
                <title>{`${d} signal: ${LIGHT_STYLE[light].label}`}</title>
              </circle>
              <text x={arm.signal[0]} y={arm.signal[1] + 4} textAnchor="middle" fontSize="11" fontWeight="700"
                    fill={light === "Y" ? "#0b0b0b" : "#ffffff"}>{light}</text>
              <text x={arm.label[0]} y={arm.label[1]} textAnchor={arm.anchor} fontSize="13" fontWeight="600"
                    style={{ fill: "var(--text-primary)" }}>{d.toUpperCase()}</text>
              <text x={arm.label[0]} y={arm.label[1] + 15} textAnchor={arm.anchor} fontSize="11"
                    style={{ fill: "var(--text-secondary)" }} className="tabular">
                {state ? `queue ${state.queue_length} · ${state.vehicle_count} veh` : "–"}
              </text>
            </g>
          );
        })}
        <rect x="140" y="140" width="120" height="120" fill="none" style={{ stroke: "var(--axis)" }} strokeWidth="1" />
      </svg>
      <figcaption className="mt-1 text-center text-xs text-muted">
        Bars: halted vehicles per approach (full arm ≈ {QUEUE_SCALE}). Lights: G green · Y yellow · R red.
      </figcaption>
    </figure>
  );
}
