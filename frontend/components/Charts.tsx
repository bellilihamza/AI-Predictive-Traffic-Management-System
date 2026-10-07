"use client";

import {
  Bar, BarChart, CartesianGrid, LabelList, Legend, Line, LineChart, ReferenceArea, ResponsiveContainer, Tooltip,
  XAxis, YAxis,
} from "recharts";
import { clock, DIRECTIONS, HistoryPoint } from "@/lib/api";
import { ThemeColors, useThemeColors } from "@/lib/useThemeColors";

const SERIES = ["--series-1", "--series-2", "--series-3", "--series-4"] as const;

function axisProps(c: ThemeColors) {
  return {
    stroke: c["--axis"],
    tick: { fill: c["--text-muted"], fontSize: 11 },
    tickLine: false,
  } as const;
}

function tooltipProps(c: ThemeColors) {
  return {
    contentStyle: { background: c["--surface"], border: `1px solid ${c["--axis"]}`, borderRadius: 8, fontSize: 12,
      color: c["--text-primary"] },
    labelStyle: { color: c["--text-secondary"] },
    cursor: { stroke: c["--axis"], strokeWidth: 1 },
  } as const;
}

function windowLabel(data: HistoryPoint[]): string {
  if (data.length < 2) return "Simulated time";
  const span = data[data.length - 1].sim_time - data[0].sim_time;
  return span < 120 ? `Last ${Math.round(span)} simulated seconds` : `Last ${Math.round(span / 60)} simulated minutes`;
}

/** Halted vehicles per approach over the last minutes of the live run (one axis, 4 series).
 *  On a network, ``prefix`` selects the junction ("A."). */
export function LiveQueueChart({ data, prefix = "", title }: { data: HistoryPoint[]; prefix?: string; title?: string }) {
  const c = useThemeColors();
  return (
    <figure className="card p-4" aria-label="Queue per approach over time">
      <figcaption className="text-sm font-semibold">{title ?? "Halted vehicles per approach"}</figcaption>
      <p className="text-xs text-muted">{windowLabel(data)}</p>
      <div className="mt-2 h-56">
        {data.length < 2 ? (
          <p className="text-sm text-muted">Waiting for data…</p>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data} margin={{ top: 4, right: 12, bottom: 0, left: 0 }}>
              <CartesianGrid stroke={c["--grid"]} vertical={false} />
              <XAxis dataKey="timestamp" tickFormatter={(t) => clock(String(t))} minTickGap={60} {...axisProps(c)} />
              <YAxis allowDecimals={false} width={44} {...axisProps(c)} />
              <Tooltip labelFormatter={(t) => clock(String(t))} {...tooltipProps(c)} />
              <Legend wrapperStyle={{ fontSize: 12, color: c["--text-secondary"] }} iconType="plainline" itemSorter={null} />
              {DIRECTIONS.map((d, i) => (
                <Line key={d} type="linear" dataKey={`${prefix}${d}_queue`} name={d} stroke={c[SERIES[i]]} strokeWidth={2}
                      dot={false} activeDot={{ r: 4, stroke: c["--surface"], strokeWidth: 2 }} isAnimationActive={false} />
              ))}
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>
    </figure>
  );
}

type Row = Record<string, number | string | null>;


/** Small multiples: per approach, arrivals in the next 5 minutes, actual vs model forecast. */
export function ForecastVsActual({ rows, events }: { rows: Row[]; events: { direction: string; start: string; end: string; magnitude: number }[] }) {
  const c = useThemeColors();
  const has = rows.some((r) => r.north_forecast_arrivals_next5 != null);
  if (!has) return <p className="text-sm text-muted">No forecast available (train a model with python -m src.prediction.train).</p>;
  return (
    <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
      {DIRECTIONS.map((d, i) => (
        <figure key={d} className="card p-3" aria-label={`${d}: forecast versus actual arrivals`}>
          <figcaption className="text-sm font-semibold">{d.toUpperCase()} — arrivals in the next 5 min</figcaption>
          <div className="mt-1 h-44">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={rows} margin={{ top: 4, right: 8, bottom: 0, left: 0 }}>
                <CartesianGrid stroke={c["--grid"]} vertical={false} />
                <XAxis dataKey="timestamp" tickFormatter={(t) => clock(String(t)).slice(0, 5)} minTickGap={50} {...axisProps(c)} />
                <YAxis width={44} {...axisProps(c)} />
                <Tooltip labelFormatter={(t) => clock(String(t))}
                         formatter={(v) => (typeof v === "number" ? v.toFixed(1) : v)} {...tooltipProps(c)} />
                <Legend wrapperStyle={{ fontSize: 11, color: c["--text-secondary"] }} iconType="plainline" itemSorter={null} />
                {events.filter((e) => e.direction === d).map((e) => (
                  <ReferenceArea key={e.start} x1={rows.find((r) => String(r.timestamp) >= e.start)?.timestamp as string}
                                 x2={rows.find((r) => String(r.timestamp) >= e.end)?.timestamp as string}
                                 fill={c["--axis"]} fillOpacity={0.35} ifOverflow="hidden"
                                 label={{ value: `surge ×${e.magnitude}`, fill: c["--text-secondary"], fontSize: 11, position: "insideTop" }} />
                ))}
                <Line type="linear" dataKey={`${d}_actual_arrivals_next5`} name="Actual" stroke={c[SERIES[i]]}
                      strokeWidth={2} dot={false} isAnimationActive={false} />
                <Line type="linear" dataKey={`${d}_forecast_arrivals_next5`} name="Forecast" stroke={c["--text-secondary"]}
                      strokeWidth={2} dot={false} isAnimationActive={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </figure>
      ))}
    </div>
  );
}

/** Mean queue per approach over a stored day (one axis, 4 series). */
export function DayQueueChart({ rows }: { rows: Row[] }) {
  const c = useThemeColors();
  return (
    <figure className="card p-4" aria-label="Mean halted vehicles per approach over the day">
      <figcaption className="text-sm font-semibold">Mean halted vehicles per approach (per minute)</figcaption>
      <div className="mt-2 h-56">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={rows} margin={{ top: 4, right: 12, bottom: 0, left: 0 }}>
            <CartesianGrid stroke={c["--grid"]} vertical={false} />
            <XAxis dataKey="timestamp" tickFormatter={(t) => clock(String(t)).slice(0, 5)} minTickGap={50} {...axisProps(c)} />
            <YAxis width={44} {...axisProps(c)} />
            <Tooltip labelFormatter={(t) => clock(String(t))}
                     formatter={(v) => (typeof v === "number" ? v.toFixed(1) : v)} {...tooltipProps(c)} />
            <Legend wrapperStyle={{ fontSize: 12, color: c["--text-secondary"] }} iconType="plainline" itemSorter={null} />
            {DIRECTIONS.map((d, i) => (
              <Line key={d} type="linear" dataKey={`${d}_queue_length`} name={d} stroke={c[SERIES[i]]} strokeWidth={2}
                    dot={false} isAnimationActive={false} />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </figure>
  );
}

/** One measure across controllers: single series, one colour, value at the bar tip. */
export function ControllerBars({ data, metric, label, unit }: { data: { name: string; value: number }[]; metric: string; label: string; unit: string }) {
  const c = useThemeColors();
  return (
    <figure className="card p-4" aria-label={label}>
      <figcaption className="text-sm font-semibold">{label}</figcaption>
      <div className="mt-2" style={{ height: 36 * data.length + 24 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ top: 0, right: 48, bottom: 0, left: 8 }} barCategoryGap={8}>
            <CartesianGrid stroke={c["--grid"]} horizontal={false} />
            <XAxis type="number" {...axisProps(c)} />
            <YAxis type="category" dataKey="name" width={150} {...axisProps(c)} />
            <Tooltip formatter={(v) => [`${Number(v).toFixed(2)} ${unit}`, metric]} {...tooltipProps(c)}
                     cursor={{ fill: c["--grid"], fillOpacity: 0.4 }} />
            <Bar dataKey="value" fill={c["--series-1"]} radius={[0, 4, 4, 0]} maxBarSize={24} isAnimationActive={false}>
              <LabelList dataKey="value" position="right" formatter={(v) => Number(v).toFixed(2)}
                         style={{ fill: c["--text-secondary"], fontSize: 11 }} />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </figure>
  );
}
