"""Builds models/kmitl_exterior.blend: the KMITL School of IT with its site, campus and town.

  ./map build
  blender -b --factory-startup -P src/kmitl_exterior/build.py -- [--out file.blend] [--no-pack]

The file holds four scenes (day, gold, sunset, night) that share everything except sky, lamps and exposure. The collection
`kmitl_exterior` is what external story engines append. Measurements come from data/it_kmitl/data and data/it_canteen/data.
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.dirname(HERE)]

import bpy                                                                          # noqa: E402
from mathutils import Matrix, Vector                                               # noqa: E402
import assets, grounds, house, kit, lamps, mats, plants, sky, street, town          # noqa: E402,E401

DATA = os.path.join(ROOT, 'data', 'it_kmitl', 'data')
MODELS = os.path.join(ROOT, 'models')
FONTS = os.path.join(ROOT, 'assets', 'fonts', 'Kanit')
CANTEEN = os.path.join(ROOT, 'data', 'it_canteen', 'data')
NAME, SIMPLE, NIGHT = 'kmitl_exterior', 'Plants for the toon look', 'Night lights'
PARTS = ('house', 'inside', 'site', 'street', 'canteen', 'plants', 'town', 'lamps')
SCENES = (('KMITL 1 Day', 'day'), ('KMITL 2 Gold', 'gold'), ('KMITL 3 Sunset', 'sunset'), ('KMITL 4 Night', 'night'))
# name: (label, place, looks at, vertical angle), in the frame of the .blend. The story engine uses the same table.
CAMERAS = {
    'wide': ('01 Overview', (104, -116, 42), (22, 2, 13), 40),
    'aerialOut': ('02 Aerial south-east', (104, -116, 42), (22, 2, 13), 40),
    'aerialGold': ('03 High aerial', (370, -460, 235), (10, 28, 0), 42),
    'frontLawn': ('04 Front lawn', (52, -22, 1.75), (30, -3, 10), 60),
    'eastLotLow': ('05 East car park', (97, -6.3, .75), (50, -2.2, 10.2), 50),
    'entrancePortal': ('06 Entrance', (65.5, -4.2, 1.75), (38, -3.5, 4.8), 52),
    'undercroft': ('07 Hall under the building', (-26.7, -7.3, 2.3), (-.7, 14.7, 2.2), 56),
    'westGate': ('08 West gate', (-47.7, -32.3, 1.6), (-46.7, 24.7, 6), 54),
    'canteenPlaza': ('09 Canteen front', (72.8, 39.2, 1.7), (91.3, 35.2, 4.3), 58),
    'chalongKrung': ('10 Chalong Krung Road', (62, -39.2, 1.6), (-60, -36, 6.2), 50),
    'canteenEntrance': ('11 Canteen entrance', (80.3, 35.6, 1.7), (93.3, 35.6, 3.6), 66),
    'canteenSide': ('12 Canteen from the south-west', (69.3, 5.7, 1.7), (95.3, 32.7, 5), 44),
    'canteenHall': ('13 Canteen hall', (95.5, 23.3, 2.9), (106.8, 37.2, 3.6), 78),
    'canteenStalls': ('14 Canteen stalls', (102.7, 35.3, 2.75), (102.9, 40.7, 2.6), 74),
    'lobby': ('15 Lobby towards the stairs', (31.35, 4.13, 4.286), (11.35, 4.13, 5.886), 74),
    'lobbyEast': ('16 Lobby towards the entrance', (18.3, 5.7, 4.45), (35.3, 4.7, 4.9), 68),
}


def load(name):
    with open(os.path.join(DATA, name), encoding='utf-8') as f:
        return json.load(f)


def model(parts=PARTS):
    """All geometry, inside one collection per subject. preview.py leaves parts out to be quick; the order must stay."""
    top = kit.col(NAME)
    for k in ('Building', 'Site', 'Plants', 'Cars', 'Surroundings', NIGHT, SIMPLE):
        kit.col(k, top)
    B, site, wide, near = (load(n) for n in ('building.json', 'site.json', 'surroundings_wide.json', 'surroundings_traced.json'))
    text = lambda *a, **k: house.lettering(*a, fonts=FONTS, **k)
    if 'house' in parts:
        house.build(B, FONTS)
    if 'inside' in parts:
        import interior
        interior.build(B, text)
    plan = grounds.Plan()
    if 'town' in parts:
        town.ground(plan, wide, near)
    else:
        plan.add([(9000*math.cos(math.pi*i/32), 9000*math.sin(math.pi*i/32)) for i in range(64)], 'farland', 0.0, None, 'Country')
    made = grounds.build(site, B, plan, os.path.join(FONTS, 'Kanit-SemiBold.ttf')) if 'site' in parts else {}
    far = street.build(site, B, plan, text) if 'street' in parts or 'town' in parts else None
    if 'canteen' in parts:
        import canteen
        canteen.build(site, B, plan, text)
    trees = None
    if 'plants' in parts or 'town' in parts:
        lawns = [o for k, o in made.items() if 'Lawn' in k]+[o for o in bpy.data.objects if o.name.startswith('Lawn slope')]
        trees = plants.build(site, plan, lawns)
    if 'town' in parts:
        print('town', town.build(wide, near, plan, text, far, trees))
    if 'lamps' in parts:
        lamps.build(site, plan)
    return top


def cameras():
    """Presets of the story engine first, then the photo positions that were solved for the measurements."""
    c = bpy.data.collections.new('Cameras')
    out = {}
    for key, (label, at, aim, fov) in CAMERAS.items():
        if key == 'wide':
            continue
        d = bpy.data.cameras.new(label)
        d.sensor_fit, d.sensor_height, d.lens = 'VERTICAL', 24, 12/math.tan(math.radians(fov/2))
        o = bpy.data.objects.new(label, d)
        o.location, o.rotation_euler = at, (Vector(aim)-Vector(at)).to_track_quat('-Z', 'Y').to_euler()
        out[key] = o
    for q in load('cameras.json')['photos']:
        if q['id'].startswith('T'):
            d = bpy.data.cameras.new('Photo '+q['id'])
            d.sensor_fit, d.sensor_width, d.lens = 'HORIZONTAL', 36, q['blender']['lens_mm']
            o = bpy.data.objects.new('Photo '+q['id'], d)
            o.matrix_world = Matrix.Translation(kit.SHIFT) @ Matrix(q['blender']['matrix_world'])
            out[q['id']] = o
    for o in out.values():
        o.data.clip_start, o.data.clip_end, o.data.display_size = .1 if o.location.z < 15 else 1.0, 20000, 1.5
        c.objects.link(o)
    return c, out


def layer(view_layer, name):
    todo = [view_layer.layer_collection]
    while todo:
        c = todo.pop()
        if c.name == name:
            return c
        todo += c.children


def scene(title, key, top, cams, cam, skies):
    s = bpy.data.scenes.new(title)
    s.collection.children.link(top)
    s.collection.children.link(cams)
    s.camera, s.world = cam, sky.make_world(key, skies)
    v = s.view_layers[0]
    layer(v, SIMPLE).exclude = True
    layer(v, NIGHT).exclude = key in ('day', 'gold')
    r, e, c = s.render, s.eevee, s.cycles
    r.engine, r.fps, r.film_transparent = 'BLENDER_EEVEE_NEXT', 24, False
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
    r.filepath = '//renders/'+title.lower().replace(' ', '_')+'_'
    r.image_settings.file_format = 'PNG'
    e.taa_render_samples, e.taa_samples, e.use_raytracing, e.use_shadows = 64, 16, True, True
    e.shadow_pool_size, e.gi_irradiance_pool_size = '1024', '64'
    c.samples, c.preview_samples, c.use_denoising, c.device, c.use_adaptive_sampling = 192, 32, True, 'GPU', True
    c.sample_clamp_direct = 40.0                              # panes that mirror the sun would blind the denoiser
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'AgX', 'AgX - Punchy', s.world['exposure']
    s.unit_settings.system = 'METRIC'
    s['note'] = 'Switch scene for another sky. Render engine: EEVEE, or Cycles for the best light.'
    return s


def tidy(first):
    """Remove the start scene, unused data and paths of this computer. Show the camera view when the file is opened."""
    for s in list(bpy.data.scenes):
        if not s.name.startswith('KMITL'):
            bpy.data.scenes.remove(s)
    bpy.context.window_manager.windows[0].scene = first
    for f in list(bpy.data.fonts):
        bpy.data.fonts.remove(f)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    for sc in bpy.data.screens:
        for a in sc.areas:
            if a.type == 'VIEW_3D':
                p = a.spaces[0]
                p.clip_start, p.clip_end, p.shading.type = .1, 20000, 'SOLID'
                p.shading.color_type, p.shading.use_scene_world, p.shading.use_scene_lights = 'MATERIAL', True, True
                p.overlay.show_relationship_lines = p.overlay.show_floor = p.overlay.show_axis_x = p.overlay.show_axis_y = False
                p.region_3d.view_perspective = 'CAMERA'


def notes():
    t = bpy.data.texts.new('READ ME')
    with open(os.path.join(HERE, 'README.txt'), encoding='utf-8') as f:
        t.write(f.read())


def presets():
    """Camera table (models/cameras.json) for external engines such as ai-video-generator."""
    path = os.path.join(MODELS, 'cameras.json')
    db = {}
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            db = json.load(f)
    db[NAME] = {'title': 'KMITL School of IT with campus and town (built by it-kmitl-3d-map)', 'source': 'src/kmitl_exterior/build.py',
                'views': {k: {'loc': list(a), 'target': list(b), 'fov': f} for k, (_, a, b, f) in CAMERAS.items()}}
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(db, f, indent=2, ensure_ascii=False)


def main():
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    out = os.path.abspath(a[a.index('--out')+1]) if '--out' in a else os.path.join(MODELS, NAME+'.blend')
    t = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0        # no .blend1 of 160 MB beside the file
    mats.TEX, skies = assets.fetch()
    top = model()
    cams, cam = cameras()
    made = [scene(*q, top, cams, cam['aerialOut'], skies) for q in SCENES]
    notes()
    tidy(made[0])
    if '--no-pack' not in a:
        bpy.ops.file.pack_all()
        for im in bpy.data.images:
            if im.packed_file:
                im.filepath_raw = '//cc0/'+os.path.basename(im.filepath_raw)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=False)
    if os.path.dirname(out) == MODELS:
        presets()
    print(f'{NAME}: {len(bpy.data.objects)} objects, {sum(len(m.polygons) for m in bpy.data.meshes)} faces in {len(bpy.data.meshes)} meshes, {len(bpy.data.materials)} materials, '
          f'{os.path.getsize(out)/1e6:.0f} MB, {time.time()-t:.0f} s: {os.path.relpath(out, ROOT)}')


if __name__ == '__main__':
    main()
