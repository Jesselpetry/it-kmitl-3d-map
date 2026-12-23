"""IT food centre (canteen) east of the faculty building: outside, hall, stalls, gallery of floor 2, roof, furniture, lamps.

Sizes come from _dropzone/02_location_references/it_canteen/data/canteen.json, which also says what was measured and what is
a guess. No stall name could be read on the pictures, so the headers only carry the numbers that are really there.
"""
import bpy
import json
import math
import os
import random

import house
import kit
import mats
from kit import SHIFT, Geo, arc, matrix, offset, place
from lamps import lamp
from mats import define, glow, lin, plain
from street import sharp

DATA = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'it_canteen', 'data', 'canteen.json'))
W = 'Canteen/'
OUT, ROOF, F1, F2, STALL, FURN, LAMP = (W+k for k in ('Outside', 'Roof', 'Floor 1', 'Floor 2', 'Stalls', 'Furniture', 'Canteen lamps'))
R = random.Random(23)
CX, CY = 93.33, 16.11                                   # middle of the hall
TURN = {'N': 0.0, 'E': -math.pi/2, 'S': math.pi, 'W': math.pi/2}      # turns something that looks north


# ------------------------------------------------------------------ materials
def bricks(g, uv, a, b, mortar, w, h, gap, shift=0.0, smooth=.1):
    return g.new('ShaderNodeTexBrick', {'Vector': uv, 'Color1': a, 'Color2': b, 'Mortar': mortar, 'Scale': 1.0, 'Mortar Size': gap, 'Mortar Smooth': smooth,
                                        'Bias': 0.0, 'Brick Width': w, 'Row Height': h}, None, offset=shift, squash=1.0).outputs


def tiles(name, a, b, grout, w=.15, h=.068, gap=.004, rough=.3, dirt=.25):
    """Small ceramic tiles, stack bond. Far away the joints become an even tone."""
    @define(name)
    def _(g):
        uv = g.uv()
        t = bricks(g, uv, a, b, grout, w, h, gap)
        near = g.step(g.dist(), 32, 9)
        c = g.mix(g.lerp(near, .75, 0), t[0], g.mix(.12, a, grout))
        c = g.mix(g.mul(g.step(g.noise(g.scale(uv, (.9, .35, 1)), 1.2, 5, .65), .45, .8), dirt), c, g.mix(1, c, '#8F897C', 'MULTIPLY'))
        g.out(g.bsdf(base=c, rough=g.lerp(t[1], rough, .8), normal=g.bump(g.mul(t[1], -1), g.mul(near, .35), .003)))
        return a


tiles('canteen_tile', '#C6C1B8', '#BBB6AD', '#E2E0DA')
tiles('canteen_red', '#8E2B20', '#87281E', '#6F2219', dirt=.2)
tiles('canteen_orange', '#C8532B', '#C04E28', '#A34323', dirt=.15)
tiles('canteen_wall_tile', '#C6C9C8', '#BDC1C1', '#DDDFDD', .3, .3, .004, .2, .1)


def paint(name, color, dark, rough=.6, streak=0.0, coarse=.0):
    """Painted plaster or concrete with soft patches, rain marks when streak is set."""
    @define(name)
    def _(g):
        uv = g.uv()
        c = g.mix(g.step(g.noise(uv, .55, 5, .6), .3, .75), color, dark)
        if streak:
            s = g.step(g.noise(g.scale(uv, (4.5, .5, 1)), 1, 4, .7), .5, .8)
            c = g.mix(g.mul(s, streak), c, '#8F8A7D')
        g.out(g.bsdf(base=c, rough=rough, normal=g.bump(g.noise(uv, 45, 3), .12+coarse, .002+coarse*.01)))
        return color


paint('canteen_white', '#EFEDE6', '#E3E0D7')
paint('canteen_band', '#EDEEEE', '#DCDDDB', .5, .28)
paint('canteen_fin', '#B9B8B3', '#A19F98', .75, .35, .1)
paint('canteen_upper', '#C2C1BC', '#AEACA5', .75, .3)
paint('canteen_ceiling', '#EAE7DE', '#DBD7CC', .7)
paint('canteen_navy', '#4F5665', '#484E5C', .55)
paint('canteen_plinth', '#55585B', '#44474A', .7, .3)
paint('canteen_step', '#6A6D6F', '#4F5254', .75, .15, .1)
paint('canteen_ramp', '#8D8D88', '#74746F', .85, .2, .2)
paint('canteen_room', '#AEB1B2', '#9B9FA1', .6)
paint('canteen_back', '#8F8E89', '#7B7A75', .8, .3)
plain('canteen_header', '#3E4144', .5)
plain('canteen_header_grey', '#5E6668', .5)
plain('canteen_plate', '#4A1E17', .5, grain=0)
plain('canteen_header_orange', '#D79A68', .5)
plain('canteen_ledge', '#33373A', .45, .4)
plain('canteen_door', '#27385A', .4)
plain('canteen_slat', '#2B2422', .55, grain=.3)
plain('canteen_letters', '#C6CACC', .4, .2, grain=0)
plain('canteen_bench', '#613224', .35, coat=.3, grain=.4)
plain('canteen_edge', '#743A28', .4)
plain('canteen_laminate', '#EEECE6', .16, coat=.5, grain=.05)
plain('canteen_frame', '#1A1A1C', .4, .3)
plain('canteen_cooler_red', '#B01D1B', .3, coat=.4, grain=0)
plain('canteen_appliance', '#ECECEA', .3, coat=.2, grain=.04)
plain('canteen_screen', '#08090B', .08, coat=1.0, grain=0)
plain('canteen_speaker', '#4A3128', .6)
plain('canteen_paper', '#F4F3EE', .8, grain=0)
plain('canteen_chair', '#E9E6DF', .5, grain=0)
plain('canteen_terrazzo_white', '#E6E3DA', .5, grain=.35)
plain('canteen_shelf', '#CDCCC6', .38, .35)
plain('canteen_window_frame', '#97968F', .5, .1)
plain('canteen_pipe', '#D8D5CB', .5)
plain('canteen_bowl', '#A9D6E4', .35, coat=.3, grain=0)
plain('canteen_banner', '#1D2433', .6, grain=0)
plain('canteen_fruit', '#D9B238', .5, grain=.2)
glow('canteen_tube', '#EAF3FF', .25, 5.0)               # tubes in the hall, switched on when it gets dark
glow('canteen_globe', '#FFE9C4', .15, 9.0)


@define('canteen_floor')
def _(g):
    """Polished terrazzo: cream, a black and cream chequer in the middle of the hall, one black row at the south edge."""
    uv = g.uv()
    q = g.xyz(uv)
    s = .885
    fx, fy = g.div(g.sub(q[0], CX-4.5*s), s), g.div(g.sub(q[1], CY-4.5*s), s)
    box = g.mul(g.mul(g.gt(fx, 0), g.lt(fx, 9)), g.mul(g.gt(fy, 0), g.lt(fy, 9)))
    odd = g.m('FLOORED_MODULO', g.add(g.floor(fx), g.floor(fy)), 2)
    black = g.m('MAXIMUM', g.mul(box, g.lt(odd, .5)), g.lt(q[1], .15))
    near = g.step(g.dist(), 13, 3)
    speck = g.noise(uv, 170, 2, .7)
    cream = g.mix(g.mul(g.step(speck, .54, .66), g.lerp(near, .35, .6)), '#C2B6A3', '#97846E')
    dark = g.mix(g.mul(g.step(speck, .6, .7), near), '#1B1C1E', '#55534F')
    c = g.mix(black, cream, dark)
    j = g.m('MAXIMUM', g.lt(g.fract(g.div(g.sub(q[0], CX-4.5*s), s/3)), .012), g.lt(g.fract(g.div(g.sub(q[1], CY-4.5*s), s/3)), .012))
    c = g.mix(g.mul(j, g.lerp(near, .08, .35)), c, '#6E675C')
    worn = g.step(g.noise(uv, .8, 5, .6), .35, .75)
    c = g.mix(g.mul(worn, .16), c, g.mix(1, c, '#9A9184', 'MULTIPLY'))
    g.out(g.bsdf(base=c, rough=g.lerp(worn, .17, .34), coat=.2, coat_rough=.1))
    return '#BDB2A1'


@define('canteen_landing')
def _(g):
    """Dark washed aggregate of the south landing and its steps, with a black strip along every edge."""
    uv = g.uv()
    k = g.noise(uv, 120, 3, .75)
    c = g.mix(g.step(k, .42, .62), '#4B4A4A', '#8B8781')
    c = g.mix(g.mul(g.step(g.noise(uv, .9, 5, .65), .5, .75), .5), c, '#3B3835')
    g.out(g.bsdf(base=c, rough=.72, normal=g.bump(k, .35, .003)))
    return '#6B6966'


@define('canteen_chequer')
def _(g):
    """Two rows of black and white squares on the counter of the north stalls."""
    q = g.xyz(g.uv())
    a, b = g.floor(g.div(q[0], .1)), g.floor(g.div(g.sub(q[1], 2.03), .1))
    odd = g.lt(g.m('FLOORED_MODULO', g.add(a, b), 2), .5)
    near = g.step(g.dist(), 40, 16)
    g.out(g.bsdf(base=g.mix(g.lerp(near, .5, odd), '#E8E6E0', '#1A1B1D'), rough=.3))
    return '#8A8987'


def shutter(name, slots):
    @define(name)
    def _(g):
        q = g.xyz(g.uv())
        s = g.fract(g.div(q[1], .078))
        c = g.mix(g.step(s, .0, .35), '#1B1D1F', '#4C5053')
        if slots:
            k = g.mul(g.lt(g.fract(g.div(q[0], .27)), .56), g.mul(g.gt(s, .3), g.lt(s, .62)))
            c = g.mix(g.mul(k, .8), c, '#A39F92')
        g.out(g.bsdf(base=c, rough=.45, metal=.3, normal=g.bump(g.m('SINE', g.mul(s, math.pi)), .8, .02)))
        return '#3C4043'


shutter('canteen_shutter', False)
shutter('canteen_slotted', True)


@define('canteen_mesh')
def _(g):
    """Expanded metal in front of a dark room."""
    q = g.xyz(g.uv())
    a, b = g.fract(g.div(g.add(q[0], g.mul(q[1], 1.6)), .09)), g.fract(g.div(g.sub(q[0], g.mul(q[1], 1.6)), .09))
    w = g.m('MAXIMUM', g.lt(a, .16), g.lt(b, .16))
    g.out(g.bsdf(base=g.mix(g.lerp(g.step(g.dist(), 26, 8), .3, w), '#0E0F10', '#6E655A'), rough=.7))
    return '#2A2826'


@define('canteen_louvre')
def _(g):
    """Frosted glass louvres of the rooms on floor 2."""
    q = g.xyz(g.uv())
    s = g.fract(g.div(q[1], .098))
    r = g.rand(g.vec(g.floor(g.div(q[1], .098)), g.floor(g.mul(q[0], 1.33)), 3))
    c = g.mix(g.step(s, .0, .3), '#2E3331', g.mix(r, '#5F6764', '#858B86'))
    g.out(g.bsdf(base=c, rough=.22, normal=g.bump(s, .5, .02), emit='#DDE8E0', power=g.mul(g.prop('room_light'), .05)))
    return '#7D8581'


@define('canteen_pane')
def _(g):
    """Dark window seen from outside."""
    q = g.xyz(g.uv())
    n = g.noise(g.vec(q[0], q[1], 1), .6, 2)
    g.out(g.bsdf(base=g.mix(n, '#0C1013', '#2A3135'), rough=.06, ior=1.7, emit='#FFE9C4', power=g.mul(g.prop('lights_on'), g.mul(g.gt(g.rand(g.vec(g.floor(g.div(q[0], 5.0)), 2, 1)), .6), .35))))
    return '#1B2226'


@define('canteen_frosted', **mats.SEE)
def _(g):
    """Pane with a thin film of dust. The mirror part comes from the angle (Schlick), as in mats.clear."""
    n = g.new('ShaderNodeNewGeometry', out=None).outputs
    c = g.m('ABSOLUTE', g.v('DOT_PRODUCT', n['Incoming'], n['Normal']))
    f = g.add(.05, g.mul(g.m('POWER', g.sub(1, c), 5), .75))
    a = g.new('ShaderNodeMixShader', {0: .1, 1: g.new('ShaderNodeBsdfTransparent', {0: '#DCE8E4'}), 2: g.new('ShaderNodeBsdfDiffuse', {0: '#D5DAD6'})})
    g.out(g.new('ShaderNodeMixShader', {0: f, 1: a, 2: g.new('ShaderNodeBsdfGlossy', {'Roughness': .02})}), False)
    return '#B8C4C2'


@define('canteen_skylight')
def _(g):
    """White plastic sheet of the skylight: lets the light in, does not show the sky."""
    q = g.xyz(g.uv())
    bar = g.m('MAXIMUM', g.lt(g.fract(g.div(q[0], .95)), .05), g.lt(g.fract(g.div(q[1], .95)), .05))
    a = g.new('ShaderNodeBsdfTranslucent', {0: '#F4F6F6'})
    e = g.new('ShaderNodeEmission', {'Color': '#F6F9FF', 'Strength': g.mul(g.prop('room_light'), 9)})
    a = g.new('ShaderNodeAddShader', {0: a, 1: e})
    g.out(g.new('ShaderNodeMixShader', {0: g.mul(bar, .9), 1: a, 2: g.new('ShaderNodeBsdfDiffuse', {0: '#6E7478'})}))
    return '#EDF1F2'


@define('canteen_daylight')
def _(g):
    """Opening to the stair tower: daylight from its windows."""
    g.out(g.new('ShaderNodeEmission', {'Color': '#DDEBFA', 'Strength': g.mul(g.prop('room_light'), 7)}))
    return '#DDEBFA'


@define('canteen_deck')
def _(g):
    """Underside of the hall roof: dark profiled sheet."""
    q = g.xyz(g.uv())
    s = g.fract(g.div(q[0], .2))
    c = g.mix(g.step(g.m('ABSOLUTE', g.sub(s, .5)), .1, .32), '#5B534B', '#2E2A27')
    c = g.mix(g.mul(g.noise(g.uv(), 1.1, 5, .6), .5), c, '#6B645A')
    g.out(g.bsdf(base=c, rough=.6, metal=.2))
    return '#4A443E'


def ramp(g, x, colors):
    """Steps of equal width, one per colour."""
    n = g.new('ShaderNodeValToRGB', {0: x}, None)
    cr = n.color_ramp
    cr.interpolation = 'CONSTANT'
    for k, h in enumerate(colors):
        e = cr.elements[k] if k < 2 else cr.elements.new(k/len(colors))
        e.position, e.color = k/len(colors), (*lin(h), 1)
    return n.outputs[0]


# colours of goods in three groups: baked things in clear bags, printed packs, drinks and sauces
BAKED = ('#A8784E', '#CBA77E', '#8C5A3C', '#D9C7A2', '#C08B4A', '#B5655A', '#E3D3B0', '#9A7B45')
PRINTED = ('#B5342A', '#D9B23C', '#E9E5DA', '#3F7F4B', '#CE7430', '#35588C', '#7A4A34', '#A9BFC8')
LIQUID = ('#9C2A1E', '#2B1C16', '#C9873A', '#E8E3D4', '#5D7A3A', '#D9C24A', '#B9D3DC', '#6E2A22')


@define('canteen_goods')
def _(g):
    """Packs, bags, cans and bottles. UV goes from 0 to 1 over every piece, the face attribute rnd picks the colours. The prints
    are invented: a label with a spot and some lines that only look like writing."""
    uv, r = g.xyz(g.uv()), g.attr('rnd')
    x, y = g.fract(uv[0]), uv[1]
    main, label = ramp(g, r, BAKED+PRINTED+LIQUID), ramp(g, g.fract(g.mul(r, 7.31)), ('#EFEBE0', '#E9DFC6', '#C8402F', '#F1EDE4', '#E2B93F', '#EDE7D8', '#2F5B45', '#F0ECE2'))
    near = g.step(g.dist(), 10, 4)
    a, b = g.sub(x, .5), g.mul(g.sub(y, .57), 1.3)
    d = g.add(g.mul(a, a), g.mul(b, b))
    soft = g.gt(uv[0], 5)                                                    # bags: only a round sticker, the rest shows what is inside
    band = g.lerp(soft, g.mul(g.gt(y, .26), g.lt(y, .68)), g.lt(d, .045))
    row = g.floor(g.mul(y, 24))
    ink = g.mul(g.lt(g.fract(g.mul(y, 24)), .5), g.gt(g.noise(g.vec(g.mul(x, 11), g.mul(row, 4.7), g.mul(r, 60)), 1, 1), .5))
    ink = g.mul(g.mul(ink, g.lt(y, .47)), g.mul(near, .75))
    spot = g.lt(d, .012)
    inside = g.noise(g.vec(g.mul(x, 5), g.mul(y, 6), g.mul(r, 90)), 1, 3, .6)
    main = g.mix(g.mul(soft, g.step(inside, .35, .7)), main, g.mix(.45, main, '#F3E6CC'))
    c = g.mix(band, main, g.mix(ink, g.mix(spot, label, main), '#2A2420'))
    c = g.mix(g.mul(g.gt(y, .9), .35), c, '#F2EFE8')
    g.out(g.bsdf(base=c, rough=.32, coat=.3, coat_rough=.15))
    return '#C98A4A'


@define('canteen_food')
def _(g):
    """Heaps of cooked food, colour per tray."""
    r = g.attr('rnd')
    c = ramp(g, r, ('#B5541E', '#8C2F16', '#D9A441', '#5E7A2A', '#C98F5A', '#A33A1C', '#E2D2A8', '#7A4A22'))
    n = g.noise(g.obj(), 55, 4, .7)
    c = g.mix(g.step(n, .35, .7), g.mix(1, c, '#8A6A50', 'MULTIPLY'), g.mix(.25, c, '#F0DCA8'))
    g.out(g.bsdf(base=c, rough=.38, normal=g.bump(n, .8, .01)))
    return '#A8652E'


# ------------------------------------------------------------------ small geometry helpers
def quad(g, axis, v, a0, a1, z0, z1, mat, s):
    """Upright rectangle in the plane x = v or y = v that looks to the side s (+1 or -1)."""
    p = [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]
    if (axis == 'y') == (s > 0):
        p = [p[1], p[0], p[3], p[2]]
    g.face([(v, a, z) if axis == 'x' else (a, v, z) for a, z in p], mat)


def wall(g, axis, v, t, a0, a1, z0, z1, mat, holes=(), back=None, reveal=None, bare=()):
    """Wall from the plane v to v + t with rectangular openings (a0, a1, z0, z1). mat is used on the side of v, back on the other.
    No reveal is made at the places in bare, because the face of a column is already there."""
    a0, a1 = sorted((a0, a1))
    H = [(min(h[0], h[1]), max(h[0], h[1]), h[2], h[3]) for h in holes]
    A = house.cuts([a0, a1]+[min(max(q, a0), a1) for h in H for q in h[:2]])
    Z = house.cuts([z0, z1]+[min(max(q, z0), z1) for h in H for q in h[2:]])
    s = 1 if t < 0 else -1
    for p, q in zip(A, A[1:]):
        for b, c in zip(Z, Z[1:]):
            m, n = (p+q)/2, (b+c)/2
            if any(h[0] < m < h[1] and h[2] < n < h[3] for h in H):
                continue
            quad(g, axis, v, p, q, b, c, mat, s)
            quad(g, axis, v+t, p, q, b, c, back or mat, -s)
    lo, hi = sorted((v, v+t))
    rv = reveal or mat

    def bx(p0, p1, z, up):
        f = [(p0, lo, z), (p1, lo, z), (p1, hi, z), (p0, hi, z)]
        f = f if up else f[::-1]
        g.face(f if axis == 'y' else [(b, a, c) for a, b, c in f][::-1], rv)
    for h in H:
        p, q, b, c = max(h[0], a0), min(h[1], a1), max(h[2], z0), min(h[3], z1)
        if b > z0+1e-4:
            bx(p, q, b, True)
        if c < z1-1e-4:
            bx(p, q, c, False)
        for e, d in ((p, 1), (q, -1)):
            if a0+1e-4 < e < a1-1e-4 and not any(abs(e-k) < .02 for k in bare):
                quad(g, 'y' if axis == 'x' else 'x', e, lo, hi, b, c, rv, d)
    for e, d in ((a0, -1), (a1, 1)):
        quad(g, 'y' if axis == 'x' else 'x', e, lo, hi, z0, z1, mat, d)
    bx(a0, a1, z1, True)


def rim(g, path, w, z0, z1, mat, closed=True, under=True, top=None):
    """Band along a counter-clockwise plan line: outer face on the line, w thick to the inside."""
    inner = kit.inset(path, w) if closed else offset(path, w)
    n = len(path)
    for i in range(n if closed else n-1):
        a, b, c, d = path[i], path[(i+1) % n], inner[(i+1) % n], inner[i]
        g.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat)
        g.face([(*c, z0), (*d, z0), (*d, z1), (*c, z1)], mat)
        g.face([(*a, z1), (*b, z1), (*c, z1), (*d, z1)], top or mat)
        if under:
            g.face([(*d, z0), (*c, z0), (*b, z0), (*a, z0)], mat)
    if not closed:
        a, d = path[0], inner[0]
        g.face([(*d, z0), (*a, z0), (*a, z1), (*d, z1)], mat)
        a, d = path[-1], inner[-1]
        g.face([(*a, z0), (*d, z0), (*d, z1), (*a, z1)], mat)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def flat(g, x0, y0, x1, y1, z, mat, up=True):
    p = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    g.face(p if up else p[::-1], mat)


def frame(g, axis, v, d, a0, a1, z0, z1, w, mat, posts=(), rails=()):
    """Window frame with posts and cross bars, d deep around the plane v."""
    a0, a1 = sorted((a0, a1))

    def bar(p, q, b, c, k=1.0):
        lo, hi = v-d/2*k, v+d/2*k
        g.box(*((lo, p, b, hi, q, c) if axis == 'x' else (p, lo, b, q, hi, c)), mat)
    bar(a0, a0+w, z0, z1)
    bar(a1-w, a1, z0, z1)
    bar(a0+w, a1-w, z0, z0+w)
    bar(a0+w, a1-w, z1-w, z1)
    for p in posts:
        bar(p-w/2, p+w/2, z0+w, z1-w, .8)
    for z in rails:
        bar(a0+w, a1-w, z-w/2, z+w/2, .7)


def rail_line(g, path, z, height, rails, pitch=1.2, r=.025):
    """Stainless railing: strong top bar, thinner bars below, round posts."""
    g.tube([(*p, z+height) for p in path], r, 'steel', 10)
    for k in range(1, rails):
        g.tube([(*p, z+height*k/rails) for p in path], .011, 'steel', 6)
    for a, b in zip(path, path[1:]):
        n = max(1, round(math.dist(a, b)/pitch))
        for i in range(n+1):
            x, y = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n
            g.cyl(x, y, z, z+height, .018, 'steel', 8, cap=False)


# ------------------------------------------------------------------ shell
def structure(D):
    X, Y, o, f1, f2 = D['grid']['x_lines'], D['grid']['y_lines'], D['outside'], D['floor1'], D['floor2']
    F, S2 = 1.25, 5.6
    vx, vy = f2['void']['x'], f2['void']['y']
    px, py = o['platform']['x'], o['platform']['y']
    # floor 1 with its dark painted side
    g = Geo()
    g.box(px[0], py[0], 0, px[1], py[1], F, 'canteen_plinth', 'zZ')
    flat(g, px[0], py[0], px[1], py[1], F, 'canteen_floor')
    g.build('Canteen floor 1', F1)
    # columns
    g = Geo()
    h = .30
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            if i in (2, 3, 4) and j in (2, 3, 4):
                continue
            if (i, j) == (0, 0):                                             # the stair tower stands here
                continue
            upper = i == 1 and j in (2, 3, 4)
            top = 8.56 if upper else 5.18
            if (i, j) == (1, 0):
                g.cyl(x, y, F, 5.18, h, 'canteen_tile', 32, cap=False)
                g.cyl(x, y, F, F+.12, h+.012, 'canteen_plinth', 32)
                continue
            white = j == 5 and 1 <= i <= 5
            g.box(x-h, y-h, F+.12, x+h, y+h, top, 'canteen_white' if white else 'canteen_tile', 'zZ')
            if not (white and 2 <= i <= 4):                                  # the counter of the stalls stands in front of these
                g.box(x-h-.012, y-h-.012, F, x+h+.012, y+h+.012, F+.12, 'canteen_plinth', 'z')
    g.build('Canteen columns', F1)
    # slab of floor 2 with beams on the grid lines
    g = Geo()
    a0, b0, a1, b1 = 76.6, -.57, 110.03, 32.8
    for x0, y0, x1, y1 in ((80.15, b0, a1, 3.3), (a0, 3.3, a1, vy[0]), (a0, vy[1], a1, b1), (a0, vy[0], vx[0], vy[1]), (vx[1], vy[0], a1, vy[1])):
        flat(g, x0, y0, x1, y1, 5.2, 'canteen_ceiling', False)               # nothing south-west of the stair tower
        flat(g, x0, y0, x1, y1, S2, 'canteen_room')

    def beam(axis, v, p, q, zp, zq, top=5.2, w=.15):
        """Beam in the plane axis = v from p to q. Its underside goes from zp to zq, the free ends are thinner than the middle."""
        at = (lambda s, t, z: (s, t, z)) if axis == 'x' else (lambda s, t, z: (t, s, z))
        A, B = [at(v-w, p, zp), at(v-w, q, zq), at(v-w, q, top), at(v-w, p, top)], [at(v+w, p, zp), at(v+w, q, zq), at(v+w, q, top), at(v+w, p, top)]
        on = (Y if axis == 'x' else X)
        ends = [f for f, s in (([A[0], B[0], B[3], A[3]], p), ([A[1], A[2], B[2], B[1]], q)) if s not in on]
        for f in [A[::-1], B, [A[0], A[1], B[1], B[0]]]+ends:
            g.face(f if axis == 'x' else f[::-1], 'canteen_ceiling')
    LOW, EDGE = 4.75, 4.93
    for v in X:                                                              # beams that run north
        south = [(4.6, Y[1], LOW, LOW)] if v < 80 else [(b0, Y[0], EDGE, LOW), (Y[0], Y[1], LOW, LOW)]
        middle = [(Y[1], vy[0]-.15, LOW, EDGE), (vy[1]+.15, Y[5], EDGE, LOW)] if vx[0]+.2 < v < vx[1] else [(Y[1], Y[5], LOW, LOW)]
        for q in south+middle+[(Y[5], Y[6], LOW, LOW), (Y[6], b1, LOW, EDGE)]:
            beam('x', v, *q, w=.12 if v == X[5] else .15)
    for v in Y:                                                              # beams that run east, 3 cm higher
        west = [(81.8, X[1], LOW+.03, LOW+.03)] if v < 2 else [(a0, X[0], EDGE, LOW+.03), (X[0], X[1], LOW+.03, LOW+.03)]
        middle = [(vx[1]+.15, X[5], EDGE, LOW+.03)] if vy[0] < v < vy[1] else [(X[1], X[5], LOW+.03, LOW+.03)]
        for q in west+middle+[(X[5], X[6], LOW+.03, LOW+.03), (X[6], a1, LOW+.03, EDGE)]:
            beam('y', v, *q, w=.12 if v == Y[5] else .15)

    def beams(lines, axis, z0, z1, spans, w=.30, mat='canteen_ceiling'):
        for v in lines:
            for p, q in spans(v):
                g.box(*((v-w/2, p, z0, v+w/2, q, z1) if axis == 'x' else (p, v-w/2, z0, q, v+w/2, z1)), mat, 'Z')
    # ceiling of floor 2: slab, grid beams and the beam ring round the opening
    q = D['roof_inside']['opening']
    ox, oy = q['x'], q['y']
    e = (76.45, -.75, 110.18, 32.95)
    for x0, y0, x1, y1 in ((e[0], e[1], e[2], oy[0]), (e[0], oy[1], e[2], e[3]), (e[0], oy[0], ox[0], oy[1]), (ox[1], oy[0], e[2], oy[1])):
        flat(g, x0, y0, x1, y1, 9.05, 'canteen_ceiling', False)
    ix = lambda v: [(77.3, ox[0]), (ox[1], 103.2)] if oy[0]-.2 < v < oy[1]+.2 else [(77.3, 103.2)]
    iy = lambda v: [(6.3, oy[0]), (oy[1], 26.05)] if ox[0]-.2 < v < ox[1]+.2 else [(6.3, 26.05)]
    beams((83.33, 88.33, 93.33, 98.33), 'x', 8.55, 9.05, iy)
    beams((11.11, 16.11, 21.11), 'y', 8.58, 9.05, ix)
    beams((ox[0]-.15, ox[1]+.15), 'x', 8.55, 9.05, lambda v: [(6.3, 26.05)])
    beams((oy[0]-.15, oy[1]+.15), 'y', 8.58, 9.05, lambda v: [(77.3, 103.2)])
    p = rect(ox[0], oy[0], ox[1], oy[1])
    for a, b in zip(p, p[1:]+p[:1]):                                         # inner side of the opening: white, then slate blue
        g.face([(*b, 8.56), (*a, 8.56), (*a, 9.2), (*b, 9.2)], 'canteen_ceiling')
        g.face([(*b, 9.2), (*a, 9.2), (*a, 10.22), (*b, 10.22)], 'canteen_navy')
    for k in range(4):
        m = matrix(CX, (oy[0]+oy[1])/2, 0, k*math.pi/2)
        d = (ox[1]-ox[0])/2-.03 if k % 2 else (oy[1]-oy[0])/2-.03
        v = Geo()
        for u in (-.86, .06):
            v.box(u, d-.02, 9.27, u+.8, d, 9.82, 'louvre')
            frame(v, 'y', d-.03, .05, u-.03, u+.83, 9.24, 9.85, .04, 'canteen_shelf')
        g.add(v, m)
    g.build('Canteen slabs and beams', F2)
    # white band round floor 2, open where the tower stands
    g = Geo()
    s = o['slab_band']
    (x0, x1), (y0, y1), z = s['x'], s['y'], s['z']
    rim(g, [(80.15, y0), (x1, y0), (x1, y1), (x0, y1), (x0, 3.3)], .18, *z, 'canteen_band', closed=False)
    g.box(78.05, 3.12, z[0], x0, 3.3, z[1], 'canteen_band')
    g.box(79.97, y0, z[0], 80.15, .9, z[1], 'canteen_band')
    g.build('Canteen white band', OUT)


def tower(D):
    t = D['outside']['tower']
    (x, y), r, (z0, z1) = t['centre'], t['radius'], t['z']
    g = Geo()
    c = t['cap']
    R0, R1, h = c['inner'], c['outer'], c['height']                          # broad white ring with a sunk roof inside
    g.cyl(x, y, z0, z1-h, r, 'canteen_tile', 72, cap=False)
    g.cyl(x, y, z1-h, z1, R1, 'canteen_band', 72, cap=False)
    g.cyl(x, y, z1-.35, z1, R0, 'canteen_band', 72, cap=False)
    for z, a, b, up in ((z1-h, r-.05, R1, False), (z1, R0, R1, True)):
        p, q = arc(x, y, a, 0, 360, 72), arc(x, y, b, 0, 360, 72)
        for i in range(72):
            f = [(*p[i], z), (*q[i], z), (*q[i+1], z), (*p[i+1], z)]
            g.face(f if up else f[::-1], 'canteen_band')
    g.face([(*p_, z1-.35) for p_ in arc(x, y, R0, 0, 360, 72)[:-1]], 'roof_deck')
    # small lamp on the south-west side
    a = math.radians(222)
    lx, ly = x+(r+.02)*math.cos(a), y+(r+.02)*math.sin(a)
    g.tube([(lx, ly, 4.62), (lx+.16*math.cos(a), ly+.16*math.sin(a), 4.62)], .035, 'mullion_dark', 10)
    g.cyl(lx+.18*math.cos(a), ly+.18*math.sin(a), 4.50, 4.64, .09, 'garden_light', 16, bottom=True)
    g.build('Canteen stair tower', OUT)


def upper(D):
    """Fins, cross bar and the wall with windows behind them."""
    o = D['outside']
    s, f, u = o['slab_band'], o['fins'], o['upper_wall']
    (x0, x1), (y0, y1) = s['x'], s['y']
    z0, z1 = f['z']
    w, d = f['width']/2, f['depth']
    g, k, gl = Geo(), Geo(), Geo()
    ux, uy = u['x'], u['y']
    wz = u['window']['z']
    ww = u['window']['width']/2
    # fins as positions from the corner, 1 m apart
    W_, S_, N_, E_ = [y1-i for i in range(1, 30)], [x1-i for i in range(1, 30)], [x0+i for i in range(1, 34)], [y1-i for i in range(1, 34)]
    for y in W_+[y1-w-.01]:
        g.box(x0+.04, y-w, z0, x0+.04+d, y+w, z1, 'canteen_fin', 'zZ')
    for y in E_+[y1-w-.01, y0+w+.01]:
        g.box(x1-.04-d, y-w, z0, x1-.04, y+w, z1, 'canteen_fin', 'zZ')
    for x in S_+[x1-w-.01]:
        g.box(x-w, y0+.04, z0, x+w, y0+.04+d, z1, 'canteen_fin', 'zZ')
    for x in N_+[x1-w-.01]:
        g.box(x-w, y1-.04-d, z0, x+w, y1-.04, z1, 'canteen_fin', 'zZ')
    b0, b1 = f['cross_bar']
    q = [(80.4, y0+.36), (x1-.36, y0+.36), (x1-.36, y1-.36), (x0+.36, y1-.36), (x0+.36, 3.9)]
    rim(g, q, .1, b0, b1, 'canteen_fin', closed=False)
    g.build('Canteen fins', OUT)
    # wall with one window between two fins, none beside a column

    def holes(fins, lines):
        out = []
        for a in fins:
            m = a+.5
            if min(abs(m-q) for q in lines) > .45:
                out.append((m-ww, m+ww, wz[0], wz[1]))
        return out
    X, Y = D['grid']['x_lines'], D['grid']['y_lines']
    for axis, v, t, a0, a1, H in (('x', ux[0], .15, 5.6, uy[1], holes([y for y in W_ if 5.6 < y < y1-1.2], Y)), ('x', ux[1], -.15, uy[0], uy[1], holes([y for y in E_ if .6 < y < y1-1.2], Y)),
                                  ('y', uy[0], .15, 82.9, ux[1], holes([x for x in S_ if 83.4 < x < x1-1.2], X)), ('y', uy[1], -.15, ux[0], ux[1], holes([x for x in N_ if x0+.6 < x < x1-1.2], X))):
        wall(k, axis, v, t, a0, a1, 5.6, 9.05, 'canteen_upper', H, 'canteen_ceiling')
        n = -1 if t > 0 else 1
        for h in H:
            quad(gl, axis, v+t*.55, h[0], h[1], h[2], h[3], 'canteen_pane', n)
            frame(gl, axis, v+t*.35, .06, h[0], h[1], h[2], h[3], .04, 'canteen_window_frame')
    k.build('Canteen upper wall', OUT)
    gl.build('Canteen upper windows', OUT)


def roof(D):
    o, ri = D['outside'], D['roof_inside']
    b, rf = o['roof_band'], o['roof']
    (x0, x1), (y0, y1), (z0, z1), cap = b['x'], b['y'], b['z'], b['cap']
    g = Geo()
    p = rect(x0, y0, x1, y1)
    rim(g, p, .2, z0, z1, 'canteen_band', under=False)
    i = kit.inset(p, 1.0)
    for a, c, d, e in zip(p, p[1:]+p[:1], i[1:]+i[:1], i):                    # soffit over the fins
        g.face([(*e, z0), (*d, z0), (*c, z0), (*a, z0)], 'canteen_band')
    rim(g, kit.inset(p, -.05), .34, z1, cap, 'ac_metal')
    # low hipped sheet roof
    hr, sk = rf['hall_roof'], rf['skylight']
    (hx, hy), hh, (ez, tz) = hr['centre'], hr['half'], hr['z']
    q = kit.inset(p, .25)
    top = rect(hx-hh, hy-hh, hx+hh, hy+hh)
    ze, zt = cap-.1, rf['rise_to']
    slopes = []
    for k in range(4):
        a, c, d, e = q[k], q[(k+1) % 4], top[(k+1) % 4], top[k]
        run = abs((e[1]-a[1]) if k % 2 == 0 else (e[0]-a[0]))
        L = math.dist(a, c)
        ua = lambda pt, k=k, a=a: abs(pt[0]-a[0]) if k % 2 == 0 else abs(pt[1]-a[1])
        g.face([(*a, ze), (*c, ze), (*d, zt), (*e, zt)], 'roof', [(0, 0), (L, 0), (ua(d), run), (ua(e), run)])
        slopes.append((k, a, run))
    # hall roof with its skylight
    eav = rect(hx-hh-.2, hy-hh-.2, hx+hh+.2, hy+hh+.2)
    for a, c in zip(top, top[1:]+top[:1]):
        g.face([(*a, zt-.03), (*c, zt-.03), (*c, ez+.06), (*a, ez+.06)], 'canteen_band')
    s = sk['half']
    st = rect(hx-s, hy-s, hx+s, hy+s)
    for k in range(4):
        a, c, d, e = eav[k], eav[(k+1) % 4], st[(k+1) % 4], st[k]
        L = hh*2+.4
        run = hh+.2-s
        g.face([(*a, ez), (*c, ez), (*d, tz), (*e, tz)], 'roof', [(0, 0), (L, 0), (L-run, run), (run, run)])
        g.face([(*a, ez-.1), (*c, ez-.1), (*c, ez), (*a, ez)], 'canteen_band')
        g.face([(*top[k], ez+.02), (*top[(k+1) % 4], ez+.02), (*c, ez-.1), (*a, ez-.1)], 'canteen_band')
    rim(g, st, .1, tz-.05, tz+.18, 'ac_metal')
    g.build('Canteen roof', ROOF)
    g = Geo()
    for a, c in zip(st, st[1:]+st[:1]):
        L = math.dist(a, c)
        g.face([(*a, tz+.17), (*c, tz+.17), (hx, hy, sk['top'])], 'canteen_skylight', [(0, 0), (L, 0), (L/2, L/2)])
    g.build('Canteen skylight', ROOF)
    # solar panels, parallel to the sheet they stand on
    g = Geo()
    rise = zt-ze

    def panel(pt, size):
        g.face(pt, 'solar', [(0, 0), (size[0], 0), size, (0, size[1])])
        low = [(x, y, z-.04) for x, y, z in pt]
        for v in range(4):
            g.face([low[v], low[(v+1) % 4], pt[(v+1) % 4], pt[v]], 'steel_dark')
    for row in rf['solar']['rows']:
        k = 'SENW'.index(row['side'])
        _, a, run = slopes[k]
        far = {0: lambda x, y: y-a[1], 1: lambda x, y: a[0]-x, 2: lambda x, y: a[1]-y, 3: lambda x, y: x-a[0]}[k]
        (xa, xb), (ya, yb) = row['x'], row['y']
        panel([(x, y, ze+rise*far(x, y)/run+.14) for x, y in rect(xa, ya, xb, yb)], (xb-xa, yb-ya))
    q = rf['solar']['hall_roof']                                             # one strip on every side of the raised roof
    for k in range(4):
        pt = [(u, -r, ez+(tz-ez)*(hh+.2-r)/(hh+.2-s)+.12) for u, r in ((-q['half_length'], q['from_centre'][1]), (q['half_length'], q['from_centre'][1]),
                                                                       (q['half_length'], q['from_centre'][0]), (-q['half_length'], q['from_centre'][0]))]
        c, d = round(math.cos(k*math.pi/2)), round(math.sin(k*math.pi/2))
        panel([(hx+x*c-y*d, hy+x*d+y*c, z) for x, y, z in pt], (2*q['half_length'], q['from_centre'][1]-q['from_centre'][0]))
    q = rf['unit']
    g.box(q['x'][0], q['y'][0], cap-.05, q['x'][1], q['y'][1], cap+q['height'], 'canteen_appliance', 'z')
    g.build('Canteen solar panels', ROOF)
    # guard rail with double posts
    g = Geo()
    gr = rf['guard_rail']
    q = kit.inset(p, gr['inset'])
    for h, r in ((gr['z'], .021), (cap+(gr['z']-cap)*.5, .014)):
        g.tube([(*c, h) for c in q], r, 'steel', 6, closed=True)
    for x, y, a, _ in kit.along(q, gr['post_pitch'], .1, True):
        for e in (-.05, .05):
            g.cyl(x+e*math.cos(a), y+e*math.sin(a), cap-.01, gr['z'], .011, 'steel', 5, cap=False)
    g.build('Canteen roof rail', ROOF)
    # what the hall sees: profiled sheet, ribs and purlins, big fan, four globe lamps
    g = Geo()
    ox, oy = ri['opening']['x'], ri['opening']['y']
    base = rect(ox[0], oy[0], ox[1], oy[1])
    s -= .1
    st = rect(hx-s, hy-s, hx+s, hy+s)
    lo, up = 10.2, tz-.08
    for k in range(4):
        a, c, d, e = base[k], base[(k+1) % 4], st[(k+1) % 4], st[k]
        L = math.dist(a, c)
        run = (L-2*s)/2
        g.face([(*c, lo), (*a, lo), (*e, up), (*d, up)], 'canteen_deck', [(L, 0), (0, 0), (run, run), (L-run, run)])
        g.tube([(*a, lo-.05), (*e, up-.09), (hx, hy, sk['top']-.1)], .07, 'canteen_ledge', 4)
        m0, m1 = ((a[0]+c[0])/2, (a[1]+c[1])/2), ((d[0]+e[0])/2, (d[1]+e[1])/2)
        g.tube([(*m0, lo-.05), (*m1, up-.09), (hx, hy, sk['top']-.1)], .06, 'canteen_ledge', 4)
        for t in (.0, .27, .52, .76, 1.0):
            f = lambda u, v: (u[0]+(v[0]-u[0])*t, u[1]+(v[1]-u[1])*t, lo+(up-lo)*t-.07)
            g.tube([f(a, e), f(c, d)], .035, 'canteen_ledge', 4)
    g.build('Canteen hall roof inside', ROOF)
    g = Geo()
    fan = ri['fan']
    z = fan['z']
    g.cyl(0, 0, .2, 12.6-z, .05, 'steel_dark', 10)
    g.cyl(0, 0, -.12, .22, .24, 'paint_blue_grey', 20, bottom=True)
    for i in range(fan['blades']):
        b = Geo()
        r = fan['diameter']/2
        b.face([(.2, -.09, .02), (r, -.07, .02), (r, .07, -.02), (.2, .09, -.02)], 'steel_dark')
        b.face([(.2, .09, -.05), (r, .07, -.05), (r, -.07, -.01), (.2, -.09, -.01)], 'steel_dark')
        g.add(b, matrix(rot=2*math.pi*i/fan['blades']+.35))
    place('Canteen big fan', sharp(g.mesh('Canteen big fan')), ROOF, hx, hy, z)
    g = Geo()
    q = ri['lamps']
    top_ = 10.2+(12.32-10.2)*(7.53-q['offset'])/(7.53-2.75)-.1
    g.cyl(0, 0, .22, top_-q['z'], .012, 'steel_dark', 6)
    g.cyl(0, 0, .12, .26, .07, 'steel_dark', 14)
    ball = [(.2*math.cos(math.radians(t)), .2*math.sin(math.radians(t))) for t in range(-90, 61, 15)]
    for (r0, h0), (r1, h1) in zip(ball, ball[1:]):
        g.cyl(0, 0, h0, h1, r0, 'canteen_globe', 18, r1, cap=False)
    m = g.mesh('Canteen globe lamp')
    for i, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        place(f'Canteen globe lamp {i+1}', m, ROOF, hx+a*q['offset'], hy+b*q['offset'], q['z'])


def steps(D):
    o = D['outside']
    g = Geo()
    s = o['west_steps']
    x, (y0, y1), n, h, t = s['x'], s['y'], s['risers'], s['riser'], s['tread']
    for k in range(1, n):
        g.box(x-t*k, y0-t*k, 0, x+.02, y1+t*k, 1.25-h*k, 'canteen_step', 'zX')
    r = o['west_ramp']
    (a, b), (c, d), (zt, zl) = r['x'], r['y'], r['z']
    p = [(a, c, zt), (b, c, zt), (b, d, zl), (a, d, zl)]
    g.face([p[0], p[1], p[2], p[3]], 'canteen_ramp', [(q[0], q[1]) for q in p])
    g.face([(a, d, 0), (a, c, 0), p[0], p[3]], 'canteen_plinth')
    g.face([(b, d, 0), (a, d, 0), p[3], p[2]], 'canteen_plinth')
    g.face([(a, c, 0), (b, c, 0), p[1], p[0]], 'canteen_plinth')
    g.build('Canteen west steps', OUT)
    g = Geo()
    q, s = o['south_landing'], o['south_steps']
    (a, b), (c, d), z = q['x'], q['y'], q['z']
    g.box(a, c, 0, b, d+.02, z, 'canteen_landing', 'zY')
    for k in range(1, s['risers']):
        e = s['tread']*k
        g.box(a-e, c-e, 0, b+e, d+.02, z-s['riser']*k, 'canteen_landing', 'zY')
    g.build('Canteen south steps', OUT)
    g = Geo()
    rl = o['railing']
    for line in rl['lines']:
        rail_line(g, [tuple(p) for p in line], 1.25, rl['height'], rl['rails'])
    g.build('Canteen railing', OUT)


def sign(D, text):
    s = D['outside']['sign']
    x, (y0, y1), (z0, z1) = s['x'], s['y'], s['z']
    g = Geo()
    w, pitch = s['slat']
    n = int((y1-y0)/pitch)
    for i in range(n+1):
        y = y0+(y1-y0)*i/n
        g.box(x-.03, y-w/2, z0, x+.03, y+w/2, z1, 'canteen_slat', 'X')
    for z in (z0+.12, z0+1.2, z0+2.25, z1-.2):
        g.box(x+.03, y0, z, x+.09, y1, z+.1, 'canteen_slat')
    g.box(x+.25, y0-.02, .3, x+.4, y1, 4.93, 'canteen_white')                 # wall behind the slats
    g.box(x+.12, y0, z0, x+.15, y1-.03, 4.88, 'canteen_plinth')               # looks black between the slats
    g.box(x-.02, y0-.2, 1.25, x+.62, y0-.04, 4.93, 'canteen_white')
    g.box(x-.1, y0-.04, 1.2, x+.36, y1+.05, z0-.02, 'canteen_plinth')
    g.build('Canteen sign wall', OUT)
    l = s['letters']
    a, b = l['y']
    text('Canteen sign letters', s['text'], 'canteen_letters', (x-.10, (a+b)/2, l['z']), (math.pi/2, 0, -math.pi/2), b-a, l['height'], OUT, extrude=.02, font='Kanit-Medium.ttf')
    house.logo('Canteen sign logo', (x-.12, s['logo']['y'], s['logo']['z']), s['logo']['height'], -90, OUT, .05)


# ------------------------------------------------------------------ rooms of floor 1
def glass_units(g, gl, axis, v, units, z0, z1, rail, mat='glass_clear', w=.055, post='mullion'):
    for a, b in units:
        a, b = sorted((a, b))
        frame(g, axis, v, .09, a, b, z0, z1, w, post, posts=[(a+b)/2], rails=[rail])
        quad(gl, axis, v, a+w, b-w, z0+w, z1-w, mat, -1)


def ground_floor(D):
    F, f1, o = 1.25, D['floor1'], D['outside']
    top = 5.19
    g, fr, gl = Geo(), Geo(), Geo()
    # north wall of the hall with the stall openings, blue door and louvres
    ny, h = f1['north_wall']['y'], f1['stall_heights']
    ho, hh = h['north']['opening'], h['north']['header']
    st = [s for s in f1['stalls'] if s['id'][0] == 'N']
    bd = f1['blue_door']
    H = [(s['x'][0], s['x'][1], h['north']['counter'], hh[1]) for s in st]
    H += [(*bd['x'], F-.01, bd['z'][1])]+[(a, b, c, d) for a, b, c, d in f1['nw_wall']['louvres']]
    wall(g, 'y', ny, .15, 78.33, 103.33, F, top, 'canteen_white', H, 'canteen_room')
    for a, b, c, d in f1['nw_wall']['louvres']:
        frame(fr, 'y', ny+.03, .1, a, b, c, d, .05, 'mullion')
        for k in range(int((d-c-.1)/.11)):
            z = c+.07+k*.11
            fr.face([(a+.05, ny+.0, z), (b-.05, ny+.0, z), (b-.05, ny+.07, z+.08), (a+.05, ny+.07, z+.08)], 'mullion')
        quad(fr, 'y', ny+.12, a, b, c, d, 'canteen_pane', -1)
    x0, x1 = bd['x']
    l0, l1 = bd['leaf']
    fr.box(x0, ny-.02, F, x0+.06, ny+.12, bd['z'][1], 'canteen_door')
    fr.box(x1-.06, ny-.02, F, x1, ny+.12, bd['z'][1], 'canteen_door')
    fr.box(x0+.06, ny-.0, 3.2, x1-.06, ny+.08, bd['z'][1]-.005, 'canteen_door')
    fr.box(x0+.06, ny+.01, F, l0, ny+.07, 3.2, 'canteen_appliance')
    fr.box(l1+.0, ny-.0, F, l1+.05, ny+.62, 3.2, 'canteen_door')              # leaf stands open to the back
    fr.box(x0+.1, ny-.035, 2.6, x0+.4, ny-.005, 3.05, 'canteen_banner')
    fr.box(x0-.02, 26.75, F, x1+.3, 26.8, 3.6, 'canteen_header_orange')       # curtain in the dim room behind
    # east wall: glass room in the north, four stalls in the south
    ex, he = f1['east_wall']['x'], h['east']
    ge = f1['glass_east']
    st = [s for s in f1['stalls'] if s['id'][0] == 'E']
    H = [(a, b, F-.01, ge['z'][1]) for a, b in ge['units']]+[(*s['y'], he['counter'], he['header'][1]) for s in st]
    wall(g, 'x', ex, .15, 1.11, ny, F, top, 'canteen_white', H, 'canteen_room', bare=[y+k for y in D['grid']['y_lines'] for k in (-.3, .3)])
    glass_units(fr, gl, 'x', ex+.05, ge['units'], F, ge['z'][1], ge['rail'], 'canteen_frosted', post='canteen_shelf')
    # west glass room
    gw, ww = f1['glass_west'], o['west_windows']
    wx = gw['x']
    wall(g, 'x', wx-.06, .12, 6.11, 16.11, F, top, 'canteen_white', [(a, b, F-.01, gw['z'][1]) for a, b in gw['units']])
    glass_units(fr, gl, 'x', wx, gw['units'], F, gw['z'][1], gw['rail'], post='canteen_shelf')
    U = []
    for a, b in ww['bays']:
        m = (a+b)/2
        U += [(a+.02, m-.06), (m+.06, b-.02)]
    wall(g, 'x', ww['x']-.06, .12, 6.11, 16.11, F, top, 'canteen_white', [(a, b, F-.01, ww['z'][1]) for a, b in U])
    glass_units(fr, gl, 'x', ww['x'], U, F, ww['z'][1], ww['rail'])
    U = [(78.7, 80.9), (81.0, 82.98)]
    wall(g, 'y', 16.05, .12, 78.63, 83.03, F, top, 'canteen_white', [(a, b, F-.01, 3.6) for a, b in U])
    glass_units(fr, gl, 'y', 16.11, U, F, 3.6, 2.0, post='canteen_shelf')
    wall(g, 'y', 6.05, .12, 78.33, 83.33, F, top, 'canteen_white')
    # foot of the stair tower: dark opening with a mesh panel above
    td = f1['tower_door']
    a, b = td['y']
    fr.box(83.2, a-.06, F, 83.34, a, 4.9, 'canteen_ledge')
    fr.box(83.2, b, F, 83.34, b+.06, 4.9, 'canteen_ledge')
    fr.box(83.2, a, td['panel'][1], 83.32, b, 4.9, 'canteen_header')
    quad(fr, 'x', 83.28, a, b, td['panel'][0], td['panel'][1], 'canteen_mesh', 1)
    fr.box(83.2, a, td['panel'][0]-.06, 83.34, b, td['panel'][0], 'canteen_ledge')
    g.box(83.03, 1.41, F, 83.30, a-.06, top, 'canteen_white', 'zZ')
    g.box(83.03, b+.06, F, 83.30, 5.81, top, 'canteen_white', 'zZ')
    quad(fr, 'x', 82.9, a-.1, b+.1, F, 3.6, 'slot_dark', 1)
    for k, (y, d, z) in enumerate(((3.75, .6, .75), (4.45, .7, .45), (5.2, .45, 1.1))):   # stored furniture
        fr.box(82.95, y, F, 83.18, y+d, F+z, ('canteen_bench', 'canteen_header', 'canteen_ledge')[k])
    # outer walls of the kitchens
    nw, ew = o['north_wall'], o['east_wall']['x']
    y, sill = nw['y'], nw['sill']
    X, Y = D['grid']['x_lines'], D['grid']['y_lines']
    H = [(x+.45+2.1*k, x+.45+2.1*k+1.85, sill, 3.25) for x in X[1:-1] for k in (0, 1)]
    wall(g, 'y', y, -.15, 78.1, ew, .1, 4.95, 'canteen_white', H, 'canteen_wall_tile')
    g.box(78.05, y, .1, ew+.05, y+.05, sill-.03, 'canteen_back')
    for a, b, c, d in H:
        frame(fr, 'y', y-.06, .07, a, b, c, d, .05, 'mullion', posts=[(a+b)/2])
        quad(gl, 'y', y-.06, a+.05, b-.05, c+.05, d-.05, 'canteen_frosted', 1)
    H = [(y0+.5, y0+4.5, 2.35, 3.35) for y0 in Y[2:-2]]+[(1.6, 5.6, 2.1, 3.5), (6.6, 10.6, 2.1, 3.3)]
    wall(g, 'x', ew, -.15, 1.11, y, .1, 4.95, 'canteen_white', H, 'canteen_white')
    for a, b, c, d in H:
        frame(fr, 'x', ew-.06, .07, a, b, c, d, .05, 'mullion', posts=[a+(b-a)*k/4 for k in (1, 2, 3)])
        quad(gl, 'x', ew-.06, a+.05, b-.05, c+.05, d-.05, 'glass_clear', 1)
    H = [(103.75, 107.9, 2.1, 3.5)]
    wall(g, 'y', 1.05, .12, 103.63, ew, F, top, 'canteen_white', H, 'canteen_room')
    frame(fr, 'y', 1.11, .07, 103.75, 107.9, 2.1, 3.5, .05, 'mullion', posts=(104.8, 105.85, 106.9))
    quad(gl, 'y', 1.11, 103.8, 107.85, 2.15, 3.45, 'glass_clear', -1)
    wall(g, 'x', 78.25, .12, 26.11, y, F, 4.95, 'canteen_white')
    for a, b, c, d in ((103.33, 11.05, ew-.1, 11.17), (103.33, 26.05, ew-.1, 26.17), (103.33, 5.99, ew-.1, 6.05)):
        g.box(a, b, F, c, d, top, 'canteen_room', 'zZ')
    g.build('Canteen walls floor 1', F1)
    fr.build('Canteen frames floor 1', F1)
    gl.build('Canteen glass floor 1', F1).visible_shadow = False


# ------------------------------------------------------------------ stalls
def tone(kind):
    """Number for the attribute rnd: 0 baked, 1 printed, 2 drinks and sauces."""
    return (kind+R.random()*.999)/3


def turned(g, u, v, z, prof, mat, n=10):
    """Round body from pairs (radius, height). UV: twice round the body, 0 to 1 upwards."""
    H = max(h for _, h in prof) or 1
    A = [(math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n)) for i in range(n+1)]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for i in range(n):
            (a, b), (c, d) = A[i], A[i+1]
            p = [((u+r0*a, v+r0*b, z+h0), (2*i/n, h0/H)), ((u+r0*c, v+r0*d, z+h0), (2*(i+1)/n, h0/H)),
                 ((u+r1*c, v+r1*d, z+h1), (2*(i+1)/n, h1/H)), ((u+r1*a, v+r1*b, z+h1), (2*i/n, h1/H))]
            p = p[:3] if r1 < 1e-5 else p[1:] if r0 < 1e-5 else p
            g.face([q[0] for q in p], mat, [q[1] for q in p], True)


def bottle(g, u, v, z, h=.24, r=.033, t=None, n=8):
    g.rnd = tone(2) if t is None else t
    turned(g, u, v, z, [(r*.94, 0), (r, .02*h), (r, .60*h), (r*.9, .68*h), (r*.42, .84*h), (r*.38, .9*h)], 'canteen_goods', n)
    g.rnd = None
    turned(g, u, v, z+.9*h, [(r*.46, 0), (r*.46, .1*h), (0, .1*h)], ('canteen_paper', 'paint_red', 'canteen_ledge')[int(R.random()*2.99)], n)


def can(g, u, v, z, h, r, t, n=10):
    g.rnd = t
    turned(g, u, v, z, [(r*.9, 0), (r, .05*h), (r, .93*h), (r*.88, h)], 'canteen_goods', n)
    g.rnd = None
    turned(g, u, v, z+h-.003, [(r*.88, 0), (0, 0)], 'canteen_shelf', n)


def carton(g, u, v, z, w, d, h, t):
    """Printed box: front, sides and top."""
    g.rnd = t
    P = lambda a, b, c: (u+a*w, v+b*d, z+c*h)
    for q in ([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)], [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]):
        g.face([P(*k) for k in q], 'canteen_goods', [(0, 0), (1, 0), (1, 1), (0, 1)])
    g.rnd = None


def bag(g, u, v, z, w, h, t, lean=.0):
    """Pillow bag with a crimped top, leans back a little."""
    g.rnd = t
    C = ((0, 0), (.16, .8), (.5, 1), (.84, .8), (1, 0))
    K = ((0, .1, .96), (.14, .75, 1), (.45, 1, .97), (.78, .7, .98), (.9, .1, 1), (1, .08, 1))
    dent = [R.uniform(.85, 1.1) for _ in range(30)]
    P = lambda i, j: (u+w*(.5+(C[i][0]-.5)*K[j][2]), v-.17*w*(C[i][1]*K[j][1])*dent[i*6+j]+lean*h*K[j][0], z+h*K[j][0])
    for i in range(4):
        for j in range(5):
            g.face([P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)], 'canteen_goods', [(10+C[a][0], K[b][0]) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))], j < 4)
    g.rnd = None


SIZE = {'bottle': (.072, .24), 'sauce': (.062, .19), 'can': (.068, .122), 'carton': (.075, .15), 'box': (.13, .17), 'bag': (.145, .2), 'jar': (.085, .13)}


def shelf_row(g, u0, u1, v, z, high, kinds, group=1, gap=.03):
    """Goods as on a shop shelf: a few of the same side by side, then the next product."""
    u = u0
    while u < u1-.05:
        k = R.choice(kinds)
        w, h = (q*R.uniform(.88, 1.14) for q in SIZE[k])
        h, t = min(h, high), tone(2 if k in ('bottle', 'sauce') else group)
        for _ in range(R.choice((2, 3, 3, 4))):
            if u+w > u1:                                                     # full
                return
            m = u+w/2
            if k in ('bottle', 'sauce'):
                bottle(g, m, v+.04, z, h, w*.46, t)
            elif k in ('can', 'jar'):
                can(g, m, v+.04, z, h, w*.47, t)
            elif k == 'bag':
                bag(g, u, v+.05, z, w, h, t, .12)
            else:
                carton(g, u+.004, v, z, w-.008, .09, h, t)
            u += w
        u += R.uniform(0, gap)


def wires(g, u, v, z, w, d, h, step=.07, r=.0026):
    """Open wire basket."""
    m = 'canteen_shelf'
    for k in (0, .5, 1):
        q = .012*(1-k)
        g.tube([(u+q, v+q, z+h*k), (u+w-q, v+q, z+h*k), (u+w-q, v+d-q, z+h*k), (u+q, v+d-q, z+h*k)], r*1.4, m, 4, closed=True)
    n = max(1, round(w/step))
    for i in range(n+1):
        a = u+.01+(w-.02)*i/n
        g.tube([(a, v, z+h), (a, v+.012, z), (a, v+d-.012, z), (a, v+d, z+h)], r, m, 3, caps=False)


def pump(g, u, v, z, body='canteen_paper'):
    """Syrup bottle with a pump head."""
    turned(g, u, v, z, [(.036, 0), (.038, .01), (.038, .17), (.014, .205), (.014, .225), (0, .225)], body, 12)
    g.tube([(u, v, z+.22), (u, v, z+.285), (u-.0, v-.05, z+.28)], .005, 'canteen_ledge', 6)
    g.cyl(u, v, z+.272, z+.292, .012, 'canteen_ledge', 8)


def cups(g, u, v, z, n, mat='canteen_paper', r=.043):
    """Stack of cups, upside down."""
    turned(g, u, v, z, [q for i in range(n) for q in ((r, i*.022), (r*.97, i*.022+.02))]+[(r*.72, n*.022+.07), (0, n*.022+.07)], mat, 12)


def plates(g, u, v, z, n=9, r=.115, mat='canteen_paper'):
    turned(g, u, v, z, [q for i in range(n) for q in ((r*.62, i*.012), (r, i*.012+.009))]+[(r*.9, n*.012), (r*.55, n*.012-.008), (0, n*.012-.008)], mat, 18)


def pot(g, u, v, z, r=.17, h=.2, lid=True, mat='steel'):
    turned(g, u, v, z, [(r*.93, 0), (r, .012), (r, h), (r*1.05, h+.004)]+([(r*.8, h+.035), (r*.2, h+.055), (0, h+.055)] if lid else [(r*.96, h), (r*.94, h*.62), (0, h*.62)]), mat, 20)
    for s in (-1, 1):
        g.tube([(u+s*r, v-.04, z+h*.75), (u+s*(r+.045), v-.03, z+h*.77), (u+s*(r+.045), v+.03, z+h*.77), (u+s*r, v+.04, z+h*.75)], .006, mat, 6)
    if lid:
        g.cyl(u, v, z+h+.05, z+h+.085, .018, 'canteen_ledge', 10)


def heap(g, u, v, z, w, d, h):
    """Food in a tray: a low uneven mound."""
    g.rnd = tone(0)*3*.999
    n, m = 7, 5
    H = [[z+h*(1-(2*i/n-1)**4)*(1-(2*j/m-1)**4)*R.uniform(.7, 1.05) for j in range(m+1)] for i in range(n+1)]
    P = lambda i, j: (u+w*i/n, v+d*j/m, H[i][j])
    for i in range(n):
        for j in range(m):
            g.face([P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)], 'canteen_food', None, True)
    g.rnd = None


def tray(g, u, v, z, w, d, h=.05, fill=True):
    """Steel food pan."""
    m = 'steel'
    g.box(u, v, z, u+w, v+d, z+.006, m)
    for a, b, c, e in ((u, v, u+w, v+.008), (u, v+d-.008, u+w, v+d), (u, v+.008, u+.008, v+d-.008), (u+w-.008, v+.008, u+w, v+d-.008)):
        g.box(a, b, z+.006, c, e, z+h, m)
    if fill:
        heap(g, u+.01, v+.01, z+h*.55, w-.02, d-.02, h*1.1)


def cabinet(g, gl, u, v, z, w=.95, d=.45, h=.66, levels=2):
    """Glass food cabinet with steel edges, a lamp and pans with food."""
    m, e = 'canteen_shelf', .022
    g.box(u, v, z, u+w, v+d, z+.05, m)
    g.box(u-.01, v-.01, z+h-.05, u+w+.01, v+d+.01, z+h, m)
    for a in (u, u+w-e):
        for b in (v, v+d-e):
            g.box(a, b, z+.05, a+e, b+e, z+h-.05, m, 'zZ')
    g.box(u+.06, v+.05, z+h-.08, u+w-.06, v+.085, z+h-.052, 'tube_light')
    quad(gl, 'y', v+.006, u+e, u+w-e, z+.05, z+h-.05, 'glass_clear', -1)
    for a in (u+.006, u+w-.006):
        quad(gl, 'x', a, v+e, v+d-e, z+.05, z+h-.05, 'glass_clear', 1)
    for k in range(levels):
        s = z+.05+k*(h-.14)/levels
        if k:
            g.box(u+e, v+.03, s-.01, u+w-e, v+d-.02, s, m)
        n = max(2, round((w-.08)/.29))
        for i in range(n):
            tray(g, u+.035+i*(w-.07)/n, v+.06, s, (w-.07)/n-.02, d-.13)


def rack(g, u, v, z, w, d, h, n, group=0, kinds=('bag',)):
    """Wire rack with goods on every shelf."""
    m = 'canteen_shelf'
    for a in (u, u+w):
        for b in (v, v+d):
            g.tube([(a, b, z), (a, b, z+h)], .007, m, 6)
    for k in range(n):
        s = z+.04+k*(h-.1)/max(1, n-1)*.98
        for b in [v+d*i/5 for i in range(6)]:
            g.tube([(u, b, s), (u+w, b, s)], .003, m, 3, caps=False)
        g.tube([(u, v, s+.06), (u+w, v, s+.06)], .004, m, 4, caps=False)
        if k < n-1 or n == 1:
            shelf_row(g, u+.02, u+w-.02, v+.05, s+.004, (h-.1)/n-.04, kinds, group)


def coffee(g, u, v, z):
    """Espresso machine and grinder, plain dark cases."""
    m, s = 'canteen_ledge', 'steel'
    g.box(u, v+.12, z+.04, u+.58, v+.5, z+.44, m)
    g.box(u, v, z+.3, u+.58, v+.12, z+.44, s)
    g.box(u, v-.02, z+.02, u+.58, v+.12, z+.06, s)
    for a in (u+.17, u+.41):
        g.cyl(a, v+.06, z+.235, z+.3, .034, s, 14, bottom=True)
        g.tube([(a, v+.03, z+.25), (a, v-.1, z+.24)], .011, m, 8)
        turned(g, a, v+.05, z+.06, [(.022, 0), (.036, .05), (.036, .055), (0, .012)], 'canteen_paper', 12)
    for i in range(5):
        turned(g, u+.08+i*.1, v+.32, z+.44, [(.03, 0), (.04, .055), (.036, .055), (0, .01)], 'canteen_paper', 10)
    a = u+.74
    g.box(a-.08, v+.12, z, a+.08, v+.4, z+.3, m)
    turned(g, a, v+.25, z+.3, [(.05, 0), (.085, .14), (.085, .19), (.06, .2), (0, .2)], 'glass_dark', 14)
    g.tube([(a, v+.12, z+.2), (a, v+.02, z+.17)], .016, s, 8)


def kitchen(g, gl, u0, u1, v, z):
    """Cooking line at the back wall: steel table, burners with wok and pot, hood with a lamp, spice shelf, ladles on a rail."""
    s = 'steel'
    g.box(u0, v-.62, z+.78, u1, v, z+.82, s)
    g.box(u0+.02, v-.58, z+.18, u1-.02, v-.02, z+.2, s)
    for a in (u0+.03, u1-.07):
        g.box(a, v-.6, z, a+.04, v-.56, z+.78, s, 'zZ')
    m = u0+(u1-u0)*.32
    g.box(m-.42, v-.55, z+.82, m+.42, v-.1, z+.92, 'steel_dark')
    for a in (m-.21, m+.21):
        g.cyl(a, v-.32, z+.92, z+.945, .1, 'canteen_ledge', 16)
    turned(g, m-.21, v-.32, z+.95, [(.05, 0), (.15, .045), (.205, .115), (.2, .117), (.14, .055), (0, .02)], 'steel_dark', 22)
    g.tube([(m-.21, v-.5, z+1.06), (m-.21, v-.74, z+1.12)], .013, 'canteen_ledge', 8)
    pot(g, m+.21, v-.32, z+.945, .14, .2)
    a, b, c = m-.55, m+.55, z+2.05
    g.face([(a, v-.72, c), (b, v-.72, c), (b-.25, v-.3, c+.38), (a+.25, v-.3, c+.38)], s)
    g.face([(a, v, c), (a, v-.72, c), (a+.25, v-.3, c+.38), (a+.25, v, c+.38)], s)
    g.face([(b, v-.72, c), (b, v, c), (b-.25, v, c+.38), (b-.25, v-.3, c+.38)], s)
    g.face([(a, v-.72, c), (a, v, c), (b, v, c), (b, v-.72, c)], 'steel_dark')
    g.box(a+.25, v-.3, c+.38, b-.25, v, z+2.7, s)
    g.box(m-.2, v-.45, c-.05, m+.2, v-.38, c-.02, 'tube_light')
    for i in range(3):
        a = m+.62+i*.14
        g.tube([(a, v-.03, z+1.62), (a, v-.05, z+1.25)], .006, s, 6)
        turned(g, a, v-.06, z+1.2, [(0, 0), (.035, .015), (.045, .04)], s, 12)
    g.tube([(m+.55, v-.03, z+1.62), (m+1.0, v-.03, z+1.62)], .008, s, 6)
    if u1-m > .75:
        g.box(m+.55, v-.22, z+1.78, u1, v, z+1.8, 'canteen_shelf')
        shelf_row(g, m+.58, u1-.03, v-.18, z+1.8, .22, ('sauce', 'jar', 'jar', 'bottle'), 2)
    a = u1-.24
    turned(g, a, v-.3, z+.82, [(.15, 0), (.165, .03), (.165, .2), (.15, .235), (.05, .265), (0, .265)], 'canteen_appliance', 20)    # rice cooker
    g.cyl(a, v-.3, z+1.085, z+1.11, .02, 'canteen_ledge', 10)


def caddy(g, u, v, z):
    """Tray with sauce bottles and a cup of cutlery for the guests."""
    g.box(u, v, z, u+.32, v+.17, z+.012, 'canteen_cooler_red')
    for a, b, c, d in ((u, v, u+.32, v+.008), (u, v+.162, u+.32, v+.17), (u, v, u+.008, v+.17), (u+.312, v, u+.32, v+.17)):
        g.box(a, b, z+.012, c, d, z+.05, 'canteen_cooler_red')
    for i, k in enumerate((.67, .72, .79, .88)):
        bottle(g, u+.045+i*.052, v+.055+.05*(i % 2), z+.012, .17, .023, k)
    turned(g, u+.27, v+.085, z+.012, [(.03, 0), (.035, .1), (.033, .1), (0, .02)], 'canteen_shelf', 12)
    for i in range(6):
        g.tube([(u+.262+.004*i, v+.08+.003*i, z+.03), (u+.245+.011*i, v+.06+.012*i, z+.2)], .003, 'steel', 4)


def fridge(g, gl, u, v, z, w, d, h, body, head=None):
    """Upright cooler with a real inside: lit shelves with bottles behind a glass door that looks to -v."""
    t, zb, zt = .035, z+.2, z+h-(.26 if head else .05)
    g.box(u, v, z, u+w, v+d, zb, body, 'z')
    g.box(u, v, zt, u+w, v+d, z+h, head or body)
    for a in (u, u+w-t):
        g.box(a, v, zb, a+t, v+d, zt, body, 'zZ')
    g.box(u+t, v+d-t, zb, u+w-t, v+d, zt, 'canteen_appliance', 'zZ')
    g.box(u+t+.004, v+.05, zb+.05, u+t+.03, v+.075, zt-.05, 'tube_light')
    k = zb+.03
    while k+.25 < zt:
        g.box(u+t, v+.09, k-.012, u+w-t, v+d-t, k, 'canteen_shelf')
        for b in (.12, .24):
            shelf_row(g, u+t+.03, u+w-t-.01, v+b, k, .235, ('bottle', 'bottle', 'can', 'carton'), 1, .0)
        k += .29
    frame(g, 'y', v-.02, .035, u, u+w, zb, zt, .045, body)
    quad(gl, 'y', v-.02, u+.045, u+w-.045, zb+.045, zt-.045, 'glass_clear', -1)
    g.tube([(u+w-.06, v-.05, zb+.5), (u+w-.06, v-.085, zb+.53), (u+w-.06, v-.085, zb+.87), (u+w-.06, v-.05, zb+.9)], .009, 'steel', 6)


def stall(g, goods, gl, s, u0, u1, H, side, deep):
    """One stall in its own frame: u to the right as the guest sees it, v into the wall (0 = face of the wall), z up.
    What stands in it goes to `goods`, panes go to `gl`."""
    hd, op, c = H['header'], H['opening'], H['counter']
    w = u1-u0
    g.box(u0, -.03, hd[0], u1, .09, hd[1]-.004, 'canteen_header_orange' if s['header'] == 'orange' else 'canteen_header' if side == 'N' else 'canteen_header_grey')
    if s['header'] == 'orange':                                              # small dark plate, its writing cannot be read
        g.box((u0+u1)/2-.24, -.062, hd[0]+.13, (u0+u1)/2+.2, -.031, hd[1]-.05, 'canteen_plate')
    for a, b in ((u0, u0+.05), (u1-.05, u1)):
        g.box(a, -.01, c+.02, b, .12, hd[0], 'canteen_ledge')
    if s['state'] != 'open':
        quad(g, 'y', .07, u0+.05, u1-.05, op[0]-.02, hd[0], 'canteen_shutter' if s['state'] == 'shutter' else 'canteen_slotted', -1)
        g.box(u0+.05, .02, op[0]-.02, u1-.05, .1, op[0]+.06, 'canteen_ledge')
        return
    # room behind the counter
    d, z, t = deep, 1.25, 3.95
    m = 'canteen_room'
    if side == 'N':
        quad(g, 'y', d, u0-.1, u1+.1, z, t, 'canteen_wall_tile', -1)
        quad(g, 'x', u1+.03, .15, d, z, t, m, -1)
    quad(g, 'x', u0-.03, .15, d, z, t, m, 1)
    flat(g, u0-.1, .15, u1+.1, d, t, 'canteen_ceiling', False)
    g.box(u0, .15, c-.06, u1, .75, c, 'canteen_shelf')
    n = 4 if s['goods'] == 'drinks' else 2 if s['goods'] == 'packs' else 1
    L = (w-.3)/n
    for i in range(n):
        g.box(u0+.15+i*L, .10, hd[0]-.05, u0+.15+(i+1)*L-.04, .14, hd[0]-.015, 'tube_light')
    g = goods
    if s['goods'] == 'drinks':                                               # baskets with bakery, coffee machine, syrups, cups, rack
        for i, k in enumerate((.02, .66, 1.42)):
            a, q = u0+k, (.6, .66, .52)[i]
            wires(g, a, -.45, c+.004, q, .36, .13)
            for b in (-.30, -.17):
                x = a+.02
                while x < a+q-.13:
                    bag(g, x, b, c+.012, .125, R.uniform(.13, .19), tone(0 if R.random() < .75 else 1), .35)
                    x += .118
        for i in range(5):                                                   # bananas
            a = u0+1.3+i*.022
            g.tube([(a, -.4+.01*i, c+.03), (a+.01, -.33, c+.085), (a, -.25-.006*i, c+.1)], .016, 'canteen_fruit', 7)
        coffee(g, u0+.42, .2, c)
        for i in range(5):
            pump(g, u0+1.04+i*.085, .2, c)
        for i, k in enumerate((9, 13, 7, 16)):
            cups(g, u0+1.06+i*.1, .42, c, k)
        for i in range(3):
            cups(g, u0+1.52+i*.1, .3, c, 4+i, 'canteen_bowl')
        turned(g, u0+.24, .4, c, [(.09, 0), (.09, .13), (.06, .15), (.085, .36), (.085, .38), (0, .38)], 'canteen_shelf', 14)
        rack(g, u1-.52, .28, c, .46, .3, .86, 4, 0, ('bag', 'bag', 'box'))
        g.box(u0+.1, d-.5, z, u1-.1, d-.04, 2.1, 'canteen_shelf')
        shelf_row(g, u0+.15, u1-.15, d-.42, 2.1, .3, ('bottle', 'jar', 'bottle', 'can'), 2)
        for k in (2.62, 3.05):
            g.box(u0+.3, d-.28, k, u1-.3, d-.02, k+.02, 'canteen_shelf')
            shelf_row(g, u0+.33, u1-.33, d-.22, k+.02, .26, ('bottle', 'carton', 'jar', 'box'), 1)
    elif s['goods'] == 'food':
        left = s['id'] == 'N2'
        a = u0+.1 if left else u1-1.0
        cabinet(g, gl, a, .18, c, .9)
        e = u0+1.08 if left else u0+.12
        plates(g, e+.12, .42, c, 11)
        plates(g, e+.38, .44, c, 7, .1, 'canteen_bowl')
        for i in range(2):
            turned(g, e+.14+i*.24, .2, c, [(.05, 0), (.095, .06), (.09, .06), (0, .012)], 'canteen_paper', 16)
        for i in range(4):
            bottle(g, e+.58+.06*i, .24+.05*(i % 2), c, .22, .028, (2+(.1, .3, .7, .9)[i])/3)
        pot(g, e+.68, .55, c, .12, .16, False)
        caddy(g, u0+.12, -.36, c+.004)
        caddy(g, u1-.55, -.34, c+.004)
        g.box((u0+u1)/2-.22, -.205, 2.055, (u0+u1)/2+.22, -.172, 2.165, 'paint_yellow')
        kitchen(g, gl, u0+.08, u1-.08, d-.02, z)
        g.box(u1-.42, d-.09, 2.4, u1-.16, d-.05, 3.15, 'canteen_banner')       # apron on a hook
    elif s['goods'] == 'packs':
        for b, h in ((-.42, .2), (-.29, .23), (-.16, .25)):                     # rows of small bags on the ledge
            x = u0-.35
            while x < u1-.5:
                k = tone(0 if R.random() < .7 else 1)
                for _ in range(3):
                    bag(g, x, b, c+.004, .125, h*R.uniform(.86, 1.05), k, .2)
                    x += .122
        for i in range(7):
            a = u1-.42+i*.03
            g.tube([(a, -.4+.01*i, c+.03), (a+.01, -.32, c+.1), (a, -.24, c+.11)], .017, 'canteen_fruit', 7)
        cabinet(g, gl, u1-.72, .2, c, .6, .42, .98, 3)
        for v, a, b in ((.85, u0+.05, u0+1.15), (d-.42, u0+.1, u1-.1)):         # shelves full of goods
            g.box(a, v+.3, z, b, v+.32, 3.3, 'canteen_shelf')
            for q in (a, b-.02):
                g.box(q, v, z, q+.02, v+.3, 3.3, 'canteen_shelf')
            for k in (1.75, 2.14, 2.53, 2.92):
                g.box(a, v, k-.018, b, v+.3, k, 'canteen_shelf')
                shelf_row(g, a+.03, b-.03, v+.03, k, .33, ('box', 'carton', 'bag', 'can', 'bottle'), 1)
                shelf_row(g, a+.03, b-.03, v+.15, k, .33, ('box', 'carton', 'can'), 1)
    else:                                                                    # tray with small packs, juice jar, grinder, cup rack
        g.box(u0+.5, .04, c, u1-.3, .52, c+.02, 'canteen_header_orange')
        for a, b, e, f in ((u0+.5, .04, u1-.3, .055), (u0+.5, .505, u1-.3, .52), (u0+.5, .055, u0+.515, .505), (u1-.315, .055, u1-.3, .505)):
            g.box(a, b, c+.02, e, f, c+.09, 'canteen_header_orange')
        for i in range(12):
            for k in range(4):
                if R.random() < .9:
                    carton(g, u0+.53+i*(w-.88)/12, .07+k*.105, c+.022, .085, .085, R.uniform(.05, .085), tone(1 if R.random() < .6 else 0))
        turned(g, u0+.26, .32, c, [(.13, 0), (.13, .05), (.115, .06), (.115, .4), (.12, .41)], 'canteen_bowl', 18)       # juice jar with an orange lid
        turned(g, u0+.26, .32, c+.41, [(.13, 0), (.13, .035), (.03, .05), (0, .05)], 'canteen_orange', 18)
        turned(g, u0+.95, .68, c, [(.08, 0), (.08, .3), (.05, .32), (.09, .46), (.09, .52), (0, .53)], 'canteen_ledge', 16)
        for i in range(4):
            bottle(g, u0+1.12+i*.08, .66, c, .26, .032)
        for k in (0, .17, .34):                                              # wire cup rack on the right
            g.box(u1-.72, .56, c+.3+k, u1-.16, .86, c+.31+k, 'canteen_shelf')
            for i in range(6):
                for j in range(2):
                    turned(g, u1-.67+i*.09, .63+j*.13, c+.31+k, [(.03, 0), (.038, .085), (.036, .085), (0, .01)], 'canteen_paper', 9)
        for a in (u1-.72, u1-.17):
            for b in (.56, .85):
                g.tube([(a+.005, b, c), (a+.005, b, c+.75)], .006, 'canteen_shelf', 6)
        g.box(u0+.1, 1.7, z, u1-.5, 2.25, 2.05, 'canteen_shelf')
        shelf_row(g, u0+.15, u1-.55, 1.78, 2.05, .3, ('bottle', 'jar', 'box', 'carton'), 1)


def stalls(D, text):
    f1 = D['floor1']
    F, H = 1.25, f1['stall_heights']
    g, gd, gl = Geo(), Geo(), Geo()
    ny, ex = f1['north_wall']['y'], f1['east_wall']['x']
    for s in f1['stalls']:
        k, kd, kl = Geo(), Geo(), Geo()
        if s['id'][0] == 'N':
            u0, u1 = s['x']
            stall(k, kd, kl, s, u0, u1, H['north'], 'N', 3.3)
            m = matrix(0, ny, 0)
            if s['number']:
                text(f"Canteen stall number {s['number']}", s['number'], 'letters_white', (u0+.19, ny-.068, 3.285), (math.pi/2, 0, 0), .13, .2, STALL, extrude=.004, font='Kanit-SemiBold.ttf')
        else:
            y0, y1 = s['y']
            stall(k, kd, kl, s, -y0, -y1, H['east'], 'E', D['outside']['east_wall']['x']-.15-ex)
            for i in range(s.get('papers', 0)):
                a = -y0+.12+i*.265
                k.box(a, -.07, 3.32+R.uniform(-.008, .008), a+.255, -.064, 3.50, 'canteen_paper')
            if s['id'] == 'E4':
                k.box(-y0+.55, -.07, 3.3, -y0+1.6, -.064, 3.56, 'canteen_paper')
            m = matrix(ex, 0, 0, -math.pi/2)
        for a, b in ((g, k), (gd, kd), (gl, kl)):
            a.add(b, m)
    # red counter with chequered band along the north wall, it runs over the columns
    a, b = f1['stalls'][6]['x'][0]-.12, f1['stalls'][0]['x'][1]
    n = H['north']
    v = ny-.17
    g.box(a, v, F+.1, b, ny-.0, n['counter']-.02, 'canteen_red', 'zY')
    g.box(a, v+.04, F, b, ny-.0, F+.1, 'canteen_frame', 'zZY')
    g.box(a, v-.32, n['counter']-.02, b, ny+.0, n['counter'], 'canteen_ledge')
    q = f1['stalls'][0]['x'][0]-.02
    g.box(a+.45, v, n['band'][0]-.01, q, ny-.0, n['band'][1], 'canteen_chequer', 'zY', 'canteen_ledge')
    # orange counter along the east wall, between the columns
    e = H['east']
    for y0, y1 in ((10.79, 6.42), (5.80, 1.41)):
        g.box(ex-.12, y1, F+.1, ex, y0, e['counter'], 'canteen_orange', 'zX')
        g.box(ex-.09, y1, F, ex, y0, F+.1, 'canteen_frame', 'zZX')
        g.box(ex-.16, y1, e['ledge'][0], ex+.02, y0, e['ledge'][1], 'canteen_ledge')
    k = Geo()                                                                # steel bracket under the ledge
    k.face([(-.02, 0, 0), (-.02, 0, -.32), (-.02, -.05, -.32), (-.02, -.28, 0)], 'canteen_ledge')
    k.face([(.02, 0, -.32), (.02, 0, 0), (.02, -.28, 0), (.02, -.05, -.32)], 'canteen_ledge')
    k.face([(-.02, -.28, 0), (-.02, -.05, -.32), (.02, -.05, -.32), (.02, -.28, 0)], 'canteen_ledge')
    x = a+.35
    while x < b:
        g.add(k, matrix(x, v, n['counter']-.02))
        x += 1.02
    # papers on the counters of E2 and E3
    g.box(ex-.165, 7.0, 1.5, ex-.158, 7.85, 2.06, 'canteen_header_orange')
    for i in range(5):
        g.box(ex-.165, 5.35-i*.3, 1.86, ex-.158, 5.62-i*.3, 2.05, 'canteen_paper')
    g.build('Canteen stalls', STALL)
    gd.build('Canteen goods', STALL)
    gl.build('Canteen goods glass', STALL).visible_shadow = False
    # lamps inside the open stalls
    for s in f1['stalls']:
        if s['state'] == 'open':
            north = s['id'][0] == 'N'
            m = sum(s['x' if north else 'y'])/2
            at = (m, ny+1.3, 3.85) if north else (ex+1.3, m, 3.85)
            follow(lamp('Canteen stall lamp '+s['id'], 'AREA', LAMP, at, 85, (.93, .97, 1.0), (1.7, 1.6), reach=9), 85)


# ------------------------------------------------------------------ floor 2
def leaf_mesh():
    """Blue door with frame, narrow glass strip and handle. Looks to -y, middle of the sill at the origin."""
    g = Geo()
    w, h = .53, 2.29
    for a, b in ((-w, -w+.06), (w-.06, w)):
        g.box(a, -.03, 0, b, .1, h, 'canteen_door')
    g.box(-w+.06, -.03, h-.06, w-.06, .1, h, 'canteen_door')
    g.box(-w+.06, .02, 0, w-.06, .06, h-.06, 'canteen_door', 'zZ')
    g.box(-w+.16, -.012, .75, -w+.27, .02, 1.65, 'canteen_shelf')
    g.tube([(-w+.33, -.03, .98), (-w+.33, -.03, 1.2)], .014, 'steel', 6)
    return g


def gallery(D):
    f2 = D['floor2']
    S2, top = 5.6, 9.05
    w2, dr, bn = f2['window'], f2['door'], f2['band']
    N, E, S = (f2['gallery_walls'][k] for k in ('north', 'east', 'south'))
    zs, zh = w2['z']
    g, fr = Geo(), Geo()
    hd = dr['width']/2

    def holes(q):
        return [(c-hd, c+hd, S2-.01, dr['head']) for c in q['doors']]+[(a, b, zs, zh) for a, b in q['windows']]
    cor = f2['corridor_ne']['x']
    wall(g, 'y', N, .15, 77.3, cor[0], S2, top, 'canteen_ceiling', holes(f2['north']), 'canteen_room')
    wall(g, 'x', cor[0], -.15, N+.1, f2['corridor_ne']['y'][1], S2, top, 'canteen_ceiling')
    wall(g, 'y', f2['corridor_ne']['y'][1], .15, cor[0], cor[1], S2, top, 'canteen_ceiling')
    c = f2['east']['corner_door']
    wall(g, 'x', E, .15, S-.1, f2['corridor_ne']['y'][1], S2, top, 'canteen_ceiling', holes(f2['east'])+[(c-hd, c+hd, S2-.01, dr['head'])], 'canteen_room')
    so = f2['stair_opening']
    wall(g, 'y', S, -.15, 77.3, E, S2, top, 'canteen_ceiling', holes(f2['south'])+[(*so['x'], S2-.01, so['z'][1])], 'canteen_room')
    quad(fr, 'y', S-.6, so['x'][0]-.9, so['x'][1]+.3, S2, 7.05, 'canteen_daylight', 1)
    quad(fr, 'y', S-.6, so['x'][0]-.9, so['x'][1]+.3, 7.05, 8.2, 'canteen_white', 1)
    m = leaf_mesh()
    door = lambda x, y, r, flip: fr.add(m, matrix(x, y, S2, r, (-1 if flip else 1, 1, 1)))
    for q, axis, v, r in ((f2['north'], 'y', N, 0), (f2['east'], 'x', E, -math.pi/2), (f2['south'], 'y', S, math.pi)):
        n = {'y': -1 if r == 0 else 1, 'x': -1}[axis]
        for i, c in enumerate(q['doors']+([f2['east']['corner_door']] if axis == 'x' else [])):
            door(*((c, v+.05*-n) if axis == 'y' else (v+.05, c)), r, False)
            if i in (0, 2, 3):                                               # paper on the door
                p = (c+.05, v+.0*n) if axis == 'y' else (v, c)
                fr.box(*((p[0], p[1]-.012 if n < 0 else p[1]-.0, 6.95, p[0]+.22, p[1]-.0 if n < 0 else p[1]+.012, 7.25) if axis == 'y' else (p[0]-.012, p[1]-.2, 6.95, p[0], p[1]+.02, 7.25)), 'canteen_paper')
        for a, b in q['windows']:
            a, b = sorted((a, b))
            c = v-n*.07
            quad(fr, axis, c, a, b, zs, zh, 'canteen_louvre', n)
            frame(fr, axis, v-n*.04, .07, a, b, zs, zh, .05, 'canteen_shelf', posts=[(a+b)/2])
    fr.box(85.75, N-.03, 7.68, 86.5, N-.0, 7.85, 'canteen_speaker')            # brown name plate, not readable
    g.build('Canteen walls floor 2', F2)
    fr.build('Canteen doors and windows floor 2', F2)
    # slate blue band with the handrail
    g = Geo()
    (x0, x1), (y0, y1) = f2['void']['x'], f2['void']['y']
    p = rect(x0, y0, x1, y1)
    z0, z1 = bn['z']
    out = kit.inset(p, -.12)
    n = 4
    for i in range(n):
        a, b, c, d = p[i], p[(i+1) % n], out[(i+1) % n], out[i]
        g.face([(*b, z0), (*a, z0), (*a, z1), (*b, z1)], 'canteen_navy')
        g.face([(*d, z0), (*c, z0), (*c, z1), (*d, z1)], 'canteen_navy')
        g.face([(*a, z1), (*d, z1), (*c, z1), (*b, z1)][::-1], 'canteen_navy')
        g.face([(*a, z0), (*b, z0), (*c, z0), (*d, z0)][::-1], 'canteen_ceiling')
    q = kit.inset(p, -.06)
    g.tube([(*c, bn['rail']) for c in q], .026, 'steel', 8, closed=True)
    for x, y, a, _ in kit.along(q, bn['post_pitch'], .3, True):
        for e in (-.035, .035):
            g.cyl(x+e*math.cos(a), y+e*math.sin(a), z1-.01, bn['rail'], .01, 'steel', 6, cap=False)
    g.build('Canteen gallery band', F2)
    # deck in the west: two dark cabinets
    g = Geo()
    for y in (18.75, 19.45):
        g.box(80.6, y, S2, 81.1, y+.62, 6.95, 'canteen_header', 'z')
    g.build('Canteen deck cabinets', F2)


# ------------------------------------------------------------------ furniture and fixtures
def table_mesh(name, length):
    """Table with fixed benches, long side along y. White laminate top, wooden planks, bent steel tube."""
    g = Geo()
    h, L, w = .74, length/2, .375
    g.box(-w, -L, h-.026, w, L, h, 'canteen_edge', 'Z')
    flat(g, -w, -L, w, L, h, 'canteen_laminate')
    for s in (-1, 1):
        for a, b in ((.435, .57), (.58, .715)):
            g.box(s*a, -L, .42, s*b, L, .45, 'canteen_bench')
        g.tube([(s*.57, -L+.12, .405), (s*.57, L-.12, .405)], .014, 'canteen_frame', 6)
    e = L-.28
    for y in (-e, e):
        k = [(-.66, .40), (-.69, .16), (-.62, .035), (-.5, .018), (.5, .018), (.62, .035), (.69, .16), (.66, .40)]
        g.tube([(a, y, b) for a, b in k], .016, 'canteen_frame', 6)
        g.tube([(-.66, y, .405), (-.45, y, .405)], .013, 'canteen_frame', 6)
        g.tube([(.45, y, .405), (.66, y, .405)], .013, 'canteen_frame', 6)
        for a in (-.22, .22):
            g.tube([(a, y, .02), (a, y, h-.03)], .015, 'canteen_frame', 6)
        g.tube([(-.3, y, h-.045), (.3, y, h-.045)], .013, 'canteen_frame', 6)
    t = min(.32, e*.45)
    for y, s in ((-e, 1), (e, -1)):
        for a in (-.22, .22):
            g.tube([(a, y, .22), (a, s*-t, h-.03)], .013, 'canteen_frame', 6)
    return sharp(g.mesh(name))


def furniture(D):
    F = 1.25
    f = D['furniture']
    M = {'long': table_mesh('Canteen table', 2.4), 'short': table_mesh('Canteen short table', 1.46)}
    for i, (x, y, a, kind, *_) in enumerate(f['tables']):
        place(f'Canteen table {i+1:02d}', M[kind], FURN, x+R.uniform(-.015, .015), y+R.uniform(-.01, .01), F, math.radians(a+R.uniform(-.5, .5)))
    # staff room: square tables with bent wood chairs
    g = Geo()
    g.box(-.4, -.4, .72, .4, .4, .75, 'canteen_laminate')
    g.cyl(0, 0, .03, .72, .035, 'canteen_frame', 10)
    g.cyl(0, 0, 0, .03, .26, 'canteen_frame', 18)
    t = g.mesh('Canteen room table')
    g = Geo()
    g.cyl(0, 0, .43, .46, .2, 'canteen_bench', 18, bottom=True)
    for a, b in ((-.15, -.15), (.15, -.15), (.15, .15), (-.15, .15)):
        g.tube([(a*.85, b*.85, .43), (a*1.15, b*1.15, 0)], .014, 'canteen_bench', 6)
    g.tube([(-.18, .16, .44), (-.18, .2, .78), (-.1, .22, .88), (.1, .22, .88), (.18, .2, .78), (.18, .16, .44)], .014, 'canteen_bench', 6)
    c = sharp(g.mesh('Canteen chair'))
    for i, (x, y) in enumerate((x, y) for x in (104.7, 106.9) for y in (12.6, 15.0, 17.4, 19.8, 22.2, 24.6)):
        place(f'Canteen room table {i+1:02d}', t, FURN, x, y, F)
        for k in range(4):
            a = k*math.pi/2+R.uniform(-.15, .15)
            place(f'Canteen chair {i*4+k+1:02d}', c, FURN, x-.62*math.sin(a), y+.62*math.cos(a), F, a)


def wall_fan():
    """Black wall fan with a wire cage. Bracket at the origin, looks to -y."""
    g = Geo()
    m = 'canteen_frame'
    g.box(-.05, -.03, .28, .05, 0, .42, m)
    g.tube([(0, -.02, .35), (0, -.16, .34), (0, -.2, .1)], .02, m, 8)
    g.tube([(0, -.10, 0), (0, -.27, 0)], .075, m, 14)
    for r, y in ((.34, -.24), (.335, -.30), (.30, -.36), (.20, -.385), (.09, -.39), (.30, -.18), (.18, -.15)):
        g.tube([(r*math.cos(t), y, r*math.sin(t)) for t in [2*math.pi*i/24 for i in range(24)]], .0045, m, 4, closed=True)
    for i in range(18):
        t = 2*math.pi*i/18
        c, s = math.cos(t), math.sin(t)
        g.tube([(.06*c, -.392, .06*s), (.2*c, -.385, .2*s), (.3*c, -.36, .3*s), (.34*c, -.27, .34*s), (.3*c, -.18, .3*s), (.1*c, -.14, .1*s)], .0028, m, 3, caps=False)
    for i in range(3):
        b = Geo()
        for s in (0, .006):
            q = [(.05, -.31-s, -.04), (.2, -.33-s, -.09), (.29, -.32-s, -.03), (.28, -.30-s, .05), (.17, -.28-s, .07), (.05, -.29-s, .04)]
            b.face(q if s else q[::-1], m)
        from mathutils import Matrix
        g.add(b, Matrix.Rotation(2*math.pi*i/3+.4, 4, 'Y'))
    return g.mesh('Canteen wall fan')


def fixtures(D, text, plan):
    f1 = D['floor1']
    q, F = f1['fixtures'], 1.25
    m = wall_fan()
    look = {'N': math.pi, 'S': 0.0, 'E': math.pi/2, 'W': -math.pi/2}           # meshes look to -y
    for i, f in enumerate(q['wall_fans']):
        place(f'Canteen wall fan {i+1}', m, F1, *f['at'], q['fan']['z'], look[f['to']]+R.uniform(-.25, .25))
    g = Geo()

    def put(k, at, to, z):
        g.add(k, matrix(*at, z, look[to]))
    for t in q['tv']:
        k = Geo()
        w, h = t['size'][0]/2, t['size'][1]/2
        k.box(-w, -.2, -h, w, -.14, h, 'letters_dark', 'y')
        quad(k, 'y', -.2, -w, w, -h, h, 'canteen_screen', -1)
        k.box(-.12, -.14, -.12, .12, 0, .12, 'canteen_frame')
        put(k, t['at'], t['to'], t['z'])
    k, t = Geo(), q['crt_tv']
    s = t['size']/2
    k.box(-s, -.5, -s*.85, s, -.12, s*.85, 'canteen_header', 'y')
    quad(k, 'y', -.5, -s, s, -s*.85, s*.85, 'canteen_header', -1)
    k.box(-s+.05, -.535, -s*.62, s-.05, -.505, s*.72, 'canteen_screen')
    k.box(-s-.05, -.52, -s*.85-.06, s+.05, 0, -s*.85-.02, 'canteen_frame')
    for a in (-s-.05, s+.02):
        k.box(a, -.5, -s*.85-.02, a+.03, -.46, s+.05, 'canteen_frame')
    put(k, t['at'], t['to'], t['z'])
    for x, y, z, to in q['speakers']:
        k = Geo()
        k.box(-.13, -.24, -.19, .13, -.03, .19, 'canteen_speaker')
        put(k, (x, y), to, z)
    a, b = q['water_cooler']['x'], q['water_cooler']['y']
    g.box(a[0], b[0], F+.35, a[1], b[1], 2.4, 'steel')
    g.box(a[0]+.04, b[0]+.04, F, a[1]-.04, b[1]-.04, F+.35, 'steel_dark')
    for y in (b[0]+.2, b[0]+.42, b[0]+.64):
        g.tube([(a[0], y, 1.95), (a[0]-.07, y, 1.95), (a[0]-.07, y, 1.88)], .012, 'steel', 6)
    g.box(a[0]-.13, b[0]+.05, 1.66, a[0], b[1]-.05, 1.69, 'steel')
    for y in (11.0, 11.17):
        g.cyl(102.95, y, 2.72, 3.12, .055, 'steel', 14, bottom=True)
        g.cyl(102.95, y, 3.12, 3.17, .03, 'paint_blue_grey', 10)
    k, gl = Geo(), Geo()
    a, b = q['fridge_n1']['x'], q['fridge_n1']['y']
    fridge(k, gl, a[0], b[0], F, a[1]-a[0], b[1]-b[0], 1.75, 'canteen_appliance', 'paint_light_blue')
    for u, w, top in ((81.75, .88, 3.35), (82.72, .72, 2.75)):                # red drink coolers
        fridge(k, gl, u, 25.2, F, w, .68, top-F, 'canteen_cooler_red', 'canteen_cooler_red')
    k.build('Canteen goods in the coolers', STALL)
    gl.build('Canteen goods glass of the coolers', STALL).visible_shadow = False
    a, b = q['chest_freezer']['x'], q['chest_freezer']['y']                    # red and white chest freezer
    g.box(a[0], b[0], F+.08, a[1], b[1], 2.02, 'canteen_appliance', 'z')
    g.box(a[0]+.05, b[0]+.05, 2.02, a[1]-.05, b[1]-.05, 2.1, 'canteen_screen', 'z')
    g.box(a[0]-.034, b[0]+.08, 1.45, a[0]-.004, b[1]-.08, 1.95, 'canteen_cooler_red')
    a, b, z = (q['upright_cabinet'][k] for k in ('x', 'y', 'z'))
    g.box(a[0], b[0], z[0], a[1], b[1], z[1], 'canteen_appliance', 'z')
    g.box(a[0]-.03, b[0]+.03, z[0]+.15, a[0]-.004, b[1]-.03, z[1]-.35, 'canteen_appliance')
    a, b, z = (q['vending_machine'][k] for k in ('x', 'y', 'z'))               # vending machine, screen to the north
    g.box(a[0], b[0], z[0], a[1], b[1], z[1], 'canteen_appliance', 'z')
    g.box(a[0]+.08, b[1]+.004, 2.15, a[0]+.62, b[1]+.034, 3.0, 'canteen_screen')
    g.box(a[0]+.2, b[1]+.004, 1.65, a[0]+.55, b[1]+.034, 1.95, 'canteen_header')
    a, b, z = (q['white_cabinet'][k] for k in ('x', 'y', 'z'))
    g.box(a[0], b[0], z[0], a[1], b[1], z[1], 'canteen_appliance', 'z')
    g.box(a[0]-.03, b[0]+.03, z[0]+.1, a[0]-.004, b[1]-.03, z[1]-.05, 'canteen_appliance')
    n = f1['nw_wall']
    y = n['y']                                                                 # red fire pipe and hose cabinet
    pts = [(x, y-.09, z) for x, z in n['fire_pipe']]
    g.tube([(78.35, y-.09, pts[0][2]), *pts[:1], (pts[1][0]-.1, y-.09, pts[1][2]), (pts[1][0], y-.09, pts[1][2]-.1), pts[2]], .045, 'paint_red', 12)
    a, b, c, d = n['hose_cabinet']
    g.box(a, y-.26, c, b, y-.005, d, 'paint_red', 'y')
    g.box(a+.07, y-.2, c+.07, b-.07, y-.19, d-.07, 'canteen_paper')
    frame(g, 'y', y-.26, .02, a, b, c, d, .07, 'paint_red')
    g.cyl(78.72, 25.55, F, F+.5, .08, 'paint_red', 16)                         # extinguisher beside the entrance
    g.cyl(78.72, 25.55, F+.5, F+.6, .03, 'canteen_frame', 10)
    # folding ladder against the north wall
    for s in (0, .42):
        g.tube([(79.0+s, y-.55, F), (79.08+s*.8, y-.06, 3.3)], .02, 'steel', 6)
    for k in range(1, 8):
        t = k/8
        g.tube([(79.0+.08*t, y-.55+.49*t, F+2.05*t), (79.42-.004*t, y-.55+.49*t, F+2.05*t)], .012, 'steel', 6)
    # clear bin beside the south landing
    x, y = q['bin']
    g.cyl(x, y, F, F+.62, .2, 'canteen_shelf', 20, .26)
    g.cyl(x, y, F+.62, F+.68, .28, 'canteen_header', 20)
    g.cyl(x, y, F+.68, F+.9, .27, 'canteen_appliance', 20, .16)
    # standing banner: dark cloth on a bent pole, no picture
    x, y = 86.62, .35
    pole = [(x+.02, y, F+.03), (x, y, F+1.5), (x-.03, y, F+2.1), (x-.12, y, F+2.42), (x-.27, y, F+2.5), (x-.38, y, F+2.42)]
    g.tube(pole, .009, 'steel', 6)
    turned(g, x+.02, y, F, [(.2, 0), (.2, .015), (.05, .04), (0, .04)], 'canteen_frame', 20)
    edge = [(x+.01, F+.25), (x-.005, F+1.5), (x-.04, F+2.1), (x-.13, F+2.4), (x-.27, F+2.48), (x-.37, F+2.36), (x-.42, F+1.9), (x-.43, F+.5)]
    for d in (0, .004):
        g.face([(a, y+d, b) for a, b in (edge if d else edge[::-1])], 'canteen_banner')
    # sign CCTV 24 Hr. on the south column
    s = q['cctv_sign']
    x, y = s['at']
    z, w, h = s['z'], s['size'][0]/2, s['size'][1]/2
    g.box(x-w, y-.034, z-h, x+w, y-.004, z+h, 'paint_light_blue')
    g.box(x-w+.01, y-.040, z+.03, x+w-.01, y-.034, z+.105, 'paint_red')
    g.box(x-.05, y-.040, z+.14, x+.045, y-.034, z+.18, 'canteen_frame')       # small camera drawing and lines of small print
    g.box(x+.045, y-.040, z+.15, x+.065, y-.034, z+.17, 'canteen_frame')
    for k in range(7):
        a = (.1, .115, .09, .11, .1, .115, .07)[k]
        g.box(x-a, y-.040, z-.01-k*.027, x+a, y-.034, z-.018-k*.027, 'paint_grey')
    text('Canteen CCTV sign', s['text'], 'letters_white', (x, y-.072, z+.047), (math.pi/2, 0, 0), .24, .045, F1, extrude=.002, font='Kanit-SemiBold.ttf')
    g.build('Canteen fixtures', F1)
    # pipes and cable trunks along the walls
    g = Geo()
    p, ny, ex = 'canteen_pipe', f1['north_wall']['y'], f1['east_wall']['x']
    N, E, S = (D['floor2']['gallery_walls'][k] for k in ('north', 'east', 'south'))
    for z, r, d in ((4.62, .03, .07), (4.52, .014, .04)):
        g.tube([(83.4, ny-d, z), (ex-d, ny-d, z), (ex-d, 1.5, z)], r, p, 8)
    for z, r, d in ((8.38, .022, .06), (8.30, .011, .04)):
        g.tube([(83.6, N-d, z), (E-d, N-d, z), (E-d, S+d, z), (83.6, S+d, z)], r, p, 6)
    for x in (84.0, 88.6, 93.6, 98.6):
        g.tube([(x, ny-.05, 3.62), (x, ny-.05, 4.62)], .012, p, 6)
    x0, x1, y0, y1 = *D['floor2']['void']['x'], *D['floor2']['void']['y']      # white trunk along the ceiling, just behind the blue band
    for a, b in (((x0-.3, y1+.3), (x1+.3, y1+.3)), ((x1+.3, y1+.3), (x1+.3, y0-.3)), ((x1+.3, y0-.3), (x0+.2, y0-.3))):
        g.tube([(*a, 4.70), (*b, 4.70)], .028, p, 8)
    g.build('Canteen pipes', F1)
    # tube lights below the beams
    g = Geo()
    g.box(-.62, -.06, 0, .62, .06, .05, 'canteen_appliance', 'Z')
    g.tube([(-.58, 0, -.025), (.58, 0, -.025)], .016, 'canteen_tube', 8)
    m = g.mesh('Canteen tube light')
    i = 0
    for x, y, z, r in [(x, y, 5.13, 0) for x in (85.83, 90.83, 95.83, 100.83) for y in (3.6,)]+[(80.83, y, 5.13, 0) for y in (8.6, 13.6, 18.6, 23.6)] + \
            [(105.83, y, 5.13, 0) for y in (13.6, 18.6, 23.6)]+[(x, 25.3, 5.13, 0) for x in (85.83, 90.83, 95.83, 100.83)]:
        i += 1
        place(f'Canteen tube light {i:02d}', m, F1, x, y, z, r)
    up = [(80.4, y, 8.2, math.pi/2) for y in (8.6, 13.6, 18.6, 23.6)]
    up += [(x, y, 8.98, 0) for x in (85.8, 90.8, 95.8, 100.6) for y in (7.45, 24.95)]+[(102.1, y, 8.98, math.pi/2) for y in (8.7, 13.6, 18.6, 23.4)]
    for x, y, z, r in up:
        i += 1
        place(f'Canteen tube light {i:02d}', m, F2, x, y, z, r)
    g = Geo()                                                                  # ceiling fan of the deck
    g.cyl(0, 0, .06, .85, .015, 'canteen_appliance', 8)
    g.cyl(0, 0, -.05, .08, .1, 'canteen_appliance', 16, bottom=True)
    for k in range(3):
        b = Geo()
        b.box(.1, -.06, .0, .7, .06, .012, 'canteen_appliance')
        g.add(b, matrix(rot=2*math.pi*k/3))
    m = g.mesh('Canteen deck fan')
    for k, y in enumerate((11.9, 14.9, 17.4, 20.4)):
        place(f'Canteen deck fan {k+1}', m, F2, 81.6, y, 8.15, R.random()*2)
    # white round garden tables on the paving
    g = Geo()
    t = 'canteen_terrazzo_white'
    g.cyl(0, 0, 0, .08, .2, t, 20)
    g.cyl(0, 0, .08, .66, .1, t, 20, .13)
    g.cyl(0, 0, .66, .73, .46, t, 32, bottom=True)
    for k in range(4):
        a = math.radians(45+90*k)
        g.cyl(.78*math.cos(a), .78*math.sin(a), 0, .38, .11, t, 16, .14)
        g.cyl(.78*math.cos(a), .78*math.sin(a), .38, .43, .17, t, 20, bottom=True)
    m = sharp(g.mesh('Canteen garden table'))
    for i, (x, y, a, _) in enumerate(D['surroundings']['garden_tables']):
        place(f'Canteen garden table {i+1}', m, OUT, x, y, plan.z(x, y), R.random())


ALWAYS, DAYTIME, DARK = 'pow(2,-.4*e)', 'clamp(1.2-e)', 'clamp(.8*e)'


def follow(o, watt, when=ALWAYS):
    """Ties a lamp to the exposure of the scene that is rendered (about 0 by day, 1.5 at night). ALWAYS takes part of the exposure
    back, so the inside is bright but not burnt out in the night scene. A look without exposure (toon) gets the daylight value.
    The World cannot be asked here: a lamp does not see its properties in a file with several scenes."""
    d = o.data.driver_add('energy').driver
    d.type = 'SCRIPTED'
    v = d.variables.new()
    v.name, v.type = 'e', 'CONTEXT_PROP'
    t = v.targets[0]
    t.context_property, t.data_path, t.use_fallback_value, t.fallback_value = 'ACTIVE_SCENE', 'view_settings.exposure', True, 0.0
    d.expression = f'{watt}*{when}'


def lights():
    """Soft light of the inside. By day it stands for the daylight that comes through the open sides and the skylight and is thrown
    back by floor and walls, which EEVEE does not work out for a room. At night the same lamps do the work of the tubes."""
    DAY, UP = (1.0, .92, .82), (math.pi, 0, 0)
    for name, at, size, watt, when, turn, reach, shadow in (
            # name, place, size, watt, when, turn, reach (counted from the middle of the lamp), shadow
            ('hall', (CX, CY, 8.9), (13, 13), 1400, ALWAYS, (0, 0, 0), 28, True),
            ('south bay', (CX, 3.3, 4.7), (22, 3.6), 430, ALWAYS, (0, 0, 0), 18, True),
            ('entrance', (80.6, 21.1, 4.7), (3.8, 9), 320, ALWAYS, (0, 0, 0), 12, True),
            ('west room', (80.8, 11.1, 4.7), (3.6, 8.5), 220, ALWAYS, (0, 0, 0), 9, False),
            ('staff room', (105.9, 18.6, 4.7), (3.6, 13), 380, ALWAYS, (0, 0, 0), 12, False),
            ('deck', (80.2, 16.1, 8.4), (4.5, 18), 240, ALWAYS, (0, 0, 0), 14, False),
            ('floor', (CX, CY, 1.32), (31, 31), 1700, ALWAYS, UP, 28, False),
            ('from the south', (CX, .9, 3.1), (26, 3.4), 1900, DAYTIME, (math.pi/2, 0, 0), 38, True),
            ('sign', (76.75, 29.4, 4.86), (6, .3), 130, DARK, (math.radians(24), 0, -math.pi/2), 6, False),
            # not a real lamp: the light that the street throws on steps and paving, so the entrance can be read at night
            ('front', (68.5, 21.5, 7.5), (3, 14), 420, DARK, (math.radians(60), 0, -math.pi/2), 20, True)):
        o = lamp('Canteen lamp '+name, 'AREA', LAMP, at, watt, DAY, size, turn, reach, use_shadow=shadow)
        o.visible_camera = o.visible_glossy = False
        follow(o, watt, when)


def build(site, B, plan, text):
    with open(DATA, encoding='utf-8') as f:
        D = json.load(f)
    kit.col('Canteen', kit.COL.get('kmitl_exterior'))
    structure(D)
    tower(D)
    upper(D)
    roof(D)
    steps(D)
    sign(D, text)
    ground_floor(D)
    stalls(D, text)
    gallery(D)
    furniture(D)
    fixtures(D, text, plan)
    lights()
    return kit.COL['Canteen']
