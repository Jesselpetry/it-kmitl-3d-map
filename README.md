<div align="center">
  <img src="assets/branding/IT-KMITL-Logo.png" alt="IT KMITL Logo" width="420"/>
  <br/><br/>
  <a href="https://it3d.chatan.in.th"><img src="https://img.shields.io/badge/Live%203D%20Map-it3d.chatan.in.th-2255A4?style=flat-square" alt="Live 3D Map"/></a>
  <a href="VERSION.md"><img src="https://img.shields.io/badge/version-v0.2.0%20(WIP)-0F172A?style=flat-square" alt="Version v0.2.0"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-16A34A?style=flat-square" alt="MIT License"/></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-2255A4?style=flat-square" alt="PRs Welcome"/></a>
</div>

---

# IT KMITL 3D Map (`it-kmitl-3d-map`)

**โมเดล 3D คณะเทคโนโลยีสารสนเทศ สจล. และโรงอาหาร (`iT FOOD CENTER`) แบบ Code-Driven สำหรับ Blender 4.5 LTS พร้อมเว็บสำรวจ 3 มิติแบบอินเทอร์แอกทีฟ ([it3d.chatan.in.th](https://it3d.chatan.in.th))**

> **Open Source · Work in Progress (`v0.2.0`):** โปรเจกต์นี้เปิดเป็น Open Source ภายใต้ [MIT License](LICENSE) และยังอยู่ระหว่างพัฒนาต่อเนื่อง ยินดีต้อนรับ Pull Request ทั้งฝั่ง 3D Blender และเว็บ Next.js — อ่านคู่มือร่วมพัฒนาที่ [CONTRIBUTING.md](CONTRIBUTING.md) และมาตรฐานเวอร์ชันที่ [VERSION.md](VERSION.md)

คลังแมพ 3D ส่วนกลางสำหรับแชร์ใช้งานร่วมกันในโปรเจกต์ละคร AI (`ai-video-generator`), แอนิเมชัน, เกม และการนำเสนอ 3 มิติ — สร้างทั้งหมดจากข้อมูลที่วัดจริง (`data/`) และโค้ด Python (`src/`) พร้อมท้องฟ้า 4 ช่วงเวลา, โถงทางเข้าจริง, โรงอาหารทั้งภายนอกและภายใน, พื้นที่รอบอาคาร และเมืองรอบข้างรัศมี 1.7 กม.

<div align="center">
  <img src="showcase/01_Hero_Front_Lawn_Day.jpg" alt="IT KMITL 3D Model Hero View" width="880"/>
  <br/>
  <sub>หน้าอาคารคณะไอที สจล., สระน้ำพุ, ป้ายชื่อคณะ และโถงทางเข้าจริงผ่านกระจกใส (Blender 4.5.3 LTS · EEVEE Next)</sub>
</div>

---

## จุดเด่นของแมพชุดนี้

- **อาคารคณะไอที สจล.:** วัดขนาดจากภาพถ่าย พาโนรามา และภาพดาวเทียม (จุดสำคัญคลาดเคลื่อนไม่เกิน ~0.3 ม.) หน้าต่างเป็นช่องจริง ทุกห้องทุกชั้นมีไฟเปิดตอนกลางคืน
- **โถงทางเข้าจริง (Real Interior):** ชั้น 1, ชั้นลอย (M), ระเบียงชั้น 2, บันได, เคาน์เตอร์, ป้าย `IT KMITL` / `KMITL FIGHT` และเก้าอี้ มองทะลุผ่านกระจกใสได้ทั้งกลางวันและกลางคืน
- **โรงอาหารคณะ (`iT FOOD CENTER`):** ภายนอก, หลังคาโซลาร์, โถง, โต๊ะ 72 ตัว, ร้านค้า 11 ช่อง และชั้น 2 รวมอยู่ในไฟล์ `.blend` เดียวกัน
- **โลโก้คณะ IT-KMITL 3 จุด + แพ็ก Asset แยก:** ผนังหอฝั่งตะวันตก, กระจกประตูตะวันออก และป้ายโรงอาหาร พร้อม Asset Library `.blend`/`.glb`/SVG/PNG ใน [`assets/logos/it_kmitl/`](assets/logos/it_kmitl/README.md)
- **สภาพแวดล้อม & เมือง 1.7 กม.:** ถนนฉลองกรุง, ซุ้มประตู `KMITL FIGHT`, ตึกเอนฝั่งตรงข้าม, สะพานลอย, ต้นไม้ (ทั้งแบบสมจริงและแบบง่ายสำหรับ Toon/Freestyle) และเมืองรอบข้างจาก OpenStreetMap
- **ท้องฟ้า 4 ช่วงเวลาในไฟล์เดียว:** `KMITL 1 Day`, `KMITL 2 Gold`, `KMITL 3 Sunset`, `KMITL 4 Night` — แพ็ก texture และ EXR ครบในไฟล์เดียว

---

## แบบสถาปัตยกรรมที่วัดขนาดจริง & ภาพอ้างอิง (Architectural Drawings · 18 แผ่น)

โมเดลทั้งหมดสร้างจากค่าวัดจริงและจัดทำเป็นแบบสถาปัตยกรรมบอกขนาดละเอียด (ผังพื้น, รูปด้าน 4 ทิศ, รูปตัด และจังหวะหน้าต่าง) พร้อมภาพถ่ายอ้างอิงสาธารณะ (`KartaView CC BY-SA 4.0`) — **เปิดดูครบทั้ง 18 แผ่นและภาพอ้างอิงทั้งหมดได้ที่ [`docs/DRAWINGS_AND_REFERENCES.md`](docs/DRAWINGS_AND_REFERENCES.md)**

| อาคารคณะไอที สจล. — รูปด้านทิศใต้ (`data/it_kmitl/`) | อาคารคณะไอที สจล. — ผังทางเข้าและล็อบบี้ |
| :---: | :---: |
| [![IT KMITL South Elevation](data/it_kmitl/drawings/02_elevation_south.png)](data/it_kmitl/drawings/02_elevation_south.png) | [![IT KMITL Entrance Plan](data/it_kmitl/drawings/06_entrance_plan.png)](data/it_kmitl/drawings/06_entrance_plan.png) |

| โรงอาหาร `iT FOOD CENTER` — ผังชั้น 1 (72 โต๊ะ, 11 ร้าน) | โรงอาหาร `iT FOOD CENTER` — รูปตัด A–A ผ่านโถงกลาง |
| :---: | :---: |
| [![Canteen Floor 1 Plan](data/it_canteen/drawings/01_plan_floor1.png)](data/it_canteen/drawings/01_plan_floor1.png) | [![Canteen Section A-A](data/it_canteen/drawings/04_section_AA.png)](data/it_canteen/drawings/04_section_AA.png) |

- เอกสารรายสถานที่พร้อมแบบและภาพอ้างอิง: **[อาคารคณะไอที (`data/it_kmitl/README.md`)](data/it_kmitl/README.md)** · **[โรงอาหาร (`data/it_canteen/README.md`)](data/it_canteen/README.md)** · **[โลโก้คณะ 3D (`assets/logos/it_kmitl/README.md`)](assets/logos/it_kmitl/README.md)** · **[สมุดรวมแบบ 18 แผ่น (`docs/DRAWINGS_AND_REFERENCES.md`)](docs/DRAWINGS_AND_REFERENCES.md)**

---

## อัลบั้มภาพตัวอย่าง (26 มุม Full HD)

ดูภาพทั้งหมด 26 มุม (กลางวัน, แดดทอง, พระอาทิตย์ตก, กลางคืน, รอบอาคาร 4 ด้าน, มุมสูง, โถงทางเข้า และโรงอาหาร) ได้ที่ [`showcase/`](showcase/README.md) หรือเปิดดูแบบแกลเลอรีออฟไลน์ที่ [`showcase/gallery.html`](showcase/gallery.html)

[![Contact Sheet 26 Views](showcase/00_Album_Contact_Sheet.jpg)](showcase/00_Album_Contact_Sheet.jpg)

---

## โครงสร้างโฟลเดอร์

```text
it-kmitl-3d-map/
├── map                         # CLI กลางตัวเดียว (./map build | check | preview | album | logo | export-web | sync)
├── web/                        # 🌐 เว็บ Interactive 3D Map Explorer (Next.js + shadcn/ui + React Three Fiber)
├── models/
│   ├── kmitl_exterior.blend    # ⭐ ไฟล์โมเดล 3D พร้อมใช้งาน (154 MB, Git LFS, 4 ท้องฟ้า)
│   ├── cameras.json            # ตารางมุมกล้องมาตรฐาน 16 มุม (สำหรับเชื่อมเอนจินภายนอก)
│   └── archive/                # โมเดลรุ่นเก่า v1 (Git LFS) + ข้อมูลสำรอง
├── src/
│   ├── kmitl_exterior/         # โค้ด Python (Blender 4.5) สร้างอาคาร โถง โรงอาหาร สภาพแวดล้อม ท้องฟ้า + export_web.py
│   └── it_kmitl_logo.py        # สคริปต์สร้าง/โหลดโลโก้คณะ IT-KMITL 3D
├── data/
│   ├── it_kmitl/               # ข้อมูลวัดขนาดอาคารและพื้นที่รอบ (JSON, GeoJSON, แบบ 9 แผ่น, ภาพ CC BY-SA)
│   └── it_canteen/             # ข้อมูลวัดขนาดโรงอาหาร ร้านค้า และแบบ 8 แผ่น
├── assets/
│   ├── branding/               # แบนเนอร์โลโก้คณะและสถาบัน (IT-KMITL-Logo.png)
│   ├── logos/it_kmitl/         # แพ็ก Asset โลโก้ IT-KMITL (.blend, .glb, SVG, PNG 2048px)
│   ├── fonts/Kanit/            # ฟอนต์ Kanit (SIL OFL) สำหรับป้ายภาษาไทยในโมเดล
│   └── cc0/                    # (gitignored) Poly Haven CC0 textures & skies โหลดอัตโนมัติตอน build
├── showcase/                   # อัลบั้มภาพ 26 มุม (1920×1080) + Contact Sheet + gallery.html
├── docs/
│   ├── DRAWINGS_AND_REFERENCES.md  # 📐 สมุดรวมแบบสถาปัตยกรรม 18 แผ่นและภาพอ้างอิงสาธารณะ
│   ├── HANDOFF_AND_TODO.md         # ⭐ คู่มือส่งมอบและรายการงานที่ยังไม่เสร็จ
│   ├── BUILD_PLAN.md               # แผนงาน กับดักที่เจอ และบันทึกความคืบหน้า
│   └── IT_KMITL_LOGO_ASSET_GUIDE.md
├── VERSION                     # เลขเวอร์ชันปัจจุบัน (SemVer: 0.2.0)
├── VERSION.md                  # มาตรฐานการควบคุมเวอร์ชันและขั้นตอนออกรุ่น Release
├── CHANGELOG.md                # บันทึกการเปลี่ยนแปลงแต่ละรุ่น
├── LICENSE                     # MIT License
├── THIRD_PARTY_NOTICES.md      # เครดิตและสิทธิ์ข้อมูลแผนที่/ฟอนต์/เทกซ์เจอร์ภายนอก
├── CONTRIBUTING.md             # แนวทางสำหรับผู้ร่วมพัฒนา (3D Blender & Web PR Guide)
└── AGENTS.md                   # คู่มือปฏิบัติการสำหรับ AI Agent
```

---

## เริ่มต้นใช้งาน (Quickstart)

### 1. Clone พร้อมดึงไฟล์ `.blend` ผ่าน Git LFS
ไฟล์ `.blend` เก็บผ่าน **Git LFS** หลัง clone ต้องดึงไฟล์จริงก่อนเปิดใน Blender:

```bash
git clone https://github.com/Jesselpetry/it-kmitl-3d-map.git
cd it-kmitl-3d-map
git lfs install
git lfs pull
```

### 2. เปิดดูใน Blender 4.5.3 LTS
1. เปิด [`models/kmitl_exterior.blend`](models/kmitl_exterior.blend)
2. เลือกช่วงเวลาจากช่อง **Scene** มุมขวาบน: `KMITL 1 Day` / `KMITL 2 Gold` / `KMITL 3 Sunset` / `KMITL 4 Night`
3. กด **`Z` → Rendered** (ครั้งแรกรอ compile shader ราว 1 นาที)
4. เปลี่ยนมุมกล้องจากคอลเลกชัน `Cameras` หรือกด **`Shift + ~`** เพื่อเดินสำรวจด้วย `W A S D`

### 3. แก้โค้ด/ข้อมูล แล้ว Build ใหม่ใน ~10 วินาที

```bash
./map build                     # สร้าง models/kmitl_exterior.blend + models/cameras.json ใหม่ (โหลด CC0 อัตโนมัติ)
./map check                     # ตรวจคุณภาพไฟล์อัตโนมัติ (ต้องจบด้วย RESULT 0 problems)
./map preview "--sky day --w 1280" frontLawn canteenPlaza   # เรนเดอร์ทดสอบเร็วโดยไม่ทับไฟล์จริง
./map album                     # เรนเดอร์อัลบั้มภาพ 26 มุมเข้า showcase/
./map export-web                # แปลงโมเดลเป็น Web GLB (~8.3 MB, Draco + WebP) เข้า web/public/models/
```

### 4. เปิดเล่นบนเว็บ (Interactive 3D Web Explorer ใน `web/`)

- **Live Demo:** **[https://it3d.chatan.in.th](https://it3d.chatan.in.th)**

> **หมายเหตุ (Work in Progress):** เว็บสำรวจ 3 มิติและโมเดลชุดนี้เป็นเวอร์ชันทดสอบที่ยังอยู่ระหว่างพัฒนา รายละเอียดบางจุดอาจยังไม่สมบูรณ์หรืออาจแตกต่างจากสถานที่จริง

เว็บแอป **Next.js + Tailwind CSS + shadcn/ui + React Three Fiber** สำหรับเปิดสำรวจคณะไอทีแบบ Interactive บนเบราว์เซอร์ (หมุนดูแผนที่, กดบินไปยัง 16 จุดจาก Sidebar, สลับเวลา 4 ช่วง `Day / Gold / Sunset / Night`, ตั้งค่ากราฟิกได้ตั้งแต่ `Low` ถึง `Ultra 2K` พร้อมแถบวัด FPS สด และกด **"ลงไปเดินเล่น"** ด้วย `WASD` + ลากเมาส์)

```bash
./map export-web                # สร้าง web/public/models/kmitl_web.glb (ถ้ายังไม่มีหรือหลังแก้โมเดล)
cd web
pnpm install
pnpm dev                        # เปิดดูที่ http://localhost:3000
```

> **Deploy Open Source (Vercel):** ชี้ **Root Directory** ไปที่ `web` ก็สามารถ Deploy เป็นลิงก์สาธารณะเพื่อแปะไว้ที่คำอธิบายของ Repo ได้ทันที

---

## การเชื่อมต่อเข้ากับ `Chatan Video Engine` (และโปรเจกต์ละคร AI อื่นๆ)

โมเดลใน `models/kmitl_exterior.blend` ออกแบบให้มีคอลเลกชันบนสุดชื่อ `kmitl_exterior` และ World ที่มี custom property `mood` (`day`, `gold`, `sunset`, `night`) เพื่อให้เอนจินภายนอก append ไปใช้ได้ทันที

```bash
# ซิงก์โมเดล + มุมกล้องไปยัง repo Chatan Video Engine ที่อยู่โฟลเดอร์ข้างๆ
./map sync ../chatan-video-engine
```

หรือจากฝั่ง `Chatan Video Engine` (`chatan-video-engine`) สามารถรัน `./studio sync-kmitl` (หรือ `./studio build-kmitl`) ได้เช่นกัน และเปิดทั้ง 2 repo พร้อมกันได้ผ่าน `chatan_video_engine.code-workspace`

---

## งานที่ยังทำไม่เสร็จ & แผนพัฒนาต่อ

โมเดลรุ่นปัจจุบันใช้งานได้เต็มรูปแบบแล้ว แต่ยังมีงานเก็บรายละเอียดภาพและข้อมูลบางส่วนที่ยังไม่มีภาพถ่ายจริง (เช่น ชื่อร้านในโรงอาหาร, ฟ้ากลางวัน, พุ่มไม้/ต้นไม้บางจุด, เพดานโถง 0.16 ม., ผิวห่าง < 3 ซม. และตรวจ Cycles รอบสุดท้าย)

- รายการงานที่เหลือทั้งหมดพร้อมพิกัดและเลขบรรทัด: **[docs/HANDOFF_AND_TODO.md](docs/HANDOFF_AND_TODO.md#ยังไม่เสร็จ)**
- แนวทางการร่วมพัฒนา (PR, การแก้ข้อมูล, กติกาสิทธิ์ภาพ): **[CONTRIBUTING.md](CONTRIBUTING.md)**

---

## เครดิตและสิทธิ์ใช้งาน (License & Attributions)

- **โค้ดและสคริปต์ในโปรเจกต์นี้ (`src/`, `web/`, `map`):** เปิดเป็น Open Source ภายใต้ **[MIT License](LICENSE)**
- **รายละเอียดสิทธิ์ข้อมูลภายนอกและข้อจำกัดเครื่องหมายการค้า:** ดูฉบับเต็มที่ **[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)**

เมื่อนำภาพ วิดีโอ หรือเว็บที่เห็นเมืองรอบข้างไปเผยแพร่สาธารณะ **ต้องใส่เครดิตนี้:**

- `© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright`
- `Building heights: Google Open Buildings 2.5D Temporal Dataset, CC BY 4.0`

**ทรัพยากรอื่นที่ใช้ในโปรเจกต์:**
- **Textures & Skies:** Poly Haven (CC0 1.0)
- **Thai Font:** Kanit (SIL Open Font License 1.1)
- **Reference Photos (`data/it_kmitl/photos/`):** KartaView (CC BY-SA 4.0) — ดูรายละเอียดที่ [`data/it_kmitl/SOURCES.md`](data/it_kmitl/SOURCES.md)
- **Private References:** ภาพทัวร์ 360 ของคณะและภาพดาวเทียม Esri ถูกกันออกจาก git ด้วย `.gitignore` (`private/`) ห้ามอัปโหลดขึ้น repository
