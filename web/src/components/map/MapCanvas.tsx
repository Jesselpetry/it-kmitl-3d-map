"use client";

import React, { Component, Suspense, useEffect, useState } from "react";
import * as THREE from "three";
import { Canvas } from "@react-three/fiber";
import { useProgress } from "@react-three/drei";
import { AlertCircle, RefreshCw } from "lucide-react";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { Panel, PanelHeader, PanelSection } from "@/components/ui/panel";
import { useMapStore } from "@/store/useMapStore";
import { useGraphicsStore } from "@/store/useGraphicsStore";
import { CampusModel } from "./CampusModel";
import { SceneLighting } from "./SceneLighting";
import { CameraRig } from "./CameraRig";
import { WalkController } from "./WalkController";
import { LocationPins } from "./LocationPins";
import { PerfStatsBridge, PostEffects } from "./PostEffects";

interface ErrorBoundaryProps {
  children: React.ReactNode;
  onReset: () => void;
}

interface ErrorBoundaryState {
  hasError: boolean;
  message: string;
}

class ModelErrorBoundary extends Component<
  ErrorBoundaryProps,
  ErrorBoundaryState
> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false, message: "" };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return {
      hasError: true,
      message: error?.message || "ไม่สามารถโหลดโมเดล 3 มิติได้",
    };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div
          role="alert"
          className="fixed inset-0 z-30 flex items-center justify-center bg-background/95 p-4 backdrop-blur-xs"
        >
          <Panel className="w-full max-w-md overflow-hidden">
            <PanelHeader>
              <div className="flex items-center gap-2.5">
                <AlertCircle className="size-4 text-destructive" />
                <h2 className="text-sm font-semibold text-foreground">
                  ไม่สามารถโหลดโมเดล 3 มิติได้
                </h2>
              </div>
            </PanelHeader>
            <PanelSection className="space-y-4">
              <p className="text-sm leading-relaxed text-foreground-secondary">
                กรุณาตรวจสอบว่ามีไฟล์{" "}
                <code className="rounded bg-surface-subtle px-1.5 py-0.5 font-mono text-xs text-foreground">
                  /public/models/kmitl_web.glb
                </code>{" "}
                พร้อมใช้งาน แล้วลองโหลดใหม่อีกครั้ง
              </p>
              {this.state.message && (
                <p className="break-words rounded-lg border border-border-subtle bg-surface-subtle p-2.5 text-xs text-muted-foreground">
                  {this.state.message}
                </p>
              )}
              <Button
                className="w-full"
                onClick={() => {
                  this.setState({ hasError: false, message: "" });
                  this.props.onReset();
                }}
              >
                <RefreshCw className="size-4" />
                <span>ลองโหลดใหม่อีกครั้ง</span>
              </Button>
            </PanelSection>
          </Panel>
        </div>
      );
    }

    return this.props.children;
  }
}

function LoadingOverlay() {
  const { active, progress } = useProgress();
  const modelReady = useMapStore((s) => s.modelReady);
  const textureTier = useGraphicsStore((s) => s.textureTier);
  const [hasFinishedInitial, setHasFinishedInitial] = useState(false);

  const isDone = modelReady && !active;

  useEffect(() => {
    if (!isDone) return;
    const timer = setTimeout(() => setHasFinishedInitial(true), 320);
    return () => clearTimeout(timer);
  }, [isDone]);

  const pct = isDone ? 100 : Math.min(99, Math.round(progress));

  // After initial load, switching 1K <-> 2K Ultra shows a compact non-blocking top status pill
  if (hasFinishedInitial) {
    if (!active) return null;
    return (
      <div
        role="status"
        aria-live="polite"
        aria-busy="true"
        className="pointer-events-none fixed inset-x-0 top-16 z-30 flex justify-center px-3"
      >
        <Panel className="flex items-center gap-3 px-4 py-2">
          <span className="text-xs font-medium text-foreground">
            กำลังโหลดเทกซ์เจอร์ระดับ {textureTier.toUpperCase()}...
          </span>
          <span className="font-mono text-xs font-semibold tabular-nums text-primary">
            {pct}%
          </span>
        </Panel>
      </div>
    );
  }

  return (
    <div
      role="status"
      aria-live="polite"
      aria-busy={!isDone}
      className={`fixed inset-0 z-40 flex items-center justify-center bg-surface/95 backdrop-blur-sm transition-opacity duration-300 motion-reduce:transition-none ${
        isDone ? "pointer-events-none opacity-0" : "opacity-100"
      }`}
    >
      <Panel className="w-[min(22rem,calc(100vw-2rem))] overflow-hidden">
        <PanelHeader>
          <div className="flex items-center gap-3">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/images/it-kmitl-logo.svg"
              alt="IT KMITL"
              width={36}
              height={28}
              className="h-7 w-auto shrink-0"
            />
            <div>
              <div className="text-sm font-semibold leading-snug text-foreground">
                คณะเทคโนโลยีสารสนเทศ สจล.
              </div>
              <div className="text-xs leading-normal text-muted-foreground">
                กำลังเตรียมแผนที่ 3 มิติ
              </div>
            </div>
          </div>
        </PanelHeader>

        <PanelSection className="space-y-2.5">
          <Progress value={pct} />
          <div className="flex items-center justify-between text-xs leading-normal text-muted-foreground">
            <span>โหลดโมเดลและพื้นผิว</span>
            <span className="font-semibold tabular-nums text-primary">
              {pct}%
            </span>
          </div>
        </PanelSection>
      </Panel>
    </div>
  );
}

export default function MapCanvas() {
  const [retryKey, setRetryKey] = useState(0);
  const renderScale = useGraphicsStore((s) => s.renderScale);

  return (
    <div className="relative h-dvh w-screen select-none overflow-hidden bg-background">
      <ModelErrorBoundary
        key={retryKey}
        onReset={() => setRetryKey((k) => k + 1)}
      >
        <Canvas
          shadows
          dpr={renderScale}
          camera={{ position: [104, 42, 116], fov: 40, near: 0.15, far: 3000 }}
          gl={{
            antialias: true,
            toneMapping: THREE.ACESFilmicToneMapping,
            toneMappingExposure: 1.05,
            powerPreference: "high-performance",
          }}
        >
          <SceneLighting />
          <CameraRig />
          <WalkController />
          <PerfStatsBridge />
          <Suspense fallback={null}>
            <CampusModel />
            <LocationPins />
          </Suspense>
          <PostEffects />
        </Canvas>
      </ModelErrorBoundary>

      <LoadingOverlay />
    </div>
  );
}
