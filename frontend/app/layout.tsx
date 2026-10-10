import type { Metadata } from "next";
import Link from "next/link";
import { ApiTokenControl } from "@/components/ApiTokenControl";
import "./globals.css";

export const metadata: Metadata = {
  title: "Predictive Traffic AI",
  description: "Live SUMO simulation dashboard: traffic state, signal decisions, forecasts and experiments (synthetic data).",
};

const NAV = [
  { href: "/", label: "Live" },
  { href: "/history", label: "History" },
  { href: "/experiments", label: "Experiments" },
];

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full flex flex-col">
        <header className="border-b border-line bg-surface">
          <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
            <span className="font-semibold">🚦 Predictive Traffic AI</span>
            <nav className="flex gap-4 text-sm">
              {NAV.map((n) => (
                <Link key={n.href} href={n.href} className="text-ink-2 hover:text-ink">
                  {n.label}
                </Link>
              ))}
            </nav>
            <span className="ml-auto rounded-full bg-surface-2 px-2 py-0.5 text-xs text-ink-2">
              Synthetic / simulated data (SUMO)
            </span>
            <ApiTokenControl />
          </div>
        </header>
        <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-4">{children}</main>
      </body>
    </html>
  );
}
