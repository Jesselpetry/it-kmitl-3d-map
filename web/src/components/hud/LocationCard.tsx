"use client";

import { ChevronUp, Footprints, MapPin, X } from "lucide-react";
import { getLocation, LOCATION_CATEGORIES } from "@/data/locations";
import { useMapStore } from "@/store/useMapStore";
import { Button } from "@/components/ui/button";
import {
  Panel,
  PanelFooter,
  PanelHeader,
  PanelSection,
  PanelSubtitle,
  PanelTitle,
} from "@/components/ui/panel";

const CATEGORY_LABEL_MAP = Object.fromEntries(
  LOCATION_CATEGORIES.map((c) => [c.id, c.labelTh])
);

export function LocationCard() {
  const activeLocationId = useMapStore((s) => s.activeLocationId);
  const cameraMode = useMapStore((s) => s.cameraMode);
  const cardOpen = useMapStore((s) => s.cardOpen);
  const setCardOpen = useMapStore((s) => s.setCardOpen);
  const walkAtLocation = useMapStore((s) => s.walkAtLocation);

  // Hide location panel while walking so the bottom Walk panel stays uncluttered
  if (cameraMode === "walk") return null;

  const location = getLocation(activeLocationId);
  const categoryLabel = CATEGORY_LABEL_MAP[location.category] ?? "สถานที่";

  if (!cardOpen) {
    return (
      <div className="fixed bottom-3 right-3 z-20 sm:bottom-4 sm:right-4">
        <Panel className="inline-flex h-10 items-center p-1">
          <button
            type="button"
            onClick={() => setCardOpen(true)}
            aria-label={`แสดงรายละเอียด ${location.nameTh}`}
            className="inline-flex h-8 cursor-pointer items-center gap-2 rounded-lg px-2.5 text-xs font-medium text-foreground transition-colors hover:bg-surface-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          >
            <MapPin className="size-3.5 shrink-0 text-primary" />
            <span className="max-w-44 truncate">{location.nameTh}</span>
            <ChevronUp className="size-3.5 text-muted-foreground" />
          </button>
        </Panel>
      </div>
    );
  }

  return (
    <aside
      aria-label="รายละเอียดสถานที่"
      className="fixed bottom-3 right-3 z-20 w-[calc(100vw-1.5rem)] sm:bottom-4 sm:right-4 sm:w-80"
    >
      <Panel className="overflow-hidden">
        {/* Standardized Panel Title Section */}
        <PanelHeader>
          <div className="min-w-0">
            <PanelTitle className="truncate">{location.nameTh}</PanelTitle>
            <PanelSubtitle className="truncate">
              {categoryLabel} · {location.nameEn}
            </PanelSubtitle>
          </div>
          <Button
            variant="ghost"
            size="icon-sm"
            onClick={() => setCardOpen(false)}
            aria-label="พับรายละเอียดสถานที่"
          >
            <X className="size-4" />
          </Button>
        </PanelHeader>

        {/* Description Section */}
        <PanelSection>
          <p className="text-sm leading-relaxed text-foreground-secondary">
            {location.description}
          </p>
        </PanelSection>

        {/* Standardized Action Footer (single primary CTA per view) */}
        <PanelFooter>
          <Button
            onClick={() => walkAtLocation(location.id)}
            className="w-full"
          >
            <Footprints className="size-4" />
            <span>ลงไปเดินตรงนี้</span>
          </Button>
        </PanelFooter>
      </Panel>
    </aside>
  );
}
