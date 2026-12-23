"use client";

import { useEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { useFrame, useThree } from "@react-three/fiber";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { useGraphicsStore, livePerfRef } from "@/store/useGraphicsStore";
import { useMapStore } from "@/store/useMapStore";

/**
 * Samples live WebGL FPS, frame time, draw calls, triangles, and buffer resolution
 * at ~2.5 Hz into a mutable ref so the UI monitor stays smooth without re-rendering Canvas.
 */
export function PerfStatsBridge() {
  const frameCountRef = useRef(0);
  const accTimeRef = useRef(0);

  useFrame((state, delta) => {
    frameCountRef.current += 1;
    accTimeRef.current += delta;

    if (accTimeRef.current >= 0.4) {
      const elapsed = accTimeRef.current;
      const frames = frameCountRef.current;
      const fps = Math.round(frames / elapsed);
      const frameMs = Number(((elapsed / frames) * 1000).toFixed(1));
      const { gl } = state;

      livePerfRef.current = {
        fps,
        frameMs,
        drawCalls: gl.info.render.calls,
        triangles: gl.info.render.triangles,
        textures: gl.info.memory.textures,
        geometries: gl.info.memory.geometries,
        width: gl.domElement.width,
        height: gl.domElement.height,
        maxAnisotropy: gl.capabilities.getMaxAnisotropy(),
      };

      frameCountRef.current = 0;
      accTimeRef.current = 0;
    }
  });

  return null;
}

function updateBloomPass(
  pass: UnrealBloomPass,
  cfg: { strength: number; radius: number; threshold: number }
): void {
  pass.strength = cfg.strength;
  pass.radius = cfg.radius;
  pass.threshold = cfg.threshold;
}

/**
 * Native Three.js 0.188 Post-Processing Pipeline (MS-RT + Selective HDR Bloom + ACES OutputPass).
 * Mounted only when `postProcessing` is enabled so Low/Medium/High have zero composer overhead.
 */
function PostEffectsInner() {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera);
  const size = useThree((s) => s.size);
  const dpr = useThree((s) => s.viewport.dpr);
  const timeOfDay = useMapStore((s) => s.timeOfDay);

  const bloomConfig = useMemo(() => {
    if (timeOfDay === "night") {
      return { strength: 0.48, radius: 0.52, threshold: 0.82 };
    }
    if (timeOfDay === "sunset") {
      return { strength: 0.34, radius: 0.46, threshold: 0.92 };
    }
    if (timeOfDay === "gold") {
      return { strength: 0.24, radius: 0.42, threshold: 1.02 };
    }
    return { strength: 0.16, radius: 0.35, threshold: 1.12 };
  }, [timeOfDay]);

  const { composer, bloomPass, renderTarget } = useMemo(() => {
    const rt = new THREE.WebGLRenderTarget(
      Math.max(1, Math.floor(size.width * dpr)),
      Math.max(1, Math.floor(size.height * dpr)),
      {
        type: THREE.HalfFloatType,
        samples: gl.capabilities.isWebGL2 ? 4 : 0,
      }
    );

    const comp = new EffectComposer(gl, rt);
    comp.setPixelRatio(dpr);
    comp.setSize(size.width, size.height);

    const renderPass = new RenderPass(scene, camera);
    const bloom = new UnrealBloomPass(
      new THREE.Vector2(size.width, size.height),
      0.25,
      0.4,
      0.95
    );
    const outputPass = new OutputPass();

    comp.addPass(renderPass);
    comp.addPass(bloom);
    comp.addPass(outputPass);

    return { composer: comp, bloomPass: bloom, renderTarget: rt };
    // Re-create composer only if core WebGL/scene/camera instances change
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gl, scene, camera]);

  // Keep composer resolution synced with viewport size & renderScale (dpr)
  useEffect(() => {
    composer.setPixelRatio(dpr);
    composer.setSize(size.width, size.height);
    bloomPass.resolution.set(size.width, size.height);
  }, [composer, bloomPass, size.width, size.height, dpr]);

  // Update selective bloom tuning when switching Day / Gold / Sunset / Night
  useEffect(() => {
    updateBloomPass(bloomPass, bloomConfig);
  }, [bloomPass, bloomConfig]);

  // Dispose GPU buffers cleanly when toggled off or unmounted
  useEffect(() => {
    return () => {
      composer.dispose();
      renderTarget.dispose();
    };
  }, [composer, renderTarget]);

  // Priority 1 takes over rendering from R3F's default renderer while active
  useFrame(() => {
    composer.render();
  }, 1);

  return null;
}

export function PostEffects() {
  const postProcessing = useGraphicsStore((s) => s.postProcessing);
  if (!postProcessing) return null;
  return <PostEffectsInner />;
}
