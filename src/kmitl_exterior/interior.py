"""What can be seen of the inside through the glass: lobby, lift core, white stairs, level M, floor 2 and the atrium.

Sources: scenes "โถง 1, 6, 7, 8" and "ชั้น M - 1" of the faculty's 360 tour and the floor plans shown in it. The cameras of
โถง 1, 7 and 8 were solved from the lines of the floor and the round columns (1 to 3 cm left over), heights come from the
same points seen in two or three scenes, so the lobby is right to about 0.15 m. Level M and the atrium behind it come from
the plans and are simplified. Event stands and posters of the day the tour was taken are left out.
"""
import math
import random

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

import mats
from house import FLOOR, Plane, bars
from kit import Geo, SHIFT, along, bounds, ccw, col, offset, place
from lamps import lamp

W = 'Building/Inside/'
Z1, ZM, Z2 = FLOOR[1], FLOOR['M'], FLOOR[2]
LOW, HIGH = 11.27, 11.43                                # ring of the ceiling and the rest of it. In reality .16 higher, but the slab of floor 3 needs its .03 m
NORTH = (7.95, 8.46, 9.01)                              # front of the glazed gallery: underside, top of the white band, top of the blue parapet
WEST = (7.47, 8.72, 9.70, 10.30)                        # the same for the open gallery, with its hand rail
GX, GY, NY = 4.81, -5.60, -5.72                         # open gallery: east and south front, glazed gallery: south front
COLUMNS = ((25.85, -15.65), (17.85, -15.65), (9.85, -15.65), (17.85, -5.56), (25.85, -5.56))
ORANGE = ((1.8, -5.55), (-6.2, -5.55), (-14.1, -5.55), (17.85, 4.4))
VOID = (-13.7, -12.4, 1.8, 1.0)                         # opening in floor 2, from floor 3 up only its northern half
SHAFT = (-13.7, -5.5, 1.8, 1.0)
CORE = (9.25, -5.85, 14.72, .85)
BACK = 4.8                                              # rear wall of the lift hall
SIDE, NICHE, FAR = 26.6, -.87, 14.8                     # corridor to the north: wall behind the windows of the facade, end of the niche beside it, last wall
COOL_LAMPS = ((23.5, -16.8), (16.46, -13.97), (19.13, -19.11), (12.02, -16.26), (7.56, -18.51), (13.67, -8.85), (18.11, -6.54), (9.21, -11.15), (20.9, -11.73), (25.34, -9.4), (14.65, -21.2))
WARM_LAMPS = ((29.1, -12.4), (29.15, -9.44), (28.0, -6.8), (27.87, -15.15), (26.2, -17.37), (23.35, -19.73), (21.75, -20.8), (18.8, -22.15), (15.77, -22.87), (12.8, -23.15), (9.98, -23.04), (6.2, -21.63),
              (5.3, -11.4), (6.7, -9.63), (9.56, -7.25), (12.38, -6.27))
AIR = ((18.43, -17.78), (14.23, -15.14), (9.88, -17.35), (14.31, -10.14), (18.62, -12.84), (23.14, -10.72))
SLOTS = (((25.74, -17.79), (23.53, -19.65)), ((21.66, -20.87), (18.92, -22.11)), ((9.3, -22.95), (6.3, -21.7)), ((4.25, -14.14), (5.41, -11.57)), ((6.8, -9.55), (9.1, -7.6)))
R = random.Random(11)


# ------------------------------------------------------------------ materials
mats.plain('ceiling_white', '#ECECE8', .9, grain=.03, spec=.2)
mats.plain('plaster', '#E4E4E2', .8, grain=.05, spec=.3)
mats.plain('parapet', '#5A6A7B', .55, grain=.05)
mats.plain('wall_yellow', '#E6C95E', .7, grain=.05)
mats.plain('door_brown', '#4A251D', .3, grain=.15)
mats.plain('panel_teal', '#0B5348', .45, grain=.03)
mats.plain('column_orange', '#E9A27C', .7, grain=.05)
mats.plain('counter_dark', '#3F444A', .32, grain=.06)
mats.plain('leather_black', '#17181B', .38, grain=.1)
mats.plain('leather_orange', '#D9541E', .4, grain=.05)
mats.plain('table_top', '#D9C7A4', .35, grain=.08)
mats.plain('chair_red', '#671F19', .5, grain=.05)
mats.plain('banner_white', '#ECECE8', .7, grain=0)
mats.plain('banner_purple', '#2A1F40', .7, grain=0)
mats.glow('downlight', '#F3F5FF', 14.0, 26.0)
mats.glow('downlight_warm', '#FFCF94', 9.0, 20.0)
mats.glow('room_glow', '#FFF0DA', .55, .5, '#DAD8D0')
mats.glow('screen_blue', '#2C3FC4', 1.0, .6, '#14184A')
mats.glow('skylight', '#EAF2FF', 5.0, -4.7, '#E8ECEE')
mats.plain('cove', '#A9C6DD', .3, .2, grain=0, emit='#A9CBEA', power=.45)


@mats.define('floor_granite')
def _(g):
    """Polished granite, tiles .4 x .8 m. Dark lines and bands follow the columns, one ring follows the oval of the ceiling. UV = plan."""
    uv = g.uv()
    q = g.xyz(uv)

    def line(k, at, w):
        return g.lt(g.m('ABSOLUTE', g.sub(q[k], at)), w/2)

    def grid(k, at, step):                                  # lines 10 cm wide
        return g.lt(g.m('ABSOLUTE', g.sub(g.fract(g.add(g.div(g.sub(q[k], at), step), .5)), .5)), .05/step)
    dark = g.m('MAXIMUM', g.m('MAXIMUM', grid(0, 5.85, 4), line(0, 13.8, .40)), g.m('MAXIMUM', grid(1, -.65, 5), line(1, -10.63, .41)))
    c, s = math.cos(OVAL[4]), math.sin(OVAL[4])
    x, y = g.sub(q[0], OVAL[0]), g.sub(q[1], OVAL[1])
    u, v = g.add(g.mul(x, c), g.mul(y, s)), g.sub(g.mul(y, c), g.mul(x, s))
    r = lambda grow: g.v('LENGTH', g.vec(g.div(u, OVAL[2]+grow), g.div(v, OVAL[3]+grow), 0))
    dark = g.m('MAXIMUM', g.mul(dark, g.m('MAXIMUM', g.gt(q[0], 9.3), g.lt(q[1], -5.9))), g.mul(g.lt(r(2.05), 1), g.gt(r(1.2), 1)))        # no lines in the lift hall
    near = g.step(g.dist(), 26, 5)
    grain, spot = g.noise(uv, 95, 3, .75), g.noise(g.v('ADD', uv, (7, 3, 0)), 60, 2, .6)
    stone = g.mix(g.lerp(near, .52, g.step(grain, .40, .60)), '#2B2B2B', '#7E7C79')
    stone = g.mix(g.mul(g.step(spot, .55, .66), g.mul(near, .4)), stone, '#746A63')
    stone = g.mix(g.mul(g.noise(uv, .9, 4), .25), stone, g.mix(1, stone, '#B9B2AA', 'MULTIPLY'))
    b = g.new('ShaderNodeTexBrick', {'Vector': g.v('ADD', uv, (.2, .18, 0)), 'Color1': '#FFFFFF', 'Color2': '#F1EFED', 'Mortar': '#A19A92', 'Scale': 1.0, 'Mortar Size': .0025, 'Mortar Smooth': .2,
                                     'Brick Width': .4, 'Row Height': .8}, None, offset=0.0)
    black = g.mix(g.lerp(near, .3, g.step(grain, .5, .66)), '#16191B', '#3B4044')
    base = g.mix(dark, g.mix(1, stone, b.outputs[0], 'MULTIPLY'), black)
    g.out(g.bsdf(base=base, rough=g.lerp(g.noise(uv, 2.2, 4), .05, .12), spec=.65))
    return '#A59A8E'


@mats.define('floor_cream')
def _(g):
    """Level M: cream terrazzo with thin dark lines every 4 m."""
    uv = g.uv()
    q = g.xyz(uv)
    line = g.m('MAXIMUM', *(g.lt(g.m('ABSOLUTE', g.sub(g.fract(g.div(g.sub(q[k], o), 4)), .5)), .011) for k, o in ((0, 3.8), (1, .35))))
    c = g.mix(g.mul(g.step(g.noise(uv, 70, 2, .7), .5, .7), g.step(g.dist(), 24, 6)), '#D6CDBB', '#A99F8E')
    g.out(g.bsdf(base=g.mix(line, c, '#3A3835'), rough=.16))
    return '#CFC6B4'


@mats.define('floor_blue')
def _(g):
    uv = g.uv()
    g.out(g.bsdf(base=g.mix(g.noise(uv, 1.1, 4), '#6FA9B5', '#5F98A6'), rough=.3))
    return '#6FA9B5'


@mats.define('marble_white')
def _(g):
    uv = g.uv()
    vein = g.step(g.m('ABSOLUTE', g.sub(g.noise(uv, 1.7, 6, .7, 1.2), .5)), .035, .0)
    g.out(g.bsdf(base=g.mix(g.mul(vein, .3), '#E8E6DF', '#B9B7B0'), rough=.22))
    return '#E8E6DF'


@mats.define('column_grey')
def _(g):
    """Bare concrete, rubbed smooth: cloudy, with faint streaks downwards."""
    uv = g.uv()
    cloud = g.add(g.mul(g.noise(uv, 1.6, 6, .65), .6), g.mul(g.noise(g.scale(uv, (6, .6, 1)), 1, 4, .6), .4))
    c = g.mix(g.step(cloud, .34, .68), '#B7B9B4', '#8F918C')
    g.out(g.bsdf(base=c, rough=.7, normal=g.bump(g.noise(uv, 55, 3), .12, .002)))
    return '#A9ABA6'


@mats.define('stone_grey')
def _(g):
    """Lift core: grey granite slabs 1.235 m square with open joints, one joint is at x 10.75 and one at z 6.93."""
    uv = g.v('ADD', g.uv(), (.365, .48, 0))
    b = g.new('ShaderNodeTexBrick', {'Vector': uv, 'Color1': '#FFFFFF', 'Color2': '#EFEFEE', 'Mortar': '#000000', 'Scale': 1.0, 'Mortar Size': .005, 'Mortar Smooth': 0.0, 'Brick Width': 1.235, 'Row Height': 1.235}, None, offset=0.0)
    grain = g.lerp(g.step(g.dist(), 30, 8), .5, g.step(g.noise(uv, 70, 3, .75), .40, .60))
    c = g.mix(b.outputs[1], g.mix(1, g.mix(grain, '#606263', '#A0A2A1'), b.outputs[0], 'MULTIPLY'), '#4A4E50')
    g.out(g.bsdf(base=c, rough=.24, spec=.5))
    return '#A0A1A0'


# ------------------------------------------------------------------ helpers
OVAL = (16.44, -13.63, 12.43, 7.90, math.radians(22.25))    # edge of the raised part of the ceiling: centre, semi-axes, turn. Fits 40 points to .2 m


def oval(grow=0.0, n=96):
    c, s = math.cos(OVAL[4]), math.sin(OVAL[4])
    out = []
    for i in range(n):
        t = 2*math.pi*i/n
        u, v = (OVAL[2]+grow)*math.cos(t), (OVAL[3]+grow)*math.sin(t)
        out.append((OVAL[0]+u*c-v*s, OVAL[1]+u*s+v*c))
    return out


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def flat(geo, outer, holes, z, mat, down=False):
    """Plan polygon with holes."""
    loops = [[Vector((x, y, 0)) for x, y in q] for q in (outer, *holes)]
    P = [p for q in loops for p in q]
    for a, b, c in tessellate_polygon(loops):
        t = [(P[k].x, P[k].y) for k in (a, b, c)]
        t = ccw(t)
        geo.face([(x, y, z) for x, y in (t[::-1] if down else t)], mat)


def band(geo, inner, outer, z0, z1, mat):
    """Closed band between two ovals, seen from below. z0 at the inner line, z1 at the outer one."""
    n = len(inner)
    for i in range(n):
        j = (i+1) % n
        geo.face([(*inner[i], z0), (*inner[j], z0), (*outer[j], z1), (*outer[i], z1)], mat)


def wall(geo, a, b, z0, z1, mat, holes=()):
    """Upright face from plan point a to b, seen from its left side. holes: (from, to, low, high) in metres along the wall."""
    k = math.hypot(b[0]-a[0], b[1]-a[1])
    at = lambda s: (a[0]+(b[0]-a[0])*s/k, a[1]+(b[1]-a[1])*s/k)
    S = sorted({0, k} | {v for h in holes for v in h[:2]})
    Z = sorted({z0, z1} | {v for h in holes for v in h[2:]})
    for s, t in zip(S, S[1:]):
        for p, q in zip(Z, Z[1:]):
            if not any(h[0] < (s+t)/2 < h[1] and h[2] < (p+q)/2 < h[3] for h in holes):
                geo.face([(*at(t), p), (*at(s), p), (*at(s), q), (*at(t), q)], mat)


def edge(geo, path, level, d=0.0, posts=1.6):
    """Front of a gallery with the open side on the right of the path: white band, blue-grey parapet that stands out over it, steel rail."""
    low, white, blue, *rail = (z+d for z in level)
    geo.strip(path, .25, low, 'plaster', white-low, 1)
    q = offset(path, -.05)                                  # the parapet stands .20 m in front of the band
    geo.strip(q, .30, white, 'parapet', blue-white)
    geo.strip(offset(path, -.10), .20, white, 'parapet')
    if rail:
        q = offset(path, -.12)
        for z in (blue+(rail[0]-blue)*k for k in (.28, .62)):
            geo.tube([(x, y, z) for x, y in q], .012, 'steel', 5)
        geo.tube([(x, y, rail[0]) for x, y in q], .028, 'steel', 6)
        for x, y, _, _ in along(q, posts, .2):
            geo.box(x-.02, y-.02, blue, x+.02, y+.02, rail[0], 'steel', 'z')


def pieces(path, doors):
    """The parts of a plan line outside the doorways, which are given as boxes (x0, y0, x1, y1)."""
    inside = lambda p: any(a < p[0] < c and b < p[1] < d for a, b, c, d in doors)
    out, now = [], []
    for a, b in zip(path, path[1:]):
        if not inside(a):
            now.append(a)
        if inside(a) != inside(b):
            p, q = a, b
            for _ in range(20):
                m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
                p, q = (m, q) if inside(m) == inside(a) else (p, m)
            now.append(p)
            if inside(b):
                out.append(now)
                now = []
    return out+[now+[path[-1]]]


# ------------------------------------------------------------------ furniture
def shell(g, x, w, y0, y1, z0, z1, mat, t=.035, cut=.07):
    """Back of a chair: a plate with cut corners that leans from (y0, z0) to (y1, z1), it looks to -y."""
    q = [(-w/2+cut, 0), (w/2-cut, 0), (w/2, .22), (w/2, .75), (w/2-cut, 1), (-w/2+cut, 1), (-w/2, .75), (-w/2, .22)]
    A = [(x+u, y0+(y1-y0)*v, z0+(z1-z0)*v) for u, v in q]
    C = [(p[0], p[1]+t, p[2]) for p in A]
    g.face(A, mat)
    g.face(C[::-1], mat)
    for i in range(8):
        j = (i+1) % 8
        g.face([A[j], A[i], C[i], C[j]], mat)


def bench():
    """Four linked chairs on one beam, they stand with their back to the glass."""
    g = Geo()
    for i in range(4):
        x = -.84+.56*i
        g.prism([(x-.23, -.20), (x-.17, -.26), (x+.17, -.26), (x+.23, -.20), (x+.20, .18), (x-.20, .18)], .43, .475, 'cloth_black')
        shell(g, x, .46, .17, .25, .53, .88, 'cloth_black')
        g.box(x-.03, .19, .40, x+.03, .26, .62, 'mullion_dark', 'zZ')
    g.box(-1.12, -.05, .34, 1.12, .03, .42, 'mullion_dark')
    for x in (-.70, .70):
        g.box(x-.03, -.04, .04, x+.03, .02, .34, 'mullion_dark', 'zZ')
        g.box(x-.03, -.30, 0, x+.03, .24, .04, 'mullion_dark', 'z')
    return g.mesh('Hall bench')


def chair(seat, back):
    g = Geo()
    g.prism([(-.24, -.17), (-.18, -.23), (.18, -.23), (.24, -.17), (.21, .22), (-.21, .22)], .43, .475, seat)
    shell(g, 0, .46, .20, .28, .56, .92, back, .03)
    for s in (-.21, .21):
        g.tube([(s, -.2, 0), (s, -.16, .42), (s, .2, .42), (s, .28, .9)], .012, 'steel_dark', 5)
        g.tube([(s, .24, 0), (s, .14, .42)], .012, 'steel_dark', 5)
    return g.mesh('Hall chair '+back)


def armchair(w, mat='leather_black'):
    g = Geo()
    g.box(-w/2, -.38, .14, w/2, .40, .42, mat)
    g.box(-w/2, .22, .42, w/2, .42, .74, mat, 'z')
    for s in (-1, 1):
        a, b = sorted((s*w/2, s*(w/2-.15)))
        g.box(a, -.40, .14, b, .22, .60, mat, 'Y')
        for y in (-.34, .34):
            g.cyl(s*(w/2-.07), y, 0, .14, .02, 'steel', 6, cap=False)
    g.box(-w/2+.16, -.40, .42, w/2-.16, .22, .47, mat, 'z')
    return g.mesh(f'Hall armchair {w}')


def stool(mat):
    g = Geo()
    g.box(-.45, -.28, .05, .45, .28, .42, mat)
    return g.mesh('Hall stool '+mat)


def table():
    g = Geo()
    g.box(-.9, -.3, .71, .9, .3, .74, 'table_top')
    for x in (-.78, .78):
        for y in (-.22, .22):
            g.cyl(x, y, 0, .71, .02, 'steel', 6, cap=False)
    return g.mesh('Hall table')


def door(g, gl, pl, marks, top):
    """Glass doors between lobby and vestibule. marks: frame, post, middle, post, frame. Fixed panes at both sides, two leaves, a thick bar with the motor."""
    a, b, c, d, e = marks
    for at, w in ((a, .07), (b, .12), (d, .12), (e, .07)):
        pl.box(g, at-w/2, at+w/2, Z1, top, -.05, .05, 'steel', 'zZ')
    pl.box(g, a, e, 5.22, 5.43, -.10, .10, 'steel')
    pl.box(g, a, e, top-.09, top, -.06, .06, 'steel', 'Z')
    for p, q in ((a+.035, b-.06), (d+.06, e-.035)):
        pl.box(g, p, q, Z1, Z1+.10, -.04, .04, 'steel', 'z')
    for p, q in ((b+.06, c-.004), (c+.004, d-.06)):        # leaves
        for r, s in ((p, p+.05), (q-.05, q)):
            pl.box(g, r, s, Z1+.02, 5.22, -.03, .03, 'steel', 'Z')
        pl.box(g, p+.05, q-.05, Z1+.02, Z1+.12, -.03, .03, 'steel')
        h = p+.22 if p > c else q-.22
        g.tube([pl.p(h, 3.55, .08), pl.p(h, 4.35, .08)], .016, 'steel', 6)
    panes = [(p, q, Z1+.1, 5.22) for p, q in ((a, b), (b, c), (c, d), (d, e))]+[(p, q, 5.43, top-.09) for p, q in ((a, b), (b, d), (d, e))]
    for i, (p, q, z0, z1) in enumerate(panes):
        pl.rect(gl, p, q, z0, z1, 'glass_clear', 0, lambda t, z: (i+(t-p)/(q-p)*.98+.01, z))


def build(B, text):
    D = {d['id']: d for d in B['details']}
    path = [tuple(q) for q in D['lobby_wall']['path']]      # inside is to its left
    east, south = bounds(D['portal_east']['footprint']), bounds(D['portal_south']['footprint'])
    free = pieces(path, ((29.0, east[1], 40.0, east[3]), (south[0], -40.0, south[2], -23.0)))
    rim = offset(path, .01)
    end = (26.88, -3.73)

    # ------------------------------------------------------------ floors and ceilings
    g = Geo()
    out = rim+[end, (SIDE, -3.73), (SIDE, NICHE), (24.9, NICHE), (24.9, FAR), (19.9, FAR), (19.9, 6.1), (CORE[0], 6.1), (CORE[0], BACK), (1.9, BACK), (1.9, -22.0), (5.98, -22.0)]
    flat(g, out, [], Z1, 'floor_granite')
    flat(g, rim+[end, (26.88, 6.6), (-16.2, 6.6), (-16.2, -22.6), (5.98, -22.6)], [rect(*SHAFT)[::-1]], HIGH, 'ceiling_white', True)
    # lower ring: it ends .3 m before the glass and at the front of the glazed gallery, a dark gap and a strip of blue light lead up to the oval
    ring = [(x, min(y, CORE[1]-.16)) if 9.2 < x < 27 else (x, y) for x, y in oval(1.85)]
    band(g, oval(), ring, LOW, LOW, 'ceiling_white')
    band(g, oval(-.08), oval(), LOW, LOW, 'mullion_dark')
    band(g, oval(-.43), oval(-.08), HIGH-.005, LOW+.02, 'cove')
    for a, b in zip(ring, ring[1:]+ring[:1]):
        g.face([(*a, LOW), (*b, LOW), (*b, HIGH), (*a, HIGH)], 'ceiling_white', smooth=True)
    # floor 2 around the lobby with its underside
    open_ = [(GX, -22.6), (GX, GY), (CORE[0], GY), (CORE[0], BACK), (-16.2, BACK), (-16.2, -22.6)]
    glazed = rect(CORE[2], NY, 26.88, 6.6)
    for q, holes, z in ((open_, [rect(*VOID)[::-1]], WEST[0]), (glazed, [], NORTH[0]), (rect(19.9, 6.6, 24.9, FAR), [], NORTH[0])):
        flat(g, q, holes, z, 'ceiling_white', True)
        flat(g, q, holes, Z2, 'floor_blue')
    flat(g, rect(-16.2, -15.4, 1.9, BACK), [], ZM, 'floor_cream')
    g.build('Hall floors and ceilings', W+'Floors and ceilings')

    # ------------------------------------------------------------ walls, core, stairs
    g = Geo()
    x0, y0, x1, y1 = CORE
    zd, pw = 6.93, 'plaster'                                # dark polished stone up to here around the lifts
    g.box(x0, y0, zd, x1, y1, HIGH, 'stone_grey', 'zZ')
    g.box(11.96, y0, Z1, x1, y1, zd, 'stone_grey', 'xzZ')
    wall(g, (x0, y0), (x0, y1), Z1, zd, 'granite', [(1.07, 2.30, Z1, 5.45), (3.49, 4.83, Z1, 5.45)])
    wall(g, (11.96, y0), (x0, y0), Z1, zd, 'granite')
    for a, b in ((y0+1.07, y0+2.30), (y0+3.49, y0+4.83)):   # two lifts with red-brown frames
        lift, m = Plane('x', x0, -1), (a+b)/2
        lift.box(g, a, b, 4.9, 5.45, -.05, .0, 'door_brown')
        for p, q in ((a, a+.14), (b-.14, b)):
            lift.box(g, p, q, Z1, 4.9, -.32, .0, 'door_brown')
        lift.rect(g, a+.14, m-.004, Z1, 4.9, 'steel', -.28)
        lift.rect(g, m+.004, b-.14, Z1, 4.9, 'steel', -.28)
    g.box(x1, -2.44, Z1, 18.44, 1.4, NORTH[0], pw, 'xzZ')
    wall(g, end, (SIDE, -3.73), Z1, HIGH, pw)
    wall(g, (SIDE, -3.73), (SIDE, NICHE), Z1, NORTH[0], pw, [(1.38, 2.68, 3.1, 6.42)])
    pl = Plane('x', SIDE+.04, -1)
    pl.rect(g, -2.4, -1.0, 3.0, 6.5, 'skylight')
    bars(g, pl, -2.35, -1.05, 3.1, 6.42, 0, (), (5.1,), .06, .05, 'mullion')
    wall(g, (SIDE, NICHE), (24.9, NICHE), Z1, NORTH[0], pw)
    g.box(24.95, NICHE-.5, Z1, 26.0, NICHE, 5.2, 'steel_dark', 'zY')
    Plane('y', NICHE-.5, -1).rect(g, 25.05, 25.9, 3.9, 5.1, 'room_glow', .035)
    wall(g, (24.9, NICHE), (24.9, FAR), Z1, NORTH[0], pw, [(11.8, 15.2, 3.0, 6.6)])
    Plane('x', 24.95, -1).rect(g, 10.8, 14.5, 2.95, 6.7, 'skylight')
    wall(g, (24.9, FAR), (19.9, FAR), Z1, NORTH[0], 'wall_yellow')
    for a in (21.2, 22.2):
        Plane('y', FAR, -1).rect(g, a, a+.75, Z1, 5.0, 'door_brown', .035)
    wall(g, (19.9, FAR), (19.9, 6.1), Z1, NORTH[0], pw)
    wall(g, (19.9, 6.1), (x1, 6.1), Z1, NORTH[0], pw, [(.3, 1.7, Z1, 5.2)])
    pl = Plane('y', 6.14, -1)
    pl.rect(g, 18.2, 19.6, Z1, 5.2, 'room_glow')
    bars(g, pl, 18.2, 19.6, Z1, 5.2, 0, (18.9,), (4.9,), .08, .06, 'mullion')
    g.box(20.9, 6.5, Z1, 24.1, 6.9, 3.92, 'granite', 'z')
    g.box(19.95, 6.5, Z1, 20.9, 6.9, 4.25, 'granite', 'z')
    # lift hall: rear wall with two windows, blue dado, counter
    wall(g, (x0, y1), (x0, BACK), Z1, HIGH, pw)
    wall(g, (x0, BACK), (1.9, BACK), Z1, WEST[0], pw, [(.05, 1.75, 3.18, 4.98), (.05, 1.75, 6.06, 7.13)])
    wall(g, (7.4, BACK-.035), (1.9, BACK-.035), Z1, 4.7, 'parapet')
    Plane('y', BACK+.08, -1).rect(g, 7.4, 9.3, 3.1, 7.2, 'room_glow')
    g.box(1.9, 1.83, Z1, 7.41, 2.6, 3.85, 'parapet', 'xz')
    g.tube([(1.95, 1.79, 3.80), (7.41, 1.79, 3.80)], .025, 'steel', 6)
    wall(g, (1.9, BACK), (1.9, -5.0), Z1, ZM+.06, 'parapet')
    for z in (ZM+.45, ZM+.70, ZM+.95):
        g.tube([(1.8, BACK, z), (1.8, -5.0, z)], .022 if z > ZM+.9 else .012, 'steel', 6)
    # west side: closed wall, low wall beside the stairs, plinth of level M
    wall(g, (1.9, -12.75), (1.9, -22.0), ZM, WEST[0], pw)
    wall(g, (1.9, -10.3), (1.9, -22.0), Z1, ZM, pw)
    g.box(1.75, -12.75, ZM, 1.9, -10.3, 5.2, pw, 'z')
    wall(g, (1.9, -22.0), (5.98, -22.0), Z1, HIGH, pw)
    wall(g, (5.98, -22.0), (5.98, -23.75), Z1, HIGH, pw)
    rear = Plane('y', -22.0, 1)
    rear.box(g, 3.0, 4.6, Z1, 5.0, 0, .035, 'paint_grey')
    rear.rect(g, 2.4, 5.4, 6.3, 7.3, 'louvre', .035)
    n, rise = 9, (ZM-Z1)/9                                  # nine white steps with grey nosings, their south ends step back
    for i in range(n):
        a, z, s = 5.05-.35*i, Z1+rise*(i+1), -13.8+.41*i
        g.box(1.9, s, z-rise, a, -5.85, z-.045, 'marble_white', 'xYzZ')
        g.box(1.9, s, z-.045, a, -5.85, z, 'steel_dark', 'xYzZ')
        g.box(1.9, s-.10, z if i else Z1, 1.935, s+.41, z+.11, 'granite', 'xz')       # skirting on the wall climbs with the steps
        g.face([(a-.35, s, z), (a-.05, s, z), (a-.05, -5.85, z), (a-.35, -5.85, z)], 'marble_white')
        g.face([(a-.05, s, z), (a, s, z), (a, -5.85, z), (a-.05, -5.85, z)], 'paint_grey')
        if i < n-1:
            g.face([(1.9, s, z), (a-.35, s, z), (a-.35, s+.41, z), (1.9, s+.41, z)], 'marble_white')
    g.box(1.9, -5.85, Z1, 5.15, -5.0, 4.62, 'granite', 'z')
    # stair from level M up to floor 2 along the east side of the opening, simplified
    (ya, za), (yb, zb), (xa, xb) = (-5.0, ZM), (1.0, Z2), (-1.1, .9)
    slope = lambda d: [(ya, za+d), (yb, zb+d)]
    for x, t in ((xa, -.12), (xb, .12)):
        q = [(ya-.3, za), (yb, zb-.45), (yb, zb+1.0), (ya-.3, za+.85)]
        for x2, r in ((x, q if t < 0 else q[::-1]), (x+t, q[::-1] if t < 0 else q)):
            g.face([(x2, y, z) for y, z in r], 'parapet')
        g.face([(min(x, x+t), *q[3]), (max(x, x+t), *q[3]), (max(x, x+t), *q[2]), (min(x, x+t), *q[2])], 'parapet')
        g.tube([(x+t/2, ya-.3, za+1.25), (x+t/2, yb, zb+1.40)], .025, 'steel', 6)
        g.tube([(x+t/2, ya-.3, za+1.05), (x+t/2, yb, zb+1.20)], .012, 'steel', 5)
    for d, m in ((-.42, pw), (0, 'paint_grey')):
        (y2, z2), (y3, z3) = slope(d)
        g.face([(xa, y2, z2), (xb, y2, z2), (xb, y3, z3), (xa, y3, z3)][::1 if d == 0 else -1], m)
    # level M and floor 2 behind the lobby
    glassy = [(2.0+4*k, 3.1+4*k, ZM, 6.9) for k in range(4)]+[(4.0+4*k, 5.2+4*k, 5.4, 6.9) for k in range(4)]
    for z, top, q in ((ZM, WEST[0], glassy), (Z2, HIGH, [(a, b, c+4, d+4) for a, b, c, d in glassy])):
        wall(g, (1.9, BACK), (-16.2, BACK), z, top, pw, q)
        wall(g, (-16.2, -15.4), (1.9, -15.4), z, top, pw, q)
        wall(g, (-16.2, BACK), (-16.2, -15.4), z, top, pw, [(6.2, 16.2, z, z+2.6)])
        for y, s in ((BACK+.06, -1), (-15.46, 1)):
            Plane('y', y, s).rect(g, -16.2, 1.9, z, z+2.6, 'room_glow')
        Plane('x', -16.3, 1).rect(g, -12.0, 0, z, z+2.8, 'room_glow')
    wall(g, (1.9, -15.4), (1.9, -22.0), Z2, HIGH, pw)
    wall(g, (x0, BACK), (1.9, BACK), Z2, HIGH, pw)
    wall(g, (SIDE, 1.3), (x1, 1.3), Z2, HIGH, pw, [(1.0, 3.6, Z2+.9, 10.9), (5.4, 6.5, Z2, 10.6)])
    wall(g, (SIDE, -3.73), (SIDE, 1.3), Z2, HIGH, pw)
    Plane('y', 1.36, -1).rect(g, 16, SIDE, Z2, 10.95, 'room_glow')
    # shaft of the atrium with the edges of floors 3 to 5
    sx0, sy0, sx1, sy1 = SHAFT
    box = [(sx1, sy0), (sx0, sy0), (sx0, sy1), (sx1, sy1)]
    for a, b in zip(box, box[1:]+box[:1]):
        wall(g, b, a, HIGH, 30.4, pw)
    flat(g, rect(*SHAFT), [], 30.4, 'skylight', True)
    g.build('Hall walls and stairs', W+'Walls')

    # ------------------------------------------------------------ galleries
    g, gl = Geo(), Geo()
    edge(g, [(GX, -22.0), (GX, GY), (CORE[0], GY)], WEST)
    edge(g, [(CORE[2], NY), (26.88, NY), (26.88, -4.15)], NORTH)
    g.box(26.5, -5.9, NORTH[2], 27.06, -4.15, HIGH, 'parapet', 'zZ')
    loop = lambda x0, y0, x1, y1: [(x0, (y0+y1)/2), (x0, y1), (x1, y1), (x1, y0), (x0, y0), (x0, (y0+y1)/2)]
    edge(g, loop(*VOID), WEST)
    for k in range(1, 4):
        edge(g, loop(sx0+.3, sy0+.3, sx1-.3, sy1-.3), WEST, 4*k)
    for i in range(6):                                      # air grilles in the white band over the west wall
        a = -15.54-1.41*i
        g.box(GX-.02, a, 7.90, GX+.035, min(a+1.19, -14.35), 8.31, 'louvre', 'x')
    g.box(GX+.22, -15.78, 8.80, GX+.24, -13.28, 10.33, 'banner_white')
    g.box(GX+.22, -13.28, 8.80, GX+.24, -5.75, 10.33, 'banner_purple')
    pl = Plane('y', -5.85, -1)                              # windows of the gallery in the north, the column stands between them
    for a, b, v in ((CORE[2], 17.35, (16.0,)), (18.35, 25.35, (19.87, 21.21, 22.55, 23.91))):
        bars(g, pl, a, b, NORTH[2], HIGH, 0, v, (9.75,), .06, .05, 'mullion')
        for i, (p, q) in enumerate(zip((a, *v), (*v, b))):
            pl.rect(gl, p, q, NORTH[2], HIGH, 'glass_clear', 0, lambda t, z: ((t-p)/(q-p)+i, z))
    g.build('Hall galleries', W+'Galleries')
    e = (math.pi/2, 0, math.pi/2)
    for i, (ch, y, w) in enumerate(zip('FIGHT', (-12.61, -11.11, -9.61, -8.10, -6.58), (.25, .085, .33, .32, .29))):
        text(f'Hall banner {i+1}', ch, 'letters_white', (GX+.258, y, 9.66), e, w, .38, W+'Galleries', .018)
    text('Hall banner 6', 'KMITL', 'letters_red', (GX+.258, -14.18, 9.54), e, 1.35, .43, W+'Galleries', .018)
    text('Hall banner 7', 'FIGHT', 'letters_dark', (GX+.258, -14.18, 9.04), e, 1.35, .43, W+'Galleries', .018)

    # ------------------------------------------------------------ columns
    g = Geo()
    for x, y in COLUMNS:
        g.cyl(x, y, Z1, HIGH, .57, 'column_grey', 40, cap=False)
        g.cyl(x, y, Z1, Z1+.035, .70, 'granite', 40)
        g.cyl(x, y, Z1, Z1+.16, .60, 'stone_grey', 40)
        g.cyl(x, y, 6.70, 6.97, .605, 'steel', 40, bottom=True)
    for x, y in ORANGE:
        z = Z1 if x > 10 else ZM
        g.cyl(x, y, z, NORTH[0] if x > 10 else WEST[0] if x < -10 else HIGH, .57, 'column_orange', 32, cap=False)
        g.cyl(x, y, z, z+.12, .60, 'granite', 32)
    # black curb along the foot of the glass
    for q in free:
        g.strip(offset(q, .09), .17, Z1, 'granite', .31, 1)
    g.build('Hall columns', W+'Walls')

    # ------------------------------------------------------------ lamps in the ceilings
    g = Geo()

    def dot(x, y, z, r, m):
        g.cyl(x, y, z-.03, z-.004, r+.035, 'white_plastic', 16, cap=False, bottom=False)
        g.face([(x+r*math.cos(t), y+r*math.sin(t), z-.035) for t in (-2*math.pi*k/16 for k in range(16))], m)
    for x, y in COOL_LAMPS:
        dot(x, y, HIGH, .15, 'downlight')
    for x, y in WARM_LAMPS:
        dot(x, y, LOW, .10, 'downlight_warm')
    grid = [(x, y, NORTH[0]) for x, y in ((20.85, -4.4), (20.85, -.55), (23.8, -.55), (20.85, 2.7), (21.2, 6.3), (23.8, 6.3), (21.2, 10), (23.8, 10), (22.5, 13), (15.4, -3.3), (15.95, -3.3), (17.3, -3.3), (18.3, -3.3), (15.85, -4.8))]
    grid += [(x, y, WEST[0]) for x, y in ((5.92, -1.9), (5.92, -2.95), (5.92, -3.99), (3.4, 1.7), (5.95, 1.7), (8.45, 1.7))]+[(3.1, y, WEST[0]) for y in (-20, -17, -14, -11, -8)]
    grid += [(x, y, WEST[0]) for x in (-15, -10, -5, 0) for y in (2.4, -14.0)]+[(x, y, HIGH) for x in (-15, -10, -5, 0) for y in (-7.5, -10.5, -14.0, 2.4)]
    grid += [(x, y, HIGH) for x in (16.5, 19.5, 22.5, 25.2) for y in (-3.6, -.6)]+[(2.2, y, HIGH) for y in (-20, -10.5, -7.5)]
    grid += [(x, y, 5.91) for x, y in ((28.9, -12.6), (28.9, -10.6), (28.9, -8.6), (30.1, -11.6), (30.1, -9.6), (12.6, -23.6), (14.7, -23.6))]
    for x, y, z in grid:
        dot(x, y, z, .09, 'downlight_warm')
    for x, y in AIR:
        for k, r in enumerate((.37, .28, .19, .10)):
            g.cyl(x, y, HIGH-.035-.032*k, HIGH-.004, r, 'mullion_dark', 24, cap=False)
            g.face([(x+r*math.cos(t), y+r*math.sin(t), HIGH-.035-.032*k) for t in (-2*math.pi*j/24 for j in range(24))], 'mullion_dark' if k % 2 else 'white_plastic')
    for q in SLOTS:                                         # long slots of the air conditioning
        g.strip(q, .17, LOW-.032, 'mullion_dark')
    for x in (3.27, 8.54):
        g.strip([(x, -5.0), (x, .1)], .17, WEST[0]-.032, 'mullion_dark')
    for x in (4.38, 7.50):                                  # black grids in the ceiling of the lift hall
        for y in (-4.95, -3.58, -2.06):
            g.face([(x-.5, y+.47, WEST[0]-.032), (x+.5, y+.47, WEST[0]-.032), (x+.5, y-.47, WEST[0]-.032), (x-.5, y-.47, WEST[0]-.032)], 'mullion_dark')
            for k in range(6):
                g.box(x-.5, y-.48+.186*k, WEST[0]-.08, x+.5, y-.45+.186*k, WEST[0]-.033, 'steel_dark', 'Z')
                g.box(x-.515+.2*k, y-.47, WEST[0]-.08, x-.485+.2*k, y+.47, WEST[0]-.033, 'steel_dark', 'Z')
    g.build('Hall ceiling lamps', W+'Floors and ceilings')

    # ------------------------------------------------------------ furniture
    g = Geo()
    g.box(14.85, -5.80, Z1, 17.3, -5.25, 3.97, 'white_plastic', 'z')
    g.box(17.87, -5.0, Z1, 18.42, -3.5, 3.97, 'white_plastic', 'z')
    g.box(26.0, -7.6, Z1+.10, 26.55, -6.1, 3.95, 'counter_dark', 'z', top='granite')
    g.box(26.55, -7.6, Z1+.10, 27.75, -7.1, 3.95, 'counter_dark', 'zx', top='granite')
    g.box(26.04, -7.56, Z1, 27.71, -7.14, Z1+.10, 'white_plastic', 'zZ')
    g.box(26.04, -7.14, Z1, 26.51, -6.14, Z1+.10, 'white_plastic', 'zZy')
    g.box(27.0, -6.0, Z1, 27.5, -4.4, 3.55, 'counter_dark', 'zZ')
    g.box(26.96, -6.04, 3.55, 27.54, -4.36, 3.78, 'white_plastic', '')
    g.box(9.65, -6.57, Z1, 14.55, -5.86, 5.34, 'panel_teal', 'zY')
    tv = Plane('x', CORE[0], -1)
    tv.box(g, -3.42, -2.48, 5.0, 5.55, .04, .1, 'led_black')
    tv.rect(g, -3.38, -2.52, 5.03, 5.52, 'screen_blue', .131)
    # vestibules behind both entrances: black stone frame, sliding doors
    lo, hi = D['portal_east']['lintel']
    marks = (-13.43, -11.86, -10.65, -9.43, -7.81)
    g.box(27.8, east[1], lo, 30.6, east[3], hi, 'granite', 'X')
    g.box(27.8, east[1], Z1, 28.4, marks[0], lo, 'granite', 'zZ')
    g.box(27.8, marks[4], Z1, 28.4, east[3], lo, 'granite', 'zZ')
    flat(g, rect(28.02, east[1]+.04, 30.7, east[3]-.04), [], lo-.035, 'ceiling_white', True)
    g.box(29.8, -13.51, Z1, 31.0, -7.43, Z1+.035, 'granite', 'zX', top='floor_granite')
    door(g, gl, Plane('x', 27.95, -1), marks, lo)
    marks = (11.8, 12.7, 13.65, 14.6, 15.5)
    g.box(south[0], south[3], lo, south[2], -22.6, hi, 'granite', 'y')
    g.box(south[0], -23.2, Z1, marks[0], -22.6, lo, 'granite', 'zZ')
    g.box(marks[4], -23.2, Z1, south[2], -22.6, lo, 'granite', 'zZ')
    flat(g, rect(south[0]+.04, south[3]-.1, south[2]-.04, -22.82), [], lo-.035, 'ceiling_white', True)
    g.box(11.60, -25.5, Z1, 15.70, -24.1, Z1+.035, 'granite', 'zy', top='floor_granite')
    door(g, gl, Plane('y', -22.75, 1), marks, lo)
    g.build('Hall counters and doors', W+'Furniture')
    o = gl.build('Hall glass', W+'Furniture')
    o.visible_shadow = False
    text('Hall panel', 'IT KMITL', 'letters_white', (12.1, -6.588, 4.0), (math.pi/2, 0, 0), 2.9, .62, W+'Furniture', .018)

    F = W+'Furniture'
    linked, n = bench(), 0
    for q in free:                                          # linked chairs all along the glass
        for x, y, t, _ in along(offset(q, .62), 2.42, 1.35):
            if (x > 26 and y > -7.1) or x < 7.6:
                continue
            n += 1
            place(f'Hall bench {n:02d}', linked, F, x, y, Z1, t+math.pi)
    for i, y in enumerate((-8.2, -10.7)):
        place(f'Hall bench M{i+1}', linked, F, .4, y, ZM, math.pi/2)
    place('Hall bench N', linked, F, SIDE-.4, -2.45, Z1, -math.pi/2)
    black, red = chair('cloth_black', 'cloth_black'), chair('cloth_black', 'chair_red')
    one, two, st, sb, tab = armchair(.86), armchair(1.5), stool('leather_orange'), stool('leather_black'), table()
    for i, (m, x, y, a) in enumerate(((one, 17.9, -14.65, 180), (two, 16.82, -16.1, -90), (st, 15.62, -15.95, 97), (sb, 15.03, -16.0, 97), (one, 14.03, -15.55, 0), (one, 13.22, -15.55, 2), (st, 12.42, -16.2, 15), (st, 11.95, -15.1, 50),
                                      (two, 10.88, -15.7, 90), (one, 9.85, -14.65, 178))):
        place(f'Hall seat {i+1:02d}', m, F, x, y, Z1, math.radians(a))
    n = 0
    for y in (-14.6, -16.5, -18.4, -20.2):
        for x in (3.7, 6.0):
            if x > 5 and y < -20:
                continue
            n += 1
            place(f'Hall table {n}', tab, F, x, y, Z1, 0)
            for dx in (-.5, .5):
                place(f'Hall red chair {n}{"ab"[dx > 0]}', red, F, x+dx, y-.55, Z1, math.pi+R.uniform(-.2, .2))
                place(f'Hall red chair {n}{"cd"[dx > 0]}', red, F, x+dx, y+.55, Z1, R.uniform(-.2, .2))
    for i, x in enumerate((-12, -9.5, -7, -4.5, -2)):
        place(f'Hall table M{i+1}', tab, F, x, -13.4, ZM, 0)
        for dx in (-.5, .5):
            place(f'Hall black chair M{i+1}{"ab"[dx > 0]}', black, F, x+dx, -13.95, ZM, math.pi)
            place(f'Hall black chair M{i+1}{"cd"[dx > 0]}', black, F, x+dx, -12.85, ZM, 0)

    # ------------------------------------------------------------ light, switched on in every scene
    L = 'Building/Inside/Lamps inside'

    def fill(name, at, watt, color, size, reach, turn=(0, 0, 0), dark=1.8, shadow=True):
        """Big soft lamp. It must not show up as a white sheet in the glass and the polished floor, and coarse shadows are enough for it.
        After dark it burns warmer and dark times as strong. It follows the exposure of the scene that is rendered (0 by day, 1.5 at
        night), like the lamps of the canteen: a second set of lamps only for the night would overflow the shadow memory."""
        o = lamp(name, 'AREA', L, at, watt, color, size, turn, reach, specular_factor=0.0, shadow_maximum_resolution=.04, use_shadow=shadow)
        o.visible_glossy = False
        if o.data.animation_data:                               # lamps with the same name share their data
            return
        for path, i, day, night in (('energy', -1, watt, watt*dark), *(('color', k, color[k], color[k]*(1.0, .82, .60)[k]) for k in range(3))):
            d = o.data.driver_add(path, i).driver
            v = d.variables.new()
            v.name, v.type = 'e', 'CONTEXT_PROP'
            t = v.targets[0]
            t.context_property, t.data_path, t.use_fallback_value, t.fallback_value = 'ACTIVE_SCENE', 'view_settings.exposure', True, 0.0
            d.expression = f'lerp({day:.4g}, {night:.4g}, clamp(e/1.5))'
    white, warm = (1.0, .84, .64), (1.0, .71, .43)
    fill('Lobby lamp 1', (12.0, -15.0, HIGH-.12), 4000, white, (9.0, 9.0), 34)
    fill('Lobby lamp 2', (21.5, -12.0, HIGH-.12), 4000, white, (9.0, 9.0), 34)
    for i, (x, y, a) in enumerate(((28.4, -13.6, 0), (24.4, -19.6, 45), (17.2, -22.7, 90))):
        fill(f'Lobby ring lamp {i+1}', (x, y, LOW-.08), 520, warm, (1.2, 7.0), 22, (0, 0, -math.radians(a)), 2.4)
    fill('Lobby bounce lamp', (OVAL[0], OVAL[1], Z1+1.1), 700, white, (20.0, 12.0), 13, (math.pi, 0, -OVAL[4]), 5.5)      # light that the floor sends back to the ceiling
    # rooms behind the lobby. Their shadows took more than half of the time of a picture, so they have none and reach only as far as their own
    # room: 6.5 to 8 m from the middle of the lamp, less than the way down to the terrace, the passage in the north or the hall under level M
    for i, (x, y, z, w, sx, sy, reach) in enumerate(((22.3, 1.8, NORTH[0], 480, 3.0, 7.0, 7.0), (5.6, -1.0, WEST[0], 520, 5.0, 6.0, 8.0), (-2.2, -13.2, WEST[0], 280, 7.0, 2.0, 7.0),
                                                     (20.6, -2.2, HIGH, 600, 10.0, 5.0, 6.5), (3.0, -13.0, HIGH, 700, 2.0, 15.0, 8.0), (-7.0, -8.5, HIGH, 900, 14.0, 5.0, 8.0),
                                                     (22.3, 10.2, NORTH[0], 480, 3.0, 7.0, 7.0))):
        fill(f'Gallery lamp {"abcdefg"[i]}', (x, y, z-.12), w, (1.0, .84, .64), (sx, sy), reach, dark=1.4, shadow=False)
    # what the polished floor and the steel mirror outside the picture: the room and not the sky. It ends before the glass.
    d = bpy.data.lightprobes.new('Lobby probe', 'SPHERE')
    d.influence_type, d.influence_distance, d.falloff, d.clip_start, d.clip_end = 'ELIPSOID', 1.0, .25, .1, 80
    o = bpy.data.objects.new('Lobby probe', d)
    o.location, o.rotation_euler, o.scale = (OVAL[0]+SHIFT[0], OVAL[1]+SHIFT[1], Z1+3.2), (0, 0, OVAL[4]), (OVAL[2]+1.6, OVAL[3]+1.6, 9.5)
    col(L).objects.link(o)
    return col('Building/Inside')
