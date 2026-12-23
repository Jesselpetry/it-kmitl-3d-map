# IT KMITL: ข้อมูลอาคารสำหรับทำโมเดล 3D ให้เหมือนจริง

ขนาด ภาพอ้างอิง และบล็อกเอาต์ของอาคารคณะเทคโนโลยีสารสนเทศ สจล. จุดสำคัญคลาดเคลื่อนไม่เกินราว 0.3 ม.

โมเดลจริง `models/kmitl_exterior.blend` สร้างจากข้อมูลชุดนี้ด้วย `./map build` และใช้แทนโมเดลเก่าตั้งแต่ 23 ธันวาคม 2026 โมเดลเก่าอยู่ที่ `models/archive/kmitl_exterior_v1.blend` วิธีใช้โมเดลและงานที่เหลือดูใน[คู่มือส่งมอบ](../../docs/HANDOFF_AND_TODO.md)

![ภาพรวมบล็อกเอาต์จากค่าวัด](drawings/09_overview.jpg)

## แบบสถาปัตยกรรมที่วัดขนาดจริง (8 แผ่น)

> ดูแบบรวมทุกสถานที่และภาพอ้างอิงทั้งหมดได้ในหน้าเดียวที่ [docs/DRAWINGS_AND_REFERENCES.md](../../docs/DRAWINGS_AND_REFERENCES.md)

### รูปด้านทั้ง 4 ทิศ (Elevations)

![รูปด้านใต้ (South Elevation)](drawings/02_elevation_south.png)
![รูปด้านเหนือ (North Elevation)](drawings/03_elevation_north.png)

| รูปด้านตะวันออก (`04_elevation_east.png`) | รูปด้านตะวันตก (`05_elevation_west.png`) |
| :---: | :---: |
| [![East Elevation](drawings/04_elevation_east.png)](drawings/04_elevation_east.png) | [![West Elevation](drawings/05_elevation_west.png)](drawings/05_elevation_west.png) |

### ผังพื้น ทางเข้า และโมดูลหน้าต่าง (Plans & Details)

![ผังทางเข้าหลัก ล็อบบี้ และสระน้ำพุ](drawings/06_entrance_plan.png)

| ผังหลังคา (`01_roof_plan.png`) | ผังชั้นจอดรถและกริดเสา (`08_parking_level_grid.png`) |
| :---: | :---: |
| [![Roof Plan](drawings/01_roof_plan.png)](drawings/01_roof_plan.png) | [![Parking Level Grid](drawings/08_parking_level_grid.png)](drawings/08_parking_level_grid.png) |

![จังหวะโมดูลหน้าต่างและผนัง](drawings/07_facade_modules.png)

## ภาพถ่ายอ้างอิงสาธารณะ (KartaView · CC BY-SA 4.0)

> `Photos © KartaView contributors, CC BY-SA 4.0. Lens distortion removed, some straightened to the wall plane.`

| ทิศ / กล้อง | ภาพแก้เลนส์ (`photos/matched/`) | ภาพดัดตรงระนาบผนัง (`photos/elevations/`) |
| :--- | :---: | :---: |
| **ตะวันออก (`CAM_SE`)** | [![CAM_SE](photos/matched/kartaview_2464553289_undistorted.jpg)](photos/matched/kartaview_2464553289_undistorted.jpg) | [![East](photos/elevations/east_kartaview_2464553289.jpg)](photos/elevations/east_kartaview_2464553289.jpg) |
| **ใต้ 1 (`CAM_S1`)** | [![CAM_S1](photos/matched/kartaview_2480886105_undistorted.jpg)](photos/matched/kartaview_2480886105_undistorted.jpg) | [![South 1](photos/elevations/south_kartaview_2480886105.jpg)](photos/elevations/south_kartaview_2480886105.jpg) |
| **ใต้ 2 (`CAM_S2`)** | [![CAM_S2](photos/matched/kartaview_2464553401_undistorted.jpg)](photos/matched/kartaview_2464553401_undistorted.jpg) | [![South 2](photos/elevations/south_kartaview_2464553401.jpg)](photos/elevations/south_kartaview_2464553401.jpg) |
| **เหนือ 1 (`CAM_N1`)** | [![CAM_N1](photos/matched/kartaview_2573329417_undistorted.jpg)](photos/matched/kartaview_2573329417_undistorted.jpg) | [![North 1](photos/elevations/north_kartaview_2573329417.jpg)](photos/elevations/north_kartaview_2573329417.jpg) |
| **เหนือ 2 (`CAM_N2`)** | [![CAM_N2](photos/matched/kartaview_2627171228_undistorted.jpg)](photos/matched/kartaview_2627171228_undistorted.jpg) | [![North 2](photos/elevations/north_kartaview_2627171228.jpg)](photos/elevations/north_kartaview_2627171228.jpg) |

## เปิดดูก่อน

1. [ภาพจริง เทียบโมเดลเก่า เทียบค่าวัด](private/compare_photo_current_measured.jpg) 6 มุม จากกล้องเดียวกัน ช่องที่เขียนว่า "โมเดลปัจจุบัน" ในภาพคือโมเดลเก่า
2. [drawings/](drawings/) แบบบอกขนาด 8 แผ่น: [ผังหลังคา](drawings/01_roof_plan.png), รูปด้าน[ใต้](drawings/02_elevation_south.png) [เหนือ](drawings/03_elevation_north.png) [ตะวันออก](drawings/04_elevation_east.png) [ตะวันตก](drawings/05_elevation_west.png), [ทางเข้า](drawings/06_entrance_plan.png), [จังหวะหน้าต่าง](drawings/07_facade_modules.png), [ชั้นจอดรถ](drawings/08_parking_level_grid.png)
3. `blender/it_kmitl_reference.blend` บล็อกเอาต์ พร้อมกล้อง 22 มุมที่ตรงกับภาพจริง

ภาพใน `private/` กับบล็อกเอาต์ `blender/it_kmitl_reference.blend` มีเฉพาะในเครื่องที่ทำงานนี้ ไม่ขึ้น git ส่วนโมเดลจริงขึ้น git ผ่าน Git LFS

## โมเดลเก่าต่างจากของจริงตรงไหน

ตารางนี้ทำไว้ก่อนมีโมเดลใหม่ "โมเดลเก่า" คือ `kmitl_exterior_v1.blend` ส่วนค่า "ของจริง" มาจาก [building.json](data/building.json) ที่โมเดลใหม่ใช้อยู่

หน่วยเมตร ความสูงนับจากถนนข้างอาคาร เรียงจากจุดที่เห็นชัดที่สุด

| จุด | โมเดลเก่า | ของจริง |
|---|---|---|
| อาคารเหนือ | สองก้อน สูง 27.0 กับหอฝั่งตะวันออก 36.5 | แถบเดียวยาว 97.90 ลึก 14.61 ขอบหลังคา 30.89 ไม่มีหอแยก |
| แถบหน้าต่าง | กระจกสูง 2.73 | กระจกสูง 1.38 เรียบเสมอผนัง มีแผ่นพื้นบาง 0.30 ยื่นออก 0.47 ทุกชั้น |
| ผนังฝั่งลานทางเข้า | หน้าต่างเต็มผนัง | ผนังเรียบเกือบทั้งผืน ช่องหน้าต่างลึก 0.35 กว้าง 11.25 หนึ่งแนว กับแนวแคบ 1.44 อีกหนึ่งแนว ผนังสูงเลยหลังคาถึง 33.38 |
| ล็อบบี้ | วงกลมรัศมี 8.2 | วงรี ครึ่งแกน 16.37 และ 11.42 เส้นตั้งทุก 1.50 ขอบบนแถบโลหะ 14.45 |
| เสากลม | เรียงตลอดด้านใต้ ห่าง 7.1 สูงถึง 8.2 | 3 ต้นหน้าล็อบบี้ ห่าง 8.00 เส้นผ่านศูนย์กลาง 1.15 สูงถึง 11.47 |
| อาคารใต้ | ลึก 30.4 สูงเท่ากันหมด 22.5 | ลึก 26.70 ฝั่งตะวันตกสูง 25.79 แล้วลดหนึ่งชั้นเหลือ 21.88 ที่ x 10.95 |
| ชั้น 6 | กล่องยาวราว 20 | ยาว 60 กระจกโค้งด้านใต้ หลังคา 30.63 |
| หอแกนกลาง | กล่องเตี้ยสูง 29.1 กับกล่องสูง 40.2 บนหอฝั่งตะวันออกที่ไม่มีจริง | อยู่ที่ x 7.30 ถึง 18.48 สูง 38.84 มีตราสถาบันด้านเหนือ |
| ลานหน้าทางเข้า | สูง 1.2 | สูง 2.90 บันไดล่าง 11 ขั้นหักมุมรอบชานพัก แล้วขึ้นอีก 6 ขั้น |
| ทางเข้าใต้ ป้าย สระ | วางผิดที่ | ดู[ผังทางเข้า](drawings/06_entrance_plan.png) บันไดใต้ 9 ขั้นแล้ว 6 ขั้น กว้าง 3.52 |
| ด้านใต้ | ชั้นล่างเปิดโล่งตลอดแนว ไม่มีอ่าวกระจก | อ่าวกระจก x -22.9 ถึง -5.7 สูงถึง 25.9 ใต้ลงมาเป็นผนัง มีหน้าต่างชั้น M และช่องจอดรถ 4 ช่องช่วง x -38.2 ถึง -6.7 |
| ด้านเหนือ | หน้าต่างเป็นช่อง ไม่มีอาคารต่อ | แถบหน้าต่างยาว กล่องห้องน้ำ ตัวอักษรชื่อสถาบัน หอประชุม 24.20 x 19.10 โรงจอดมอเตอร์ไซค์ โครงคอนกรีตเปิดมุมบน |
| ด้านตะวันตก | หน้าต่างเป็นช่อง ซุ้มประตูหลังคาแบนอยู่ผิดที่ | หอบันได ผนังโลโก้ iT สูง 34.25 ผนังยื่นมีช่องแนวนอน ซุ้มประตู KMITL FIGHT |
| มุมตะวันออกเฉียงเหนือ | ผนังตะวันออกทึบ | ผนังกระจกหักมุม z 3.22 ถึง 11.86 เหนือขึ้นไปเป็นแถบหน้าต่าง |

ของในชั้นจอดรถ ต้นไม้ และของประกอบฉากในโมเดลใหม่ทำขึ้นใหม่ทั้งหมด ไม่ได้ใช้ของจากโมเดลเก่า

## กติกาของอาคาร

ทั้งอาคารวางบนกริดเสา 8.00 x 10.00 ถ้าไม่แน่ใจตำแหน่งไหน ให้เกาะกริดนี้ก่อน

- แนวเสา x: 49.8, 41.8, 33.8, 25.8 ลบทีละ 8 จนถึง -46.2
- แนวเสา y: 14.5, 4.5, -5.5, -15.5, -25.5
- สูงชั้นละ 4.02 รอยต่อผนังทุก 4.00 กระจกแถบกว้างบานละ 1.00
- หนึ่งชั้น นับจากใต้แผ่นพื้น: แผ่นพื้น 0 ถึง 0.30, ผนังถึง 1.25, กระจกถึง 2.63, ผนังถึง 4.02
- ผนังเป็นกระเบื้องโมเสกขาวแผ่นเล็กราว 5 ซม. ไม่ใช่ปูนทาสี วัสดุ 31 อย่างพร้อมสีอยู่ใน [materials.json](data/materials.json)

| ชั้น | 1 | M | 2 | 3 | 4 | 5 | 6 | หลังคา |
|---|---|---|---|---|---|---|---|---|
| ระดับพื้น | 2.90 | 4.50 | 8.50 | 12.50 | 16.50 | 20.50 | 24.50 | 28.50 |

พื้นชั้นจอดรถอยู่ที่ 0.69

### พิกัด

- x ไปทางตะวันออกตามแนวอาคาร, y ไปทางเหนือ, z = 0 คือถนนข้างอาคาร
- จุด 0,0 คือ 13.7310173, 100.7812353 (UTM 47N 692606.33 E, 1518689.30 N)
- แกนอาคารหมุน 1.1 องศาตามเข็มจากทิศเหนือจริง
- พิกัดในไฟล์ `kmitl_exterior.blend` ทั้งตัวเก่าและตัวใหม่: `x + 9.3`, `y + 14.7`, z เท่ากัน

## ใช้ใน Blender

เปิด `it_kmitl_reference.blend` แล้ว

- กด Numpad 0 ดูผ่านกล้อง เปลี่ยนกล้องได้ใน collection `IT_cameras` กล้อง `CAM_*` มีภาพจริงซ้อนอยู่ กล้อง `ORTHO_*` เป็นรูปด้านและผัง
- คลิกรูปตาที่ `IT_reference_images` เพื่อเปิดภาพอ้างอิงที่วางตรงระนาบผนังและพื้น เปิดทีละภาพได้
- `IT_floor_plans` คือแปลนชั้น 1 ถึง 4 วางตรงระดับพื้น
- ฉากก่อนปี 2025 ให้ปิด `IT_solar_2025_on`

แก้ตัวเลขใน `data/` แล้วสร้างบล็อกเอาต์ใหม่ด้วยคำสั่งนี้ จากโฟลเดอร์หลักของ repo (`./studio` ไม่มีคำสั่งสำหรับบล็อกเอาต์ จึงเรียก Blender ตรง)

```bash
P=_dropzone/02_location_references/it_kmitl/blender
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $P/build_reference.py -- --save $P/it_kmitl_reference.blend
```

ใส่ `--render <โฟลเดอร์> --only H,T14,ORTHO_SOUTH --scale 50` เพื่อเรนเดอร์จากกล้องที่ต้องการ ถ้าไม่มี `private/` ก็ยังสร้างได้ แค่ไม่มีภาพอ้างอิง

### แก้โมเดลจริง

โค้ดอยู่ใน `src/kmitl_exterior/` อ่านขนาดจาก `building.json`, `site.json`, `surroundings_traced.json` และ `surroundings_wide.json` ใน `data/` ส่วนโรงอาหารในไฟล์เดียวกันมีชุดข้อมูลแยกที่ [it_canteen/](../it_canteen/)

1. แก้ตัวเลขใน `data/` หรือแก้โค้ด แล้วรัน `./map build` คำสั่งนี้เขียนทับ `models/kmitl_exterior.blend` ทั้งไฟล์ ถ้าแก้ไฟล์ด้วยมือไว้ ให้ Save As เป็นชื่ออื่นก่อน
2. มุมกล้องอยู่ในตาราง `CAMERAS` ของ `build.py` คำสั่งเดียวกันเขียนลง `shared/blender/models/v1_cameras.json` ให้ ห้ามเปลี่ยนชื่อมุม เพราะโปรเจกต์วิดีโอเดิมอ้างชื่อพวกนี้
3. ดูภาพเร็ว ๆ โดยไม่แตะไฟล์จริงด้วย `src/kmitl_exterior/preview.sh` วิธีใช้อยู่ในข้อ 5 ของ[แผน](../../docs/BUILD_PLAN.md) กล้อง `T01`, `T02` เป็นต้น ตรงกับภาพจริง `private/matched/tour_01.jpg`, `tour_02.jpg`
4. `./studio import-v1` ข้ามโมเดลนี้ เพราะรายการของมันใน `v1_cameras.json` มีช่อง `source`
5. รถ Vios จะโผล่เฉพาะฉากชื่อ `kmitl_exterior` เมื่อใส่ `--include-vios` ตำแหน่งรถอยู่ใน `load_blend_location()` ของ `engine/blender/locations.py`
6. เส้นรอยต่อผนังในบล็อกเอาต์ห่างผนังแค่ 0.008 ม. ใช้ดูตำแหน่งเท่านั้น

## ฉากตั้งในปีไหน

| สิ่งที่เปลี่ยน | ช่วงเวลา |
|---|---|
| แผงโซลาร์บนหลังคา | ติดตั้งระหว่างมีนาคม 2025 ถึงมกราคม 2026 |
| ซุ้มประตู KMITL FIGHT | สร้างระหว่างกุมภาพันธ์ 2023 ถึงมีนาคม 2025 |
| หลังคาหอประชุม | แดงจนถึงราวปี 2017 ขาวตั้งแต่ปี 2020 |
| ป้ายไวนิลด้านเหนือ | เปลี่ยนตามงาน |

## Google Maps

ใช้เปิดดูด้วยตาเท่านั้น Google ห้ามเก็บภาพหรือวัดจากภาพไปทำโมเดล ([เหตุผลเต็ม](SOURCES.md#google)) ยังไม่ได้เช็กว่าทุกจุดมี Street View

- [ภาพจากด้านบน](https://www.google.com/maps/@?api=1&map_action=map&basemap=satellite&center=13.731017%2C100.781235&zoom=19)
- จากถนนฉลองกรุง: [หน้าตรง](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=13.730487%2C100.781086&heading=1&pitch=15&fov=90), [มุมตะวันออกเฉียงใต้](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=13.730473%2C100.781798&heading=321&pitch=15&fov=90), [มุมตะวันตกเฉียงใต้](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=13.730494%2C100.780716&heading=31&pitch=15&fov=90)
- รอบอาคาร: [สนามหญ้าหน้าสระ](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=13.730681%2C100.781642&heading=320&pitch=15&fov=90), [ตะวันออก](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=13.730915%2C100.781839&heading=271&pitch=20&fov=90), [ตะวันออกเฉียงเหนือ](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=13.731409%2C100.781816&heading=216&pitch=15&fov=90), [เหนือ](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=13.731419%2C100.781197&heading=181&pitch=20&fov=90), [ตะวันตก](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=13.730937%2C100.780700&heading=91&pitch=25&fov=90)

แหล่งหลักของชุดนี้คือ[ทัวร์ 360 ของคณะ](https://vtour.it.kmitl.ac.th/v6.0.2/) เปิดดูรอบอาคารและข้างในได้เอง

## ยังไม่แน่ใจ

ถ้าไปถึงที่ ถ่ายจุดเหล่านี้มาจะช่วยได้มากที่สุด

- ด้านเหนือชั้น 1 และ 2 ช่วง x -30 ถึง 34 ต้นไม้กับหอประชุมบัง ตอนนี้ใช้จังหวะเดียวกับช่องที่มองเห็น
- ช่องเว้าด้านตะวันตก y -15.5 ถึง -12.4 ขนาดหน้าต่างเป็นการเดา
- โถงทางเข้าใต้อาคารหลังผนังกระจก x -6.7 ยังไม่มีขนาดข้างใน
- แปลนชั้น 5 และ 6 ไม่มีในทัวร์
- ความหนาผนังยก 33.38 ฝั่งตะวันตก ใช้ 0.40 ไปก่อน
- อาคารข้างเคียงและสะพานลอยข้ามถนนฉลองกรุงในโมเดลจริงลอกมือจากภาพดาวเทียม คลาดได้ราว 2 ถึง 3 ม. อาคารที่อยู่ไกลทำหน้าตาแบบง่าย ส่วนบล็อกเอาต์มีแค่กล่องคร่าว ๆ และไม่มีสะพานลอย

ข้อมูลเก่าใน `archive/v1-webgl-engine/` ยังไม่ได้เปิดอ่าน เพราะ AGENTS.md ห้ามไว้ถ้าไม่ได้สั่ง

## ภายในอาคาร

ทัวร์มีฉากภายใน 122 จุด ดูภาพย่อได้ที่ [แผ่น 1](private/tour_index_interior_1.jpg) และ [แผ่น 2](private/tour_index_interior_2.jpg) ฉากที่ใช้ทำโถงกับแผนผังเก็บไว้ใน `private/interior/`

| ไฟล์ | คืออะไร |
|---|---|
| `eq_h1.jpg`, `eq_h2.jpg`, `eq_h4.jpg`, `eq_h6.jpg`, `eq_h7.jpg`, `eq_h8.jpg`, `eq_h10.jpg` | ฉากโถง 1, 2, 4, 6, 7, 8 และ 10 คลี่ทั้งวง 360 x 180 องศา มีเส้นทุก 30 องศา |
| `eq_M1.jpg`, `eq_M3.jpg`, `eq_f23.jpg` | ฉาก "ชั้น M - 1", "ชั้น M - 3" และ "ชั้น 2 - 3" คลี่แบบเดียวกัน |
| `h1_1.jpg` ถึง `h1_4.jpg` และชุด `h6_`, `h7_`, `h8_` | ฉากโถง 1, 6, 7 และ 8 แบ่งเป็นสี่ภาพ ภาพละ 90 องศา เริ่มที่ yaw -180 มีเส้นทุก 5 องศา ใช้อ่านมุม |
| `map1.jpg` ถึง `map4.jpg` | แผนผังชั้น 1 กับชั้น M แล้วต่อด้วยชั้น 2, 3 และ 4 |
| `labels.json`, `ext.json` | ชื่อและรหัสของฉากในทัวร์ |

ตำแหน่งกล้องของโถง 1, 7 และ 8 หาไว้แล้ว ตารางพิกัดและทิศอยู่ในเฟส 5ข ของ[แผน](../../docs/BUILD_PLAN.md) ใน `preview.sh` ใช้ชื่อกล้อง `lobby1_0` ถึง `lobby1_315` ทุก 45 องศา และ `lobby7_`, `lobby8_` แบบเดียวกัน

โมเดลจริงทำเฉพาะส่วนที่มองเห็นผ่านกระจก คือโถง ชั้นลอย และระเบียงชั้น 2 ห้องอื่นหลังหน้าต่างเป็นห้องที่ shader ของกระจกวาดขึ้น

## ไฟล์ในชุดนี้

| ไฟล์ | คืออะไร |
|---|---|
| [data/building.json](data/building.json) | ขนาดทั้งอาคาร: ก้อนอาคาร ผนัง หน้าต่าง 103 รายการ บันได เสา สระ ป้าย พร้อมระดับความเชื่อมั่น |
| [data/floor_plans.json](data/floor_plans.json) | ขอบเขตห้อง 64 ห้อง ชั้น 1, M, 2, 3, 4 |
| [data/materials.json](data/materials.json) | สีและผิววัสดุ |
| [data/cameras.json](data/cameras.json) | ตำแหน่งและเลนส์ของกล้อง 22 มุม ภาพพาโนรามา 18 ภาพ และภาพดาวเทียม 8 ภาพ |
| [data/images.json](data/images.json) | สเกลและตำแหน่งของภาพรูปด้าน 41 ภาพ และภาพจากด้านบน 11 ภาพ |
| [data/it_parts.geojson](data/it_parts.geojson), [surroundings_osm.geojson](data/surroundings_osm.geojson) | ผังอาคารและบริเวณรอบ 500 x 500 ม. เปิดใน QGIS ได้ |
| [data/site.json](data/site.json) | พื้นและของรอบอาคาร: ผิวพื้น ขอบทาง รั้ว ต้นไม้ เสาไฟ ป้าย รถ คลาดราว 0.3 ม. ใกล้จุดที่มีพาโนรามา ที่อื่นราว 1 ม. |
| [data/surroundings_traced.json](data/surroundings_traced.json) | แผนที่ลอกมือรอบคณะราว 350 ม.: พื้นที่ อาคาร กองตู้สินค้า โซนต้นไม้ ถนนฉลองกรุง สะพานลอย ตึกเอน คลาดราว 2 ถึง 3 ม. |
| [data/surroundings_wide.json](data/surroundings_wide.json) | แผนที่รัศมี 1.7 กม. จาก OpenStreetMap: ถนน ราง น้ำ พื้นที่ และอาคาร |
| `photos/`, `private/matched/` | ภาพที่แก้ความบิดของเลนส์แล้ว ตรงกับกล้องใน Blender |
| `photos/elevations/`, `private/elevations/` | ภาพผนังที่ดัดให้ตรง มีสเกล ใช้ลอกได้ |
| `private/top/` | ภาพดาวเทียม 8 วัน และภาพมองตรงจากด้านบน 2 วันที่แก้การเอียงของอาคารแล้ว |
| `private/panoramas/`, `private/plans/`, `private/site/` | พาโนรามา แปลน และภาพจากเว็บคณะ |
| `private/interior/` | ฉากภายในและแผนผังจากทัวร์ ดูหัวข้อ "ภายในอาคาร" |
| `private/tools/` | script รุ่นเก่าที่ใช้คลี่ภาพและหาตำแหน่งกล้อง ข้างในยังมี path ของโฟลเดอร์ชั่วคราว ต้องแก้ก่อนใช้ |
| `private/preview/` | ภาพทดสอบจาก `preview.sh` |

ที่มา สิทธิ์ใช้งาน และข้อความเครดิตอยู่ใน [SOURCES.md](SOURCES.md)
