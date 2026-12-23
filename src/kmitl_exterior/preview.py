"""Quick look at the model: builds the parts that are asked for and renders any camera. Never touches the real .blend.

  bash engine/blender/kmitl_exterior/preview.sh "--parts house,inside --sky night" lobby1_180,T08 T11
  (every camera list is one Blender, all lists run at the same time, preview.sh keeps the number of Blenders down)

  --parts a,b     house inside site street canteen plants town lamps (default: all)
  --sky           day gold sunset night          --w 1280       width of the picture
  --samples 16    EEVEE samples                  --pathtrace 64 use Cycles with that many samples
  --toon          simple plants and no fine parts, colours without AgX (no ink lines: use ./studio bg for those)
  --tag _x        added to the file name         --out folder   default: it_kmitl/private/preview (not in git)
  --cam  "name|(x,y,z)|(x,y,z)|angle"   extra camera in the frame of the .blend: place, looks at, vertical angle
  --camp "name|(x,y,z)|(x,y,z)|angle"   the same in the frame of the data files
  --save file     also keep the test model
  --set a.b=1     scene property for a test, for example --set cycles.caustics_reflective=0 (can be given several times)
  --check         with --pathtrace: list the materials whose pixels are not a number or far too bright (they ruin the denoiser)

Cameras: the names in CAMERAS of build.py, T01 to T22 (photos of the building, compare with private/matched/tour_01.jpg ...),
H_N, S_NE, O_W ... (photos of the canteen, compare with it_canteen/private/crops),
lobby1_0 to lobby1_315, lobby7_..., lobby8_... every 45 degrees (inside the lobby: _0 east, _90 north, _180 west, _270 south).
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
sys.dont_write_bytecode = True

import bpy                                                            # noqa: E402
from mathutils import Matrix, Vector                                 # noqa: E402
import assets, build, kit, mats, sky                                  # noqa: E402,E401

REFS = os.path.join(build.ROOT, 'data')
# solved places of the 360 pictures in the lobby (frame of the data files) and the direction of the middle of the picture
LOBBY = {'lobby1': (22.05, -10.57, 4.286), 'lobby7': (6.44, -8.21, 4.286), 'lobby8': (13.78, -9.92, 4.286)}


def camera(name, matrix, lens, size, sensor=36.0, fit='HORIZONTAL', start=.05):
    d = bpy.data.cameras.new(name)
    d.sensor_fit, d.lens, d.clip_start, d.clip_end = fit, lens, start, 20000
    d.sensor_width, d.sensor_height = (sensor, 24) if fit == 'HORIZONTAL' else (36, sensor)
    o = bpy.data.objects.new(name, d)
    o.matrix_world = matrix
    bpy.context.scene.collection.objects.link(o)
    return o, size


def aimed(name, at, aim, angle, size=(16, 9), start=.05):
    turn = (Vector(aim)-Vector(at)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    return camera(name, Matrix.Translation(at) @ turn, 12/math.tan(math.radians(angle/2)), size, 24.0, 'VERTICAL', start)


def cameras(opts):
    out = {k: aimed(k, a, b, f, start=.1 if a[2] < 15 else 1.0) for k, (_, a, b, f) in build.CAMERAS.items()}
    for path in (os.path.join(build.DATA, 'cameras.json'), os.path.join(REFS, 'it_canteen', 'data', 'cameras.json')):
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                for q in json.load(f)['photos']:
                    m = Matrix.Translation(kit.SHIFT) @ Matrix(q['blender']['matrix_world'])
                    out[q['id']] = camera(q['id'], m, q['blender']['lens_mm'], q.get('undistorted_size', q['size']))
    for k, at in LOBBY.items():
        for a in range(0, 360, 45):
            c = Vector(at)+Vector(kit.SHIFT)
            out[f'{k}_{a}'] = aimed(f'{k}_{a}', c, c+Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), .08)), 74, (4, 3))
    for key, shift in (('--cam', (0, 0, 0)), ('--camp', kit.SHIFT)):
        for t in opts(key, many=True):
            n, a, b, f = t.split('|')
            a, b = (tuple(float(v)+s for v, s in zip(q.strip(' ()').split(','), shift)) for q in (a, b))
            out[n] = aimed(n, a, b, float(f))
    return out


def broken(s, path):
    """Materials behind pixels that are infinite, not a number or brighter than any lamp."""
    import numpy as np
    from collections import Counter
    im = bpy.data.images.load(path)
    w, h = im.size
    px = np.empty(w*h*4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3]
    for title, bad in (('not a number', ~np.isfinite(px).all(-1)), ('over 200', (np.nan_to_num(px, posinf=0, neginf=0) > 200).any(-1)), ('negative', (np.nan_to_num(px) < -1e-4).any(-1))):
        ys, xs = np.nonzero(bad)
        c, seen, deps = s.camera, Counter(), bpy.context.evaluated_depsgraph_get()
        tr, br, bl, tl = c.data.view_frame(scene=s)
        for k in np.random.default_rng(1).permutation(len(xs))[:400]:
            u, v = (xs[k]+.5)/w, (ys[k]+.5)/h
            d = bl+(br-bl)*float(u)+(tl-bl)*float(v)
            hit, _, _, i, o, _ = s.ray_cast(deps, c.matrix_world.translation, (c.matrix_world.to_3x3() @ d).normalized())
            seen[f'{o.name} / {o.data.materials[o.data.polygons[i].material_index].name}' if hit and o.data.materials else 'sky'] += 1
        print(f'NOTE {title}: {len(xs)} of {w*h} pixels', seen.most_common(12), flush=True)


def main():
    a = sys.argv[sys.argv.index('--')+1:]

    def opts(key, default=None, many=False):
        found = [a[i+1] for i, k in enumerate(a[:-1]) if k == key]
        return found if many else (found[0] if found else default)
    t = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats.TEX, skies = assets.fetch()
    parts = opts('--parts', ','.join(build.PARTS)).split(',')
    top = build.model(parts)
    s = bpy.context.scene
    if top.name not in s.collection.children:
        s.collection.children.link(top)
    if 'site' not in parts:
        g = kit.Geo()
        g.box(-400, -400, -.1, 400, 400, 0, 'lawn')
        g.build('Preview ground', 'Site')
    key, toon = opts('--sky', 'day'), '--toon' in a
    s.world = sky.make_world(key, skies)
    v = s.view_layers[0]
    for name, hide in ((build.SIMPLE, not toon), ('Plants', toon), (build.NIGHT, key in ('day', 'gold'))):
        c = build.layer(v, name)
        if c:
            c.exclude = hide
    e, r = s.eevee, s.render
    r.engine, e.taa_render_samples, e.use_raytracing, e.shadow_pool_size = 'BLENDER_EEVEE_NEXT', int(opts('--samples', 16)), True, '1024'
    if opts('--pathtrace'):
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type = 'METAL'
        p.get_devices()
        for d in p.devices:
            d.use = True
        r.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = 'CYCLES', 'GPU', int(opts('--pathtrace')), True
        s.cycles.sample_clamp_direct = 40.0
    s.view_settings.view_transform, s.view_settings.look = ('Standard', 'None') if toon else ('AgX', 'AgX - Punchy')
    s.view_settings.exposure = 0 if toon else s.world['exposure']
    for t2 in opts('--set', many=True):
        path, value = t2.split('=')
        *where, last = path.split('.')
        target = s
        for w in where:
            target = getattr(target, w)
        old = getattr(target, last)
        setattr(target, last, value if isinstance(old, str) else type(old)(float(value)))
    print(f'MODEL {len(bpy.data.objects)} objects, {sum(len(m.polygons) for m in bpy.data.meshes)} faces in {len(bpy.data.meshes)} meshes, {time.time()-t:.1f} s', flush=True)
    if opts('--save'):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opts('--save')), compress=True)
    folder = os.path.abspath(opts('--out', os.path.join(REFS, 'it_kmitl', 'private', 'preview')))
    os.makedirs(folder, exist_ok=True)
    known, width = cameras(opts), int(opts('--w', 1280))
    r.image_settings.file_format, r.image_settings.quality, r.resolution_percentage = 'JPEG', 92, 100
    for n in opts('--cams', '').split(','):
        if n not in known:
            print('RENDER unknown camera', n, 'of', ' '.join(known))
            continue
        s.camera, size = known[n]
        r.resolution_x, r.resolution_y = width, round(width*size[1]/size[0])
        r.filepath = os.path.join(folder, f'{n}_{key}{opts("--tag", "")}.jpg')
        if '--check' in a:
            s.cycles.use_denoising, s.cycles.use_adaptive_sampling, r.image_settings.file_format, r.filepath = False, False, 'OPEN_EXR', r.filepath[:-4]+'.exr'
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f'RENDER {r.filepath} {time.time()-t:.1f} s', flush=True)
        if '--check' in a:
            broken(s, r.filepath)


main()
