"""Build a measured blockout of the KMITL School of IT building from ../data/*.json.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_reference.py -- \
        [--save it_kmitl_reference.blend] [--render DIR] [--scale 50] [--only CAM_H,ORTHO_TOP]

The result is a reference to model against, not a finished asset. All numbers come from building.json:
edit the data and run again. Cameras named CAM_* look exactly like the photo or panorama crop behind them.
"""
import bmesh
import bpy
import json
import math
import os
import sys
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PACK, '..', '..', '..'))
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []


def opt(key, default=None):
    return argv[argv.index(key)+1] if key in argv else default


def load(name, default=None):
    path = os.path.join(PACK, 'data', name)
    if not os.path.exists(path) and default is not None:
        return default
    with open(path, encoding='utf-8') as f:
        return json.load(f)


B, CAMS, MATS = load('building.json'), load('cameras.json'), load('materials.json')
PART = {p['id']: p for p in B['parts']+B['voids']}
DET = {d['id']: d for d in B['details']}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

# ------------------------------------------------------------------ helpers
COL, MAT = {}, {}


def col(name):
    if name not in COL:
        COL[name] = bpy.data.collections.new(name)
        scene.collection.children.link(COL[name])
    return COL[name]


def linear(h):
    rgb = (int(h[i:i+2], 16)/255 for i in (1, 3, 5))
    return [(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for c in rgb]+[1]


for m in MATS['materials']:
    t = bpy.data.materials.new('IT_'+m['id'])
    t.use_nodes = True
    node = t.node_tree.nodes['Principled BSDF']
    node.inputs['Base Color'].default_value = t.diffuse_color = linear(m['base_color'])
    node.inputs['Roughness'].default_value = m['roughness']
    node.inputs['Metallic'].default_value = m['metallic']
    MAT[m['id']] = t


def mesh(name, verts, faces, mat, where):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.materials.append(MAT[mat])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    col(where).objects.link(o)
    return o


def prism(name, poly, z0, z1, mat='wall_white', where='IT_massing', top=None):
    """Upright solid over a plan polygon. top: optional roof height as a function of (x, y)."""
    n = len(poly)
    v = [(x, y, z0) for x, y in poly]+[(x, y, top(x, y) if top else z1) for x, y in poly]
    f = [list(range(n))[::-1], list(range(n, 2*n))]+[[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)]
    return mesh(name, v, f, mat, where)


def box(name, x0, y0, z0, x1, y1, z1, mat, where):
    return prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, where)


def extrude_x(name, profile, x0, x1, mat, where):
    """Solid with a (y, z) outline, stretched from x0 to x1."""
    n = len(profile)
    v = [(x, y, z) for x in (x0, x1) for y, z in profile]
    f = [list(range(n)), list(range(n, 2*n))[::-1]]+[[j, (j+1) % n, n+(j+1) % n, n+j] for j in range(n)]
    return mesh(name, v, f, mat, where)


def offset(path, d):
    """Plan line shifted by d to its left."""
    out = []
    for i in range(len(path)):
        a, b = path[max(i-1, 0)], path[min(i+1, len(path)-1)]
        n = math.hypot(b[0]-a[0], b[1]-a[1])
        out.append((path[i][0]-(b[1]-a[1])/n*d, path[i][1]+(b[0]-a[0])/n*d))
    return out


def ribbon(name, path, z0, z1, thick, mat, where):
    """Wall that follows a plan line. Its thickness grows to the left of the line, to the right when negative."""
    return prism(name, [tuple(p) for p in path]+offset(path, thick)[::-1], z0, z1, mat, where)


def cyl(name, x, y, z0, z1, r, mat, where, n=32):
    ring = [(x+r*math.cos(2*math.pi*i/n), y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
    return prism(name, ring, z0, z1, mat, where)


def bounds(poly):
    xs, ys = [q[0] for q in poly], [q[1] for q in poly]
    return min(xs), min(ys), max(xs), max(ys)


def on_plane(name, pl, a0, a1, z0, z1, d0, d1, mat, where):
    """Box on a facade plane. a = position along the wall, d = distance out of the wall."""
    s = 1 if pl['outward'][0] == '+' else -1
    p, q = sorted((pl['value']+s*d0, pl['value']+s*d1))
    if pl['axis'] == 'x':
        return box(name, p, a0, z0, q, a1, z1, mat, where)
    return box(name, a0, p, z0, a1, q, z1, mat, where)


def along(path, step, start=0.0):
    """Points every `step` metres along a plan line."""
    out, need = [], start
    for a, b in zip(path, path[1:]):
        length = math.hypot(b[0]-a[0], b[1]-a[1])
        while need <= length:
            out.append((a[0]+(b[0]-a[0])*need/length, a[1]+(b[1]-a[1])*need/length))
            need += step
        need -= length
    return out


def text(name, s, mat, loc, rot, width, height, where, font='Kanit-Medium.ttf'):
    """Lettering that fits a width and the height of a plain letter. loc is the middle of the base line."""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.extrude, cu.align_x = .03, 'CENTER'
    path = os.path.join(REPO, 'shared', 'fonts', 'Kanit', font)
    if os.path.exists(path):
        cu.font = bpy.data.fonts.load(path, check_existing=True)
    cu.materials.append(MAT[mat])
    o = bpy.data.objects.new(name, cu)
    col(where).objects.link(o)
    cu.body = 'ค' if '\u0e00' < s[0] < '\u0e7f' else 'H'  # plain letter, without marks above or below
    bpy.context.view_layer.update()
    plain = o.dimensions.y
    cu.body = s
    bpy.context.view_layer.update()
    o.scale = (width/max(o.dimensions.x, .01), height/max(plain, .01), 1)
    o.location, o.rotation_euler = loc, rot
    return o


def tube(name, points, diameter, mat, where):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', diameter/2, 3, True
    sp = cu.splines.new('POLY')
    sp.points.add(len(points)-1)
    for q, w in zip(sp.points, points):
        q.co = (*w, 1)
    cu.materials.append(MAT[mat])
    o = bpy.data.objects.new(name, cu)
    col(where).objects.link(o)
    return o


def boxes(ident, where, mat):
    for i, b in enumerate(DET[ident]['boxes']):
        prism(f'{ident}_{i+1}', b['polygon'], *b['z'], b.get('material', mat), where)


# ------------------------------------------------------------------ massing
MASS = 'IT_massing'
court = next(f for f in B['facades'] if f['id'] == 'S_courtyard')
RECESS = court['windows'][0]['recess']                   # the courtyard windows sit this deep in the wall
for p in B['parts']:
    if p['id'] not in ('north_bar', 'auditorium_hall'):
        top = p['z1']-(.05 if p['id'] == 'south_bay' else 0)  # the glass ends inside the cap slab of the bay
        prism(p['id'], p['polygon'], p['z0'], top, p.get('material', 'wall_white'))

# north bar: open plant well at the north-west, window recess on the courtyard side
p = PART['north_bar']
nx0, ny0, nx1, ny1 = bounds(p['polygon'])
wx0, wy0, wx1, wy1 = bounds(PART['nw_plant_well']['polygon'])
z0, zw, z1, yi = p['z0'], PART['nw_plant_well']['z0'], p['z1'], ny0+RECESS
box('north_bar', nx0, yi, z0, nx1, ny1, zw, 'wall_white', MASS)
box('north_bar_top_east', wx1, yi, zw, nx1, ny1, z1, 'wall_white', MASS)
box('north_bar_top_south', nx0, yi, zw, wx1, wy0, z1, 'wall_white', MASS)
frame = DET['nw_frame']
(wa, wb), (ba, bb) = frame['west_return_y'], frame['beam']
box('north_bar_top_west', nx0, wy0, zw, wx0, wa, bb, 'wall_white', MASS)
box('north_bar_top_west_beam', nx0, wa, ba, wx0, wb, bb, 'wall_white', MASS)
glazed = [w['along'] for w in court['windows']]
hx0, hx1 = min(a for a, _ in glazed), max(b for _, b in glazed)
box('courtyard_skin_west', nx0, ny0, z0, hx0, yi, z1, 'wall_white', MASS)
box('courtyard_skin_east', hx1, ny0, z0, nx1, yi, z1, 'wall_white', MASS)
rows = [(z0, z0)]+sorted({tuple(w['z']) for w in court['windows']})+[(z1, z1)]
for a, b in zip(rows, rows[1:]):
    if b[0]-a[1] > .45:                                  # the smaller gaps are closed by the projecting slabs
        box(f'courtyard_skin_z{a[1]:.1f}', hx0, ny0, a[1], hx1, yi, b[0], 'wall_white', MASS)

p = PART['auditorium_hall']
(xa, za), (xb, zb) = p['roof_slope']['at']
prism('auditorium_hall', p['polygon'], 0, 0, p['material'], top=lambda x, y: za+(zb-za)*(x-xa)/(xb-xa))
x0, y0, x1, y1 = bounds(p['polygon'])
box('auditorium_base', x0-.03, y0-.03, 0, x1-.5, y1+.03, p['base']['z'], p['base']['material'], MASS)

# ------------------------------------------------------------------ parking level under the building
G, g = B['ground_level'], 'IT_ground_level'
prism('parking_floor', G['floor']['polygon'], 0, G['floor']['z'], 'concrete_floor', g)
for q in G['solids']:
    prism(q['id'], q['polygon'], 0, G['ceiling'], 'wall_white', g)
for i, q in enumerate(G['piers']):
    prism(f'parking_wall_{i+1}', q['polygon'], *q['z'], 'wall_white', g)
k = G['columns']
sx, sy = k['size'][0]/2, k['size'][1]/2
for x in k['x']:
    for y in k['y']:
        box(f'parking_column_{x}_{y}', x-sx, y-sy, k['z'][0], x+sx, y+sy, k['z'][1], 'wall_white', g)
        box(f'parking_dado_{x}_{y}', x-sx-.03, y-sy-.03, k['z'][0], x+sx+.03, y+sy+.03, k['z'][0]+1.3, 'paint_blue_grey', g)
pl, q = G['entrance']['plane'], G['entrance']['glass']
on_plane('entrance_glass', pl, *q['along'], *q['z'], 0, .06, 'glass_lobby', g)
on_plane('entrance_transom', pl, *q['along'], q['transom']-.04, q['transom']+.04, .06, .1, 'mullion', g)
for y in q['mullions']:
    on_plane(f'entrance_mullion_{y}', pl, y-.04, y+.04, *q['z'], .06, .1, 'mullion', g)
q = G['entrance']['sign']
on_plane('entrance_sign_panel', pl, *q['along'], *q['z'], 0, .08, q['material'], g)
for i, s in enumerate(q['text']):
    text(f'entrance_sign_{i+1}', s['text'], q['letters'], (pl['value']-.1, sum(s['along'])/2, s['z'][0]), (math.pi/2, 0, -math.pi/2),
         s['along'][1]-s['along'][0], s['z'][1]-s['z'][0], g)

# ------------------------------------------------------------------ facades
WIN, SLAB, JOINT = 'IT_windows', 'IT_slabs', 'IT_joints'


def window(f, i, w):
    pl, face = f['plane'], .03-w.get('recess', 0)
    a0, a1, z0, z1 = *w['along'], *w['z']
    nm = f"{f['id']}_{w.get('kind', 'win').split()[0]}{i}_f{w.get('floor', 'x')}"
    on_plane(nm, pl, a0, a1, z0, z1, face-.06, face, 'granite_black' if w.get('kind') == 'open slot' else 'glass_ribbon', WIN)
    if 'dark' in w:
        on_plane(nm+'_dark', pl, *w['dark'], z0+.01, z1-.01, face, face+.01, 'glass_lobby', WIN)
    if 'pane' in w:                                      # flush glazing with hairline joints
        t = a0+w['pane']
        while t < a1-.2:
            on_plane(f'{nm}_joint{t:.1f}', pl, t-.012, t+.012, z0, z1, face, face+.012, 'glass_joint', WIN)
            t += w['pane']
    lines = list(w.get('mullions', []))
    if 'panes' in w:
        lines += [a0+(a1-a0)*k/w['panes'] for k in range(1, w['panes'])]
    for t in lines:
        on_plane(f'{nm}_m{t:.1f}', pl, t-.035, t+.035, z0, z1, face, face+.05, 'mullion', WIN)
    for z in w.get('transoms', []):
        on_plane(f'{nm}_t{z:.1f}', pl, a0, a1, z-.03, z+.03, face, face+.05, 'mullion', WIN)
    for s in w.get('sashes', []):                        # white bottom rail of an opening pane
        if s[0] > a0 and s[1] < a1:
            on_plane(f'{nm}_sash{s[0]:.1f}', pl, *s, z0+.37, z0+.43, face, face+.03, 'mullion', WIN)


for f in B['facades']:
    pl, ident = f['plane'], f['id']
    for i, w in enumerate(f['windows']):
        window(f, i, w)
    for i, s in enumerate(f['slabs']):
        on_plane(f'{ident}_slab{i}', pl, *s['along'], *s['z'], -RECESS if ident == 'S_courtyard' else 0, s['projection'], 'wall_white', SLAB)
    for i, q in enumerate(f.get('piers', [])):
        on_plane(f'{ident}_pier{i}', pl, *q['along'], *q['z'], -RECESS, q['projection'], 'wall_white', SLAB)
    for i, q in enumerate(f.get('louvres', [])):
        on_plane(f'{ident}_louvre{i}', pl, *q['along'], *q['z'], 0, .03, 'louvre', WIN)
    for i, q in enumerate(f.get('doors', [])):
        on_plane(f'{ident}_door{i}', pl, *q['along'], *q['z'], 0, .04, 'cabinet_pink' if 'pink' in q['kind'] else 'glass_lobby', WIN)
    for i, q in enumerate(f.get('vents', [])):
        a, z, w, h = q['at'], q['z'], q['size'][0]/2, q['size'][1]/2
        on_plane(f'{ident}_vent{i}', pl, a-w, a+w, z-h, z+h, 0, .03, 'louvre', WIN)
    for q in f['joints']['h']:
        on_plane(f"{ident}_joint_z{q['z']}", pl, *q['along'], q['z']-.03, q['z']+.03, 0, .008, 'joint_white', JOINT)
    for q in f['joints']['v']:
        on_plane(f"{ident}_joint_{q['at']}", pl, q['at']-.03, q['at']+.03, *q['z'], 0, .008, 'joint_white', JOINT)
    if 'logo' in f:
        q = f['logo']
        text('logo_iT', q['text'], 'letters_blue', (pl['value']-.05, sum(q['along'])/2, q['z'][0]), (math.pi/2, 0, -math.pi/2), q['along'][1]-q['along'][0], q['z'][1]-q['z'][0], WIN)

# floor 6 glass along the bowed roof edge
P6 = PART['penthouse_level6']['polygon']
edge = [[P6[0][0], -6.0]]+P6[:14]
wrap = [q for q in P6[:14] if q[0] >= PART['penthouse_east_wrap']['polygon'][0][0]-.1]
for i, w in enumerate(B['penthouse_glass']['bands']):
    path = wrap if 'where' in w else edge
    ribbon(f'floor6_glass_{i}', path[::-1], *w['z'], .05, 'glass_ribbon', WIN)
    if 'mullion_pitch' in w:
        for j, (x, y) in enumerate(along(path, w['mullion_pitch'], w['mullion_pitch'])):
            cyl(f'floor6_mullion_{i}_{j}', x, y, *w['z'], .08, 'mullion', WIN, 6)
for i, s in enumerate(B['penthouse_glass']['ledges']):
    ribbon(f'floor6_ledge_{i}', edge[::-1], *s['z'], s['projection'], 'wall_white', SLAB)

# ------------------------------------------------------------------ lobby
D = 'IT_entrance'
L = DET['lobby_wall']
path, band = L['path'], L['fascia']
prism('lobby_floor', offset(path, .15)+[(26.8, .77), (path[0][0]+.1, .77)], 2.4, 2.88, 'concrete_floor', D)
ribbon('lobby_base', path, *L['base'], .12, 'wall_white', D)
ribbon('lobby_glass', path, *L['glass'], .06, 'glass_lobby', D)
ribbon('lobby_top_band', path, *L['top_band'], .12, 'wall_white', D)
for z in L['transoms']+L['glass']:
    ribbon(f'lobby_transom_{z}', path, z-.04, z+.04, -.05, 'mullion', D)
for i, (x, y) in enumerate(along(path, L['mullion_pitch'], L['mullion_start'])):
    cyl(f'lobby_mullion_{i}', x, y, *L['glass'], L['mullion_width']/2+.02, 'mullion', D, 8)
prism('lobby_band', band['path'], *band['z'], 'fascia_metal', D)
ribbon('lobby_band_seam', band['path'], band['seam']-.02, band['seam']+.02, -.02, 'glass_joint', D)
for i, (x, y) in enumerate(along(path, band['panel'], L['mullion_start'])):
    if x > band['path'][0][0]:
        cyl(f'lobby_band_joint_{i}', x, y, *band['z'], .025, 'glass_joint', D, 6)
for ident in ('columns', 'foyer_columns'):
    k = DET[ident]
    for i, (x, y) in enumerate(k['at']):
        cyl(f'{ident}_{i+1}', x, y, *k['z'], k['diameter']/2, 'wall_white', D)
        for a, b in k['bands']:
            cyl(f'{ident}_{i+1}_ring_{a}', x, y, a, b, k['diameter']/2+.02, 'steel', D)
for ident in ('portal_east', 'portal_south'):            # two front posts, a deep lintel, glass doors further back
    p = DET[ident]
    x0, y0, x1, y1 = bounds(p['footprint'])
    (lo, hi), t, fl, gl = p['lintel'], p['post'], p['floor'], p['glass_line']
    box(ident+'_lintel', x0, y0, lo, x1, y1, hi, 'granite_black', D)
    box(ident+'_soffit', x0+.1, y0+.1, lo-.03, x1-.1, y1-.1, lo, 'wall_white', D)
    if p['front'] == '+x':
        for i, (a, c) in enumerate(((y0, y0+.35), (y1-t, y1-.35))):
            box(f'{ident}_post_{i+1}', x1-t, a, fl, x1, a+t, lo, 'granite_black', D)
            box(f'{ident}_side_glass_{i+1}', x0, c-.03, fl, gl, c+.03, lo-.03, 'glass_lobby', D)
            box(f'{ident}_frame_{i+1}', gl, c-.06, fl, gl+.12, c+.06, lo-.03, 'mullion', D)
        box(ident+'_doors', gl, y0+.35, fl, gl+.05, y1-.35, lo-.03, 'glass_lobby', D)
    else:
        for i, (a, c) in enumerate(((x0, x0+.35), (x1-t, x1-.35))):
            box(f'{ident}_post_{i+1}', a, y0, fl, a+t, y0+t, lo, 'granite_black', D)
            box(f'{ident}_side_glass_{i+1}', c-.03, gl, fl, c+.03, y1, lo-.03, 'glass_lobby', D)
            box(f'{ident}_frame_{i+1}', c-.06, gl-.12, fl, c+.06, gl, lo-.03, 'mullion', D)
        box(ident+'_doors', x0+.35, gl-.05, fl, x1-.35, gl, lo-.03, 'glass_lobby', D)

# ------------------------------------------------------------------ terrace, stairs, pool
for ident, mat in (('terrace_east', 'aggregate'), ('planting_strip', 'lawn'), ('landing_east', 'aggregate'),
                   ('planter_south_east', 'hedge'), ('pavement_east', 'concrete_panel'), ('pump_slab', 'pump_slab')):
    prism(ident, DET[ident]['polygon'], *DET[ident]['z'], mat, D)
boxes('terrace_walls', D, 'concrete_panel')
boxes('stair_walls', D, 'concrete_panel')

s = DET['stairs_east_upper']
x0, y0, x1, y1 = bounds(s['footprint'])
rise, tread = (s['z'][1]-s['z'][0])/s['risers'], (x1-x0)/(s['risers']-1)
for i in range(1, s['risers']):
    box(f'stairs_east_upper_{i}', x0, y0, 0, x1-tread*(i-1), y1, s['z'][0]+rise*i, 'aggregate', D)
s = DET['stairs_east_lower']
(a, b), t, w, n = s['inner'], s['tread'], s['west_end'], s['north_end']
for i, z in enumerate(s['levels'][1:], 1):               # L-shaped treads around the corner of the landing
    o, q = t*i, t*(i-1)
    prism(f'stairs_east_lower_{i}', [(w, b-o), (a+o, b-o), (a+o, n), (a+q, n), (a+q, b-q), (w, b-q)], 0, z, 'aggregate', D)

s = DET['stairs_south']
(xa, xb), w = s['x'], s['side_walls']
for f, fl in enumerate(s['flights']):
    y, t, n, (za, zb) = fl['first_riser_y'], fl['tread'], fl['risers'], fl['z']
    back = s['flights'][f+1]['first_riser_y'] if f+1 < len(s['flights']) else s['top_y']
    for i in range(n):                                   # every step runs back to the end of the flight
        z = za+(zb-za)*(i+1)/n-(.02 if back == s['top_y'] and i == n-1 else 0)
        box(f'stairs_south_{f+1}_{i+1}', xa, y+t*i, max(za-.4, 0), xb, back, z, 'aggregate', D)
pool_y = min(q[1] for q in DET['pool']['polygon'] if q[0] < xa)
under = [(-27.4, 1.35), (pool_y, 1.35), (pool_y, 0), (w['profile'][0][0], 0)]           # the pool runs through below the upper part
for i, x in enumerate((xa-w['thickness'], xb)):
    extrude_x(f'stairs_south_wall_{i+1}', [tuple(q) for q in w['profile']]+under, x, x+w['thickness'], 'concrete_panel', D)
    r, m = s['handrails'], x+w['thickness']/2
    tube(f'stairs_south_rail_{i+1}', [(m, *q) for q in r['profile']], r['diameter'], 'steel', D)
    for y in r['posts_y']:                               # posts stand on the wall and end under the rail
        ends = [next(za+(zb-za)*(y-ya)/(yb-ya) for (ya, za), (yb, zb) in zip(line, line[1:]) if ya <= y <= yb) for line in (w['profile'], r['profile'][1:])]
        box(f'stairs_south_post_{i+1}_{y}', m-.03, y-.05, ends[0], m+.03, y+.05, ends[1], 'steel', D)

p = DET['pool']
prism('pool', p['polygon'], 0, p['rim']-.02, 'granite_black', D)
prism('pool_water', p['polygon'], p['rim']-.02, p['rim'], 'water_pool', D)
p = DET['pump_slab']
ribbon('pump_pipe', p['pipe']['path'], p['pipe']['z']-.12, p['pipe']['z']+.12, p['pipe']['diameter'], 'pump_slab', D)
for i, (x, y) in enumerate(p['valves']):
    cyl(f'pump_valve_{i+1}', x, y, .1, .1+p['valve_height'], .16, 'wall_white', D, 12)
p = DET['lawn_mound']
n = len(p['top'])
mesh('lawn_mound', p['top']+p['bottom'], [[i+1, i, n+i, n+i+1] for i in range(n-1)], 'lawn', D)
s = DET['sign_wall']
x0, y0, x1, y1 = bounds(s['footprint'])
box('sign_wall', x0, y0, 0, x1, y1, s['z'][1], 'concrete_panel', D)
box('sign_wall_joint', x0, y0-.01, s['coping'][0]-.01, x1, y0, s['coping'][0]+.01, 'glass_joint', D)
for i, q in enumerate(s['text']):
    text(f'sign_text_{i+1}', q['text'], 'letters_bronze', (sum(q['x'])/2, y0-.03, q['z'][0]), (math.pi/2, 0, 0), q['x'][1]-q['x'][0], q['z'][1]-q['z'][0], D)

# ------------------------------------------------------------------ south bay, open frame, west balcony
s = DET['south_bay_frame']
yb, px, half, zb = s['front_y'], s['posts_x'], s['post_width']/2, PART['south_bay']['z0']
for x in px:
    box(f'bay_post_{x}', x-half, yb-.12, zb, x+half, yb+.1, s['top'][1], 'wall_white', WIN)
for a, b in s['slabs_z']+[s['top']]:
    box(f'bay_slab_{a}', px[0]-half, yb-.3, a, px[-1]+half, yb+.1, b, 'wall_white', WIN)
for z in s['transoms']:
    box(f'bay_transom_{z}', px[0], yb-.05, z-.03, px[-1], yb+.05, z+.03, 'mullion', WIN)
for x in s['mullions_x']:
    box(f'bay_mullion_{x}', x-.04, yb-.05, zb, x+.04, yb+.05, s['top'][0], 'mullion', WIN)

ROOF = 'IT_roof_and_north'
s = DET['nw_frame']
for a, b in s['posts']:
    box(f'nw_post_{a}', a, wy1, s['sill'], b, ny1, s['beam'][1], 'wall_white', ROOF)
for x in s['thin_columns']:
    cyl(f'nw_thin_{x}', x, s['thin_y'], s['sill'], s['beam'][0], s['thin_diameter']/2, 'wall_white', ROOF, 16)
box('nw_beam', nx0, wy1, s['beam'][0], wx1, ny1, s['beam'][1], 'wall_white', ROOF)
boxes('west_balcony', ROOF, 'wall_white')

# ------------------------------------------------------------------ gate canopy, shelter, auditorium
K = 'IT_gate_and_shelter'
canopy = DET['gate_canopy']


def bilinear(rect, t):
    """Height function that hits four corner heights sw, se, ne, nw."""
    x0, y0, x1, y1 = rect

    def f(x, y):
        u, v = (x-x0)/(x1-x0), (y-y0)/(y1-y0)
        return (t['sw']*(1-u)+t['se']*u)*(1-v)+(t['nw']*(1-u)+t['ne']*u)*v
    return f


deck = {q['id']: bounds(q['polygon']) for q in canopy['decks']}
for q in canopy['decks']:
    x0, y0, x1, y1 = deck[q['id']]
    prism(f"canopy_{q['id']}", q['polygon'], q['soffit'], 0, 'metal_panel', K, top=bilinear((x0, y0, x1, y1), q['top']))
    box(f"canopy_{q['id']}_soffit", x0+.35, y0+.35, q['soffit']-.03, x1-.35, y1-.35, q['soffit'], 'panel_perforated', K)
s = canopy['pylons']
(f0, f1), (t0, t1), z0, z1 = s['foot_x'], s['top_x'], s['plinth'], s['top_z']
for i, (a, b) in enumerate(s['y']):                      # the pylons lean towards the building
    mesh(f'canopy_pylon_{i+1}', [(f0, a, z0), (f1, a, z0), (f1, b, z0), (f0, b, z0), (t0, a, z1), (t1, a, z1), (t1, b, z1), (t0, b, z1)],
         [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'metal_panel', K)
    box(f'canopy_plinth_{i+1}', f0-.2, a-.2, 0, f1+.2, b+.2, z0-.1, 'concrete_panel', K)
s = canopy['rods']
for x in s['x']:
    for y in s['y']:
        cyl(f'canopy_rod_{x}_{y}', x, y, *s['z'], s['diameter']/2, 'steel', K, 8)
for i, q in enumerate(canopy['letters']):
    south = q['side'] == 'south'
    y = deck['south'][1]-.04 if south else deck['north'][3]+.04
    text(f'canopy_letters_{i+1}', q['text'].replace('▷', '>'), 'letters_red' if q['color'] == 'red' else 'letters_dark',
         (sum(q['x'])/2, y, q['z'][0]), (math.pi/2, 0, 0 if south else math.pi), q['x'][1]-q['x'][0], q['z'][1]-q['z'][0], K)

s = DET['motorbike_shelter']
x0, _, x1, _ = bounds(s['footprint'])
for i, (a, b) in enumerate(zip(s['valleys_y'], s['valleys_y'][1:])):
    arch = [(a+(b-a)*k/12, s['valley']+(s['crown']-s['valley'])*math.sin(math.pi*k/12)) for k in range(13)]
    extrude_x(f'shelter_vault_{i+1}', arch+[(y, z-.08) for y, z in arch[::-1]], x0, x1, 'corrugated_steel', K)
    for x in (x0+.1, x1-.15):
        extrude_x(f'shelter_end_{i+1}_{x:.0f}', [(a, s['eave'])]+arch+[(b, s['eave'])], x, x+.05, 'corrugated_steel', K)
for i, (x, y) in enumerate(s['columns']):
    cyl(f'shelter_column_{i+1}', x, y, 0, s['valley'], s['column_diameter']/2, 'steel', K, 12)
s = DET['auditorium_fin']
ribbon('auditorium_fin', s['path'], *s['z'], s['thickness'], 'wall_white', K)

# ------------------------------------------------------------------ roof and lettering
core = bounds(PART['core_tower']['polygon'])
s = DET['seal']
o = cyl('seal', 0, 0, 0, .12, s['diameter']/2, 'steel', ROOF)
o.rotation_euler, o.location = (-math.pi/2, 0, 0), (s['center'][0], core[3], s['center'][2])
for i, (x0, z0, x1, z1) in enumerate(DET['core_openings']['rects']):
    box(f'core_opening_{i+1}', x0, core[3]-.05, z0, x1, core[3]+.03, z1, 'granite_black', ROOF)
for i, (y0, z0, y1, z1) in enumerate(DET['core_windows_east']['rects']):
    box(f'core_window_{i+1}', core[2]-.05, y0, z0, core[2]+.03, y1, z1, 'louvre', ROOF)
    box(f'core_window_{i+1}_pane', core[2]-.05, y1-.7, z0, core[2]+.06, y1, z1, 'glass_ribbon', ROOF)
    box(f'core_window_{i+1}_hood', core[2], y0-.1, z1, core[2]+.6, y1+.1, z1+.15, 'wall_white', ROOF)
s = DET['north_lettering']
text('north_lettering', s['text'], 'letters_blue', (sum(s['x'])/2, ny1+.5, s['z'][0]), (math.pi/2, 0, math.pi), s['x'][1]-s['x'][0], s['z'][1]-s['z'][0], ROOF)
s = DET['north_banner']
box('north_banner', s['x'][0], ny1+.5, s['z'][0], s['x'][1], ny1+.54, s['z'][1], 'paint_light_blue', ROOF)
boxes('cooling_towers', ROOF, 'roof_white')
for i, b in enumerate(DET['cooling_towers']['boxes']):
    x0, y0, x1, y1 = bounds(b['polygon'])
    cyl(f'cooling_fan_{i+1}', (x0+x1)/2, (y0+y1)/2, b['z'][1], b['z'][1]+.4, 1.2, 'steel', ROOF, 24)
s = DET['skylight']
x0, y0, x1, y1 = bounds(s['footprint'])
w, (zl, zh) = (x1-x0)/s['bays'], s['z']
for i in range(s['bays']):
    a = x0+i*w
    mesh(f'skylight_{i+1}', [(a, y0, zl), (a+w, y0, zl), (a+w, y1, zl), (a, y1, zl), (a, y0, zh), (a, y1, zh)],
         [[0, 1, 2, 3], [0, 4, 1], [3, 2, 5], [4, 5, 2, 1], [0, 3, 5, 4]], 'roof_white', ROOF)
s = DET['solar_panels']
for i, b in enumerate(s['rows']):
    x0, y0, x1, y1 = bounds(b)
    box(f'solar_{i+1}', x0, y0, s['z'], x1, y1, s['z']+.08, 'solar_panel', 'IT_solar_2025_on')

# ------------------------------------------------------------------ ground and small site items
SITE = 'IT_ground'
box('ground', -260, -260, -.05, 260, 260, 0, 'lawn', SITE)
prism('north_yard', [(-47.1, ny1), (34, ny1), (34, 42), (-47.1, 42)], 0, .5, 'asphalt', SITE)
prism('north_east_yard', [(34, ny1), (59.4, ny1), (59.4, 42), (34, 42)], 0, .85, 'concrete_panel', SITE)
s = DET['site_furniture']
ribbon('brick_path', s['brick_path'], 0, .2, 1.8, 'brick_path', SITE)
for i, (x, y) in enumerate(s['lamps']):
    cyl(f'lamp_{i+1}', x, y, .2, 3.6, .09, 'steel', SITE, 12)
    cyl(f'lamp_{i+1}_disc', x, y, 3.6, 3.65, .55, 'wall_white', SITE, 24)
for i, (x, y) in enumerate(s['palms']):
    cyl(f'palm_{i+1}_trunk', x, y, .2, 7.5, .16, 'concrete_panel', SITE, 12)

# ------------------------------------------------------------------ surroundings within 250 m
# OpenStreetMap outlines, heights from Google Open Buildings: rough, good for the background only.
SUR = 'IT_surroundings'
WIDTH = {'motorway': 14, 'motorway_link': 5, 'secondary': 10, 'service': 5, 'footway': 2, 'pedestrian': 3, 'cycleway': 2.5, 'path': 1.5, 'steps': 2}
FOOT = ('footway', 'cycleway', 'path', 'pedestrian', 'steps')


def strip(name, path, w, z, mat):
    left, right, n = offset(path, w/2), offset(path, -w/2), len(path)
    return mesh(name, [(*p, z) for p in left+right], [[i, i+1, n+i+1, n+i] for i in range(n-1)], mat, SUR)


for f in load('surroundings_osm.geojson', {'features': []})['features']:
    p, kind = f['properties'], f['geometry']['type']
    xy, nm = p['local_xy'], 'osm_'+f['id'].replace('/', '_')
    if f['id'] == 'way/314204881' or kind == 'Point' or 'bridge' in p or 'tunnel' in p or str(p.get('layer', '0')) != '0':
        continue                                         # the first one is the outline of this building
    if kind == 'Polygon':
        ring = xy[0][:-1]
        if 'building' in p:
            o = prism(nm, ring, 0, p.get('height_ob2023') or 3.6*float(p.get('building:levels') or 1), 'wall_white', SUR)
            o['name'] = p.get('name:en') or p.get('name') or ''
        elif p.get('natural') == 'water':
            prism(nm, ring, 0, .03, 'water_pool', SUR)
        elif 'parking' in str(p.get('amenity')):
            prism(nm, ring, 0, .06, 'asphalt', SUR)
        continue
    for i, line in enumerate([xy] if kind == 'LineString' else xy):
        if 'waterway' in p:
            strip(f'{nm}_{i}', line, 8, .09, 'water_pool')
        elif 'highway' in p:
            foot = p['highway'] in FOOT
            strip(f'{nm}_{i}', line, WIDTH.get(p['highway'], 6), .15 if foot else .12, 'brick_path' if foot else 'asphalt')

# ------------------------------------------------------------------ cameras
CAM = 'IT_cameras'
for c in CAMS['photos']:
    cd = bpy.data.cameras.new('CAM_'+c['id'])
    cd.lens, cd.sensor_width, cd.sensor_fit = c['blender']['lens_mm'], 36, 'HORIZONTAL'
    cd.clip_start, cd.clip_end = .5, 2000                # a far near-plane keeps thin layers from flickering
    o = bpy.data.objects.new('CAM_'+c['id'], cd)
    o.matrix_world = Matrix(c['blender']['matrix_world'])
    o['photo_size'] = c.get('undistorted_size', c['size'])
    col(CAM).objects.link(o)
    fp = os.path.join(PACK, c['file'])
    if os.path.exists(fp):
        cd.show_background_images = True
        bg = cd.background_images.new()
        bg.image, bg.alpha, bg.display_depth = bpy.data.images.load(fp), .5, 'FRONT'


def ortho(name, loc, rot, scale, size):
    cd = bpy.data.cameras.new(name)
    cd.type, cd.ortho_scale, cd.clip_start, cd.clip_end = 'ORTHO', scale, .5, 2000
    o = bpy.data.objects.new(name, cd)
    o.location, o.rotation_euler, o['photo_size'] = loc, [math.radians(a) for a in rot], size
    col(CAM).objects.link(o)


ortho('ORTHO_TOP', (0, 4, 300), (0, 0, 0), 140, [2800, 1800])
ortho('ORTHO_SOUTH', (0, -300, 18), (90, 0, 0), 140, [2800, 900])
ortho('ORTHO_NORTH', (0, 300, 18), (90, 0, 180), 140, [2800, 900])
ortho('ORTHO_EAST', (300, 0, 18), (90, 0, 90), 100, [2000, 900])
ortho('ORTHO_WEST', (-300, 0, 18), (90, 0, -90), 100, [2000, 900])
sun = bpy.data.objects.new('SUN', bpy.data.lights.new('SUN', 'SUN'))
sun.data.energy, sun.data.angle, sun.rotation_euler = 2.2, .009, (math.radians(42), 0, math.radians(35))
col(CAM).objects.link(sun)
scene.world = bpy.data.worlds.new('SKY')
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes['Background'].inputs
sky[0].default_value, sky[1].default_value = (.55, .70, .92, 1), .55

# ------------------------------------------------------------------ reference images
# They stay hidden until you click the eye icon of the collection in the Outliner.
IMG, PLANS = load('images.json', {'facades': [], 'top': []}), load('floor_plans.json', {'plans': []})


def ref_image(f, loc, rot, size_m, show, where):
    fp = os.path.join(PACK, f)
    if not os.path.exists(fp):
        return
    o = bpy.data.objects.new('REF_'+os.path.splitext(os.path.basename(f))[0], None)
    o.empty_display_type, o.data, o.empty_display_size = 'IMAGE', bpy.data.images.load(fp, check_existing=True), max(size_m)
    o.empty_image_offset, o.use_empty_image_alpha, o.color[3] = (-.5, -.5), True, .7
    o.location, o.rotation_euler = loc, [math.radians(a) for a in rot]
    col(where).objects.link(o)
    o.hide_set(not show)


FACE = {'north': (0, 1, 180), 'south': (0, -1, 0), 'east': (1, 0, 90), 'west': (-1, 0, -90)}
for m in IMG['facades']:
    if 'plane' not in m:                                 # the unrolled lobby wall has no plane
        continue
    fx, fy, yaw = FACE[m['face']]
    a, z, p = m['a0']+m['a_dir']*m['width_m']/2, m['z_top']-m['height_m']/2, m['plane']
    ref_image(m['file'], (p+fx*1.2, a, z) if fx else (a, p+fy*1.2, z), (90, 0, yaw), (m['width_m'], m['height_m']), m['best'], 'IT_reference_images')
for m in IMG['top']:                                     # align_z is the height that sits in place
    w, h, z = m['size'][0]/m['px_per_m'], m['size'][1]/m['px_per_m'], m['align_z']
    x = m['x0']+w/2-m['shift_ground'][0]-m['lean_per_m'][0]*z
    y = m['y_top']-h/2-m['shift_ground'][1]-m['lean_per_m'][1]*z
    ref_image(m['file'], (x, y, 45 if z else .18), (0, 0, 0), (w, h), m['best'], 'IT_reference_images')
for m in PLANS['plans']:                                 # each plan lies on its own floor level
    w, h = m['size'][0]/m['sx'], m['size'][1]/m['sy']
    ref_image(m['file'], (w/2-m['X0']/m['sx'], m['Y0']/m['sy']-h/2, m['z']+.05), (0, 0, 0), (w, h), True, 'IT_floor_plans')
for name in ('IT_reference_images', 'IT_floor_plans'):
    if name in COL:
        bpy.context.view_layer.layer_collection.children[name].hide_viewport = True
for area in [a for sc in bpy.data.screens for a in sc.areas if a.type == 'VIEW_3D']:
    v = area.spaces.active                               # open the file looking through the main photo camera
    v.shading.color_type, v.clip_start, v.clip_end, v.region_3d.view_perspective = 'MATERIAL', .5, 3000, 'CAMERA'
    v.region_3d.view_distance, v.region_3d.view_location = 180, (0, -5, 12)

# ------------------------------------------------------------------ save and render
print('objects', len(bpy.data.objects))
scene.camera = bpy.data.objects['CAM_H']
if opt('--save'):
    target = os.path.abspath(opt('--save'))
    for d in [*bpy.data.images, *bpy.data.fonts]:        # relative paths, so the folder can be moved
        if d.filepath and d.filepath[0] != '<':
            d.filepath = bpy.path.relpath(bpy.path.abspath(d.filepath), start=os.path.dirname(target))
    prefs = bpy.context.preferences.filepaths
    keep, prefs.save_version = prefs.save_version, 0     # no .blend1 copy
    bpy.ops.wm.save_as_mainfile(filepath=target, relative_remap=False, compress=True)
    prefs.save_version = keep
    print('saved', target)
if opt('--render'):
    folder, only = os.path.abspath(opt('--render')), opt('--only')
    os.makedirs(folder, exist_ok=True)
    scene.render.engine, scene.eevee.taa_render_samples = 'BLENDER_EEVEE_NEXT', 16
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_percentage = int(float(opt('--scale', '50')))
    cameras = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
    names = [n if n in cameras else 'CAM_'+n for n in only.split(',')] if only else sorted(cameras)
    unknown = [n for n in names if n not in cameras]
    if unknown:
        sys.exit(f'no such camera: {", ".join(unknown)}. Known: {", ".join(sorted(cameras))}')
    for o in [cameras[n] for n in names]:
        scene.camera = o
        scene.render.resolution_x, scene.render.resolution_y = o['photo_size']
        scene.render.filepath = os.path.join(folder, o.name+'.png')
        bpy.ops.render.render(write_still=True)
