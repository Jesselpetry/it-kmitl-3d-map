"use client";

import { useEffect, useRef } from "react";
import * as THREE from "three";
import { useFrame, useThree } from "@react-three/fiber";
import { useMapStore, virtualWalkInput } from "@/store/useMapStore";

const EYE_HEIGHT = 1.65;
const WALK_SPEED = 4.5;
const SPRINT_SPEED = 9.0;
const TURN_KEY_SPEED = 1.8; // rad/s for Q / E keyboard turning
const WALL_RADIUS = 0.36;
const MAX_STEP_UP = 0.72; // comfortably climbs outdoor/indoor stairs without jumping onto walls/roofs
const WALK_FOV = 66;
const MAX_PITCH = THREE.MathUtils.degToRad(75);
const LOOK_SENSITIVITY = 0.0038;

const DOWN_DIR = new THREE.Vector3(0, -1, 0);

const MOVEMENT_CODES = new Set([
  "KeyW",
  "KeyA",
  "KeyS",
  "KeyD",
  "KeyQ",
  "KeyE",
  "ArrowUp",
  "ArrowDown",
  "ArrowLeft",
  "ArrowRight",
]);

function isTypingInInput(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  return tag === "INPUT" || tag === "TEXTAREA" || target.isContentEditable;
}

export function WalkController() {
  const getThree = useThree((s) => s.get);

  const cameraMode = useMapStore((s) => s.cameraMode);
  const walkTeleportTarget = useMapStore((s) => s.walkTeleportTarget);
  const collisionMeshes = useMapStore((s) => s.collisionMeshes);

  const keysRef = useRef<Set<string>>(new Set());
  const yawRef = useRef(0);
  const pitchRef = useRef(0);
  const footYRef = useRef(0);
  const isDraggingRef = useRef(false);
  const activePointerIdRef = useRef<number | null>(null);
  const lastPointerRef = useRef({ x: 0, y: 0 });
  const lastTeleportNonceRef = useRef(-1);
  const needsGroundSnapRef = useRef(false);

  // Reusable scratch objects (zero per-frame allocations)
  const eulerRef = useRef(new THREE.Euler(0, 0, 0, "YXZ"));
  const forwardVecRef = useRef(new THREE.Vector3());
  const rightVecRef = useRef(new THREE.Vector3());
  const moveVecRef = useRef(new THREE.Vector3());
  const rayOriginRef = useRef(new THREE.Vector3());
  const rayDirRef = useRef(new THREE.Vector3());
  const worldNormalRef = useRef(new THREE.Vector3());
  const normalMatRef = useRef(new THREE.Matrix3());
  const raycasterRef = useRef<THREE.Raycaster>(new THREE.Raycaster());

  // Configure raycaster for BVH acceleration
  useEffect(() => {
    const rc = raycasterRef.current as THREE.Raycaster & {
      firstHitOnly?: boolean;
    };
    rc.firstHitOnly = true;
  }, []);

  // Helper: find the HIGHEST upward-facing walkable surface below (x, maxY, z).
  // Uses firstHitOnly = false so multi-story / stair meshes never stop prematurely on a ceiling/underside face.
  const sampleGroundY = (
    x: number,
    maxWalkableY: number,
    z: number,
    maxDropDist: number
  ): number | null => {
    if (!collisionMeshes || collisionMeshes.walkable.length === 0) return null;

    const rc = raycasterRef.current as THREE.Raycaster & {
      firstHitOnly?: boolean;
    };
    const prevFirstHit = rc.firstHitOnly;
    rc.firstHitOnly = false;

    const rayStartY = maxWalkableY + 0.12;
    rayOriginRef.current.set(x, rayStartY, z);
    rc.set(rayOriginRef.current, DOWN_DIR);
    rc.near = 0.01;
    rc.far = maxDropDist + 0.12;

    const hits = rc.intersectObjects(collisionMeshes.walkable, false);
    rc.firstHitOnly = prevFirstHit;

    let bestY: number | null = null;

    for (const hit of hits) {
      const y = hit.point.y;
      if (y > maxWalkableY + 0.02) continue;

      if (hit.face) {
        normalMatRef.current.getNormalMatrix(hit.object.matrixWorld);
        worldNormalRef.current
          .copy(hit.face.normal)
          .applyMatrix3(normalMatRef.current)
          .normalize();
        // Accept only upward-facing walkable surfaces (ignore undersides/ceilings & vertical risers)
        if (worldNormalRef.current.y < 0.55) continue;
      }

      if (bestY === null || y > bestY) {
        bestY = y;
      }
    }
    return bestY;
  };

  // Helper: check if moving along (dirX, dirZ) collides with solid full-height walls
  const isBlockedByWall = (
    originX: number,
    footY: number,
    originZ: number,
    dirX: number,
    dirZ: number,
    dist: number
  ): boolean => {
    if (!collisionMeshes || collisionMeshes.walls.length === 0) return false;
    const len = Math.hypot(dirX, dirZ);
    if (len < 1e-5) return false;

    const nx = dirX / len;
    const nz = dirZ / len;
    const rc = raycasterRef.current as THREE.Raycaster & {
      firstHitOnly?: boolean;
    };
    rc.firstHitOnly = false;
    rc.near = 0.04;
    rc.far = WALL_RADIUS + dist;

    // Shoulder-level ray so stairs, railings, and low curbs never trap the walker
    const rayY = footY + 1.35;
    const angles = [0, 0.32, -0.32];

    for (const ang of angles) {
      const cos = Math.cos(ang);
      const sin = Math.sin(ang);
      const rx = nx * cos - nz * sin;
      const rz = nx * sin + nz * cos;
      rayOriginRef.current.set(originX, rayY, originZ);
      rayDirRef.current.set(rx, 0, rz);
      rc.set(rayOriginRef.current, rayDirRef.current);

      const hits = rc.intersectObjects(collisionMeshes.walls, false);
      for (const hit of hits) {
        if (hit.distance > WALL_RADIUS + dist) continue;
        if (hit.face) {
          normalMatRef.current.getNormalMatrix(hit.object.matrixWorld);
          worldNormalRef.current
            .copy(hit.face.normal)
            .applyMatrix3(normalMatRef.current)
            .normalize();
          // Ignore floors/stairs/ramps; block only vertical walls
          if (Math.abs(worldNormalRef.current.y) > 0.45) continue;
        }
        return true;
      }
    }
    return false;
  };

  // Teleport / initialize walk position and orientation
  useEffect(() => {
    if (cameraMode !== "walk" || !walkTeleportTarget) return;

    const isNewTeleport =
      walkTeleportTarget.nonce !== lastTeleportNonceRef.current;
    if (!isNewTeleport && !(needsGroundSnapRef.current && collisionMeshes)) {
      return;
    }
    lastTeleportNonceRef.current = walkTeleportTarget.nonce;

    const [px, py, pz] = walkTeleportTarget.pos;
    const [lx, ly, lz] = walkTeleportTarget.lookAt;

    let resolvedFootY = Math.max(0, py - EYE_HEIGHT);
    if (collisionMeshes && collisionMeshes.walkable.length > 0) {
      const sampled = sampleGroundY(px, py, pz, 5.0);
      if (sampled !== null) {
        resolvedFootY = sampled;
      }
      needsGroundSnapRef.current = false;
    } else {
      needsGroundSnapRef.current = true;
    }

    const { camera } = getThree();
    footYRef.current = resolvedFootY;
    camera.position.set(px, resolvedFootY + EYE_HEIGHT, pz);

    const dx = lx - px;
    const dy = ly - (resolvedFootY + EYE_HEIGHT);
    const dz = lz - pz;
    const horizDist = Math.hypot(dx, dz) || 1;

    yawRef.current = Math.atan2(-dx, -dz);
    pitchRef.current = THREE.MathUtils.clamp(
      Math.atan2(dy, horizDist),
      -MAX_PITCH,
      MAX_PITCH
    );

    eulerRef.current.set(pitchRef.current, yawRef.current, 0, "YXZ");
    camera.quaternion.setFromEuler(eulerRef.current);

    if (camera instanceof THREE.PerspectiveCamera) {
      camera.fov = WALK_FOV;
      camera.updateProjectionMatrix();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cameraMode, walkTeleportTarget, collisionMeshes, getThree]);

  // Keyboard & pointer drag listeners active only in Walk mode
  useEffect(() => {
    if (cameraMode !== "walk") {
      keysRef.current.clear();
      isDraggingRef.current = false;
      activePointerIdRef.current = null;
      return;
    }

    // Blur any focused HUD button so Space/Enter/Arrows don't re-trigger buttons while walking
    if (
      document.activeElement instanceof HTMLElement &&
      !isTypingInInput(document.activeElement)
    ) {
      document.activeElement.blur();
    }

    const dom = getThree().gl.domElement;
    const prevCursor = dom.style.cursor;
    dom.style.cursor = "grab";

    const handleKeyDown = (e: KeyboardEvent) => {
      if (isTypingInInput(e.target)) return;
      if (MOVEMENT_CODES.has(e.code)) {
        e.preventDefault();
        keysRef.current.add(e.code);
      } else if (e.code === "ShiftLeft" || e.code === "ShiftRight") {
        keysRef.current.add(e.code);
      }
    };

    const handleKeyUp = (e: KeyboardEvent) => {
      keysRef.current.delete(e.code);
    };

    const handleBlur = () => {
      keysRef.current.clear();
      isDraggingRef.current = false;
      activePointerIdRef.current = null;
      dom.style.cursor = "grab";
    };

    const handlePointerDown = (e: PointerEvent) => {
      if (e.button !== 0 && e.pointerType === "mouse") return;
      if (
        document.activeElement instanceof HTMLElement &&
        !isTypingInInput(document.activeElement)
      ) {
        document.activeElement.blur();
      }
      isDraggingRef.current = true;
      activePointerIdRef.current = e.pointerId;
      lastPointerRef.current = { x: e.clientX, y: e.clientY };
      dom.style.cursor = "grabbing";
      try {
        dom.setPointerCapture(e.pointerId);
      } catch {
        // Ignore if pointer capture is unsupported
      }
    };

    const handlePointerMove = (e: PointerEvent) => {
      if (!isDraggingRef.current || activePointerIdRef.current !== e.pointerId) {
        return;
      }
      const dx = e.clientX - lastPointerRef.current.x;
      const dy = e.clientY - lastPointerRef.current.y;
      lastPointerRef.current = { x: e.clientX, y: e.clientY };

      yawRef.current -= dx * LOOK_SENSITIVITY;
      pitchRef.current = THREE.MathUtils.clamp(
        pitchRef.current - dy * LOOK_SENSITIVITY,
        -MAX_PITCH,
        MAX_PITCH
      );
    };

    const endDrag = (e: PointerEvent) => {
      if (activePointerIdRef.current !== e.pointerId) return;
      isDraggingRef.current = false;
      activePointerIdRef.current = null;
      dom.style.cursor = "grab";
      try {
        dom.releasePointerCapture(e.pointerId);
      } catch {
        // Ignore
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    window.addEventListener("keyup", handleKeyUp);
    window.addEventListener("blur", handleBlur);
    dom.addEventListener("pointerdown", handlePointerDown);
    dom.addEventListener("pointermove", handlePointerMove);
    dom.addEventListener("pointerup", endDrag);
    dom.addEventListener("pointercancel", endDrag);

    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("keyup", handleKeyUp);
      window.removeEventListener("blur", handleBlur);
      dom.removeEventListener("pointerdown", handlePointerDown);
      dom.removeEventListener("pointermove", handlePointerMove);
      dom.removeEventListener("pointerup", endDrag);
      dom.removeEventListener("pointercancel", endDrag);
      dom.style.cursor = prevCursor;
    };
  }, [cameraMode, getThree]);

  useFrame((state, rawDelta) => {
    if (cameraMode !== "walk") return;

    const camera = state.camera;
    const delta = Math.min(rawDelta, 0.05);
    const keys = keysRef.current;

    // Optional Q / E keyboard turning for trackpad convenience
    if (keys.has("KeyQ")) yawRef.current += TURN_KEY_SPEED * delta;
    if (keys.has("KeyE")) yawRef.current -= TURN_KEY_SPEED * delta;

    // 1. Update camera orientation from yaw & pitch
    eulerRef.current.set(pitchRef.current, yawRef.current, 0, "YXZ");
    camera.quaternion.setFromEuler(eulerRef.current);

    // 2. Gather WASD / Arrow / virtual touch D-pad movement
    let inputForward = virtualWalkInput.forward;
    let inputStrafe = virtualWalkInput.strafe;

    if (keys.has("KeyW") || keys.has("ArrowUp")) inputForward += 1;
    if (keys.has("KeyS") || keys.has("ArrowDown")) inputForward -= 1;
    if (keys.has("KeyD") || keys.has("ArrowRight")) inputStrafe += 1;
    if (keys.has("KeyA") || keys.has("ArrowLeft")) inputStrafe -= 1;

    inputForward = THREE.MathUtils.clamp(inputForward, -1, 1);
    inputStrafe = THREE.MathUtils.clamp(inputStrafe, -1, 1);

    const sprinting =
      keys.has("ShiftLeft") ||
      keys.has("ShiftRight") ||
      virtualWalkInput.sprint;
    const speed = sprinting ? SPRINT_SPEED : WALK_SPEED;

    let nextX = camera.position.x;
    let nextZ = camera.position.z;
    const isMoving =
      Math.abs(inputForward) > 0.01 || Math.abs(inputStrafe) > 0.01;

    if (isMoving) {
      forwardVecRef.current.set(
        -Math.sin(yawRef.current),
        0,
        -Math.cos(yawRef.current)
      );
      rightVecRef.current.set(
        Math.cos(yawRef.current),
        0,
        -Math.sin(yawRef.current)
      );

      moveVecRef.current
        .set(0, 0, 0)
        .addScaledVector(forwardVecRef.current, inputForward)
        .addScaledVector(rightVecRef.current, inputStrafe);

      if (moveVecRef.current.lengthSq() > 1) {
        moveVecRef.current.normalize();
      }

      const stepX = moveVecRef.current.x * speed * delta;
      const stepZ = moveVecRef.current.z * speed * delta;
      const stepDist = Math.hypot(stepX, stepZ);

      if (
        !isBlockedByWall(nextX, footYRef.current, nextZ, stepX, stepZ, stepDist)
      ) {
        nextX += stepX;
        nextZ += stepZ;
      } else {
        // Wall-slide fallback along X and Z independently
        if (
          Math.abs(stepX) > 1e-4 &&
          !isBlockedByWall(
            nextX,
            footYRef.current,
            nextZ,
            stepX,
            0,
            Math.abs(stepX)
          )
        ) {
          nextX += stepX;
        }
        if (
          Math.abs(stepZ) > 1e-4 &&
          !isBlockedByWall(
            nextX,
            footYRef.current,
            nextZ,
            0,
            stepZ,
            Math.abs(stepZ)
          )
        ) {
          nextZ += stepZ;
        }
      }

      // 3. Snap smoothly to walkable ground, stairs, terraces & interior floors
      const sampledY = sampleGroundY(
        nextX,
        footYRef.current + MAX_STEP_UP,
        nextZ,
        4.5
      );
      if (sampledY !== null) {
        // Climb smoothly up stairs (fast lerp) and step gently down stairs/curbs
        const isAscending = sampledY > footYRef.current;
        const rate = isAscending ? 22 : 14;
        const lerpAlpha = 1 - Math.exp(-rate * delta);
        footYRef.current = THREE.MathUtils.lerp(
          footYRef.current,
          sampledY,
          lerpAlpha
        );
      }
    }

    camera.position.set(nextX, footYRef.current + EYE_HEIGHT, nextZ);
  });

  return null;
}
