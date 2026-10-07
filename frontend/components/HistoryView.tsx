"use client";

import { useEffect, useState } from "react";
import { api, HistoryDay, NETWORK_LABEL, SimulationOptions } from "@/lib/api";
import { DayQueueChart, ForecastVsActual } from "./Charts";

const SPLIT_NOTE: Record<string, string> = {
  train: "training day — forecasts are in-sample (optimistic)",
  val: "validation day — used to select the model (slightly optimistic)",
  test: "test day — never used for fitting or selection",
  unused: "not part of the model's data window",
};

export function HistoryView() {
  const [networks, setNetworks] = useState<string[]>(["single"]);
  const [network, setNetwork] = useState("single");
  const [junctions, setJunctions] = useState<string[]>([]);
  const [junction, setJunction] = useState("");
  const [days, setDays] = useState<SimulationOptions["days"]>([]);
  const [run, setRun] = useState("");
  const [day, setDay] = useState<HistoryDay | null>(null);
  const [error, setError] = useState<string | null>(null);
  const key = `${network}/${run}/${junction}`;
  const loaded = day ? `${day.network ?? "single"}/${day.run_id}/${network === "single" ? "" : day.intersection_id}` : "";
  const loading = run !== "" && loaded !== key && !error;

  useEffect(() => {
    let cancelled = false;
    api.options(network).then((o) => {
      if (cancelled) return;
      setNetworks(o.networks);
      setJunctions(o.intersections);
      setJunction(network === "single" ? "" : o.intersections[0]);
      setDays(o.days);
      const test = o.days.find((d) => d.split === "test") ?? o.days[0];
      setRun(test ? test.run_id : "");
    }).catch((e) => setError(e.message));
    return () => { cancelled = true; };
  }, [network]);

  useEffect(() => {
    if (!run) return;
    let cancelled = false;
    api.history(run, network, junction || undefined)
      .then((d) => { if (!cancelled) { setDay(d); setError(null); } })
      .catch((e) => { if (!cancelled) setError(e.message); });
    return () => { cancelled = true; };
  }, [run, network, junction]);

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Historical traffic</h1>
      <section className="card flex flex-wrap items-end gap-3 p-4">
        <div>
          <label htmlFor="hnet" className="mb-1 block text-xs text-muted">Network</label>
          <select id="hnet" className="rounded-md border border-line bg-surface px-2 py-1.5 text-sm" value={network}
                  onChange={(e) => { setError(null); setDay(null); setRun(""); setNetwork(e.target.value); }}>
            {networks.map((n) => <option key={n} value={n}>{NETWORK_LABEL[n] ?? n}</option>)}
          </select>
        </div>
        {network !== "single" && (
          <div>
            <label htmlFor="hjunction" className="mb-1 block text-xs text-muted">Junction</label>
            <select id="hjunction" className="rounded-md border border-line bg-surface px-2 py-1.5 text-sm" value={junction}
                    onChange={(e) => { setError(null); setJunction(e.target.value); }}>
              {junctions.map((j) => <option key={j} value={j}>{j}</option>)}
            </select>
          </div>
        )}
        <div>
          <label htmlFor="hday" className="mb-1 block text-xs text-muted">Stored day (synthetic)</label>
          <select id="hday" className="rounded-md border border-line bg-surface px-2 py-1.5 text-sm" value={run}
                  onChange={(e) => { setError(null); setRun(e.target.value); }}>
            {days.map((d) => <option key={d.run_id} value={d.run_id}>{d.date} · {d.day_type} · {d.split}</option>)}
          </select>
        </div>
        {day && <p className="text-sm text-ink-2"><strong>{day.split}</strong>: {SPLIT_NOTE[day.split] ?? ""}</p>}
        {loading && <p className="text-sm text-muted">Loading…</p>}
      </section>
      {error && <p role="alert" className="text-sm" style={{ color: "var(--critical)" }}>⚠ {error}</p>}
      {!days.length && !error && (
        <p className="text-sm text-muted">
          No stored days. Generate them with python scripts/generate_history.py{network === "single" ? "" : ` --network ${network}`}.
        </p>
      )}
      {day && (
        <>
          {day.events.length > 0 && (
            <p className="text-sm text-ink-2">Injected incident: {day.events.map((e) => `${e.direction} ×${e.magnitude} from ${e.start.slice(11, 16)} to ${e.end.slice(11, 16)}`).join("; ")} (shaded).</p>
          )}
          <ForecastVsActual rows={day.rows} events={day.events} />
          <p className="text-xs text-muted">{day.forecast_note}</p>
          <DayQueueChart rows={day.rows} />
        </>
      )}
    </div>
  );
}
