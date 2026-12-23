# โมเดล Blender รุ่นเก่า

| ไฟล์ | คืออะไร | แทนที่ด้วย |
|---|---|---|
| `kmitl_exterior_v1.blend` | อาคารคณะไอทีและรอบ ๆ รุ่นแรก แปลงจาก WebGL (v1) ขนาด 29,482,371 bytes, SHA-1 `763be61b56a948598b1cf2efb620f32171de8f73` | [models/kmitl_exterior.blend](../kmitl_exterior.blend) วันที่ 23 ธันวาคม 2026 |
| `v1_cameras_before.json` | มุมกล้องทั้งหมดก่อนเปลี่ยนโมเดล | ส่วน `kmitl_exterior` ใน [cameras.json](../cameras.json) |

ไฟล์ `.blend` เก็บใน git ผ่าน Git LFS ถ้าอยากกลับไปใช้ตัวเก่า ให้คัดลอก `kmitl_exterior_v1.blend` ไปทับ `models/kmitl_exterior.blend` แล้วคัดลอกส่วน `kmitl_exterior` จาก `v1_cameras_before.json` กลับไปด้วย ถ้าจะกลับมาใช้ตัวใหม่ ให้รัน `./map build`
