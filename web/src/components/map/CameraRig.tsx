"use client";

import { type ComponentRef, useEffect, useRef } from "react";
import * as THREE from "three";
import { useFrame } from "@react-three/fiber";
import { CameraControls } from "@react-three/drei";
import { getLocation } from "@/data/locations";
import { useMapStore } from "@/store/useMapStore";

/** Track initial page mount across Orbit <-> Walk unmount/remount cycles */
let hasInitialOrbitPosition = false;

function OrbitControlsInner() {
  const controlsRef = useRef<ComponentRef<typeof CameraControls>>(null);
  const targetFovRef = useRef(40);

  const activeLocationId = useMapStore((s) => s.activeLocationId);
  const flyTrigger = useMapStore((s) => s.flyTrigger);

  useEffect(() => {
    const controls = controlsRef.current;
    if (!controls) return;

    const loc = getLocation(activeLocationId);
    const [px, py, pz] = loc.position;
    const [tx, ty, tz] = loc.target;
    targetFovRef.current = loc.fov;

    const animate = hasInitialOrbitPosition;
    hasInitialOrbitPosition = true;

    controls.setLookAt(px, py, pz, tx, ty, tz, animate);
  }, [activeLocationId, flyTrigger]);

  // Smoothly interpolate camera FOV between presets in Orbit mode
  useFrame((state, delta) => {
    const cam = state.camera;
    if (!(cam instanceof THREE.PerspectiveCamera)) return;

    const diff = targetFovRef.current - cam.fov;
    if (Math.abs(diff) > 0.05) {
      const alpha = 1 - Math.exp(-5 * Math.min(delta, 0.1));
      cam.fov += diff * alpha;
      cam.updateProjectionMatrix();
    }

    // Prevent camera from dipping underground while still allowing upward architectural hero shots
    if (cam.position.y < 0.45) {
      cam.position.y = 0.45;
    }
  });

  return (
    <CameraControls
      ref={controlsRef}
      makeDefault
      smoothTime={0.65}
      draggingSmoothTime={0.18}
      minDistance={2.5}
      maxDistance={760}
      minPolarAngle={0.08}
      maxPolarAngle={Math.PI * 0.68}
      dollySpeed={0.95}
      truckSpeed={1.35}
      dollyToCursor
    />
  );
}

/**
 * Unmounts Drei CameraControls completely during Walk mode so camera-controls'
 * internal useFrame(update, -1) never overwrites WalkController's camera transform.
 */
export function CameraRig() {
  const cameraMode = useMapStore((s) => s.cameraMode);
  if (cameraMode !== "orbit") return null;
  return <OrbitControlsInner />;
}
