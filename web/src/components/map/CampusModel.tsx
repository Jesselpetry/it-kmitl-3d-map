"use client";

import { useEffect, useRef } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import { useMapStore } from "@/store/useMapStore";
import {
  useGraphicsStore,
  type LightingQuality,
  type TextureTier,
} from "@/store/useGraphicsStore";
import { ensureBvhSetup } from "./bvhSetup";

ensureBvhSetup();

const MODEL_PATHS: Record<TextureTier, string> = {
  "1k": "/models/kmitl_web.glb",
  "2k": "/models/kmitl_web_ultra.glb",
};
const DRACO_PATH = "/draco/";

const NO_CAST_SHADOW_PATTERN =
  /town|city|context|terrain|ground|road|asphalt|far|sky|water|canal|horizon|surround|osm|open_building/i;

/**
 * Normalize GLTFLoader-sanitized node paths (spaces -> underscores, dots stripped)
 * so collection & mesh patterns match reliably.
 */
function normalizePath(path: string): string {
  return path.replace(/[_\s.]+/g, " ").trim();
}

/** Walkable floors, ground, terraces, steps & indoor stairs (excluding lamps, fans, furniture, signs) */
const WALKABLE_INCLUDE_PATTERN =
  /Site\/Ground\/|Terrace,? stairs|Parking hall|Entrance hall|Hall floors and ceilings|Hall walls and stairs|Hall galleries|Canteen floor 1|Canteen slabs and beams|Canteen west steps|Canteen south steps|Canteen stair tower/i;

const WALKABLE_EXCLUDE_PATTERN =
  /lamp|light|fan|\bsign\s+\d|parking sign|canteen sign|cctv sign|banner|fountain|pump|pool|railing|table|chair|bench|seat|cabinet|pipe|fixture/i;

/** Solid vertical walls for Walk collision (doors/glass/trees/furniture remain pass-through) */
const SOLID_WALL_PATTERN =
  /Building\/Walls\/|Building\/Auditorium\/|Hall walls and stairs|Canteen walls floor 1|Canteen walls floor 2|Canteen\/Stalls\//i;

/** Exact material groups exported by export_web.py */
const EXTERIOR_GLOW_WINDOWS = new Set([
  "KMITL glass_ribbon",
  "KMITL glass_window",
  "KMITL glass_curtain",
  "KMITL glass_dark",
  "KMITL canteen_pane",
  "KMITL glass_far",
]);

const OUTDOOR_LAMPS = new Set([
  "KMITL street_light",
  "KMITL garden_light",
  "KMITL perforated",
  "KMITL canteen_louvre",
]);

const INTERIOR_AND_VEHICLE_LIGHTS = new Set([
  "KMITL tube_light",
  "KMITL downlight",
  "KMITL downlight_warm",
  "KMITL room_glow",
  "KMITL cove",
  "KMITL canteen_tube",
  "KMITL canteen_globe",
  "KMITL head_light",
  "KMITL tail_light",
]);

const TRANSPARENT_GLASS = new Set([
  "KMITL glass_lobby",
  "KMITL glass_clear",
  "KMITL canteen_frosted",
]);

const SHADER_DETAIL_BY_QUALITY: Record<
  LightingQuality,
  { normalScale: number; envMapIntensity: number }
> = {
  low: { normalScale: 0.4, envMapIntensity: 0.35 },
  medium: { normalScale: 0.85, envMapIntensity: 0.75 },
  high: { normalScale: 1.0, envMapIntensity: 1.05 },
  ultra: { normalScale: 1.35, envMapIntensity: 1.4 },
};

type EmissiveGroup = "exterior_window" | "outdoor_lamp" | "interior_light";

interface TrackedEmissiveMat {
  material: THREE.MeshStandardMaterial;
  originalEmissive: THREE.Color;
  originalIntensity: number;
  group: EmissiveGroup;
  isTailLight: boolean;
}

interface TrackedStandardMat {
  material: THREE.MeshStandardMaterial;
  baseNormalScale: THREE.Vector2;
}

function getObjectHierarchyPath(obj: THREE.Object3D): string {
  const parts: string[] = [];
  let cur: THREE.Object3D | null = obj;
  while (cur) {
    if (cur.name) parts.push(cur.name);
    cur = cur.parent;
  }
  return parts.reverse().join("/");
}

function applyMoodEmissive(
  tracked: TrackedEmissiveMat[],
  timeOfDay: "day" | "gold" | "sunset" | "night"
): void {
  if (!tracked.length) return;

  const warmWindowColor = new THREE.Color("#ffd48a");
  const sunsetWindowColor = new THREE.Color("#ffba70");
  const warmLampColor = new THREE.Color("#ffe7b3");
  const brightInteriorColor = new THREE.Color("#fff4d6");
  const tailRedColor = new THREE.Color("#ff3b30");

  for (const item of tracked) {
    const { material, originalEmissive, originalIntensity, group, isTailLight } =
      item;

    if (timeOfDay === "night") {
      if (group === "exterior_window") {
        material.emissive.copy(warmWindowColor);
        material.emissiveIntensity = Math.max(originalIntensity, 0.65);
      } else if (group === "outdoor_lamp") {
        material.emissive.copy(warmLampColor);
        material.emissiveIntensity = Math.max(originalIntensity * 2.4, 2.0);
      } else {
        material.emissive.copy(isTailLight ? tailRedColor : brightInteriorColor);
        material.emissiveIntensity = Math.max(originalIntensity * 1.5, 1.65);
      }
    } else if (timeOfDay === "sunset") {
      if (group === "exterior_window") {
        material.emissive.copy(sunsetWindowColor);
        material.emissiveIntensity = Math.max(originalIntensity, 0.24);
      } else if (group === "outdoor_lamp") {
        material.emissive.copy(warmLampColor);
        material.emissiveIntensity = Math.max(originalIntensity * 1.5, 1.0);
      } else {
        material.emissive.copy(isTailLight ? tailRedColor : brightInteriorColor);
        material.emissiveIntensity = Math.max(originalIntensity * 1.15, 1.0);
      }
    } else {
      material.emissive.copy(originalEmissive);
      material.emissiveIntensity = originalIntensity;
    }
  }
}

function applyTextureAnisotropy(
  textures: THREE.Texture[],
  targetAniso: number
): void {
  for (const tex of textures) {
    if (tex.anisotropy !== targetAniso) {
      tex.anisotropy = targetAniso;
      tex.needsUpdate = true;
    }
  }
}

function applyShaderDetail(
  materials: TrackedStandardMat[],
  lightingQuality: LightingQuality
): void {
  const { normalScale, envMapIntensity } =
    SHADER_DETAIL_BY_QUALITY[lightingQuality];
  for (const item of materials) {
    item.material.envMapIntensity = envMapIntensity;
    if (item.material.normalMap && item.material.normalScale) {
      item.material.normalScale.set(
        item.baseNormalScale.x * normalScale,
        item.baseNormalScale.y * normalScale
      );
    }
  }
}

function applyDetailVisibility(
  groups: {
    cars: THREE.Object3D[];
    plants: THREE.Object3D[];
    surroundings: THREE.Object3D[];
  },
  flags: { showCars: boolean; showPlants: boolean; showSurroundings: boolean }
): void {
  for (const obj of groups.cars) obj.visible = flags.showCars;
  for (const obj of groups.plants) obj.visible = flags.showPlants;
  for (const obj of groups.surroundings) obj.visible = flags.showSurroundings;
}

function CampusModelInner({ modelPath }: { modelPath: string }) {
  const { scene } = useGLTF(modelPath, DRACO_PATH);
  const gl = useThree((s) => s.gl);

  const timeOfDay = useMapStore((s) => s.timeOfDay);
  const setCollisionMeshes = useMapStore((s) => s.setCollisionMeshes);
  const setModelReady = useMapStore((s) => s.setModelReady);

  const anisotropy = useGraphicsStore((s) => s.anisotropy);
  const lightingQuality = useGraphicsStore((s) => s.lightingQuality);
  const showCars = useGraphicsStore((s) => s.showCars);
  const showPlants = useGraphicsStore((s) => s.showPlants);
  const showSurroundings = useGraphicsStore((s) => s.showSurroundings);

  const trackedEmissiveRef = useRef<TrackedEmissiveMat[]>([]);
  const trackedStandardRef = useRef<TrackedStandardMat[]>([]);
  const trackedTexturesRef = useRef<THREE.Texture[]>([]);
  const detailGroupsRef = useRef<{
    cars: THREE.Object3D[];
    plants: THREE.Object3D[];
    surroundings: THREE.Object3D[];
  }>({ cars: [], plants: [], surroundings: [] });
  const collisionRef = useRef<{
    walkable: THREE.Object3D[];
    walls: THREE.Object3D[];
  }>({ walkable: [], walls: [] });
  const indexedSceneRef = useRef<THREE.Object3D | null>(null);

  // One-time scene setup per loaded GLB tier (1K vs 2K Ultra)
  useEffect(() => {
    if (!scene) return;

    if (indexedSceneRef.current !== scene) {
      indexedSceneRef.current = scene;
      const trackedEmissive: TrackedEmissiveMat[] = [];
      const trackedStandard: TrackedStandardMat[] = [];
      const trackedTextures: THREE.Texture[] = [];
      const walkable: THREE.Object3D[] = [];
      const walls: THREE.Object3D[] = [];
      const cars: THREE.Object3D[] = [];
      const plants: THREE.Object3D[] = [];
      const surroundings: THREE.Object3D[] = [];

      const seenMats = new Set<THREE.Material>();
      const seenTextures = new Set<THREE.Texture>();
      const tmpBox = new THREE.Box3();
      const tmpSize = new THREE.Vector3();

      scene.updateMatrixWorld(true);

      scene.traverse((obj) => {
        const normName = normalizePath(obj.name);
        if (normName === "Cars") cars.push(obj);
        if (normName === "Plants for the toon look") plants.push(obj);
        if (normName === "Surroundings") surroundings.push(obj);

        if (!(obj instanceof THREE.Mesh)) return;

        const rawPath = getObjectHierarchyPath(obj);
        const hierarchyPath = normalizePath(rawPath);
        const isWalkable =
          WALKABLE_INCLUDE_PATTERN.test(hierarchyPath) &&
          !WALKABLE_EXCLUDE_PATTERN.test(hierarchyPath);
        const isWall = SOLID_WALL_PATTERN.test(hierarchyPath);

        const geom = obj.geometry as THREE.BufferGeometry | undefined;
        if (geom && geom.attributes?.position) {
          if (
            (isWalkable || isWall) &&
            !geom.boundsTree &&
            typeof geom.computeBoundsTree === "function"
          ) {
            try {
              geom.computeBoundsTree();
            } catch {
              // Skip degenerate geometry cleanly
            }
          }
          if (!geom.boundingBox) {
            geom.computeBoundingBox();
          }
        }

        if (isWalkable) walkable.push(obj);
        if (isWall) walls.push(obj);

        const materials = Array.isArray(obj.material)
          ? obj.material
          : [obj.material];

        let isSeeThroughGlass = false;

        for (const mat of materials) {
          if (!mat) continue;

          if (TRANSPARENT_GLASS.has(mat.name)) {
            isSeeThroughGlass = true;
            if (mat.transparent) {
              mat.depthWrite = false;
            }
          }

          if (seenMats.has(mat)) continue;
          seenMats.add(mat);

          if (mat instanceof THREE.MeshStandardMaterial) {
            trackedStandard.push({
              material: mat,
              baseNormalScale: mat.normalScale
                ? mat.normalScale.clone()
                : new THREE.Vector2(1, 1),
            });

            const texCandidates = [
              mat.map,
              mat.normalMap,
              mat.roughnessMap,
              mat.metalnessMap,
              mat.emissiveMap,
              mat.aoMap,
            ];
            for (const tex of texCandidates) {
              if (tex && !seenTextures.has(tex)) {
                seenTextures.add(tex);
                trackedTextures.push(tex);
              }
            }

            if (EXTERIOR_GLOW_WINDOWS.has(mat.name)) {
              trackedEmissive.push({
                material: mat,
                originalEmissive: mat.emissive.clone(),
                originalIntensity: mat.emissiveIntensity,
                group: "exterior_window",
                isTailLight: false,
              });
            } else if (OUTDOOR_LAMPS.has(mat.name)) {
              trackedEmissive.push({
                material: mat,
                originalEmissive: mat.emissive.clone(),
                originalIntensity: mat.emissiveIntensity,
                group: "outdoor_lamp",
                isTailLight: false,
              });
            } else if (INTERIOR_AND_VEHICLE_LIGHTS.has(mat.name)) {
              trackedEmissive.push({
                material: mat,
                originalEmissive: mat.emissive.clone(),
                originalIntensity: mat.emissiveIntensity,
                group: "interior_light",
                isTailLight: mat.name === "KMITL tail_light",
              });
            }
          }
        }

        let isHuge = false;
        if (geom?.boundingBox) {
          tmpBox.copy(geom.boundingBox).applyMatrix4(obj.matrixWorld);
          tmpBox.getSize(tmpSize);
          isHuge = tmpSize.x > 220 || tmpSize.z > 220;
        }

        obj.castShadow =
          !isSeeThroughGlass &&
          !isHuge &&
          !NO_CAST_SHADOW_PATTERN.test(hierarchyPath);
        obj.receiveShadow = !isSeeThroughGlass;
      });

      trackedEmissiveRef.current = trackedEmissive;
      trackedStandardRef.current = trackedStandard;
      trackedTexturesRef.current = trackedTextures;
      detailGroupsRef.current = { cars, plants, surroundings };
      collisionRef.current = { walkable, walls };
    }

    setCollisionMeshes(collisionRef.current);
    setModelReady(true);

    return () => {
      setCollisionMeshes(null);
    };
  }, [scene, setCollisionMeshes, setModelReady]);

  // Mood-reactive emissive glow matched to exact kmitl_web.glb materials
  useEffect(() => {
    applyMoodEmissive(trackedEmissiveRef.current, timeOfDay);
  }, [timeOfDay, scene]);

  // Apply GPU anisotropic filtering dynamically across all loaded PBR textures
  useEffect(() => {
    const maxAniso = gl.capabilities.getMaxAnisotropy();
    applyTextureAnisotropy(
      trackedTexturesRef.current,
      Math.min(anisotropy, maxAniso)
    );
  }, [anisotropy, gl, scene]);

  // Apply shader surface relief (normalScale) and reflection richness (envMapIntensity)
  useEffect(() => {
    applyShaderDetail(trackedStandardRef.current, lightingQuality);
  }, [lightingQuality, scene]);

  // Toggle major scene detail groups dynamically for instant FPS tuning
  useEffect(() => {
    applyDetailVisibility(detailGroupsRef.current, {
      showCars,
      showPlants,
      showSurroundings,
    });
  }, [showCars, showPlants, showSurroundings, scene]);

  return <primitive object={scene} />;
}

export function CampusModel() {
  const textureTier = useGraphicsStore((s) => s.textureTier);
  const modelPath = MODEL_PATHS[textureTier];
  return <CampusModelInner key={modelPath} modelPath={modelPath} />;
}

useGLTF.preload(MODEL_PATHS["1k"], DRACO_PATH);
