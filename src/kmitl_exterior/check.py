"""Checks a finished kmitl_exterior .blend without changing it. Prints OK, BAD or NOTE lines.

  bash engine/blender/kmitl_exterior/bl.sh -b shared/blender/models/kmitl_exterior.blend --python-exit-code 1 -P engine/blender/kmitl_exterior/check.py

1. four scenes with camera, sky and the collections the engine needs   2. every picture packed, no path of this computer
3. objects without material, empty meshes, names                       4. surfaces that lie closer than 3 cm in front of each other
"""
import bpy
import math
import os
import sys
from collections import defaultdict

import numpy as np

SCENES = ('KMITL 1 Day', 'KMITL 2 Gold', 'KMITL 3 Sunset', 'KMITL 4 Night')
PARTS = {'Building', 'Canteen', 'Site', 'Plants', 'Cars', 'Surroundings', 'Night lights', 'Plants for the toon look'}
SKIP = {'Plants', 'Plants for the toon look', 'Far trees', 'Cars', 'Traffic', 'Town'}         # leaves and copies: not worth the time
GAP, SAME, SMALL = .03, .0004, .02                    # closer than this is a risk, same plane, faces under this area (m2) are left out
bad = 0


def say(ok, text):
    global bad
    bad += not ok
    print('OK  ' if ok else 'BAD ', text, flush=True)


def scenes():
    names = [s.name for s in bpy.data.scenes]
    say(sorted(names) == sorted(SCENES), f'scenes: {names}')
    for s in bpy.data.scenes:
        tops = [c.name for c in s.collection.children]
        say('kmitl_exterior' in tops and 'Cameras' in tops, f'{s.name}: collections {tops}')
        say(bool(s.camera and s.world and s.world.get('mood')), f'{s.name}: camera {s.camera and s.camera.name}, sky {s.world and s.world.name}, exposure {s.view_settings.exposure:.2f}, engine {s.render.engine}')
    have = {c.name for c in bpy.data.collections['kmitl_exterior'].children}
    say(PARTS <= have, f'parts: missing {sorted(PARTS-have)}, extra {sorted(have-PARTS)}')


def files():
    loose = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]
    say(not loose, f'{len(bpy.data.images)} pictures, not packed: {loose}')
    home = os.path.expanduser('~')
    paths = [(kind, d.name, d.filepath) for kind in ('images', 'libraries', 'fonts', 'sounds', 'movieclips', 'cache_files') for d in getattr(bpy.data, kind) if getattr(d, 'filepath', '')]
    paths += [('scenes', s.name, s.render.filepath) for s in bpy.data.scenes]
    paths += [('texts', t.name, line.body) for t in bpy.data.texts for line in t.lines if '/' in line.body]
    wrong = [p for p in paths if home in p[2] or p[2].startswith(('/private', '/tmp', '/var', '/Users')) or (p[0] not in ('texts',) and not p[2].startswith('//') and p[2] != '<builtin>')]
    say(not wrong, f'{len(paths)} paths, not relative: {wrong[:5]}')
    say(not bpy.data.libraries, f'linked libraries: {[q.filepath for q in bpy.data.libraries]}')


def objects():
    top = bpy.data.collections['kmitl_exterior']
    meshes = [o for o in top.all_objects if o.type == 'MESH']
    none = [o.name for o in meshes if (not o.data.materials or any(m is None for m in o.data.materials)) and not o.modifiers]
    say(not none, f'{len(meshes)} mesh objects, without material: {none[:8]}')
    empty = [o.name for o in meshes if not o.data.polygons and not o.data.edges and not o.modifiers]
    say(not empty, f'empty meshes: {empty[:8]}')
    nan = [m.name for m in bpy.data.meshes if len(m.vertices) and not np.isfinite(np.array([v for v in m.vertices[0].co]+[c for b in (m.vertices[-1].co,) for c in b])).all()]
    say(not nan, f'broken coordinates: {nan[:5]}')
    print('NOTE', len(bpy.data.objects), 'objects,', sum(len(m.polygons) for m in bpy.data.meshes), 'faces in', len(bpy.data.meshes), 'meshes,', len([o for o in top.all_objects if o.type == 'LIGHT']), 'lamps,', len(bpy.data.materials), 'materials')


def inside(poly, p):
    x, y = poly[:, 0], poly[:, 1]
    x2, y2 = np.roll(x, -1), np.roll(y, -1)
    cross = (y > p[1]) != (y2 > p[1])
    with np.errstate(divide='ignore', invalid='ignore'):
        at = x+(p[1]-y)*(x2-x)/(y2-y)
    return bool((cross & (p[0] < at)).sum() % 2)


def surfaces():
    """Pairs of faces that look the same way and lie in front of each other with less than GAP between them."""
    def walk(c):
        if c.name.split('.')[0] in SKIP:
            return
        yield from c.objects
        for k in c.children:
            yield from walk(k)
    P, N, D, who, verts = [], [], [], [], []
    for o in walk(bpy.data.collections['kmitl_exterior']):
        if o.type != 'MESH' or not len(o.data.polygons):
            continue
        me, M = o.data, np.array(o.matrix_world)
        n = len(me.polygons)
        area, nor, idx = np.empty(n, np.float32), np.empty(n*3, np.float32), np.empty(n, np.int32)
        me.polygons.foreach_get('area', area)
        me.polygons.foreach_get('normal', nor)
        me.polygons.foreach_get('material_index', idx)
        co = np.empty(len(me.vertices)*3, np.float32)
        me.vertices.foreach_get('co', co)
        start, corner = np.empty(n, np.int32), np.empty(len(me.loops), np.int32)
        me.polygons.foreach_get('loop_start', start)
        me.loops.foreach_get('vertex_index', corner)
        end = np.r_[start[1:], len(corner)]
        with np.errstate(all='ignore'):                         # the matrix library of macOS warns without a reason
            co = co.reshape(-1, 3) @ M[:3, :3].T+M[:3, 3]
            nor = nor.reshape(-1, 3) @ np.linalg.inv(M[:3, :3])
            nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
        for f in np.nonzero(area > SMALL)[0]:
            v = co[corner[start[f]:end[f]]]
            P.append(v)
            N.append(nor[f])
            D.append(float(nor[f] @ v[0]))
            who.append((o.name, me.materials[idx[f]].name if me.materials else '-', float(area[f])))
    N, D = np.array(N), np.array(D)
    cells = defaultdict(list)
    for i, (n, d) in enumerate(zip(np.round(N*50).astype(int), D)):
        cells[(*n, int(d//.25))].append(i)
    found = defaultdict(lambda: [0, 0.0, None, 9.0])
    for key, ids in cells.items():
        ids = ids+[j for j in cells.get((*key[:3], key[3]+1), []) if D[j]-(key[3]+1)*.25 < GAP]
        if len({who[i][1] for i in ids}) < 2:                   # the same paint on both cannot flicker
            continue
        n = N[ids[0]]
        a = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        flat = [np.stack([P[i] @ a, P[i] @ b], -1) for i in ids]
        lo, hi = np.array([q.min(0) for q in flat]), np.array([q.max(0) for q in flat])
        order = np.argsort(lo[:, 0])
        d = D[ids]
        for s, i in enumerate(order):
            for j in order[s+1:]:
                if lo[j, 0] > hi[i, 0]-.01:
                    break
                if who[ids[i]][1] == who[ids[j]][1] or lo[j, 1] > hi[i, 1]-.01 or hi[j, 1] < lo[i, 1]+.01 or abs(d[i]-d[j]) > GAP:
                    continue
                p, q = who[ids[i]], who[ids[j]]
                small, big = (i, j) if p[2] < q[2] else (j, i)
                c = flat[small].mean(0)
                tests = [c]+[c+(v-c)*.6 for v in flat[small][:6]]
                hits = sum(inside(flat[small], t) and inside(flat[big], t) for t in tests)
                if hits < 2:
                    continue
                e = found[tuple(sorted((f'{p[0]} [{p[1][6:]}]', f'{q[0]} [{q[1][6:]}]')))]
                e[0] += 1
                e[1] += min(p[2], q[2])*hits/len(tests)
                if abs(d[i]-d[j]) < e[3]:
                    e[3], e[2] = float(abs(d[i]-d[j])), (*(round(float(v), 2) for v in P[ids[small]].mean(0)), 'facing', *(round(float(v), 1)+0.0 for v in n))
    same = {k: v for k, v in found.items() if v[3] < SAME}
    say(not same, f'{len(same)} pairs of different surfaces in the same plane')
    for k, v in sorted(same.items(), key=lambda q: -q[1][1])[:25]:
        print(f'     {v[1]:7.2f} m2, {v[0]:4d} faces, at {v[2]}: {k[0]}  |  {k[1]}')
    close = {k: v for k, v in found.items() if v[3] >= SAME}
    print(f'NOTE {len(close)} pairs closer than {GAP*100:.0f} cm')
    for k, v in sorted(close.items(), key=lambda q: -q[1][1])[:25]:
        print(f'     {v[1]:7.2f} m2, {v[0]:4d} faces, {v[3]*1000:4.1f} mm apart, at {v[2]}: {k[0]}  |  {k[1]}')


scenes()
files()
objects()
surfaces()
print(f'RESULT {bad} problems')
