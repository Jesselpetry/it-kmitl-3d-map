"use client";

import { Html } from "@react-three/drei";
import { MapPin } from "lucide-react";
import { MAP_LOCATIONS } from "@/data/locations";
import { useMapStore } from "@/store/useMapStore";
import { cn } from "@/lib/utils";

const PIN_LOCATIONS = MAP_LOCATIONS.filter((loc) => Boolean(loc.pinPosition));

export function LocationPins() {
  const showPins = useMapStore((s) => s.showPins);
  const cameraMode = useMapStore((s) => s.cameraMode);
  const activeLocationId = useMapStore((s) => s.activeLocationId);
  const selectLocation = useMapStore((s) => s.selectLocation);

  if (!showPins || cameraMode === "walk") return null;

  return (
    <group name="location-pins">
      {PIN_LOCATIONS.map((loc) => {
        if (!loc.pinPosition) return null;
        const isActive = activeLocationId === loc.id;

        return (
          <Html
            key={loc.id}
            position={loc.pinPosition}
            center
            zIndexRange={[10, 0]}
          >
            <button
              type="button"
              aria-pressed={isActive}
              onClick={(e) => {
                e.stopPropagation();
                selectLocation(loc.id);
              }}
              className={cn(
                "flex cursor-pointer select-none items-center gap-1.5 whitespace-nowrap rounded-lg border px-2.5 py-1 text-xs font-medium leading-normal shadow-panel backdrop-blur-sm transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                isActive
                  ? "border-primary bg-primary text-primary-foreground"
                  : "border-border bg-surface/95 text-foreground hover:border-border-strong hover:bg-surface"
              )}
            >
              <MapPin
                className={cn(
                  "size-3.5 shrink-0",
                  isActive ? "text-primary-foreground" : "text-primary"
                )}
              />
              <span>{loc.pinLabel ?? loc.nameTh}</span>
            </button>
          </Html>
        );
      })}
    </group>
  );
}
