"use client";

import { create } from "zustand";

export type GraphicsPreset = "low" | "medium" | "high" | "ultra" | "custom";
export type TextureTier = "1k" | "2k";
export type ShadowResolution = 0 | 1024 | 2048 | 4096;
export type LightingQuality = "low" | "medium" | "high" | "ultra";
export type AnisotropyLevel = 1 | 4 | 8 | 16;
export type RenderScale = 0.75 | 1 | 1.5 | 2;
export type ViewDistance = 700 | 1200 | 1600 | 2600;

export interface GraphicsSettingsValues {
  renderScale: RenderScale;
  textureTier: TextureTier;
  anisotropy: AnisotropyLevel;
  shadowMapSize: ShadowResolution;
  lightingQuality: LightingQuality;
  postProcessing: boolean;
  viewDistance: ViewDistance;
  showCars: boolean;
  showPlants: boolean;
  showSurroundings: boolean;
}

export const GRAPHICS_PRESETS: Record<
  Exclude<GraphicsPreset, "custom">,
  GraphicsSettingsValues
> = {
  low: {
    renderScale: 0.75,
    textureTier: "1k",
    anisotropy: 1,
    shadowMapSize: 0,
    lightingQuality: "low",
    postProcessing: false,
    viewDistance: 700,
    showCars: false,
    showPlants: true,
    showSurroundings: false,
  },
  medium: {
    renderScale: 1,
    textureTier: "1k",
    anisotropy: 4,
    shadowMapSize: 1024,
    lightingQuality: "medium",
    postProcessing: false,
    viewDistance: 1200,
    showCars: true,
    showPlants: true,
    showSurroundings: true,
  },
  high: {
    renderScale: 1.5,
    textureTier: "1k",
    anisotropy: 8,
    shadowMapSize: 2048,
    lightingQuality: "high",
    postProcessing: false,
    viewDistance: 1600,
    showCars: true,
    showPlants: true,
    showSurroundings: true,
  },
  ultra: {
    renderScale: 2,
    textureTier: "2k",
    anisotropy: 16,
    shadowMapSize: 4096,
    lightingQuality: "ultra",
    postProcessing: true,
    viewDistance: 2600,
    showCars: true,
    showPlants: true,
    showSurroundings: true,
  },
};

export interface PerfSnapshot {
  fps: number;
  frameMs: number;
  drawCalls: number;
  triangles: number;
  textures: number;
  geometries: number;
  width: number;
  height: number;
  maxAnisotropy: number;
}

/** High-frequency mutable snapshot updated from inside Canvas every ~400ms */
export const livePerfRef: { current: PerfSnapshot } = {
  current: {
    fps: 0,
    frameMs: 0,
    drawCalls: 0,
    triangles: 0,
    textures: 0,
    geometries: 0,
    width: 0,
    height: 0,
    maxAnisotropy: 16,
  },
};

interface GraphicsState extends GraphicsSettingsValues {
  preset: GraphicsPreset;
  showPerfHud: boolean;
  applyPreset: (preset: Exclude<GraphicsPreset, "custom">) => void;
  updateSetting: <K extends keyof GraphicsSettingsValues>(
    key: K,
    value: GraphicsSettingsValues[K]
  ) => void;
  setShowPerfHud: (show: boolean) => void;
  togglePerfHud: () => void;
}

export const useGraphicsStore = create<GraphicsState>((set) => ({
  preset: "high",
  ...GRAPHICS_PRESETS.high,
  showPerfHud: false,

  applyPreset: (preset) =>
    set({
      preset,
      ...GRAPHICS_PRESETS[preset],
    }),

  updateSetting: (key, value) =>
    set((state) => ({
      ...state,
      [key]: value,
      preset: "custom",
    })),

  setShowPerfHud: (show) => set({ showPerfHud: show }),
  togglePerfHud: () => set((state) => ({ showPerfHud: !state.showPerfHud })),
}));
