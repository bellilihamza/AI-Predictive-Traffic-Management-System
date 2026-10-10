"use client";

import { useEffect, useRef, useState } from "react";
import { api, HistoryPoint, liveFeedUrl, RunStatus, Snapshot } from "./api";

const MAX_POINTS = 900;

/** Chart point; on a network every key is prefixed with the junction id ("A.north_queue"), as in the API. */
function toPoint(s: Snapshot): HistoryPoint {
  const p: HistoryPoint = { sim_time: s.sim_time, timestamp: s.timestamp, phase: s.signal.phase, total_queue: 0 };
  const junctions = s.intersections && Object.keys(s.intersections).length > 1
    ? Object.entries(s.intersections).map(([id, j]) => [`${id}.`, j.directions] as const)
    : [["", s.directions] as const];
  let total = 0;
  for (const [prefix, directions] of junctions) {
    let junctionTotal = 0;
    for (const [d, v] of Object.entries(directions)) {
      p[`${prefix}${d}_queue`] = v.queue_length;
      p[`${prefix}${d}_wait`] = v.waiting_time;
      p[`${prefix}${d}_vehicles`] = v.vehicle_count;
      junctionTotal += v.queue_length;
    }
    if (prefix) p[`${prefix}total_queue`] = junctionTotal;
    total += junctionTotal;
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
      ws = new WebSocket(liveFeedUrl());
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
