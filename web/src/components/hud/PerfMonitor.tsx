"use client";

import { useEffect, useState } from "react";
import { Activity, X } from "lucide-react";
import {
  livePerfRef,
  useGraphicsStore,
  type PerfSnapshot,
} from "@/store/useGraphicsStore";
import { Panel } from "@/components/ui/panel";
import { cn } from "@/lib/utils";

const PRESET_LABEL: Record<string, string> = {
  low: "Low",
  medium: "Medium",
  high: "High",
  ultra: "Ultra 2K",
  custom: "Custom",
};

function formatTris(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(2)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(0)}K`;
  return String(n);
}

export function PerfMonitor() {
  const showPerfHud = useGraphicsStore((s) => s.showPerfHud);
  const setShowPerfHud = useGraphicsStore((s) => s.setShowPerfHud);
  const preset = useGraphicsStore((s) => s.preset);
  const [perf, setPerf] = useState<PerfSnapshot>(livePerfRef.current);

  useEffect(() => {
    if (!showPerfHud) return;
    const immediate = window.setTimeout(() => {
      setPerf({ ...livePerfRef.current });
    }, 0);
    const id = window.setInterval(() => {
      setPerf({ ...livePerfRef.current });
    }, 450);
    return () => {
      window.clearTimeout(immediate);
      window.clearInterval(id);
    };
  }, [showPerfHud]);

  if (!showPerfHud) return null;

  return (
    <div
      role="status"
      aria-label="ข้อมูลประสิทธิภาพการแสดงผล"
      className="pointer-events-none fixed right-3 top-16 z-20 sm:right-4"
    >
      <Panel className="pointer-events-auto flex items-center gap-2.5 px-3 py-1.5 text-xs tabular-nums">
        <Activity className="size-3.5 shrink-0 text-primary" />
        <span
          className={cn(
            "font-semibold",
            perf.fps >= 50
              ? "text-success-foreground"
              : perf.fps > 0 && perf.fps < 30
                ? "text-destructive"
                : "text-foreground"
          )}
        >
          {perf.fps || "—"} FPS
        </span>
        <span className="text-muted-foreground">
          {perf.frameMs ? `${perf.frameMs}ms` : "—"}
        </span>
        <span aria-hidden="true" className="text-border-strong">
          ·
        </span>
        <span className="text-muted-foreground">
          {formatTris(perf.triangles)} tris
        </span>
        <span aria-hidden="true" className="text-border-strong">
          ·
        </span>
        <span className="text-muted-foreground">{perf.drawCalls} calls</span>
        <span aria-hidden="true" className="hidden text-border-strong sm:inline">
          ·
        </span>
        <span className="hidden font-medium text-foreground sm:inline">
          {PRESET_LABEL[preset] ?? preset}
        </span>
        <button
          type="button"
          onClick={() => setShowPerfHud(false)}
          aria-label="ซ่อนแถบ FPS"
          className="ml-0.5 inline-flex size-5 cursor-pointer items-center justify-center rounded-md text-muted-foreground transition-colors hover:bg-surface-hover hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
        >
          <X className="size-3" />
        </button>
      </Panel>
    </div>
  );
}
