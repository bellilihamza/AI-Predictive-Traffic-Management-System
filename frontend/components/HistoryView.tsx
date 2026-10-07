"use client";

import { useEffect, useState } from "react";
import { api, HistoryDay, SimulationOptions } from "@/lib/api";
import { DayQueueChart, ForecastVsActual } from "./Charts";

const SPLIT_NOTE: Record<string, string> = {
  train: "training day — forecasts are in-sample (optimistic)",
  val: "validation day — used to select the model (slightly optimistic)",
  test: "test day — never used for fitting or selection",
  unused: "not part of the model's data window",
};

export function HistoryView() {
  const [days, setDays] = useState<SimulationOptions["days"]>([]);
  const [run, setRun] = useState("");
  const [day, setDay] = useState<HistoryDay | null>(null);
  const [error, setError] = useState<string | null>(null);
  const loading = run !== "" && day?.run_id !== run && !error;

  useEffect(() => {
    api.historyDays().then((r) => {
      setDays(r.days);
      const test = r.days.find((d) => d.split === "test") ?? r.days[0];
      if (test) setRun(test.run_id);
    }).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    if (!run) return;
    let cancelled = false;
    api.history(run)
      .then((d) => { if (!cancelled) { setDay(d); setError(null); } })
      .catch((e) => { if (!cancelled) setError(e.message); });
    return () => { cancelled = true; };
  }, [run]);

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Historical traffic</h1>
      <section className="card flex flex-wrap items-end gap-3 p-4">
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
      {!days.length && !error && <p className="text-sm text-muted">No stored days. Generate them with python scripts/generate_history.py.</p>}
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
