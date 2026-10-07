"use client";

import { useEffect, useState } from "react";

const NAMES = ["--series-1", "--series-2", "--series-3", "--series-4", "--text-primary", "--text-secondary",
  "--text-muted", "--grid", "--axis", "--surface", "--accent", "--critical", "--warning", "--good"] as const;
export type ThemeColors = Record<(typeof NAMES)[number], string>;

const FALLBACK: ThemeColors = {
  "--series-1": "#2a78d6", "--series-2": "#eb6834", "--series-3": "#1baf7a", "--series-4": "#eda100",
  "--text-primary": "#0b0b0b", "--text-secondary": "#52514e", "--text-muted": "#6f6d68", "--grid": "#e1e0d9",
  "--axis": "#c3c2b7", "--surface": "#fcfcfb", "--accent": "#2a78d6", "--critical": "#d03b3b",
  "--warning": "#fab219", "--good": "#0ca30c",
};

function read(): ThemeColors {
  const style = getComputedStyle(document.documentElement);
  const out = { ...FALLBACK };
  for (const n of NAMES) {
    const v = style.getPropertyValue(n).trim();
    if (v) out[n] = v;
  }
  return out;
}

/** Resolved token colours for libraries that need concrete values (SVG attributes), updated on theme change. */
export function useThemeColors(): ThemeColors {
  const [colors, setColors] = useState<ThemeColors>(FALLBACK);
  useEffect(() => {
    const update = () => setColors(read());
    update();
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    mq.addEventListener("change", update);
    const obs = new MutationObserver(update);
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    return () => {
      mq.removeEventListener("change", update);
      obs.disconnect();
    };
  }, []);
  return colors;
}
