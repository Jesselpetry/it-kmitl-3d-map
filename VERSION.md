# Version Control & Release Guide (`VERSION.md`)

เอกสารนี้กำหนดมาตรฐานการควบคุมเวอร์ชัน (**Version Control**) สำหรับโปรเจกต์ Open Source **`it-kmitl-3d-map`** เพื่อให้ผู้ร่วมพัฒนา (Contributors) ทั้งฝั่ง **3D Map (Blender)** และฝั่ง **Interactive Web Explorer (`web/`)** สามารถปรับปรุง เปิด Pull Request และออกรุ่นใหม่ร่วมกันได้อย่างเป็นระบบ

---

## 1. เวอร์ชันปัจจุบัน (Current Release Matrix)

> **สถานะปัจจุบัน:** `v0.2.0` — **Public Beta (Work in Progress)** · Live Web: **[https://it3d.chatan.in.th](https://it3d.chatan.in.th)**

| Component | Path | Version | Schema / Format | หมายเหตุ |
| :--- | :--- | :---: | :--- | :--- |
| **Repository Release** | [`VERSION`](VERSION) | **`0.2.0`** | SemVer (`MAJOR.MINOR.PATCH`) | Tag ล่าสุด `v0.2.0` |
| **3D Map Source & Blender** | `src/kmitl_exterior/`, `models/kmitl_exterior.blend` | **`0.2.0`** | Blender `4.5.3 LTS` · Z-up (m) | คอลเลกชันหลัก `kmitl_exterior`, 4 ท้องฟ้า, 16 กล้อง |
| **Web GLB (Standard 1K)** | `web/public/models/kmitl_web.glb` | **`0.2.0`** | glTF 2.0 · Y-up · Draco + WebP | `8.3 MB` (1024px diff / 512px normal) |
| **Web GLB (Ultra 2K)** | `web/public/models/kmitl_web_ultra.glb` | **`0.2.0`** | glTF 2.0 · Y-up · Draco + WebP | `29 MB` (2048px diff / 2048px normal) |
| **Web Explorer App** | `web/` ([`web/package.json`](web/package.json)) | **`0.2.0`** | Next.js 16 + R3F + shadcn/ui | Orbit + Walk + Graphics Settings + SEO/OG |
| **Camera Presets Table** | `models/cameras.json` / `web/src/data/cameras_yup.json` | **`1`** | 16 preset views | ห้ามลบหรือเปลี่ยนชื่อ key เดิมโดยไม่ bump MAJOR |

---

## 2. กติกา Semantic Versioning (`MAJOR.MINOR.PATCH`)

โปรเจกต์นี้ใช้ **[Semantic Versioning 2.0.0](https://semver.org/)** โดยยึดเลขรุ่นเดียวกันทั้ง Repo (`VERSION` และ `web/package.json`) เพื่อให้จับคู่รุ่นของแมพ 3D กับหน้าเว็บได้ตรงกันเสมอ:

### `PATCH` (`0.2.x`) — แก้ไขบั๊กและเก็บรายละเอียด
เพิ่มเลข `PATCH` เมื่อเป็นการปรับปรุงที่ **ไม่เปลี่ยนโครงสร้างหลักและไม่แตก compatibility**:
- แก้ผิวซ้อน (Z-fighting), แก้สี/วัสดุ, ปรับขนาดต้นไม้หรือพุ่มไม้, ปรับแสง/หมอก
- อัปเดตข้อมูลร้านค้าในโรงอาหาร (`data/it_canteen/data/shops.json`) จากภาพถ่ายจริง
- แก้บั๊กการเดิน (`WalkController`), การชนบันได/พื้น, UI spacing, accessibility หรือ SEO metadata
- อัปเดตเอกสาร (`README.md`, `docs/`, `CONTRIBUTING.md`)

### `MINOR` (`0.x.0`) — เพิ่มพื้นที่ โซน หรือฟีเจอร์ใหม่
เพิ่มเลข `MINOR` เมื่อมีการเพิ่มความสามารถหรือพื้นที่ 3D ใหม่โดย **ของเดิมยังใช้งานได้ครบ**:
- เพิ่มรายละเอียดภายในอาคารใหม่ (เช่น ห้องเรียนชั้น 2–6, ห้องประชุม, ชั้น 2 โรงอาหาร, โซนรอบคณะเพิ่มเติม)
- เพิ่มมุมกล้อง / จุด POI ใหม่ใน `CAMERAS` และ `web/src/data/locations.ts`
- เพิ่มฟีเจอร์ใหม่บนเว็บ (เช่น มินิแมพ 2D, ตัวเลือกดูทีละชั้น, โหมดนำเที่ยวอัตโนมัติ, แชร์พิกัดเดิน)
- อัปเกรด Pipeline `export_web.py` (เช่น เพิ่ม LOD หรือปรับปรุงคุณภาพวัสดุ)

### `MAJOR` (`x.0.0`) — เปลี่ยนแปลงโครงสร้างหลัก หรือรุ่นสมบูรณ์ `v1.0.0`
เพิ่มเลข `MAJOR` เฉพาะเมื่อ:
- เปลี่ยนชื่อคอลเลกชันหลัก `kmitl_exterior`, เปลี่ยนจุดกำเนิดพิกัด (`building.json` frame), หรือลบ/เปลี่ยนชื่อมุมกล้องเดิมใน `CAMERAS` (กระทบเอนจินภายนอก เช่น `ai-video-generator`)
- เปลี่ยนสคีมาของ `cameras.json` / `building.json` / `canteen.json` แบบไม่รองรับรุ่นเก่า
- ถึงหมุดหมาย **`v1.0.0`** เมื่อรายการงานหลักใน [`docs/HANDOFF_AND_TODO.md`](docs/HANDOFF_AND_TODO.md) (ภายนอกอาคาร + โถง + โรงอาหาร + เว็บ 3D) ครบถ้วนและตรวจสอบจริงแล้ว

---

## 3. แนวทางการอัปเดตเวอร์ชันสำหรับ Contributors (ใน Pull Request)

เพื่อลดความขัดแย้ง (merge conflict) ระหว่างหลาย PR พร้อมกัน ให้ปฏิบัติตามนี้:

1. **ใน PR ทั่วไป (Feature / Fix / Map Detail):**
   - **ไม่ต้องแก้ไขไฟล์ `VERSION` หรือ `web/package.json` เอง** (ปล่อยให้ Maintainer เป็นคนปรับตอนตัด Release)
   - **ให้เพิ่มสรุปการเปลี่ยนแปลง 1–3 บรรทัดไว้ใต้หัวข้อ `## [Unreleased]` ใน [`CHANGELOG.md`](CHANGELOG.md)** (เลือกหมวด `Added` / `Changed` / `Fixed` / `Map Data`)
2. **นโยบายไฟล์ไบนารี (`.blend` และ `.glb`) ใน PR:**
   - **`models/kmitl_exterior.blend` (Git LFS ~154 MB):** **ห้าม commit ใน PR ย่อย** ให้ส่งเฉพาะโค้ด `src/` และข้อมูล `data/` เพื่อให้ Maintainer รัน `./map build` ตอนออกรุ่น Release (ประหยัดโควตา Git LFS)
   - **`web/public/models/kmitl_web.glb` (8.3 MB):** หาก PR มีการแก้หน้าตาโมเดล/วัสดุที่ต้องการให้เห็นบนเว็บทันที ให้รัน `./map export-web` แล้วระบุขนาดไฟล์ก่อน-หลังไว้ในคำอธิบาย PR (ส่วน `kmitl_web_ultra.glb` อัปเดตเฉพาะตอนออกรุ่น Release หรือเมื่อแก้ Texture)
   - **`web/src/data/cameras_yup.json`:** ให้สร้างอัตโนมัติจาก `./map export-web` เสมอ ห้ามแก้ตัวเลขพิกัดด้วยมือแยกจาก `src/kmitl_exterior/build.py`

---

## 4. ขั้นตอนการออกรุ่นใหม่สำหรับ Maintainers (Release Checklist)

เมื่อรวบรวม PR ครบพร้อมตัดรุ่นใหม่ (เช่น `v0.2.1` หรือ `v0.3.0`):

1. **ตรวจสอบฝั่ง Python & Blender 3D Map:**
   ```bash
   python3 -m py_compile src/*.py src/kmitl_exterior/*.py
   ./map build
   ./map check            # ต้องจบด้วย RESULT 0 problems
   ./map export-web       # อัปเดต web/public/models/kmitl_web.glb + cameras_yup.json
   bash src/kmitl_exterior/bl.sh -b models/kmitl_exterior.blend --python-exit-code 1 \
     -P src/kmitl_exterior/export_web.py -- \
     --out web/public/models/kmitl_web_ultra.glb \
     --cameras-out web/src/data/cameras_yup.json \
     --max-diff 2048 --max-nor 2048 --draco-level 6 --image-quality 92
   ```
2. **ตรวจสอบฝั่ง Web Explorer (`web/`):**
   ```bash
   cd web
   pnpm exec tsc --noEmit
   pnpm lint
   pnpm build
   ```
3. **ปรับเลขเวอร์ชันให้ตรงกันทุกจุด:**
   - อัปเดตเลขใน [`VERSION`](VERSION)
   - อัปเดต `"version"` ใน [`web/package.json`](web/package.json)
   - อัปเดตตาราง Current Release Matrix ใน [`VERSION.md`](VERSION.md)
   - ย้ายรายการจาก `[Unreleased]` ใน [`CHANGELOG.md`](CHANGELOG.md) ไปเป็นหัวข้อ `[X.Y.Z] - YYYY-MM-DD`
   - อัปเดต [`docs/HANDOFF_AND_TODO.md`](docs/HANDOFF_AND_TODO.md)
4. **Commit, Tag และ Publish Release:**
   ```bash
   git add -A
   git commit -m "Release vX.Y.Z"
   git tag -a vX.Y.Z -m "IT KMITL 3D Map vX.Y.Z"
   git push origin main --follow-tags
   gh release create vX.Y.Z --title "vX.Y.Z" --notes-from-tag
   ```
5. **Deploy เว็บขึ้น Production (`https://it3d.chatan.in.th`):**
   ```bash
   cd web && vercel deploy --prod --yes
   ```

---

## 5. แผนพัฒนาสู่ `v1.0.0` (Public Roadmap)

- **`v0.1.0`** ✅ โมเดล 3D คณะไอที + โถงชั้น 1 + โรงอาหาร + 4 ท้องฟ้า + โลโก้ + อัลบั้ม 26 มุม (Blender 4.5 LTS)
- **`v0.2.0`** ✅ *(รุ่นปัจจุบัน)* เว็บ Interactive 3D Explorer (`https://it3d.chatan.in.th`), โหมดเดินเล่นขึ้นบันไดได้, ตั้งค่ากราฟิก Low–Ultra 2K + FPS Monitor, Design System ธีมขาว, OG/SEO และเปิด Open Source (MIT)
- **`v0.3.0`** 🔜 เก็บรายละเอียดจากภาพถ่ายจริง (ชื่อร้านโรงอาหารที่ยืนยันแล้ว, ฟ้ากลางวัน, ต้นไม้/พุ่มไม้บางจุด, เพดานโถง, มินิแมพ 2D บนเว็บ)
- **`v1.0.0`** 🎯 โมเดลภายนอก + โถง + โรงอาหารครบถ้วนสมบูรณ์ผ่าน Cycles QA และเว็บสำรวจเสถียรเต็มรูปแบบทั้ง Desktop และ Mobile
