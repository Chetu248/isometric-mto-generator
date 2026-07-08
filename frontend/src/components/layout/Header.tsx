"use client";

/**
 * App header: branding plus a live backend status pill.
 *
 * The status pill calls GET /api/health on mount so the user immediately
 * knows whether the backend is reachable and whether it's running with a
 * real Gemini key or in mock mode — without waiting until they've
 * uploaded a file to find out.
 */

import { useEffect, useState } from "react";
import { Compass } from "lucide-react";
import { checkHealth } from "@/lib/api";

type BackendStatus =
  | { kind: "checking" }
  | { kind: "gemini" }
  | { kind: "mock" }
  | { kind: "offline" };

export function Header() {
  const [status, setStatus] = useState<BackendStatus>({ kind: "checking" });

  useEffect(() => {
    let cancelled = false;

    checkHealth()
      .then((health) => {
        if (cancelled) return;
        setStatus({ kind: health.gemini_configured ? "gemini" : "mock" });
      })
      .catch(() => {
        if (!cancelled) setStatus({ kind: "offline" });
      });

    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <header className="border-b border-blueprint-800 bg-blueprint-950/80 backdrop-blur">
      <div className="mx-auto flex w-full max-w-6xl items-center justify-between px-6 py-4">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-blueprint-600 bg-blueprint-900">
            <Compass className="h-5 w-5 text-linework-dim" aria-hidden="true" />
          </div>
          <div className="leading-tight">
            <p className="font-display text-base font-semibold text-paper">
              Isometric <span className="text-linework-dim">→</span> MTO
            </p>
            <p className="font-mono text-[11px] uppercase tracking-wider text-paper-faint">
              Material Take Off Generator
            </p>
          </div>
        </div>

        <StatusPill status={status} />
      </div>
    </header>
  );
}

function StatusPill({ status }: { status: BackendStatus }) {
  const config: Record<BackendStatus["kind"], { label: string; dot: string; text: string }> = {
    checking: { label: "Connecting…", dot: "bg-paper-faint", text: "text-paper-faint" },
    gemini: { label: "Gemini Vision", dot: "bg-signal-green", text: "text-signal-green" },
    mock: { label: "Mock Mode", dot: "bg-signal-amber", text: "text-signal-amber" },
    offline: { label: "Backend Offline", dot: "bg-signal-red", text: "text-signal-red" },
  };

  const { label, dot, text } = config[status.kind];

  return (
    <div className="flex items-center gap-2 rounded-full border border-blueprint-800 bg-blueprint-900 px-3 py-1.5">
      <span className={`h-1.5 w-1.5 rounded-full ${dot}`} aria-hidden="true" />
      <span className={`font-mono text-xs ${text}`}>{label}</span>
    </div>
  );
}
