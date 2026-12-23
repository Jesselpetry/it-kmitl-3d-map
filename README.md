<div align="center">
  <img src="assets/branding/IT-KMITL-Logo.png" alt="IT KMITL Logo" width="420"/>
  <br/><br/>
  <strong>English</strong> · <a href="README.th.md">ภาษาไทย</a>
  <br/><br/>
  <a href="https://it3d.chatan.in.th"><img src="https://img.shields.io/badge/Live%203D%20Map-it3d.chatan.in.th-2255A4?style=flat-square" alt="Live 3D Map"/></a>
  <a href="VERSION.md"><img src="https://img.shields.io/badge/version-v0.2.0%20(WIP)-0F172A?style=flat-square" alt="Version v0.2.0"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-16A34A?style=flat-square" alt="MIT License"/></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-2255A4?style=flat-square" alt="PRs Welcome"/></a>
</div>

---

# IT KMITL 3D Map (`it-kmitl-3d-map`)

**Open-source, code-driven 3D campus map of the School of Information Technology, KMITL (Bangkok, Thailand) and `iT FOOD CENTER` — built for Blender 4.5 LTS with an interactive WebGL explorer at [it3d.chatan.in.th](https://it3d.chatan.in.th).**

> **Open Source · Work in Progress (`v0.2.0`):** Released under the [MIT License](LICENSE). The 3D model and interactive web explorer are actively evolving — pull requests are welcome for both the Blender 3D map (`src/`, `data/`) and the Next.js web app (`web/`). See [CONTRIBUTING.md](CONTRIBUTING.md) and [VERSION.md](VERSION.md).

Built procedurally from measured architectural data (`data/`) and Python scripts (`src/`) for animation, games, architectural visualization, and browser-based 3D exploration — featuring 4 packed lighting moods, a real see-through entrance lobby, the complete two-story canteen, campus grounds, and 1.7 km of surrounding Ladkrabang town context.

<div align="center">
  <img src="showcase/01_Hero_Front_Lawn_Day.jpg" alt="IT KMITL 3D Model Hero View" width="880"/>
  <br/>
  <sub>IT KMITL front lawn, fountain pool, signage wall, and real entrance lobby visible through glass (Blender 4.5.3 LTS · EEVEE Next)</sub>
</div>

---

## Highlights

- **IT KMITL Main Building:** Built from real-world measurements (photos, panoramas, and satellite imagery; major landmarks accurate within ~0.3 m) with recessed window bays and night-lit rooms across all floors.
- **Real Entrance Lobby Interior:** Ground floor (1F), mezzanine (M), 2F gallery, stairs, reception counter, seating, and `IT KMITL` / `KMITL FIGHT` signage — visible through transparent glass in both day and night scenes.
- **Canteen (`iT FOOD CENTER`):** Exterior, solar roof, open central hall, 72 dining tables, 11 food stalls, and 2F gallery included in the same `.blend` file.
- **IT-KMITL 3D Logo Asset Pack:** Placed in 3 campus locations (west tower wall, east glass doors, and canteen sign) plus standalone `.blend`, `.glb`, `.svg`, and 2048px PNG assets in [`assets/logos/it_kmitl/`](assets/logos/it_kmitl/README.md).
- **Campus & 1.7 km Town Context:** Chalong Krung Road, `KMITL FIGHT` vehicle gate canopy, footbridge, surrounding campus buildings, lightweight toon-style and realistic foliage, and OpenStreetMap city context.
- **4 Lighting Moods in One File:** `KMITL 1 Day`, `KMITL 2 Gold`, `KMITL 3 Sunset`, and `KMITL 4 Night` with packed PBR textures and skies.
- **Interactive 3D Web Explorer ([it3d.chatan.in.th](https://it3d.chatan.in.th)):** Next.js 16 + Tailwind CSS v4 + shadcn/ui + React Three Fiber viewer with 16 camera presets, 4 lighting moods, First-Person Walk Mode (`WASD` + stairs/floor collision), game-style Graphics Settings (`Low` to `Ultra 2K`), and a live FPS monitor.

---

## Architectural Drawings & Reference Atlas (18 Sheets)

Every major building dimension is documented as measured architectural drawings (floor plans, 4-side elevations, cross-sections, and facade module details) alongside open-licensed **KartaView (`CC BY-SA 4.0`)** reference photos.

👉 **Browse all 18 drawings and public reference photos in [`docs/DRAWINGS_AND_REFERENCES.md`](docs/DRAWINGS_AND_REFERENCES.md)**

| IT KMITL Building — South Elevation (`data/it_kmitl/`) | IT KMITL Building — Entrance & Lobby Plan |
| :---: | :---: |
| [![IT KMITL South Elevation](data/it_kmitl/drawings/02_elevation_south.png)](data/it_kmitl/drawings/02_elevation_south.png) | [![IT KMITL Entrance Plan](data/it_kmitl/drawings/06_entrance_plan.png)](data/it_kmitl/drawings/06_entrance_plan.png) |

| `iT FOOD CENTER` — Floor 1 Plan (72 tables, 11 stalls) | `iT FOOD CENTER` — Section A–A through Main Hall |
| :---: | :---: |
| [![Canteen Floor 1 Plan](data/it_canteen/drawings/01_plan_floor1.png)](data/it_canteen/drawings/01_plan_floor1.png) | [![Canteen Section A-A](data/it_canteen/drawings/04_section_AA.png)](data/it_canteen/drawings/04_section_AA.png) |

- Per-location documentation & drawings: **[IT Building (`data/it_kmitl/README.md`)](data/it_kmitl/README.md)** · **[Canteen (`data/it_canteen/README.md`)](data/it_canteen/README.md)** · **[3D Logo Pack (`assets/logos/it_kmitl/README.md`)](assets/logos/it_kmitl/README.md)** · **[Full 18-Sheet Atlas (`docs/DRAWINGS_AND_REFERENCES.md`)](docs/DRAWINGS_AND_REFERENCES.md)**

---

## 26-View Full HD Showcase

Browse all 26 rendered views (day, golden hour, sunset, night, all 4 facades, aerials, lobby interior, and canteen) in [`showcase/`](showcase/README.md) or open the offline gallery at [`showcase/gallery.html`](showcase/gallery.html).

[![Contact Sheet 26 Views](showcase/00_Album_Contact_Sheet.jpg)](showcase/00_Album_Contact_Sheet.jpg)

---

## Repository Structure

```text
it-kmitl-3d-map/
├── map                         # Unified CLI (./map build | check | preview | album | logo | export-web | sync)
├── web/                        # Interactive 3D Web Explorer (Next.js 16 + shadcn/ui + React Three Fiber)
├── models/
│   ├── kmitl_exterior.blend    # Ready-to-use Blender 4.5 scene (154 MB, Git LFS, 4 skies)
│   ├── cameras.json            # 16 standardized camera presets (Z-up)
│   └── archive/                # Legacy v1 model (Git LFS)
├── src/
│   ├── kmitl_exterior/         # Code-driven Blender Python modules + export_web.py (Draco + WebP GLB)
│   └── it_kmitl_logo.py        # IT-KMITL 3D logo builder
├── data/
│   ├── it_kmitl/               # Building & site measurements (JSON, GeoJSON, 9 drawings, CC BY-SA photos)
│   └── it_canteen/             # Canteen measurements, stall catalog, and 9 drawings
├── assets/
│   ├── branding/               # Faculty & institute banner (IT-KMITL-Logo.png)
│   ├── logos/it_kmitl/         # Standalone logo assets (.blend, .glb, SVG, 2048px PNG)
│   ├── fonts/Kanit/            # Kanit Thai/Latin font (SIL OFL 1.1)
│   └── cc0/                    # (gitignored) Poly Haven CC0 textures & skies fetched on build
├── showcase/                   # 26 Full HD renders + Contact Sheet + gallery.html
├── docs/
│   ├── DRAWINGS_AND_REFERENCES.md  # Full 18-sheet architectural drawing & reference photo atlas
│   ├── HANDOFF_AND_TODO.md         # Remaining accuracy checklist & coordinates
│   ├── BUILD_PLAN.md               # Architecture, coordinate frame & engineering notes
│   └── IT_KMITL_LOGO_ASSET_GUIDE.md
├── VERSION                     # Current SemVer release (0.2.0)
├── VERSION.md                  # Versioning & release workflow specification
├── CHANGELOG.md                # Release history & Unreleased PR log
├── LICENSE                     # MIT License
├── THIRD_PARTY_NOTICES.md      # OpenStreetMap, Open Buildings, Poly Haven, Kanit & KartaView notices
├── CONTRIBUTING.md             # Contributor guide (Blender 3D & Next.js Web PR workflow)
├── README.th.md                # Thai README (ภาษาไทย)
└── AGENTS.md                   # Operating rules for AI coding agents
```

---

## Quickstart

### 1. Clone & Pull `.blend` Files via Git LFS
Large `.blend` binaries are tracked with **Git LFS**. Pull them before opening in Blender:

```bash
git clone https://github.com/Jesselpetry/it-kmitl-3d-map.git
cd it-kmitl-3d-map
git lfs install
git lfs pull
```

### 2. Open in Blender 4.5.3 LTS
1. Open [`models/kmitl_exterior.blend`](models/kmitl_exterior.blend)
2. Switch lighting moods from the top-right **Scene** selector: `KMITL 1 Day` / `KMITL 2 Gold` / `KMITL 3 Sunset` / `KMITL 4 Night`
3. Press **`Z` → Rendered** (initial shader compilation takes ~1 minute)
4. Switch viewpoints from the `Cameras` collection or press **`Shift + ~`** to fly/walk with `W A S D`

### 3. Rebuild & Export from Code (~10s)

```bash
./map build                     # Rebuild models/kmitl_exterior.blend & models/cameras.json (auto-fetches CC0 assets)
./map check                     # Automated QA check (must finish with RESULT 0 problems)
./map preview "--sky day --w 1280" frontLawn canteenPlaza   # Fast preview render without overwriting the main file
./map album                     # Render the 26-shot showcase album into showcase/
./map export-web                # Export Draco + WebP web GLB (~8.3 MB) & Y-up cameras into web/
```

### 4. Run the Interactive 3D Web Explorer (`web/`)

- **Live Demo:** **[https://it3d.chatan.in.th](https://it3d.chatan.in.th)**

> **Work in Progress:** Both the 3D campus model and web explorer are under active development; some interior details, canteen shop names, and surfaces are still being refined.

```bash
cd web
pnpm install
pnpm dev                        # Open http://localhost:3000
```

> **Deploy on Vercel:** Import this repository and set **Root Directory** to `web`.

### 5. Append into External Blender / 3D Projects
`models/kmitl_exterior.blend` exposes a single top-level collection named `kmitl_exterior`, 16 standardized presets in `models/cameras.json`, and World custom properties (`mood`: `day` | `gold` | `sunset` | `night`) for clean appending into external Blender, animation, or game pipelines:

```bash
./map sync <target-project-dir>
```

---

## Contributing & Versioning

Pull requests, bug reports, and on-site campus measurements/photos are welcome!

- **Contributor Guide (3D & Web):** [CONTRIBUTING.md](CONTRIBUTING.md)
- **Versioning & Release Control:** [VERSION.md](VERSION.md) · [CHANGELOG.md](CHANGELOG.md)
- **Open Accuracy & Modelling TODOs:** [docs/HANDOFF_AND_TODO.md](docs/HANDOFF_AND_TODO.md)

---

## License & Attributions

- **Original code, scripts, web app & architectural drawings (`src/`, `web/`, `map`, `drawings/01–08`):** Licensed under the **[MIT License](LICENSE)**.
- **Full third-party licenses & institutional trademark notice:** See **[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)**.

When publishing renders, videos, or web deployments showing the surrounding campus/city context, **include these required attributions:**

- `© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright`
- `Building heights: Google Open Buildings 2.5D Temporal Dataset, CC BY 4.0`

**Additional open resources used:**
- **Textures & Skies:** Poly Haven (CC0 1.0)
- **Thai/Latin Font:** Kanit (SIL Open Font License 1.1)
- **Public Reference Photos (`data/it_kmitl/photos/`):** KartaView (`CC BY-SA 4.0`) — see [`data/it_kmitl/SOURCES.md`](data/it_kmitl/SOURCES.md)
- **Private References:** Copyrighted 360° tour imagery and Esri satellite captures are excluded via `.gitignore` (`private/`) and never uploaded to this repository.
