# IT-KMITL Logo Asset Bundle (`assets/logos/it_kmitl/`)

แพ็กเกจ Asset โลโก้คณะเทคโนโลยีสารสนเทศ สจล. (IT-KMITL) พร้อมใช้ทั้งใน Blender 4.5 LTS, สคริปต์ Python (`src/it_kmitl_logo.py`), โมเดล `kmitl_exterior`, โหมด `2.5d-hybrid` และซอฟต์แวร์ 3D อื่นๆ

![Visual QA Preview Sheet](preview/it_kmitl_logo_preview_sheet.png)

## ไฟล์ในโฟลเดอร์นี้
- `it_kmitl_logo_3d.blend` — Blender 4.5 Asset Library (5 เวอร์ชัน: `3D`, `Flat`, `Backlit`, `White`, `Toon` — สูงฐาน `1.0m`, กว้าง `1.265m`, หันหน้า `-Y`, Watertight `0` non-manifold edges)
- `it_kmitl_logo_3d.glb` — โมเดล 3D glTF 2.0 สำหรับ Three.js / Web / Engine อื่น
- `it_kmitl_logo_clean.svg` — SVG ทำความสะอาดแล้ว (`0 0 512 512`)
- `it_kmitl_logo_clean_tight.svg` — SVG ขอบชิดพอดีโลโก้ (`0 0 506 400`)
- `it_kmitl_logo_source.svg` — ไฟล์ SVG ต้นฉบับเดิม
- `textures/` — PNG พื้นใส 2048×2048 (`color`, `white`, `dark`, `alpha`)
- `preview/` — ภาพตรวจ QA 6 มุม + แผ่นรวม `it_kmitl_logo_preview_sheet.png`

## Quick Start (Python ใน Blender)
```python
import os, sys
sys.path.insert(0, os.path.abspath('engine/blender'))
import it_kmitl_logo as logo

# วางติดผนังหันหน้าออกทาง -Y (สูง 1.5m, กัน Z-fighting 3cm อัตโนมัติ)
logo.place_logo_on_wall(
    name='IT_KMITL_Sign',
    wall_point=(0.0, -5.0, 3.0),
    outward_normal=(0.0, -1.0, 0.0),
    height=1.5,
    style='standard',  # 'standard' | 'flat' | 'backlit' | 'white' | 'dark' | 'metallic' | 'toon'
)
```

อ่านคู่มือฉบับเต็ม (รวมตัวอย่างการติดใน `kmitl_exterior`, ระบบไฟกลางคืน, Decal, Asset Browser และ Rebuild CLI) ได้ที่ [docs/IT_KMITL_LOGO_ASSET_GUIDE.md](../../../docs/IT_KMITL_LOGO_ASSET_GUIDE.md)
