"use client";

import { useEffect, useRef } from "react";
import dynamic from "next/dynamic";
import { useMapStore, type TimeOfDay } from "@/store/useMapStore";
import { MapSidebar } from "./MapSidebar";
import { TopControls } from "./TopControls";
import { LocationCard } from "./LocationCard";
import { WalkHud } from "./WalkHud";
import { PerfMonitor } from "./PerfMonitor";

const MapCanvas = dynamic(() => import("@/components/map/MapCanvas"), {
  ssr: false,
  loading: () => (
    <div
      role="status"
      aria-live="polite"
      className="flex h-dvh w-screen items-center justify-center bg-background"
    >
      <div className="rounded-xl border border-border bg-surface px-4 py-3 text-xs font-medium text-foreground-secondary shadow-panel">
        กำลังเตรียมพื้นที่แผนที่ 3 มิติ...
      </div>
    </div>
  ),
});

function isEditableTarget(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  return tag === "INPUT" || tag === "TEXTAREA" || target.isContentEditable;
}

const TIME_BY_DIGIT: Record<string, TimeOfDay> = {
  "1": "day",
  "2": "gold",
  "3": "sunset",
  "4": "night",
};

export function MapExplorer() {
  const hydratedRef = useRef(false);

  const activeLocationId = useMapStore((s) => s.activeLocationId);
  const cameraMode = useMapStore((s) => s.cameraMode);
  const timeOfDay = useMapStore((s) => s.timeOfDay);
  const hydrateFromQuery = useMapStore((s) => s.hydrateFromQuery);
  const setCameraMode = useMapStore((s) => s.setCameraMode);
  const setTimeOfDay = useMapStore((s) => s.setTimeOfDay);

  // Hydrate initial URL query params (?view=...&mode=...&time=...) once on mount
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const view = params.get("view");
    const mode = params.get("mode");
    const time = params.get("time");

    if (view || mode || time) {
      hydrateFromQuery({ view, mode, time });
    }
    hydratedRef.current = true;
  }, [hydrateFromQuery]);

  // Keep URL query params cleanly synced without triggering reloads
  useEffect(() => {
    if (!hydratedRef.current) return;

    const url = new URL(window.location.href);
    url.searchParams.set("view", activeLocationId);
    url.searchParams.set("mode", cameraMode);
    url.searchParams.set("time", timeOfDay);
    window.history.replaceState(null, "", url.toString());
  }, [activeLocationId, cameraMode, timeOfDay]);

  // Global keyboard shortcuts: Esc (exit walk), V (toggle walk/orbit), 1-4 (time moods)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      if (isEditableTarget(e.target)) return;

      if (e.key === "Escape") {
        if (useMapStore.getState().cameraMode === "walk") {
          setCameraMode("orbit");
        }
        return;
      }

      if (e.key === "v" || e.key === "V") {
        const cur = useMapStore.getState().cameraMode;
        setCameraMode(cur === "orbit" ? "walk" : "orbit");
        return;
      }

      const mappedTime = TIME_BY_DIGIT[e.key];
      if (mappedTime) {
        setTimeOfDay(mappedTime);
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [setCameraMode, setTimeOfDay]);

  return (
    <main className="relative h-dvh w-screen overflow-hidden bg-background">
      <MapCanvas />
      <MapSidebar />
      <TopControls />
      <PerfMonitor />
      <LocationCard />
      <WalkHud />
    </main>
  );
}
