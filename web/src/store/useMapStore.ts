"use client";

import { create } from "zustand";
import type * as THREE from "three";
import { getLocation, resolveLocationId, type Vec3 } from "@/data/locations";

export type CameraMode = "orbit" | "walk";
export type TimeOfDay = "day" | "gold" | "sunset" | "night";

export interface WalkTeleportTarget {
  pos: Vec3;
  lookAt: Vec3;
  nonce: number;
}

/**
 * High-frequency mutable input ref for mobile on-screen D-pad controls
 * so WalkController reads at 60fps without triggering React re-renders.
 */
export const virtualWalkInput = {
  forward: 0, // -1 (backward) .. 1 (forward)
  strafe: 0, // -1 (left) .. 1 (right)
  sprint: false,
};

export interface WalkCollisionMeshes {
  walkable: THREE.Object3D[];
  walls: THREE.Object3D[];
}

interface MapState {
  activeLocationId: string;
  cameraMode: CameraMode;
  timeOfDay: TimeOfDay;
  showPins: boolean;
  sidebarOpen: boolean;
  cardOpen: boolean;
  flyTrigger: number;
  walkTeleportTarget: WalkTeleportTarget | null;
  collisionMeshes: WalkCollisionMeshes | null;
  modelReady: boolean;

  selectLocation: (id: string) => void;
  setCameraMode: (mode: CameraMode) => void;
  walkAtLocation: (id?: string) => void;
  setTimeOfDay: (time: TimeOfDay) => void;
  setShowPins: (show: boolean) => void;
  togglePins: () => void;
  setSidebarOpen: (open: boolean) => void;
  toggleSidebar: () => void;
  setCardOpen: (open: boolean) => void;
  resetView: () => void;
  setCollisionMeshes: (meshes: WalkCollisionMeshes | null) => void;
  setModelReady: (ready: boolean) => void;
  hydrateFromQuery: (params: {
    view?: string | null;
    mode?: string | null;
    time?: string | null;
  }) => void;
}

const VALID_TIMES: TimeOfDay[] = ["day", "gold", "sunset", "night"];

export const useMapStore = create<MapState>((set, get) => ({
  activeLocationId: "wide",
  cameraMode: "orbit",
  timeOfDay: "day",
  showPins: true,
  sidebarOpen: true,
  cardOpen: true,
  flyTrigger: 0,
  walkTeleportTarget: null,
  collisionMeshes: null,
  modelReady: false,

  selectLocation: (id) => {
    const resolved = resolveLocationId(id);
    const loc = getLocation(resolved);
    const currentMode = get().cameraMode;

    if (currentMode === "walk") {
      set((state) => ({
        activeLocationId: resolved,
        cardOpen: true,
        walkTeleportTarget: {
          pos: loc.walkSpawn,
          lookAt: loc.walkLookAt,
          nonce: (state.walkTeleportTarget?.nonce ?? 0) + 1,
        },
      }));
    } else {
      set((state) => ({
        activeLocationId: resolved,
        cardOpen: true,
        flyTrigger: state.flyTrigger + 1,
      }));
    }
  },

  setCameraMode: (mode) => {
    const prev = get().cameraMode;
    if (prev === mode) return;

    if (mode === "walk") {
      const loc = getLocation(get().activeLocationId);
      set((state) => ({
        cameraMode: "walk",
        walkTeleportTarget: {
          pos: loc.walkSpawn,
          lookAt: loc.walkLookAt,
          nonce: (state.walkTeleportTarget?.nonce ?? 0) + 1,
        },
      }));
    } else {
      set((state) => ({
        cameraMode: "orbit",
        flyTrigger: state.flyTrigger + 1,
      }));
    }
  },

  walkAtLocation: (id) => {
    const resolved = id
      ? resolveLocationId(id)
      : get().activeLocationId;
    const loc = getLocation(resolved);
    set((state) => ({
      activeLocationId: resolved,
      cameraMode: "walk",
      walkTeleportTarget: {
        pos: loc.walkSpawn,
        lookAt: loc.walkLookAt,
        nonce: (state.walkTeleportTarget?.nonce ?? 0) + 1,
      },
    }));
  },

  setTimeOfDay: (time) => set({ timeOfDay: time }),

  setShowPins: (show) => set({ showPins: show }),
  togglePins: () => set((state) => ({ showPins: !state.showPins })),

  setSidebarOpen: (open) => set({ sidebarOpen: open }),
  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),

  setCardOpen: (open) => set({ cardOpen: open }),

  resetView: () => {
    set((state) => ({
      activeLocationId: "wide",
      cameraMode: "orbit",
      cardOpen: true,
      flyTrigger: state.flyTrigger + 1,
    }));
  },

  setCollisionMeshes: (meshes) => set({ collisionMeshes: meshes }),
  setModelReady: (ready) => set({ modelReady: ready }),

  hydrateFromQuery: ({ view, mode, time }) => {
    const resolvedView = resolveLocationId(view);
    const resolvedTime: TimeOfDay =
      time && VALID_TIMES.includes(time as TimeOfDay)
        ? (time as TimeOfDay)
        : "day";
    const resolvedMode: CameraMode = mode === "walk" ? "walk" : "orbit";
    const loc = getLocation(resolvedView);

    set((state) => ({
      activeLocationId: resolvedView,
      timeOfDay: resolvedTime,
      cameraMode: resolvedMode,
      flyTrigger: state.flyTrigger + 1,
      walkTeleportTarget:
        resolvedMode === "walk"
          ? {
              pos: loc.walkSpawn,
              lookAt: loc.walkLookAt,
              nonce: (state.walkTeleportTarget?.nonce ?? 0) + 1,
            }
          : state.walkTeleportTarget,
    }));
  },
}));
