"use client";

import { useEffect } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { Environment, Lightformer, Sky, Stars } from "@react-three/drei";
import { useMapStore, type TimeOfDay } from "@/store/useMapStore";
import {
  useGraphicsStore,
  type LightingQuality,
} from "@/store/useGraphicsStore";

interface MoodConfig {
  bg: string;
  fogColor: string;
  exposure: number;
  sunPos: [number, number, number];
  sunColor: string;
  sunIntensity: number;
  hemiSky: string;
  hemiGround: string;
  hemiIntensity: number;
  fillColor: string;
  fillIntensity: number;
  envIntensity: number;
  skyTopColor: string;
  skyHorizonColor: string;
  showSky: boolean;
  turbidity: number;
  rayleigh: number;
  mieCoefficient: number;
  mieDirectionalG: number;
}

const MOOD_PRESETS: Record<TimeOfDay, MoodConfig> = {
  day: {
    bg: "#dcebfa",
    fogColor: "#e4effa",
    exposure: 1.05,
    sunPos: [115, 110, 75],
    sunColor: "#fffaf2",
    sunIntensity: 2.55,
    hemiSky: "#dbeafe",
    hemiGround: "#94a3b8",
    hemiIntensity: 0.9,
    fillColor: "#bfdbfe",
    fillIntensity: 0.45,
    envIntensity: 0.65,
    skyTopColor: "#93c5fd",
    skyHorizonColor: "#f8fafc",
    showSky: true,
    turbidity: 2.4,
    rayleigh: 0.9,
    mieCoefficient: 0.004,
    mieDirectionalG: 0.8,
  },
  gold: {
    bg: "#f6dfbe",
    fogColor: "#f4dec1",
    exposure: 1.06,
    sunPos: [150, 34, 85],
    sunColor: "#ffd08a",
    sunIntensity: 2.85,
    hemiSky: "#fde68a",
    hemiGround: "#78716c",
    hemiIntensity: 0.72,
    fillColor: "#fed7aa",
    fillIntensity: 0.4,
    envIntensity: 0.6,
    skyTopColor: "#f59e0b",
    skyHorizonColor: "#fef3c7",
    showSky: true,
    turbidity: 6.5,
    rayleigh: 2.1,
    mieCoefficient: 0.008,
    mieDirectionalG: 0.86,
  },
  sunset: {
    bg: "#e7a992",
    fogColor: "#d99f91",
    exposure: 1.02,
    sunPos: [165, 9, -52],
    sunColor: "#ff8c52",
    sunIntensity: 2.25,
    hemiSky: "#fda4af",
    hemiGround: "#475569",
    hemiIntensity: 0.62,
    fillColor: "#93c5fd",
    fillIntensity: 0.35,
    envIntensity: 0.5,
    skyTopColor: "#6366f1",
    skyHorizonColor: "#fb923c",
    showSky: true,
    turbidity: 10,
    rayleigh: 3.4,
    mieCoefficient: 0.015,
    mieDirectionalG: 0.9,
  },
  night: {
    bg: "#0b1224",
    fogColor: "#0e172a",
    exposure: 0.96,
    sunPos: [-95, 115, 70],
    sunColor: "#93c5fd",
    sunIntensity: 0.85,
    hemiSky: "#1e3a8a",
    hemiGround: "#0f172a",
    hemiIntensity: 0.5,
    fillColor: "#60a5fa",
    fillIntensity: 0.3,
    envIntensity: 0.32,
    skyTopColor: "#1e3a8a",
    skyHorizonColor: "#1e293b",
    showSky: false,
    turbidity: 1,
    rayleigh: 0.2,
    mieCoefficient: 0.002,
    mieDirectionalG: 0.7,
  },
};

const ENV_RES_BY_QUALITY: Record<LightingQuality, number> = {
  low: 64,
  medium: 128,
  high: 256,
  ultra: 512,
};

export function SceneLighting() {
  const timeOfDay = useMapStore((s) => s.timeOfDay);
  const shadowMapSize = useGraphicsStore((s) => s.shadowMapSize);
  const lightingQuality = useGraphicsStore((s) => s.lightingQuality);
  const viewDistance = useGraphicsStore((s) => s.viewDistance);

  const getThree = useThree((s) => s.get);
  const preset = MOOD_PRESETS[timeOfDay];

  const shadowsEnabled = shadowMapSize > 0;
  const envResolution = ENV_RES_BY_QUALITY[lightingQuality];
  const fogNear = Math.round(viewDistance * 0.22);
  const fogFar = viewDistance;

  // Sync exposure, shadowMap mode/type, and camera far clip plane with Graphics Settings
  useEffect(() => {
    const { gl, camera } = getThree();
    gl.toneMappingExposure = preset.exposure;
    gl.shadowMap.enabled = shadowsEnabled;
    gl.shadowMap.type =
      shadowMapSize >= 2048 ? THREE.PCFSoftShadowMap : THREE.PCFShadowMap;
    gl.shadowMap.needsUpdate = true;

    if (camera instanceof THREE.PerspectiveCamera) {
      const targetFar = Math.max(3000, viewDistance + 600);
      if (camera.far !== targetFar) {
        camera.far = targetFar;
        camera.updateProjectionMatrix();
      }
    }
  }, [getThree, preset.exposure, shadowsEnabled, shadowMapSize, viewDistance]);

  return (
    <>
      <color attach="background" args={[preset.bg]} />
      <fog attach="fog" args={[preset.fogColor, fogNear, fogFar]} />

      {preset.showSky ? (
        <Sky
          distance={4500}
          sunPosition={preset.sunPos}
          turbidity={preset.turbidity}
          rayleigh={preset.rayleigh}
          mieCoefficient={preset.mieCoefficient}
          mieDirectionalG={preset.mieDirectionalG}
        />
      ) : (
        <Stars
          radius={360}
          depth={90}
          count={lightingQuality === "ultra" ? 3600 : 2200}
          factor={3.4}
          saturation={0.18}
          fade
          speed={0.35}
        />
      )}

      {/* Self-contained procedural IBL scaled by Lighting Quality (64..512) */}
      <Environment
        key={`${timeOfDay}-${envResolution}`}
        resolution={envResolution}
        frames={1}
        environmentIntensity={preset.envIntensity}
      >
        <Lightformer
          form="ring"
          intensity={lightingQuality === "ultra" ? 1.85 : 1.6}
          color={preset.skyTopColor}
          position={[0, 12, 0]}
          rotation={[Math.PI / 2, 0, 0]}
          scale={24}
        />
        <Lightformer
          form="rect"
          intensity={lightingQuality === "ultra" ? 1.45 : 1.2}
          color={preset.skyHorizonColor}
          position={[14, 4, 14]}
          rotation={[0, -Math.PI / 4, 0]}
          scale={[24, 8, 1]}
        />
        <Lightformer
          form="rect"
          intensity={0.75}
          color={preset.hemiSky}
          position={[-14, 5, -10]}
          rotation={[0, (3 * Math.PI) / 4, 0]}
          scale={[22, 8, 1]}
        />
      </Environment>

      <hemisphereLight
        args={[preset.hemiSky, preset.hemiGround, preset.hemiIntensity]}
      />

      {/* Primary Sun / Moon directional shadow light (keyed by shadowMapSize so 4K map reallocates cleanly) */}
      <directionalLight
        key={`sun-${shadowMapSize}`}
        castShadow={shadowsEnabled}
        position={preset.sunPos}
        color={preset.sunColor}
        intensity={preset.sunIntensity}
        shadow-mapSize-width={Math.max(512, shadowMapSize)}
        shadow-mapSize-height={Math.max(512, shadowMapSize)}
        shadow-camera-near={10}
        shadow-camera-far={520}
        shadow-camera-left={-155}
        shadow-camera-right={175}
        shadow-camera-top={155}
        shadow-camera-bottom={-155}
        shadow-bias={shadowMapSize >= 4096 ? -0.0002 : -0.00035}
        shadow-normalBias={shadowMapSize >= 4096 ? 0.025 : 0.04}
      />

      {/* Gentle opposing fill light to prevent harsh pitch-black shadows */}
      {lightingQuality !== "low" && (
        <directionalLight
          position={[-95, 55, -80]}
          color={preset.fillColor}
          intensity={preset.fillIntensity}
        />
      )}

      {/* Warm campus accent lights active at Night & Sunset */}
      {(timeOfDay === "night" || timeOfDay === "sunset") &&
        lightingQuality !== "low" && (
          <>
            <pointLight
              position={[44, 7, 3]}
              color="#ffd79a"
              intensity={timeOfDay === "night" ? 42 : 16}
              distance={45}
              decay={1.8}
            />
            <pointLight
              position={[24, 6.5, -4]}
              color="#ffe4b5"
              intensity={timeOfDay === "night" ? 30 : 10}
              distance={32}
              decay={1.8}
            />
            <pointLight
              position={[94, 6.5, -33]}
              color="#ffdca3"
              intensity={timeOfDay === "night" ? 45 : 16}
              distance={48}
              decay={1.8}
            />
            <pointLight
              position={[-12, 5.5, -2]}
              color="#ffe2ad"
              intensity={timeOfDay === "night" ? 24 : 8}
              distance={32}
              decay={1.8}
            />
          </>
        )}
    </>
  );
}
