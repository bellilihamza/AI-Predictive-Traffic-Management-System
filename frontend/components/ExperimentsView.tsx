"use client";

import { useEffect, useMemo, useState } from "react";
import { api, CONTROLLER_LABEL, Experiments, NETWORK_LABEL } from "@/lib/api";
import { ControllerBars } from "./Charts";

const COLUMNS: [string, string, string][] = [
  ["avg_waiting_time", "Avg wait", "s"],
  ["avg_queue_length", "Avg queue", "veh"],
  ["max_queue_length", "Max queue", "veh"],
  ["avg_travel_time", "Travel time", "s"],
  ["worst_direction_avg_wait", "Worst approach wait", "s"],
  ["am_peak_avg_waiting_time", "AM peak wait", "s"],
  ["pm_peak_avg_waiting_time", "PM peak wait", "s"],
  ["incident_avg_waiting_time", "Incident wait", "s"],
];

function label(name: string): string {
  const base = name.split("(")[0];
  return (CONTROLLER_LABEL[base] ?? base) + (name.includes("(") ? ` ${name.slice(name.indexOf("("))}` : "");
}

export function ExperimentsView() {
  const [data, setData] = useState<Experiments | null>(null);
  const [selected, setSelected] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.experiments().then((d) => {
      setData(d);
      // Open on the newest test run that compares controllers (a run of one controller alone stays selectable).
      const tests = d.day_evaluations.filter((e) => e.split === "test");
      const comparisons = tests.filter((e) => e.summary.length > 1);
      const latest = comparisons[comparisons.length - 1] ?? tests[tests.length - 1]
        ?? d.day_evaluations[d.day_evaluations.length - 1];
      if (latest) setSelected(latest.id);
    }).catch((e) => setError(e.message));
  }, []);

  const evaluation = data?.day_evaluations.find((e) => e.id === selected);
  const rows = useMemo(() => {
    const order = Object.keys(CONTROLLER_LABEL);
    const rank = (c: string) => { const i = order.indexOf(c.split("(")[0]); return i < 0 ? order.length : i; };
    return [...(evaluation?.summary ?? [])].sort((a, b) => rank(String(a.controller)) - rank(String(b.controller)));
  }, [evaluation]);
  const bars = rows.map((r) => ({ name: label(String(r.controller)), value: Number(r.avg_waiting_time) }));

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Experiments</h1>
      <p className="text-sm text-ink-2">
        Whole synthetic days evaluated per controller (same demand and seeds for every controller). Means over the days
        listed. Full analysis in <code>docs/experiments.md</code>; numbers come from <code>scripts/evaluate_days.py</code>.
      </p>
      {error && <p role="alert" className="text-sm" style={{ color: "var(--critical)" }}>⚠ {error}</p>}
      {data && (
        <section className="card flex flex-wrap items-end gap-3 p-4">
          <div>
            <label htmlFor="eval" className="mb-1 block text-xs text-muted">Evaluation</label>
            <select id="eval" className="rounded-md border border-line bg-surface px-2 py-1.5 text-sm" value={selected}
                    onChange={(e) => setSelected(e.target.value)}>
              {data.day_evaluations.map((e) => (
                <option key={e.id} value={e.id}>
                  {e.id} ({NETWORK_LABEL[e.network ?? "single"] ?? e.network}, {e.split}, {e.days.length} days)
                </option>
              ))}
            </select>
          </div>
          {evaluation && (
            <p className="text-sm text-ink-2">
              {NETWORK_LABEL[evaluation.network ?? "single"] ?? evaluation.network} · days {evaluation.days[0]} …{" "}
              {evaluation.days[evaluation.days.length - 1]}
              {evaluation.network && evaluation.network !== "single" ? " · queues summed over all junctions" : ""}
            </p>
          )}
        </section>
      )}
      {bars.length > 0 && <ControllerBars data={bars} metric="avg wait" label="Average waiting time per vehicle (s, lower is better)" unit="s" />}
      {rows.length > 0 && (
        <section className="card overflow-x-auto p-4" aria-label="All metrics per controller">
          <table className="w-full text-sm tabular">
            <thead className="text-xs text-muted">
              <tr>
                <th className="py-1 text-left font-normal">Controller</th>
                {COLUMNS.filter(([k]) => k in rows[0]).map(([k, l, u]) => <th key={k} className="text-right font-normal">{l} ({u})</th>)}
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={String(r.controller)} className="border-t border-line">
                  <td className="py-1">{label(String(r.controller))}</td>
                  {COLUMNS.filter(([k]) => k in rows[0]).map(([k]) => (
                    <td key={k} className="text-right">{r[k] == null ? "–" : Number(r[k]).toFixed(2)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </div>
  );
}
