"use client";

import { useEffect } from "react";
import {
  ArrowDown,
  ArrowLeft,
  ArrowRight,
  ArrowUp,
  Compass,
  MousePointerClick,
} from "lucide-react";
import { useMapStore, virtualWalkInput } from "@/store/useMapStore";
import { Button } from "@/components/ui/button";
import { Panel } from "@/components/ui/panel";

function DPadButton({
  label,
  onPress,
  onRelease,
  children,
}: {
  label: string;
  onPress: () => void;
  onRelease: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      aria-label={label}
      onPointerDown={(e) => {
        e.preventDefault();
        onPress();
      }}
      onPointerUp={onRelease}
      onPointerLeave={onRelease}
      onPointerCancel={onRelease}
      className="flex size-11 touch-none select-none items-center justify-center rounded-xl border border-border bg-surface/95 text-foreground shadow-panel backdrop-blur-sm active:bg-accent active:text-accent-foreground"
    >
      {children}
    </button>
  );
}

export function WalkHud() {
  const cameraMode = useMapStore((s) => s.cameraMode);
  const setCameraMode = useMapStore((s) => s.setCameraMode);

  useEffect(() => {
    if (cameraMode !== "walk") {
      virtualWalkInput.forward = 0;
      virtualWalkInput.strafe = 0;
      virtualWalkInput.sprint = false;
    }
    return () => {
      virtualWalkInput.forward = 0;
      virtualWalkInput.strafe = 0;
      virtualWalkInput.sprint = false;
    };
  }, [cameraMode]);

  if (cameraMode !== "walk") return null;

  return (
    <>
      {/* Mobile / Touch On-Screen Compact Directional Pad */}
      <div className="fixed bottom-20 right-3 z-20 flex flex-col items-center gap-1.5 sm:right-4 md:hidden">
        <DPadButton
          label="เดินหน้า"
          onPress={() => {
            virtualWalkInput.forward = 1;
          }}
          onRelease={() => {
            virtualWalkInput.forward = 0;
          }}
        >
          <ArrowUp className="size-4" />
        </DPadButton>
        <div className="flex items-center gap-1.5">
          <DPadButton
            label="เดินซ้าย"
            onPress={() => {
              virtualWalkInput.strafe = -1;
            }}
            onRelease={() => {
              virtualWalkInput.strafe = 0;
            }}
          >
            <ArrowLeft className="size-4" />
          </DPadButton>
          <DPadButton
            label="ถอยหลัง"
            onPress={() => {
              virtualWalkInput.forward = -1;
            }}
            onRelease={() => {
              virtualWalkInput.forward = 0;
            }}
          >
            <ArrowDown className="size-4" />
          </DPadButton>
          <DPadButton
            label="เดินขวา"
            onPress={() => {
              virtualWalkInput.strafe = 1;
            }}
            onRelease={() => {
              virtualWalkInput.strafe = 0;
            }}
          >
            <ArrowRight className="size-4" />
          </DPadButton>
        </div>
      </div>

      {/* Bottom-Center Standardized Walk Panel */}
      <div className="pointer-events-none fixed inset-x-0 bottom-3 z-20 flex justify-center px-3 sm:bottom-4 sm:px-4">
        <Panel className="pointer-events-auto flex flex-wrap items-center justify-center gap-3 px-3.5 py-2">
          <div className="hidden items-center gap-2.5 text-xs leading-normal text-foreground-secondary sm:flex">
            <span className="inline-flex items-center gap-1.5">
              <kbd className="rounded-md border border-border bg-surface-subtle px-1.5 py-0.5 font-mono text-xs font-medium text-foreground">
                W A S D
              </kbd>
              <span>เดิน</span>
            </span>
            <span aria-hidden="true" className="text-border-strong">
              ·
            </span>
            <span className="inline-flex items-center gap-1.5">
              <kbd className="rounded-md border border-border bg-surface-subtle px-1.5 py-0.5 font-mono text-xs font-medium text-foreground">
                Shift
              </kbd>
              <span>วิ่ง</span>
            </span>
            <span aria-hidden="true" className="text-border-strong">
              ·
            </span>
            <span className="inline-flex items-center gap-1.5">
              <MousePointerClick className="size-3.5 text-primary" />
              <span>ลากเมาส์เพื่อหันมอง</span>
            </span>
          </div>

          <span className="text-xs leading-normal text-foreground-secondary sm:hidden">
            ลากหน้าจอเพื่อหันมอง
          </span>

          <Button
            size="sm"
            variant="outline"
            onClick={() => setCameraMode("orbit")}
          >
            <Compass className="size-3.5" />
            <span>กลับโหมดแผนที่ (Esc)</span>
          </Button>
        </Panel>
      </div>
    </>
  );
}
