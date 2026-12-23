## Summary / สรุปการเปลี่ยนแปลง
<!-- Describe what this PR changes and why / อธิบายสั้นๆ ว่า PR นี้แก้หรือเพิ่มอะไร -->

## Type of Change / ประเภทของงาน
- [ ] 3D Map geometry, materials, or lighting (`src/kmitl_exterior/`, `data/`)
- [ ] Web Explorer UI, 3D controls, or graphics (`web/`)
- [ ] Web GLB export pipeline (`export_web.py`, `./map`)
- [ ] Campus data / verified measurements (`data/*/data/*.json`)
- [ ] Documentation / versioning (`README.md`, `docs/`, `CHANGELOG.md`)

## Screenshots or Renders / ภาพตัวอย่าง (ก่อน–หลัง)
<!-- Attach preview renders or screenshots from https://it3d.chatan.in.th or localhost -->

## Verification Checklist / รายการตรวจสอบก่อนส่ง PR

### Track A — Blender 3D Map (if applicable)
- [ ] `python3 -m py_compile src/*.py src/kmitl_exterior/*.py` passed
- [ ] `./map build` and `./map check` finished with `RESULT 0 problems`
- [ ] Did **not** commit `models/kmitl_exterior.blend` in a routine PR (reserved for maintainer releases per `VERSION.md`)
- [ ] Preserved `kmitl_exterior` collection name and existing `CAMERAS` keys

### Track B — Web Explorer (if applicable)
- [ ] `cd web && pnpm exec tsc --noEmit` passed (0 errors)
- [ ] `cd web && pnpm lint` passed (0 errors)
- [ ] `cd web && pnpm build` succeeded
- [ ] Follows `web/DESIGN_SYSTEM.md` (semantic tokens, restrained shadows, Thai-safe typography)

### Open-Source & Versioning Hygiene
- [ ] Added a concise entry under `## [Unreleased]` in `CHANGELOG.md` (did not manually bump `VERSION`)
- [ ] No copyrighted/private files, no Google Maps/Street View scraping, and no fabricated canteen shop names
- [ ] Preserved required OpenStreetMap (ODbL 1.0) & Google Open Buildings 2.5D (CC BY 4.0) attributions
