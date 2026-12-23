# คู่มือการใช้งาน IT-KMITL Logo Asset (`it_kmitl_logo`)

คู่มือนี้รวบรวมไฟล์ สเปกทางเทคนิค และวิธีการนำ **โลโก้คณะเทคโนโลยีสารสนเทศ สจล. (IT-KMITL)** ไปใช้งานประกอบในโมเดล 3D ใหม่ (เช่น `engine/blender/kmitl_exterior/`), แอนิเมชัน `3d-story` / `2.5d-hybrid`, งานสติกเกอร์/Decal และซอฟต์แวร์ 3D อื่นๆ

![IT-KMITL Logo Visual QA Preview Sheet](../assets/logos/it_kmitl/preview/it_kmitl_logo_preview_sheet.png)

---

## 1. สิ่งที่เตรียมไว้ในแพ็ก Asset (`assets/logos/it_kmitl/`)

| ไฟล์ / โฟลเดอร์ | รายละเอียด | ใช้เมื่อไหร่ |
|---|---|---|
| [`it_kmitl_logo_3d.blend`](../assets/logos/it_kmitl/it_kmitl_logo_3d.blend) | **Blender 4.5 Asset Library** รวม 5 เวอร์ชันสำเร็จรูป (`259 KB`, Watertight `0` non-manifold edges, ทำ Asset Mark พร้อมใช้ใน Asset Browser) | ลากวางใน Blender GUI หรือ Append/Link ผ่านสคริปต์ |
| [`it_kmitl_logo_3d.glb`](../assets/logos/it_kmitl/it_kmitl_logo_3d.glb) | โมเดล 3D มาตรฐาน glTF 2.0 (`135 KB`, แยก 2 material slots ครบ) | นำไปใช้ใน Three.js, Web, Unity, Unreal หรือเครื่องมือ 3D อื่น |
| [`it_kmitl_logo_clean.svg`](../assets/logos/it_kmitl/it_kmitl_logo_clean.svg) | SVG ทำความสะอาดแล้ว (`viewBox="0 0 512 512"`) ตัดเศษพิกเซล 6 ชิ้นและเกลาเส้นโค้งเรียบเนียน | งานที่ต้องการกรอบจัตุรัสเดิม 512×512 |
| [`it_kmitl_logo_clean_tight.svg`](../assets/logos/it_kmitl/it_kmitl_logo_clean_tight.svg) | SVG ขอบชิดพอดีตัวโลโก้ (`viewBox="0 0 506 400"`) | งาน HTML/CSS, `2.5d-hybrid`, UI, หรือจัดวางชิดขอบเป๊ะๆ |
| [`it_kmitl_logo_source.svg`](../assets/logos/it_kmitl/it_kmitl_logo_source.svg) | สำเนาไฟล์ SVG ต้นฉบับเดิม (ไม่ถูกแก้ไข) | เก็บอ้างอิง/ใช้ Rebuild ต้นทาง |
| [`textures/it_kmitl_logo_color_2048.png`](../assets/logos/it_kmitl/textures/it_kmitl_logo_color_2048.png) | PNG พื้นใส 2048×2048 สีจริง (Full Color) | Decal กระจก, ป้าย, สไลด์, สติกเกอร์, 2.5D |
| [`textures/it_kmitl_logo_white_2048.png`](../assets/logos/it_kmitl/textures/it_kmitl_logo_white_2048.png) | PNG พื้นใส 2048×2048 สีขาวล้วน (Monochrome White) | แปะบนพื้นสีเข้ม/ผนังน้ำเงิน/กระจกฝ้า/Watermark |
| [`textures/it_kmitl_logo_dark_2048.png`](../assets/logos/it_kmitl/textures/it_kmitl_logo_dark_2048.png) | PNG พื้นใส 2048×2048 สีกรมท่าเข้ม (`#162642`) | พื้นขาวมินิมอล/เอกสาร/ป้ายสีอ่อน |
| [`textures/it_kmitl_logo_alpha_2048.png`](../assets/logos/it_kmitl/textures/it_kmitl_logo_alpha_2048.png) | ภาพขาว-ดำ Alpha Mask 2048×2048 | ทำ Bump / Roughness / Emission Mask ใน Shader Node |
| [`preview/it_kmitl_logo_preview_sheet.png`](../assets/logos/it_kmitl/preview/it_kmitl_logo_preview_sheet.png) | แผ่นตรวจภาพ QA 6 มุมและทุกสไตล์ที่เรนเดอร์จาก Blender 4.5 | ตรวจสอบรูปทรง ความหนา Bevel และสี |
| [`src/it_kmitl_logo.py`](../src/it_kmitl_logo.py) | **Python Helper Module & CLI Builder** | เรียกสร้าง/ติดตั้งโลโก้ลงโมเดลใหม่ผ่านโค้ดได้ทันที |

> **สิ่งที่แก้ไขจาก SVG ต้นฉบับ:** ไฟล์ต้นฉบับมีเศษพิกเซลหลุดจาก bitmap trace 6 ชิ้นบริเวณปลายหางสีส้ม (พื้นที่ `0–1.8 px²`) และขอบเส้นหยักขั้นบันได 1px — ตัว Pipeline ได้ลบเศษเหล่านั้นทิ้ง เกลาเส้นโค้งแบบรักษาโครงร่างเดิม 100% (`Taubin smoothing` + มุมฉากของตัว T และปลายแหลมหางส้มคมกริบ) และสร้างเมชแบบ Watertight (`non_manifold_edges = 0`, หน้าตรงเรียบสนิทไม่มีเงาแตก)

---

## 2. สเปกทางเทคนิค & ระบบแกน (Technical Spec)

### 2.1 ค่าสีประจำแบรนด์ (Brand Color Tokens)
| ส่วนประกอบ | Hex (sRGB) | RGB | ชื่อ Material มาตรฐาน |
|---|---|---|---|
| **ตัวอักษร `i`, จุดโครงข่าย และ `T`** | `#2255A4` | `34, 85, 164` | `IT_KMITL_Blue` |
| **เส้นโค้งหางเหวี่ยง (Swoosh)** | `#FD6612` | `253, 102, 18` | `IT_KMITL_Orange` |
| **เวอร์ชันขาวล้วน** | `#F4F6FA` | `244, 246, 250` | `IT_KMITL_White` |
| **เวอร์ชันเข้มล้วน** | `#162642` | `22, 38, 66` | `IT_KMITL_Dark` |

### 2.2 ขนาด สัดส่วน และทิศทางแกนใน Blender (Canonical Orientation)
- **ขนาดฐานใน `.blend`:** สูง `Z = 1.000 m`, กว้าง `X = 1.265 m` (**อัตราส่วนคงที่ `W : H = 1.265 : 1`**)
- **ทิศทางหน้าโลโก้ (Front):** หันหน้าออกทาง **`-Y`** (เมื่อกด `Numpad 1` Front View ใน Blender จะมองเห็นโลโก้ตรงและอ่านถูกด้าน `iT` ไม่กลับซ้าย-ขวา)
- **ระนาบยึดผนัง (Back Mounting Plane):** ด้านหลังของโลโก้อยู่แนบสนิทที่ **`Y = 0.0`**, ตัวอักษรนูนยื่นออกมาด้านหน้าในช่วง `Y ∈ [-depth, 0.0]`
- **จุด Origin (`pivot`):**
  - `pivot='center'` *(ค่าเริ่มต้นของ `.blend`)* — จุด Origin อยู่ **กึ่งกลางด้านหลัง `(0, 0, 0)`** เหมาะกับป้ายติดผนัง/ประตู/ห้อยลอย
  - `pivot='bottom'` — จุด Origin อยู่ **ขอบล่างกึ่งกลางด้านหลัง** เหมาะกับป้ายตั้งพื้นหรือวางบนแท่น
- **ความละเอียดเมช (Watertight):**
  - รุ่น 3D มี Bevel (`3D` / `Backlit` / `White` / `Toon`): `2,448 verts / 2,840 faces` (`0` non-manifold edges)
  - รุ่นแบน (`Flat`): `816 verts / 1,208 faces` (`0` non-manifold edges)
  - รุ่น Decal (`create_logo_decal`): `4 verts / 1 quad (2 tris)`

---

## 3. ทั้ง 5 เวอร์ชันสำเร็จรูปใน `it_kmitl_logo_3d.blend`

| ชื่อ Object / Asset | ความหนา (`depth`) | Bevel | ลักษณะและงานที่เหมาะ |
|---|---:|---:|---|
| **`IT_KMITL_Logo_3D`** | `6 cm` | `5 mm` | อะคริลิก/โลหะพ่นสีเงากึ่งด้าน ใช้ติดผนังตึก ป้ายหลัก และฉากโชว์ทั่วไป |
| **`IT_KMITL_Logo_Flat`** | `4 mm` | `0 mm` | เวกเตอร์ 3D บางเฉียบ คมกริบทุกซูม ใช้ติดประตูกระจก บอร์ด แล็ปท็อป |
| **`IT_KMITL_Logo_Backlit`** | `6 cm` | `5 mm` | ป้ายเรืองแสงในตัว (Emissive) สำหรับฉากเย็น/กลางคืน (รองรับ Bloom/Glare) |
| **`IT_KMITL_Logo_White`** | `5 cm` | `4 mm` | โลโก้นูนสีขาวล้วน สำหรับติดบนผนังสีน้ำเงินเข้ม พื้นปูนเข้ม หรือกระจกมืด |
| **`IT_KMITL_Logo_Toon`** | `6 cm` | `4 mm` | เชดเดอร์เซล 2 ระดับ + รองรับ Freestyle Ink สำหรับโหมด `3d-story` / `2.5d-hybrid` |

---

## 4. วิธีใช้งานทุกรูปแบบ (How-To Recipes)

### วิธีที่ 1: ใช้งานใน Blender GUI (Asset Browser / Append / Link)

#### ก. ผ่าน Blender Asset Browser (แนะนำสำหรับแต่งฉากด้วยมือ)
1. เปิด Blender → `Edit > Preferences > File Paths > Asset Libraries`
2. กด `+` แล้วชี้โฟลเดอร์มาที่ `shared/assets/logos/it_kmitl` ตั้งชื่อเช่น `IT-KMITL Logos`
3. เปิดหน้าต่าง **Asset Browser** เลือก Library `IT-KMITL Logos` → ลากวาง 1 ใน 5 เวอร์ชันลงฉากได้ทันที
4. ปรับขนาดแบบ **Uniform Scale** (`S`) โดยค่า Scale = ความสูงเป็นเมตรโดยตรง (เช่น `Scale = 2.2` → โลโก้สูง `2.2 m`, กว้าง `2.78 m`)

#### ข. ผ่าน `File > Append` หรือ `File > Link`
- **`Append`** (คัดลอกมาแก้สี/ความหนาเฉพาะฉากนี้ได้): `File > Append > assets/logos/it_kmitl/it_kmitl_logo_3d.blend > Object > IT_KMITL_Logo_3D`
- **`Link`** (ประหยัดหน่วยความจำ ซิงก์อัตโนมัติถ้าอัปเดตไฟล์ต้นทาง): `File > Link > ...`

---

### วิธีที่ 2: ใช้งานในสคริปต์ Python สำหรับโมเดลใหม่ทั่วไป

```python
import os, sys
sys.path.insert(0, os.path.abspath('engine/blender'))
import it_kmitl_logo as logo

# 1) สร้างโลโก้ 3D แบบกำหนดความสูง (กว้างจะคำนวณให้อัตโนมัติ = height * 1.265)
obj = logo.create_logo_3d(
    name='Lobby_IT_Logo',
    height=1.2,               # สูง 1.2 เมตร (กว้าง 1.518 เมตร)
    depth=0.06,               # หนา 6 ซม.
    bevel=0.005,              # ลบเหลี่ยม 5 มม.
    style='standard',         # 'standard' | 'flat' | 'backlit' | 'white' | 'dark' | 'metallic' | 'toon'
    pivot='center',           # 'center' หรือ 'bottom'
    location=(0.0, 2.0, 2.5),
    collection='Building/Signs',
)

# 2) ติดบนผนังทิศไหนก็ได้โดยระบุ "จุดกึ่งกลางบนผนัง" + "ทิศทางที่ผนังหันหน้าออก (outward_normal)"
#    ระบบจะหมุนด้านหน้า (-Y) ออกนอกผนัง และขยับระยะกัน Z-fighting ให้อัตโนมัติ (ค่าเริ่มต้น 3 ซม.)
logo.place_logo_on_wall(
    name='South_Facade_Logo',
    wall_point=(0.0, -10.0, 6.0),
    outward_normal=(0.0, -1.0, 0.0),   # หันทิศใต้ (-Y) | เหนือ=(0,1,0) | ตะวันตก=(-1,0,0) | ตะวันออก=(1,0,0)
    height=2.0,
    wall_offset=0.03,                  # เว้นระยะอย่างน้อย 0.03m กัน Z-fighting
    style='standard',
    collection='Building/Signs',
)

# 3) โหลดจากไฟล์ .blend โดยตรง (เร็วกว่าสร้างเมชใหม่ เหมาะกับวางซ้ำหลายจุด)
logo.load_logo_asset(
    variant='IT_KMITL_Logo_White',
    link=True,                         # True = Link แชร์เมช, False = Append แก้ได้อิสระ
    height=0.8,
    location=(4.0, -5.0, 1.8),
)
```

---

### วิธีที่ 3: ใช้งานประกอบในโมเดลตึกคณะไอทีใหม่ (`engine/blender/kmitl_exterior/`)

ตัวโมดูลมีฟังก์ชัน **`place_logo_on_plane()`** ที่รองรับคลาส `Plane` ใน `house.py` และแปลงพิกัด `kit.SHIFT = (9.3, 14.7, 0.0)` ให้อัตโนมัติ รวมถึงโหมด **`kmitl_world_driver=True`** ที่ผูกความสว่างไฟป้ายเข้ากับ `World['lights_on']` ของ `sky.py` (กลางวันไม่เรืองแสง → ตอนเย็น/กลางคืนไฟติดเองอัตโนมัติ!)

#### ตัวอย่าง ก: ติดโลโก้บนหอคอยฝั่งตะวันตก (แทนที่ placeholder `West logo iT` ใน `house.py`)
```python
import it_kmitl_logo as logo
from kit import SHIFT, col
from house import Plane

# ผนังหอคอยฝั่งตะวันตก (หันหน้าออกทาง -X ที่ x = -49.77 ใน reference frame)
west_tower = Plane('x', -49.77, -1)

logo.place_logo_on_plane(
    name='West_Tower_IT_Logo',
    plane=west_tower,
    a_center=7.3,                # พิกัดตามแนวผนัง (แกน Y ใน reference frame)
    z_center=32.5,               # ความสูง Z ใน reference frame
    height=2.4,                  # สูง 2.4 ม. (กว้าง ~3.04 ม.)
    offset_d=0.04,               # ยื่นออกจากผนัง 4 ซม. (กัน Z-fighting 100%)
    depth=0.10,                  # ป้ายใหญ่บนยอดตึกใช้ความหนา 10 ซม. ให้เห็นมิติชัดจากระยะไกล
    bevel=0.008,
    style='backlit',             # ป้ายไฟ LED กลางคืน
    emit_strength=2.6,
    kmitl_world_driver=True,     # ซิงก์กับ KMITL Sky (Day=0, Gold=0.25, Sunset=0.6, Night=1.0)
    shift=SHIFT,
    collection=col('Building/Signs'),
)
```

#### ตัวอย่าง ข: ติดสติกเกอร์โลโก้บนประตูกระจกทางเข้า (แทนที่ `Door logo iT`)
```python
door_plane = Plane('x', gl, -1)  # หรือทิศตามระนาบกระจกประตู

logo.place_logo_on_plane(
    name='Entrance_Door_IT_Logo',
    plane=door_plane,
    a_center=-12.0,
    z_center=4.85,
    height=0.50,
    offset_d=0.008,              # สติกเกอร์กระจกเว้น 8 มม. (ห่างพอไม่เกิด Z-fighting ในช็อตใกล้)
    style='flat',                # หนาแค่ 4 มม. คมกริบ
    shift=SHIFT,
    collection=col('Building/Signs'),
)
```

#### ตัวอย่าง ค: ใช้ Material เดิมจาก `kmitl_exterior/mats.py` เพื่อให้ได้ Effect Distance Haze เหมือนตัวตึก
```python
import mats
logo.place_logo_on_plane(
    name='Sign_Wall_Logo',
    plane=sign_wall_plane,
    a_center=0.0,
    z_center=2.2,
    height=1.1,
    offset_d=0.03,
    blue_mat=mats.get('letters_blue'),    # สวมวัสดุจาก mats.py ได้โดยตรง!
    orange_mat=mats.get('paint_orange'),
    shift=SHIFT,
    collection=col('Building/Signs'),
)
```

---

### วิธีที่ 4: ใช้เป็น Decal พื้นใสน้ำหนักเบา (1 Quad / 2 Tris)

เหมาะสำหรับงานที่ต้องการความเบาสูงสุด (เช่น ติดบนป้ายประกาศหลายสิบป้าย, หน้าจอมอนิเตอร์, แล็ปท็อปตัวละคร, สายคล้องบัตร หรือฉากระยะไกล):

```python
import it_kmitl_logo as logo

logo.create_logo_decal(
    name='InfoBoard_Logo_Decal',
    height=0.35,                 # ความสูงของตัวโลโก้จริง (ไม่ใช่กรอบสี่เหลี่ยม)
    variant='color',             # 'color' | 'white' | 'dark'
    pivot='center',
    location=(0.0, -0.03, 1.6),  # อย่าลืมเว้นหน้าผิวอย่างน้อย 0.01–0.03 m
    emit_strength=0.0,           # ใส่ > 0 ถ้าต้องการให้เรืองแสงเหมือนหน้าจอ
)
```

---

### วิธีที่ 5: แยกชิ้นส่วนสีน้ำเงินและหางส้มเพื่อทำแอนิเมชัน (`as_single_mesh=False`)

ถ้าต้องการทำ Intro โลโก้เด้ง (Spring-Bounce) หรือให้ตัว `iT` โผล่ก่อนแล้วค่อยกวาดหางส้มตาม:

```python
rig = logo.create_logo_3d(
    name='Hero_Intro_Logo',
    height=1.5,
    style='standard',
    as_single_mesh=False,        # คืนค่าเป็น Empty พ่อที่มีลูก 2 ชิ้น: *_Blue และ *_Orange
)
blue_part = bpy.data.objects['Hero_Intro_Logo_Blue']
orange_part = bpy.data.objects['Hero_Intro_Logo_Orange']
# สามารถใส่ Keyframe location / rotation / scale แยกอิสระได้เลย!
```

---

### วิธีที่ 6: ใช้งานในโหมด `2.5d-hybrid`, HTML/CSS และงาน 2D Overlay

- **HTML/CSS / Playwright (`2.5d-hybrid`):** ใช้ [`it_kmitl_logo_clean_tight.svg`](../assets/logos/it_kmitl/it_kmitl_logo_clean_tight.svg) ฝังตรงเป็น `<img src="...">` หรือ inline `<svg>` ได้ทันทีเพราะขอบชิดพอดีและลบเศษพิกเซลหมดแล้ว
- **Video Watermark / Corner Bug / Title Card:** ใช้ [`textures/it_kmitl_logo_white_2048.png`](../assets/logos/it_kmitl/textures/it_kmitl_logo_white_2048.png) (ความโปร่งใส 65–85% บนพื้นมืด) หรือ [`textures/it_kmitl_logo_color_2048.png`](../assets/logos/it_kmitl/textures/it_kmitl_logo_color_2048.png) (บนพื้นสว่าง)

---

## 5. แนวทางเลือกใช้ & กฎกันพลาด (Best Practices & QA Checklist)

### 5.1 ตารางเลือกประเภท Asset ให้เหมาะกับจุดติดตั้ง
| ตำแหน่ง / การใช้งาน | ประเภทที่แนะนำ | `height` แนะนำ | `depth` | `wall_offset` |
|---|---|---:|---:|---:|
| ป้ายหลักยอดตึก / ผนังอาคารภายนอก | `3D` (`standard` หรือ `backlit`) | `2.0 – 3.5 m` | `0.08 – 0.12 m` | `0.03 – 0.05 m` |
| ป้ายกำแพงหน้าคณะ / ป้ายลานจอดรถ | `3D` (`standard` หรือ `white`) | `0.8 – 1.5 m` | `0.05 – 0.07 m` | `0.03 m` |
| ประตูกระจก / ป้ายหน้าห้องเรียน | `Flat` หรือ `Decal` | `0.25 – 0.60 m` | `0.004 m` | `0.008 – 0.02 m` |
| พร็อพใกล้ตัว (แล็ปท็อป, เสื้อ, บัตร) | `Decal` (`color` / `white`) | `0.03 – 0.15 m` | `0 m` | `0.003 – 0.005 m` |
| แอนิเมชันการ์ตูน Toon (`3d-story`) | `3D` (`style='toon'`) | ตามฉาก | `0.06 m` | `0.03 m` |

### 5.2 กฎเหล็ก 5 ข้อ (ห้ามละเมิดเพื่อคงคุณภาพภาพ)
1. **ป้องกัน Z-Fighting เสมอ:** สำหรับฉากสถาปัตยกรรมระยะกลาง–ไกล ให้ตั้ง `wall_offset >= 0.03` เมตร (ตามมาตรฐาน `AGENTS.md`) เพื่อให้ด้านหลังโลโก้ไม่ซ้อนทับระนาบผนังใน EEVEE Next
2. **ห้ามบิดสเกลแยกแกน X / Z:** ใช้ Uniform Scale เท่านั้น (หรือส่งค่า `height` / `width` เพียงตัวเดียว) เพื่อรักษาอัตราส่วนทางการ `1.265 : 1`
3. **เลือกสีให้ตัดกับพื้นหลัง (Contrast):**
   - พื้นขาว / ปูนสว่าง / กระจกใส → ใช้สีจริง (`standard` / `color`)
   - พื้นน้ำเงิน IT / ผนังเข้ม / กระจกมืด → ใช้สีขาวล้วน (`white`)
   - ฉากกลางคืน / โพล้เพล้ → ใช้ `backlit` (เปิด Compositor `FOG_GLOW` หรือใช้ `kmitl_world_driver=True`)
4. **ไม่แนะนำให้ใส่ Bevel หนาเกิน `0.8%` ของความสูง:** ตัวฟังก์ชันล็อกค่าปลอดภัยให้อัตโนมัติแล้ว (`clamp_overlap=True`) เพื่อไม่ให้ปลายแหลมของหางสีส้มพับซ้อนกัน
5. **ตรวจสอบทิศทางด้านหน้า:** ด้านหน้าโลโก้คือ `-Y` เสมอ — หากวางแล้วเห็นตัว `T` อยู่ด้านซ้าย แสดงว่าหมุนแกน `Z` ผิดด้านไป 180° (หรือส่ง `outward_normal` กลับเครื่องหมาย)

---

## 6. การสร้างไฟล์ใหม่ทั้งหมด (Rebuild Asset Pack)

หากมีการอัปเดตไฟล์ SVG ต้นฉบับในอนาคต สามารถสั่งสร้าง SVG สะอาด, PNG 2048px ทั้ง 4 แบบ, ไฟล์ `.blend` Asset Library, ไฟล์ `.glb` และภาพตรวจ QA 6 มุมใหม่ทั้งหมดได้ในคำสั่งเดียว:

```bash
/Applications/Blender.app/Contents/MacOS/Blender \
  --background \
  --python src/it_kmitl_logo.py \
  -- --build-all
```

หากต้องการระบุไฟล์ SVG ต้นฉบับจากที่อื่น:
```bash
/Applications/Blender.app/Contents/MacOS/Blender \
  --background \
  --python src/it_kmitl_logo.py \
  -- --build-all --source-svg /path/to/new-logo.svg
```
