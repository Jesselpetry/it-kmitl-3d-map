# แนวทางการร่วมพัฒนา (Contributing to `it-kmitl-3d-map`)

ยินดีต้อนรับนักพัฒนา นักออกแบบ 3D นักศึกษา และศิษย์เก่าทุกคนที่อยากเข้ามาร่วมพัฒนา **แผนที่ 3 มิติ คณะเทคโนโลยีสารสนเทศ สจล. (`IT KMITL`) และโรงอาหาร (`iT FOOD CENTER`)** รวมถึงเว็บสำรวจ 3 มิติ **[it3d.chatan.in.th](https://it3d.chatan.in.th)** ครับ

โปรเจกต์นี้เปิดเป็น Open Source ภายใต้สัญญาอนุญาต **[MIT License](LICENSE)** (พร้อมข้อกำหนดเครดิตข้อมูลแผนที่ภายนอกใน [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)) และควบคุมเวอร์ชันตามมาตรฐานใน **[VERSION.md](VERSION.md)**

---

## 1. เริ่มต้นง่ายๆ ใน 3 นาที (Quick Start for Contributors)

โปรเจกต์แบ่งออกเป็น **2 สายงานหลัก** — คุณสามารถเลือกช่วยสายใดสายหนึ่งหรือทำทั้งคู่ได้เลย:

| สายงาน | โฟลเดอร์หลัก | เครื่องมือที่ต้องใช้ |
| :--- | :--- | :--- |
| **Track A: โมเดล 3D & ข้อมูลแผนที่ (Blender)** | `src/`, `data/`, `models/` | Blender 4.5.3 LTS, Python 3, Git LFS |
| **Track B: เว็บสำรวจ 3 มิติ (Next.js Web)** | `web/` | Node.js 22+, `pnpm` 11+ |

### ขั้นตอนเปิด Pull Request (PR Workflow)
1. **Fork** repository `Jesselpetry/it-kmitl-3d-map` แล้ว clone ลงเครื่อง:
   ```bash
   git clone https://github.com/<your-username>/it-kmitl-3d-map.git
   cd it-kmitl-3d-map
   # ดึงไฟล์ .blend ผ่าน Git LFS (จำเป็นเฉพาะ Track A)
   git lfs install && git lfs pull
   ```
2. **สร้าง Branch ใหม่** ตามรูปแบบที่อ่านง่าย:
   - `feat/<short-name>` — เพิ่มพื้นที่ 3D ใหม่, มุมกล้องใหม่ หรือฟีเจอร์ใหม่บนเว็บ
   - `fix/<short-name>` — แก้บั๊กการเดิน, ผิวซ้อน Z-fighting, วัสดุ หรือ UI
   - `map/<short-name>` — แก้ขนาดอาคาร, ต้นไม้, ร้านค้าโรงอาหาร หรือแสง/ท้องฟ้า
   - `docs/<short-name>` — อัปเดตเอกสารหรือข้อมูลอ้างอิง
3. **พัฒนาและรันชุดตรวจสอบอัตโนมัติ** ตามสายงานด้านล่าง
4. **บันทึกสิ่งที่เปลี่ยนแปลงใน [`CHANGELOG.md`](CHANGELOG.md)** ภายใต้หัวข้อ `## [Unreleased]` *(ไม่ต้องแก้เลขใน `VERSION` เอง — อ่านรายละเอียดที่ [VERSION.md](VERSION.md))*
5. **Commit และเปิด Pull Request** พร้อมกรอก checklist ใน PR Template และแนบภาพหน้าจอ/เรนเดอร์เปรียบเทียบ (ก่อน–หลัง)

---

## 2. Track A — การพัฒนาโมเดล 3D & ข้อมูลแผนที่ (Blender)

### เริ่มจากดูงานที่ยังค้างอยู่
- [docs/HANDOFF_AND_TODO.md](docs/HANDOFF_AND_TODO.md#ยังไม่เสร็จ) — รายการงานเก็บรายละเอียดและจุดที่ยังขาดข้อมูลภาพถ่ายจริงพร้อมพิกัด
- [docs/BUILD_PLAN.md](docs/BUILD_PLAN.md) — สถาปัตยกรรม กรอบพิกัด และกับดักที่เคยเจอแล้ว

### ขั้นตอนการแก้ไขและตรวจสอบ
1. **Code & JSON Single Source of Truth:**
   - ข้อมูลอาคารและพื้นที่รอบ: `data/it_kmitl/data/*.json`
   - ข้อมูลโรงอาหาร: `data/it_canteen/data/*.json`
   - โค้ดสร้างเรขาคณิต วัสดุ แสง และ Export เว็บ: `src/kmitl_exterior/*.py`
   - *หลีกเลี่ยงการแก้ไฟล์ `models/kmitl_exterior.blend` ด้วยมือแล้วเซฟทับ เพราะ `./map build` จะสร้างใหม่ทั้งหมดจากโค้ด*
2. **ทดสอบเรนเดอร์เร็ว (ไม่ทับไฟล์จริง):**
   ```bash
   ./map preview "--parts house,inside,site --sky day --w 1280" frontLawn canteenPlaza
   ```
3. **Build & ตรวจคุณภาพก่อนเปิด PR (บังคับผ่านทุกข้อ):**
   ```bash
   python3 -m py_compile src/*.py src/kmitl_exterior/*.py
   ./map build
   ./map check            # ต้องจบด้วย RESULT 0 problems
   ```
   - ผิวที่วางใกล้กันต้องห่างอย่างน้อย **`0.03 ม.`** เพื่อป้องกัน Z-fighting
   - ห้ามเปลี่ยนชื่อคอลเลกชันบนสุด `kmitl_exterior` หรือชื่อมุมกล้องเดิมใน `CAMERAS` (`src/kmitl_exterior/build.py`) เพื่อไม่ให้กระทบโปรเจกต์ที่เรียกใช้แมพนี้ (เพิ่มมุมใหม่ได้)
4. **อัปเดตไฟล์เว็บ (ถ้ามีการแก้หน้าตาโมเดล/มุมกล้อง):**
   ```bash
   ./map export-web       # อัปเดต web/public/models/kmitl_web.glb และ web/src/data/cameras_yup.json
   ```
5. **ข้อควรระวังเรื่อง RAM & Git LFS:**
   - เรียก Blender ผ่าน `./map` หรือ `src/kmitl_exterior/bl.sh` เสมอ (จำกัดคิวไม่เกิน 2 process พร้อมกัน)
   - **ห้าม commit `models/kmitl_exterior.blend` (~154 MB) ใน PR ย่อย** — ให้ commit เฉพาะโค้ด `src/` และข้อมูล `data/` เพื่อประหยัดพื้นที่ Git LFS (Maintainer จะ Build และ commit `.blend` ตอนตัด Release ตาม [VERSION.md](VERSION.md))

---

## 3. Track B — การพัฒนาเว็บสำรวจ 3 มิติ (`web/`)

เว็บสร้างด้วย **Next.js 16 (App Router) + TypeScript + Tailwind CSS v4 + shadcn/ui + Three.js / React Three Fiber / Drei**

### รันเครื่องทดสอบ
```bash
cd web
pnpm install
pnpm dev                 # เปิดดูที่ http://localhost:3000
```

### มาตรฐานโค้ดและ Design System
- อ่าน [`web/DESIGN_SYSTEM.md`](web/DESIGN_SYSTEM.md) ก่อนแก้ไข UI:
  - ใช้ **Semantic Tokens** ใน `web/src/app/globals.css` เท่านั้น (ไม่เขียน raw hex `#...` ในคอมโพเนนต์ UI/HUD)
  - ใช้คอมโพเนนต์มาตรฐาน `Panel`, `PanelHeader`, `PanelSection`, `PanelFooter` (`web/src/components/ui/panel.tsx`) สำหรับแผงลอยทุกจุด และหลีกเลี่ยงเงาหนักเกินจำเป็น
  - ข้อความภาษาไทยต้องไม่ใส่ `tracking-*` และใช้ `leading-normal` / `leading-relaxed` เพื่อไม่ให้สระหรือวรรณยุกต์โดนตัด
- หากแก้ไขชื่อคอลเลกชันหรือ Mesh พื้น/บันไดใน Blender ให้ตรวจสอบการจับคู่ชื่อหลัง `GLTFLoader` sanitize ใน `web/src/components/map/CampusModel.tsx` ด้วย

### ชุดตรวจสอบก่อนเปิด PR (บังคับผ่าน 0 errors)
```bash
cd web
pnpm exec tsc --noEmit
pnpm lint
pnpm build
```

---

## 4. กติกาด้านลิขสิทธิ์และข้อมูลจริง (สำคัญมาก!)

1. **ห้ามใช้ Google Maps / Street View / Google Earth เพื่อดาวน์โหลด ลอก หรือวัดสร้างโมเดล 3D**
2. **ห้าม commit ภาพถ่ายหรือเอกสารที่มีลิขสิทธิ์** (เช่น ภาพทัวร์ 360 ของคณะ, ภาพดาวเทียม Esri, แปลนลิขสิทธิ์) — เก็บไว้เฉพาะใน `data/*/private/` ซึ่งถูก `.gitignore` กันไว้แล้ว
3. **ห้ามแต่งชื่อร้านค้าในโรงอาหารหรือข้อมูลสถานที่ขึ้นเองโดยไม่มีแหล่งอ้างอิงจริง** — หากถ่ายภาพจริงจากคณะมาช่วยอัปเดต ให้ระบุแหล่งที่มาและวันที่ใน `data/it_canteen/data/shops.json` และ `data/it_canteen/SOURCES.md`
4. **คงเครดิตข้อมูลภายนอกไว้เสมอ** ตาม [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md):
   - `© OpenStreetMap contributors (ODbL 1.0)`
   - `Building heights: Google Open Buildings 2.5D Temporal Dataset (CC BY 4.0)`

---

## 5. วิธีช่วยง่ายๆ แม้ไม่ถนัดเขียนโค้ด (Campus Data Contributions)

คุณสามารถเปิด Issue ด้วยเทมเพลต **Campus Location / Photo Report** เพื่อช่วยส่งข้อมูลจริงจากหน้างานได้ทันที โดยเฉพาะข้อมูลที่ยังขาดอยู่:
- ชื่อร้านค้าและเวลาเปิดในโรงอาหาร `iT FOOD CENTER` + โซนด้านตะวันออก / ห้องชั้น 2
- ภาพมุมผนังด้านเหนือชั้น 1–2 ของตึกคณะ และข้อมูลชั้น 5–6
- รายละเอียดชั้นลอย (M) และบันไดขึ้นชั้น 2 ในโถงทางเข้า
- จุดที่พบปัญหาการเดินชนหรือตกพื้นบนเว็บ **[it3d.chatan.in.th](https://it3d.chatan.in.th)**
