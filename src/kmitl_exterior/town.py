"""Everything around the site: country, roads, canals, the rest of the campus, motorway, railway, houses and far trees.

Two sources: surroundings_traced.json (drawn by hand, up to about 350 m) and surroundings_wide.json (OpenStreetMap, up to
1.7 km). ground() has to run before grounds.build(), because later polygons of a Plan lie on top. build() makes the rest.
"""
import math
import random
import numpy as np
from mathutils import Vector
import grounds
import mats
from grounds import inside, length, part, quads
from kit import Geo, along, area, bounds, ccw, inset, matrix, offset, place, smooth_line

W = 'Surroundings/'
NEAR = (-165, -73.5, 118, 62)
CLEAR = (-420, -262, 345, 62)              # inside it only the hand-drawn data counts, OSM lines lie up to 5 m off
RIM = 2500                                 # past the last houses: from here the country fades into the sky
grounds.SIDE.update(ballast='dirt', pond='plinth', yard='plinth', bare='dirt', suburb='dirt', court='plinth', gravel_red='plinth')


# ------------------------------------------------------------------ looks
def facade(name, wall, bay=3.2, storey=3.6, wx=(.12, .88), wz=(.30, .74), glass='#1D2A33', mullion=2, lit=.3, band=None, rough=.8, tone=.25):
    """Far wall: one window per bay and storey from the wall coordinates. wx, wz: share of the bay that is glass."""
    @mats.define(name)
    def _(g):
        q = g.xyz(g.uv())
        rnd = g.add(g.attr('rnd'), g.new('ShaderNodeObjectInfo', out=None).outputs['Random'])
        nz = g.xyz(g.new('ShaderNodeNewGeometry', out=1))[2]
        u, v = g.div(q[0], bay), g.div(g.sub(q[1], .2), storey)
        fx, fz = g.fract(u), g.fract(v)
        side = g.lt(g.m('ABSOLUTE', nz), .3)
        win = g.mul(g.mul(g.mul(g.gt(fx, wx[0]), g.lt(fx, wx[1])), g.mul(g.gt(fz, wz[0]), g.lt(fz, wz[1]))), side)
        inner = g.fract(g.mul(g.div(g.sub(fx, wx[0]), wx[1]-wx[0]), mullion))
        bar = g.mul(win, g.lt(g.m('ABSOLUTE', g.sub(inner, .5)), .5-.03*mullion/max(wx[1]-wx[0], .1)/bay*2.2))
        c = g.mix(g.mul(g.noise(g.vec(g.mul(q[0], .35), g.mul(q[1], .07), rnd), 1.6, 5, .65), tone*2), wall, g.mix(1, wall, '#8F8B80', 'MULTIPLY'))
        if band:
            c = g.mix(g.mul(side, g.gt(fz, .90)), c, band)
        c = g.mix(win, c, g.mix(bar, '#D5D8D8', g.mix(g.rand(g.vec(g.floor(u), g.floor(v), rnd)), glass, '#33434D')))
        cell = g.rand(g.vec(g.floor(g.mul(u, 1.0)), g.floor(v), g.add(rnd, 3.3)))
        on = g.mul(g.mul(g.lt(cell, lit), g.prop('lights_on')), bar)
        g.out(g.bsdf(base=c, rough=g.lerp(bar, rough, .10), emit='#FFE3B0', power=g.mul(on, .7)))
        return wall


facade('far_strip', '#E4E4DF', 3.0, 3.6, (.0, 1.0), (.34, .74), mullion=2, band='#CFCFC9')
facade('far_white', '#E9E9E4', 3.4, 3.4, (.24, .76), (.32, .74))
facade('far_dent', '#EFEFEC', 2.3, 3.7, (.30, .70), (.20, .86), mullion=2)
facade('far_grey', '#A9ABAA', 3.6, 3.7, (.10, .90), (.30, .72), mullion=3)
facade('far_beige', '#D3C7AE', 3.6, 3.6, (.18, .82), (.32, .74))
facade('far_brick', '#A9694C', 3.2, 3.6, (.22, .78), (.28, .76), band='#D8CFC0')
facade('far_arch', '#B0654A', 4.0, 4.2, (.18, .82), (.22, .80), mullion=3, band='#E6E2D8')
facade('far_fins', '#E8E8E3', 1.6, 3.6, (.30, .98), (.12, .88), mullion=1, band='#F2F2EE')
facade('far_hall', '#E9E4D8', 3.0, 3.8, (.26, .74), (.18, .80), mullion=2)
facade('far_glass', '#9FB2BA', 1.8, 3.6, (.04, .96), (.05, .95), glass='#24404C', mullion=1)
facade('far_metal', '#C9CDCD', 5.0, 4.5, (.35, .65), (.55, .80), mullion=2, rough=.5)
facade('house_wall', '#E0DACB', 3.1, 3.1, (.30, .70), (.32, .74), mullion=2, lit=.45)
mats.plain('grey_plain', '#8F9294', .8)
mats.plain('roof_grey', '#8B9092', .6)
mats.plain('roof_dark', '#5B4B45', .7)
mats.plain('roof_blue', '#3E5F9A', .55)
mats.plain('roof_white', '#E6E8E6', .45)
mats.plain('canopy_purple', '#5A3A92', .5)
mats.plain('lattice', '#A3A6A3', .5)
mats.plain('rail_green', '#1E4637', .5)
mats.plain('bridge_red', '#A2453B', .6)
mats.plain('deck', '#A8A7A2', .85)
mats.plain('glass_far', '#1B2A33', .08, grain=0)


@mats.define('tower_white')
def _(g):
    """Clean pale plaster of the leaning tower: a third of the rain marks of the bridges, one thin joint per storey."""
    uv = g.uv()
    c = mats.stains(g, uv, '#CDD0CF', .4, 30, 0)
    joint = g.lt(g.fract(g.div(g.sub(g.xyz(uv)[1], 3.45), 3.65)), .012)
    g.out(g.bsdf(base=g.mix(g.mul(joint, .5), c, '#8B8F90'), rough=.75))
    return '#CDD0CF'


@mats.define('container_box')
def _(g):
    """Shipping container, colour from the face attribute rnd."""
    r = g.new('ShaderNodeValToRGB', {0: g.attr('rnd')}, None)
    r.color_ramp.interpolation = 'CONSTANT'
    L = ('#C9A227', '#DAD9D3', '#8E3527', '#2F5F8E', '#B9612B', '#6E7376', '#C9A227', '#35604E')
    for k, h in enumerate(L):
        e = r.color_ramp.elements[k] if k < 2 else r.color_ramp.elements.new(k/len(L))
        e.position, e.color = k/len(L), (*mats.lin(h), 1)
    c = g.mix(g.mul(g.step(g.noise(g.uv(), .8, 5, .7), .5, .75), .4), r.outputs[0], '#7A6A5C')
    g.out(g.bsdf(base=c, rough=.55, normal=g.bump(g.m('SINE', g.mul(g.xyz(g.uv())[0], 22)), .5, .03)))
    return '#C9A227'


@mats.define('far_roof')
def _(g):
    """Flat concrete roof with patches of water stain."""
    uv = g.uv()
    rnd = g.add(g.attr('rnd'), g.new('ShaderNodeObjectInfo', out=None).outputs['Random'])
    c = g.mix(rnd, '#BFBDB6', '#8F9090')
    c = g.mix(g.mul(g.step(g.noise(uv, .16, 6, .7), .42, .68), .6), c, '#6A675F')
    g.out(g.bsdf(base=c, rough=.9))
    return '#A9A8A2'


@mats.define('house_roof')
def _(g):
    """Tiles or metal sheets, colour per house."""
    rnd = g.fract(g.mul(g.new('ShaderNodeObjectInfo', out=None).outputs['Random'], 7.31))
    r = g.new('ShaderNodeValToRGB', {0: rnd}, None)
    r.color_ramp.interpolation = 'CONSTANT'
    L = ('#9A4B36', '#7D7F80', '#8A4A3A', '#B9BDBD', '#6E5B50', '#3F6A8E', '#A65A3E', '#577A62')
    for k, h in enumerate(L):
        e = r.color_ramp.elements[k] if k < 2 else r.color_ramp.elements.new(k/len(L))
        e.position, e.color = k/len(L), (*mats.lin(h), 1)
    q = g.obj()
    c = g.mix(g.mul(g.step(g.noise(q, .7, 5, .7), .4, .75), .5), r.outputs[0], '#5D554C')
    g.out(g.bsdf(base=c, rough=.7, normal=g.bump(g.m('SINE', g.mul(g.add(g.xyz(q)[0], g.xyz(q)[1]), 18)), .3, .03)))
    return '#9A4B36'


@mats.define('suburb')
def _(g):
    """Ground between houses: yards, weeds, bare earth."""
    uv = g.uv()
    cell = g.v('FLOOR', g.scale(g.v('ADD', uv, g.v('SCALE', g.noise(uv, .03, 3, color=True), scale=9)), (1/17, 1/13, 1)))
    r = g.new('ShaderNodeValToRGB', {0: g.rand(cell)}, None)
    r.color_ramp.interpolation = 'CONSTANT'
    L = ('#5E7A35', '#8B8A80', '#4C6B2A', '#9B9181', '#6E8440', '#7F7F78', '#58722F')
    for k, h in enumerate(L):
        e = r.color_ramp.elements[k] if k < 2 else r.color_ramp.elements.new(k/len(L))
        e.position, e.color = k/len(L), (*mats.lin(h), 1)
    c = g.mix(g.mul(g.step(g.noise(uv, .09, 6, .7), .45, .62), .75), r.outputs[0], '#3F5C26')
    g.out(g.bsdf(base=c, rough=1.0, spec=.1))
    return '#5E7A35'


@mats.define('pond')
def _(g):
    p = g.obj()
    c = g.mix(g.noise(p, .06, 4), '#4B5B3E', '#66714A')
    g.out(g.bsdf(base=c, rough=.10, ior=1.33, normal=g.bump(g.noise(p, 1.2, 4), .12, .05)))
    return '#5B6A46'


@mats.define('farland_rim', surface_render_method='BLENDED')
def _(g):
    """Last kilometres of the country. They dissolve into the sky picture, so the horizon is soft under every sky and in thin haze."""
    color = mats.DEFS['farland'](g)
    end = next(n for n in g.t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0]
    far = g.m('MAXIMUM', g.div(g.sub(g.v('LENGTH', g.world_pos()), RIM), 4200), 0)
    far = g.sub(1, g.m('EXPONENT', g.mul(g.m('POWER', far, 1.5), -1)))
    g.t.links.new(g.new('ShaderNodeMixShader', {0: far, 1: end.links[0].from_socket, 2: g.new('ShaderNodeBsdfTransparent')}), end)
    return color


mats.textured('bare', 'gravel_embedded_concrete', 3.0, '#E9D3AE', '#CBB28C', .5, .95, .4, grey=.5, patch=('#A58D68', .5))
mats.textured('ballast', 'brown_mud_leaves_01', 4.0, '#C9A48C', '#9A8172', .5, .95, .4, grey=.35, patch=('#6F665C', .6))
mats.textured('gravel_red', 'gravel_embedded_concrete', 2.0, '#D9B9AE', '#C39C92', .5, .9, .3, grey=.6)


@mats.define('court')
def _(g):
    q = g.xyz(g.uv())
    c = g.mix(g.gt(g.noise(g.uv(), .05, 1), .5), '#C9703C', '#3E6E8E')
    g.out(g.bsdf(base=c, rough=.8))
    return '#C9703C'


# ------------------------------------------------------------------ ground
LAND = {'industrial': 'yard', 'commercial': 'yard', 'residential': 'suburb', 'pitch': 'field', 'orchard': 'field', 'garden': 'field', 'park': 'field', 'grass': 'field', 'meadow': 'field',
        'recreation_ground': 'field', 'wood': 'field', 'scrub': 'field', 'grassland': 'field', 'brownfield': 'bare', 'construction': 'bare', 'track': 'dirt'}
ROAD = {'motorway': 'asphalt', 'motorway_link': 'asphalt', 'primary': 'asphalt', 'primary_link': 'asphalt', 'secondary': 'asphalt', 'secondary_link': 'asphalt', 'tertiary': 'asphalt', 'unclassified': 'asphalt'}
WIDE = {'motorway': 17.0, 'secondary': 10.5, 'secondary_link': 6.5}
MOTORWAY, FRONTAGE = (19, 60), (237, 239)      # the long pieces beside the campus, southern line first
MAIN_ROAD = {21, 29, 30, 31, 219, 220, 221, 222, 223, 232, 233, 234, 235, 616, 617, 818, 819, 820, 821, 828, 829}      # pieces of Chalong Krung Road that are drawn by hand


def box_inside(b, x, y):
    return b[0] < x < b[2] and b[1] < y < b[3]


def lines(W0, which):
    """Long roads by index, all drawn from west to east."""
    return [W0['roads'][i]['p'] if W0['roads'][i]['p'][0][0] < W0['roads'][i]['p'][-1][0] else W0['roads'][i]['p'][::-1] for i in which]


def main_road(T):
    """Centre lines of Chalong Krung Road drawn by hand: west part, east part, bridge."""
    c = T['chalong_krung']
    west = smooth_line([[-338.6, -287.9]]+c['centre'][2:], 5)
    return west, smooth_line(c['east'], 5), c


def keep_road(i, r):
    """OSM roads that are drawn. The hand-drawn area has its own ground, the main road its own line."""
    if i in MAIN_ROAD:
        return False
    m = r['p'][len(r['p'])//2]
    a, b = r['p'][0], r['p'][-1]
    if r['k'] in ('service', 'residential', 'unclassified'):
        return not (box_inside(CLEAR, *m) or (box_inside(CLEAR, *a) and box_inside(CLEAR, *b)))
    return True


def ground(plan, W0, T):
    """Country, water, roads and campus ground, lowest first."""
    for r, mat, layer in ((14000, 'farland_rim', 'Country rim'), (RIM, 'farland', 'Country')):
        plan.add([(r*math.cos(math.pi*i/32), r*math.sin(math.pi*i/32)) for i in range(64)], mat, 0.0, None, layer)
    order = {'residential': 0, 'industrial': 1, 'commercial': 1}
    for q in sorted((q for q in W0['land'] if q['k'] in LAND), key=lambda q: order.get(q['k'], 2)):
        plan.add(q['p'], LAND[q['k']])
    # green verge under the motorway, then water, roads, campus
    for line in lines(W0, MOTORWAY):
        for p, uv in quads(line, 26, -26):
            plan.add(p, 'field')
    for p in W0['water']:
        plan.add(p, 'pond', -.7)
    for w in W0['waterways']:
        if any(box_inside((-430, -300, 330, 80), *q) for q in w['p']):
            continue
        for p, _ in quads(w['p'], *((s*{'river': 14, 'canal': 5}.get(w['k'], 1.8)) for s in (1, -1))):
            plan.add(p, 'canal', -.8)
    for a in T['areas']:
        plan.add(a['poly'], {'gravel': 'ballast'}.get(a['mat'], a['mat']), a.get('z', 0.0))
    rank = ('service', 'residential', 'unclassified', 'tertiary', 'secondary_link', 'secondary', 'primary_link', 'primary', 'motorway_link', 'motorway')
    roads = [r for i, r in enumerate(W0['roads']) if keep_road(i, r)]
    for l in W0['rail']:
        for p, uv in quads(l, 2.1, -2.1):
            plan.add(p, 'ballast', .12, uv)
    for r in sorted(roads, key=lambda r: rank.index(r['k'])):
        w = WIDE.get(r['k'], r['w'])
        for p, uv in quads(r['p'], w/2, -w/2):
            plan.add(p, ROAD.get(r['k'], 'road_concrete'), 0.0, uv)
    paint = grounds.Paint(plan, 'mark')
    for line in lines(W0, MOTORWAY):
        for d in (-7.6, 7.6):
            paint.line(line, .2, 'white', d)
        for d in (-3.6, 0, 3.6):
            paint.dash(part(line, *span(line, -520, 560)), .18, 'white', 3, 9, 0, d)
    for line in lines(W0, FRONTAGE):
        paint.dash(part(line, *span(line, -450, 450)), .16, 'white', 3, 9)
    west, east, c = main_road(T)
    h, pv, md = c['half_width'], c['pavement'], c['median']
    for line in (west, east):
        for p, uv in quads(line, h+pv, -h-pv):
            plan.add(p, 'pavement', .16, uv)
        for p, uv in quads(line, h, -h):
            plan.add(p, 'asphalt', 0.0, uv)
        for s in (1, -1):
            for p, uv in quads(line, s*h+.09, s*h-.09):
                plan.add(p, 'kerb', .17, uv)
            paint.line(line, .12, 'white', s*(h-.5))
            paint.line(line, .12, 'yellow', s*(md+.45))
            for k in (3.9, 7.1):
                paint.dash(line, .12, 'white', 3, 6, 0, s*k)
        for p, uv in quads(line, md, -md):
            plan.add(p, 'soil', .18, uv)


def span(line, x0, x1):
    """Distances along a west-east line where it passes two x values."""
    d, out = 0.0, []
    for x in (x0, x1):
        d = 0.0
        for p, q in zip(line, line[1:]):
            if p[0] <= x <= q[0]:
                k = (x-p[0])/(q[0]-p[0])
                out.append(d+k*math.hypot(q[0]-p[0], q[1]-p[1]))
                break
            d += math.hypot(q[0]-p[0], q[1]-p[1])
    return out if len(out) == 2 else (0, length(line))


# ------------------------------------------------------------------ buildings
def rect_of(poly):
    x0, y0, x1, y1 = bounds(poly)
    return abs(abs(area(poly))-(x1-x0)*(y1-y0)) < .03*(x1-x0)*(y1-y0)


def hip(g, x0, y0, x1, y1, z, mat, over=.7, pitch=.52, m=None):
    """Hip roof over a rectangle, optionally moved by a matrix."""
    x0, y0, x1, y1 = x0-over, y0-over, x1+over, y1+over
    w, d = x1-x0, y1-y0
    r = min(w, d)/2
    h = r*pitch
    if w >= d:
        a, b = (x0+r, (y0+y1)/2, z+h), (x1-r, (y0+y1)/2, z+h)
        F = [[(x0, y0, z), (x1, y0, z), b, a], [(x1, y1, z), (x0, y1, z), a, b], [(x0, y1, z), (x0, y0, z), a], [(x1, y0, z), (x1, y1, z), b]]
    else:
        a, b = ((x0+x1)/2, y0+r, z+h), ((x0+x1)/2, y1-r, z+h)
        F = [[(x1, y0, z), (x1, y1, z), b, a], [(x0, y1, z), (x0, y0, z), a, b], [(x0, y0, z), (x1, y0, z), a], [(x1, y1, z), (x0, y1, z), b]]
    F.append([(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)])
    for f in F:
        f = [q for i, q in enumerate(f) if q != f[i-1]]
        if len(f) > 2:
            g.face([tuple(m @ Vector(q)) for q in f] if m else f, mat)


def block(g, poly, z0, h, wall, roof='far_roof', solar=(), parapet=.9, clutter=None, seed=0.0):
    """Building with a parapet, a sunken roof, solar panels and a few roof units."""
    p = ccw(poly)
    g.rnd = seed
    g.prism(p, z0, h, wall, cap=False, bottom=z0 > .5)
    q = inset(p, .3)
    for i in range(len(p)):
        j = (i+1) % len(p)
        g.face([(*p[i], h), (*p[j], h), (*q[j], h), (*q[i], h)], 'deck')
        g.face([(*q[i], h), (*q[j], h), (*q[j], h-parapet), (*q[i], h-parapet)], 'deck')
    g.face([(*c, h-parapet) for c in q], roof)
    for s in solar:
        x0, y0, x1, y1 = bounds(s)
        n = max(1, round((y1-y0)/4.6))
        for k in range(n):
            a = y0+(y1-y0)*k/n
            g.box(x0, a, h-parapet+.35, x1, a+(y1-y0)/n-.5, h-parapet+.42, 'solar')
    if clutter:
        x0, y0, x1, y1 = bounds(q)
        for _ in range(max(2, int(abs(area(p))/160))):
            x, y = clutter.uniform(x0+1, x1-3), clutter.uniform(y0+1, y1-3)
            w, d, t = clutter.uniform(1, 3), clutter.uniform(1, 2.4), clutter.uniform(.8, 2.0)
            c = [(x, y), (x+w, y), (x+w, y+d), (x, y+d)]
            if all(inside(q, *e) for e in c) and not any(box_inside(bounds(s), x+w/2, y+d/2) for s in solar):
                g.box(x, y, h-parapet, x+w, y+d, h-parapet+t, 'roof_grey' if clutter.random() < .6 else 'roof_white', 'z')
    g.rnd = None


STYLE = {'strip': 'far_strip', 'white': 'far_white', 'white_roof': 'far_white', 'dent': 'far_dent', 'grey': 'far_grey', 'beige': 'far_beige', 'brick': 'far_brick', 'arches': 'far_arch', 'fins': 'far_fins',
         'hall': 'far_hall', 'glass': 'far_glass', 'metal': 'far_metal', 'blue_roof': 'far_metal', 'grey_plain': 'grey_plain', 'house': 'house_wall'}


def campus(T, r):
    """Buildings drawn by hand, one object each."""
    for i, b in enumerate(T['buildings']):
        g, s = Geo(), b['style']
        p, x = ccw(b['poly']), bounds(b['poly'])
        if s in ('canopy', 'carport', 'platform', 'bridge'):
            top = {'canopy': 'roof_white', 'carport': 'rail_green', 'platform': 'roof_red', 'bridge': 'bridge_white'}[s]
            g.prism(p, b['z'], b['h'], top)
            if s == 'canopy':
                for a, c in zip(p, p[1:]+p[:1]):
                    g.strip([a, c], .12, b['h']-.02, 'canopy_purple', .1)
            step = 7 if s != 'platform' else 12
            for k in range(int((x[2]-x[0])/step)+1):
                for y in ((x[1]+.6, x[3]-.6) if x[3]-x[1] > 3 else ((x[1]+x[3])/2,)):
                    a = min(x[0]+.5+k*step, x[2]-.5)
                    g.box(a-.12, y-.12, 0, a+.12, y+.12, b['z'], 'deck' if s != 'carport' else 'rail_green', 'zZ')
        elif b.get('roof', '').startswith('hip') and rect_of(p):
            g.rnd = i*.137 % 1
            g.prism(p, b['z'], b['h'], STYLE[s], cap=False, bottom=False)
            g.rnd = None
            hip(g, *x, b['h'], {'hip_red': 'roof_red', 'hip_dark': 'roof_dark', 'hip_grey': 'roof_grey'}.get(b['roof'], 'roof_grey'), 1.0, .62)
        else:
            roof = {'white_roof': 'roof_white', 'blue_roof': 'roof_blue', 'metal': 'roof_white'}.get(s, 'far_roof')
            block(g, inset(p, -.04), b['z'], b['h'], STYLE[s], 'roof_red' if b.get('roof') == 'flat_red' else roof, b.get('solar', ()), .3 if s in ('metal', 'white_roof', 'blue_roof') else .9,
                  r if s not in ('metal', 'white_roof', 'blue_roof', 'hall') else None, i*.137 % 1)
        g.build(b['name'], W+'Campus' if b['poly'][0][1] < 62 else W+'North of the motorway')


def tower(T, text):
    """Learning tower on the other side of the road: a white slab that leans to the west, louvres between thin shelves, terraces to the
    east and a steel lattice that climbs up there. Measured in photo T03 with rays on the plane of the north face (y -84, about 0.3 m).
    The traced file still has the slant of the satellite picture in it, so its roof lies 15 m too far west."""
    top, high, lean, w, g = 43.6, 3.65, .2, 'tower_white', Geo()
    ys, yn = -115.3, -85.0
    east = lambda z: -77.4+lean*(top-z)

    def louvres(at, start, step, n, z0, z1):
        """Dark glass with n turned white panels in front. at: point on the wall for a distance along it and a distance outwards."""
        q = [at(start, .05), at(start-step*n-.35, .05)]
        g.face([(*q[0], z0), (*q[1], z0), (*q[1], z1), (*q[0], z1)], 'glass_far')
        for i in range(n):
            a, b = start-.35-step*i, start-step*(i+1)
            c = [at(a, .1), at(a, .5), at(b, .22), at(b, .12)]
            for j in range(3):
                g.face([(*c[j], z0), (*c[j+1], z0), (*c[j+1], z1), (*c[j], z1)], w)
    for k in range(12):
        z1, move = top-high*k, lean*high*k
        z0, x = max(z1-high, 0), -94.9+move
        a, b = east(z0), east(z1)
        g.face([(x, yn, z0), (a, yn, z0), (b, yn, z1), (x, yn, z1)][::-1], w)
        g.face([(x, ys, z0), (a, ys, z0), (b, ys, z1), (x, ys, z1)], w)
        g.face([(x, yn, z0), (x, ys, z0), (x, ys, z1), (x, yn, z1)], w)
        g.face([(a, ys, z0), (a, yn, z0), (b, yn, z1), (b, ys, z1)], 'far_glass')
        louvres(lambda s, o: (s, yn+o), -81.1+move, 1.96, 5, z0, z1-.16)
        louvres(lambda s, o: (x-o, s), yn-3.2, 1.96, 12, z0, z1-.16)
        for x0, y0, x1, y1 in ((x-1.1, yn, b if k == 0 else -79.0+lean*high*(k-1), yn+1.0), (x-1.1, ys, x, yn)):      # shelf, runs around the corner
            g.box(x0, y0, z1-.16, x1, y1, z1, w, 'z')
            g.face([(x0, y1, z1-.16), (x1, y1, z1-.16), (x1, y0, z1-.16), (x0, y0, z1-.16)], 'grey_plain')
    g.face([(-94.9, ys, top), (east(top), ys, top), (east(top), yn, top), (-94.9, yn, top)], 'far_roof')
    for z, d, y0, y1 in ((37.6, 1.8, -98, -88), (30.6, 3.4, -100, -87), (28.2, 1.9, -96, -88), (24.7, 3.6, -104, -88), (21.0, 3.0, -100, -87), (17.4, 3.4, -106, -88)):
        g.box(east(z)-.8, y0, z-.3, east(z)+d, y1, z, w)                 # terraces with a white parapet
        g.box(east(z)+d-.12, y0, z, east(z)+d, y1, z+1.15, w, 'z')
        for y in (y0, y1-.12):
            g.box(east(z)-.8, y, z, east(z)+d-.12, y+.12, z+1.15, w, 'zxX')
    for j in range(7):                                                  # roof: open frame, two cooling units and an orange statue
        g.box(-94.2, -113-.07+j*3, top+2.4, -86.6, -113+.07+j*3, top+2.6, w)
    for x in (-94.0, -90.4, -86.8):
        g.box(x-.09, -113.2, top+2.2, x+.09, -94.8, top+2.4, w)
        for y in (-113, -95):
            g.box(x-.09, y-.09, top, x+.09, y+.09, top+2.2, w, 'zZ')
    for x in (-80.2, -83.0):
        g.cyl(x, -87.6, top, top+1.5, .85, 'roof_grey', 12)
    g.cyl(-92.6, -85.6, top, top+1.7, .75, 'paint_orange', 10, .45)
    g.cyl(-92.6, -85.6, top+1.7, top+2.5, .32, 'paint_orange', 8, .2)
    g.build('Learning tower', W+'Campus')
    g, L = Geo(), smooth_line([(-73.9, 47.0), (-73.6, 42.0), (-72.9, 37.2), (-71.7, 34.0), (-70.3, 30.9), (-68.0, 26.8), (-65.0, 22.4), (-60.5, 18.2), (-54, 15.4), (-45, 13.5), (-36, 12.7)], 2)
    ya, yb = -107, -84.5
    m = 8
    P = [[(x, ya+(yb-ya)*j/m+(1.2 if i % 2 else 0), z+min(.9, (47-z)*.06)*math.sin(j*1.1+i*.35)) for j in range(m+1)] for i, (x, z) in enumerate(L)]
    for i in range(len(P)):
        g.tube(P[i], .13, 'lattice', 5)
        if i+1 < len(P):
            for j in range(m+1):
                g.tube([P[i][j], P[i+1][j]], .13, 'lattice', 4, caps=False)
                if j < m:
                    g.tube([P[i][j], P[i+1][j+1]] if (i+j) % 2 else [P[i][j+1], P[i+1][j]], .09, 'lattice', 4, caps=False)
    for x, y in ((-44, -92), (-44, -107), (-60, -92), (-60, -107)):       # branching columns
        z = 13.2 if x > -50 else 17.4
        g.tube([(x, y, -.3), (x, y, z-5)], .32, 'tower_white', 8)
        for dx, dy in ((-4, -3), (4, -3), (4, 3), (-4, 3)):
            g.tube([(x, y, z-5), (x+dx, y+dy, z)], .16, 'tower_white', 6)
    g.build('Lattice canopy', W+'Campus')


def footbridges(T, text):
    for b in T['footbridges']:
        g = Geo()
        (x0, y0), (x1, y1), z, w = b['from'], b['to'], b['z'], b['width']
        red = b['look'] == 'red'
        body, side = ('bridge_red', 'bridge_red') if red else ('deck', 'bridge_white')
        L = math.hypot(x1-x0, y1-y0)
        ang = math.atan2(y1-y0, x1-x0)
        k = Geo()
        k.box(0, -w/2, z-.7, L, w/2, z, body)
        for s in (-1, 1):
            k.box(0, s*w/2-.05, z-.05, L, s*w/2+.05, z+1.15, side)
        if b['roof']:
            k.box(-.4, -w/2-.5, z+3.0, L+.4, w/2+.5, z+3.15, 'bridge_red')
            for i in range(int(L/4)+1):
                for s in (-1, 1):
                    k.box(i*4-.06, s*w/2-.06, z+1.1, i*4+.06, s*w/2+.06, z+3.0, 'bridge_red', 'zZ')
        for x in (1.0, L/2, L-1.0):
            k.box(x-.45, -w/2+.3, 0, x+.45, w/2-.3, z-.7, 'deck', 'zZ')
        n = 30
        for x in (0, L-1.8):                                             # stairs along the pavement
            for i in range(n-1):
                y, t = w/2+i*.34, .16+(z-.16)*(1-(i+1)/n)                # the pavement lies at .16
                k.box(x, y, max(t-.35, 0), x+1.8, y+.34, t, 'deck')
            for e in (x, x+1.74):
                f = [(e, w/2, z-.3), (e, w/2+n*.34, 0), (e, w/2+n*.34, 1.0), (e, w/2, z+1.15)]
                k.face(f, side)
                k.face([(p[0]+.06, *p[1:]) for p in f[::-1]], side)
        g.add(k, matrix(x0, y0, 0, ang))
        g.build(b['id'], W+'Bridges')
        if not red:
            for s, r in ((1, math.pi/2), (-1, -math.pi/2)):
                text('Footbridge lettering', '"The World Master of Innovation"', 'letters_dark', (x0+s*(w/2+.07), (y0+y1)/2, z+.32), (math.pi/2, 0, r), 9.5, .42, W+'Bridges', .01, 'Kanit-SemiBold.ttf')


def flyover(T):
    """Bridge of Chalong Krung Road over the motorway."""
    c = T['chalong_krung']
    P = smooth_line([q[:2] for q in c['flyover']], 8)
    D = [0.0]
    for p, q in zip(P, P[1:]):
        D.append(D[-1]+math.hypot(q[0]-p[0], q[1]-p[1]))
    kd = [D[i*8] for i in range(len(c['flyover']))]
    Z = [max(z, .02) for z in np.interp(D, kd, [q[2] for q in c['flyover']])]
    h, g = c['half_width'], Geo()
    ring = [(offset(P, d), dz) for d, dz in ((h+.5, 1.0), (h+.2, 1.0), (h+.2, .0), (-h-.2, .0), (-h-.2, 1.0), (-h-.5, 1.0), (-h-.5, -1.1), (h+.5, -1.1))]
    for i in range(len(P)-1):
        for k in range(len(ring)):
            (A, a), (B, b) = ring[k], ring[(k+1) % len(ring)]
            low = lambda i, dz: max(Z[i]+dz, 0) if dz < 0 else Z[i]+dz
            if k != 2:                                                  # the road surface follows below
                f = [(*A[i], low(i, a)), (*B[i], low(i, b)), (*B[i+1], low(i+1, b)), (*A[i+1], low(i+1, a))]
                g.face(f, 'deck', [(D[i], a), (D[i], b), (D[i+1], b), (D[i+1], a)])
    strips, side = [], h+.2                                             # paint is a strip of the surface itself, a second layer would flicker this far away
    for s, m, every in ((h-.5, 'mark_white', 1), (7.0, 'mark_white', 2), (3.7, 'mark_white', 2), (.55, 'mark_yellow', 1), (-.55, 'mark_yellow', 1), (-3.7, 'mark_white', 2), (-7.0, 'mark_white', 2), (-h+.5, 'mark_white', 1)):
        strips += [(side, s+.07, 'asphalt', 1), (s+.07, s-.07, m, every)]
        side = s-.07
    for a, b, m, every in strips+[(side, -h-.2, 'asphalt', 1)]:
        L, R = offset(P, a), offset(P, b)
        for i in range(len(P)-1):
            g.face([(*L[i], Z[i]), (*R[i], Z[i]), (*R[i+1], Z[i+1]), (*L[i+1], Z[i+1])], m if i % every == 0 else 'asphalt', [(D[i], a), (D[i], b), (D[i+1], b), (D[i+1], a)])
    for x, y, a, d in along(P, 26, 34):
        z = float(np.interp(d, D, Z))
        if z > 3:
            n = matrix(x, y, 0, a)
            k = Geo()
            for s in (-5, 5):
                k.box(-.8, s-1.0, 0, .8, s+1.0, z-2.2, 'deck', 'zZ')
            k.box(-1.0, -h, z-2.2, 1.0, h, z-1.05, 'deck')
            g.add(k, n)
    g.build('Flyover', W+'Bridges')
    return P, Z, D


def osm_buildings(W0, T, r):
    """The other buildings of the map in a few objects, look per building from the face attribute rnd."""
    G = {}
    own = [ccw(b['poly']) for b in T['buildings']]
    done = []
    for b in W0['buildings']:
        p = ccw(b['p'])
        a = abs(area(p))
        if a < 12 or len(p) < 3:
            continue
        x, y = sum(q[0] for q in p)/len(p), sum(q[1] for q in p)/len(p)
        if box_inside((-350, -300, 345, 62), x, y) or any(inside(q, x, y) for q in own):
            continue
        k = b['k']
        h = b.get('h') or {'house': 5.5, 'residential': 7, 'apartments': 24, 'dormitory': 20, 'university': 15, 'retail': 7, 'commercial': 11, 'industrial': 10, 'temple': 11, 'roof': 5, 'school': 11,
                           'stadium': 14, 'church': 10, 'office': 16, 'hospital': 20}.get(k, 5.5 if a < 160 else 8 if a < 600 else 12)
        h *= 1 if b.get('h') else r.uniform(.85, 1.2)
        look = r.choice(('far_strip', 'far_white', 'far_beige', 'far_white') if h > 9 else ('house_wall', 'house_wall', 'far_white', 'far_metal'))
        g = G.setdefault('Tall buildings' if h > 9 else 'Low buildings', Geo())
        seed = r.random()
        if h < 13 and rect_of(p) and a < 500:
            g.rnd = seed
            g.prism(p, 0, h, look, cap=False, bottom=False)
            g.rnd = None
            hip(g, *bounds(p), h, r.choice(('roof_red', 'roof_grey', 'roof_dark', 'roof_red', 'roof_blue')))
        elif len(p) < 12 and a > 60:
            block(g, p, 0, h, look, r.choice(('far_roof', 'far_roof', 'roof_white', 'roof_grey')), parapet=.7, clutter=r if h > 9 else None, seed=seed)
        else:
            g.rnd = seed
            g.prism(p, 0, h, look, top='far_roof', bottom=False)
            g.rnd = None
        done.append(p)
    for k, g in G.items():
        g.build(k, W+'Town')
    return done


def house_meshes():
    """Small detached houses, a row of shops and a shed."""
    out = []
    for i, (w, d, h, kind) in enumerate(((8, 9, 6.0, 'hip'), (9, 11, 3.4, 'hip'), (7, 12, 6.2, 'hip'), (10, 8, 3.3, 'hip'), (12, 11, 9.6, 'flat'), (16, 10, 6.6, 'flat'), (9, 14, 4.2, 'shed'))):
        g = Geo()
        q = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]
        if kind == 'flat':
            block(g, q, 0, h, 'house_wall', 'far_roof', parapet=.6)
        else:
            g.prism(q, 0, h, 'house_wall' if kind == 'hip' else 'far_metal', cap=False, bottom=False)
            hip(g, -w/2, -d/2, w/2, d/2, h, 'house_roof', .8, .55 if kind == 'hip' else .22)
        if kind == 'hip':                                                # porch or car roof
            g.box(w/2, -d/2, 2.5, w/2+2.6, d/2-2, 2.62, 'house_roof')
            for y in (-d/2+.2, d/2-2.2):
                g.box(w/2+2.4, y, 0, w/2+2.5, y+.1, 2.5, 'deck', 'zZ')
        out.append(g.mesh(f'House {i+1}'))
    return out


class Mask:
    """Raster of places that are taken, 2 m per cell."""

    def __init__(self, half=1800, step=2.0):
        self.h, self.s, self.n = half, step, int(2*half/step)
        self.a = np.zeros((self.n, self.n), bool)

    def fill(self, poly, value=True):
        p = np.array([q[:2] for q in poly], float)
        i0, j0 = np.floor((p.min(0)+self.h)/self.s).astype(int)
        i1, j1 = np.ceil((p.max(0)+self.h)/self.s).astype(int)+1
        i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, self.n), min(j1, self.n)
        if i1 <= i0 or j1 <= j0:
            return
        X, Y = np.meshgrid(np.arange(i0, i1)*self.s-self.h+self.s/2, np.arange(j0, j1)*self.s-self.h+self.s/2, indexing='ij')
        c = np.zeros(X.shape, bool)
        for a, b in zip(p, np.roll(p, -1, 0)):
            if a[1] == b[1]:
                continue
            c ^= ((a[1] > Y) != (b[1] > Y)) & (X < (b[0]-a[0])*(Y-a[1])/(b[1]-a[1])+a[0])
        self.a[i0:i1, j0:j1][c] = value

    def taken(self, x, y):
        i = ((np.asarray(x)+self.h)/self.s).astype(int)
        j = ((np.asarray(y)+self.h)/self.s).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < self.n) & (j < self.n)
        out = np.ones(np.shape(i), bool)
        out[ok] = self.a[i[ok], j[ok]]
        return out


def masks(W0, T, done):
    """What is taken for houses and for trees."""
    m = Mask()
    m.fill([(NEAR[0], NEAR[1]), (NEAR[2], NEAR[1]), (NEAR[2], NEAR[3]), (NEAR[0], NEAR[3])])
    for r in W0['roads']:
        w = WIDE.get(r['k'], r['w'])/2+1.2
        for p, _ in quads(r['p'], w, -w):
            m.fill(p)
    for w in W0['waterways']:
        for p, _ in quads(w['p'], 5, -5):
            m.fill(p)
    for p in W0['water']+done+[b['poly'] for b in T['buildings']]+[[(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])] for q in T['containers']]:
        m.fill(p)
    for a in T['areas']:
        if a['mat'] in ('pond', 'canal', 'asphalt', 'road_concrete', 'court', 'gravel', 'bare', 'pavement', 'gravel_red', 'herringbone'):
            m.fill(a['poly'])
    for line in main_road(T)[:2]:
        for p, _ in quads(line, 12, -12):
            m.fill(p)
    for p, _ in quads([q[:2] for q in T['chalong_krung']['flyover']], 13, -13):
        m.fill(p)
    for l in W0['rail']:
        for p, _ in quads(l, 4, -4):
            m.fill(p)
    return m


def houses(W0, T, m, r):
    """Rows of houses along the small roads."""
    from plants import instances
    P, turn, size, kind = [], [], [], []
    town = [q['p'] for q in W0['land'] if q['k'] == 'residential']+[a['poly'] for a in T['areas'] if a['mat'] == 'suburb']
    block_ = [q['p'] for q in W0['land'] if q['k'] in ('industrial', 'commercial', 'orchard', 'farmland', 'wood', 'park', 'pitch')]
    for w in W0['roads']:
        if w['k'] not in ('residential', 'service', 'unclassified', 'tertiary') or length(w['p']) < 40:
            continue
        mid = w['p'][len(w['p'])//2]
        dense = any(inside(q, *mid) for q in town)
        chance = .85 if dense else .55 if w['k'] == 'residential' else .16
        for x, y, a, d in along(w['p'], 13.5, r.uniform(3, 9)):
            for s in (1, -1):
                if r.random() > chance or abs(x) > 1750 or abs(y) > 1750:
                    continue
                k = r.choice((0, 0, 1, 1, 2, 3, 3, 4, 5, 6)) if dense else r.choice((0, 1, 1, 3, 3, 6))
                o = w['w']/2+8.5+r.uniform(0, 3)
                hx, hy = x-math.sin(a)*o*s, y+math.cos(a)*o*s
                if box_inside((-430, -330, 345, 62), hx, hy) or any(inside(q, hx, hy) for q in block_):
                    continue
                t = a+(math.pi if s > 0 else 0)+r.uniform(-.06, .06)
                c, n = math.cos(t), math.sin(t)
                pts = np.array([(hx+u*c-v*n, hy+u*n+v*c) for u in (-6, -3, 0, 3, 6) for v in (-6.5, -3, 0, 3, 6.5)])
                if m.taken(pts[:, 0], pts[:, 1]).any():
                    continue
                q = [(hx+u*c-v*n, hy+u*n+v*c) for u, v in ((-6.5, -7), (6.5, -7), (6.5, 7), (-6.5, 7))]
                m.fill(q)
                P.append((hx, hy, 0))
                turn.append(t)
                size.append(r.uniform(.88, 1.1))
                kind.append(k)
    instances('Houses', W+'Town', P, turn, size, kind, house_meshes())
    return len(P)


def containers(T, r):
    """Stacks of the container yard."""
    for i, (x0, y0, x1, y1, n) in enumerate(T['containers']):
        g = Geo()
        cols, rows = max(1, round((x1-x0)/12.4)), max(1, round((y1-y0)/2.6))
        for a in range(cols):
            t = n
            for b in range(rows):
                if r.random() < .22:
                    t = max(1, min(n+1, t+r.choice((-1, 1))))
                if r.random() < .06:
                    continue
                x, y = x0+a*12.4, y0+b*2.6
                for k in range(t):
                    g.rnd = r.random()
                    g.box(x, y, k*2.6, x+12.19, y+2.44, k*2.6+2.59, 'container_box', 'z')
        g.rnd = None
        g.build(f'Container stack {i+1:02d}', W+'North of the motorway')


def trees(W0, T, m, r):
    """Trees of the hand-drawn zones, of the map areas, and loose ones along roads and fields."""
    from plants import far_tree, instances
    rng = np.random.default_rng(11)
    P, S = [], []

    def scatter(poly, per100, h0, h1, limit=700):
        x0, y0, x1, y1 = bounds(poly)
        a = abs(area(poly))
        n = min(int(a/100*per100), limit)
        got, tries = 0, 0
        while got < n and tries < 6:
            k = max(32, int((n-got)*(x1-x0)*(y1-y0)/max(a, 1)*1.2))
            k = min(k, 20000)
            q = np.c_[rng.uniform(x0, x1, k), rng.uniform(y0, y1, k)]
            ok = ~m.taken(q[:, 0], q[:, 1])
            for x, y in q[ok]:
                if got >= n:
                    break
                if inside(poly, x, y):
                    P.append((x, y, 0))
                    S.append(rng.uniform(h0, h1)/8)
                    got += 1
            tries += 1
    for z in T['trees']:
        scatter([tuple(q) for q in z['poly']], z['per_100m2']*2.5, *z['height'])
    rate = {'wood': 1.1, 'orchard': .7, 'scrub': .45, 'park': .35, 'garden': .5, 'residential': .16, 'grass': .10, 'wetland': .06, 'recreation_ground': .1, 'grassland': .08}
    for q in W0['land']:
        if q['k'] in rate:
            scatter([tuple(p) for p in q['p']], rate[q['k']], *((3, 5) if q['k'] == 'orchard' else (4.5, 10)), limit=420)
    for w in W0['roads']:                                                 # loose trees behind the houses
        if w['k'] in ('residential', 'unclassified', 'tertiary') and length(w['p']) > 60:
            for x, y, a, d in along(w['p'], 24, 5):
                s, o = rng.choice((-1, 1)), rng.uniform(7, 30)
                q = (x-math.sin(a)*o*s, y+math.cos(a)*o*s)
                if rng.random() < .8 and not m.taken(*np.array([[q[0]], [q[1]]]))[0]:
                    P.append((*q, 0))
                    S.append(rng.uniform(.5, 1.2))
    P, S = np.array(P), np.array(S)
    d = np.hypot(P[:, 0], P[:, 1])
    turn = rng.uniform(0, 6.28, len(P))
    near = d < 430
    A = [far_tree(1), far_tree(2, 8.0, 3.0), far_tree(3, 8.0, 3.8, 'leaf_broad'), far_tree(4, 8.0, 2.7, 'leaf_light'), far_tree(5, 8.0, 3.3)]
    B = [far_tree(6, 8.0, 3.4, n=230, size=1.45), far_tree(7, 8.0, 3.0, n=230, size=1.35), far_tree(8, 8.0, 3.8, 'leaf_broad', 230, 1.5)]
    instances('Trees nearby', W+'Far trees', P[near], turn[near], S[near], rng.integers(0, len(A), near.sum()), A)
    instances('Trees far away', W+'Far trees', P[~near], turn[~near], S[~near]*1.05, rng.integers(0, len(B), (~near).sum()), B)
    return int(near.sum()), int((~near).sum())


def traffic(W0, T, far, r, fly):
    """Cars on the motorway, the main road outside the site and the bridge."""
    from plants import instances
    import street
    P, turn, kind = [], [], []
    protos = [(far[k], (*mats.lin(street.COLORS[c]), 1)) for k in ('Sedan', 'SUV', 'Pickup') for c in ('white', 'silver', 'black', 'grey', 'red', 'navy')]
    pick = lambda: r.choice((0, 0, 1, 2, 3, 6, 6, 7, 8, 12, 13, 14, 4, 5, 9))
    for line, way in zip(lines(W0, MOTORWAY), (math.pi, 0)):
        line = part(line, *span(line, -800, 900))
        for lane in (-5.4, -1.8, 1.8, 5.4):
            for x, y, t, d in along(line, 1, 0):
                if r.random() < .017:
                    P.append((x-math.sin(t)*lane, y+math.cos(t)*lane, 0))
                    turn.append(t+way)
                    kind.append(pick())
    for line, way in zip(lines(W0, FRONTAGE), (math.pi, 0)):
        for x, y, t, d in along(line, 34, 5):
            if abs(x) < 800 and r.random() < .6:
                lane = r.choice((-2.4, 2.0))
                P.append((x-math.sin(t)*lane, y+math.cos(t)*lane, 0))
                turn.append(t+way)
                kind.append(pick())
    west, east, c = main_road(T)
    for line, z in ((west, None), (east, None), (fly[0], fly)):
        for s in (1, -1):
            for x, y, t, d in along(line, 21, r.uniform(4, 16)):
                if r.random() < .5:
                    lane = s*r.choice((2.4, 5.5, 8.6))
                    P.append((x-math.sin(t)*lane, y+math.cos(t)*lane, float(np.interp(d, fly[2], fly[1])) if z else 0))
                    turn.append(t+(0 if s > 0 else math.pi))
                    kind.append(pick())
    for x0, y0, n, a in ((78, -219.5, 14, 90), (78, -227.5, 14, -90), (92, -112.6, 12, 90)):
        for k in range(n):
            if r.random() < .9:
                P.append((x0+k*2.75, y0, 0))
                turn.append(math.radians(a)+r.uniform(-.03, .03))
                kind.append(pick())
    # a fairly even flow: no two cars closer than 9 m
    keep, seen = [], {}
    for i, (x, y, z) in enumerate(P):
        k = (int(x//9), int(y//2.6))
        if k not in seen:
            seen[k] = 1
            keep.append(i)
    instances('Traffic', W+'Traffic', [P[i] for i in keep], [turn[i] for i in keep], [1.0]*len(keep), [kind[i] for i in keep], protos)
    return len(keep)


def lamps(W0, T):
    """Tall lamp posts on the motorway and along the main road."""
    from plants import instances
    g = Geo()
    g.cyl(0, 0, 0, 12, .13, 'steel', 6, .07, cap=False)
    for s in (-1, 1):
        g.tube([(0, 0, 11.9), (0, s*.9, 12.5), (0, s*2.4, 12.7)], .05, 'steel', 5)
        g.box(-.16, s*2.2-.35, 12.62, .16, s*2.2+.35, 12.74, 'street_light')
    twin = g.mesh('Twin road lamp')
    P, turn = [], []
    south = lines(W0, MOTORWAY)[0]
    for x, y, a, d in along(south, 38, 5):
        if abs(x) < 900:
            P.append((x-math.sin(a)*9.4, y+math.cos(a)*9.4, 0))
            turn.append(a)
    west, east, c = main_road(T)
    for line in (west, east):
        for x, y, a, d in along(line, 32, 16):
            P.append((x, y, .15))
            turn.append(a)
    instances('Road lamps far away', W+'Traffic', P, turn, [1.0]*len(P), [0]*len(P), [twin])


def tracks(W0):
    """Metre gauge rails of the eastern line."""
    g = Geo()
    for l in W0['rail']:
        for s in (-.53, .53):
            for p, _ in quads(l, s+.035, s-.035):
                m = (sum(q[0] for q in p)/4, sum(q[1] for q in p)/4)
                if math.hypot(*m) < 1500:
                    g.prism(p, .12, .28, 'steel_dark', bottom=False)
    g.build('Rails', W+'Town')


def median_fence(T):
    """Green steel fence on the middle strip of Chalong Krung Road."""
    west, east, c = main_road(T)
    g = Geo()
    for line in (west[-14:]+[(-165, -58.8)], [(-165, -58.8), (118, -58.8)], [(118, -58.8)]+east[:14]):
        for z in (.3, .62, 1.12):
            g.tube([(x, y, z) for x, y in line], .022, 'rail_green', 4, caps=False)
        for x, y, a, d in along(line, 2.0, .5):
            g.box(x-.03, y-.03, .15, x+.03, y+.03, 1.18, 'rail_green', 'z')
        if line[0] == (-165, -58.8):
            for x, y, a, d in along(line, .16, .1):
                g.box(x-.008, y-.008, .3, x+.008, y+.008, 1.12, 'rail_green', 'zZ')
    g.build('Median fence', 'Site/Fences')


def near_trees(T, protos, plan, r):
    """Trees with real leaves along the far pavement and on the campus side, seen from the street, each with its plain twin for the toon look."""
    def tree(name, k, j, *at):
        place(name, protos[k][j], 'Plants/Trees', *at)
        place('Simple '+name.lower(), protos['simple'][k][j % len(protos['simple'][k])], 'Plants for the toon look', *at)
    i = 0
    for x in np.arange(-160, 118, 9.5):
        if min(abs(x-q) for q in (-86.5, -57, -23, 16, 46, 83)) < 2.6 or 8 < x < 18:
            continue
        i += 1
        k = r.choice(('round', 'round', 'young'))
        tree(f'Pavement tree {i:02d}', k, r.randrange(len(protos[k])), x+r.uniform(-1, 1), -72.6+r.uniform(-.4, .4), .16, r.uniform(0, 6.28), r.uniform(.8, 1.1))
    for x, y, k, s in ((-168, -79, 'broad', 1.1), (-156, -82, 'broad', 1.0), (-146, -78, 'broad', .95), (-134, -84, 'broad', 1.1), (-104, -78, 'tier', .55), (-98, -78.5, 'tier', .6), (-92, -78, 'tier', .55), (-86, -79, 'tier', .5), (-60, -78, 'broad', .8), (-48, -79, 'broad', .85),
                       (-34, -78, 'broad', .8), (-22, -79, 'broad', .85), (-10, -78, 'broad', .8), (54, -80, 'broad', .9), (56, -90, 'broad', .95), (124, -82, 'broad', 1.1), (133, -80, 'broad', 1.2)):
        i += 1
        tree(f'Campus tree {i:02d}', k, r.randrange(len(protos[k])), x, y, 0, r.uniform(0, 6.28), s*r.uniform(.95, 1.05))


def build(W0, T, plan, text, far_cars, protos):
    r = random.Random(23)
    campus(T, r)
    tower(T, text)
    footbridges(T, text)
    fly = flyover(T)
    done = osm_buildings(W0, T, r)
    containers(T, r)
    m = masks(W0, T, done)
    n = houses(W0, T, m, r)
    t = trees(W0, T, m, r)
    c = traffic(W0, T, far_cars, r, fly)
    lamps(W0, T)
    tracks(W0)
    median_fence(T)
    near_trees(T, protos, plan, r)
    return {'houses': n, 'trees near and far': t, 'cars': c, 'map buildings': len(done)}
