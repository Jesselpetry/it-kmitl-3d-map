# Changelog

All notable changes to **`it-kmitl-3d-map`** (both the Blender 3D Map and the Interactive Web Explorer) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) as detailed in [VERSION.md](VERSION.md).

---

## [Unreleased]

### Added
- *(Contributors: list new 3D map areas, camera presets, or web features here)*

### Changed
- *(Contributors: list visual, material, UI, or pipeline adjustments here)*

### Fixed
- *(Contributors: list bug fixes, collision fixes, or Z-fighting fixes here)*

---

## [0.2.0] - 2026-12-24

Public Beta (Work in Progress) open-source release adding the live Interactive 3D Web Explorer at **https://it3d.chatan.in.th**.

### Added
- **Automated Web GLB Export Pipeline (`./map export-web`):**
  - Added [`src/kmitl_exterior/export_web.py`](src/kmitl_exterior/export_web.py) converting `models/kmitl_exterior.blend` (154 MB) into Draco + WebP glTF 2.0 assets with `KMITL Haze` bypassed, lightweight toon trees enabled, 247 material-accurate PBR shaders, transparent lobby/canteen glass, and 16 Y-up converted camera presets (`web/src/data/cameras_yup.json`).
  - Generated Standard 1K (`web/public/models/kmitl_web.glb`, 8.3 MB) and Ultra 2K (`web/public/models/kmitl_web_ultra.glb`, 29 MB) web model packs.
- **Interactive 3D Web Explorer (`web/` — Next.js 16 + Tailwind CSS v4 + shadcn/ui + React Three Fiber):**
  - Clean white light-theme design system (`web/DESIGN_SYSTEM.md`) with official IT KMITL SVG logo, unified floating `Panel` primitives, padded collapsible Left Side Panel (16 categorized campus spots + search), Top-Right unified toolbar, Bottom-Right location card, and Credits dialog.
  - **First-Person Walk Mode:** `WASD` / Arrows + `Shift` sprint + `Q/E` or drag-to-look with BVH-accelerated ground/stair/floor snapping (supports front entrance stairs, 1F lobby, indoor stairs, and `iT FOOD CENTER` steps) and solid wall collision.
  - **4 Time-of-Day Lighting Moods:** `Day`, `Gold`, `Sunset`, and `Night` with reactive glowing windows and outdoor/interior lamps.
  - **Game-Style Graphics Settings & Live FPS Monitor:** `Low` / `Medium` / `High` / `Ultra 2K` presets plus granular Render Scale (`0.75×–2.0×`), 1K/2K Texture Pack, Anisotropic Filtering (`1×–16×`), Shadow Map (`Off–4096`), IBL & Normal Shader quality, native Three.js HDR Bloom + MSAA post-processing, View Distance, and Scene Object toggles (`Cars`, `Plants`, `Surroundings`).
  - **SEO & Open Graph:** Generated `1200×630` editorial white OG image (`web/public/images/og-image.png`), SVG favicon, Twitter Card, JSON-LD, `robots.txt`, and `sitemap.xml` configured for `https://it3d.chatan.in.th`.
- **Open-Source Governance:** Added MIT `LICENSE`, `THIRD_PARTY_NOTICES.md`, `VERSION`, `VERSION.md`, `CHANGELOG.md`, updated `CONTRIBUTING.md`, and GitHub PR & Issue templates.

---

## [0.1.0] - 2026-12-24

Initial code-driven 3D Map release for Blender 4.5.3 LTS.

### Added
- Code-driven Blender 4.5.3 LTS generator (`src/kmitl_exterior/`) for IT KMITL Building, real 1F/M/2F Lobby interior, `iT FOOD CENTER` (exterior, dining hall, 72 tables, 11 stalls, 2F), surrounding campus & 1.7 km Ladkrabang town (OSM + Google Open Buildings 2.5D).
- 4 packed skies (`Day`, `Gold`, `Sunset`, `Night`), 16 standardized camera presets (`models/cameras.json`), automated QA (`./map check` -> `0 problems`), IT-KMITL 3D logo asset pack (`assets/logos/it_kmitl/`), and 26-shot showcase album (`showcase/`).
