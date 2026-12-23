# สมุดรวมแบบสถาปัตยกรรมและภาพอ้างอิง (`DRAWINGS_AND_REFERENCES.md`)

เอกสารนี้รวบรวม **แบบสถาปัตยกรรมที่วัดขนาดจริงทั้งหมด 18 แผ่น** (อาคารคณะไอที สจล. 9 แผ่น + โรงอาหาร `iT FOOD CENTER` 9 แผ่น), **ภาพอ้างอิงสาธารณะ (KartaView CC BY-SA 4.0)** และ **ชุดโลโก้คณะ IT-KMITL** ที่ใช้เป็นต้นทางในการสร้างโมเดล 3D และเว็บสำรวจ **[it3d.chatan.in.th](https://it3d.chatan.in.th)**

> **สารบัญด่วน:** [1. อาคารคณะไอที สจล. (9 แผ่น)](#1-อาคารคณะเทคโนโลยีสารสนเทศ-สจล-it-kmitl-building) · [2. ภาพถ่ายอ้างอิงสาธารณะ (KartaView)](#2-ภาพถ่ายอ้างอิงสาธารณะ-kartaview-cc-by-sa-40) · [3. โรงอาหาร iT FOOD CENTER (9 แผ่น)](#3-โรงอาหารคณะไอที-it-food-center) · [4. แพ็กโลโก้ IT-KMITL 3D](#4-แพ็กโลโก้คณะ-it-kmitl-3d-asset-pack) · [5. ลิขสิทธิ์และเครดิต](#5-ลิขสิทธิ์และข้อความเครดิต)

---

## 1. อาคารคณะเทคโนโลยีสารสนเทศ สจล. (`IT KMITL Building`)

- **ข้อมูลต้นทาง:** [`data/it_kmitl/data/building.json`](../data/it_kmitl/data/building.json) · รายละเอียดฉบับเต็ม: [`data/it_kmitl/README.md`](../data/it_kmitl/README.md)
- **ความแม่นยำ:** จุดสำคัญคลาดเคลื่อนไม่เกิน ~0.3 ม. บนกริดเสา `8.00 × 10.00 ม.` ความสูงชั้นละ `4.02 ม.` (ยาวรวม `101.92 ม.`, หอแกนกลางสูง `38.84 ม.`)

### ภาพรวมบล็อกเอาต์จากค่าวัดจริง (`09_overview.jpg`)

![IT KMITL Blockout Overview](../data/it_kmitl/drawings/09_overview.jpg)

### รูปด้านทั้ง 4 ทิศ (Elevations)

#### รูปด้านทิศใต้ — หน้าอาคารหลัก (`02_elevation_south.png`)
![South Elevation](../data/it_kmitl/drawings/02_elevation_south.png)

#### รูปด้านทิศเหนือ — ด้านหลังอาคาร หอประชุม และโรงจอดมอเตอร์ไซค์ (`03_elevation_north.png`)
![North Elevation](../data/it_kmitl/drawings/03_elevation_north.png)

| รูปด้านทิศตะวันออก (`04_elevation_east.png`) | รูปด้านทิศตะวันตก — หอโลโก้ iT และซุ้มประตู (`05_elevation_west.png`) |
| :---: | :---: |
| [![East Elevation](../data/it_kmitl/drawings/04_elevation_east.png)](../data/it_kmitl/drawings/04_elevation_east.png) | [![West Elevation](../data/it_kmitl/drawings/05_elevation_west.png)](../data/it_kmitl/drawings/05_elevation_west.png) |

### ผังพื้น ทางเข้า โมดูลหน้าต่าง และกริดโครงสร้าง (Plans & Details)

#### ผังทางเข้าหลัก ล็อบบี้วงรี บันได และสระน้ำพุ (`06_entrance_plan.png`)
![Entrance and Lobby Plan](../data/it_kmitl/drawings/06_entrance_plan.png)

| ผังหลังคาและแผงโซลาร์ (`01_roof_plan.png`) | ผังชั้นจอดรถและกริดเสา 8×10 ม. (`08_parking_level_grid.png`) |
| :---: | :---: |
| [![Roof Plan](../data/it_kmitl/drawings/01_roof_plan.png)](../data/it_kmitl/drawings/01_roof_plan.png) | [![Parking Level Grid](../data/it_kmitl/drawings/08_parking_level_grid.png)](../data/it_kmitl/drawings/08_parking_level_grid.png) |

#### จังหวะโมดูลหน้าต่างและผนัง (`07_facade_modules.png`)
![Facade Modules](../data/it_kmitl/drawings/07_facade_modules.png)

---

## 2. ภาพถ่ายอ้างอิงสาธารณะ (KartaView · CC BY-SA 4.0)

ภาพชุดนี้เป็นภาพถ่ายสาธารณะจาก **KartaView (`CC BY-SA 4.0`)** ที่ผ่านการแก้ความบิดของเลนส์ (`photos/matched/`) และดัดให้ตั้งตรงตามระนาบผนัง (`photos/elevations/`) เพื่อใช้วัดสัดส่วนผนังและหน้าต่างจริง (ส่วนภาพลิขสิทธิ์จากทัวร์ 360 และดาวเทียม Esri ถูกกันไว้เฉพาะภายใน `private/` ไม่ขึ้น git ตาม [`data/it_kmitl/SOURCES.md`](../data/it_kmitl/SOURCES.md))

| กล้อง / ทิศ | ภาพแก้ความบิดเลนส์ (`photos/matched/`) | ภาพดัดตรงระนาบผนัง (`photos/elevations/`) | วันที่ถ่าย & แหล่งที่มา |
| :--- | :---: | :---: | :--- |
| **`CAM_SE`** · ด้านตะวันออก | [![CAM_SE matched](../data/it_kmitl/photos/matched/kartaview_2464553289_undistorted.jpg)](../data/it_kmitl/photos/matched/kartaview_2464553289_undistorted.jpg) | [![East rectified](../data/it_kmitl/photos/elevations/east_kartaview_2464553289.jpg)](../data/it_kmitl/photos/elevations/east_kartaview_2464553289.jpg) | `2024-10-16` · [KartaView #2464553289](https://api.kartaview.org/2.0/photo/2464553289) |
| **`CAM_S1`** · ด้านใต้ (แนวต้นไม้) | [![CAM_S1 matched](../data/it_kmitl/photos/matched/kartaview_2480886105_undistorted.jpg)](../data/it_kmitl/photos/matched/kartaview_2480886105_undistorted.jpg) | [![South 1 rectified](../data/it_kmitl/photos/elevations/south_kartaview_2480886105.jpg)](../data/it_kmitl/photos/elevations/south_kartaview_2480886105.jpg) | `2024-10-21` · [KartaView #2480886105](https://api.kartaview.org/2.0/photo/2480886105) |
| **`CAM_S2`** · ด้านใต้ (อ่าวกระจก & ชั้น 6) | [![CAM_S2 matched](../data/it_kmitl/photos/matched/kartaview_2464553401_undistorted.jpg)](../data/it_kmitl/photos/matched/kartaview_2464553401_undistorted.jpg) | [![South 2 rectified](../data/it_kmitl/photos/elevations/south_kartaview_2464553401.jpg)](../data/it_kmitl/photos/elevations/south_kartaview_2464553401.jpg) | `2024-10-16` · [KartaView #2464553401](https://api.kartaview.org/2.0/photo/2464553401) |
| **`CAM_N1`** · ด้านเหนือ (หอแกนกลาง) | [![CAM_N1 matched](../data/it_kmitl/photos/matched/kartaview_2573329417_undistorted.jpg)](../data/it_kmitl/photos/matched/kartaview_2573329417_undistorted.jpg) | [![North 1 rectified](../data/it_kmitl/photos/elevations/north_kartaview_2573329417.jpg)](../data/it_kmitl/photos/elevations/north_kartaview_2573329417.jpg) | `2025-06-02` · [KartaView #2573329417](https://api.kartaview.org/2.0/photo/2573329417) |
| **`CAM_N2`** · ด้านเหนือ (ครึ่งตะวันออก) | [![CAM_N2 matched](../data/it_kmitl/photos/matched/kartaview_2627171228_undistorted.jpg)](../data/it_kmitl/photos/matched/kartaview_2627171228_undistorted.jpg) | [![North 2 rectified](../data/it_kmitl/photos/elevations/north_kartaview_2627171228.jpg)](../data/it_kmitl/photos/elevations/north_kartaview_2627171228.jpg) | `2025-11-11` · [KartaView #2627171228](https://api.kartaview.org/2.0/photo/2627171228) |

---

## 3. โรงอาหารคณะไอที (`iT FOOD CENTER`)

- **ข้อมูลต้นทาง:** [`data/it_canteen/data/canteen.json`](../data/it_canteen/data/canteen.json) และ [`data/it_canteen/data/shops.json`](../data/it_canteen/data/shops.json) · รายละเอียดฉบับเต็ม: [`data/it_canteen/README.md`](../data/it_canteen/README.md)
- **ความแม่นยำและสัญลักษณ์เส้นในแบบ:** กริดเสา `5.00 × 5.00 ม.` (7×7 แนว) · โถงกลาง `20 × 20 ม.` โล่งถึงหลังคา · โต๊ะ 72 ตัว · ร้านค้า 11 ช่อง
  - **เส้นทึบสีดำ (`measured`):** วัดได้จากกล้องที่แก้พิกัดแล้ว (คลาดเคลื่อนภายในโถง `0.02–0.08 ม.`)
  - **เส้นประสีส้ม (`estimated`):** ประมาณจากภาพถ่าย (`±0.3 ม.`)
  - **เส้นจุดสีม่วง (`guess`):** ส่วนที่ยังไม่มีภาพถ่ายจริง (ด้านตะวันออก, ครัวหลังร้าน, ห้องชั้น 2)

### ภาพเรนเดอร์รวม 6 มุมของโรงอาหาร (`09_overview.jpg`)

![iT FOOD CENTER 6-View Overview](../data/it_canteen/drawings/09_overview.jpg)

### ผังพื้นและรูปตัด (Floor Plans & Section)

#### ผังชั้น 1 — โถงกลาง โต๊ะ 72 ตัว และแนวร้านค้า N1–N7 / E1–E4 (`01_plan_floor1.png`)
![Canteen Floor 1 Plan](../data/it_canteen/drawings/01_plan_floor1.png)

#### รูปตัด A–A ผ่านโถงกลางและช่องแสงหลังคา (`04_section_AA.png`)
![Canteen Section A-A](../data/it_canteen/drawings/04_section_AA.png)

| ผังชั้น 2 — ระเบียงและลานเปิด (`02_plan_floor2.png`) | ผังหลังคาและแผงโซลาร์ (`03_plan_roof.png`) |
| :---: | :---: |
| [![Canteen Floor 2 Plan](../data/it_canteen/drawings/02_plan_floor2.png)](../data/it_canteen/drawings/02_plan_floor2.png) | [![Canteen Roof Plan](../data/it_canteen/drawings/03_plan_roof.png)](../data/it_canteen/drawings/03_plan_roof.png) |

### รูปด้านทั้ง 4 ทิศของโรงอาหาร (Canteen Elevations)

| รูปด้านตะวันตก — ทางเข้าหลักและป้าย (`05_elevation_west.png`) | รูปด้านใต้ — บันไดใต้และหอบันได (`06_elevation_south.png`) |
| :---: | :---: |
| [![Canteen West Elevation](../data/it_canteen/drawings/05_elevation_west.png)](../data/it_canteen/drawings/05_elevation_west.png) | [![Canteen South Elevation](../data/it_canteen/drawings/06_elevation_south.png)](../data/it_canteen/drawings/06_elevation_south.png) |

| รูปด้านเหนือ (`07_elevation_north.png`) | รูปด้านตะวันออก (`08_elevation_east.png`) |
| :---: | :---: |
| [![Canteen North Elevation](../data/it_canteen/drawings/07_elevation_north.png)](../data/it_canteen/drawings/07_elevation_north.png) | [![Canteen East Elevation](../data/it_canteen/drawings/08_elevation_east.png)](../data/it_canteen/drawings/08_elevation_east.png) |

---

## 4. แพ็กโลโก้คณะ IT-KMITL 3D Asset Pack

- **ไฟล์พร้อมใช้:** `.blend`, `.glb`, `.svg` และ PNG 2048px ใน [`assets/logos/it_kmitl/`](../assets/logos/it_kmitl/README.md) · คู่มือ: [`docs/IT_KMITL_LOGO_ASSET_GUIDE.md`](IT_KMITL_LOGO_ASSET_GUIDE.md)

![IT-KMITL Logo 3D Preview Sheet](../assets/logos/it_kmitl/preview/it_kmitl_logo_preview_sheet.png)

---

## 5. ลิขสิทธิ์และข้อความเครดิต

- **แบบสถาปัตยกรรม (`drawings/01`–`08`) และสคริปต์สร้างโมเดล:** เผยแพร่ภายใต้ **[MIT License](../LICENSE)**
- **ภาพอ้างอิงใน `data/it_kmitl/photos/`:** `Photos © KartaView contributors, CC BY-SA 4.0. Lens distortion removed, some straightened to the wall plane.`
- **แผนที่และอาคารรอบคณะ (`09_overview.jpg` และโมเดลรวม):**
  - `© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright`
  - `Building heights: Google Open Buildings 2.5D Temporal Dataset, CC BY 4.0`
- อ่านรายละเอียดสิทธิ์การใช้งานฉบับเต็มได้ที่ [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md), [`data/it_kmitl/SOURCES.md`](../data/it_kmitl/SOURCES.md) และ [`data/it_canteen/SOURCES.md`](../data/it_canteen/SOURCES.md)
