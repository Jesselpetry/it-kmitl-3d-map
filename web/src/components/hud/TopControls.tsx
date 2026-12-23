"use client";

import { useState } from "react";
import {
  Check,
  Compass,
  Footprints,
  MapPin,
  MapPinOff,
  Moon,
  RotateCcw,
  Share2,
  Sun,
  SunMedium,
  Sunset,
} from "lucide-react";
import { useMapStore, type TimeOfDay } from "@/store/useMapStore";
import { Panel } from "@/components/ui/panel";
import { Separator } from "@/components/ui/separator";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { GraphicsSettingsDialog } from "./GraphicsSettingsDialog";
import { cn } from "@/lib/utils";

const TIME_OPTIONS: {
  id: TimeOfDay;
  label: string;
  labelTh: string;
  shortcut: string;
  icon: typeof Sun;
}[] = [
  { id: "day", label: "Day", labelTh: "กลางวัน", shortcut: "1", icon: Sun },
  {
    id: "gold",
    label: "Gold",
    labelTh: "บ่ายทอง",
    shortcut: "2",
    icon: SunMedium,
  },
  {
    id: "sunset",
    label: "Sunset",
    labelTh: "พลบค่ำ",
    shortcut: "3",
    icon: Sunset,
  },
  { id: "night", label: "Night", labelTh: "กลางคืน", shortcut: "4", icon: Moon },
];

export function TopControls() {
  const cameraMode = useMapStore((s) => s.cameraMode);
  const setCameraMode = useMapStore((s) => s.setCameraMode);
  const timeOfDay = useMapStore((s) => s.timeOfDay);
  const setTimeOfDay = useMapStore((s) => s.setTimeOfDay);
  const showPins = useMapStore((s) => s.showPins);
  const togglePins = useMapStore((s) => s.togglePins);
  const resetView = useMapStore((s) => s.resetView);

  const [copied, setCopied] = useState(false);

  const handleShare = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard fallback ignored cleanly
    }
  };

  return (
    <div className="pointer-events-none fixed right-3 top-3 z-20 flex max-w-[calc(100vw-6.5rem)] justify-end sm:right-4 sm:top-4 md:max-w-none">
      {/* Unified Top-Right Panel matching Left & Bottom Panels */}
      <Panel className="pointer-events-auto flex flex-wrap items-center gap-1 p-1">
        {/* Mode Switcher: Orbit <-> Walk */}
        <div
          role="group"
          aria-label="โหมดการสำรวจ"
          className="inline-flex items-center gap-0.5"
        >
          <button
            type="button"
            aria-pressed={cameraMode === "orbit"}
            onClick={() => setCameraMode("orbit")}
            className={cn(
              "inline-flex h-8 cursor-pointer items-center gap-1.5 rounded-lg px-2.5 text-xs font-medium leading-none transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              cameraMode === "orbit"
                ? "bg-primary text-primary-foreground"
                : "text-foreground-secondary hover:bg-surface-hover hover:text-foreground"
            )}
          >
            <Compass className="size-3.5" />
            <span>แผนที่</span>
          </button>
          <button
            type="button"
            aria-pressed={cameraMode === "walk"}
            onClick={() => setCameraMode("walk")}
            className={cn(
              "inline-flex h-8 cursor-pointer items-center gap-1.5 rounded-lg px-2.5 text-xs font-medium leading-none transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              cameraMode === "walk"
                ? "bg-primary text-primary-foreground"
                : "text-foreground-secondary hover:bg-surface-hover hover:text-foreground"
            )}
          >
            <Footprints className="size-3.5" />
            <span>เดินเล่น</span>
          </button>
        </div>

        <Separator orientation="vertical" className="mx-0.5 h-5" />

        {/* 4-Mood Time-of-Day Switcher */}
        <div
          role="group"
          aria-label="ช่วงเวลาและแสง"
          className="inline-flex items-center gap-0.5"
        >
          {TIME_OPTIONS.map((opt) => {
            const Icon = opt.icon;
            const isActive = timeOfDay === opt.id;
            return (
              <Tooltip key={opt.id}>
                <TooltipTrigger asChild>
                  <button
                    type="button"
                    aria-pressed={isActive}
                    onClick={() => setTimeOfDay(opt.id)}
                    aria-label={`${opt.labelTh} (${opt.label})`}
                    className={cn(
                      "inline-flex h-8 cursor-pointer items-center gap-1.5 rounded-lg px-2 text-xs font-medium leading-none transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                      isActive
                        ? "bg-accent text-accent-foreground"
                        : "text-muted-foreground hover:bg-surface-hover hover:text-foreground"
                    )}
                  >
                    <Icon className="size-3.5" />
                    <span className="hidden lg:inline">{opt.labelTh}</span>
                  </button>
                </TooltipTrigger>
                <TooltipContent side="bottom">
                  {opt.labelTh} ({opt.label}) · กด {opt.shortcut}
                </TooltipContent>
              </Tooltip>
            );
          })}
        </div>

        <Separator orientation="vertical" className="mx-0.5 h-5" />

        {/* Utility Actions: Pins / Reset / Graphics Settings / Share */}
        <div className="inline-flex items-center gap-0.5">
          <Tooltip>
            <TooltipTrigger asChild>
              <button
                type="button"
                aria-pressed={showPins}
                onClick={togglePins}
                aria-label={showPins ? "ซ่อนหมุดสถานที่" : "แสดงหมุดสถานที่"}
                className={cn(
                  "inline-flex size-8 cursor-pointer items-center justify-center rounded-lg transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                  showPins
                    ? "bg-accent text-accent-foreground"
                    : "text-muted-foreground hover:bg-surface-hover hover:text-foreground"
                )}
              >
                {showPins ? (
                  <MapPin className="size-4" />
                ) : (
                  <MapPinOff className="size-4" />
                )}
              </button>
            </TooltipTrigger>
            <TooltipContent side="bottom">
              {showPins ? "ซ่อนหมุดสถานที่" : "แสดงหมุดสถานที่"}
            </TooltipContent>
          </Tooltip>

          <GraphicsSettingsDialog />

          <Tooltip>
            <TooltipTrigger asChild>
              <button
                type="button"
                onClick={resetView}
                aria-label="รีเซ็ตมุมกล้อง"
                className="inline-flex size-8 cursor-pointer items-center justify-center rounded-lg text-muted-foreground transition-colors duration-150 hover:bg-surface-hover hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
              >
                <RotateCcw className="size-4" />
              </button>
            </TooltipTrigger>
            <TooltipContent side="bottom">รีเซ็ตมุมมองภาพรวม</TooltipContent>
          </Tooltip>

          <Tooltip>
            <TooltipTrigger asChild>
              <button
                type="button"
                onClick={handleShare}
                aria-label="คัดลอกลิงก์มุมมองนี้"
                className={cn(
                  "inline-flex h-8 cursor-pointer items-center gap-1 rounded-lg px-2 text-xs font-medium leading-none transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                  copied
                    ? "bg-success text-success-foreground"
                    : "text-muted-foreground hover:bg-surface-hover hover:text-foreground"
                )}
              >
                {copied ? (
                  <>
                    <Check className="size-3.5" />
                    <span role="status" className="hidden sm:inline">
                      คัดลอกแล้ว
                    </span>
                  </>
                ) : (
                  <Share2 className="size-4" />
                )}
              </button>
            </TooltipTrigger>
            <TooltipContent side="bottom">
              {copied ? "คัดลอกลิงก์เรียบร้อย" : "คัดลอกลิงก์มุมมองนี้"}
            </TooltipContent>
          </Tooltip>
        </div>
      </Panel>
    </div>
  );
}
