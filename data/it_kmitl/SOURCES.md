# แหล่งข้อมูลและสิทธิ์ใช้งาน

ดึงข้อมูลและตรวจเงื่อนไขเมื่อ 2026-12-23 ตัวเลขใน [data/building.json](data/building.json) มีช่อง `sources` บอกว่ามาจากแหล่งไหน และช่อง `confidence` บอกว่าเชื่อได้แค่ไหน

## ไฟล์ไหนเผยแพร่ได้

| ไฟล์ | มาจาก | เผยแพร่ได้ไหม |
|---|---|---|
| `photos/` | KartaView (CC BY-SA 4.0) | ได้ ต้องใส่เครดิต บอกว่าแก้ภาพ และใช้สัญญาอนุญาตเดิม |
| `data/surroundings_osm.geojson` | OpenStreetMap (ODbL 1.0) ช่อง `height_ob2023` มาจาก Google Open Buildings (CC BY 4.0) | ได้ ต้องใส่เครดิต ฐานข้อมูลที่ดัดแปลงต่อต้องเปิดด้วย ODbL |
| `data/surroundings_wide.json` | OpenStreetMap (ODbL 1.0) | ได้ ต้องใส่เครดิต ฐานข้อมูลที่ดัดแปลงต่อต้องเปิดด้วย ODbL |
| `data/surroundings_traced.json` | ลอกมือจากภาพ Esri วันที่ 2026-01-24 ประกอบกับภาพในชุดนี้ที่หาตำแหน่งกล้องแล้ว ความสูงบางอาคารมาจาก OpenStreetMap หรือ Google Open Buildings | ได้ ต้องใส่เครดิต OpenStreetMap และ Open Buildings |
| `data/site.json` | อ่านด้วยตาจากพาโนรามาของคณะและภาพ Esri วันที่ 2026-01-24 | ได้ |
| `data/floor_plans.json` | ขอบเขตและชื่อห้อง อ่านจากแปลนในทัวร์ของคณะ | ถามคณะก่อน |
| `data/` ไฟล์อื่น, `drawings/01` ถึง `08`, `blender/build_reference.py` | วัดและเขียนขึ้นในชุดนี้ | ได้ |
| `drawings/09_overview.jpg`, `blender/it_kmitl_reference.blend` | ชุดนี้ รวมกับ OpenStreetMap และ Open Buildings | ได้ ต้องใส่เครดิตสองแหล่งนั้น ไฟล์ `.blend` ไม่ได้ฝังภาพ แค่ลิงก์ไปที่ `private/` |
| ภาพและวิดีโอจากโมเดล `kmitl_exterior` | โมเดลที่สร้างจากชุดนี้ เมืองรอบข้างมาจาก OpenStreetMap และ Open Buildings | ถ้าเห็นเมืองรอบข้าง ต้องใส่เครดิตสองแหล่งนั้น |
| `shared/blender/cc0/` | texture และท้องฟ้าจาก Poly Haven (CC0 1.0) | ได้ ไม่บังคับให้ใส่เครดิต |
| `private/top/`, `private/elevations/*_satellite_*` | Esri World Imagery | **ไม่ได้** ใช้ภายในเท่านั้น |
| `private/tools/`, `private/preview/` | script และภาพเรนเดอร์ที่ทำขึ้นในชุดนี้ | เก็บไว้ในเครื่องนี้ ใน script มี path ของเครื่อง |
| `private/` ที่เหลือทั้งหมด รวม `private/interior/` | ทัวร์ 360 และเว็บของคณะ IT สจล. | **ไม่ได้** ลิขสิทธิ์ของ สจล. ต้องขออนุญาตก่อน |

`private/` และไฟล์ `.blend` ถูกกันออกจาก git แล้วใน `.gitignore`

## ข้อความเครดิตที่ใช้ได้เลย

- `Photos © KartaView contributors, CC BY-SA 4.0. Lens distortion removed, some straightened to the wall plane.`
- `© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright`
- `Building heights: Google Open Buildings 2.5D Temporal Dataset, CC BY 4.0`
- `Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community`
- `Textures and skies: Poly Haven, CC0` (ไม่บังคับ)

## ทัวร์ 360 และเว็บของคณะ IT สจล.

แหล่งหลักของชุดนี้ ได้ระดับพื้น จังหวะหน้าต่าง รายละเอียดทางเข้า และหน้าตาของโถงข้างใน

| ไฟล์ใน `private/` | ต้นทาง |
|---|---|
| `panoramas/` 18 ภาพ, `matched/tour_*`, `elevations/tour_*` | [ทัวร์ 360 ของคณะ](https://vtour.it.kmitl.ac.th/v6.0.2/) (© 2024 Center of Excellence for Deep Technology, KMITL) ถ่ายราวเดือนสิงหาคมถึงกันยายน 2026 ดูจากป้ายงานในภาพ |
| `plans/` ชั้น 1 และ M, 2, 3, 4 | แปลนที่แสดงอยู่ในทัวร์ |
| `tour_index_interior_1.jpg`, `_2.jpg` | ภาพย่อของฉากภายใน 122 จุดในทัวร์ |
| `interior/eq_*.jpg`, `interior/h*_*.jpg` | ฉากภายใน 10 จุดในทัวร์เดียวกัน เก็บเมื่อ 2026-12-23 แล้วคลี่ภาพและใส่เส้นองศาในชุดนี้ ลิขสิทธิ์ของ สจล. ใช้ดูอ้างอิงภายในเท่านั้น |
| `interior/map1.jpg` ถึง `map4.jpg` | แผนผังชั้น 1 กับ M, 2, 3, 4 ที่แสดงอยู่ในทัวร์ |
| `interior/labels.json`, `interior/ext.json` | ชื่อและรหัสของฉากในทัวร์ |
| `site/tour_start_page_original.jpg` | ภาพหน้าแรกของทัวร์ |
| `site/faculty_construction_photo.png`, `faculty_finished_photo.png` | หน้า[ประวัติคณะ](https://www.it.kmitl.ac.th/th/about/history) ไม่ระบุวันที่ถ่าย |

จำนวนชั้นมาจากหน้า [Location](https://www.it.kmitl.ac.th/en/about/location) ของคณะ

## KartaView

ชื่อไฟล์มีรหัสภาพอยู่ เปิดข้อมูลต้นทางได้จากลิงก์

| กล้อง | รหัสภาพ | วันที่ถ่าย | เห็นอะไร |
|---|---|---|---|
| `CAM_N1` | [2573329417](https://api.kartaview.org/2.0/photo/2573329417) | 2025-06-02 | ด้านเหนือ หอแกนกลาง โครงเปิด |
| `CAM_N2` | [2627171228](https://api.kartaview.org/2.0/photo/2627171228) | 2025-11-11 | ด้านเหนือครึ่งตะวันออก |
| `CAM_SE` | [2464553289](https://api.kartaview.org/2.0/photo/2464553289) | 2024-10-16 | ด้านตะวันออก |
| `CAM_S1` | [2480886105](https://api.kartaview.org/2.0/photo/2480886105) | 2024-10-21 | ด้านใต้เหนือแนวต้นไม้ |
| `CAM_S2` | [2464553401](https://api.kartaview.org/2.0/photo/2464553401) | 2024-10-16 | ด้านใต้ อ่าวกระจก ชั้น 6 |

สิ่งที่แก้: เอาความบิดของเลนส์ออก (`photos/matched/`) และดัดให้ตรงระนาบผนัง (`photos/elevations/`)
เรื่องสัญญาอนุญาตอ้างจาก [OpenStreetMap Wiki](https://wiki.openstreetmap.org/wiki/KartaView) เพราะเปิดหน้าเงื่อนไขของ KartaView เองไม่ได้

## OpenStreetMap

© OpenStreetMap contributors สัญญาอนุญาต [ODbL 1.0](https://www.openstreetmap.org/copyright) ดึงข้อมูลเมื่อ 2026-12-23

| ไฟล์ | ขอบเขต |
|---|---|
| `data/surroundings_osm.geojson` | 500 x 500 ม. รอบอาคาร |
| `data/surroundings_wide.json` | รัศมี 1.7 กม. แปลงเป็นเมตรในพิกัดเดียวกับ `building.json` และลดจำนวนจุดลง เส้นใกล้อาคารเยื้องจากภาพดาวเทียมได้ถึง 5 ม. |

โมเดล `kmitl_exterior` ใช้ `surroundings_wide.json` ทำถนน ราง น้ำ พื้นที่ และอาคารไกล

## Esri World Imagery (Wayback)

ใช้ 8 ภาพต่างปีต่างมุม หาความสูงจากการเอียงของผนังในภาพ วันที่ในชื่อไฟล์คือวันที่ดาวเทียมถ่าย

| วันที่ถ่าย | ชุด Wayback | ดาวเทียม | เห็นผนังด้าน |
|---|---|---|---|
| 2026-01-24 | 2026-06-30 | WorldView-02 | ตะวันออก |
| 2025-03-22 | 2025-11-20 | Legion-04 | ตะวันออก เหนือ |
| 2023-02-21 | 2023-08-10 | WorldView-03 | ตะวันตก |
| 2022-01-13 | 2022-11-02 | WorldView-03 | ตะวันตก |
| 2020-11-09 | 2021-07-21 | GeoEye-1 | ตะวันออก เหนือ |
| 2017-11-03 | 2018-10-17 | WorldView-02 | เหนือ |
| 2016-12-21 | 2017-11-16 | WorldView-02 | ใต้ |
| 2015-12-10 | 2017-03-15 | GeoEye-1 | ตะวันตก |

- เส้นและตัวเลขที่ลอกจากภาพ เผยแพร่ได้ Esri ให้ "use the World Imagery map to trace features and validate edits in the creation of vector data" และเผยแพร่ข้อมูลเวกเตอร์นั้นได้ ([Esri World Imagery Uses Permitted](https://www.arcgis.com/home/item.html?id=8e90a00a0a6845a49262e0b756f57a10))
- `data/surroundings_traced.json` ลอกมือจากภาพวันที่ 2026-01-24 ตามเงื่อนไขข้างบน `data/site.json` อ่านตำแหน่งจากภาพเดียวกันร่วมกับพาโนรามาของคณะ
- ตัวภาพ ใช้เป็นภาพนิ่งส่วนตัวหรือภายในได้ ([เงื่อนไขภาพนิ่ง](https://doc.arcgis.com/en/arcgis-online/reference/static-maps.htm)) ถ้าใส่ในเอกสารให้ติดข้อความ "Map image is the intellectual property of Esri and is used herein under license. Copyright © 2026 Esri and its licensors. All rights reserved."
- อย่าโหลดเพิ่มเป็นชุดใหญ่ Esri บอกว่าเลเยอร์นี้ "is not intended to be used to export tiles for offline" ([หน้าเลเยอร์](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9))
- ดูภาพย้อนหลังเองได้ที่ [World Imagery Wayback](https://livingatlas.arcgis.com/wayback/)

## Google

ไม่มีภาพจาก Google Maps, Street View หรือ Google Earth ในชุดนี้ และไม่มีตัวเลขไหนวัดจากภาพเหล่านั้น เพราะเงื่อนไขของ Google ห้ามเอามาทำโมเดล

- Street View: ห้าม "Creating data from Street View images, such as digitizing or tracing information from the imagery" และ "You may not screenshot Street View imagery or remove it from embedded sources for any purpose" ([Geo Guidelines](https://about.google/brand-resource-center/products-and-services/geo-guidelines/))
- Google Earth: ห้ามใช้ภาพ "to reconstruct 3D models or create similar content" (หน้าเดียวกัน)
- Google Maps: ห้าม "copy the content" นอกเหนือจากที่ Google อนุญาตหรือกฎหมายยอมให้ และห้าม "mass download" ([เงื่อนไขเพิ่มเติม](https://www.google.com/help/terms_maps/))

ใน README จึงมีแค่ลิงก์ให้เปิดดูด้วยตา ส่วนความสูงอาคารรอบข้างใช้ [Open Buildings 2.5D Temporal](https://sites.research.google/gr/open-buildings/temporal/) ซึ่ง Google เปิดให้ใช้ (CC BY 4.0 หรือ ODbL 1.0)

## Poly Haven

texture และท้องฟ้าของโมเดล `kmitl_exterior` สัญญาอนุญาต [CC0 1.0](https://polyhaven.com/license) ไฟล์อยู่ใน `shared/blender/cc0/` ไม่ขึ้น git `./studio build-kmitl` โหลดไฟล์ที่ขาดและตรวจ md5 ให้เอง รายชื่อกับค่า md5 อยู่ใน `engine/blender/kmitl_exterior/assets.py` หน้าต้นทางของแต่ละชื่อคือ `https://polyhaven.com/a/<ชื่อ>`

| ใช้ทำ | ชื่อใน Poly Haven |
|---|---|
| ถนน ลาน และทางเดิน | `asphalt_04`, `concrete_floor_worn_001`, `gravel_embedded_concrete`, `gravel_embedded_concrete_02`, `herringbone_brick_03` |
| ดินและหญ้า | `brown_mud_leaves_01`, `leafy_grass` |
| เสารั้วอิฐ | `large_red_bricks` |
| เปลือกไม้ | `bark_willow_02`, `japanese_zelkova_bark`, `palm_tree_bark` |
| ท้องฟ้ากลางวัน | `kloofendal_48d_partly_cloudy_puresky` |
| ท้องฟ้าแดดทอง | `table_mountain_2_puresky` |
| ท้องฟ้าพระอาทิตย์ตก | `belfast_sunset_puresky` |
| ท้องฟ้ากลางคืน | `qwantani_moon_noon_puresky` |

ท้องฟ้าต้นทางเป็น HDR 8k แปลงเป็น `kmitl_sky_day.exr`, `kmitl_sky_gold.exr`, `kmitl_sky_sunset.exr` และ `kmitl_sky_night.exr` แล้วลบไฟล์ต้นทาง

## ค้นแล้วไม่ได้อะไร

- Panoramax, OpenAerialMap: ไม่มีภาพบริเวณนี้
- Wikimedia Commons: ไม่มีภาพอาคารนี้ใกล้พิกัด
- Overture Maps: มีเส้นขอบอาคาร แต่ไม่มีความสูง
- Wikidata: มีแค่ข้อมูลระดับสถาบัน
- แบบก่อสร้างฉบับทางการ: หาไม่พบบนเว็บสาธารณะ
- Mapillary: ไม่ได้ใช้
