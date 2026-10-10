"use client";

import { FormEvent, useEffect, useState } from "react";
import { getApiToken, setApiToken, TOKEN_EVENT } from "@/lib/api";

/**
 * API token for a server that sets TRAFFIC_API_TOKEN (docs/api.md, "Access control").
 * Not needed locally: without a token the server accepts actions from its own machine.
 * The token is kept for this browser tab only.
 */
export function ApiTokenControl() {
  const [open, setOpen] = useState(false);
  const [hasToken, setHasToken] = useState(false);
  const [draft, setDraft] = useState("");

  useEffect(() => {
    const sync = () => setHasToken(getApiToken() !== "");
    sync();
    window.addEventListener(TOKEN_EVENT, sync);
    return () => window.removeEventListener(TOKEN_EVENT, sync);
  }, []);

  function save(e: FormEvent) {
    e.preventDefault();
    setApiToken(draft.trim());
    setDraft("");
    setOpen(false);
  }

  return (
    <div className="relative text-xs">
      <button type="button" onClick={() => setOpen((o) => !o)} aria-expanded={open} aria-controls="api-token-form"
              className="rounded-full border border-line px-2 py-0.5 text-ink-2 hover:text-ink"
              title="API token: only needed when the server requires one">
        🔑 {hasToken ? "token set" : "API token"}
      </button>
      {open && (
        <form id="api-token-form" onSubmit={save}
              className="absolute right-0 z-10 mt-1 flex w-72 flex-col gap-2 rounded-md border border-line bg-surface p-3 shadow">
          <label htmlFor="api-token" className="text-ink-2">
            Needed only if the server sets <code>TRAFFIC_API_TOKEN</code>. Kept for this tab only.
          </label>
          <input id="api-token" type="password" autoComplete="off" value={draft}
                 onChange={(e) => setDraft(e.target.value)}
                 className="rounded-md border border-line bg-surface px-2 py-1 text-sm" />
          <div className="flex gap-2">
            <button type="submit" className="rounded-md border border-line px-2 py-1">Save</button>
            {hasToken && (
              <button type="button" className="rounded-md border border-line px-2 py-1"
                      onClick={() => { setApiToken(""); setOpen(false); }}>
                Clear
              </button>
            )}
          </div>
        </form>
      )}
    </div>
  );
}
