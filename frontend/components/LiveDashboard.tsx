"use client";

import { useLiveFeed } from "@/lib/useLiveFeed";
import { LiveQueueChart } from "./Charts";
import { IntersectionDiagram } from "./IntersectionDiagram";
import { AlertsPanel, DecisionFeed, DirectionCards, ForecastPanel, MetricTiles, SignalCard } from "./Panels";
import { RunControls } from "./RunControls";

export function LiveDashboard() {
  const { snapshot, status, series, connected, setStatus } = useLiveFeed();
  const runStatus = snapshot && status?.status === "starting" ? { ...status, status: "running" as const } : status;
  return (
    <div className="space-y-4">
      <div className="flex items-baseline justify-between gap-2">
        <h1 className="text-lg font-semibold">Live intersection</h1>
        <span className="text-xs text-muted" role="status">
          <span aria-hidden style={{ color: connected ? "var(--good)" : "var(--critical)" }}>●</span>{" "}
          {connected ? "connected" : "connecting to API…"}
        </span>
      </div>
      <RunControls status={runStatus} onStatus={setStatus} />
      <div className="grid gap-4 lg:grid-cols-3">
        <IntersectionDiagram directions={snapshot?.directions ?? null} phase={snapshot?.signal.phase ?? null} />
        <div className="space-y-4">
          <SignalCard snap={snapshot} />
          <AlertsPanel snap={snapshot} />
        </div>
        <DecisionFeed snap={snapshot} />
      </div>
      <MetricTiles snap={snapshot} />
      <DirectionCards snap={snapshot} />
      <div className="grid gap-4 lg:grid-cols-2">
        <LiveQueueChart data={series} />
        <ForecastPanel snap={snapshot} />
      </div>
    </div>
  );
}
