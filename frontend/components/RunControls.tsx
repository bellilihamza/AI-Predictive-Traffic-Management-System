"use client";

import { useEffect, useState } from "react";
import { api, CONTROLLER_LABEL, NETWORK_LABEL, RunStatus, SimulationOptions } from "@/lib/api";

const SPEEDS = [1, 5, 10, 30, 60, 0];

export function RunControls({ status, onStatus, onOptions }: {
  status: RunStatus | null;
  onStatus: (s: RunStatus) => void;
  onOptions?: (o: SimulationOptions) => void;
}) {
  const [options, setOptions] = useState<SimulationOptions | null>(null);
  const [emergencyPriority, setEmergencyPriority] = useState(true);
  const [network, setNetwork] = useState("single");
  const [source, setSource] = useState<"scenario" | "day">("day");
  const [scenario, setScenario] = useState("morning_peak");
  const [day, setDay] = useState("");
  const [startTime, setStartTime] = useState("07:15");
  const [controller, setController] = useState("adaptive");
  const [speed, setSpeed] = useState(10);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api
      .options(network)
      .then((o) => {
        const live = o.status.status === "running" || o.status.status === "starting";
        if (live && o.status.network && o.status.network !== network) {
          setNetwork(o.status.network);   // show the running simulation's network (refetches its options)
          return;
        }
        setOptions(o);
        onOptions?.(o);
        onStatus(o.status);
        const test = o.days.find((d) => d.split === "test") ?? o.days[o.days.length - 1];
        setDay(test ? test.date : "");
        setSource(o.days.length ? "day" : "scenario");
        setScenario((current) =>
          o.scenarios.some((s) => s.name === current) ? current : o.scenarios.find((s) => s.name.endsWith("peak"))?.name ?? o.scenarios[0]?.name ?? "");
        setController((current) => (o.controllers.find((c) => c.name === current)?.available ? current : "adaptive"));
      })
      .catch((e) => setError(`Cannot reach the API: ${e.message}. Start it with: uvicorn backend.app.main:app`));
  }, [onStatus, onOptions, network]);

  const running = status?.status === "running" || status?.status === "starting";

  async function act(fn: () => Promise<unknown>) {
    setBusy(true);
    setError(null);
    try {
      await fn();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const start = () =>
    act(async () => {
      const body =
        source === "scenario"
          ? { controller, network, scenario, speed, seed: 42, emergency_priority: emergencyPriority }
          : { controller, network, day, start_time: startTime, speed, seed: 42, emergency_priority: emergencyPriority };
      onStatus(await api.run(body));
    });

  const label = "block text-xs text-muted mb-1";
  const input = "w-full rounded-md border border-line bg-surface px-2 py-1.5 text-sm";

  return (
    <section className="card p-4" aria-label="Simulation controls">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-7">
        <div>
          <label className={label} htmlFor="network">Network</label>
          <select id="network" className={input} value={network} disabled={running}
                  title={running ? "Stop the running simulation to change the network" : undefined}
                  onChange={(e) => setNetwork(e.target.value)}>
            {(options?.networks ?? ["single"]).map((n) => <option key={n} value={n}>{NETWORK_LABEL[n] ?? n}</option>)}
          </select>
        </div>
        <div>
          <label className={label} htmlFor="source">Traffic</label>
          <select id="source" className={input} value={source} onChange={(e) => setSource(e.target.value as "scenario" | "day")}>
            <option value="day">Synthetic day</option>
            <option value="scenario">Scenario</option>
          </select>
        </div>
        {source === "day" ? (
          <>
            <div>
              <label className={label} htmlFor="day">Day</label>
              <select id="day" className={input} value={day} onChange={(e) => setDay(e.target.value)}>
                {options?.days.map((d) => (
                  <option key={d.date} value={d.date}>
                    {d.date} · {d.day_type} · {d.split}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className={label} htmlFor="start">Start at</label>
              <input id="start" type="time" min="06:00" max="21:59" className={input} value={startTime}
                     onChange={(e) => setStartTime(e.target.value)} />
            </div>
          </>
        ) : (
          <div className="col-span-2">
            <label className={label} htmlFor="scenario">Scenario</label>
            <select id="scenario" className={input} value={scenario} onChange={(e) => setScenario(e.target.value)}>
              {options?.scenarios.filter((s) => !s.emergency).map((s) => (
                <option key={s.name} value={s.name}>{s.name} — {s.description}</option>
              ))}
              {options?.scenarios.some((s) => s.emergency) && (
                <optgroup label="Emergency vehicles">
                  {options.scenarios.filter((s) => s.emergency).map((s) => (
                    <option key={s.name} value={s.name}>🚨 {s.name} — {s.description}</option>
                  ))}
                </optgroup>
              )}
            </select>
          </div>
        )}
        <div>
          <label className={label} htmlFor="controller">Controller</label>
          <select id="controller" className={input} value={controller} onChange={(e) => setController(e.target.value)}>
            {options?.controllers.map((c) => (
              <option key={c.name} value={c.name} disabled={!c.available} title={c.reason}>
                {CONTROLLER_LABEL[c.name] ?? c.name}{c.available ? "" : " (unavailable)"}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className={label} htmlFor="speed">Speed</label>
          <select id="speed" className={input} value={speed}
                  onChange={(e) => {
                    const v = Number(e.target.value);
                    setSpeed(v);
                    if (running) act(() => api.speed(v));
                  }}>
            {SPEEDS.map((s) => <option key={s} value={s}>{s === 0 ? "max" : `${s}×`}</option>)}
          </select>
        </div>
        <div className="flex items-end gap-2">
          {running ? (
            <>
              <button className="flex-1 rounded-md border border-line px-3 py-1.5 text-sm hover:bg-surface-2"
                      disabled={busy} onClick={() => act(async () => { await api.activate(controller); })}
                      title="Hand the running simulation to the selected controller (safety layer keeps phase timing)">
                Switch
              </button>
              <button className="flex-1 rounded-md bg-ink px-3 py-1.5 text-sm text-page" disabled={busy}
                      onClick={() => act(async () => onStatus(await api.stop()))}>
                Stop
              </button>
            </>
          ) : (
            <button className="w-full rounded-md bg-accent px-3 py-1.5 text-sm font-medium text-white disabled:opacity-50"
                    disabled={busy || !options} onClick={start}>
              Start
            </button>
          )}
        </div>
      </div>
      <label className="mt-3 flex items-center gap-2 text-xs text-ink-2">
        <input type="checkbox" checked={emergencyPriority} disabled={running}
               onChange={(e) => setEmergencyPriority(e.target.checked)} />
        Emergency vehicle priority (green corridors) — off = emergency vehicles are only tracked
      </label>
      <p className="mt-2 text-xs text-ink-2" role="status">
        {status ? (
          <>
            Status: <strong>{status.status}</strong>
            {status.network && status.network !== "single" ? ` · ${NETWORK_LABEL[status.network] ?? status.network}` : ""}
            {status.source ? ` · ${status.source}` : ""}
            {status.controller ? ` · ${CONTROLLER_LABEL[status.controller] ?? status.controller}` : ""}
            {status.prediction_model ? ` · forecasts: ${status.prediction_model}` : ""}
            {status.emergency_priority === false ? " · emergency priority off" : ""}
          </>
        ) : "Status: unknown"}
      </p>
      {(error || status?.error) && (
        <p className="mt-2 text-sm" style={{ color: "var(--critical)" }} role="alert">⚠ {error ?? status?.error}</p>
      )}
    </section>
  );
}
