"""Render a curated 26-shot showcase photo album from models/kmitl_exterior.blend.

Usage:
  ./map album
  bash src/kmitl_exterior/bl.sh -b models/kmitl_exterior.blend \
      --python-exit-code 1 -P src/kmitl_exterior/render_album.py -- [--out DIR] [--only 05,06] [--width 1920] [--samples 24]
"""
import json
import math
import os
import sys
import time

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
DEFAULT_OUT = os.path.join(ROOT, 'showcase')

# (filename, scene_suffix, camera_spec, category_th, title_th)
# camera_spec: either existing camera prefix ('04', '15', ...) or tuple (loc, target, vfov_deg) in .blend frame
SHOTS = [
    # Group A: Hero & Front Exterior
    ('01_Hero_Front_Lawn_Day.jpg', 'day', '04', 'มุมหลักหน้าอาคาร', 'หน้าคณะไอที สจล. และสระน้ำพุ (กลางวัน)'),
    ('02_Hero_Front_Lawn_Gold.jpg', 'gold', '04', 'มุมหลักหน้าอาคาร', 'หน้าคณะไอที สจล. แสงเย็นแดดทอง'),
    ('03_Hero_Front_Lawn_Night.jpg', 'night', '04', 'มุมหลักหน้าอาคาร', 'หน้าคณะไอที สจล. และไฟโถงกลางคืน'),
    ('04_Entrance_Portal_Day.jpg', 'day', '06', 'มุมหลักหน้าอาคาร', 'บันไดทางเข้าและโถงกระจกโค้ง (กลางวัน)'),
    ('05_Entrance_Terrace_Night.jpg', 'night', ((56.0, -5.5, 4.4), (31.0, 4.0, 5.8), 54), 'มุมหลักหน้าอาคาร', 'ระเบียงทางเข้ามองทะลุโถงและโลโก้ประตู (กลางคืน)'),

    # Group B: Exterior 4 Sides & Site Views
    ('06_South_Facade_Full_Day.jpg', 'day', ((16.0, -49.0, 5.0), (14.0, 6.0, 14.5), 48), 'วิวไซต์รอบอาคาร', 'ด้านหน้าอาคารฝั่งทิศใต้เต็มแนว (ถนนฉลองกรุง)'),
    ('07_East_Side_CarPark_Day.jpg', 'day', '05', 'วิวไซต์รอบอาคาร', 'ด้านข้างฝั่งตะวันออกจากลานจอดรถ'),
    ('08_West_Gate_KMITL_Fight_Day.jpg', 'day', '08', 'วิวไซต์รอบอาคาร', 'ซุ้มประตู KMITL FIGHT ฝั่งตะวันตก (กลางวัน)'),
    ('09_West_Gate_Sunset.jpg', 'sunset', '08', 'วิวไซต์รอบอาคาร', 'ซุ้มประตู KMITL FIGHT ยามพระอาทิตย์ตก'),
    ('10_West_Side_Logo_Tower_Day.jpg', 'day', ((-60.0, -20.0, 10.0), (-18.0, 26.0, 20.5), 46), 'วิวไซต์รอบอาคาร', 'ด้านตะวันตกเฉียงใต้และผนังโลโก้ IT KMITL'),
    ('11_North_Rear_Facade_Day.jpg', 'day', ((-26.0, 78.0, 9.5), (16.0, 30.0, 14.5), 48), 'วิวไซต์รอบอาคาร', 'ด้านหลังอาคารฝั่งทิศเหนือ'),
    ('12_Chalong_Krung_Road_Sunset.jpg', 'sunset', '10', 'วิวไซต์รอบอาคาร', 'มุมจากถนนฉลองกรุงยามเย็น'),
    ('13_Undercroft_Hall_Day.jpg', 'day', '07', 'วิวไซต์รอบอาคาร', 'โถงใต้ถุนอาคารฝั่งตะวันตก'),

    # Group C: Aerial & Campus Overview
    ('14_Aerial_Campus_SE_Day.jpg', 'day', '02', 'มุมสูงและภาพรวมไซต์', 'มุมสูงทิศตะวันออกเฉียงใต้ (กลางวัน)'),
    ('15_Aerial_Campus_SE_Sunset.jpg', 'sunset', '02', 'มุมสูงและภาพรวมไซต์', 'มุมสูงทิศตะวันออกเฉียงใต้ (พระอาทิตย์ตก)'),
    ('16_Aerial_Campus_SE_Night.jpg', 'night', '02', 'มุมสูงและภาพรวมไซต์', 'มุมสูงทิศตะวันออกเฉียงใต้ (กลางคืน)'),
    ('17_Aerial_Back_NW_Gold.jpg', 'gold', ((-90.0, 112.0, 48.0), (26.0, 22.0, 10.0), 42), 'มุมสูงและภาพรวมไซต์', 'มุมสูงด้านหลัง เห็นแผงโซลาร์และโรงอาหาร (แดดทอง)'),
    ('18_Aerial_High_City_Gold.jpg', 'gold', '03', 'มุมสูงและภาพรวมไซต์', 'มุมสูงไกล เห็นสถาบันและเมืองรอบข้าง 1.7 กม.'),

    # Group D: Real Lobby Interior
    ('19_Lobby_Interior_Stairs_Day.jpg', 'day', '15', 'ภายในโถงทางเข้า', 'โถงทางเข้ามองไปทางบันไดและป้าย KMITL FIGHT (กลางวัน)'),
    ('20_Lobby_Interior_Stairs_Night.jpg', 'night', '15', 'ภายในโถงทางเข้า', 'โถงทางเข้าเปิดไฟ (กลางคืน)'),
    ('21_Lobby_Interior_Entrance_Day.jpg', 'day', '16', 'ภายในโถงทางเข้า', 'โถงทางเข้ามองย้อนไปทางประตูกระจกและป้าย IT KMITL'),

    # Group E: iT FOOD CENTER Canteen
    ('22_Canteen_Front_Day.jpg', 'day', '09', 'โรงอาหาร iT FOOD CENTER', 'ด้านหน้าโรงอาหารและป้าย iT FOOD CENTER (กลางวัน)'),
    ('23_Canteen_Front_Night.jpg', 'night', '09', 'โรงอาหาร iT FOOD CENTER', 'ด้านหน้าโรงอาหารเปิดไฟ (กลางคืน)'),
    ('24_Canteen_Side_SW_Day.jpg', 'day', '12', 'โรงอาหาร iT FOOD CENTER', 'มุมข้างโรงอาหารฝั่งตะวันตกเฉียงใต้'),
    ('25_Canteen_Interior_Hall_Day.jpg', 'day', '13', 'โรงอาหาร iT FOOD CENTER', 'ภายในโถงโรงอาหาร โต๊ะ 72 ตัว และระเบียงชั้น 2'),
    ('26_Canteen_Interior_Stalls_Day.jpg', 'day', '14', 'โรงอาหาร iT FOOD CENTER', 'แถวร้านค้าและเคาน์เตอร์ในโรงอาหาร'),
]


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    opts = {'out': DEFAULT_OUT, 'only': None, 'width': 1920, 'samples': 24}
    i = 0
    while i < len(argv):
        k = argv[i]
        if k == '--out':
            opts['out'] = os.path.abspath(argv[i + 1]); i += 2
        elif k == '--only':
            opts['only'] = set(argv[i + 1].split(',')); i += 2
        elif k == '--width':
            opts['width'] = int(argv[i + 1]); i += 2
        elif k == '--samples':
            opts['samples'] = int(argv[i + 1]); i += 2
        else:
            i += 1
    return opts


def make_cam(name, loc, aim, vfov):
    d = bpy.data.cameras.new(name)
    d.sensor_fit = 'VERTICAL'
    d.sensor_height = 24.0
    d.lens = 12.0 / math.tan(math.radians(vfov / 2.0))
    d.clip_start = 0.1 if loc[2] < 15.0 else 1.0
    d.clip_end = 20000.0
    o = bpy.data.objects.new(name, d)
    o.location = Vector(loc)
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def main():
    opts = parse_args()
    os.makedirs(opts['out'], exist_ok=True)
    w = opts['width']
    h = int(round(w * 9 / 16))

    scenes = {}
    for sc in bpy.data.scenes:
        key = sc.name.split()[-1].lower()
        scenes[key] = sc

    existing_cams = {}
    for o in bpy.data.objects:
        if o.type == 'CAMERA':
            existing_cams[o.name.split(' ')[0]] = o

    # Group shots by scene to minimize scene switching
    scene_order = ['day', 'gold', 'sunset', 'night']
    selected = [s for s in SHOTS if opts['only'] is None or s[0][:2] in opts['only']]
    t_all = time.time()

    for key in scene_order:
        batch = [s for s in selected if s[1] == key]
        if not batch:
            continue
        sc = scenes[key]
        bpy.context.window_manager.windows[0].scene = sc
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
        sc.render.resolution_x = w
        sc.render.resolution_y = h
        sc.render.resolution_percentage = 100
        sc.eevee.taa_render_samples = opts['samples']
        sc.render.image_settings.file_format = 'JPEG'
        sc.render.image_settings.quality = 93

        for fname, _, spec, _, _ in batch:
            if isinstance(spec, str):
                cam = existing_cams[spec]
                temp = None
            else:
                loc, aim, vfov = spec
                cam = make_cam('Album_' + fname[:2], loc, aim, vfov)
                sc.collection.objects.link(cam)
                temp = cam

            sc.camera = cam
            sc.render.filepath = os.path.join(opts['out'], fname)
            t0 = time.time()
            bpy.ops.render.render(write_still=True, scene=sc.name)
            print(f'ALBUM {fname} ({key}) {time.time() - t0:.1f}s', flush=True)

            if temp is not None:
                sc.collection.objects.unlink(temp)
                bpy.data.objects.remove(temp)

    # Save manifest JSON for contact sheet & HTML gallery generator
    manifest = [
        {'file': f, 'mood': m, 'category': cat, 'title': title}
        for f, m, _, cat, title in SHOTS
    ]
    with open(os.path.join(opts['out'], 'manifest.json'), 'w', encoding='utf-8') as fp:
        json.dump(manifest, fp, ensure_ascii=False, indent=2)

    print(f'ALBUM DONE: {len(selected)} shots in {time.time() - t_all:.1f}s -> {opts["out"]}', flush=True)


if __name__ == '__main__':
    main()
