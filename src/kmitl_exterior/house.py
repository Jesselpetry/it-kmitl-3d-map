"""The building itself: walls with real window openings, glass, slabs, lobby, stairs, pool, gate canopy, roof, parking.

All sizes come from the measured data of the reference pack (building.json).
"""
import bpy
import math
import os
import random
import mats
from kit import Geo, SHIFT, along, area, bounds, ccw, col, inset, matrix, offset

R = random.Random(7)
T = 'Building/'


class Plane:
    """Facade plane: a runs along the wall (x or y), z up, d out of the wall."""

    def __init__(self, axis, value, sign):
        self.axis, self.value, self.s = axis, value, sign

    def p(self, a, z, d=0.0):
        q = self.value+self.s*d
        return (q, a, z) if self.axis == 'x' else (a, q, z)

    def rect(self, geo, a0, a1, z0, z1, mat, d=0.0, uv=None, room=None, back=False):
        """Face that looks out of the wall (into it with back)."""
        flip = (self.axis == 'x') != (self.s > 0)                  # going up in a must be to the left seen from outside
        q = [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]
        if flip != back:
            q = [q[1], q[0], q[3], q[2]]
        geo.face([self.p(a, z, d) for a, z in q], mat, uv and [uv(a, z) for a, z in q], room=room and [room(a, z) for a, z in q])

    def box(self, geo, a0, a1, z0, z1, d0, d1, mat, skip=''):
        a, b = self.p(a0, z0, d0), self.p(a1, z1, d1)
        geo.box(*a, *b, mat, skip)

    def t(self, a):
        """The same coordinate as the shaders use: up x normal."""
        return a*self.s if self.axis == 'x' else -a*self.s


def plane(f):
    o = f['plane']['outward']
    return Plane(o[1], f['plane']['value'], 1 if o[0] == '+' else -1)


def cuts(values, eps=1e-3):
    out = []
    for v in sorted(values):
        if not out or v-out[-1] > eps:
            out.append(v)
    return out


def skin(geo, pl, rects, holes=(), jv=(), jh=(), cover=(), mat='wall', band=.0, d=0.0):
    """Wall made of coplanar cells: openings are left out, joints and window borders are cells of another material."""
    J = .03
    A, Z = set(), set()
    for a0, a1, z0, z1 in rects:
        A |= {a0, a1}
        Z |= {z0, z1}
    for h in list(holes)+list(cover):
        a0, a1, z0, z1 = h[:4]
        b = band if len(h) > 4 and h[4] else 0
        A |= {a0, a1, a0-b, a1+b}
        Z |= {z0, z1, z0-b, z1+b}
    for q in jv:
        A |= {q['at']-J, q['at']+J}
        Z |= set(q['z'])
    for q in jh:
        Z |= {q['z']-J, q['z']+J}
        A |= set(q['along'])
    A, Z = cuts(A), cuts(Z)
    inside = lambda a, z, r, g=0: r[0]-g < a < r[1]+g and r[2]-g < z < r[3]+g
    for i in range(len(A)-1):
        a = (A[i]+A[i+1])/2
        for k in range(len(Z)-1):
            z = (Z[k]+Z[k+1])/2
            if not any(inside(a, z, r) for r in rects) or any(inside(a, z, h) for h in holes) or any(inside(a, z, h) for h in cover):
                continue
            m = mat
            if any(h[4] and inside(a, z, h, band) for h in holes if len(h) > 4):
                m = 'wall_smooth'
            elif any(abs(a-q['at']) < J and q['z'][0] < z < q['z'][1] for q in jv) or any(abs(z-q['z']) < J and q['along'][0] < a < q['along'][1] for q in jh):
                m = 'joint'
            elif z < .42 and mat == 'wall':
                m = 'plinth'
            pl.rect(geo, A[i], A[i+1], Z[k], Z[k+1], m, d)


def reveal(geo, pl, a0, a1, z0, z1, depth, mat='wall_smooth'):
    """The four sides of a wall opening."""
    P = pl.p
    for q in ([(a0, z0), (a0, z1)], [(a1, z1), (a1, z0)], [(a1, z0), (a0, z0)], [(a0, z1), (a1, z1)]):
        (a, z), (b, y) = q
        f = [P(a, z, 0), P(b, y, 0), P(b, y, -depth), P(a, z, -depth)]
        if (pl.axis == 'x') != (pl.s > 0):
            f = f[::-1]
        geo.face(f[::-1], mat)


FLOOR = {'M': 4.5, 1: 2.9, '1': 2.9, 2: 8.5, 3: 12.5, 4: 16.5, 5: 20.5, 6: 24.5, '1M-2': 6.3, 'ground': .69}


def glass(geo, pl, w, depth, mat, pane=None, floor=None, a=None, z=None):
    """One pane of glass. UVMap counts panes, UV map Room places the rooms behind it."""
    (a0, a1), (z0, z1) = a or w['along'], z or w['z']
    base = floor if floor is not None else (z0-.95 if w.get('kind') == 'ribbon' else FLOOR.get(w.get('floor'), z0-1.0))
    k = round(base/4.02)+(3 if pl.axis == 'x' else 0)
    t0 = min(pl.t(a0), pl.t(a1))
    pane = pane or max(a1-a0, .01)
    shift = 200+(1.8*pl.s if pl.axis == 'y' else -4.3*pl.s)       # room walls stand on the 8 m column grid, x = 1.8 + 8k
    pl.rect(geo, a0, a1, z0, z1, mat, -depth, lambda q, y: ((pl.t(q)-t0)/pane, y), lambda q, y: (pl.t(q)+shift, y-base+100*k))


def bars(geo, pl, a0, a1, z0, z1, depth, vert=(), hor=(), w=.06, out=.05, mat='mullion', frame=True):
    """White aluminium bars in front of a pane."""
    d0, d1 = -depth-.01, -depth+out
    for t in vert:
        pl.box(geo, t-w/2, t+w/2, z0, z1, d0, d1, mat)
    for y in hor:
        for q0, q1 in zip([a0]+list(vert), list(vert)+[a1]):
            pl.box(geo, q0+(w/2 if q0 != a0 else 0), q1-(w/2 if q1 != a1 else 0), y-w/2, y+w/2, d0, d1-.012, mat)
    if frame:
        f = w*.8
        pl.box(geo, a0, a0+f, z0, z1, d0, d1-.006, mat)
        pl.box(geo, a1-f, a1, z0, z1, d0, d1-.006, mat)
        pl.box(geo, a0+f, a1-f, z0, z0+f, d0, d1-.006, mat)
        pl.box(geo, a0+f, a1-f, z1-f, z1, d0, d1-.006, mat)


def plates(geo, rects, z0, z1, mat, top=None, under=None):
    """Union of plan rectangles as one solid, so that slabs meet cleanly at the corners."""
    X, Y = cuts([v for r in rects for v in (r[0], r[2])]), cuts([v for r in rects for v in (r[1], r[3])])
    on = {}
    for i in range(len(X)-1):
        for j in range(len(Y)-1):
            x, y = (X[i]+X[i+1])/2, (Y[j]+Y[j+1])/2
            on[i, j] = any(r[0] < x < r[2] and r[1] < y < r[3] for r in rects)
    for (i, j), v in on.items():
        if not v:
            continue
        x0, x1, y0, y1 = X[i], X[i+1], Y[j], Y[j+1]
        geo.box(x0, y0, z0, x1, y1, z1, mat, 'z'+''.join(s for s, k in (('x', (i-1, j)), ('X', (i+1, j)), ('y', (i, j-1)), ('Y', (i, j+1))) if on.get(k)), top)
        geo.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], under or mat)


def roof(geo, poly, z_top, z_deck, rim, mat='roof_deck', wall='wall_smooth', inner=True):
    """Flat roof behind a parapet: rim on top, inner face, deck."""
    p = ccw(poly)
    q = inset(p, rim)
    n = len(p)
    for i in range(n):
        k = (i+1) % n
        geo.face([(*p[i], z_top), (*p[k], z_top), (*q[k], z_top), (*q[i], z_top)], 'slab_edge')
        if inner:
            geo.face([(*q[k], z_deck), (*q[i], z_deck), (*q[i], z_top), (*q[k], z_top)], wall)
    geo.face([(*a, z_deck) for a in q], mat)


def lettering(name, s, mat, loc, rot, width, height, where, extrude=.03, font='Kanit-Medium.ttf', fonts=None, shear=0.0):
    """Lettering that fits a width and the height of a plain letter. loc is the middle of the base line."""
    import os
    cu = bpy.data.curves.new(name, 'FONT')
    cu.extrude, cu.align_x, cu.resolution_u, cu.shear = extrude, 'CENTER', 3, shear
    cu.font = bpy.data.fonts.load(os.path.join(fonts, font), check_existing=True)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.body = 'ค' if '\u0e00' < s[0] < '\u0e7f' else 'H'
    bpy.context.view_layer.update()
    plain = o.dimensions.y
    cu.body = s
    bpy.context.view_layer.update()
    sx, sy = width/max(o.dimensions.x, .01), height/max(plain, .01)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    me.name = name
    from mathutils import Euler, Matrix
    me.transform(Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, 1, 1)))
    me.materials.clear()
    me.materials.append(mats.get(mat))
    o = bpy.data.objects.new(name, me)
    o.location = [a+b for a, b in zip(loc, SHIFT)]
    col(where).objects.link(o)
    return o


def logo(name, centre, height, turn, where, depth, bevel=0.0):
    """Faculty logo from the vector file of the logo pack (shared/assets/logos/it_kmitl). turn 0 looks to the south, 90 to
    the east. Both places and sizes were found by laying the vector outline over the photos."""
    import sys
    up = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if up not in sys.path:
        sys.path.append(up)
    from it_kmitl_logo import CLEAN_SVG, create_logo_3d
    return create_logo_3d(name, height=height, depth=depth, bevel=bevel, location=[a+b for a, b in zip(centre, SHIFT)], rotation=(0, 0, math.radians(turn)),
                          collection=col(where), blue_mat=mats.get('logo_blue'), orange_mat=mats.get('logo_orange'), svg_path=CLEAN_SVG)


def build(B, fonts):
    PART = {p['id']: p for p in B['parts']+B['voids']}
    DET = {d['id']: d for d in B['details']}
    FAC = {f['id']: f for f in B['facades']}
    text = lambda *a, **k: lettering(*a, fonts=fonts, **k)

    # -------------------------------------------------------------- walls
    walls, win, slab = Geo(), Geo(), Geo()
    x0, x1, zt = -47.14, 50.76, 30.89
    RECTS = {
        'N_north_bar': [(x0, -28.1, 4.15, 26.15), (-28.1, x1, 4.15, zt), (x0, -38.2, 0, 4.15), (-6.7, x1, 0, 4.15)],
        'N_toilet_block': [(25.0, 34.26, 0, zt)],
        'E_north_bar': [(4.36, 15.03, 0, zt)],
        'E_stair_box': [(1.17, 4.36, 0, 32.9)],
        'W_north_bar': [(1.1, 15.03, 0, 26.15)],
        'N_west_tower': [(-49.15, -47.14, 0, 33.0)],
        'W_tower_wall': [(3.22, 11.28, 0, 34.25)],
        'S_courtyard': [(26.9, 52.2, 0, 33.38), (18.48, 26.9, 20.6, 33.38)],
        'S_south_block': [(-47.17, 10.95, 11.47, 25.79), (10.95, 26.9, 11.47, 21.88), (-47.17, 6.03, 4.15, 11.47), (-47.17, -38.2, 0, 4.15), (-6.7, 6.03, 0, 4.15)],
        'E_south_block': [(-26.28, .42, 11.47, 21.88), (-3.73, .42, 0, 11.47)],
        'E_return_wall': [(-26.28, -23.7, 0, 11.47)],
        'W_south_block': [(-26.28, -20.95, 0, 25.79)],
        'W_projecting_walls': [(-20.95, -15.5, 0, 25.3), (-12.4, 1.1, 0, 25.3)],
        'W_recess': [(-15.5, -12.4, 0, 25.79)],
    }
    COVER = {'N_north_bar': [(25.0, 34.26, 0, zt)], 'S_south_block': [(-22.9, -5.7, 7.55, 25.9)]}
    # opening panes repeat every 8 m on the north side, only some of them are visible in the photos
    for w in FAC['N_north_bar']['windows']:
        if w.get('kind') == 'ribbon' and w['along'][1] == 25.0:
            for k in range(-1, 7):
                for a in (-29.2+8*k, -24.1+8*k):
                    if w['along'][0]+.3 < a < 23.5 and all(abs(a-s[0]) > 1.3 for s in w['sashes']):
                        w['sashes'].append([a, a+.95])
    for w in FAC['S_south_block']['windows']:
        if w.get('kind') == 'ribbon' and not w.get('sashes'):
            w['sashes'] = [[a, a+.9] for a in [w['along'][0]+1.7+4*k for k in range(7)] if a+1 < w['along'][1]]
    for ident, rects in RECTS.items():
        f = FAC[ident]
        pl = plane(f)
        holes = []
        for w in f['windows']:
            kind = w.get('kind', '')
            holes.append((*w['along'], *w['z'], kind == 'punched'))
        for q in f.get('louvres', []):
            holes.append((*q['along'], *q['z'], False))
        for q in f.get('doors', []):
            if 'glass' in q['kind']:
                holes.append((*q['along'], *q['z'], False))
        skin(walls, pl, rects, holes, f['joints']['v'], f['joints']['h'], COVER.get(ident, ()), band=.13)
        for w in f['windows']:
            window(walls, win, pl, w)
        for q in f.get('louvres', []):
            reveal(walls, pl, *q['along'], *q['z'], .16)
            pl.rect(win, *q['along'], *q['z'], 'slot_dark', -.16)
            n = int((q['z'][1]-q['z'][0])/.13)
            for i in range(n):
                y = q['z'][0]+.06+i*(q['z'][1]-q['z'][0]-.06)/n
                a, b = q['along']
                fl = [pl.p(a, y, -.03), pl.p(b, y, -.03), pl.p(b, y+.09, -.13), pl.p(a, y+.09, -.13)]
                win.face(fl if (pl.axis == 'x') == (pl.s > 0) else fl[::-1], 'ac_metal')
        for q in f.get('doors', []):
            if 'glass' in q['kind']:
                reveal(walls, pl, *q['along'], *q['z'], .2)
                glass(win, pl, q, .18, 'glass_dark', floor=q['z'][0])
                m = sum(q['along'])/2
                bars(win, pl, *q['along'], *q['z'], .18, (m-1, m, m+1), (q['z'][1]-.35,), .055)
            else:
                pl.box(win, *q['along'], *q['z'], -.02, .06, 'cabinet_pink')
                pl.box(win, q['along'][0]+.08, q['along'][1]-.08, q['z'][0]+.25, q['z'][1]-.5, .06, .08, 'glass_clear')
        for q in f.get('vents', []):
            w, h = q['size'][0]/2, q['size'][1]/2
            pl.box(win, q['at']-w, q['at']+w, q['z']-h, q['z']+h, -.02, .05, 'ac_metal')
            pl.rect(win, q['at']-w+.03, q['at']+w-.03, q['z']-h+.03, q['z']+h-.03, 'louvre', .056)

    # floor slabs that stick out, joined at the corners
    lev = {}
    for f in B['facades']:
        if f['id'] in ('W_recess', 'E_foyer'):
            continue
        pl = plane(f)
        for s in f['slabs']:
            a, b = pl.p(s['along'][0], 0, -.12), pl.p(s['along'][1], 0, s['projection'])
            side = 'n' if f['id'][2:7] == 'north' else 's'
            lev.setdefault((side, *s['z']), []).append((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])))
    for (_, za, zb), r in lev.items():
        plates(slab, r, za-.012, zb, 'slab_edge', under='soffit')         # a little lower than the head of the window beside it
    f = FAC['S_courtyard']
    pl = plane(f)
    for q in f['piers']:
        pl.box(slab, *q['along'], *q['z'], -.1, q['projection'], 'wall')
    f = FAC['W_recess']
    pl = plane(f)
    for s in f['slabs']:
        pl.box(slab, *s['along'], *s['z'], -.1, s['projection'], 'slab_edge')
        pl.box(slab, s['along'][0]+.1, s['along'][1]-.1, s['z'][1], s['z'][1]+.95, s['projection']-.06, s['projection']-.02, 'louvre')

    # plain walls without windows
    S, E, N, W = (lambda v: Plane('y', v, -1)), (lambda v: Plane('x', v, 1)), (lambda v: Plane('y', v, 1)), (lambda v: Plane('x', v, -1))
    stor = lambda a, b, z0, z1: [{'z': z, 'along': [a, b]} for z in (7.1, 11.1, 15.1, 19.1, 23.1, 27.1, 31.1) if z0 < z < z1]
    for pl, a, b, za, zb in (
            (S(-20.95), -47.64, -47.17, 0, 25.3), (N(-15.5), -47.64, -46.1, 0, 25.3), (S(-12.4), -47.64, -46.1, 0, 25.3), (N(1.1), -47.64, -47.14, 0, 25.3),
            (W(-47.17), -20.95, 1.1, 25.3, 25.79), (E(10.95), -26.28, -5.9, 20.6, 25.79), (E(18.48), -5.9, .42, 20.6, 30.63),
            (S(3.22), -49.72, -47.14, 0, 33.0), (S(3.22), -49.72, -49.15, 33.0, 34.25), (N(11.28), -49.72, -49.15, 0, 34.25), (E(-49.15), 3.22, 11.28, 33.0, 34.25),
            (E(-46.6), 3.22, 11.28, 26.15, 33.0), (S(3.22), -47.14, -46.6, 26.15, 33.0), (N(11.28), -47.14, -46.6, 26.15, 33.0),
            (E(52.2), .42, 1.17, 0, 33.38), (N(1.17), 51.94, 52.2, 0, 33.38), (N(4.36), 44.8, 51.94, 30.6, 32.9), (N(4.36), 50.76, 51.94, 0, 30.6), (W(44.8), 1.17, 4.36, 30.6, 32.9),
            (N(1.17), 18.48, 50.76, 30.6, 33.38), (N(.82), -46.6, -22.3, 26.15, 33.38), (E(-22.3), .42, .82, 30.6, 33.38), (S(.42), -47.14, -38.0, 24.7, 33.38), (S(.42), -38.0, -22.3, 30.6, 33.38), (W(-47.14), .42, 1.1, 0, 33.38), (W(-47.14), 1.1, 3.22, 26.15, 27.2),
            (E(34.26), 15.03, 15.7, 0, zt), (W(25.0), 15.03, 15.7, 0, zt),
            (S(-6.06), 7.3, 18.48, 30.63, 38.84), (W(7.3), -6.06, 4.64, 30.63, 38.84)):
        skin(walls, pl, [(a, b, za, zb)], jh=stor(a, b, za, zb))
    core = bounds(PART['core_tower']['polygon'])
    for ident, pl, order in (('core_openings', N(core[3]), (0, 2, 1, 3)), ('core_windows_east', E(core[2]), (0, 2, 1, 3))):
        r = [(q[0], q[2], q[1], q[3]) for q in DET[ident]['rects']]
        r = [q for q in r if q[2] > 30.63]
        a, b = (core[0], core[2]) if pl.axis == 'y' else (core[1], core[3])
        skin(walls, pl, [(a, b, 30.63, 38.84)], [(*q, False) for q in r], jh=stor(a, b, 30.63, 38.84)+[{'z': 35.1, 'along': [a, b]}])
        for q in r:
            reveal(walls, pl, *q, .45)
            pl.rect(win, *q, 'slot_dark', -.45)
            pl.box(slab, q[0]-.15, q[1]+.15, q[3], q[3]+.14, -.05, .6, 'slab_edge')
    for q in DET['core_windows_east']['rects']:
        if q[1] < 30:                                         # the lower one sits in the wall under the roof
            pl = E(18.48)
            pl.box(win, q[0], q[2], q[1], q[3], -.02, .04, 'louvre')
            pl.box(slab, q[0]-.1, q[2]+.1, q[3], q[3]+.14, -.05, .6, 'slab_edge')

    # soffits under the raised floors
    for poly, z in (([(6.03, -26.28), (26.9, -26.28), (26.9, .42), (6.03, .42)], 11.47),):
        slab.face([(x, y, z) for x, y in ccw(poly)][::-1], 'soffit')

    # -------------------------------------------------------------- roofs
    rf = Geo()
    roof(rf, [(-47.17, -26.28), (10.95, -26.28), (10.95, .42), (-47.17, .42)], 25.79, 24.75, .2)
    roof(rf, [(10.95, -26.28), (26.9, -26.28), (26.9, .42), (10.95, .42)], 21.88, 20.62, .2)
    for a, b, c, d, z in ((-28.1, 1.17, 25.0, 15.03, zt), (25.0, 1.17, 34.26, 15.7, zt), (34.26, 1.17, 50.76, 15.03, zt)):
        rf.box(a, b, z-.28, c, d, z-.27, 'roof', 'xXyYz')
    rim = [(-28.1, 1.17, -27.85, 15.03), (-27.85, 14.78, 25.0, 15.03), (25.0, 15.45, 34.26, 15.7), (34.26, 14.78, 50.76, 15.03), (50.5, 4.36, 50.76, 14.78), (25.0, 14.78, 25.25, 15.45), (34.01, 14.78, 34.26, 15.45)]
    for r, hide in zip(rim, ('Y', 'Y', 'YxX', 'YX', 'X', 'x', 'X')):        # the outer sides lie in the plane of the walls
        rf.box(r[0], r[1], zt-.3, r[2], r[3], zt, 'slab_edge', 'z'+hide)
    for a, b, c, d, z in ((-47.14, .42, -22.3, .82, 33.38), (18.48, .42, 52.2, 1.17, 33.38), (44.8, 1.17, 51.94, 4.36, 32.9), (-49.15, 3.22, -46.6, 11.28, 33.0), (-49.72, 3.22, -49.15, 11.28, 34.25), (-47.64, -20.95, -47.17, -15.5, 25.3), (-47.64, -12.4, -47.14, 1.1, 25.3)):
        rf.face([(a, b, z), (c, b, z), (c, d, z), (a, d, z)], 'slab_edge')
    roof(rf, [(7.3, -6.06), (18.48, -6.06), (18.48, 4.64), (7.3, 4.64)], 38.84, 38.3, .25)
    # floor 6 with its bowed edge
    P6 = [tuple(q) for q in PART['penthouse_level6']['polygon']]
    rf.prism(P6, 24.7, 30.63, 'roof', sides=False, bottom=False)
    edge = [(P6[0][0], -6.0)]+P6[:14]
    over = offset(edge, -.35)
    for i in range(len(edge)-1):                              # thin roof edge around the glass
        a, b, c, d = edge[i], edge[i+1], over[i+1], over[i]
        rf.face([(*d, 30.68), (*c, 30.68), (*b, 30.68), (*a, 30.68)], 'slab_edge')
        rf.face([(*a, 30.55), (*b, 30.55), (*c, 30.55), (*d, 30.55)], 'soffit')
        rf.face([(*d, 30.55), (*c, 30.55), (*c, 30.68), (*d, 30.68)], 'slab_edge')
    wrap = [q for q in P6[:14] if q[0] >= PART['penthouse_east_wrap']['polygon'][0][0]-.1]
    for w in B['penthouse_glass']['bands']:
        line = wrap if 'where' in w else edge
        curved(win, line, *w['z'], 'glass_ribbon', w.get('mullion_pitch'), 24.5 if w['z'][0] > 24 else 20.6, .05)
    for s in B['penthouse_glass']['ledges']:
        for line in ([edge] if s['z'][0] > 25 else [edge]):
            slab.strip(line[::-1], s['projection']+.05, s['z'][0], 'slab_edge', s['z'][1]-s['z'][0], 1)
    slab.box(P6[0][0], -6.0, 24.7, P6[0][0]+.02, .42, 30.63, 'wall', 'XyYzZ')
    rf.build('Roof', T+'Roof')

    # plant well in the north-west corner: open concrete frame
    fr, nw = Geo(), DET['nw_frame']
    wx0, wy0, wx1, wy1 = bounds(PART['nw_plant_well']['polygon'])
    zs, (za, zb) = nw['sill'], nw['beam']
    fr.box(wx0, .82, zs, wx1, wy1, zs+.02, 'roof_deck', 'xXyYz')
    for a, b in nw['posts']:
        fr.box(a, wy1, zs, b, 15.03, za, 'wall_smooth', 'zZ')
    for x in nw['thin_columns']:
        fr.cyl(x, nw['thin_y'], zs, za, nw['thin_diameter']/2, 'wall_smooth', 16)
    fr.box(-47.14, wy1, za, -28.1, 15.03, zb, 'wall_smooth')
    fr.box(-47.14, 11.28, za, wx0, wy1, zb, 'wall_smooth', 'Y')
    fr.box(-47.14, 11.28, zs, wx0, 11.9, za, 'wall_smooth', 'zZ')
    fr.box(-28.1, .82, zs, -28.05, 15.03, 30.6, 'wall_smooth', 'yYzZ')
    fr.box(-47.14, wy1, zs-.02, -28.1, 15.03, zs, 'slab_edge', 'zY')
    fr.build('Roof frame north-west', T+'Roof')
    walls.build('Walls', T+'Walls')
    slab.build('Slabs and sills', T+'Walls')
    south_bay(win, slab_geo := Geo(), DET, PART)
    slab_geo.build('South bay frame', T+'Walls')
    win.build('Windows', T+'Windows')
    lobby(DET, text)
    outside(DET, text)
    gate(DET, text)
    auditorium(PART, DET, FAC, B)
    on_roof(DET, text)
    parking(B, text)


def window(walls, win, pl, w):
    kind, (a0, a1), (z0, z1) = w.get('kind', ''), w['along'], w['z']
    if kind == 'ribbon':
        d = .07
        reveal(walls, pl, a0, a1, z0, z1, d, 'slab_edge')
        glass(win, pl, w, d, 'glass_ribbon', w.get('pane', 1.0))
        pl.box(win, a0, a1, z0, z0+.03, -d-.01, -d+.03, 'mullion_dark')
        pl.box(win, a0, a1, z1-.03, z1, -d-.01, -d+.03, 'mullion_dark')
        for s in w.get('sashes', []):
            if s[0] > a0 and s[1] < a1:
                pl.box(win, *s, z0+.37, z0+.43, -d-.01, -d+.035, 'mullion')
        if 'dark' in w:
            pl.box(win, *w['dark'], z0+.03, z1-.03, -d-.01, -d+.02, 'glass_dark')
    elif kind == 'window wall':
        d = w.get('recess', .35)
        reveal(walls, pl, a0, a1, z0, z1, d)
        glass(win, pl, w, d, 'glass_window', 1.875)
        hor = list(w.get('transoms', []))
        bars(win, pl, a0, a1, z0, z1, d, w.get('mullions', []), hor, .065, .06)
    elif kind == 'curtain':
        d = .1
        reveal(walls, pl, a0, a1, z0, z1, d, 'slab_edge')
        v = list(w.get('mullions', []))
        if 'pane' in w:
            v = [a0+w['pane']*k for k in range(1, int((a1-a0)/w['pane'])+1) if a0+w['pane']*k < a1-.2]
        glass(win, pl, w, d, 'glass_curtain', (a1-a0)/(len(v)+1), floor=2.9 if z0 < 4 else z0-.9)
        bars(win, pl, a0, a1, z0, z1, d, v, w.get('transoms', []), .075, .07)
    elif kind == 'open slot':
        d = .3
        reveal(walls, pl, a0, a1, z0, z1, d)
        pl.rect(win, a0, a1, z0, z1, 'slot_dark', -d)
        n = max(2, int((a1-a0)/1.1))
        bars(win, pl, a0, a1, z0, z1, d-.1, [a0+(a1-a0)*k/n for k in range(1, n)], (), .05, .05, 'mullion_dark', False)
    elif kind == 'slit':
        d = .14
        reveal(walls, pl, a0, a1, z0, z1, d)
        glass(win, pl, w, d, 'glass_window', floor=z0-.6)
        h = [z0+(z1-z0)*k for k in (.3, .62)] if 'transoms' not in w else w['transoms']
        bars(win, pl, a0, a1, z0, z1, d, (), h if z1-z0 > 1.2 else (), .05, .04)
    else:
        d = w.get('recess', .13)
        reveal(walls, pl, a0, a1, z0, z1, d)
        v = list(w.get('mullions', []))+[a0+(a1-a0)*k/w['panes'] for k in range(1, w.get('panes', 1))]
        glass(win, pl, w, d, 'glass_window', (a1-a0)/(len(v)+1))
        bars(win, pl, a0, a1, z0, z1, d, v, w.get('transoms', []), .06, .05)
        pl.box(walls, a0-.1, a1+.1, z0-.09, z0-.002, -.02, .07, 'slab_edge')


def curved(geo, path, z0, z1, mat, pitch, floor, d=.05):
    """Glass wall along a plan line that is seen from its right side, with round posts."""
    u, line = 0.0, offset(path, -d)
    k = round(floor/4.02)+7
    for a, b in zip(line, line[1:]):
        n = math.hypot(b[0]-a[0], b[1]-a[1])
        p = pitch or 1.6
        uv = [(u/p, z0), ((u+n)/p, z0), ((u+n)/p, z1), (u/p, z1)]
        room = [(u+200, z0-floor+100*k), (u+n+200, z0-floor+100*k), (u+n+200, z1-floor+100*k), (u+200, z1-floor+100*k)]
        geo.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat, uv, room=room)
        u += n
    if pitch:
        for x, y, t, _ in along(offset(path, -d-.03), pitch, 0):
            geo.cyl(x, y, z0, z1, .045, 'mullion', 6, cap=False)
        for z in (z0+.03, z1-.03, (z0+z1)/2+.35):
            geo.strip(offset(path, -d-.02), .07, z-.03, 'mullion', .06)


def south_bay(win, fr, DET, PART):
    s, p = DET['south_bay_frame'], PART['south_bay']
    y, px, h, zb = s['front_y'], s['posts_x'], s['post_width']/2, p['z0']
    a, b, top = px[0]-h, px[-1]+h, s['top']
    pl = Plane('y', y, -1)
    lev = [zb]+[v for q in s['slabs_z'] for v in q]+[top[0]]
    for i in range(0, len(lev)-1, 2):
        z0, z1 = lev[i], lev[i+1]
        if z1-z0 < .1:
            continue
        for j, (l, r) in enumerate(zip(px, px[1:])):
            l, r = l+h, r-h
            m = [q for q in s['mullions_x'] if l < q < r]
            t = [q for q in s['transoms'] if z0+.1 < q < z1-.1]
            lo = z1-.55 if j == 0 and i else z1
            glass(win, pl, {'along': [l, r], 'z': [z0, lo]}, .08, 'glass_curtain', (r-l)/(len(m)+1), floor=z0)
            bars(win, pl, l, r, z0, lo, .08, m, [q for q in t if q < lo-.05], .075, .07)
            if lo < z1:                                       # air conditioner louvres under the slab
                pl.rect(win, l, r, lo, z1, 'louvre', -.06)
        for x, sign in ((a, -1), (b, 1)):
            side = Plane('x', x-sign*.06, sign)
            glass(win, side, {'along': [y+.1, -26.28], 'z': [z0, z1]}, 0, 'glass_curtain', 1.0, floor=z0)
            bars(win, side, y+.1, -26.28, z0, z1, 0, (), [q for q in s['transoms'] if z0+.1 < q < z1-.1], .06, .05)
    for x in px:
        fr.box(x-h, y-.14, zb, x+h, y+.12, top[1]-.03, 'wall_smooth')
    for za, zb_ in s['slabs_z']:
        fr.box(a-.02, y-.3, za, b+.02, -26.2, zb_, 'slab_edge')
    fr.box(a-.02, y-.3, top[0], b+.02, -26.0, top[1], 'slab_edge', top='roof_deck')
    fr.box(a, y-.1, p['z0']-.12, b, -26.2, p['z0'], 'slab_edge')


def lobby(DET, text):
    g, panes, L = Geo(), Geo(), DET['lobby_wall']
    path = [tuple(q) for q in L['path']]
    band = L['fascia']
    # both portals stand in the wall: between these distances along it there is nothing of it below their lintel
    far, doors = [0.0], []
    for a, b in zip(path, path[1:]):
        far.append(far[-1]+math.hypot(b[0]-a[0], b[1]-a[1]))
    for ident, k in (('portal_south', 0), ('portal_east', 1)):
        f = bounds(DET[ident]['footprint'])
        doors.append([far[i]+(far[i+1]-far[i])*(v-a[k])/(b[k]-a[k]) for v in (f[k], f[k+2]) for i, (a, b) in enumerate(zip(path, path[1:])) if a[k] <= v < b[k]])
    door = lambda u: any(a < u < b for a, b in doors)
    U = cuts(far+doors[0]+doors[1])
    flat = []
    for u in U:
        i = min(max(sum(f <= u for f in far)-1, 0), len(path)-2)
        r = (u-far[i])/(far[i+1]-far[i])
        flat.append((path[i][0]+(path[i+1][0]-path[i][0])*r, path[i][1]+(path[i+1][1]-path[i][1])*r))
    free = [[q for q, u in zip(flat, U) if a-1e-6 <= u <= b+1e-6] for a, b in ((0, doors[0][0]), (doors[0][1], doors[1][0]), (doors[1][1], far[-1]))]
    top = DET['portal_east']['lintel'][1]
    # base, tiled
    for a, b, u, v in zip(flat, flat[1:], U, U[1:]):
        for z0, z1, m in ((0, .4, 'plinth'), (.4, 2.86 if door((u+v)/2) else 3.2, 'wall'), (11.07, 11.47, 'wall_smooth')):
            g.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], m, [(u, z0), (v, z0), (v, z1), (u, z1)], True)
    for q in free:
        g.strip(q, .17, 3.16, 'slab_edge', .06, 0)
    # glass set 6 cm back, bars on the measured 1.50 m pitch
    back, (za, zb) = offset(flat, .06), L['glass']
    k0 = L['mullion_start']/L['mullion_pitch']
    for a, b, u, v in zip(back, back[1:], U, U[1:]):
        z0 = top if door((u+v)/2) else za
        panes.face([(*a, z0), (*b, z0), (*b, zb), (*a, zb)], 'glass_lobby', [(u/1.5-k0, z0), (v/1.5-k0, z0), (v/1.5-k0, zb), (u/1.5-k0, zb)], True)
    for x, y, t, u in along(flat, L['mullion_pitch'], L['mullion_start']):
        c, s = math.cos(t), math.sin(t)
        w, dd = L['mullion_width']/2, .06
        g.prism([(x-c*w-s*-dd, y-s*w+c*-dd), (x+c*w-s*-dd, y+s*w+c*-dd), (x+c*w-s*.07, y+s*w+c*.07), (x-c*w-s*.07, y-s*w+c*.07)], top if door(u) else za, zb, 'mullion', cap=False, bottom=False)
    for z in L['transoms']+[za+.04, zb-.04]:
        for q in ([flat] if z > top else free):
            g.strip(q, .1, z-.035, 'mullion', .07)
    # metal band with a flat roof behind it
    fp, u = [tuple(q) for q in band['path']], 0.0
    fo = offset(fp, -.12)
    z0, z1 = band['z']
    for a, b in zip(fo, fo[1:]):
        n = math.hypot(b[0]-a[0], b[1]-a[1])
        for p, q in ((z0-.05, band['seam']), (band['seam'], z1)):
            g.face([(*a, p), (*b, p), (*b, q), (*a, q)], 'fascia', [(u, p-band['seam']), (u+n, p-band['seam']), (u+n, q-band['seam']), (u, q-band['seam'])], True)
        u += n
    g.strip(offset(fp, -.14), .05, band['seam']-.025, 'mullion_dark', .05)
    g.strip(offset(fp, -.10), .30, z1-.02, 'steel', .1)
    g.face([(*q, z1-.25) for q in ccw(fo+[(26.8, fo[-1][1]), (26.8, fo[0][1])])], 'roof_deck')
    g.strip(offset(fp, -.055), .13, z0-.05, 'soffit')           # only as deep as the band, the ceiling of the lobby is higher
    g.box(30.35, -12.35, z1, 30.75, -11.95, z1+.5, 'mullion_dark')
    g.box(30.42, -12.25, z1+.12, 30.8, -12.05, z1+.45, 'glass_clear')
    for ident in ('columns', 'foyer_columns'):
        k = DET[ident]
        for x, y in k['at']:
            g.cyl(x, y, k['z'][0], k['z'][1], k['diameter']/2, 'wall' if ident == 'columns' else 'wall_smooth', 40, cap=False)
            for a, b in k['bands']:
                g.cyl(x, y, a, b, k['diameter']/2+.015, 'steel', 40, bottom=True)
            if ident == 'columns':
                g.cyl(x, y, 0, k['z'][0]+.25, k['diameter']/2+.06, 'plinth', 40)
    g.build('Lobby', T+'Lobby and entrances')

    g = Geo()
    for ident in ('portal_east', 'portal_south'):
        p = DET[ident]
        x0, y0, x1, y1 = bounds(p['footprint'])
        (lo, hi), t, fl, gl, sides = p['lintel'], p['post'], p['floor'], p['glass_line'], []
        g.box(x0, y0, lo, x1, y1, hi, 'granite')
        g.box(x0+.1, y0+.1, lo-.03, x1-.1, y1-.1, lo, 'soffit', 'Z')
        if p['front'] == '+x':
            pl = Plane('x', gl, 1)
            a0, a1 = y0+.35, y1-.35
            for a, c in ((y0, y0+.35), (y1-t, y1-.35)):
                g.box(x1-t, a, fl, x1, a+t, lo, 'granite')
                sides.append((Plane('y', c, 1), 28.4, gl))
        else:
            pl = Plane('y', gl, -1)
            a0, a1 = x0+.35, x1-.35
            for a, c in ((x0, x0+.35), (x1-t, x1-.35)):
                g.box(a, y0, fl, a+t, y0+t, lo, 'granite')
                sides.append((Plane('x', c, 1), gl, -23.2))
        n = 6 if ident == 'portal_east' else 4
        step = (a1-a0)/n
        glass(panes, pl, {'along': [a0, a1], 'z': [fl, lo-.03]}, 0, 'glass_lobby', step, floor=fl)
        for side, a, b in sides:                              # glass sides, from the inner doors in interior.py to these
            side.rect(panes, a, b, fl, lo-.03, 'glass_lobby', 0, lambda q, z: ((q-a)/(b-a)*2, z))
            bars(g, side, a+.05, b-.05, fl, lo-.03, .04, [(a+b)/2], [], .06, .08, 'steel')
        bars(g, pl, a0, a1, fl, lo-.03, 0, [], [fl+2.35], .05, .05, 'steel')
        for i in range(1, n):
            pl.box(g, a0+i*step-.006, a0+i*step+.006, fl, fl+2.3, -.033, .033, 'mullion_dark')
        for i in range(1, n, 2):                              # pull handles
            for s in (-.09, .09):
                q = a0+i*step+s
                g.tube([pl.p(q, fl+.85, .06), pl.p(q, fl+1.65, .06)], .016, 'steel', 8)
                for z in (fl+.95, fl+1.55):
                    g.tube([pl.p(q, z, .0), pl.p(q, z, .06)], .01, 'steel', 6)
    g.build('Entrance portals', T+'Lobby and entrances')
    o = panes.build('Lobby glass', T+'Lobby and entrances')
    o.visible_shadow = False                                  # sun and lamps shine through
    p = DET['portal_east']
    e = (math.pi/2, 0, math.pi/2)
    gl = p['glass_line']+.02
    w = T+'Lobby and entrances'
    logo('Door logo', (gl+.012, -11.76, 4.617), .705, 90, w, .004)
    text('Door KMITL', 'KMITL', 'letters_red', (gl, -9.3, 4.85), e, .95, .30, w, .004)
    text('Door FIGHT', 'FIGHT', 'letters_white', (gl, -9.3, 4.45), e, .95, .30, w, .004)


def outside(DET, text):
    """Terrace, stairs, sign wall, pool."""
    w = T+'Terrace and stairs'
    g = Geo()
    q = [tuple(p) for p in DET['terrace_east']['polygon']]
    g.prism(q, 0, 2.9, 'concrete', top='aggregate', bottom=False)
    g.box(32.0, -10.61, 2.9, 43.1, -10.19, 2.932, 'granite', 'z')
    g.prism(DET['planting_strip']['polygon'], 0, 2.76, 'concrete', bottom=False, cap=False)
    g.prism(DET['landing_east']['polygon'], 0, 2.06, 'concrete', top='aggregate', bottom=False)
    for i, b in enumerate(DET['terrace_walls']['boxes']+DET['stair_walls']['boxes']):
        x0, y0, x1, y1 = bounds(b['polygon'])
        x0 -= .04*(x0 == 49.1)                                          # the raised pavement ends on the same line
        g.box(x0, y0, b['z'][0], x1, y1, b['z'][1]-.08, 'concrete', 'zZ')
        g.box(x0-.03, y0-.03, b['z'][1]-.08, x1+.03, y1+.03, b['z'][1], 'slab_edge')
    x0, y0, x1, y1 = bounds(DET['planter_south_east']['polygon'])
    g.prism(DET['planter_south_east']['polygon'], 0, 2.0, 'concrete', bottom=False, cap=False)

    def step(x0, y0, x1, y1, z, h):
        g.box(x0, y0, z-h, x1, y1, z-.05, 'aggregate', 'zZ')
        g.box(x0-.02 if x0 > 40 else x0, y0-.025, z-.05, x1+.025, y1, z, 'aggregate')
    s = DET['stairs_east_upper']
    x0, y0, x1, y1 = bounds(s['footprint'])
    rise, tread = (s['z'][1]-s['z'][0])/s['risers'], (x1-x0)/(s['risers']-1)
    for i in range(1, s['risers']):
        g.box(x0, y0, 1.9, x1-tread*(i-1), y1, s['z'][0]+rise*i, 'aggregate', 'zxyY')
        g.box(x1-tread*(i-1)-.004, y0+.002, s['z'][0]+rise*i-.05, x1-tread*(i-1)+.032, y1-.002, s['z'][0]+rise*i+.002, 'plinth')
    s = DET['stairs_east_lower']
    (a, b), t, we, n = s['inner'], s['tread'], s['west_end'], s['north_end']
    lv = s['levels']+[s['bottom']]
    for i in range(1, len(s['levels'])):
        o, q, z, zn = t*i, t*(i-1), lv[i], lv[i+1]
        L = [(we, b-o), (a+o, b-o), (a+o, n), (a+q, n), (a+q, b-q), (we, b-q)]
        g.prism(L, 0, z, 'aggregate', bottom=False)
        g.tube([(we, b-o, z-.03), (a+o, b-o, z-.03), (a+o, n, z-.03)], .032, 'plinth', 6)
    # south stair with its side walls and rails
    s = DET['stairs_south']
    (xa, xb), sw = s['x'], s['side_walls']
    for f, fl in enumerate(s['flights']):
        y, t, n, (za, zb) = fl['first_riser_y'], fl['tread'], fl['risers'], fl['z']
        back = s['flights'][f+1]['first_riser_y'] if f+1 < len(s['flights']) else s['top_y']
        for i in range(n):
            z = za+(zb-za)*(i+1)/n-(.004 if back == s['top_y'] and i == n-1 else 0)
            a, wall = y+t*i, sw['profile'][0][0]
            if f == 0 and i < 2:                                         # the lowest steps run past the ends of the side walls
                e = sw['thickness']
                g.box(xa-e, a, max(za-.4, 0), xb+e, wall, z-.05, 'aggregate', 'zZY')
                g.box(xa-e, a-.03, z-.05, xb+e, wall, z, 'aggregate', 'Y')
                a = wall+.03
            g.box(xa, a, max(za-.4, 0), xb, back, z-.05, 'aggregate', 'zZYxX')
            g.box(xa, a-.03, z-.05, xb, back, z, 'aggregate', 'YxX')
    pool = [tuple(p) for p in DET['pool']['polygon']]
    pool_y = min(p[1] for p in pool if p[0] < xa)
    pr = [tuple(p) for p in sw['profile']]
    line = pr+[(-27.4, 1.35), (pool_y, 1.35), (pool_y, 0), (pr[0][0], 0)]
    for x in (xa-sw['thickness'], xb):
        A, C = x, x+sw['thickness']
        n = len(line)
        g.face([(C, *p) for p in line][::-1], 'concrete')
        g.face([(A, *p) for p in line], 'concrete')
        for i in range(n):
            p, q = line[i], line[(i+1) % n]
            g.face([(A, *p), (A, *q), (C, *q), (C, *p)][::-1], 'slab_edge' if i < len(pr)-1 else 'concrete')
        r, m = s['handrails'], (A+C)/2
        g.tube([(m, *p) for p in r['profile']], r['diameter']/2, 'steel_dark', 12)
        for y in r['posts_y']:
            e = [next(za+(zb-za)*(y-ya)/(yb-ya) for (ya, za), (yb, zb) in zip(l, l[1:]) if ya <= y <= yb) for l in (pr, r['profile'][1:])]
            g.box(m-.03, y-.05, e[0]-.05, m+.03, y+.05, e[1], 'steel_dark', 'z')
        for y in (-34.6, -31.4):
            sx = C if x < 13 else A
            g.cyl(sx, y, 0, 0, .1, 'steel')
    s = DET['sign_wall']
    x0, y0, x1, y1 = bounds(s['footprint'])
    c0, c1 = s['coping']
    g.box(x0, y0, 0, x1, y1, c0-.012, 'concrete', 'zZ')
    g.box(x0-.03, y0-.03, c0, x1+.03, y1+.03, c1, 'slab_edge')
    g.box(x0+.02, y0+.02, c0-.012, x1-.02, y1-.02, c0, 'slot_dark', 'zZ')
    for i, q in enumerate(s['text']):
        text(f'Sign {i+1}', q['text'], 'letters_bronze', (sum(q['x'])/2, y0-.045, q['z'][0]), (math.pi/2, 0, 0), q['x'][1]-q['x'][0], q['z'][1]-q['z'][0], w, .04)
    # pool: wet granite walls, water runs over the edge
    p, rim = DET['pool'], DET['pool']['rim']
    c = ccw(pool)
    g.prism(c, 0, rim-.035, 'granite_wet', bottom=False, cap=False)
    inn = inset(c, .35)
    n = len(c)
    for i in range(n):
        k = (i+1) % n
        g.face([(*c[i], rim-.035), (*c[k], rim-.035), (*inn[k], rim-.035), (*inn[i], rim-.035)], 'granite_wet')
    g.build('Terrace, stairs and sign wall', w)
    water(c, rim)
    g, p = Geo(), DET['pump_slab']
    mats.plain('pump_slab', '#4FA583', .62)                             # colours compared with the photo T14
    mats.plain('pump_pipe', '#338A62', .42)
    mats.plain('valve_grey', '#8A969B', .48, .35)
    mats.plain('pump_side', '#565E54', .9)
    g.prism(p['polygon'], 0, p['z'][1], 'pump_side', top='pump_slab', bottom=False)
    a, b = p['pipe']['path']
    g.tube([(*a, .62), (*b, .62), (b[0]+2.2, b[1]+.9, .62), (b[0]+2.5, b[1]+1.0, .4)], .125, 'pump_pipe', 16)
    k = math.hypot(b[0]-a[0], b[1]-a[1])
    dx, dy = (b[0]-a[0])/k, (b[1]-a[1])/k
    for x, y in p['valves']:                                            # gate valve: body between two green flanges, bonnet, spindle
        for d0, d1, r, m in ((-.13, .13, .16, 'valve_grey'), (-.18, -.13, .215, 'pump_pipe'), (.13, .18, .215, 'pump_pipe')):
            g.tube([(x+dx*d0, y+dy*d0, .62), (x+dx*d1, y+dy*d1, .62)], r, m, 16)
        g.cyl(x, y, .70, .84, .125, 'valve_grey', 14)
        g.cyl(x, y, .84, .88, .19, 'valve_grey', 14, bottom=True)
        g.cyl(x, y, .88, 1.08, .13, 'valve_grey', 14, .05)
        g.cyl(x, y, 1.08, 1.18, .035, 'valve_grey', 8)
    g.box(p['polygon'][0][0]+.6, -27.2, .45, p['polygon'][0][0]+2.4, -25.6, .53, 'pump_slab')
    g.build('Fountain pump', w)


def water(poly, rim):
    """Water surface with ripples and foam, one tall jet that breaks into drops and a row of low foam jets.
    Places and heights are solved from two photos of the tour (T14 and the start page), the wind blows to the north-east there."""
    import bmesh
    import numpy as np
    x0, y0, x1, y1 = bounds(poly)
    x, y, h, lean = 33.06, -29.4, 6.05, (.40, .50)
    low = [(17.3, .45), (21.5, .5), (25.35, .5), (29.35, .55), (31.75, .55), (35.1, .5)]
    me = bpy.data.meshes.new('Pool water')
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((*q, rim)) for q in poly])
    bm.normal_update()
    for no, a, b in (((1, 0, 0), x0, x1), ((0, 1, 0), y0, y1)):
        for i in range(1, math.ceil((b-a)*4)):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=[v*(a+i/4) for v in no], plane_no=no)
    bm.to_mesh(me)
    bm.free()
    spots = [(x+.35, y+.4, 2.4)]+[(a, y, 1.0) for a, _ in low]
    me.attributes.new('foam', 'FLOAT', 'POINT').data.foreach_set('value', [max(0, 1-min(math.hypot(v.co.x-a, v.co.y-b)/r for a, b, r in spots))**.6 for v in me.vertices])
    me.materials.append(mats.get('water'))
    V, F, dens, mist = [], [], [], []

    def skin(x, y, h, soft, n, rows, prof, lean=(0, 0)):
        """Soft skin of a jet. prof: share of the height, radius, cover."""
        k, (t_, r_, d_) = len(V), zip(*prof)
        for j in range(rows):
            t = t_[-1]*j/(rows-1)
            r, d = np.interp(t, t_, r_), np.interp(t, t_, d_)
            for i in range(n):
                a = 2*math.pi*i/n
                q = r*(1+.13*math.sin(2*a+9*t+x)+.10*math.sin(5*a-14*t))
                V.append((x+lean[0]*t*t+q*math.cos(a), y+lean[1]*t*t+q*math.sin(a), rim+h*t))
                dens.append(d)
                mist.append(soft)
        F.extend((k+j*n+i, k+j*n+(i+1) % n, k+(j+1)*n+(i+1) % n, k+(j+1)*n+i) for j in range(rows-1) for i in range(n))

    def drop(p, v):
        """Small bright quad that points along its path."""
        w, v = R.uniform(.004, .011), np.array(v)/np.linalg.norm(v)
        s = np.cross(v, [R.gauss(0, 1) for _ in range(3)])
        s, v, k = s/np.linalg.norm(s)*w, v*w*R.uniform(1.2, 3.2), len(V)
        V.extend(tuple(p+q) for q in (-v-s, s-v, v+s, v-s))
        F.append((k, k+1, k+2, k+3))
        dens.extend([R.uniform(.6, 1)]*4)
        mist.extend([0]*4)
    skin(x, y, h, .8, 14, 18, [(0, .10, .85), (.1, .09, .8), (.3, .11, .75), (.5, .15, .65), (.7, .20, .55), (.88, .22, .35), (1, .14, 0)], lean)
    skin(x, y, h, 1.2, 16, 16, [(0, .18, .6), (.1, .17, .55), (.3, .21, .48), (.5, .29, .40), (.7, .37, .34), (.88, .38, .20), (.99, .28, 0)], lean)
    skin(x+.05, y+.06, h, 1.6, 18, 14, [(0, .36, .25), (.15, .35, .24), (.35, .42, .20), (.6, .52, .16), (.8, .54, .10), (.96, .44, 0)], [q*1.5 for q in lean])
    skin(x+.15, y+.2, .8, .9, 18, 6, [(0, 1.05, .10), (.2, .85, .22), (.6, .5, .16), (1, .25, 0)])
    for _ in range(2300):                                              # drops in the rising water
        t, a, r = R.uniform(.02, 1.05), R.uniform(0, 6.28), 1
        r = R.gauss(0, .06+.17*t)
        drop((x+lean[0]*t*t+r*math.cos(a), y+lean[1]*t*t+r*math.sin(a), rim+h*t), (R.gauss(0, .2), R.gauss(0, .2), 1))
    for _ in range(4300):                                              # drops that fall, carried away by the wind
        t, a, r, k = R.uniform(.25, 1)**.5, R.uniform(0, 6.28), R.uniform(.05, .8), R.uniform(.1, 1.2)
        s = math.sqrt(h*t/4.9)*R.random()
        vx, vy = r*math.cos(a)+.55*k, r*math.sin(a)+.7*k
        drop((x+lean[0]*t*t+vx*s, y+lean[1]*t*t+vy*s, rim+h*t-4.9*s*s), (vx, vy, -9.8*s-.3))
    for a, b in low:
        skin(a, y, b, .2, 10, 9, [(0, .16, 1), (.3, .14, 1), (.7, .12, 1), (.9, .09, 1), (1, .03, 1)])
        skin(a, y, b, .9, 10, 6, [(0, .30, .5), (.3, .21, .6), (.7, .17, .5), (1.15, .07, 0)])
        for _ in range(110):
            t, c, r = R.uniform(.05, 1.25), R.uniform(0, 6.28), abs(R.gauss(0, .13))
            drop((a+r*math.cos(c), y+r*math.sin(c), rim+b*t), (R.gauss(0, .5), R.gauss(0, .5), 1))
    fm = bpy.data.meshes.new('Fountain')
    fm.from_pydata(V, [], F)
    fm.shade_smooth()
    fm.materials.append(mats.get('spray'))
    for key, a in (('dens', dens), ('mist', mist)):
        fm.attributes.new(key, 'FLOAT', 'POINT').data.foreach_set('value', a)
    for m in (me, fm):
        o = bpy.data.objects.new(m.name, m)
        o.location = SHIFT
        col(T+'Terrace and stairs').objects.link(o)


def bilinear(rect, t):
    x0, y0, x1, y1 = rect

    def f(x, y):
        u, v = (x-x0)/(x1-x0), (y-y0)/(y1-y0)
        return (t['sw']*(1-u)+t['se']*u)*(1-v)+(t['nw']*(1-u)+t['ne']*u)*v
    return f


def gate(DET, text):
    w, g, canopy = T+'Gate canopy', Geo(), DET['gate_canopy']
    deck = {q['id']: bounds(q['polygon']) for q in canopy['decks']}
    for q in canopy['decks']:
        r = deck[q['id']]
        g.prism(q['polygon'], q['soffit'], bilinear(r, q['top']), 'metal_panel', bottom=False)
        x0, y0, x1, y1 = r
        s, e = q['soffit'], .35
        for a, b, c, d in ((x0, y0, x1, y0+e), (x0, y1-e, x1, y1), (x0, y0+e, x0+e, y1-e), (x1-e, y0+e, x1, y1-e)):
            g.box(a, b, s-.001, c, d, s, 'metal_panel', 'xXyYZ')
        g.box(x0+e, y0+e, s+.06, x1-e, y1-e, s+.07, 'perforated', 'xXyYZ')
        for a, b, c, d in ((x0+e, y0+e, x1-e, y0+e), (x1-e, y0+e, x1-e, y1-e), (x1-e, y1-e, x0+e, y1-e), (x0+e, y1-e, x0+e, y0+e)):
            g.face([(a, b, s), (c, d, s), (c, d, s+.07), (a, b, s+.07)], 'metal_panel')
    s = canopy['pylons']
    (f0, f1), (t0, t1), z0, z1 = s['foot_x'], s['top_x'], s['plinth'], s['top_z']
    for i, (a, b) in enumerate(s['y']):
        v = [(f0, a, z0), (f1, a, z0), (f1, b, z0), (f0, b, z0), (t0, a, z1), (t1, a, z1), (t1, b, z1), (t0, b, z1)]
        for q in ([0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0]):
            g.face([v[k] for k in q], 'metal_panel')
        g.box(f0-.2, a-.2, 0, f1+.2, b+.2, z0-.1, 'plinth')
        for x in (f0+.15, f0+.6, f1-.6, f1-.15):
            g.cyl(x, (a+b)/2, z0-.1, z0, .07, 'steel_dark', 10)
    s = canopy['rods']
    for x in s['x']:
        for y in s['y']:
            g.cyl(x, y, *s['z'], s['diameter']/2, 'steel', 12)
    g.build('Gate canopy', w)
    for i, q in enumerate(canopy['letters']):
        south = q['side'] == 'south'
        y = deck['south'][1]-.05 if south else deck['north'][3]+.05
        rot = (math.pi/2, 0, 0 if south else math.pi)
        m = 'letters_red' if q['color'] == 'red' else 'letters_dark'
        (xa, xb), (za, zb) = q['x'], q['z']
        if '▷' not in q['text']:
            text(f'Gate letters {i+1}', q['text'], m, ((xa+xb)/2, y, za), rot, xb-xa, zb-za, w, font='Kanit-Bold.ttf')
            continue
        n = xb-xa                                             # FIGHT, play sign, TOGETHER
        sg = 1 if south else -1
        c = (xa+xb)/2
        text(f'Gate letters {i+1}a', 'FIGHT', m, (c-sg*n*.34, y, za), rot, n*.3, (zb-za)*.72, w, font='Kanit-Bold.ttf')
        text(f'Gate letters {i+1}b', 'TOGETHER', m, (c+sg*n*.24, y, za), rot, n*.5, (zb-za)*.72, w, font='Kanit-Bold.ttf')
        t = Geo()
        z, r, k = (za+zb)/2-.06, .3, c-sg*n*.11
        tri = [(k-sg*r*.55, z-r*.85), (k+sg*r*.95, z), (k-sg*r*.55, z+r*.85)]
        for s0, s1, mm, d in ((1.0, .0, m, 0), (.55, 0, 'letters_red', .015)):
            cx = sum(p[0] for p in tri)/3
            t.face([(cx+(p[0]-cx)*s0, y-sg*(.03+d), z+(p[1]-z)*s0) for p in tri], mm)
        t.build(f'Gate letters {i+1}c', w, weld=0)

    # barrier posts and booth of the car gate
    g = Geo()
    for x, y in ((-55.9, -18.3), (-59.7, -21.6), (-52.3, -21.9)):
        g.box(x-.16, y-.22, 0, x+.16, y+.22, 1.12, 'steel_dark')
        g.box(x-.14, y-.24, .78, x+.14, y-.2, 1.02, 'glass_dark')
    for x, y, d in ((-59.7, -21.6, 1), (-55.9, -18.3, 1)):
        for k in range(8):
            g.box(x+d*(.2+k*.42), y+.24, .9, x+d*(.2+(k+1)*.42), y+.28, .99, 'paint_red' if k % 2 == 0 else 'white_plastic')
    isl = [(-56.25, -19.0), (-55.55, -19.0), (-55.55, -9.0), (-56.25, -9.0)]
    g.prism(isl, 0, .16, 'plinth', bottom=False)
    g.build('Gate barriers', w)

    # motorbike shelter
    s, g = DET['motorbike_shelter'], Geo()
    x0, _, x1, _ = bounds(s['footprint'])
    for a, b in zip(s['valleys_y'], s['valleys_y'][1:]):
        arch = [(a+(b-a)*k/14, s['valley']+(s['crown']-s['valley'])*math.sin(math.pi*k/14)) for k in range(15)]
        u = 0
        for p, q in zip(arch, arch[1:]):
            n = math.hypot(q[0]-p[0], q[1]-p[1])
            uv = [(x0, u), (x1, u), (x1, u+n), (x0, u+n)]
            g.face([(x0, *p), (x1, *p), (x1, *q), (x0, *q)], 'corrugated', uv, True)
            g.face([(x0, *p), (x0, *q), (x1, *q), (x1, *p)], 'corrugated', [uv[0], uv[3], uv[2], uv[1]], True)
            u += n
        for x in (x0+.03, x1-.03):
            e = [(a, s['eave'])]+arch+[(b, s['eave'])]
            for f in (e, e[::-1]):
                g.face([(x, *p) for p in f], 'corrugated', [(p[0], p[1]) for p in f])
        for k in range(1, 5):
            x = x0+(x1-x0)*k/5
            g.tube([(x, *p) for p in arch], .03, 'steel_dark', 5)
        g.tube([(x0, a+.02, s['valley']-.05), (x1, a+.02, s['valley']-.05)], .05, 'steel_dark', 6)
    for x, y in s['columns']+[[x1-.4, q] for q in s['valleys_y'][1:-1]]:
        g.cyl(x, y, .5, s['valley'], s['column_diameter']/2, 'steel', 12)
        g.cyl(x, y, .5, 1.9, s['column_diameter']/2+.006, 'hazard', 12)
    g.build('Motorbike shelter', T+'Motorbike shelter')


def auditorium(PART, DET, FAC, B):
    g, p = Geo(), PART['auditorium_hall']
    (xa, za), (xb, zb) = p['roof_slope']['at']
    top = lambda x, y: za+(zb-za)*(x-xa)/(xb-xa)
    poly = ccw(p['polygon'])
    base = p['base']['z']
    g.prism(poly, base, top, 'metal_wall', top='roof', bottom=False)
    g.prism(inset(poly, -.05), 0, base, 'plinth', bottom=False)
    q = inset(poly, -.12)
    for a, b in zip(q, q[1:]+q[:1]):
        g.tube([(*a, top(*a)+.03), (*b, top(*b)+.03)], .07, 'steel', 6)
    f = PART['auditorium_foyer']
    x0, y0, x1, y1 = bounds(f['polygon'])
    pl = plane(FAC['E_foyer'])
    w = FAC['E_foyer']['windows'][0]
    a0, a1 = 15.75, w['along'][1]
    n = round((a1-a0)/w['pane'])
    g.box(x0, y0, f['z0'], x1, y1, f['z1'], 'wall_smooth', 'X', top='roof')
    pl.box(g, a0, a1, f['z0'], 3.9, -.3, .0, 'wall_smooth', 'x')
    pl.box(g, a0, a1, w['z'][1], f['z1']-.03, -.3, .0, 'wall_smooth', 'x')
    glass(g, pl, w, .08, 'glass_curtain', (a1-a0)/n, floor=3.9, a=(a0, a1))
    bars(g, pl, a0, a1-.015, *w['z'], .08, [a0+(a1-a0)*k/n for k in range(1, n)], w['transoms'], .07, .07)
    s = FAC['E_foyer']['slabs'][0]
    pl.box(g, *s['along'], *s['z'], -.05, s['projection'], 'slab_edge')
    pl.box(g, *s['along'], f['z1']-.1, f['z1']+.14, -.05, .35, 'slab_edge')
    s = DET['auditorium_fin']
    path = [tuple(q) for q in s['path']]
    line = path+offset(path, s['thickness'])[::-1]
    g.prism(line, s['z'][0], s['z'][1]+.04, 'wall_smooth', bottom=False)
    x0, y0, x1, y1 = bounds(PART['auditorium_canopy']['polygon'])
    g.box(x0, y0, 4.1, x1, y1, 5.2, 'wall_smooth')
    q = FAC['W_auditorium']['louvres'][0]
    plane(FAC['W_auditorium']).box(g, *q['along'], *q['z'], -.02, .05, 'louvre')
    # small windows, down pipes and air conditioners make the plain sheet wall readable
    W, N = Plane('x', -6.6, -1), Plane('y', 37.4, 1)
    for a in (21.0, 27.0, 33.2):
        W.box(g, a, a+.09, base, za-.05, .0, .09, 'white_plastic')
    for a in (-4.0, 4.5, 12.0):
        N.box(g, a, a+.09, base, top(a, 0)-.05, .0, .09, 'white_plastic')
    N.box(g, 8.0, 9.8, .5, 2.75, .0, .06, 'paint_grey')
    for a in (-5.8, -2.6, 5.6):
        ac_unit(g, matrix(a, 37.95, 1.5, math.pi))
    g.build('Auditorium', T+'Auditorium')


def ac_unit(g, m=None, w=.9, h=.75, d=.36):
    """Outdoor unit of an air conditioner with a fan grille on its -y side."""
    a = Geo()
    a.box(-w/2, -d/2, .06, w/2, d/2, h, 'ac_metal')
    n, r, cx, cz = 20, h*.36, -w*.12, h*.53
    a.face([(cx+r*math.cos(2*math.pi*k/n), -d/2-.006, cz+r*math.sin(2*math.pi*k/n)) for k in range(n)], 'slot_dark')
    for k in (1, .66, .33):
        a.tube([(cx+r*k*math.cos(2*math.pi*i/16), -d/2-.02, cz+r*k*math.sin(2*math.pi*i/16)) for i in range(16)], .008, 'ac_metal', 4, closed=True)
    a.box(cx-r, -d/2-.024, cz-.008, cx+r, -d/2-.016, cz+.008, 'ac_metal')
    a.box(cx-.008, -d/2-.024, cz-r, cx+.008, -d/2-.016, cz+r, 'ac_metal')
    for x in (-w*.36, w*.36):
        a.box(x-.03, -d/2, 0, x+.03, d/2, .06, 'steel_dark')
    g.add(a, m)


def on_roof(DET, text):
    w, g = T+'Roof', Geo()
    zr = 30.62
    for i, b in enumerate(DET['cooling_towers']['boxes']):
        x0, y0, x1, y1 = bounds(b['polygon'])
        z0, z1 = b['z']
        g.box(x0, y0, z0+.5, x1, y1, z1, 'white_plastic')
        g.box(x0-.02, y0+.3, z0+.7, x0+.02, y1-.3, z0+1.9, 'louvre')
        g.box(x0+.3, y0-.02, z0+.7, x1-.3, y0+.02, z0+1.9, 'louvre')
        g.box(x0+.3, y1-.02, z0+.7, x1-.3, y1+.02, z0+1.9, 'louvre')
        for x in (x0+.2, x1-.2):
            for y in (y0+.2, y1-.2):
                g.box(x-.08, y-.08, z0, x+.08, y+.08, z0+.5, 'steel_dark')
        cx, cy = (x0+x1)/2, (y0+y1)/2
        g.cyl(cx, cy, z1, z1+.45, 1.25, 'roof_red', 32, 1.15, cap=False)
        g.cyl(cx, cy, z1+.12, z1+.14, 1.18, 'slot_dark', 32)
        for k in range(4):
            c, s = math.cos(k*math.pi/2), math.sin(k*math.pi/2)
            g.tube([(cx+c*.15, cy+s*.15, z1+.36), (cx+c*1.15, cy+s*1.15, z1+.36)], .03, 'steel', 6)
        g.cyl(cx, cy, z1+.2, z1+.55, .16, 'paint_green', 12)
    for y in (6.6, 13.0):
        g.tube([(-45.5, y, 27.0), (-30, y, 27.0), (-30, y, 26.2)], .14, 'steel', 10)
    s = DET['skylight']
    x0, y0, x1, y1 = bounds(s['footprint'])
    bw, zl, zh = (x1-x0)/s['bays'], zr, s['z'][1]
    for i in range(s['bays']):
        a = x0+i*bw
        g.face([(a, y1, zl), (a, y0, zl), (a, y0, zh), (a, y1, zh)], 'glass_window', [(0, 0), (3, 0), (3, 1.2), (0, 1.2)], room=[(200+y, 0) for y in (0, 5, 5, 0)])
        g.face([(a, y0, zh), (a+bw, y0, zl), (a+bw, y1, zl), (a, y1, zh)], 'roof')
        g.face([(a, y0, zl), (a+bw, y0, zl), (a, y0, zh)], 'roof')
        g.face([(a, y1, zh), (a+bw, y1, zl), (a, y1, zl)], 'roof')
    for j, b in enumerate(DET['solar_panels']['rows']):
        x0, y0, x1, y1 = bounds(b)
        z, lift = zr+.18, .10
        g.face([(x0, y0, z), (x1, y0, z), (x1, y1, z+lift), (x0, y1, z+lift)], 'solar', [(0, 0), (x1-x0, 0), (x1-x0, y1-y0), (0, y1-y0)])
        g.face([(x0, y0, z-.04), (x1, y0, z-.04), (x1, y0, z), (x0, y0, z)], 'steel')
        g.face([(x1, y0, z-.04), (x1, y1, z+lift-.04), (x1, y1, z+lift), (x1, y0, z)], 'steel')
        g.face([(x0, y1, z+lift-.04), (x0, y0, z-.04), (x0, y0, z), (x0, y1, z+lift)], 'steel')
        for x in range(int(x0)+1, int(x1), 3):
            g.box(x-.03, y0+.1, zr-.02, x+.03, y1-.1, z-.02, 'steel', 'z')
    # condensers, pipes, tanks and hatches seen on the satellite pictures
    for x, y in ((-22.5, -9.4), (-20.6, -9.4), (-18.7, -9.4), (-22.0, -11.6), (-20.0, -11.6), (-18.0, -11.8), (-21.0, -13.6), (-18.8, -13.6)):
        g.box(x-.75, y-.55, zr, x+.75, y+.55, zr+1.25, 'ac_metal')
        g.cyl(x-.35, y, zr+1.25, zr+1.32, .3, 'slot_dark', 20)
        g.cyl(x+.35, y, zr+1.25, zr+1.32, .3, 'slot_dark', 20)
    for x, y in ((-19.6, -18.9), (-18.3, -18.8), (-7.6, -19.0), (-6.2, -19.0), (-4.8, -18.9)):
        ac_unit(g, matrix(x, y, zr, .1), 1.0, .85, .4)
    g.tube([(-23, -8.4, zr+.15), (-12.5, -8.4, zr+.15), (-12.5, -10, zr+.15)], .07, 'steel', 8)
    for x in (22.6, 24.6):
        for y in range(-24, -7, 2):
            ac_unit(g, matrix(x+(y % 4)*.08, y+.3, 20.62, math.pi/2+(.02*(y % 3))), 1.0, .95, .4)
    for y in range(-19, -7, 3):
        ac_unit(g, matrix(-44.6, y, 24.75, -math.pi/2), 1.0, .95, .4)
        ac_unit(g, matrix(-42.9, y+.6, 24.75, -math.pi/2), 1.0, .95, .4)
    g.tube([(-45.6, -20, 24.9), (-45.6, -6, 24.9), (-42, -6, 24.9)], .06, 'steel', 8)
    for x, y in ((45.5, 7.0), (47.3, 9.2)):
        g.box(x-.6, y-.6, zr, x+.6, y+.6, zr+.55, 'white_plastic')
    for k in range(3):                                        # water tanks on the core tower
        g.cyl(10.0+k*2.9, 1.5, 38.3, 40.1, 1.05, 'steel', 28, .95)
    g.tube([(16.8, -4.8, 38.3), (16.8, -4.8, 44.0)], .035, 'steel', 6)
    g.tube([(16.8, -4.8, 44.0), (16.8, -4.8, 45.6)], .012, 'steel', 5)
    g.box(16.3, -4.83, 42.2, 17.3, -4.77, 42.26, 'steel')
    g.build('Roof equipment', w)
    # seal on the core tower
    s, g = DET['seal'], Geo()
    r, (cx, cy, cz) = s['diameter']/2, s['center']
    for q, d, m in ((r, .1, 'letters_bronze'), (r*.86, .13, 'letters_red'), (r*.62, .16, 'letters_bronze'), (r*.52, .17, 'letters_white')):
        n = 48
        ring = [(cx-q*math.cos(2*math.pi*k/n), cy+d, cz+q*math.sin(2*math.pi*k/n)) for k in range(n)]
        g.face(ring, m)
        for k in range(n):
            a, b = ring[k], ring[(k+1) % n]
            g.face([(a[0], cy, a[2]), (b[0], cy, b[2]), b, a][::-1], m, smooth=True)
    g.build('Institute seal', w)
    s = DET['north_lettering']
    text('North lettering', s['text'], 'letters_blue', (sum(s['x'])/2, 15.52, s['z'][0]), (math.pi/2, 0, math.pi), s['x'][1]-s['x'][0], s['z'][1]-s['z'][0], w, .05, 'Kanit-Bold.ttf')
    g = Geo()
    for x in range(-20, 18, 2):
        g.box(x-.03, 15.03, 29.62, x+.03, 15.53, 29.67, 'steel_dark')
    g.box(-21, 15.47, 29.6, 17.8, 15.54, 29.64, 'steel_dark')
    g.build('North lettering rail', w)
    # iT logo on the west tower
    logo('West logo', (-49.8, 7.0, 33.05), 2.33, -90, w, .12, .012)
    # balconies for air conditioners beside the west tower
    g = Geo()
    for b in DET['west_balcony']['boxes']:
        x0, y0, x1, y1 = bounds(b['polygon'])
        lou = b.get('material') == 'louvre'
        g.box(x0, y0, b['z'][0], x1, y1, b['z'][1], 'louvre' if lou else 'slab_edge')
        if not lou:
            g.box(x0, y0, b['z'][1], x0+.05, y1, b['z'][1]+.95, 'louvre')
            for y in (1.2, 2.4):
                ac_unit(g, matrix(-48.1, y, b['z'][1], -math.pi/2), .85, .7, .34)
    g.build('West balconies', T+'Walls')


def parking(B, text):
    G, w, g = B['ground_level'], T+'Parking under the building', Geo()
    zf, zc = G['floor']['z'], G['ceiling']
    x0, y0, x1, y1 = -38.2, -26.23, -6.7, 14.98
    g.box(x0, y0, zf-.3, x1, y1, zf, 'concrete_floor', 'xXz')
    g.box(x0-.02, y0, zc-.45, x1+.02, y1, zc-.44, 'ceiling_parking', 'xXyYZ')
    # inner faces of the rooms around the hall
    pw, pe = Plane('x', x0, 1), Plane('x', x1, -1)
    pw.rect(g, -26.28, 15.03, zf, zf+1.3, 'paint_blue_grey')
    pw.rect(g, -26.28, 15.03, zf+1.3, zc, 'paint_light_blue')
    for a in (-22.0, -16.2, -3.5, 2.5, 8.6):
        pw.box(g, a, a+2.6, zf, zf+2.5, 0, .05, 'louvre')
        pw.box(g, a-.08, a+2.68, zf+2.5, zf+2.62, 0, .09, 'steel_dark')
    q, s = G['entrance']['glass'], G['entrance']['sign']
    ga, gb = q['along']
    for a, b, m in ((-26.28, ga, 'paint_light_blue'), (s['along'][1], 15.03, 'paint_light_blue'), (gb, s['along'][0], 'paint_light_blue')):
        pe.rect(g, a, b, zf, zc, m)
    pe.rect(g, ga, s['along'][1], 3.98, zc, 'paint_light_blue')
    for x in (-10.0,):
        pass
    for i, p in enumerate(G['piers']):
        a = bounds(p['polygon'])
        g.box(a[0], a[1], p['z'][0], a[2], a[3], p['z'][1], 'wall', 'zZ' if p['z'][0] == 0 else 'Z')
    g.box(x0, 14.5, zc-.46, x1, 15.02, 4.15, 'soffit', 'xXYZ')
    k = G['columns']
    sx, sy = k['size'][0]/2, k['size'][1]/2
    for x in k['x']:
        for y in k['y']:
            near = x == -14.2
            g.box(x-sx, y-sy, zf+1.3, x+sx, y+sy, zc, 'paint_light_blue' if near else 'wall_smooth', 'zZ')
            g.box(x-sx-.012, y-sy-.012, zf, x+sx+.012, y+sy+.012, zf+1.3, 'paint_light_blue' if near else 'paint_blue_grey', 'z')
            for a in (-1, 1):
                for b in (-1, 1):
                    cx, cy = x+a*(sx+.012), y+b*(sy+.012)
                    g.box(cx-.05*(a > 0)-.01*(a < 0), cy-.05*(b > 0)-.01*(b < 0), zf+.1, cx+.05*(a < 0)+.01*(a > 0), cy+.05*(b < 0)+.01*(b > 0), zf+1.2, 'hazard')
    # bays, wheel stops, lamps, ducts
    def lines(xa, xb, ys):
        for y in ys:
            g.box(xa, y-.05, zf, xb, y+.05, zf+.004, 'conc_white', 'z')
    bay = [y for y in (-24.6, -22.2, -19.8, -17.4, -13.0, -10.6, -8.2, -5.3, -2.9, -.5, 1.9, 4.2, 7.4, 9.8, 12.2)]
    lines(-15.0, -10.2, bay)
    lines(-26.0, -21.0, bay)
    lines(-31.0, -26.2, bay)
    lines(-38.0, -36.2, bay)
    for a, b in zip(bay, bay[1:]):
        if b-a < 2.6:
            m = (a+b)/2
            for x in (-11.2, -25.4, -26.8):
                for i in range(5):
                    y = m-.9+i*.36
                    g.box(x-.09, y, zf, x+.09, y+.36, zf+.12, 'paint_red' if i % 2 == 0 else 'white_plastic', 'z')
    for x in (-18.0, -34.0, -28.4, -23.6, -12.6, -9.0):
        for i in range(-24, 14, 5):
            y = i+.6
            g.box(x-.05, y, zc-.56, x+.05, y+1.25, zc-.50, 'tube_light')
            g.box(x-.09, y-.03, zc-.50, x+.09, y+1.28, zc-.45, 'white_plastic', 'Z')
    for y, r in ((-20.6, .28), (-21.4, .22), (9.6, .28)):
        g.tube([(-37.8, y, zc-.85), (-19.5, y, zc-.85), (-18.9, y+.5, zc-.85), (-18.9, y+5.0, zc-.85)], r, 'steel', 18)
        for x in range(-36, -20, 3):
            g.tube([(x, y-r, zc-.45), (x, y-r-.01, zc-.85-r), (x, y+r+.01, zc-.85-r), (x, y+r, zc-.45)], .015, 'steel_dark', 5)
    for y in (-14.2, 3.2):
        g.box(-37.8, y-.2, zc-.72, -7.2, y+.2, zc-.66, 'steel_dark')
    g.build('Parking hall', w)

    # entrance hall behind the glass: seen from the parking, simplified
    h = Geo()
    pl = pe
    lob, z1 = 4.6, q['z'][1]
    pl.rect(h, ga, gb, zf, z1, 'glass_clear', .0)
    v = q['mullions']
    bars(h, pl, ga, gb, zf, z1, 0, v, [q['transom']], .08, .05)
    h.box(-6.6, ga-.2, zf-.05, -6.6+lob, gb+.2, zf, 'concrete_floor', 'xXyYz')
    h.box(-6.6, ga-.2, z1, -6.6+lob, gb+.2, z1+.02, 'soffit', 'xXyYZ')
    Plane('y', ga-.1, 1).rect(h, -6.6, -6.6+lob, zf, z1, 'orange_wall')
    Plane('y', gb+.1, -1).rect(h, -6.6, -6.6+lob, zf, z1, 'wall_smooth')
    Plane('x', -6.6+lob, -1).rect(h, ga-.1, gb+.1, zf, z1, 'orange_wall')
    n = 11
    for i in range(n):                                        # terracotta stair up to the lobby
        x = -5.6+i*.33
        h.box(x, -6.9, zf, -6.6+lob, -2.2, zf+(i+1)*.17, 'terracotta', 'zXYy')
    for y in (-6.9, -4.55, -2.2):
        h.tube([(-5.7, y, zf+.95), (-5.7+n*.33, y, zf+.95+n*.17)], .025, 'steel', 8)
        for i in range(0, n, 3):
            h.tube([(-5.6+i*.33, y, zf+i*.17), (-5.6+i*.33, y, zf+.95+i*.17)], .015, 'steel', 6)
    for y in (-11.4, -9.2, -4.6):
        h.box(-5.9, y-.6, z1-.05, -5.75, y+.6, z1, 'tube_light', 'Z')
    # blue sign wall with polished letters
    a0, a1 = s['along']
    pl.box(h, a0, a1, s['z'][0], s['z'][1], 0, .08, 'paint_light_blue')
    for i in range(1, 5):
        t = a0+(a1-a0)*i/5
        pl.box(h, t-.008, t+.008, *s['z'], .08, .082, 'paint_blue_grey')
    for i in range(1, 3):
        t = s['z'][0]+(s['z'][1]-s['z'][0])*i/3
        pl.box(h, a0, a1, t-.008, t+.008, .08, .083, 'paint_blue_grey')
    h.build('Entrance hall', w)
    for i, t in enumerate(s['text']):
        text(f'Parking sign {i+1}', t['text'], s['letters'], (pl.value-.11, sum(t['along'])/2, t['z'][0]), (math.pi/2, 0, -math.pi/2), t['along'][1]-t['along'][0], t['z'][1]-t['z'][0], w, .03)
    # rooms at ground level that close the volume under the building
    c = Geo()
    c.box(-6.0, -5.7, 0, 1.8, 0.4, 4.2, 'wall', 'zxY')
    c.box(1.8, -5.7, 0, 17.5, 0.4, 2.85, 'wall', 'zxY')      # the floor of the lobby is right above
    c.build('Rooms under the lobby', w)
