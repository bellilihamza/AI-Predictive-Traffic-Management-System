"use client";

import { useEffect, useRef, useState } from "react";
import { api, HistoryPoint, RunStatus, Snapshot, WS_URL } from "./api";

const MAX_POINTS = 900;

function toPoint(s: Snapshot): HistoryPoint {
  const p: HistoryPoint = { sim_time: s.sim_time, timestamp: s.timestamp, phase: s.signal.phase, total_queue: 0 };
  let total = 0;
  for (const [d, v] of Object.entries(s.directions)) {
    p[`${d}_queue`] = v.queue_length;
    p[`${d}_wait`] = v.waiting_time;
    p[`${d}_vehicles`] = v.vehicle_count;
    total += v.queue_length;
  }
  p.total_queue = total;
  return p;
}

/** Live snapshots from /ws/live with automatic reconnect, plus a rolling series for charts. */
export function useLiveFeed() {
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
  const [status, setStatus] = useState<RunStatus | null>(null);
  const [series, setSeries] = useState<HistoryPoint[]>([]);
  const [connected, setConnected] = useState(false);
  const runRef = useRef<string | null>(null);

  useEffect(() => {
    let ws: WebSocket | null = null;
    let retry = 0;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let closed = false;

    api.recent(MAX_POINTS).then((points) => setSeries(points)).catch(() => undefined);

    const connect = () => {
      ws = new WebSocket(WS_URL);
      ws.onopen = () => {
        retry = 0;
        setConnected(true);
      };
      ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);
        if (msg.type === "status") {
          setStatus(msg.status as RunStatus);
          return;
        }
        if (msg.type === "snapshot") {
          const snap = msg as Snapshot;
          if (runRef.current !== snap.run_id) {
            runRef.current = snap.run_id;
            setSeries([]);
          }
          setSnapshot(snap);
          setSeries((prev) => {
            const next = prev.length && prev[prev.length - 1].sim_time >= snap.sim_time ? prev : [...prev, toPoint(snap)];
            return next.length > MAX_POINTS ? next.slice(next.length - MAX_POINTS) : next;
          });
        }
      };
      ws.onclose = () => {
        setConnected(false);
        if (closed) return;
        retry = Math.min(retry + 1, 5);
        timer = setTimeout(connect, 500 * 2 ** retry);
      };
      ws.onerror = () => ws?.close();
    };
    connect();
    return () => {
      closed = true;
      if (timer) clearTimeout(timer);
      ws?.close();
    };
  }, []);

  return { snapshot, status, series, connected, setStatus };
}
