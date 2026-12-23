"""Trees, palms, hedges, shrubs and grass. All of them are grown by this file, no outside models.

Every kind of tree has a few prototypes with real leaves. The trees on the site are linked copies of them, turned and
scaled. Two float attributes drive the leaf shader: shade (0 deep in the crown, 1 at its surface) and tone (random).
"""
import bpy
import math
import numpy as np
import mats
from kit import SHIFT, Geo, along, area, bounds, ccw, col, place

W = 'Plants/'
UP = np.array([0., 0., 1.])
GROWN, BALL = {}, {}                                        # name of a tree: its branches and places of leaves, kept for its plain version

for k, c in (('leaf_simple_light', '#6E9636'), ('leaf_simple_dark', '#3A672B')):
    mats.plain(k, c, .9, grain=.1, spec=.1)


def unit(v):
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def cross_frame(d):
    """Two directions square to every row of d."""
    a = np.cross(d, UP)
    bad = np.linalg.norm(a, axis=-1) < 1e-3
    a[bad] = (1, 0, 0)
    a = unit(a)
    return a, np.cross(d, a)


# ------------------------------------------------------------------ wood
class Tree:
    """Grows branches level by level. Every branch is a polyline with a radius at each point."""

    def __init__(self, seed):
        self.r = np.random.default_rng(seed)
        self.branches, self.twigs = [], []

    def branch(self, start, d, length, r0, r1, steps, wander=.12, lift=0.0, flat=0.0):
        """lift bends it up (or down when negative), flat pulls it to the horizontal."""
        p, d, out = np.array(start, float), unit(np.array(d, float)), []
        for i in range(steps+1):
            out.append((*p, r0+(r1-r0)*(i/steps)**.8))
            d = d+self.r.normal(0, wander, 3)+UP*lift/steps*3
            d[2] *= 1-flat
            d = unit(d)
            p = p+d*length/steps
        b = np.array(out)
        self.branches.append(b)
        return b

    def fork(self, parent, t, angle, turn):
        """Point and direction of a side shoot at the share t of the parent."""
        k = t*(len(parent)-1)
        i = min(int(k), len(parent)-2)
        f = k-i
        p = parent[i]*(1-f)+parent[i+1]*f
        d = unit(parent[i+1, :3]-parent[i, :3])
        a, b = cross_frame(d[None])
        side = a[0]*math.cos(turn)+b[0]*math.sin(turn)
        return p[:3], unit(d*math.cos(angle)+side*math.sin(angle)), p[3]

    def shoots(self, parent, n, lo, hi, angle, length, ratio, steps, spread=.25, sides=None, **k):
        """n side shoots between lo and hi of the parent, turned by the golden angle."""
        out, turn0 = [], self.r.uniform(0, 6.28)
        for i in range(n):
            t = lo+(hi-lo)*(i+.5+self.r.uniform(-.3, .3))/n
            turn = turn0+i*2.4 if sides is None else sides[i % len(sides)]+self.r.normal(0, .25)
            p, d, r = self.fork(parent, min(t, .999), angle*self.r.uniform(1-spread, 1+spread), turn)
            le = length*(1-.45*t)*self.r.uniform(.75, 1.2)
            out.append(self.branch(p, d, le, max(r*ratio, .004), .004, steps, **k))
        return out

    def leaf_points(self, twigs, per, lo=.1):
        """Leaf bases and their twig directions along a list of twigs."""
        P, D = [], []
        for b in twigs:
            t = self.r.uniform(lo, 1, per)*(len(b)-1)
            i = np.minimum(t.astype(int), len(b)-2)
            f = (t-i)[:, None]
            P.append(b[i, :3]*(1-f)+b[i+1, :3]*f)
            D.append(b[i+1, :3]-b[i, :3])
        return np.concatenate(P), unit(np.concatenate(D))

    def wood(self, mat, sides=(9, 7, 5, 4, 3), thin=.006):
        g = Geo()
        for b in self.branches:
            r = b[0, 3]
            if r < thin:
                n = 3
            else:
                n = sides[0] if r > .1 else sides[1] if r > .05 else sides[2] if r > .02 else sides[3]
            tube(g, b, n, mat)
        return g


def tube(g, b, n, mat):
    """Branch skin with u around and v along, both in metres."""
    P = b[:, :3]
    D = unit(np.gradient(P, axis=0))
    a = np.cross(D[0], UP if abs(D[0][2]) < .9 else np.array([1., 0, 0]))
    a = unit(a)
    rings, u = [], 0.0
    for i in range(len(P)):
        a = unit(a-D[i]*a.dot(D[i]))
        c = np.cross(D[i], a)
        t = np.arange(n)*2*math.pi/n
        rings.append(P[i]+(np.outer(np.cos(t), a)+np.outer(np.sin(t), c))*b[i, 3])
    k = 2*math.pi*max(b[0, 3], .02)
    for i in range(len(P)-1):
        s = float(np.linalg.norm(P[i+1]-P[i]))
        for j in range(n):
            q = (j+1) % n
            g.face([rings[i][j], rings[i+1][j], rings[i+1][q], rings[i][q]][::-1], mat, [(k*j/n, u), (k*j/n, u+s), (k*(j+1)/n, u+s), (k*(j+1)/n, u)][::-1], True)
        u += s


# ------------------------------------------------------------------ leaves
def leaf_cards(rng, P, D, size, wide, up=.55, out=None, droop=.0, fold=.25, jitter=.03, vary=.25, along_=.5):
    """One folded four-corner leaf per point. up: how much leaves turn their face to the sky."""
    n = len(P)
    P = P+rng.normal(0, jitter, (n, 3))
    side = unit(rng.normal(0, 1, (n, 3)))
    d = unit(D*along_+side*(1-along_)+(out*.35 if out is not None else 0)-UP*droop)
    nrm = unit(rng.normal(0, 1, (n, 3))*(1-up)+UP*up+(out*.35 if out is not None else 0))
    w = unit(np.cross(nrm, d))
    nrm = np.cross(d, w)
    L = size*rng.uniform(1-vary, 1+vary, n)[:, None]
    b = L*wide*.5
    v = np.empty((n, 4, 3))
    v[:, 0] = P
    v[:, 1] = P+d*L*.45+w*b+nrm*L*fold*.35
    v[:, 2] = P+d*L-nrm*L*.12
    v[:, 3] = P+d*L*.45-w*b+nrm*L*fold*.35
    return v


def depth(points, centre, squash=1.0):
    """0 at the heart of the crown, 1 at its surface, measured per direction."""
    q = (points-centre)*np.array([1, 1, squash])
    r = np.linalg.norm(q, axis=1)
    az = ((np.arctan2(q[:, 1], q[:, 0])+math.pi)/(2*math.pi)*14).astype(int) % 14
    el = np.clip(((q[:, 2]/np.maximum(r, 1e-6)+1)*4).astype(int), 0, 7)
    b = az*8+el
    top = np.zeros(14*8)
    np.maximum.at(top, b, r)
    top = np.maximum(top, np.quantile(r, .5))
    return np.clip((r/top[b]-.35)/.58, 0, 1)


def finish(name, wood, cards, mat, shade, tone, wood_shade=None):
    """Wood and leaves as one mesh with the attributes the shaders read."""
    base = wood.mesh('tmp', weld=1e-4) if wood is not None and wood.f else None
    n0 = len(base.vertices) if base else 0
    l0 = len(base.loops) if base else 0
    p0 = len(base.polygons) if base else 0
    n = len(cards)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n0+n*4)
    me.loops.add(l0+n*4)
    me.polygons.add(p0+n)
    co = np.empty((n0+n*4, 3), np.float32)
    lv = np.empty(l0+n*4, np.int32)
    ls = np.empty(p0+n, np.int32)
    mi = np.zeros(p0+n, np.int32)
    uv = np.zeros((l0+n*4, 2), np.float32)
    slots = []
    if base:
        a = np.empty(n0*3, np.float32)
        base.vertices.foreach_get('co', a)
        co[:n0] = a.reshape(-1, 3)
        base.loops.foreach_get('vertex_index', (b := np.empty(l0, np.int32)))
        lv[:l0] = b
        base.polygons.foreach_get('loop_start', (b := np.empty(p0, np.int32)))
        ls[:p0] = b
        base.polygons.foreach_get('material_index', (b := np.empty(p0, np.int32)))
        mi[:p0] = b
        base.uv_layers[0].data.foreach_get('uv', (b := np.empty(l0*2, np.float32)))
        uv[:l0] = b.reshape(-1, 2)
        slots = list(base.materials)
        bpy.data.meshes.remove(base)
    co[n0:] = cards.reshape(-1, 3)
    lv[l0:] = np.arange(n0, n0+n*4)
    ls[p0:] = l0+np.arange(n)*4
    ms = mat if isinstance(mat, (list, tuple)) else [mat]
    for m in slots+[mats.get(m) for m in ms]:
        me.materials.append(m)
    mi[p0:] = len(slots)+(tone if len(ms) > 1 and tone.dtype.kind == 'i' else 0)
    uv[l0:] = np.tile(np.array([[.5, 0], [1, .5], [.5, 1], [0, .5]], np.float32), (n, 1))
    me.vertices.foreach_set('co', co.ravel())
    me.loops.foreach_set('vertex_index', lv)
    me.polygons.foreach_set('loop_start', ls)
    me.polygons.foreach_set('material_index', mi)
    me.polygons.foreach_set('use_smooth', np.r_[np.ones(p0, bool), np.zeros(n, bool)])
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    ws = np.ones(n0) if wood_shade is None else np.clip(wood_shade(co[:n0]), 0, 1)
    for key, a, b in (('shade', ws, shade), ('tone', np.zeros(n0), tone)):
        me.attributes.new(key, 'FLOAT', 'POINT').data.foreach_set('value', np.r_[a, np.repeat(b, 4)].astype(np.float32))
    me.validate()
    me.update()
    return me


def crown(name, t, twigs, per, size, wide, leaf, barkm, up=.55, squash=1.0, droop=.1, lo=.05, low_wood=None, **k):
    P, D = t.leaf_points(twigs, per, lo)
    GROWN[name] = t, P[::9]
    c = np.array([*P[:, :2].mean(0), np.quantile(P[:, 2], .35)])
    s = depth(P, c, squash)
    out = unit(P-c)
    cards = leaf_cards(t.r, P, D, size, wide, up, out, droop, **k)
    g = np.repeat(t.r.uniform(0, 1, len(twigs)), per)          # a twig keeps its own tone
    tone = np.clip(.55*g+.45*t.r.uniform(0, 1, len(P)), 0, 1)
    zc = c[2]
    return finish(name, t.wood(barkm), cards, leaf, s*.8+.2*np.clip((P[:, 2]-zc)/2+.6, 0, 1), tone, lambda v: 1.15-np.clip((v[:, 2]-zc+1.6)/2.4, 0, 1)*.6)


# ------------------------------------------------------------------ kinds of trees, heights in metres
def tier(seed, H=9.5):
    """Terminalia: one straight stem, flat storeys of thin branches, small dark leaves."""
    t = Tree(seed)
    stem = t.branch((0, 0, -.2), (0, 0, 1), H, .17, .03, 14, .025)
    twigs = []
    levels = 8
    for i in range(levels):
        s = i/(levels-1)
        z = .30+.66*s
        reach = 3.9*(1-.62*s**1.5)*(.86+.14*math.sin(3*s))
        n = 7 if i < 5 else 6
        a0 = t.r.uniform(0, 6.28)
        for k in range(n):
            p, d, r = t.fork(stem, z+t.r.uniform(-.018, .018), math.radians(80-22*s), a0+k*6.283/n+t.r.normal(0, .14))
            b = t.branch(p, d, reach*t.r.uniform(.82, 1.12), .05*(1-.5*s), .008, 6, .07, .03, .22)
            for c in t.shoots(b, 8, .22, .98, math.radians(48), reach*.42, .55, 4, sides=(0, math.pi), wander=.08, flat=.3, lift=.03):
                twigs.append(c)
                twigs += t.shoots(c, 3, .25, .95, math.radians(46), reach*.2, .6, 2, sides=(0, math.pi), wander=.08, flat=.3, lift=.05)
            twigs.append(b)
    return crown(f'Tiered tree {seed}', t, twigs, 34, .135, .5, 'leaf_tier', 'bark', up=.72, squash=1.6, droop=.02, jitter=.055)


def broad(seed, H=9.0, leaf='leaf_broad', barkm='bark', size=.17, wide=.42, open_=1.0, trunk=2.6, lean=.05, per=30):
    """Round-headed shade tree with a short stem and heavy limbs."""
    t = Tree(seed)
    a = t.r.uniform(0, 6.28)
    stem = t.branch((0, 0, -.2), (math.cos(a)*lean, math.sin(a)*lean, 1), trunk+.2, .22, .16, 7, .035)
    twigs = []
    n = 5
    a0 = t.r.uniform(0, 6.28)
    for i in range(n+1):
        tip = i == n
        p, d, r = t.fork(stem, .999 if i < 3 or tip else .82, math.radians(9 if tip else t.r.uniform(30, 52)), a0+i*6.283/n)
        limb = t.branch(p, d, (H-trunk)*(.62 if tip else .56)*t.r.uniform(.9, 1.1), .11, .035, 8, .10, .10)
        for b in t.shoots(limb, 6, .22, 1.0, math.radians(52*open_), 2.9, .62, 5, wander=.12, lift=.05):
            for c in t.shoots(b, 6, .18, 1.0, math.radians(48), 1.45, .55, 3, wander=.12, lift=.02):
                twigs.append(c)
                twigs += t.shoots(c, 2, .3, .95, math.radians(45), .62, .6, 2, wander=.1)
    return crown(f'Shade tree {seed}', t, twigs, per, size, wide, leaf, barkm, up=.5, droop=.18, jitter=.06)


def umbrella(seed, H=9.6):
    """Leaning rain tree: high open crown with fine leaves, light falls through."""
    t = Tree(seed)
    stem = t.branch((0, 0, -.2), (-.27, .11, 1), 4.6, .22, .15, 9, .03, .03)
    twigs = []
    a0 = t.r.uniform(0, 6.28)
    for i in range(6):
        p, d, r = t.fork(stem, .999 if i < 4 else .85, math.radians(t.r.uniform(34, 58)), a0+i*1.05)
        limb = t.branch(p, d, 5.6*t.r.uniform(.85, 1.15), .10, .03, 9, .10, .05)
        for b in t.shoots(limb, 7, .3, 1.0, math.radians(48), 2.7, .6, 6, wander=.11, flat=.10, lift=.05):
            for c in t.shoots(b, 6, .25, 1.0, math.radians(42), 1.2, .55, 3, wander=.1, flat=.15):
                twigs.append(c)
                twigs += t.shoots(c, 2, .3, .95, math.radians(45), .6, .6, 2, wander=.1, flat=.2)
    return crown(f'Umbrella tree {seed}', t, twigs, 26, .10, .46, 'leaf_light', 'bark_grey', up=.7, squash=1.5, droop=.05, jitter=.05)


def round_(seed, H=6.4):
    """Street tree that is cut back every year: thick stem, a compact ball of large leaves."""
    t = Tree(seed)
    a = t.r.uniform(0, 6.28)
    stem = t.branch((0, 0, -.2), (math.cos(a)*.10, math.sin(a)*.10, 1), 3.5, .17, .13, 7, .05)
    twigs, a0 = [], t.r.uniform(0, 6.28)
    for i in range(7):
        p, d, r = t.fork(stem, .999 if i < 4 else .86, math.radians(t.r.uniform(18, 58)), a0+i*1.35)
        limb = t.branch(p, d, 1.5*t.r.uniform(.8, 1.15), .075, .03, 5, .10, .12)
        for b in t.shoots(limb, 6, .35, 1.0, math.radians(48), 1.3, .55, 4, wander=.12, lift=.10):
            twigs += t.shoots(b, 5, .1, 1.0, math.radians(48), .7, .55, 3, wander=.12)
            twigs.append(b)
    return crown(f'Street tree {seed}', t, twigs, 22, .25, .46, 'leaf_light', 'bark_grey', up=.45, droop=.35, jitter=.05)


def young(seed, H=4.6):
    """Newly planted tree with bamboo props."""
    t = Tree(seed)
    stem = t.branch((0, 0, -.1), (.04, .02, 1), H*.8, .045, .015, 9, .05)
    twigs = []
    for b in t.shoots(stem, 12, .42, 1.0, math.radians(46), 1.35, .6, 5, wander=.12, lift=.12):
        twigs += t.shoots(b, 5, .15, 1.0, math.radians(44), .62, .6, 3, wander=.12, lift=.05)
        twigs.append(b)
    me = crown(f'Young tree {seed}', t, twigs, 22, .19, .40, 'leaf_light', 'bark_grey', up=.5, droop=.25, jitter=.04)
    return me


def props(where, x, y, z, i):
    g = Geo()
    for k in range(3):
        a = k*2.09+.4+i
        c, s = math.cos(a), math.sin(a)
        g.tube([(c*1.05, s*1.05, -.05), (-c*.05, -s*.05, 1.75)], .025, 'wood', 7)
    g.tube([(-.05, 0, 1.6), (.05, .03, 1.62), (.02, -.05, 1.64)], .04, 'cable', 6)
    place(f'Tree props {i}', g.mesh('Tree props'), where, x, y, z)


def palm(seed, H=6.2):
    """Manila palm: slim ringed stem, green crown shaft, arching feather leaves, orange fruit."""
    r = np.random.default_rng(seed)
    g = Geo()
    lean = r.uniform(-.08, .08, 2)
    P = np.array([[lean[0]*z*(z/H)*1.2, lean[1]*z*(z/H)*1.2, z, .105-.035*(max(z, 0)/H)**.7+.05*math.exp(-max(z, 0)*3)] for z in np.linspace(-.15, H, 30)])
    tube(g, P, 12, 'bark_palm')
    top = P[-1, :3]
    shaft = np.array([[*(top[:2]), top[2]+z, w] for z, w in ((0, .078), (.12, .092), (.45, .075), (.85, .04))])
    tube(g, shaft, 12, 'palm_shaft')
    head = shaft[-1, :3]
    V, S = [], []
    n = 13
    for i in range(n):
        az = i*2.4+r.uniform(-.2, .2)
        rise = math.radians(78-88*(i/(n-1))**.9)
        le = 2.15*r.uniform(.9, 1.1)
        d = np.array([math.cos(az)*math.cos(rise), math.sin(az)*math.cos(rise), math.sin(rise)])
        p = head-np.array([0, 0, .35*(i/n)])
        pts = [np.array([*p, .022])]
        for k in range(12):
            d = unit(d-UP*.115*(1+k*.09))
            p = p+d*le/12
            pts.append(np.array([*p, .022*(1-k/12)+.004]))
        B = np.array(pts)
        tube(g, B, 5, 'palm_shaft')
        m = 46
        for side in (-1, 1):
            t = np.linspace(.16, .995, m)*(len(B)-1)
            q = np.minimum(t.astype(int), len(B)-2)
            f = (t-q)[:, None]
            base = B[q, :3]*(1-f)+B[q+1, :3]*f
            ax = unit(B[q+1, :3]-B[q, :3])
            a, b = cross_frame(ax)
            le2 = .58*np.sin(np.linspace(.35, 2.75, m))**.7*r.uniform(.9, 1.1, m)
            up = np.where(np.arange(m) % 2 == 0, .38, .12)[:, None]
            dd = unit(a*side+ax*.55-b*up*-1*np.sign(b[:, 2:3]+1e-6)-UP*.10)
            w = unit(np.cross(dd, UP))*.021
            tip = base+dd*le2[:, None]-UP*(le2[:, None]**2)*.42
            mid = base+dd*le2[:, None]*.5-UP*(le2[:, None]**2)*.08
            V.append(np.stack([base, mid+w, tip, mid-w], 1))
            S.append(np.full(m, .75+.25*(1-i/n)))
    V, S = np.concatenate(V), np.concatenate(S)
    # fruit under the crown shaft
    F = []
    for k in range(4):
        az = k*1.7+seed
        c = np.array([math.cos(az), math.sin(az), 0])
        for _ in range(150):
            s = r.uniform(.1, 1)
            p = top+c*(.12+.38*s)+np.array([0, 0, .02-.55*s*s])+r.normal(0, .055, 3)
            F.append(p)
    F = np.array(F)
    f = leaf_cards(r, F, unit(r.normal(0, 1, F.shape)), .05, .9, 0, None, 0, .1, .0)
    kind = np.r_[np.zeros(len(V), int), np.ones(len(f), int)]
    me = finish(f'Manila palm {seed}', g, np.concatenate([V, f]), ['leaf_palm', 'palm_fruit'], np.r_[S, np.ones(len(f))], kind, None)
    me.attributes['tone'].data.foreach_set('value', np.repeat(r.uniform(0, 1, len(me.vertices)//4+1), 4)[:len(me.vertices)].astype(np.float32))
    return me


def clump(seed, stems=9):
    """Areca palm: many thin stems from one foot."""
    r = np.random.default_rng(seed)
    g, V, S = Geo(), [], []
    for j in range(stems):
        a, d0 = r.uniform(0, 6.28), r.uniform(.05, .42)
        foot = np.array([math.cos(a)*d0, math.sin(a)*d0, -.05])
        out = np.array([math.cos(a), math.sin(a), 0])*r.uniform(.05, .28)
        H = r.uniform(.8, 2.7)
        P = np.array([[*(foot+out*z*z/H*.8+UP*z), .03] for z in np.linspace(0, H, 8)])
        tube(g, P, 7, 'palm_shaft')
        for i in range(6):
            az, rise, le = r.uniform(0, 6.28), math.radians(r.uniform(38, 80)), r.uniform(1.1, 1.7)
            d = np.array([math.cos(az)*math.cos(rise), math.sin(az)*math.cos(rise), math.sin(rise)])
            p, B = P[-1, :3], [np.array([*P[-1, :3], .011])]
            for k in range(8):
                d = unit(d-UP*.16)
                p = p+d*le/8
                B.append(np.array([*p, .009*(1-k/8)+.002]))
            B = np.array(B)
            tube(g, B, 3, 'palm_shaft')
            m = 26
            for side in (-1, 1):
                t = np.linspace(.2, .99, m)*(len(B)-1)
                q = np.minimum(t.astype(int), len(B)-2)
                f = (t-q)[:, None]
                base = B[q, :3]*(1-f)+B[q+1, :3]*f
                ax = unit(B[q+1, :3]-B[q, :3])
                aa, _ = cross_frame(ax)
                le2 = (.40*np.sin(np.linspace(.5, 2.8, m))**.6)[:, None]
                dd = unit(aa*side+ax*.7+UP*.25)
                w = unit(np.cross(dd, UP))*.017
                V.append(np.stack([base, base+dd*le2*.5+w, base+dd*le2-UP*le2**2*.5, base+dd*le2*.5-w], 1))
                S.append(np.full(m, r.uniform(.55, 1)))
    V, S = np.concatenate(V), np.concatenate(S)
    return finish(f'Clump palm {seed}', g, V, 'leaf_palm', S, r.uniform(0, 1, len(V)))


def banana(seed):
    """Banana plants of the kind that grows wild along the canal."""
    r = np.random.default_rng(seed)
    g, V, S = Geo(), [], []
    for j in range(3):
        a = r.uniform(0, 6.28)
        foot = np.array([math.cos(a)*.7*j/2, math.sin(a)*.7*j/2, -.05])
        H = r.uniform(1.6, 2.6)
        P = np.array([[*(foot+UP*z), .13*(1-.5*z/H)] for z in np.linspace(0, H, 6)])
        tube(g, P, 9, 'palm_shaft')
        for i in range(8):
            az, rise, le = i*2.4+r.uniform(-.3, .3), math.radians(r.uniform(42, 82)), r.uniform(1.6, 2.3)
            d = np.array([math.cos(az)*math.cos(rise), math.sin(az)*math.cos(rise), math.sin(rise)])
            p, B = P[-1, :3], [P[-1, :3]]
            for k in range(9):
                d = unit(d-UP*.17)
                p = p+d*le/9
                B.append(p)
            B = np.array(B)
            wide = .28*np.sin(np.linspace(.25, 3.05, len(B)))**.7
            s = unit(np.cross(unit(np.gradient(B, axis=0)), UP))
            for k in range(1, len(B)-1):
                for side in (-1, 1):
                    q = [B[k], B[k]+(s[k]*side-UP*.25)*wide[k], B[k+1]*.97+B[k]*.03+(s[k+1]*side-UP*.25)*wide[k+1]*.96, B[k+1]]
                    V.append(np.array(q if side > 0 else q[::-1]))
                    S.append(.8)
    return finish(f'Banana {seed}', g, np.array(V), 'leaf_palm', np.array(S), r.uniform(.3, 1, len(V)))


# ------------------------------------------------------------------ clipped and small plants
def box_leaves(r, line, width, height, density, size):
    """Leaves on the skin of a clipped hedge along a plan line."""
    P, N = [], []
    for a, b in zip(line, line[1:]):
        a, b = np.array(a), np.array(b)
        L = np.linalg.norm(b-a)
        d = (b-a)/L
        s = np.array([-d[1], d[0]])
        for n, kind in ((int(L*width*density), 'top'), (int(L*height*density), 'l'), (int(L*height*density), 'r'), (int(width*height*density), 'a'), (int(width*height*density), 'b')):
            u, v = r.uniform(0, 1, n), r.uniform(-.5, .5, n)
            if kind == 'top':
                p = np.c_[a+np.outer(u*L, d)+np.outer(v*width, s), np.full(n, height)]
                m = np.tile([0, 0, 1.], (n, 1))
            elif kind in 'lr':
                k = .5 if kind == 'l' else -.5
                p = np.c_[a+np.outer(u*L, d)+s*k*width, (v+.5)*height]
                m = np.tile([*(s*k*2), 0], (n, 1))
            else:
                e, k = (a, -1) if kind == 'a' else (b, 1)
                p = np.c_[e+np.outer(v*width, s), u*height]
                m = np.tile([*(d*k), 0], (n, 1))
            P.append(p)
            N.append(m)
    return np.concatenate(P), np.concatenate(N)


def skin_cards(r, P, N, size, wide=.5):
    n = len(P)
    P = P+N*r.normal(-.02, .035, n)[:, None]+r.normal(0, .02, (n, 3))
    nrm = unit(N+r.normal(0, .55, (n, 3)))
    d = unit(np.cross(nrm, r.normal(0, 1, (n, 3))))
    w = np.cross(nrm, d)
    L = size*r.uniform(.7, 1.3, n)[:, None]
    return np.stack([P, P+d*L*.45+w*L*wide*.5, P+d*L+nrm*L*.15, P+d*L*.45-w*L*wide*.5], 1)


def hedge(name, r, line, width, height, density=520, size=.062):
    P, N = box_leaves(r, line, width, height, density, size)
    g = Geo()
    for a, b in zip(line, line[1:]):
        g.strip([a, b], width-.10, 0, 'hedge_core', height-.06)
    big = .55+.45*np.clip(P[:, 2]/height+.2, 0, 1)
    return finish(name, g, skin_cards(r, P, N, size), 'leaf_hedge', big*r.uniform(.7, 1, len(P)), r.uniform(0, 1, len(P)))


def cone_bush(seed, H=1.55):
    r = np.random.default_rng(seed)
    n = 5200
    t = 1-np.sqrt(r.uniform(0, 1, n))
    a = r.uniform(0, 6.28, n)
    R0 = .50
    rad = R0*np.where(t < .12, .75+t*2.1, (1-t)/.88)
    z = .10+t*H
    P = np.c_[np.cos(a)*rad, np.sin(a)*rad, z]
    N = unit(np.c_[np.cos(a), np.sin(a), np.full(n, .35)])
    g = Geo()
    g.cyl(0, 0, .12, .28, R0*.62, 'hedge_core', 14, R0*.9)
    g.cyl(0, 0, .28, H, R0*.9, 'hedge_core', 14, .02)
    g.cyl(0, 0, -.05, .15, .04, 'bark', 8)
    return finish('Cone bush', g, skin_cards(r, P, N, .06), 'leaf_dark', np.clip(.6+.4*t+r.uniform(-.15, .15, n), 0, 1), r.uniform(0, 1, n))


def shrub(seed, flowers=True):
    r = np.random.default_rng(seed)
    n = 5200
    v = unit(r.normal(0, 1, (n, 3)))
    v[:, 2] = np.abs(v[:, 2])*1.0-.12
    lump = 1+.16*np.sin(v[:, 0]*5+seed)*np.cos(v[:, 1]*4+seed)+.1*np.sin(v[:, 2]*7)
    rad = r.uniform(.45, 1, n)**.4*lump
    P = v*rad[:, None]*np.array([.62, .62, .72])+UP*.18
    s = np.clip((rad/lump-.55)/.45, 0, 1)*np.clip(.55+P[:, 2], 0, 1)
    c = leaf_cards(r, P, v, .095, .5, .35, v, .0, .2, .02)
    g = Geo()
    for k in range(7):
        a = k*.9
        g.tube([(0, 0, -.05), (math.cos(a)*.2, math.sin(a)*.2, .4)], .012, 'bark', 4)
    kind, tone = np.zeros(n, int), r.uniform(0, 1, n)
    if flowers:
        m = 300
        q = unit(r.normal(0, 1, (m, 3)))
        q[:, 2] = np.abs(q[:, 2])
        lump = 1+.16*np.sin(q[:, 0]*5+seed)*np.cos(q[:, 1]*4+seed)+.1*np.sin(q[:, 2]*7)
        F = q*(lump*1.03)[:, None]*np.array([.62, .62, .72])+UP*.18
        e = np.concatenate([skin_cards(r, F, q, .062, .9) for _ in range(2)])
        c = np.concatenate([c, e])
        kind = np.r_[kind, np.ones(len(e), int)]
        s = np.r_[s, np.ones(len(e))]
        tone = np.r_[tone, r.uniform(0, 1, len(e))]
    me = finish(f'Shrub {seed}', g, c, ['leaf_broad', 'flower_white'] if flowers else ['leaf_broad', 'leaf_light'], s, kind)
    k = len(me.vertices)-4*len(c)
    me.attributes['tone'].data.foreach_set('value', np.r_[np.zeros(k), np.repeat(tone, 4)].astype(np.float32))
    return me


# ------------------------------------------------------------------ far and simple versions
def far_tree(seed, H=8.0, wide=3.4, leaf='leaf_far', n=850, size=.80):
    """A few hundred large leaves around a loose crown, for trees more than a hundred metres away."""
    r = np.random.default_rng(seed)
    m = 11
    C = np.c_[np.clip(r.normal(0, wide*.40, (m, 2)), -wide*.62, wide*.62), r.uniform(H*.42, H*.84, m)]
    R0 = r.uniform(.34, .56, m)*wide
    k = r.integers(0, m, n)
    v = unit(r.normal(0, 1, (n, 3)))
    v[:, 2] = np.where(v[:, 2] < -.3, -v[:, 2], v[:, 2])
    P = C[k]+v*(R0[k]*r.uniform(.75, 1.02, n))[:, None]*np.array([1, 1, .75])
    s = depth(P, np.array([0, 0, H*.55]))
    g = Geo()
    g.cyl(0, 0, -.2, H*.55, .16, 'bark', 5, .08, cap=False)
    c = skin_cards(r, P, v, size, .62)
    return finish(f'Far tree {seed}', g, c, leaf, np.clip(s*.6+.4*np.clip((P[:, 2]-H*.4)/(H*.45), 0, 1), 0, 1), np.clip(.6*r.uniform(0, 1, m)[k]+.4*r.uniform(0, 1, n), 0, 1))


# ------------------------------------------------------------------ plain plants for the toon look, where Freestyle would draw a line around every leaf
def ball(n):
    """Points and four-sided faces of a round ball, made from a cube with n x n faces on each side."""
    if n not in BALL:
        t = np.tan(np.linspace(-1, 1, n+1)*math.pi/4)
        a, b = (q.ravel() for q in np.meshgrid(t, t, indexing='ij'))
        one, i = np.ones_like(a), (np.arange(n)[:, None]*(n+1)+np.arange(n)).ravel()
        V = np.concatenate([np.stack(q, -1) for q in ((a, b, one), (b, a, -one), (one, a, b), (-one, b, a), (b, one, a), (a, -one, b))])
        F = np.concatenate([np.stack([i, i+n+1, i+n+2, i+1], -1)+k*(n+1)**2 for k in range(6)])
        _, first, same = np.unique(np.round(V, 5), axis=0, return_index=True, return_inverse=True)
        BALL[n] = unit(V[first]), same.reshape(-1)[F]
    return BALL[n]


def masses(name, wood, C, R, leaf, fine):
    """Round masses of leaves at C with the half axes R, flatter below like clouds. Faces deep inside another mass are left out."""
    from street import join
    u, f = ball(fine)
    under = lambda z: np.where(z < 0, .8, 1.0)
    V, F = [], []
    for i in range(len(C)):
        a, b, c = (u*7+(i, 2*i, 3*i)).T
        q = u*R[i]*(1+.04*(np.sin(a*.6)+np.sin(b*.6)+np.sin(c*.6))+.05*np.sin(a)*np.sin(b)+.05*np.sin(b+1)*np.sin(c))[:, None]
        q[:, 2] *= under(q[:, 2])
        q += C[i]
        hidden = np.zeros(len(q), bool)
        for j in range(len(C)):
            if j != i:
                e = (q-C[j])/R[j]
                e[:, 2] /= under(e[:, 2])
                hidden |= (e**2).sum(1) < .8
        F.append(f[~hidden[f].all(1)]+len(u)*i)
        V.append(q)
    used, F = np.unique(np.concatenate(F), return_inverse=True)
    me = bpy.data.meshes.new('leaves')
    me.from_pydata(np.concatenate(V)[used].tolist(), [], F.reshape(-1, 4).tolist())
    me.materials.append(mats.get(leaf))
    me.shade_smooth()
    return join(name, wood.mesh('wood'), me)


def simple_tree(name, grown, k, leaf='leaf_simple', size=2.25, least=.5, fine=5, limb=.06, flat=1.0):
    """The same tree in plain shapes: its stem and limbs, and k round masses where its leaves are."""
    t, P = GROWN[grown]
    r = np.random.default_rng(7)
    P = P[r.choice(len(P), min(3000, len(P)), False)]
    C = P[r.choice(len(P), k, False)]
    for _ in range(30):
        near = ((P[:, None]-C[None])**2).sum(-1).argmin(1)
        C = np.array([P[near == i].mean(0) if (near == i).any() else C[i] for i in range(k)])
    sd = np.array([P[near == i].std(0) if (near == i).any() else (0, 0, 0) for i in range(k)])
    g = Geo()
    for b in t.branches:
        if b[0, 3] >= limb:
            tube(g, b[np.unique(np.linspace(0, len(b)-1, 5).astype(int))]*(1, 1, 1, 1.25), 7, 'bark_simple')
    return masses(name, g, C, np.maximum(size*(.5*sd+.5*sd.mean(1, keepdims=True)), least)*(1, 1, flat), leaf, fine)


def simple_tier(H=9.3, storeys=6):
    """Terminalia in plain shapes: flat storeys on one straight stem, measures as in tier()."""
    s = np.linspace(0, 1, storeys)
    reach = 3.7*(1-.62*s**1.5)*(.86+.14*np.sin(3*s))
    g = Geo()
    g.cyl(0, 0, -.2, H*.95, .2, 'bark_simple', 8, .06)
    return masses('Simple tiered tree', g, np.c_[np.zeros((storeys, 2)), H*(.33+.64*s)], np.c_[reach, reach, .5-.12*s], 'leaf_simple_dark', 6)


def simple_palm(name, heads, n):
    """Stems with a star of n bent leaves each. heads: foot, top, length of the leaves, thickness of the stem."""
    g = Geo()
    for i, (foot, top, reach, thick) in enumerate(heads):
        top = np.array(top, float)
        tube(g, np.array([[*foot, thick], [*top, thick*.7]]), 7, 'bark_simple')
        for k in range(n):
            a, rise = k*2.4+i, math.radians(74-84*k/(n-1))
            d, side = np.array([math.cos(a)*math.cos(rise), math.sin(a)*math.cos(rise), math.sin(rise)]), np.array([-math.sin(a), math.cos(a), 0])
            rib = [top-UP*.05]
            for _ in range(6):
                d = unit(d-UP*.24)
                rib.append(rib[-1]+d*reach/6)
            for s in (-1, 1):
                edge = [q+(side*s-UP*.5)*w*reach for q, w in zip(rib, (.03, .13, .19, .19, .15, .09, .01))]
                for j in range(6):
                    g.face([rib[j], edge[j], edge[j+1], rib[j+1]][::-s], 'leaf_simple_light', None, True)
    return g.mesh(name)


def simple_shrub(name, flowers):
    C, R = np.array([(0, 0, .36), (.3, .1, .27), (-.2, .28, .3), (-.1, -.3, .26)]), np.array([(.44, .44, .44), (.34, .34, .32), (.36, .36, .34), (.35, .35, .32)])
    g = Geo()
    for i in range(18 if flowers else 0):
        z = .15+.8*(i+.5)/18
        d = np.array([math.cos(i*2.4)*math.sqrt(1-z*z), math.sin(i*2.4)*math.sqrt(1-z*z), z])
        p = C[0].copy()
        while (((p-C)/R)**2).sum(1).min() < 1.3:
            p += d*.01
        a, b = (q[0] for q in cross_frame(d[None]))
        g.face([p+(a*math.cos(t)+b*math.sin(t))*.055 for t in np.arange(6)*math.pi/3], 'flower_white')
    return masses(name, g, C, R, 'leaf_simple', 4)


def simple_cone(H=1.55, R0=.5):
    g = Geo()
    g.cyl(0, 0, -.05, .14, .04, 'bark_simple', 6)
    g.cyl(0, 0, .12, .28, R0*.7, 'leaf_simple_dark', 24, R0, cap=False, bottom=True)
    g.cyl(0, 0, .28, H, R0, 'leaf_simple_dark', 24, .03)
    return g.mesh('Simple cone bush')


# ------------------------------------------------------------------ grass
def grass_clump(seed, blades=26, h=.075, spread=.085):
    r = np.random.default_rng(seed)
    V, F, S, T = [], [], [], []
    for i in range(blades):
        a, d = r.uniform(0, 6.28), spread*math.sqrt(r.uniform(0, 1))
        p = np.array([math.cos(a)*d, math.sin(a)*d, 0])
        b, le = r.uniform(0, 6.28), h*r.uniform(.55, 1.25)
        o = np.array([math.cos(b), math.sin(b), 0])
        w = np.array([-math.sin(b), math.cos(b), 0])*r.uniform(.0018, .0032)
        k = r.uniform(.15, .75)
        q1, q2 = p+UP*le*.55+o*le*k*.25, p+UP*le*(1-.25*k)+o*le*k*.8
        n = len(V)
        V += [p-w, p+w, q1+w*.85, q1-w*.85, q2]
        S += [.35, .35, .8, .8, 1]
        T += [r.uniform(0, 1)]*5
        F += [(n, n+1, n+2, n+3), (n+3, n+2, n+4)]
    me = bpy.data.meshes.new(f'Grass clump {seed}')
    me.from_pydata([tuple(v) for v in V], [], F)
    me.materials.append(mats.get('grass'))
    for key, a in (('shade', S), ('tone', T)):
        me.attributes.new(key, 'FLOAT', 'POINT').data.foreach_set('value', np.array(a, np.float32))
    me.shade_smooth()
    return me


def scatter(objs, per_m2, seed=3, window=None, keep=None):
    """Random points on the lawn faces of some objects, in the reference frame."""
    r, out = np.random.default_rng(seed), []
    for o in objs:
        me = o.data
        me.calc_loop_triangles()
        idx = {i for i, m in enumerate(me.materials) if m and m.name == 'KMITL lawn'}
        T = np.array([t.vertices for t in me.loop_triangles if me.polygons[t.polygon_index].material_index in idx])
        if not len(T):
            continue
        V = np.array([v.co for v in me.vertices])
        a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        A = np.linalg.norm(np.cross(b-a, c-a), axis=1)/2
        n = r.poisson(A*per_m2)
        i = np.repeat(np.arange(len(T)), n)
        u, v = r.uniform(0, 1, len(i)), r.uniform(0, 1, len(i))
        f = u+v > 1
        u[f], v[f] = 1-u[f], 1-v[f]
        P = a[i]+(b[i]-a[i])*u[:, None]+(c[i]-a[i])*v[:, None]
        if window:
            x0, y0, x1, y1 = window
            P = P[(P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)]
        out.append(P)
    P = np.concatenate(out)
    return P if keep is None else P[keep(P)]


def group_nodes(name):
    t = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    t.is_modifier = True
    k = {'n': 0}

    def new(kind, ins=None, **props):
        nd = t.nodes.new(kind)
        nd.location = (200*(k['n'] % 9)-900, 200-190*(k['n']//9))
        k['n'] += 1
        for a, b in props.items():
            setattr(nd, a, b)
        for a, b in (ins or {}).items():
            s = nd.inputs[a]
            if isinstance(b, bpy.types.NodeSocket):
                t.links.new(b, s)
            else:
                s.default_value = b
        return nd
    return t, new


def camera_grass(points, clumps, near=16.0, far=46.0):
    """Points of the lawn become grass only near the active camera, so that aerial views stay fast."""
    c = bpy.data.collections.new('Grass clumps')
    for i, me in enumerate(clumps):
        c.objects.link(bpy.data.objects.new(f'Grass clump {i+1}', me))
    me = bpy.data.meshes.new('Grass points')
    me.vertices.add(len(points))
    me.vertices.foreach_set('co', points.astype(np.float32).ravel())
    me.update()
    o = bpy.data.objects.new('Grass near the camera', me)
    o.location = SHIFT
    col(W+'Grass').objects.link(o)
    t, new = group_nodes('KMITL grass near camera')
    a, z = new('NodeGroupInput'), new('NodeGroupOutput')
    n, f = (t.interface.new_socket(k, in_out='INPUT', socket_type='NodeSocketFloat') for k in ('Full to (m)', 'Nothing from (m)'))
    n.default_value, f.default_value = near, far
    cam = new('GeometryNodeInputActiveCamera')
    info = new('GeometryNodeObjectInfo', {'Object': cam.outputs[0]}, transform_space='RELATIVE')
    d = new('ShaderNodeVectorMath', {0: new('GeometryNodeInputPosition').outputs[0], 1: info.outputs['Location']}, operation='SUBTRACT')
    dist = new('ShaderNodeVectorMath', {0: d.outputs[0]}, operation='LENGTH')
    k = new('ShaderNodeMapRange', {0: dist.outputs['Value'], 1: a.outputs[1], 2: a.outputs[2], 3: 1.0, 4: 0.0}, interpolation_type='SMOOTHSTEP')
    r = new('FunctionNodeRandomValue', {'Seed': 1}, data_type='FLOAT')
    # in front of the camera: the view direction is -z of the camera
    inv = new('FunctionNodeRotateVector', {'Vector': d.outputs[0], 'Rotation': new('FunctionNodeInvertRotation', {0: info.outputs['Rotation']}).outputs[0]})
    s = new('ShaderNodeSeparateXYZ', {0: inv.outputs[0]})
    front = new('FunctionNodeCompare', {0: s.outputs[2], 1: 1.0}, data_type='FLOAT', operation='LESS_THAN')
    less = new('FunctionNodeCompare', {0: r.outputs[1], 1: k.outputs[0]}, data_type='FLOAT', operation='LESS_THAN')
    ok = new('FunctionNodeBooleanMath', {0: front.outputs[0], 1: less.outputs[0]}, operation='AND')
    pts = new('GeometryNodeMeshToPoints', {'Mesh': a.outputs[0], 'Selection': ok.outputs[0], 'Radius': .01})
    ci = new('GeometryNodeCollectionInfo', {0: c, 1: True, 2: True})
    rot = new('FunctionNodeRandomValue', {0: (-.12, -.12, 0), 1: (.12, .12, 6.28), 'Seed': 2}, data_type='FLOAT_VECTOR')
    sc = new('FunctionNodeRandomValue', {2: .75, 3: 1.3, 'Seed': 4}, data_type='FLOAT')
    inst = new('GeometryNodeInstanceOnPoints', {'Points': pts.outputs[0], 'Instance': ci.outputs[0], 'Pick Instance': True, 'Rotation': rot.outputs[0], 'Scale': sc.outputs[1]})
    t.links.new(inst.outputs[0], z.inputs[0])
    o.modifiers.new('Grass', 'NODES').node_group = t
    return o


def instances(name, where, points, turn, size, kind, protos):
    """Many linked copies of a few meshes, carried by one object with a node group. protos: meshes or (mesh, object colour)."""
    c = bpy.data.collections.new(name+' meshes')
    colors = [me[1] if isinstance(me, tuple) else None for me in protos]
    for i, me in enumerate(protos):
        c.objects.link(bpy.data.objects.new(f'{name} {i+1:02d}', me[0] if isinstance(me, tuple) else me))
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(points))
    me.vertices.foreach_set('co', np.asarray(points, np.float32).ravel())
    for key, a, ty in (('turn', turn, 'FLOAT'), ('size', size, 'FLOAT'), ('kind', kind, 'INT')):
        me.attributes.new(key, ty, 'POINT').data.foreach_set('value', np.asarray(a, np.int32 if ty == 'INT' else np.float32))
    if all(colors):                                          # instances do not hand over the colour of an object, the shader reads this
        me.attributes.new('color', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.array([colors[k] for k in kind], np.float32).ravel())
    me.update()
    o = bpy.data.objects.new(name, me)
    o.location = SHIFT
    col(where).objects.link(o)
    t, new = group_nodes('KMITL '+name)
    a, z = new('NodeGroupInput'), new('NodeGroupOutput')
    A = lambda key, ty='FLOAT': new('GeometryNodeInputNamedAttribute', {'Name': key}, data_type=ty).outputs[0]
    ci = new('GeometryNodeCollectionInfo', {0: c, 1: True, 2: True})
    rot = new('ShaderNodeCombineXYZ', {2: A('turn')})
    inst = new('GeometryNodeInstanceOnPoints', {'Points': new('GeometryNodeMeshToPoints', {'Mesh': a.outputs[0]}).outputs[0], 'Instance': ci.outputs[0], 'Pick Instance': True,
                                                'Instance Index': A('kind', 'INT'), 'Rotation': rot.outputs[0], 'Scale': A('size')})
    t.links.new(inst.outputs[0], z.inputs[0])
    o.modifiers.new(name, 'NODES').node_group = t
    return o


# ------------------------------------------------------------------ the site
def build(site, plan, lawns):
    r = np.random.default_rng(2)
    P = {'tier': [tier(1), tier(2, 8.8)], 'broad': [broad(11), broad(12, 9.8, trunk=3.0), broad(13, 8.2, size=.15)], 'umbrella': [umbrella(21)], 'round': [round_(31), round_(32)],
         'young': [young(41)], 'red': [broad(51, 10.0, barkm='bark_red', trunk=3.6, size=.13, open_=.8)], 'palm': [palm(61), palm(62, 5.4), palm(63, 6.9)], 'clump': [clump(71)]}
    tufts = [(math.cos(j*2.4)*(.12+.05*j), math.sin(j*2.4)*(.12+.05*j)) for j in range(7)]
    simple = {'tier': [simple_tier()], 'broad': [simple_tree(f'Simple shade tree {i}', f'Shade tree {i}', 11) for i in (11, 12, 13)], 'umbrella': [simple_tree('Simple umbrella tree', 'Umbrella tree 21', 26, 'leaf_simple_light', 1.75, flat=.55)],
              'round': [simple_tree(f'Simple street tree {i}', f'Street tree {i}', 7, 'leaf_simple_light') for i in (31, 32)], 'young': [simple_tree('Simple young tree', 'Young tree 41', 6, 'leaf_simple_light', 2.3, .3, 4, .04)],
              'palm': [simple_palm('Simple palm', [((0, 0, -.2), (0, 0, 6.6), 2.3, .13)], 11)], 'clump': [simple_palm('Simple clump palm', [((x, y, -.1), (x*2.2, y*2.2, 1+.24*j), 1.5, .035) for j, (x, y) in enumerate(tufts)], 5)]}
    simple['red'] = simple['broad']
    names = {'tier': 'Tiered tree', 'broad': 'Shade tree', 'umbrella': 'Umbrella tree', 'round': 'Street tree', 'young': 'Young tree', 'red': 'Red bark tree', 'palm': 'Manila palm', 'clump': 'Clump palm'}
    n = {}
    for q in site['trees']:
        k = q['kind']
        for x, y, s in q['at']:
            if s <= 0:
                continue
            i = n[k] = n.get(k, 0)+1
            z = plan.z(x, y) if not (28 < x < 45 and -5.3 < y < .4) else 2.76
            turn = 0.0 if k == 'umbrella' else r.uniform(0, 6.28)
            turn = q.get('turn', turn)
            me = P[k][i % len(P[k])]
            place(f'{names[k]} {i:02d}', me, W+('Palms' if k in ('palm', 'clump') else 'Trees'), x, y, z, turn, (s*r.uniform(.95, 1.05), s*r.uniform(.95, 1.05), s*r.uniform(.94, 1.06)))
            if k == 'young' and q.get('props', True):
                props(W+'Trees', x, y, z, i)
            place(f'Simple {names[k].lower()} {i:02d}', simple[k][i % len(simple[k])], 'Plants for the toon look', x, y, z, turn, s)
    for i, h in enumerate(site['hedges']):
        line = [tuple(q) for q in h['line']]
        o = place(f'Hedge {i+1}', hedge(f'Hedge {i+1}', r, line, h['width'], h['height']), W+'Hedges and shrubs', 0, 0, h['z'])
        g = Geo()
        g.strip(line, h['width'], 0, 'leaf_simple', h['height'])
        place(f'Simple hedge {i+1}', g.mesh('Simple hedge'), 'Plants for the toon look', 0, 0, h['z'])
    S = [shrub(1), shrub(2), shrub(3, False)]
    plain = [simple_shrub('Simple flower shrub', True), simple_shrub('Simple shrub', False)]
    for i, (x, y, s) in enumerate(site['shrubs']):
        place(f'Shrub {i+1:02d}', S[i % 2 if x < -40 else 2], W+'Hedges and shrubs', x, y, plan.z(x, y), r.uniform(0, 6.28), s*r.uniform(.9, 1.1))
        place(f'Simple shrub {i+1:02d}', plain[x >= -40], 'Plants for the toon look', x, y, plan.z(x, y), i*2.4, s)
    c, plain = cone_bush(5), simple_cone()
    for i, (x, y, h) in enumerate(site['cones_topiary']):
        place(f'Cone bush {i+1}', c, W+'Hedges and shrubs', x, y, 2.0, r.uniform(0, 6.28), (h/1.55*.95, h/1.55*.95, h/1.55))
        place(f'Simple cone bush {i+1}', plain, 'Plants for the toon look', x, y, 2.0, 0, (h/1.55*.95, h/1.55*.95, h/1.55))
    pts = scatter(lawns, 70, window=(-75, -46, 118, 60))
    camera_grass(pts, [grass_clump(i) for i in range(5)])
    b = [banana(1), banana(2)]
    for i in range(26):
        x = -66+i*5.3+r.uniform(-1.6, 1.6)
        place(f'Banana {i+1:02d}', b[i % 2], W+'Behind the north fence', x, 59.6+r.uniform(-.6, 2.4), 0.0, r.uniform(0, 6.28), r.uniform(.85, 1.25))
    return {**P, 'simple': simple}
