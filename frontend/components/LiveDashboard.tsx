"use client";

import { useState } from "react";
import { junctionIds, junctionView, NETWORK_LABEL, SimulationOptions } from "@/lib/api";
import { useLiveFeed } from "@/lib/useLiveFeed";
import { LiveQueueChart } from "./Charts";
import { EmergencyLog, EmergencyPanel } from "./EmergencyPanel";
import { IntersectionDiagram } from "./IntersectionDiagram";
import { JunctionTable, NetworkDiagram } from "./NetworkDiagram";
import { AlertsPanel, DecisionFeed, DirectionCards, ForecastPanel, MetricTiles, SignalCard } from "./Panels";
import { RunControls } from "./RunControls";

export function LiveDashboard() {
  const { snapshot, status, series, connected, setStatus } = useLiveFeed();
  const [selected, setSelected] = useState<string | null>(null);
  const [options, setOptions] = useState<SimulationOptions | null>(null);
  const running = status?.status === "running" || status?.status === "starting";
  const runStatus = snapshot && status?.status === "starting" ? { ...status, status: "running" as const } : status;
  const ids = junctionIds(snapshot);
  const isNetwork = ids.length > 1;
  const junction = isNetwork ? (selected && ids.includes(selected) ? selected : ids[0]) : null;
  const view = junctionView(snapshot, junction);
  return (
    <div className="space-y-4">
      <div className="flex items-baseline justify-between gap-2">
        <h1 className="text-lg font-semibold">
          {isNetwork ? `Live network · ${NETWORK_LABEL[snapshot?.network ?? ""] ?? snapshot?.network}` : "Live intersection"}
        </h1>
        <span className="text-xs text-muted" role="status">
          <span aria-hidden style={{ color: connected ? "var(--good)" : "var(--critical)" }}>●</span>{" "}
          {connected ? "connected" : "connecting to API…"}
        </span>
      </div>
      <RunControls status={runStatus} onStatus={setStatus} onOptions={setOptions} />
      {snapshot?.emergency && (
        <div className="grid gap-4 lg:grid-cols-2">
          <EmergencyPanel emergency={snapshot.emergency} running={running} options={options?.emergency} />
          <EmergencyLog emergency={snapshot.emergency} />
        </div>
      )}
      {isNetwork && snapshot?.intersections && junction && (
        <>
          <div className="grid gap-4 lg:grid-cols-2">
            <NetworkDiagram network={snapshot.network ?? "grid"} junctions={snapshot.intersections}
                            selected={junction} onSelect={setSelected} emergency={snapshot.emergency} />
            <JunctionTable junctions={snapshot.intersections} selected={junction} onSelect={setSelected} />
          </div>
          <MetricTiles snap={snapshot} />
          <h2 className="pt-2 text-base font-semibold">Junction {junction}</h2>
        </>
      )}
      <div className="grid gap-4 lg:grid-cols-3">
        <IntersectionDiagram directions={view?.directions ?? null} phase={view?.signal.phase ?? null} />
        <div className="space-y-4">
          <SignalCard snap={view} />
          <AlertsPanel snap={view} />
        </div>
        <DecisionFeed snap={view} />
      </div>
      {!isNetwork && <MetricTiles snap={snapshot} />}
      <DirectionCards snap={view} />
      <div className="grid gap-4 lg:grid-cols-2">
        <LiveQueueChart data={series} prefix={junction ? `${junction}.` : ""}
                        title={junction ? `Halted vehicles per approach at junction ${junction}` : undefined} />
        <ForecastPanel snap={view} />
      </div>
    </div>
  );
}
