"""Materials of the KMITL School of IT model. Every material works in EEVEE Next and in Cycles.

Shaders read a few custom properties of the active World (lights_on, room_light, haze_color, haze_density), so the
windows, lamps and the distance haze follow the sky that is switched on. Without them everything stays neutral.
"""
import bpy
import math
import os

TEX = None                                  # folder with the CC0 texture files, set by build.py
CACHE, DEFS, SETTINGS = {}, {}, {}


def lin(h):
    if not isinstance(h, str):
        return tuple(h)[:3]
    rgb = (int(h[i:i+2], 16)/255 for i in (1, 3, 5))
    return tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in rgb)


class Graph:
    """Short way to write node trees. Sockets go in and out of plain function calls."""

    def __init__(self, tree):
        self.t, self.n = tree, 0

    def new(self, kind, ins=None, out=0, **props):
        nd = self.t.nodes.new(kind)
        nd.location = (-220*(6-self.n//9), 300-150*(self.n % 9))
        nd.hide = True
        self.n += 1
        for k, v in props.items():
            setattr(nd, k, v)
        for k, v in (ins or {}).items():
            self.put(nd.inputs[k], v)
        return nd if out is None else nd.outputs[out]

    def put(self, socket, v):
        if v is None:
            return
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, socket)
        elif socket.type == 'RGBA':
            c = lin(v)
            socket.default_value = (*c, 1)
        elif socket.type == 'VECTOR' and isinstance(v, (int, float)):
            socket.default_value = (v, v, v)
        else:
            socket.default_value = v

    def m(self, op, a, b=None, c=None, clamp=False):
        nd = self.new('ShaderNodeMath', out=None, operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.put(nd.inputs[i], v)
        return nd.outputs[0]

    def add(self, a, b): return self.m('ADD', a, b)
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def mul(self, a, b): return self.m('MULTIPLY', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def fract(self, a): return self.m('FRACT', a)
    def floor(self, a): return self.m('FLOOR', a)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)

    def v(self, op, a, b=None, scale=None):
        nd = self.new('ShaderNodeVectorMath', out=None, operation=op)
        self.put(nd.inputs[0], a)
        if b is not None:
            self.put(nd.inputs[1], b)
        if scale is not None:
            self.put(nd.inputs['Scale'], scale)
        return nd.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector']

    def xyz(self, vec):
        return self.new('ShaderNodeSeparateXYZ', {0: vec}, None).outputs

    def vec(self, x=0, y=0, z=0):
        return self.new('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z})

    def mix(self, f, a, b, mode='MIX'):
        nd = self.new('ShaderNodeMix', out=None, data_type='RGBA', blend_type=mode)
        self.put(nd.inputs[0], f)
        self.put(nd.inputs[6], a)
        self.put(nd.inputs[7], b)
        return nd.outputs[2]

    def lerp(self, f, a, b):
        nd = self.new('ShaderNodeMix', out=None, data_type='FLOAT')
        for i, v in ((0, f), (2, a), (3, b)):
            self.put(nd.inputs[i], v)
        return nd.outputs[0]

    def step(self, x, a, b, lo=0.0, hi=1.0):
        """Smooth step from lo at a to hi at b."""
        nd = self.new('ShaderNodeMapRange', out=None, interpolation_type='SMOOTHSTEP')
        for i, v in enumerate((x, a, b, lo, hi)):
            self.put(nd.inputs[i], v)
        return nd.outputs[0]

    def noise(self, vec, scale, detail=3, rough=.55, dist=0, color=False):
        return self.new('ShaderNodeTexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}, 1 if color else 0)

    def rand(self, vec, color=False):
        return self.new('ShaderNodeTexWhiteNoise', {'Vector': vec}, 1 if color else 0, noise_dimensions='3D')

    def uv(self, name='UVMap'):
        return self.new('ShaderNodeUVMap', uv_map=name)

    def obj(self):
        return self.new('ShaderNodeTexCoord', out=3)

    def world_pos(self):
        return self.new('ShaderNodeNewGeometry', out=0)

    def dist(self):
        return self.new('ShaderNodeCameraData', out=2)

    def prop(self, name, out=2):
        """Custom property of the active world (2 = number, 0 = colour)."""
        return self.new('ShaderNodeAttribute', out=out, attribute_type='VIEW_LAYER', attribute_name=name)

    def attr(self, name, out=2):
        return self.new('ShaderNodeAttribute', out=out, attribute_type='GEOMETRY', attribute_name=name)

    def scale(self, vec, s):
        return self.new('ShaderNodeMapping', {'Vector': vec, 'Scale': s if not isinstance(s, (int, float)) else (s, s, s)})

    def spin(self, vec, deg, s=1.0):
        return self.new('ShaderNodeMapping', {'Vector': vec, 'Rotation': (0, 0, math.radians(deg)), 'Scale': (s, s, s)})

    def bump(self, h, strength=.5, distance=.01, normal=None):
        return self.new('ShaderNodeBump', {'Height': h, 'Strength': strength, 'Distance': distance, 'Normal': normal})

    def image(self, asset, kind, vec, blend=None):
        nd = self.new('ShaderNodeTexImage', {0: vec}, None, image=picture(f'{asset}_{kind}.jpg', kind != 'diff'))
        return nd.outputs[0]

    def bsdf(self, **k):
        names = {'base': 'Base Color', 'rough': 'Roughness', 'metal': 'Metallic', 'ior': 'IOR', 'normal': 'Normal', 'spec': 'Specular IOR Level',
                 'tint': 'Specular Tint', 'emit': 'Emission Color', 'power': 'Emission Strength', 'coat': 'Coat Weight', 'coat_rough': 'Coat Roughness',
                 'trans': 'Transmission Weight', 'alpha': 'Alpha', 'sheen': 'Sheen Weight', 'sss': 'Subsurface Weight'}
        return self.new('ShaderNodeBsdfPrincipled', {names[a]: b for a, b in k.items()})

    def out(self, shader, haze=True):
        o = self.t.nodes.new('ShaderNodeOutputMaterial')
        o.location = (500, 0)
        if haze:
            g = self.t.nodes.new('ShaderNodeGroup')
            g.node_tree, g.location, g.name = haze_group(), (250, 0), 'Haze'
            self.t.links.new(shader, g.inputs[0])
            shader = g.outputs[0]
        self.t.links.new(shader, o.inputs[0])


def picture(name, data):
    im = bpy.data.images.get(name)
    if not im:
        im = bpy.data.images.load(os.path.join(TEX, name))
        im.name = name
        if data:
            im.colorspace_settings.name = 'Non-Color'
    return im


def group(name, ins, outs):
    t = bpy.data.node_groups.get(name)
    if t:
        return t, None, None, None
    t = bpy.data.node_groups.new(name, 'ShaderNodeTree')
    for direction, items in (('INPUT', ins), ('OUTPUT', outs)):
        for nm, kind, *val in items:
            s = t.interface.new_socket(nm, in_out=direction, socket_type='NodeSocket'+kind)
            if val:
                s.default_value = (*lin(val[0]), 1) if kind == 'Color' else val[0]
    i, o = t.nodes.new('NodeGroupInput'), t.nodes.new('NodeGroupOutput')
    i.location, o.location = (-1700, 0), (500, 0)
    return t, Graph(t), i.outputs, o.inputs


def haze_group():
    """Air between the camera and the surface. Colour and density are properties of the World."""
    t, g, i, o = group('KMITL Haze', [('Shader', 'Shader')], [('Shader', 'Shader')])
    if g:
        d = g.mul(g.dist(), g.prop('haze_density'))
        f = g.sub(1, g.m('EXPONENT', g.mul(d, -1)))
        e = g.new('ShaderNodeEmission', {'Color': g.prop('haze_color', 0), 'Strength': 1.0})
        t.links.new(g.new('ShaderNodeMixShader', {0: f, 1: i[0], 2: e}), o[0])
    return t


def room_group():
    """Rooms behind a window, drawn by the shader alone (interior mapping): white walls, tiled ceiling with lamp panels, board,
    desks with screens. UV map 'Room': u in metres along the wall, v = height over the floor of the room + 100 x number of
    the storey. The second output is the light on blinds that hang in front of the room."""
    t, g, i, o = group('KMITL Room', [('Width', 'Float', 8.0), ('Depth', 'Float', 10.8), ('Ceiling', 'Float', 2.85), ('Lit rooms', 'Float', 1.0), ('Lamp strength', 'Float', 3.0)],
                       [('Color', 'Color'), ('Blind light', 'Color')])
    if not g:
        return t
    W, D, H = i['Width'], i['Depth'], i['Ceiling']
    low, size = (lambda *v: g.m('MINIMUM', v[0], low(*v[1:])) if len(v) > 1 else v[0]), lambda a: g.m('ABSOLUTE', a)
    near = lambda a, period, half, at=.5: g.lt(size(g.sub(g.fract(g.div(a, period)), at)), half/period)      # stripes: inside half metres
    r = g.xyz(g.uv('Room'))
    storey = g.floor(g.div(r[1], 100))
    y = g.sub(r[1], g.mul(storey, 100))
    cell = g.floor(g.div(r[0], W))
    x = g.sub(r[0], g.mul(cell, W))
    geo = g.new('ShaderNodeNewGeometry', out=None).outputs
    N, I = geo['Normal'], geo['Incoming']
    T = g.v('NORMALIZE', g.v('CROSS_PRODUCT', (0, 0, 1), N))
    dx, dy = (g.mul(g.v('DOT_PRODUCT', I, a), -1) for a in (T, (0, 0, 1)))
    dz = g.m('MAXIMUM', g.v('DOT_PRODUCT', I, N), .02)

    def wall(p, d, size):
        safe = g.add(d, g.mul(g.lt(g.m('ABSOLUTE', d), 1e-4), 2e-4))
        return g.div(g.sub(g.mul(g.gt(safe, 0), size), p), safe)
    tx, ty, tz = wall(x, dx, W), wall(y, dy, H), g.div(D, dz)
    far = low(tx, ty, tz)
    hx, hy, hz = g.add(x, g.mul(far, dx)), g.add(y, g.mul(far, dy)), g.mul(far, dz)
    is_y, is_x = (g.lt(size(g.sub(far, q)), 1e-3) for q in (ty, tx))
    back = g.mul(g.sub(1, is_x), g.sub(1, is_y))
    up = g.mul(is_y, g.gt(dy, 0))
    one, two, three = g.xyz(g.rand(g.vec(cell, storey, 3), True))
    four, five, _ = g.xyz(g.rand(g.vec(cell, storey, 11), True))
    # surfaces
    paint = g.mix(g.gt(two, .75), g.mix(one, '#D9D6CC', '#E4E4DF'), '#B9C6CC')
    board = g.mul(g.lt(size(g.sub(hx, g.mul(W, .45))), 1.9), g.lt(size(g.sub(hy, 1.65)), .62))
    door = g.mul(g.lt(size(g.sub(hx, g.mul(W, .87))), .45), g.lt(hy, 2.05))
    rear = g.mix(door, g.mix(board, paint, g.mix(g.gt(three, .45), '#F4F5F2', '#2C4A40')), '#6E4A33')
    rear = g.mix(g.mul(g.gt(four, .72), g.lt(hy, 1.9)), rear, '#8E959A')                 # cabinets instead of a board
    floor = g.mix(g.noise(g.vec(g.add(hx, g.mul(cell, 7)), hz, storey), 1.3, 1), '#6D6A66', '#8E8F8E')
    grid = g.m('MAXIMUM', g.gt(g.fract(g.div(hx, .6)), .96), g.gt(g.fract(g.div(hz, .6)), .96))
    c = g.mix(is_x, rear, paint)
    c = g.mix(is_y, c, g.mix(up, floor, g.mix(grid, '#DCDCD8', '#A9A9A5')))
    lamp = g.mul(up, g.mul(near(hx, 2.4, .30), near(hz, 2.4, .60)))
    # a row of desks with screens, one upright plane across the room
    depth = g.lerp(five, 1.7, 3.4)
    s = g.div(depth, dz)
    px, py = g.add(x, g.mul(s, dx)), g.add(y, g.mul(s, dy))
    screen = g.mul(near(px, 1.5, .27), g.mul(g.lt(py, 1.18), g.gt(py, .82)))
    desk = g.m('MAXIMUM', g.mul(g.lt(py, .75), g.gt(py, .12)), screen)
    desk = g.mul(g.mul(desk, g.lt(s, far)), g.mul(g.gt(px, .5), g.lt(px, g.sub(W, .5))))
    c = g.mix(desk, c, g.mix(screen, g.mix(three, '#A98C68', '#C9C7C0'), '#14171B'))
    # light: brighter under the lamps, darker in the corners; no two rooms are quite the same
    ex, ey, ez = low(hx, g.sub(W, hx)), low(hy, g.sub(H, hy)), g.sub(D, hz)
    corner = g.step(low(g.add(ex, g.mul(is_x, 9)), g.add(ey, g.mul(is_y, 9)), g.add(ez, g.mul(back, 9))), 0, .7, .62, 1)
    shade = g.mul(corner, g.sub(g.sub(1, g.mul(up, .38)), g.mul(desk, .25)))
    lit, on, day = g.lt(two, i['Lit rooms']), g.prop('lights_on'), g.prop('room_light')
    level = g.mul(g.mul(lit, on), g.lerp(four, .48, .78))
    work = g.lt(three, .5)                                                                # rooms with lamps on by day
    amb = g.add(g.mul(day, g.add(g.m('EXPONENT', g.mul(hz, -.28)), g.mul(work, .5))), level)
    tone = g.mix(g.gt(five, .82), g.mix(one, '#FFF3E0', '#E9F3FF'), '#FFDDAE')
    c = g.v('SCALE', g.mix(1, c, tone, 'MULTIPLY'), scale=g.mul(amb, shade))
    k = g.mul(lamp, g.m('MAXIMUM', g.mul(g.mul(work, day), 5.5), g.mul(g.mul(lit, on), i['Lamp strength'])))
    shown = g.mul(g.mul(near(px, 1.5, .24), g.mul(g.lt(py, 1.15), g.gt(py, .87))), g.gt(g.rand(g.vec(g.floor(g.div(px, 1.5)), cell, storey)), .4))
    c = g.v('ADD', c, g.v('SCALE', (.30, .55, 1.0), scale=g.mul(g.mul(desk, shown), g.mul(level, .7))))      # screens that are on
    t.links.new(g.v('ADD', c, g.v('SCALE', tone, scale=k)), o[0])
    t.links.new(g.v('SCALE', tone, scale=g.add(g.mul(day, .75), g.mul(level, .52))), o[1])
    return t


def define(name, **settings):
    """settings: properties of the material itself, for example surface_render_method='BLENDED'."""
    def wrap(fn):
        DEFS[name], SETTINGS[name] = fn, settings
        return fn
    return wrap


def get(name):
    if name not in CACHE:
        m = bpy.data.materials.new('KMITL '+name)
        m.use_nodes = True
        m.node_tree.nodes.clear()
        g = Graph(m.node_tree)
        if name in DEFS:
            color = DEFS[name](g)
        else:
            raise KeyError(f'no material called {name}')
        m.diffuse_color = (*lin(color or '#888888'), 1)
        for k, v in SETTINGS.get(name, {}).items():
            setattr(m, k, v)
        if hasattr(m, 'cycles'):                              # the haze is an emission, Cycles would take every wall for a lamp
            m.cycles.emission_sampling = 'NONE'
        if name in BRAND:
            m['brand'] = BRAND[name]
        CACHE[name] = m
    return CACHE[name]


# ------------------------------------------------------------------ walls
def stains(g, uv, base, amount=1.0, storey=4.015, z0=12.55):
    """Rain marks: light streaks under every floor slab, soft patches, dirt close to the ground."""
    p = g.xyz(uv)
    under = g.fract(g.div(g.sub(p[1], z0), storey))
    band = g.mul(g.step(under, .5, .985), g.gt(p[1], 8.4))
    streak = g.noise(g.scale(uv, (3.1, .22, 1)), 1.0, 4, .7)
    f = g.mul(g.mul(band, g.step(streak, .46, .74)), .42*amount)
    blot = g.noise(g.scale(uv, (.35, .22, 1)), 1.0, 5, .62)
    f = g.add(f, g.mul(g.step(blot, .5, .8), .16*amount))
    f = g.add(f, g.mul(g.step(p[1], 1.3, .15), g.mul(g.step(g.noise(uv, 1.7, 4), .3, .8), .5*amount)))
    return g.mix(g.m('MINIMUM', f, .7), base, g.mix(1, base, '#8E8877', 'MULTIPLY'))


def tile(g, color, size=(.10, .05), grout=.0045, dirt=1.0):
    uv = g.uv()
    b = g.new('ShaderNodeTexBrick', {'Vector': uv, 'Color1': '#FFFFFF', 'Color2': '#EFEDE8', 'Mortar': '#CFCCC3', 'Scale': 1.0, 'Mortar Size': grout, 'Mortar Smooth': .15,
                                     'Bias': -.2, 'Brick Width': size[0], 'Row Height': size[1]}, None, offset=0.0, squash=1.0)
    near = g.step(g.dist(), 34, 9)
    sheet = g.rand(g.v('FLOOR', g.scale(uv, (3.33, 3.33, 1))))
    c = g.mix(g.mul(sheet, .05), color, g.mix(1, color, '#C9C6BD', 'MULTIPLY'))
    c = g.mix(g.lerp(near, .35, 1), g.mix(1, c, '#EFEEEB', 'MULTIPLY'), g.mix(1, c, b.outputs[0], 'MULTIPLY'))
    c = stains(g, uv, c, dirt)
    n = g.bump(g.mul(b.outputs[1], -1), g.mul(near, .3), .004)
    r = g.lerp(b.outputs[1], .38, .85)
    return c, n, r


@define('wall')
def _(g):
    c, n, r = tile(g, '#DEDCD6')
    g.out(g.bsdf(base=c, rough=r, normal=n))
    return '#DEDCD6'


@define('wall_smooth')
def _(g):
    uv = g.uv()
    c = stains(g, uv, g.mix(g.noise(uv, 2.5, 4), '#E3E1DB', '#D3D0C8'), .9)
    g.out(g.bsdf(base=c, rough=.62, normal=g.bump(g.noise(uv, 90, 2), .12, .002)))
    return '#DEDCD6'


@define('joint')
def _(g):
    uv = g.uv()
    g.out(g.bsdf(base=g.mix(g.noise(uv, 3, 3), '#F2F1EC', '#DDDAD2'), rough=.6))
    return '#F2F1EC'


@define('slab_edge')
def _(g):
    uv = g.uv()
    streak = g.step(g.noise(g.scale(uv, (5, .8, 1)), 1, 4, .7), .42, .75)
    c = g.mix(g.mul(streak, .5), '#DAD7CF', '#9C9789')
    g.out(g.bsdf(base=c, rough=.7, normal=g.bump(g.noise(uv, 60, 2), .15, .002)))
    return '#DAD7CF'


@define('soffit')
def _(g):
    uv = g.uv()
    g.out(g.bsdf(base=g.mix(g.noise(uv, .7, 5), '#D9D7CF', '#C2BFB3'), rough=.8))
    return '#D0CDC4'


@define('ceiling_parking')
def _(g):
    uv = g.uv()
    q = g.xyz(uv)
    seam = g.m('MAXIMUM', g.lt(g.fract(g.div(q[0], 1.2)), .02), g.lt(g.fract(g.div(q[1], 2.4)), .01))
    c = g.mix(g.mul(seam, .6), g.mix(g.noise(uv, .6, 4), '#D5D7D4', '#B9BBB6'), '#7C7E7B')
    g.out(g.bsdf(base=c, rough=.85))
    return '#D0D2CE'


@define('plinth')
def _(g):
    uv = g.uv()
    c = g.mix(g.step(g.noise(uv, 1.6, 6, .65), .35, .75), '#B3AFA4', '#7E7A6E')
    g.out(g.bsdf(base=c, rough=.9, normal=g.bump(g.noise(uv, 40, 4), .35, .004)))
    return '#A5A196'


# ------------------------------------------------------------------ glass
def tilted(g, uv, tilt):
    """No pane hangs perfectly straight, so neighbours mirror different parts of the sky. Also returns the number of the
    pane and a number for the wall."""
    pane, row = g.floor(uv[0]), g.floor(g.div(uv[1], 1.38))
    geo = g.new('ShaderNodeNewGeometry', out=None).outputs
    T = g.v('NORMALIZE', g.v('CROSS_PRODUCT', (0, 0, 1), geo['Normal']))
    wide = g.floor(geo_axis(g, geo))
    rnd = g.xyz(g.rand(g.vec(pane, row, wide), True))
    wob = g.xyz(g.noise(g.vec(g.mul(uv[0], .9), g.mul(uv[1], .8), pane), 1.1, 0, color=True))
    a = g.add(g.mul(g.sub(rnd[0], .5), tilt*2), g.mul(g.sub(wob[0], .5), tilt*.9))
    b = g.add(g.mul(g.sub(rnd[1], .5), tilt*2), g.mul(g.sub(wob[1], .5), tilt*.9))
    return g.v('NORMALIZE', g.v('ADD', geo['Normal'], g.v('ADD', g.v('SCALE', T, scale=a), g.vec(0, 0, b)))), pane, wide


def glass(g, tint, dark, ior, line=.012, blinds=.2, blind_colors=('#C9C6BB', '#8E9A9F'), tilt=.007, room=None, lit=1.0, see=(.55, .72, .8), joint='#1B2630'):
    """Mirror-like window glass with the shader rooms behind it. blinds: share of the panes with a blind, half of them down
    to the sill, the others pulled up to different heights."""
    uv = g.xyz(g.uv())
    n, pane, wide = tilted(g, uv, tilt)
    inside = g.new('ShaderNodeGroup', out=None)
    inside.node_tree = room_group()
    for k, v in {**(room or {}), 'Lit rooms': lit}.items():
        g.put(inside.inputs[k], v)
    v = g.xyz(g.uv('Room'))[1]
    storey = g.floor(g.div(v, 100))
    up, kind, _ = g.xyz(g.rand(g.vec(pane, storey, g.add(wide, 5)), True))               # one blind per pane and storey
    low = g.mul(g.gt(up, .5), g.lerp(up, .4, 2.5))
    k = g.mul(g.lt(kind, blinds), g.gt(g.sub(v, g.mul(storey, 100)), low))
    slat = g.step(g.m('ABSOLUTE', g.sub(g.fract(g.mul(g.xyz(g.uv('Room'))[0], 11)), .5)), .30, .5, 1, .62)       # vertical slats, 9 cm
    curtain = g.v('SCALE', g.mix(1, g.mix(up, *blind_colors), inside.outputs[1], 'MULTIPLY'), scale=slat)
    c = g.mix(1, g.mix(k, inside.outputs[0], curtain), see, 'MULTIPLY')
    seam = g.m('ABSOLUTE', g.sub(g.fract(g.add(uv[0], .5)), .5))
    seam = g.lt(seam, line)
    sh = g.bsdf(base=g.mix(seam, dark, joint), rough=g.lerp(seam, .025, .6), ior=ior, tint=tint, normal=n, emit=g.mix(seam, c, (0, 0, 0)), power=1.0, spec=g.lerp(seam, .5, .15))
    g.out(sh)


def clear(g, tint, base=.045, rough=.012, tilt=0.0):
    """Glass to look through, for places with a real inside. The Fresnel node gives full reflection on the back of a face, so
    the reflection comes from the angle itself (Schlick)."""
    geo = g.new('ShaderNodeNewGeometry', out=None).outputs
    c = g.m('ABSOLUTE', g.v('DOT_PRODUCT', geo['Incoming'], geo['Normal']))
    f = g.add(base, g.mul(1-base, g.m('POWER', g.m('MAXIMUM', g.sub(1, c), 0), 5)))
    n = tilted(g, g.xyz(g.uv()), tilt)[0] if tilt else None
    a, b = g.new('ShaderNodeBsdfTransparent', {0: tint}), g.new('ShaderNodeBsdfGlossy', {'Roughness': rough, 'Normal': n})
    g.out(g.new('ShaderNodeMixShader', {0: f, 1: a, 2: b}), False)


def geo_axis(g, geo):
    """A number that differs between walls, so that two walls do not repeat the same random panes."""
    p = g.xyz(geo['Position'])
    n = g.xyz(geo['Normal'])
    return g.add(g.mul(g.m('ROUND', n[0]), p[0]), g.mul(g.m('ROUND', n[1]), p[1]))


@define('glass_ribbon')
def _(g):
    glass(g, '#A6CDF5', '#04101C', 3.5, .014, .34)
    return '#3E6A92'


@define('glass_window')
def _(g):
    glass(g, '#B0D2F2', '#03090F', 3.1, .0, .38)
    return '#34506B'


@define('glass_curtain')
def _(g):
    glass(g, '#C3DAEE', '#03070B', 2.0, .0, .18, room={'Ceiling': 3.6}, see=(.55, .68, .7))
    return '#2C4258'


@define('glass_dark')
def _(g):
    glass(g, '#C9D8E4', '#020405', 1.8, .0, .0, room={'Width': 6.0, 'Depth': 9.0, 'Ceiling': 3.0}, see=(.6, .7, .7))
    return '#1C2A33'


SEE = {'surface_render_method': 'BLENDED', 'use_transparent_shadow': True, 'use_backface_culling': False}


@define('glass_lobby', **SEE)
def _(g):
    clear(g, '#BCD0CE', .15, tilt=.006)                       # light grey-green, mirrors the clouds by day like in the photos
    return '#2C4258'


@define('glass_clear', **SEE)
def _(g):
    clear(g, '#D7E6E2')
    return '#A8C0C4'


@define('slot_dark')
def _(g):
    g.out(g.bsdf(base='#0B0D0E', rough=.9, spec=.1))
    return '#101314'


# ------------------------------------------------------------------ metal and stone
def plain(name, color, rough=.5, metal=0.0, coat=0.0, grain=.12, emit=None, power=0.0, haze=True, spec=.5):
    @define(name)
    def _(g):
        p = g.obj()
        c = g.mix(g.mul(g.noise(p, 1.4, 4), grain*2), color, g.mix(1, color, '#8A8880', 'MULTIPLY')) if grain else color
        g.out(g.bsdf(base=c, rough=rough, metal=metal, coat=coat, emit=emit, power=power, spec=spec), haze)
        return color if isinstance(color, str) else '#888888'


for a in (('mullion', '#E1E3E3', .38, .15), ('mullion_dark', '#30363B', .4, .3), ('steel', '#C8CCCE', .28, 1.0), ('steel_dark', '#6F767C', .38, .8), ('letters_blue', '#23349A', .42), ('letters_red', '#D03A1E', .42),
          ('letters_dark', '#23282C', .42), ('letters_white', '#F2F2EE', .45), ('letters_bronze', '#8F7440', .36, .85), ('cabinet_pink', '#E08F88', .5), ('paint_light_blue', '#A9D3E6', .5), ('paint_blue_grey', '#7C93A3', .6),
          ('paint_red', '#B3261E', .5), ('paint_green', '#2F9E6B', .45), ('pump_green', '#4FB79F', .55), ('paint_black', '#15171A', .5), ('paint_yellow', '#E8B417', .5), ('paint_orange', '#E2571E', .5), ('paint_grey', '#8C9296', .6), ('rubber', '#141414', .8),
          ('wood', '#8A5A38', .6), ('terracotta', '#B4674A', .65), ('orange_wall', '#C8622C', .6), ('flag_white', '#ECECEC', .8), ('flag_red', '#B5172C', .8), ('flag_blue', '#26307F', .8), ('flag_purple', '#4B2C86', .8),
          ('porcelain', '#6B4334', .25), ('roof_red', '#A8412E', .7), ('container_red', '#8E3527', .6), ('white_plastic', '#EDEDEA', .4), ('cable', '#15161A', .6), ('skin', '#8C5D43', .55), ('cloth_grey', '#8D9094', .8), ('cloth_black', '#1A1B1E', .85), ('fence_brown', '#5B352A', .55), ('lamp_cap', '#A08C74', .55),
          ('gold', '#C99A2E', .32, .8), ('roof_gold', '#B06A22', .4, .2), ('bike_green', '#6CC71E', .4), ('flag_yellow', '#E9B21A', .8), ('led_black', '#0B0B0D', .35)):
    plain(*a)
plain('lamp_glass', '#FFF6E4', .3)
# Faculty logo. The brand colours are #2255A4 and #FD6612. AgX turns the blue to green and the orange to brown, so the paint
# is set a little off and comes out right in the picture. Views without AgX (toon look) use the property `brand`.
plain('logo_blue', '#3B50A0', .34, grain=0)
plain('logo_orange', '#FF5C00', .34, grain=0)
BRAND = {'logo_blue': '#2255A4', 'logo_orange': '#FD6612'}


def glow(name, color, day, night, base='#F4F4F0'):
    """Lamp cover: white by day, shining when the World has lights_on."""
    @define(name)
    def _(g):
        g.out(g.bsdf(base=base, rough=.4, emit=color, power=g.add(day, g.mul(g.prop('lights_on'), night))))
        return base


glow('tube_light', '#EAF3FF', 3.0, 3.0)
glow('street_light', '#FFE2B0', .0, 30.0)
glow('garden_light', '#FFD9A0', .0, 9.0)
glow('sign_light', '#FFFFFF', .0, 6.0)
glow('head_light', '#FFF4DE', .15, 5.0, '#DDE3E6')
glow('tail_light', '#FF1D0F', .02, 1.6, '#8E1410')
glow('beacon', '#FF3A20', .3, 6.0, '#B33A20')
glow('led_red', '#FF2A12', 1.1, 2.2, '#C8301C')
glow('led_white', '#FFFFFF', 1.0, 2.2, '#E8E8E8')


@define('chainlink')
def _(g):
    """Woven wire fence, 6 cm mesh."""
    q = g.xyz(g.uv())
    a, b = g.fract(g.div(g.add(q[0], q[1]), .085)), g.fract(g.div(g.sub(q[0], q[1]), .085))
    w = g.m('MAXIMUM', g.lt(a, .07), g.lt(b, .07))
    far = g.step(g.dist(), 8, 26)                          # wires thinner than a pixel become an even veil
    k = g.lerp(far, w, .135)
    s = g.bsdf(base='#A9AEB0', rough=.45, metal=.7)
    g.out(g.new('ShaderNodeMixShader', {0: k, 1: g.new('ShaderNodeBsdfTransparent'), 2: s}))
    return '#A9AEB0'


@define('granite')
def _(g):
    uv = g.uv()
    b = g.new('ShaderNodeTexBrick', {'Vector': uv, 'Color1': '#FFFFFF', 'Color2': '#D8D8D8', 'Mortar': '#1A1C1E', 'Scale': 1.0, 'Mortar Size': .004, 'Mortar Smooth': .1, 'Brick Width': .6, 'Row Height': .6}, None, offset=0.0)
    speck = g.noise(uv, 170, 2, .7)
    c = g.mix(g.step(speck, .52, .72), '#2A2E31', '#5A6064')
    c = g.mix(1, c, b.outputs[0], 'MULTIPLY')
    g.out(g.bsdf(base=c, rough=g.lerp(b.outputs[1], g.lerp(g.noise(uv, 1.2, 4), .16, .34), .8), normal=g.bump(g.mul(b.outputs[1], -1), .4, .003)))
    return '#33383B'


@define('granite_wet')
def _(g):
    uv = g.uv()
    p = g.xyz(uv)
    b = g.new('ShaderNodeTexBrick', {'Vector': uv, 'Color1': '#FFFFFF', 'Color2': '#CFCFCF', 'Mortar': '#0E1011', 'Scale': 1.0, 'Mortar Size': .004, 'Mortar Smooth': .1, 'Brick Width': .4, 'Row Height': .3}, None, offset=.5)
    run = g.step(g.noise(g.scale(uv, (4.2, .35, 1)), 1, 4, .65), .45, .62)
    lime = g.mul(g.step(g.noise(g.scale(uv, (6, 1.3, 1)), 1, 5, .7), .62, .78), .75)
    c = g.mix(1, g.mix(run, '#3D3730', '#1B1A19'), b.outputs[0], 'MULTIPLY')
    c = g.mix(lime, c, '#8F8A7C')
    g.out(g.bsdf(base=c, rough=g.lerp(run, .5, .08), normal=g.bump(g.add(g.mul(b.outputs[1], -1), g.mul(g.noise(g.scale(uv, (9, 2, 1)), 1, 2), .4)), .5, .004)))
    return '#2C2A27'


def panels(name, color, w, h, metal, rough, seam='#2D3338', gap=.006, stain=.3, vary=.06, two='#E9E9E9'):
    """Flat metal sheets with dark joints, every sheet slightly different."""
    @define(name)
    def _(g):
        uv = g.uv()
        b = g.new('ShaderNodeTexBrick', {'Vector': uv, 'Color1': '#FFFFFF', 'Color2': two, 'Mortar': '#000000', 'Scale': 1.0, 'Mortar Size': gap, 'Mortar Smooth': 0.0, 'Brick Width': w, 'Row Height': h}, None, offset=0.0)
        cell = g.v('FLOOR', g.scale(uv, (1/w, 1/h, 1)))
        c = g.mix(1, color, b.outputs[0], 'MULTIPLY')
        drip = g.mul(g.step(g.noise(g.scale(uv, (5, .3, 1)), 1, 4, .7), .5, .8), stain)
        c = g.mix(drip, c, g.mix(1, c, '#A58F72', 'MULTIPLY'))
        c = g.mix(b.outputs[1], c, seam)
        tilt = g.v('SCALE', g.v('SUBTRACT', g.rand(cell, True), (.5, .5, .5)), scale=vary*.35)
        n = g.v('NORMALIZE', g.v('ADD', g.new('ShaderNodeNewGeometry', out=1), tilt))
        g.out(g.bsdf(base=c, rough=g.lerp(b.outputs[1], g.add(rough, g.mul(g.noise(uv, 2, 3), .1)), .9), metal=g.lerp(b.outputs[1], metal, 0), normal=n))
        return color


panels('fascia', '#E6E6E8', 1.5, 2.9, .55, .3, gap=.009, stain=.35)
panels('metal_panel', '#AEB2B4', 1.4, 1.15, .55, .34, gap=.006, stain=.1)
panels('metal_wall', '#E4E5E3', .6, 60, .2, .5, '#B9BCBB', .004, .25, vary=.01, two='#F6F6F6')
panels('concrete', '#C4C0B4', .95, 9, 0, .82, '#6F6B61', .008, .55, vary=.0)
panels('ac_metal', '#D8D9D6', 1.0, 1.0, .1, .5, '#8B8D8C', .01, .3)


@define('perforated')
def _(g):
    """Cut metal sheet with a cracked pattern in front of a white light box."""
    uv = g.uv()
    vo = g.new('ShaderNodeTexVoronoi', {'Vector': uv, 'Scale': 3.4, 'Randomness': 1.0}, 0, feature='DISTANCE_TO_EDGE')
    vo2 = g.new('ShaderNodeTexVoronoi', {'Vector': g.v('ADD', uv, (3.3, 7.1, 0)), 'Scale': 2.1, 'Randomness': 1.0}, 0, feature='DISTANCE_TO_EDGE')
    line = g.m('MAXIMUM', g.lt(vo, .055), g.lt(vo2, .022))
    q = g.xyz(uv)
    frame = g.m('MAXIMUM', g.lt(g.m('ABSOLUTE', g.sub(g.fract(g.div(q[0], 1.2)), .5)), .02), g.lt(g.m('ABSOLUTE', g.sub(g.fract(g.div(q[1], 1.2)), .5)), .02))
    line = g.m('MAXIMUM', line, frame)
    glow_ = g.mul(g.sub(1, line), g.add(.05, g.mul(g.prop('lights_on'), 1.6)))
    g.out(g.bsdf(base=g.mix(line, '#D9D7CD', '#4C4D4B'), rough=.55, metal=g.mul(line, .4), emit='#FFF3DC', power=glow_, normal=g.bump(line, .5, .02)))
    return '#8F8E88'


@define('corrugated')
def _(g):
    uv = g.uv()
    q = g.xyz(uv)
    wave = g.m('SINE', g.mul(q[0], 2*math.pi/.2))
    rust = g.mul(g.step(g.noise(g.scale(uv, (1.2, .4, 1)), 1, 6, .7), .55, .8), .35)
    c = g.mix(rust, '#B5BCC0', '#7A6A58')
    g.out(g.bsdf(base=c, rough=.4, metal=.75, normal=g.bump(wave, .8, .02)))
    return '#9AA1A5'


@define('roof')
def _(g):
    """White ribbed roof sheet with dirt that follows the slope."""
    uv = g.uv()
    q = g.xyz(uv)
    rib = g.step(g.m('ABSOLUTE', g.sub(g.fract(g.div(q[0], .38)), .5)), .40, .47)
    dirt = g.step(g.noise(g.scale(uv, (1.6, .16, 1)), 1, 5, .68), .42, .78)
    c = g.mix(g.mul(dirt, .45), '#E6E7E4', '#A9A596')
    c = g.mix(g.mul(rib, .18), c, '#8C8F8E')
    g.out(g.bsdf(base=c, rough=.48, metal=.1, normal=g.bump(rib, g.mul(g.step(g.dist(), 120, 40), .7), .04)))
    return '#DFE1DF'


@define('roof_deck')
def _(g):
    uv = g.uv()
    c = g.mix(g.step(g.noise(uv, .22, 6, .65), .35, .72), '#C9C7BE', '#8D8A7E')
    q = g.xyz(uv)
    seam = g.m('MAXIMUM', g.lt(g.fract(g.div(q[0], 4.0)), .006), g.lt(g.fract(g.div(q[1], 4.0)), .006))
    g.out(g.bsdf(base=g.mix(g.mul(seam, .5), c, '#4C4A44'), rough=.85, normal=g.bump(g.noise(uv, 12, 5), .2, .01)))
    return '#B9B7AE'


@define('louvre')
def _(g):
    uv = g.uv()
    q = g.xyz(uv)
    s = g.fract(g.div(q[1], .11))
    c = g.mix(g.step(s, .15, .6), '#23262A', '#A6A9A7')
    g.out(g.bsdf(base=c, rough=.55, metal=.2, normal=g.bump(s, .8, .03)))
    return '#7E8283'


@define('solar')
def _(g):
    uv = g.uv()
    cell = g.new('ShaderNodeTexBrick', {'Vector': uv, 'Color1': '#0C1626', 'Color2': '#101D33', 'Mortar': '#3A4654', 'Scale': 1.0, 'Mortar Size': .003, 'Mortar Smooth': 0.0, 'Brick Width': .167, 'Row Height': .167}, None, offset=0.0)
    q = g.xyz(uv)
    frame = g.m('MAXIMUM', g.lt(g.m('ABSOLUTE', g.sub(g.fract(g.div(q[0], 1.05)), .5)), .018), g.lt(g.m('ABSOLUTE', g.sub(g.fract(g.div(q[1], 2.1)), .5)), .010))
    g.out(g.bsdf(base=g.mix(frame, cell.outputs[0], '#C5C9CB'), rough=g.lerp(frame, .07, .4), metal=g.mul(frame, .8), coat=1.0, coat_rough=.03))
    return '#1B2733'


# ------------------------------------------------------------------ ground
def textured(name, asset, size, tint='#FFFFFF', tint2=None, bump=.6, rough=.85, var=.35, wet=0.0, joints=None, grey=0.0, contrast=None, haze=True, patch=None):
    """Photo texture (CC0) in real size. A second, turned copy is mixed in so that no repeat shows from the air."""
    @define(name)
    def _(g):
        c, n, uv = photo(g, asset, size, tint, tint2, bump, var, grey, contrast)
        r = rough
        if joints:
            q = g.xyz(uv)
            jx, jy, w = joints
            f = g.m('MAXIMUM', g.lt(g.m('ABSOLUTE', g.sub(g.fract(g.div(q[0], jx)), .5)), w/jx), g.lt(g.m('ABSOLUTE', g.sub(g.fract(g.div(q[1], jy)), .5)), w/jy))
            c = g.mix(g.mul(f, .75), c, '#2B2925')
        if patch:
            c = g.mix(g.mul(g.step(g.noise(uv, .21, 5, .6), .54, .66), patch[1]), c, patch[0])
        if wet:
            k = g.mul(g.step(g.noise(uv, .16, 4, .55), .58, .66), wet)
            c, r = g.mix(k, c, g.mix(1, c, '#8C8780', 'MULTIPLY')), g.lerp(k, rough, .35)
        g.out(g.bsdf(base=c, rough=r, normal=n), haze)
        return tint2 or tint


def photo(g, asset, size, tint='#FFFFFF', tint2=None, bump=.6, var=.35, grey=0.0, contrast=None, uv=None):
    uv = uv or g.uv()
    a, b = g.spin(uv, 0, 1/size), g.spin(uv, 37, 1/(size*1.37))
    k = g.step(g.noise(uv, .35/size*1.7, 3, .6), .42, .58)
    c = g.mix(k, g.image(asset, 'diff', a), g.image(asset, 'diff', b))
    if grey:
        c = g.new('ShaderNodeHueSaturation', {'Saturation': 1-grey, 'Color': c})
    if contrast:
        c = g.new('ShaderNodeBrightContrast', {'Color': c, 'Bright': contrast[0], 'Contrast': contrast[1]})
    big = g.noise(uv, .07, 5, .6)
    c = g.mix(1, c, g.mix(g.step(big, .3, .7), tint, tint2 or tint), 'MULTIPLY')
    c = g.mix(g.mul(g.step(g.noise(uv, .5, 5, .65), .45, .8), var), c, g.mix(1, c, '#8F8A80', 'MULTIPLY'))
    nm = g.new('ShaderNodeNormalMap', {'Color': g.image(asset, 'nor', a), 'Strength': g.mul(g.step(g.dist(), 60, 15), bump)}, space='TANGENT', uv_map='UVMap')
    return c, nm, uv


textured('asphalt', 'asphalt_04', 3.0, '#C4C2BE', '#A09E9A', .7, .88, .3, grey=.85, contrast=(.05, 0.0))
textured('asphalt_gate', 'asphalt_04', 2.6, '#989896', '#7C7C7A', .7, .86, .25, grey=.9, wet=.5)
textured('road_concrete', 'concrete_floor_worn_001', 4.2, '#D9CFC0', '#B9B0A2', .6, .86, .4, grey=.75, joints=(6.0, 3.5, .012), wet=.45, contrast=(.12, .05), patch=('#7A7266', .45))
textured('pavement', 'concrete_floor_worn_001', 3.8, '#FFF3DC', '#E2D6BF', .5, .88, .35, grey=.7, joints=(3.0, 3.0, .009), contrast=(.26, -.05), patch=('#8A8070', .4))
textured('concrete_floor', 'concrete_floor_worn_001', 4.0, '#FFFBF2', '#E6E1D6', .4, .42, .3, grey=.9, joints=(8.0, 5.0, .008), contrast=(.22, -.1), patch=('#77746B', .35))
textured('yard', 'concrete_floor_worn_001', 3.5, '#FFF8EA', '#DDD5C5', .5, .85, .4, grey=.8, joints=(4.0, 4.0, .01), contrast=(.2, -.05), patch=('#7B7467', .4))
textured('aggregate', 'gravel_embedded_concrete_02', 1.6, '#E6DECD', '#C6BBA5', .6, .85, .35, grey=.45, joints=(2.0, 2.0, .01), patch=('#6E6557', .4))
textured('soil', 'brown_mud_leaves_01', 2.2, '#D9C9B4', '#A89680', .9, .95, .3, grey=.15)
textured('gravel', 'gravel_embedded_concrete', 1.1, '#8D8A84', '#6A6761', 1.0, .95, .3, grey=.5)
textured('herringbone', 'herringbone_brick_03', 1.9, '#FFE2CB', '#DDB9A0', .8, .9, .35, grey=.25, contrast=(.13, 0.0), patch=('#8A7868', .4))
textured('brick', 'large_red_bricks', .95, '#A8705C', '#855443', 1.0, .9, .35, grey=.2)
textured('field', 'leafy_grass', 6.0, '#B9D07F', '#7F9B4C', .3, .95, .3)
textured('dirt', 'brown_mud_leaves_01', 5.0, '#E3D3B8', '#C7AE8B', .5, .95, .3, grey=.2)


@define('farland')
def _(g):
    """Country around the city: long narrow fields, orchards and scrub, seen from far away."""
    uv = g.uv()
    q = g.v('ADD', g.spin(uv, 3), g.v('SCALE', g.noise(uv, .004, 2, color=True), scale=9))
    zone = g.noise(uv, .0011, 2)
    a = g.v('FLOOR', g.scale(q, (1/55, 1/420, 1)))
    b = g.v('FLOOR', g.scale(q, (1/260, 1/70, 1)))
    cell = g.mix(g.gt(zone, .5), a, b)
    r = g.new('ShaderNodeValToRGB', {0: g.rand(cell)}, None)
    cr = r.color_ramp
    cr.interpolation = 'CONSTANT'
    for k, h in enumerate(('#56693B', '#707A47', '#4C5E36', '#7F7F55', '#5F6E46', '#87805F', '#52643C', '#737F4E')):
        e = cr.elements[k] if k < 2 else cr.elements.new(k/8)
        e.position, e.color = k/8, (*lin(h), 1)
    row = g.step(g.m('SINE', g.mul(g.xyz(q)[0], 1.1)), -.3, .5)
    c = g.mix(g.mul(row, .10), r.outputs[0], g.mix(1, r.outputs[0], '#7D7F6A', 'MULTIPLY'))
    bush = g.step(g.noise(uv, .045, 6, .68), .54, .66)
    c = g.mix(g.mul(bush, .8), c, '#2C4420')
    c = g.mix(g.mul(g.step(g.noise(uv, .012, 5, .6), .55, .75), .5), c, '#8E8461')
    g.out(g.bsdf(base=c, rough=1.0, spec=.1))
    return '#55703A'


@define('lawn')
def _(g):
    c, n, uv = photo(g, 'leafy_grass', 1.7, '#A9C36A', '#86A84A', .7, .2)
    mow = g.noise(uv, .9, 4, .6)
    c = g.mix(.55, c, g.mix(mow, '#41601A', '#7C9A35'))
    c = g.mix(g.mul(g.step(g.noise(uv, .13, 5, .6), .55, .72), .4), c, '#8B8A45')
    g.out(g.bsdf(base=c, rough=.95, normal=n, spec=.2))
    return '#5C7F1A'


@define('brick_path')
def _(g):
    uv = g.uv()
    b = g.new('ShaderNodeTexBrick', {'Vector': uv, 'Color1': '#A5604A', 'Color2': '#7E4636', 'Mortar': '#4A3D33', 'Scale': 1.0, 'Mortar Size': .006, 'Mortar Smooth': .2, 'Bias': 0.0, 'Brick Width': .4, 'Row Height': .2}, None, offset=.5)
    c = g.mix(g.mul(g.noise(uv, 24, 4, .7), .5), b.outputs[0], '#C08A70')
    c = g.mix(g.mul(g.step(g.noise(uv, .45, 5, .65), .5, .72), .6), c, '#4F3D33')
    g.out(g.bsdf(base=c, rough=.88, normal=g.bump(g.add(g.mul(b.outputs[1], -1), g.mul(g.noise(uv, 60, 3), .25)), .6, .006)))
    return '#9A5B45'


def paint(name, color, asset, size, tint, wear=.45, grey=.75):
    """Road paint, worn so that the road shows through."""
    @define(name)
    def _(g):
        c, n, uv = photo(g, asset, size, *tint, .7, .3, grey)
        w = g.step(g.add(g.mul(g.noise(uv, 5, 6, .75), .65), g.mul(g.noise(uv, .5, 4), .35)), wear+.13, wear-.02)
        col_ = g.mix(g.mul(g.noise(uv, 1.3, 5), .35), color, g.mix(1, color, '#8D8A84', 'MULTIPLY'))
        g.out(g.bsdf(base=g.mix(g.mul(w, .93), c, col_), rough=g.lerp(w, .88, .62), normal=n))
        return color


ASPH, GATE, CONC = ('asphalt_04', 3.0, ('#C4C2BE', '#A09E9A')), ('asphalt_04', 2.6, ('#989896', '#7C7C7A')), ('concrete_floor_worn_001', 4.2, ('#D9CFC0', '#B9B0A2'))
for nm, c in (('white', '#E9E9E4'), ('blue', '#55B1E2'), ('orange', '#E89B3C'), ('red', '#C4504B'), ('yellow', '#E3B22A')):
    paint('mark_'+nm, c, *ASPH, wear=.56)
    paint('gate_'+nm, c, *GATE, wear=.55)
    paint('conc_'+nm, c, *CONC, wear=.55, grey=.4)


def kerb(name, colors, length, wear=.55):
    """Concrete kerb with painted blocks that follow the kerb line (u of the UV map)."""
    @define(name)
    def _(g):
        uv = g.uv()
        q = g.xyz(uv)
        i = g.m('FLOORED_MODULO', g.floor(g.div(q[0], length)), len(colors))
        c = colors[0]
        for k in range(1, len(colors)):
            c = g.mix(g.lt(g.m('ABSOLUTE', g.sub(i, k)), .5), c, colors[k])
        stone = g.mix(g.noise(uv, 3, 6, .7), '#A39E92', '#6A665C')
        w = g.step(g.add(g.mul(g.noise(uv, 6, 6, .75), .6), g.mul(g.noise(uv, .7, 3), .4)), wear+.1, wear-.03)
        gap = g.lt(g.fract(g.div(q[0], 1.0)), .012)
        c = g.mix(gap, g.mix(g.mul(w, .92), stone, c), '#3A3833')
        g.out(g.bsdf(base=c, rough=.75, normal=g.bump(g.noise(uv, 25, 5), .35, .006)))
        return colors[0]


kerb('kerb_red', ('#C2322E', '#ECEBE4'), 1.0, .62)
kerb('kerb_black', ('#1D1E20', '#ECEBE4'), 1.0, .62)
kerb('kerb_yellow', ('#D9A126', '#2A2A2A', '#DAD9D2', '#D98A26'), 1.0, .5)
kerb('kerb', ('#A9A498', '#A39E90'), 1.0, .2)


@define('grate')
def _(g):
    """Cast iron drain cover with slots."""
    q = g.xyz(g.uv())
    slot = g.lt(g.fract(g.div(q[0], .055)), .45)
    g.out(g.bsdf(base=g.mix(slot, '#4A443C', '#0D0D0C'), rough=.8, metal=g.mul(g.sub(1, slot), .4), normal=g.bump(slot, .7, .01)))
    return '#3A362F'


@define('hazard')
def _(g):
    q = g.xyz(g.uv())
    c = g.mix(g.gt(g.fract(g.mul(g.add(q[0], q[1]), 2.2)), .5), '#E9B51C', '#17181A')
    g.out(g.bsdf(base=c, rough=.5))
    return '#E9B51C'


@define('cone')
def _(g):
    z = g.xyz(g.obj())[2]
    band = g.m('MAXIMUM', g.mul(g.gt(z, .30), g.lt(z, .42)), g.mul(g.gt(z, .52), g.lt(z, .60)))
    g.out(g.bsdf(base=g.mix(band, '#E4481E', '#EDEDEA'), rough=.5))
    return '#E4481E'


@define('water')
def _(g):
    """Pool: muted green water with ripples that grow near the jets, and foam (attribute foam on the mesh)."""
    p, near = g.obj(), g.attr('foam')
    h = g.add(g.mul(g.noise(p, 2.3, 3, .6, .6), .6), g.mul(g.noise(p, 7, 3, .6), .4))
    foam = g.mul(g.step(g.noise(p, 8, 5, .7), .40, .60), g.step(near, .12, .75))
    c = g.mix(foam, g.mix(g.noise(p, .4, 3), '#2B4F43', '#456B5C'), '#E8EEEA')
    g.out(g.bsdf(base=c, rough=g.lerp(foam, .03, .6), ior=1.33, normal=g.bump(h, g.lerp(near, .6, 1), .07)))
    return '#3A5E50'


@define('canal')
def _(g):
    p = g.obj()
    c = g.mix(g.step(g.noise(p, .11, 5, .6), .5, .62), '#3B4636', '#4F6B2B')
    g.out(g.bsdf(base=c, rough=.12, ior=1.33, normal=g.bump(g.noise(p, 1.5, 4), .15, .05)))
    return '#3F4C38'


@define('spray')
def _(g):
    """Fountain. Attributes: dens = cover, mist = 0 for a single drop, more for the skin of a jet, which fades at its edge and breaks into drops."""
    geo = g.new('ShaderNodeNewGeometry', out=None).outputs
    mist = g.attr('mist')
    face = g.m('MAXIMUM', g.m('ABSOLUTE', g.v('DOT_PRODUCT', geo['Incoming'], geo['Normal'])), .01)
    drops = g.step(g.noise(g.scale(g.obj(), (26, 26, 8)), 1, 3, .75), .40, .62)
    a = g.mul(g.mul(g.attr('dens'), g.m('POWER', face, mist)), g.lerp(g.m('MINIMUM', mist, .85), 1, drops))
    w = g.new('ShaderNodeBsdfTranslucent', {0: '#F4F8FA'})
    d = g.new('ShaderNodeBsdfDiffuse', {0: '#F4F8FA'})
    s = g.new('ShaderNodeMixShader', {0: .5, 1: d, 2: w})
    glint = g.new('ShaderNodeEmission', {'Color': '#F4F8FA', 'Strength': g.mul(g.prop('room_light'), 3.5)})      # drops throw the sun forward
    g.out(g.new('ShaderNodeMixShader', {0: a, 1: g.new('ShaderNodeBsdfTransparent'), 2: g.new('ShaderNodeAddShader', {0: s, 1: glint})}))
    return '#E8F0F4'


# ------------------------------------------------------------------ plants
def leaves(name, dark, light, back, gloss=.42, thin=.40, dead=0.0, dead_color='#A8902F', gain=2.0):
    """Leaf: colour differs per leaf, light shines through. Attribute shade: 0 deep in the crown, 1 at its surface; tone: random.
    gain: the paint is brighter than the colour of the whole crown, because leaves shade each other (measured against the photos)."""
    dark, light, back = (tuple(min(c*k, .85) for c, k in zip(lin(h), (gain*1.05, gain, gain*1.45))) if gain != 1 else h for h in (dark, light, back))

    @define(name)
    def _(g):
        shade, tone = g.attr('shade'), g.attr('tone')
        ob = g.new('ShaderNodeObjectInfo', out=None).outputs['Random']
        c = g.mix(g.m('MULTIPLY_ADD', tone, .8, g.mul(ob, .2)), dark, light)
        if dead:
            c = g.mix(g.gt(tone, 1-dead), c, dead_color)
        k = g.lerp(shade, .22, 1.0)
        c = g.v('SCALE', c, scale=k)
        b = g.v('SCALE', g.mix(.5, c, back), scale=k)
        s = g.bsdf(base=c, rough=gloss, spec=.4)
        tr = g.new('ShaderNodeBsdfTranslucent', {0: b})
        g.out(g.new('ShaderNodeMixShader', {0: thin, 1: s, 2: tr}))
        return light


leaves('leaf_tier', '#264713', '#5F8C2C', '#A8D044')
leaves('leaf_broad', '#244515', '#5A8730', '#A0CA46', dead=.02)
leaves('leaf_light', '#396420', '#7EAA3C', '#BEE054', dead=.015)
leaves('leaf_dark', '#1C3A11', '#416823', '#8CB23F')
leaves('leaf_palm', '#24440F', '#5C8428', '#A6C848', .36, dead=.05, dead_color='#8A6B32')
leaves('leaf_hedge', '#1B360D', '#41661C', '#8DB23A')
leaves('leaf_far', '#2C4E22', '#5B8038', '#8DB04C', .6, .2, gain=1.5)
leaves('grass', '#33540F', '#7BA32C', '#B9DC52', .5, .45, .03, '#B5A95A', gain=1.6)
leaves('flower_white', '#D9DAD0', '#F6F6F0', '#FFFFFF', .6, .3, gain=1)
leaves('palm_fruit', '#8A3E10', '#C9691C', '#E59A3A', .5, .1, gain=1)


def bark(name, asset, size, tint, tint2, moss=0.0):
    @define(name)
    def _(g):
        uv = g.uv()
        s = g.scale(uv, (1/size, 1/size, 1))
        c = g.mix(1, g.image(asset, 'diff', s), g.mix(g.noise(uv, .8, 4), tint, tint2), 'MULTIPLY')
        if moss:
            c = g.mix(g.mul(g.step(g.noise(uv, 1.1, 5, .7), .52, .7), moss), c, '#5E6B3C')
        c = g.v('SCALE', c, scale=g.lerp(g.attr('shade'), .45, 1.0))
        n = g.new('ShaderNodeNormalMap', {'Color': g.image(asset, 'nor', s), 'Strength': 1.0}, space='TANGENT', uv_map='UVMap')
        g.out(g.bsdf(base=c, rough=.92, normal=n, spec=.2))
        return tint


plain('hedge_core', '#12220A', .95, grain=0, spec=.1)
plain('palm_shaft', '#6E8F3C', .5, grain=.15)
plain('leaf_simple', '#4F7F2C', .9, grain=.1, spec=.1)
plain('bark_simple', '#7A6450', .9, grain=.1, spec=.1)
bark('bark', 'bark_willow_02', 1.3, '#C9BBA8', '#94887A', .25)
bark('bark_red', 'japanese_zelkova_bark', 1.2, '#D88C6B', '#A8654B')
bark('bark_grey', 'japanese_zelkova_bark', 1.4, '#C9C0B2', '#A29A8E', .3)
bark('bark_palm', 'palm_tree_bark', 1.1, '#D9D4C8', '#B4AC9C', .15)


# ------------------------------------------------------------------ cars and far buildings
@define('car_paint')
def _(g):
    """Colour comes from the colour of the object, so that all cars share a few meshes."""
    c = g.new('ShaderNodeAttribute', out=0, attribute_type='INSTANCER', attribute_name='color')      # attribute of the instance, else colour of the object
    g.out(g.bsdf(base=c, rough=.3, metal=.25, coat=1.0, coat_rough=.03))
    return '#C8CCCE'


@define('car_glass')
def _(g):
    g.out(g.bsdf(base='#07090B', rough=.03, ior=1.7))
    return '#0C1013'


@define('neighbour')
def _(g):
    """Far building: storeys and window rows from the wall coordinates, paint and window type from the object."""
    uv = g.xyz(g.uv())
    rnd = g.new('ShaderNodeObjectInfo', out=None).outputs['Random']
    pick = g.rand(g.vec(rnd, 1, 1))
    bay = g.lerp(pick, 2.4, 4.2)
    fx, fz = g.fract(g.div(uv[0], bay)), g.fract(g.div(uv[1], 3.6))
    strip = g.gt(pick, .55)
    wide = g.m('MAXIMUM', strip, g.mul(g.gt(fx, .18), g.lt(fx, .82)))
    win = g.mul(g.mul(g.gt(fz, .3), g.lt(fz, .74)), wide)
    nz = g.xyz(g.new('ShaderNodeNewGeometry', out=1))[2]
    win = g.mul(win, g.lt(g.m('ABSOLUTE', nz), .3))
    wallc = g.mix(g.rand(g.vec(rnd, 2, 5)), g.mix(g.gt(rnd, .8), '#D9D6CD', '#C5A98C'), '#AEB2B2')
    wallc = g.mix(g.mul(g.step(g.noise(g.vec(g.mul(uv[0], .6), g.mul(uv[1], .12), rnd), 1.5, 4), .5, .8), .4), wallc, '#7D7A70')
    roof = g.mix(g.gt(g.rand(g.vec(rnd, 7, 7)), .72), g.mix(rnd, '#C9CBC8', '#9A9C99'), '#9A4B36')
    wallc = g.mix(g.gt(nz, .3), wallc, roof)
    cell = g.vec(g.floor(g.div(uv[0], bay)), g.floor(g.div(uv[1], 3.6)), rnd)
    lit = g.mul(g.lt(g.rand(cell), .3), g.mul(g.prop('lights_on'), win))
    g.out(g.bsdf(base=g.mix(win, wallc, '#22303A'), rough=g.lerp(win, .8, .12), emit='#FFE6B8', power=g.mul(lit, .8)))
    return '#C9C6BD'


@define('bridge_white')
def _(g):
    uv = g.uv()
    g.out(g.bsdf(base=stains(g, uv, '#CFCDC6', 1.2, 30, 0), rough=.8))
    return '#CFCDC6'


@define('container')
def _(g):
    rnd = g.new('ShaderNodeObjectInfo', out=None).outputs['Random']
    q = g.xyz(g.uv())
    c = g.new('ShaderNodeValToRGB', {0: g.rand(g.vec(g.floor(g.div(q[0], 12.2)), g.floor(g.div(q[1], 2.6)), rnd))}, None)
    cr = c.color_ramp
    cr.interpolation = 'CONSTANT'
    for k, h in enumerate(('#C9A227', '#E4E3DE', '#9E3B2A', '#2F5F8E', '#B9812B', '#6E7376')):
        e = cr.elements[k] if k < 2 else cr.elements.new(k/6)
        e.position, e.color = k/6, (*lin(h), 1)
    g.out(g.bsdf(base=c.outputs[0], rough=.55, normal=g.bump(g.m('SINE', g.mul(q[0], 22)), .5, .03)))
    return '#C9A227'
