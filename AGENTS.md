# AGENTS.md — IT KMITL 3D Map (`it-kmitl-3d-map`) Operating Manual

คู่มือปฏิบัติการสำหรับ AI Agent ที่เข้ามาช่วยพัฒนาและดูแลแมพ 3D คณะเทคโนโลยีสารสนเทศ สจล. และโรงอาหาร (`iT FOOD CENTER`)

## 1. เริ่มต้นทุกครั้ง (อ่านก่อนแก้โค้ด)
1. อ่านสถานะล่าสุดและงานที่เหลือที่ [docs/HANDOFF_AND_TODO.md](docs/HANDOFF_AND_TODO.md)
2. อ่านสถาปัตยกรรม กรอบพิกัด และตารางกับดักที่ [docs/BUILD_PLAN.md](docs/BUILD_PLAN.md)
3. ใช้ CLI กลาง `./map <cmd>` เสมอ (`build`, `check`, `preview`, `album`, `logo`, `sync`)

## 2. กติกาสำคัญที่ห้ามละเมิด
- **Code-Driven Single Source of Truth:** แก้ใน `src/kmitl_exterior/*.py` และ `data/*/data/*.json` แล้วสร้าง `.blend` ใหม่ด้วย `./map build` ห้ามแก้ `.blend` ด้วยมือแล้วทิ้งโค้ดให้ไม่ตรงกัน
- **ห้ามเปลี่ยนชื่อคอลเลกชันบนสุด `kmitl_exterior` และชื่อมุมกล้องเดิมใน `CAMERAS`** เพื่อให้ไฟล์และโปรเจกต์ภายนอกที่ append ไปใช้งานยังคงอ้างอิงชื่อเดิมได้ครบ
- **QA Gate ก่อนส่งงานทุกครั้ง:**
  - รัน `python3 -m py_compile src/*.py src/kmitl_exterior/*.py`
  - รัน `./map build` แล้วตามด้วย `./map check` ต้องได้ **`RESULT 0 problems`**
  - เปิดตรวจภาพที่เรนเดอร์จริงก่อนสรุปงานทุกครั้ง
- **จำกัดการใช้งาน RAM:** เครื่องนี้มี RAM 16 GB ให้รัน Blender ผ่าน `./map` หรือ `src/kmitl_exterior/bl.sh` เสมอ (สูงสุด 2 process พร้อมกัน)
- **ลิขสิทธิ์และข้อมูล:**
  - ห้ามดาวน์โหลด/วัดจาก Google Maps, Street View หรือ Google Earth
  - ห้าม commit โฟลเดอร์ `data/*/private/` หรือ `assets/cc0/`
  - ห้ามแต่งชื่อร้านในโรงอาหารโดยไม่มีแหล่งอ้างอิงจริง
  - อัปเดต [docs/HANDOFF_AND_TODO.md](docs/HANDOFF_AND_TODO.md) และ [docs/BUILD_PLAN.md](docs/BUILD_PLAN.md) ทุกครั้งที่ทำงานเสร็จ
- **Git LFS:** ไฟล์ `*.blend` อยู่ใน Git LFS — ระหว่างพัฒนาให้ commit เฉพาะโค้ด/JSON ค่อย commit `models/kmitl_exterior.blend` เมื่อผู้ใช้สั่งส่งมอบรุ่นใหม่
