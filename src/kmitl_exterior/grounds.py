"""Ground of the site: country, roads, kerbs, road paint, pavements and lawns.

Every flat area is a polygon in a Plan. Later polygons lie on top of earlier ones. Plan.cut() makes one triangulation of
all of them in which nothing overlaps, so paint can never flicker, and closes every difference in height with a kerb face.
"""
import bpy
import math
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import mats
from kit import SHIFT, Geo, along, arc, area, bounds, ccw, col, offset, smooth_line

SIDE = {'lawn': 'soil', 'gravel': 'soil', 'soil': 'soil', 'field': 'dirt', 'farland': 'dirt', 'canal': 'dirt', 'pavement': 'plinth', 'yard': 'plinth', 'herringbone': 'plinth',
        'brick_path': 'plinth', 'road_concrete': 'plinth', 'asphalt': 'plinth', 'asphalt_gate': 'plinth'}


def height(z, x, y):
    if isinstance(z, (int, float)):
        return z
    h = z[0]+z[1]*x+z[2]*y
    return max(h, z[3]) if len(z) > 3 else h


class Plan:
    def __init__(self):
        self.items = []

    def add(self, poly, mat, z=None, uv=None, layer=None):
        """z: height, or [a, b, c, lowest] for a sloping plane, or None to follow what lies below. uv: function of (x, y)."""
        p = []
        for q in poly:
            q = (float(q[0]), float(q[1]))
            if not p or math.hypot(q[0]-p[-1][0], q[1]-p[-1][1]) > 2e-3:
                p.append(q)
        while len(p) > 2 and math.hypot(p[0][0]-p[-1][0], p[0][1]-p[-1][1]) < 2e-3:
            p.pop()
        if len(p) < 3 or abs(area(p)) < 2e-4:
            return
        self.items.append((p if area(p) > 0 else p[::-1], mat, z, uv, layer))

    def z(self, x, y):
        """Height of the ground at a point."""
        for p, _, z, _, _ in reversed(self.items):
            if z is not None and inside(p, x, y):
                return height(z, x, y)
        return 0.0

    def check(self, V, F, ids):
        """The library loses the outline of some very thin shapes and gives them the whole plane. Those are sorted out again."""
        q = np.array(V)[np.array(F)]
        mid = q.mean(1)
        size = np.abs((q[:, 1, 0]-q[:, 0, 0])*(q[:, 2, 1]-q[:, 0, 1])-(q[:, 1, 1]-q[:, 0, 1])*(q[:, 2, 0]-q[:, 0, 0]))/2
        ids, got = [set(i) for i in ids], np.zeros(len(self.items))
        for i, a in zip(ids, size):
            for k in i:
                got[k] += a
        for k, (p, *_) in enumerate(self.items):
            a = area(p)
            if abs(got[k]-a) > .01*a+.01:
                e = np.array(p)
                x0, y0, x1, y1 = bounds(p)
                near = np.nonzero((mid[:, 0] > x0) & (mid[:, 0] < x1) & (mid[:, 1] > y0) & (mid[:, 1] < y1))[0]
                r = np.zeros(len(near), bool)
                X, Y = mid[near].T
                for (ax, ay), (bx, by) in zip(e, np.roll(e, -1, 0)):
                    if ay != by:
                        r ^= ((ay > Y) != (by > Y)) & (X < (bx-ax)*(Y-ay)/(by-ay)+ax)
                for i in ids:
                    i.discard(k)
                for i in near[r]:
                    ids[i].add(k)
        return ids

    def cut(self, where):
        """One mesh object per layer."""
        pts, faces = [], []
        for p, *_ in self.items:
            faces.append(list(range(len(pts), len(pts)+len(p))))
            pts += [Vector(q) for q in p]
        V, _, F, _, _, ids = delaunay_2d_cdt(pts, [], faces, 1, 1e-4, True)
        V = [(v.x, v.y) for v in V]
        ids = self.check(V, F, ids)
        out, edges = {}, {}

        def face(layer, corners, mat, uv):
            d = out.setdefault(layer, {'v': {}, 'f': [], 'm': [], 'mats': [], 'uv': []})
            f = []
            for i, z in corners:
                k = (i, round(z, 4))
                if k not in d['v']:
                    d['v'][k] = len(d['v'])
                f.append(d['v'][k])
            if mat not in d['mats']:
                d['mats'].append(mat)
            d['f'].append(f)
            d['m'].append(d['mats'].index(mat))
            d['uv'] += uv
        for f, own in zip(F, ids):
            if not own:
                continue
            own = sorted(own, reverse=True)
            top = self.items[own[0]]
            base = next((self.items[i] for i in own if self.items[i][2] is not None), None)
            if base is None:
                continue
            zs = [height(base[2], *V[i]) for i in f]
            uvf = top[3]
            layer = next((self.items[i][4] for i in own if self.items[i][4]), 'Ground')
            face(layer, list(zip(f, zs)), top[1], [uvf(*V[i]) if uvf else V[i] for i in f])
            for k in range(len(f)):
                a, b = f[k], f[(k+1) % len(f)]
                edges.setdefault((min(a, b), max(a, b)), []).append((a, b, zs[k], zs[(k+1) % len(f)], base, layer))
        for (a, b), s in edges.items():
            if len(s) != 2:
                continue
            p, q = s
            za, zb, wa, wb = p[2], p[3], q[3], q[2]               # heights of both sides at a and b of the first
            if abs(za-wa) < 1e-3 and abs(zb-wb) < 1e-3:
                continue
            if za+zb < wa+wb:
                p, za, zb, wa, wb = q, wb, wa, zb, za             # the higher side looks at the lower one
            a, b, base, layer = p[0], p[1], p[4], p[5]
            mat, uvf = base[1], base[3]
            mat = SIDE.get(mat, mat)
            if uvf:
                ua, ub = uvf(*V[a])[0], uvf(*V[b])[0]
            else:
                dx, dy = V[b][0]-V[a][0], V[b][1]-V[a][1]
                n = math.hypot(dx, dy) or 1
                ua, ub = (V[a][0]*dx+V[a][1]*dy)/n, (V[b][0]*dx+V[b][1]*dy)/n
            c = [(a, za), (a, wa), (b, wb), (b, zb)]
            uv = [(ua, za), (ua, wa), (ub, wb), (ub, zb)]
            keep = [i for i in range(4) if not (i == 1 and abs(za-wa) < 1e-4) and not (i == 2 and abs(zb-wb) < 1e-4)]
            if len(keep) > 2:
                face(layer, [c[i] for i in keep], mat, [uv[i] for i in keep])
        made = {}
        for layer, d in out.items():
            me = bpy.data.meshes.new(layer)
            me.from_pydata([(*V[i], z) for i, z in d['v']], [], d['f'])
            for m in d['mats']:
                me.materials.append(mats.get(m))
            me.polygons.foreach_set('material_index', d['m'])
            me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(d['uv'], np.float32).ravel())
            me.update()
            o = bpy.data.objects.new(layer, me)
            o.location = SHIFT
            col(where).objects.link(o)
            made[layer] = o
        return made


def inside(poly, x, y):
    r = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:]+poly[:1]):
        if (ay > y) != (by > y) and x < (bx-ax)*(y-ay)/(by-ay)+ax:
            r = not r
    return r


def clip(poly, window):
    """Part of a polygon inside a convex window."""
    w = ccw(window)
    for (ax, ay), (bx, by) in zip(w, w[1:]+w[:1]):
        side = lambda p: (bx-ax)*(p[1]-ay)-(by-ay)*(p[0]-ax)
        out = []
        for p, q in zip(poly, poly[1:]+poly[:1]):
            s, t = side(p), side(q)
            if s >= 0:
                out.append(p)
            if (s > 0 > t) or (s < 0 < t):
                k = s/(s-t)
                out.append((p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k))
        poly = out
        if len(poly) < 3:
            return []
    return poly


def part(line, a, b):
    """Piece of a plan line between two distances."""
    out, d = [], 0.0
    for p, q in zip(line, line[1:]):
        k = math.hypot(q[0]-p[0], q[1]-p[1])
        if d+k > a and d < b and k > 0:
            for t in (max(a-d, 0)/k, min(b-d, k)/k):
                r = (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)
                if not out or math.hypot(r[0]-out[-1][0], r[1]-out[-1][1]) > 1e-3:
                    out.append(r)
        d += k
    return out


def length(line):
    return sum(math.hypot(q[0]-p[0], q[1]-p[1]) for p, q in zip(line, line[1:]))


def quads(line, left, right):
    """Four-sided pieces between two parallels of a line, each with its own (u, v) function: u along, v to the left."""
    L, R, u = offset(line, left), offset(line, right), 0.0
    for i, (p, q) in enumerate(zip(line, line[1:])):
        n = math.hypot(q[0]-p[0], q[1]-p[1])
        if n < 1e-3:
            continue
        dx, dy = (q[0]-p[0])/n, (q[1]-p[1])/n
        poly = [R[i], R[i+1], L[i+1], L[i]]
        if min((b[0]-a[0])*dx*s+(b[1]-a[1])*dy*s for a, b, s in ((R[i], R[i+1], 1), (L[i], L[i+1], 1))) < 1e-3:
            poly = [(p[0]-dy*right, p[1]+dx*right), (q[0]-dy*right, q[1]+dx*right), (q[0]-dy*left, q[1]+dx*left), (p[0]-dy*left, p[1]+dx*left)]
        yield poly, (lambda x, y, p=p, dx=dx, dy=dy, u=u: (u+(x-p[0])*dx+(y-p[1])*dy, (y-p[1])*dx-(x-p[0])*dy))
        u += n


class Paint:
    """Road markings. They follow the height of the road they lie on."""

    def __init__(self, plan, kind):
        self.plan, self.kind = plan, kind

    def poly(self, p, color):
        self.plan.add(p, f'{self.kind}_{color}')

    def line(self, line, w, color, shift=0.0):
        for p, _ in quads(line, shift+w/2, shift-w/2):
            self.poly(p, color)

    def dash(self, line, w, color, on, off, start=0.0, shift=0.0):
        d, n = start, length(line)
        while d < n:
            self.line(part(line, d, min(d+on, n)), w, color, shift)
            d += on+off

    def zebra(self, x0, x1, y0, y1, color, bar, gap, base=None):
        """Bars across a crossing whose people walk along x."""
        if base:
            self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], base)
        x = x0
        while x < x1:
            self.poly([(x, y0), (min(x+bar, x1), y0), (min(x+bar, x1), y1), (x, y1)], color)
            x += bar+gap

    def hatch(self, windows, pitch, w, color, origin=(0, 0)):
        """Yellow box: two sets of diagonal lines inside convex windows."""
        for win in windows:
            x0, y0, x1, y1 = bounds(win)
            for s in (1, -1):
                vals = [(x-origin[0])-s*(y-origin[1]) for x, y in win]
                for i in range(math.floor(min(vals)/pitch), math.ceil(max(vals)/pitch)+1):
                    c = origin[0]+i*pitch
                    h = w*.7071
                    a, b = y0-1, y1+1
                    f = lambda y: c+s*(y-origin[1])
                    self.poly(clip([(f(a)-h, a), (f(a)+h, a), (f(b)+h, b), (f(b)-h, b)], win), color)

    def chevron(self, x0, x1, y, depth, w, color, turn=1):
        """V over the width x0..x1, tip at y, arms run back by `depth`."""
        m = (x0+x1)/2
        for a, b in ((x0, m), (m, x1)):
            ya, yb = (y-turn*depth, y) if a == x0 else (y, y-turn*depth)
            self.poly([(a, ya), (b, yb), (b, yb-turn*w), (a, ya-turn*w)], color)

    def ring(self, x, y, r, w, color, n=18):
        c = arc(x, y, r, 0, 360, n)
        for p, _ in quads(c, w/2, -w/2):
            self.poly(p, color)

    def bike(self, x, y, turn, color, s=1.0):
        c, k = math.cos(turn), math.sin(turn)
        P = lambda a, b: (x+(a*c-b*k)*s, y+(a*k+b*c)*s)
        for a in (-.52, .52):
            self.ring(*P(a, 0), .33*s, .07*s, color, 14)
        for l in ([(-.52, 0), (-.05, 0), (.36, .52), (-.24, .52), (-.52, 0)], [(-.05, 0), (-.28, .66), (-.42, .66)], [(.52, 0), (.33, .74), (.5, .78)]):
            self.line([P(*q) for q in l], .07*s, color)

    def words(self, text, x, y, width, tall, turn, color, font):
        for t in glyphs(text, font):
            c, k = math.cos(turn), math.sin(turn)
            self.poly([(x+a*width*c-b*tall*k, y+a*width*k+b*tall*c) for a, b in t], color)


def glyphs(text, font):
    """Triangles of a text, 1 wide and centred, 1 high for a capital."""
    cu = bpy.data.curves.new('tmp', 'FONT')
    cu.body, cu.align_x, cu.resolution_u = text, 'CENTER', 2
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new('tmp', cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    me.calc_loop_triangles()
    v = [tuple(q.co[:2]) for q in me.vertices]
    xs, ys = [q[0] for q in v], [q[1] for q in v]
    w, h = max(xs)-min(xs), max(ys)
    out = [[(v[i][0]/w, v[i][1]/h) for i in t.vertices] for t in me.loop_triangles]
    bpy.data.meshes.remove(me)
    return out


# ------------------------------------------------------------------ the site
def spin(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda x, y: (x*c+y*s, y*c-x*s)


def build(site, B, plan, font, where='Site/Ground'):
    P = plan
    for a in site['areas']:
        P.add(a['poly'], a['mat'], a['z'], spin(a['spin']) if a.get('spin') else None, 'Lawn' if a['mat'] == 'lawn' else 'Site ground')
    kerbs(P, site)
    paint(P, site, font)
    for x, y in [*site['drains']]:
        P.add([(x-.42, y-.28), (x+.42, y-.28), (x+.42, y+.28), (x-.42, y+.28)], 'grate')
    for x, y in site['manholes']:
        P.add(arc(x, y, .36, 0, 360, 20)[:-1], 'grate')
    objs = P.cut(where)
    mound(B, where)
    return objs


def kerbs(P, site, w=.17):
    for k in site['kerbs']:
        line = [tuple(q) for q in k['line']]
        if k.get('closed'):
            line = line+[line[0]]
        # the kerb stands on the raised side of its line
        score = 0
        for (a, b) in zip(line, line[1:]):
            n = math.hypot(b[0]-a[0], b[1]-a[1])
            m, d = ((a[0]+b[0])/2, (a[1]+b[1])/2), (-(b[1]-a[1])/n*.5, (b[0]-a[0])/n*.5)
            score += n*(P.z(m[0]+d[0], m[1]+d[1])-P.z(m[0]-d[0], m[1]-d[1]))
        l, r = (w, 0) if score > 0 else (0, -w)
        for p, uv in quads(line, l, r):
            P.add(p, k['mat'], .17, uv, 'Kerbs')


def paint(P, site, font):
    # gate road, west of the building
    g = Paint(P, 'gate')
    for y0, y1 in ((-45.0, -38.4), (-36.0, -19.4), (-8.6, 12.3), (15.2, 32.4)):
        g.line([(-55.9, y0), (-55.9, y1)], .16, 'orange')
        for s in (-.17, .17):
            g.line([(-55.9+s, y0), (-55.9+s, y1)], .13, 'blue')
    g.zebra(-62.9, -51.1, -38.2, -36.2, 'white', .45, .38, 'red')
    g.zebra(-63.3, -50.9, 12.5, 15.0, 'white', .45, .38, 'red')
    for y in (-38.9, -41.1, -43.2):
        g.chevron(-61.2, -56.4, y, 1.5, .34, 'blue')
    g.chevron(-61.2, -56.4, -33.6, 1.5, .34, 'blue')
    for i in range(7):
        y = -17.0-2.05*i
        for a, b in ((-62.6, -60.2), (-59.2, -56.5)):
            if not any(abs(y-q) < .9 for q in (-20.7, -29.0)):
                g.chevron(a, b, y, .55, .2, 'blue')
    for y in (-20.9, -29.2, -32.2):
        g.words('Public', -61.4, y, 1.9, .95, 0, 'white', font)
        g.words('Staff', -57.85, y, 1.6, .95, 0, 'white', font)
    for x, w, c in ((-61.95, .1, 'white'), (-52.38, .1, 'white'), (-52.52, .12, 'blue')):
        g.line([(x-(.9 if x < -60 else 0), -45.0), (x-(.9 if x < -60 else 0), -38.4)] if x < -60 else [(x, -45.0), (x, -38.4)], w, c)
        if x > -60:
            g.line([(x, -36.0), (x, -9.0)], w, c)
            g.line([(x+.7, 15.2), (x+.7, 32.4)], w, c)
    for x, y in ((-62.5, -40.2), (-51.75, -40.4), (-51.75, -43.6), (-51.6, -31.6)):
        g.bike(x, y, math.pi/2, 'white', .62)
    loop = smooth_line([(-52.3, -25.6), (-50.6, -25.5), (-49.5, -24.4), (-49.4, -23.0), (-50.4, -22.1), (-52.3, -21.9)], 6)
    g.line(loop, .1, 'white')
    for i, y in enumerate((32.0, 29.7, 27.4, 25.1, 22.8, 20.5, 18.2)):
        g.chevron(-55.3, -52.7, y, .75, .22, 'blue', -1)
    for i in range(7):
        g.line([(-51.7, 17.4+2.2*i), (-49.7+.28*i, 18.6+2.2*i)], .16, 'blue')
    south = [[(-64.0, -48.8), (-50.6, -48.8), (-50.9, -45.4), (-63.8, -45.4)]]
    g.hatch(south, 1.5, .13, 'orange')
    for a, b in ((south[0][0], south[0][1]), (south[0][3], south[0][2])):
        g.line([a, b], .14, 'orange')
    north = [[(-63.4, 32.8), (-47.6, 32.8), (-46.0, 36.2), (-65.6, 36.2)], [(-65.6, 36.2), (-46.0, 36.2), (-41.0, 40.0), (-70.0, 40.0)], [(-70.0, 40.0), (-29.5, 40.0), (-29.5, 46.6), (-70.0, 46.6)]]
    g.hatch(north, 1.6, .13, 'orange')
    g.line([(-63.4, 32.7), (-47.6, 32.7)], .14, 'orange')
    g.line([(-29.4, 40.2), (-29.4, 46.6)], .14, 'orange')
    g.line([(-56.0, 34.0), (-56.0, 43.2), (-29.5, 43.2)], .3, 'orange')

    # north road, bend and east road
    c = Paint(P, 'conc')
    bend = smooth_line([(50.0, 41.75), (54.2, 41.45), (57.6, 40.5), (60.2, 38.6), (61.6, 36.0), (62.0, 33.0), (62.05, 30.0)], 5)
    outer = [(-29.0, 41.75)]+bend+[(61.95, 10.0), (61.85, -15.0), (61.5, -26.0), (61.2, -36.0), (61.0, -43.8)]
    inner = offset(outer, -1.55)
    a = [q for q in outer if q[0] > 49 and q[1] > 27.9]
    b = [q for q in inner if q[0] > 49 and q[1] > 27.9]
    for i in range(min(len(a), len(b))-1):
        c.poly([a[i], b[i], b[i+1], a[i+1]], 'blue')
    e = [(58.75, -28.6), (61.35, -28.6), (61.1, -36.0), (60.95, -43.4), (58.35, -43.4), (58.5, -36.0)]
    c.poly(e, 'blue')
    c.line(outer, .1, 'white')
    c.line(outer, .13, 'blue', .16)
    c.line([(60.35, 26.5), (60.3, 5.0), (60.1, -15.0), (59.6, -26.0)], .1, 'white')
    c.line([(-28.0, 40.45), (-23.6, 40.45)], .1, 'white')
    c.line([(-13.4, 40.4), (49.5, 40.35)], .1, 'white')
    for x, y, t in ((56.8, 39.6, -.5), (60.9, 24.0, math.pi/2), (59.8, -31.0, math.pi/2), (59.6, -40.0, math.pi/2)):
        c.bike(x, y, t, 'white', .75)
    c.words('1300', 61.05, -9.4, 1.1, .5, math.pi/2, 'white', font)
    for y in (29.4, 26.3, 20.8, 15.2, 9.6, 4.0, -1.6, -7.2):
        c.line([(68.0, y), (71.4, y)], .1, 'white')
    c.line([(68.0, 29.4), (68.0, -7.2)], .1, 'white')
    for x in range(76, 113, 3):
        c.line([(x-.6, -17.6), (x-.6, -13.4)], .1, 'white')
        if x > 84:
            c.line([(x-.6, -38.4), (x-.6, -33.6)], .1, 'white')
            c.line([(x-.6, -24.8), (x-.6, -29.0)], .1, 'white')

    # Chalong Krung Road
    m = Paint(P, 'mark')
    x0, x1 = -165, 118
    for a, b in ((x0, -76), (-46, 57), (73, x1)):
        m.line([(a, -49.45), (b, -49.45)], .13, 'white')
    m.line([(x0, -57.9), (x1, -57.9)], .13, 'yellow')
    m.line([(x0, -59.7), (x1, -59.7)], .13, 'yellow')
    m.line([(x0, -69.1), (x1, -69.1)], .13, 'white')
    for y in (-52.25, -55.05, -62.9, -66.0):
        m.dash([(x0, y), (x1, y)], .12, 'white', 3.0, 6.0, 1.0)
    for x in (-20.0, 31.0):
        for y, t in ((-53.6, 0), (-61.2, math.pi)):         # traffic keeps left
            arrow(m, x, y, t)


def arrow(m, x, y, turn):
    c, s = math.cos(turn), math.sin(turn)
    P = lambda a, b: (x+a*c-b*s, y+a*s+b*c)
    m.poly([P(-2.2, -.08), P(.6, -.08), P(.6, .08), P(-2.2, .08)], 'white')
    m.poly([P(.6, -.32), P(2.2, 0), P(.6, .32)], 'white')


def mound(B, where):
    """Grass slope between the sign wall and the lawn, and the two planted beds beside the stairs."""
    D = {d['id']: d for d in B['details']}
    m, g = D['lawn_mound'], Geo()
    N, M = 40, 10

    def at(line, s):
        d = [0.0]
        for p, q in zip(line, line[1:]):
            d.append(d[-1]+math.hypot(q[0]-p[0], q[1]-p[1]))
        t = s*d[-1]
        for (p, q), a, b in zip(zip(line, line[1:]), d, d[1:]):
            if t <= b+1e-9:
                k = (t-a)/(b-a)
                return [p[i]+(q[i]-p[i])*k for i in range(3)]
        return line[-1]
    grid = []
    for i in range(N+1):
        a, b = at(m['top'], i/N), at(m['bottom'], i/N)
        row = []
        for j in range(M+1):
            f = j/M
            h = 1-f*f*(3-2*f)
            row.append((a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, .262+(a[2]-.262)*(.45*h+.55*(1-f))))
        grid.append(row)
    for i in range(N):
        for j in range(M):
            g.face([grid[i][j+1], grid[i+1][j+1], grid[i+1][j], grid[i][j]], 'lawn', smooth=True)
    for row, turn in ((grid[0], 1), (grid[-1], -1)):
        for p, q in zip(row, row[1:]):
            f = [(p[0], p[1], .1), (q[0], q[1], .1), q, p][::turn]
            g.face(f, 'soil')
    g.face([(*q[:2], 2.76) for q in ccw(D['planting_strip']['polygon'])], 'lawn')
    g.face([(*q[:2], 2.0) for q in ccw(D['planter_south_east']['polygon'])], 'lawn')
    return g.build('Lawn slope', where)
