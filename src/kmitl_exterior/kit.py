"""Small mesh kit for the KMITL School of IT model. Everything is in metres, in the frame of the reference pack
(x along the building to the east, y across it to the north, z = 0 on the road).

A Geo collects faces of many materials and becomes one object. Faces that carry no UV of their own get one in metres
when the object is built: walls u along the wall and v = height, floors u = x and v = y. The shaders rely on that.
"""
import bmesh
import bpy
import math
import numpy as np
from mathutils import Matrix, Vector

SHIFT = (9.3, 14.7, 0.0)            # reference frame to model frame, keeps cameras and props of older projects valid
COL = {}


def col(path, parent=None):
    """Collection by path, for example 'Building/Windows'. Missing ones are created."""
    if path not in COL:
        head, _, name = path.rpartition('/')
        COL[path] = bpy.data.collections.new(name)
        (col(head) if head else parent or bpy.context.scene.collection).children.link(COL[path])
    return COL[path]


def bounds(poly):
    xs, ys = [q[0] for q in poly], [q[1] for q in poly]
    return min(xs), min(ys), max(xs), max(ys)


def area(poly):
    return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(poly, poly[1:]+poly[:1]))/2


def ccw(poly):
    poly = [tuple(p[:2]) for p in poly]
    return poly if area(poly) > 0 else poly[::-1]


def offset(path, d):
    """Plan line shifted by d to its left, with mitred corners."""
    out, n = [], len(path)
    for i in range(n):
        dirs = []
        for a, b in ((i-1, i), (i, i+1)):
            if a >= 0 and b < n:
                dx, dy = path[b][0]-path[a][0], path[b][1]-path[a][1]
                k = math.hypot(dx, dy) or 1
                dirs.append((dx/k, dy/k))
        nx, ny = -sum(q[1] for q in dirs), sum(q[0] for q in dirs)
        k = math.hypot(nx, ny) or 1
        nx, ny = nx/k, ny/k
        c = max(nx*-dirs[0][1]+ny*dirs[0][0], .3)
        out.append((path[i][0]+nx*d/c, path[i][1]+ny*d/c))
    return out


def inset(poly, d):
    """Closed counter-clockwise polygon shrunk by d (grown when d is negative)."""
    n, out = len(poly), []
    for i in range(n):
        a, b, c = poly[i-1], poly[i], poly[(i+1) % n]
        k1, k2 = math.hypot(b[0]-a[0], b[1]-a[1]) or 1, math.hypot(c[0]-b[0], c[1]-b[1]) or 1
        n1, n2 = (-(b[1]-a[1])/k1, (b[0]-a[0])/k1), (-(c[1]-b[1])/k2, (c[0]-b[0])/k2)
        q = max(1+n1[0]*n2[0]+n1[1]*n2[1], .25)
        out.append((b[0]+(n1[0]+n2[0])*d/q, b[1]+(n1[1]+n2[1])*d/q))
    return out


def along(path, step, start=0.0, closed=False):
    """(x, y, angle, distance) every `step` metres along a plan line."""
    out, need, done = [], start, 0.0
    pts = list(path)+([path[0]] if closed else [])
    for a, b in zip(pts, pts[1:]):
        length = math.hypot(b[0]-a[0], b[1]-a[1])
        ang = math.atan2(b[1]-a[1], b[0]-a[0])
        while need <= length+1e-9:
            t = need/length if length else 0
            out.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, ang, done+need))
            need += step
        need -= length
        done += length
    return out


def smooth_line(path, n=8, closed=False):
    """Catmull-Rom curve through plan points."""
    p, out = [Vector(q) for q in path], []
    m = len(p)
    for i in range(m if closed else m-1):
        a, b, c, d = (p[(i+k) % m] for k in (-1, 0, 1, 2)) if closed else (p[max(i-1, 0)], p[i], p[i+1], p[min(i+2, m-1)])
        for k in range(n):
            t = k/n
            out.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return out if closed else out+[tuple(p[-1])]


def arc(cx, cy, r, a0, a1, n=12):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


class Geo:
    def __init__(self):
        self.v, self.f, self.uv, self.m, self.smooth, self.mats, self.room = [], [], [], [], [], [], {}
        self.rnd, self.tag = None, {}                       # while rnd is a number, new faces carry it as attribute `rnd`

    def slot(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def face(self, pts, mat, uv=None, smooth=False, room=None):
        n = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f.append(tuple(range(n, n+len(pts))))
        self.uv.append(uv)
        self.m.append(self.slot(mat))
        self.smooth.append(smooth)
        if room is not None:
            self.room[len(self.f)-1] = room
        if self.rnd is not None:
            self.tag[len(self.f)-1] = self.rnd

    def box(self, x0, y0, z0, x1, y1, z1, mat, skip='', top=None):
        """skip: any of x X y Y z Z, small letter is the low side."""
        x0, x1, y0, y1, z0, z1 = *sorted((x0, x1)), *sorted((y0, y1)), *sorted((z0, z1))
        for s, q in (('x', [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)]),
                     ('X', [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]),
                     ('y', [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
                     ('Y', [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)]),
                     ('z', [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]),
                     ('Z', [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])):
            if s not in skip:
                self.face(q, top if s == 'Z' and top else mat)

    def prism(self, poly, z0, z1, mat, top=None, cap=True, bottom=True, sides=True, smooth=False, u0=None):
        """Upright solid. z1 can be a function of (x, y), top another material for the upper face."""
        p = ccw(poly)
        h = z1 if callable(z1) else lambda x, y: z1
        if cap:
            self.face([(x, y, h(x, y)) for x, y in p], top or mat)
        if bottom:
            self.face([(x, y, z0) for x, y in p[::-1]], mat)
        if sides:
            u = u0 or 0
            for a, b in zip(p, p[1:]+p[:1]):
                k = math.hypot(b[0]-a[0], b[1]-a[1])
                if k < 1e-6:
                    continue
                za, zb = h(*a), h(*b)
                uv = [(u, z0), (u+k, z0), (u+k, zb), (u, za)] if smooth or u0 is not None else None
                self.face([(*a, z0), (*b, z0), (*b, zb), (*a, za)], mat, uv, smooth)
                u += k

    def cyl(self, x, y, z0, z1, r, mat, n=24, r1=None, cap=True, bottom=False, top=None):
        r1 = r if r1 is None else r1
        a = [2*math.pi*i/n for i in range(n+1)]
        for i in range(n):
            c0, s0, c1, s1 = math.cos(a[i]), math.sin(a[i]), math.cos(a[i+1]), math.sin(a[i+1])
            self.face([(x+r*c0, y+r*s0, z0), (x+r*c1, y+r*s1, z0), (x+r1*c1, y+r1*s1, z1), (x+r1*c0, y+r1*s0, z1)], mat,
                      [(a[i]*r, z0), (a[i+1]*r, z0), (a[i+1]*r, z1), (a[i]*r, z1)], True)
        if cap and r1 > 0:
            self.face([(x+r1*math.cos(t), y+r1*math.sin(t), z1) for t in a[:-1]], top or mat)
        if bottom:
            self.face([(x+r*math.cos(t), y+r*math.sin(t), z0) for t in a[:-1]][::-1], mat)

    def tube(self, pts, r, mat, n=8, caps=True, closed=False, r1=None):
        """Round bar through 3D points. r1 is the radius at the far end."""
        p = [Vector(q) for q in pts]
        m, rings, d0 = len(p), [], None
        side = None
        for i in range(m):
            a = p[(i-1) % m] if closed or i else p[i]
            b = p[(i+1) % m] if closed or i < m-1 else p[i]
            d = (b-a).normalized()
            if side is None:
                side = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized()
            else:
                side = (side-d*side.dot(d)).normalized()
            up = d.cross(side)
            rr = r if r1 is None else r+(r1-r)*i/(m-1)
            rings.append([p[i]+(side*math.cos(2*math.pi*k/n)+up*math.sin(2*math.pi*k/n))*rr for k in range(n)])
        u = 0.0
        for i in range(m if closed else m-1):
            A, B = rings[i], rings[(i+1) % m]
            k = (p[(i+1) % m]-p[i]).length
            for j in range(n):
                t, w = 2*math.pi*r*j/n, 2*math.pi*r*(j+1)/n
                q = (j+1) % n
                self.face([A[j], B[j], B[q], A[q]], mat, [(t, u), (t, u+k), (w, u+k), (w, u)], True)
            u += k
        if caps and not closed:
            self.face(rings[0], mat)
            self.face(rings[-1][::-1], mat)

    def strip(self, path, width, z, mat, z1=None, side=0, closed=False, u0=0.0):
        """Flat band along a plan line. side 0 centres it, 1 puts it to the left, -1 to the right. z1 gives it a thickness."""
        a, b = {0: (width/2, -width/2), 1: (width, 0), -1: (0, -width)}[side]
        pts = list(path)+([path[0]] if closed else [])
        L, R = offset(pts, a), offset(pts, b)
        if closed:
            q = ccw(path)
            s = 1 if area([tuple(k[:2]) for k in path]) > 0 else -1
            L, R = inset(q, a*s), inset(q, b*s)
            if s < 0:
                L, R = L[::-1], R[::-1]
            L, R = L+[L[0]], R+[R[0]]
        h = z if callable(z) else lambda x, y: z
        u, top = u0, (lambda x, y: h(x, y)+z1) if z1 else h
        for i in range(len(pts)-1):
            k = math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1])
            self.face([(*R[i], top(*R[i])), (*R[i+1], top(*R[i+1])), (*L[i+1], top(*L[i+1])), (*L[i], top(*L[i]))], mat,
                      [(u, 0), (u+k, 0), (u+k, width), (u, width)])
            if z1:
                self.face([(*R[i], h(*R[i])), (*R[i+1], h(*R[i+1])), (*R[i+1], top(*R[i+1])), (*R[i], top(*R[i]))], mat, [(u, -z1), (u+k, -z1), (u+k, 0), (u, 0)])
                self.face([(*L[i+1], h(*L[i+1])), (*L[i], h(*L[i])), (*L[i], top(*L[i])), (*L[i+1], top(*L[i+1]))], mat, [(u+k, width+z1), (u, width+z1), (u, width), (u+k, width)])
            u += k
        if z1 and not closed:
            for i, (p, q) in ((0, (L, R)), (-1, (R, L))):
                self.face([(*p[i], h(*p[i])), (*q[i], h(*q[i])), (*q[i], top(*q[i])), (*p[i], top(*p[i]))], mat)

    def add(self, other, matrix=None):
        """Copy another Geo into this one, moved by a matrix."""
        n, k = len(self.v), len(self.f)
        self.v += [tuple(matrix @ Vector(p)) for p in other.v] if matrix else other.v
        self.f += [tuple(i+n for i in q) for q in other.f]
        self.uv += other.uv
        self.smooth += other.smooth
        slots = [self.slot(m) for m in other.mats]
        self.m += [slots[i] for i in other.m]
        self.room.update({i+k: r for i, r in other.room.items()})
        self.tag.update({i+k: r for i, r in other.tag.items()})

    def mesh(self, name, weld=2e-4):
        import mats
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(mats.get(m))
        me.polygons.foreach_set('material_index', self.m)
        me.polygons.foreach_set('use_smooth', self.smooth)
        v = np.array(self.v, float)
        uv = np.zeros((len(me.loops), 2), np.float32)
        room = np.zeros((len(me.loops), 2), np.float32) if self.room else None
        k = 0
        for i, f in enumerate(self.f):
            n = len(f)
            if self.uv[i] is not None:
                uv[k:k+n] = self.uv[i]
            else:
                p = v[list(f)]
                q = np.roll(p, -1, 0)
                nx, ny, nz = np.cross(p, q).sum(0)
                h = math.hypot(nx, ny)
                if abs(nz) >= h:
                    uv[k:k+n] = p[:, :2]
                else:                                       # tangent = up x normal, the same as in the shaders
                    uv[k:k+n, 0], uv[k:k+n, 1] = (p[:, 0]*-ny+p[:, 1]*nx)/h, p[:, 2]
            if i in self.room:
                room[k:k+n] = self.room[i]
            k += n
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
        if room is not None:
            me.uv_layers.new(name='Room').data.foreach_set('uv', room.ravel())
            me.uv_layers.active = me.uv_layers['UVMap']
        if self.tag:
            me.attributes.new('rnd', 'FLOAT', 'FACE').data.foreach_set('value', [self.tag.get(i, 0.0) for i in range(len(self.f))])
        if weld:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
            bm.to_mesh(me)
            bm.free()
        me.update()
        return me

    def build(self, name, where, loc=SHIFT, weld=2e-4):
        if not self.f:
            return None
        o = bpy.data.objects.new(name, self.mesh(name, weld))
        o.location = loc
        col(where).objects.link(o)
        return o


def place(name, data, where, x, y, z=0.0, rot=0.0, scale=1.0, tilt=(0, 0)):
    """Object that shares the mesh `data`, given in the reference frame."""
    o = bpy.data.objects.new(name, data)
    o.location = (x+SHIFT[0], y+SHIFT[1], z+SHIFT[2])
    o.rotation_euler = (tilt[0], tilt[1], rot)
    o.scale = (scale,)*3 if isinstance(scale, (int, float)) else scale
    col(where).objects.link(o)
    return o


def matrix(x=0, y=0, z=0, rot=0, scale=1):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((*((scale,)*3 if isinstance(scale, (int, float)) else scale), 1))
