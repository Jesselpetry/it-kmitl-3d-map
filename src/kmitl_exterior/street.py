"""Things that stand on the site: fences, poles and wires, lamps, cones, flags, signs, bicycles, motorbikes and cars.

Repeated things are linked copies: change one mesh and all of its copies follow.
"""
import bisect
import bpy
import math
import random
import mats
from kit import Geo, SHIFT, along, arc, bounds, ccw, col, inset, offset, place

R = random.Random(11)
W = 'Site/'
COLORS = {'white': '#F1F2F0', 'silver': '#AEB3B6', 'grey': '#5C6165', 'black': '#0C0D0F', 'red': '#8E1714', 'navy': '#141C44', 'teal': '#5E8F90', 'brown': '#5A463A', 'blue': '#25508F'}


def sharp(me, deg=38):
    """Smooth shading that keeps edges sharper than `deg`."""
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def build(site, B, plan, text):
    z = plan.z
    fences(site, z)
    transformers(site, z)
    poles(site, z)
    lamps(site, z)
    small(site, z)
    signs(site, z, text)
    shrine(z)
    bikes(site, z)
    return cars(site, z)


# ------------------------------------------------------------------ fences
def fences(site, z):
    g, f = Geo(), site['fence']
    w, h = f['pier'][0]/2, f['pier'][1]
    for line in f['lines']:
        (x0, y), (x1, _) = line
        n = max(1, round((x1-x0)/f['pier_pitch']))
        for i in range(n+1):
            x = x0+(x1-x0)*i/n
            b = z(x, y+.4)
            g.box(x-w, y-w, b-.3, x+w, y+w, b+h-.08, 'brick', 'zZ')
            g.box(x-w-.03, y-w-.03, b+h-.08, x+w+.03, y+w+.03, b+h, 'brick')
            if i == n:
                break
            xe = x0+(x1-x0)*(i+1)/n
            g.box(x+w, y-.06, b-.2, xe-w, y+.06, b+.18, 'plinth', 'xXz')
            for q in (.34, 1.12):
                g.box(x+w, y-.02, b+q, xe-w, y+.02, b+q+.04, 'white_plastic', 'xX')
            m = int((xe-x-2*w)/.115)
            for k in range(1, m):
                a = x+w+(xe-x-2*w)*k/m
                g.box(a-.012, y-.034, b+.2, a+.012, y-.018, b+f['pickets'], 'white_plastic', 'zY')
    g.build('Road fence', W+'Fences')

    g, f = Geo(), site['back_fence']
    (x0, y), (x1, _) = f['line']
    n = round((x1-x0)/f['pitch'])
    for i in range(n+1):
        x = x0+f['pitch']*i
        b = .62
        g.box(x-.1, y-.1, 0, x+.1, y+.1, b+f['height']+.05, 'wall_smooth', 'z')
        if i == n:
            break
        xe = x+f['pitch']
        g.box(x+.1, y-.07, 0, xe-.1, y+.07, b+.38, 'brick', 'xXzZ')
        g.box(x+.1, y-.11, b+.38, xe-.1, y+.11, b+.5, 'wall_smooth', 'xX')
        if i % 7 == 3:
            g.box(x+.1, y-.08, b+.5, xe-1.3, y+.08, b+f['height']+.05, 'wall_smooth', 'z')
            x += 1.6
        for q in (.62, 1.45):
            g.box(x+.1, y-.03, b+q, xe-.1, y+.03, b+q+.07, 'fence_brown', 'xX')
        m = int((xe-x-.2)/.14)
        for k in range(1, m):
            a = x+.1+(xe-x-.2)*k/m
            g.box(a-.02, y-.045, b+.56, a+.02, y-.03, b+f['height'], 'fence_brown', 'zY')
    g.build('Back fence', W+'Fences')

    g, f = Geo(), site['wire_fence']
    line, h = [tuple(q) for q in f['line']], f['height']
    for a, b in zip(line, line[1:]):
        n = max(1, round(math.hypot(b[0]-a[0], b[1]-a[1])/2.4))
        for i in range(n):
            p, q = [tuple(a[k]+(b[k]-a[k])*t for k in (0, 1)) for t in (i/n, (i+1)/n)]
            zp, zq = z(*p), z(*q)
            g.cyl(*p, zp-.1, zp+h+.05, .035, 'steel', 8)
            for t in (.08, h*.5, h):
                g.tube([(*p, zp+t), (*q, zq+t)], .02, 'steel', 6, caps=False)
            k = math.hypot(q[0]-p[0], q[1]-p[1])
            g.face([(*p, zp+.08), (*q, zq+.08), (*q, zq+h), (*p, zp+h)], 'chainlink', [(0, 0), (k, 0), (k, h), (0, h)])
    g.build('Transformer yard fence', W+'Fences')


def transformers(site, z):
    g, t = Geo(), site['transformers']
    for x, y in t['boxes']:
        b = z(x, y)
        g.box(x-1.0, y-.8, b, x+1.0, y+.8, b+.75, 'plinth', 'z')
        b += .75
        g.box(x-.62, y-.42, b+.1, x+.62, y+.42, b+1.45, 'paint_grey')
        for s in (-1, 1):
            for k in range(9):
                a = x-.56+k*.14
                g.box(a-.012, y+s*.42, b+.25, a+.012, y+s*.7, b+1.3, 'paint_grey')
        g.tube([(x-.5, y, b+1.75), (x+.5, y, b+1.75)], .16, 'paint_grey', 14)
        for k in (-.35, 0, .35):
            g.cyl(x+k, y-.18, b+1.45, b+1.72, .05, 'porcelain', 10, .03)
            for q in (.06, .14, .22):
                g.cyl(x+k, y-.18, b+1.45+q, b+1.47+q, .08, 'porcelain', 10, bottom=True)
        g.box(x+.62, y-.2, b+.5, x+.85, y+.2, b+1.1, 'paint_grey')
    P = t['poles']
    tops = []
    for x, y in P:
        b = z(x, y)
        g.box(x-.14, y-.1, b-.2, x+.14, y+.1, b+9.0, 'concrete', 'z')
        for h in (5.2, 6.6, 8.4):
            g.box(x-1.35, y-.06, b+h, x+1.35, y+.06, b+h+.12, 'steel_dark')
            for k in (-1.2, -.4, .4, 1.2):
                insulator(g, x+k, y, b+h+.12)
        tops.append((x, y, b))
    for (xa, ya, ba), (xb, yb, bb) in zip(tops, tops[1:]):
        for h in (5.42, 6.82, 8.62):
            for k in (-1.2, -.4, .4, 1.2):
                g.tube(sag((xa+k, ya, ba+h), (xb+k, yb, bb+h), .12), .012, 'cable', 4, caps=False)
    for x, y in t['boxes']:
        for k in (-.35, 0, .35):
            xa, ya, ba = min(tops, key=lambda q: math.hypot(q[0]-x, q[1]-y))
            g.tube([(x+k, y-.18, z(x, y)+2.47), (x+k*1.5, (y+ya)/2, ba+4.2), (xa+k*2.4, ya, ba+5.3)], .01, 'cable', 4, caps=False)
    g.build('Transformers', W+'Fences')


def insulator(g, x, y, z, s=1.0):
    g.cyl(x, y, z, z+.2*s, .02*s, 'steel_dark', 6)
    for q, r in ((.05, .06), (.1, .055), (.15, .045)):
        g.cyl(x, y, z+q*s, z+(q+.035)*s, r*s, 'porcelain', 8, r*.7*s, bottom=True)


def sag(a, b, d, n=8):
    return [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n, a[2]+(b[2]-a[2])*i/n-4*d*(i/n)*(1-i/n)) for i in range(n+1)]


# ------------------------------------------------------------------ poles, wires and lamps
def poles(site, z):
    p, cables = Geo(), Geo()
    for name, rows in site['poles'].items():
        tops = []
        road = name != 'north'
        H = 12.0 if road else 9.2
        for i, (x, y) in enumerate(rows):
            b = z(x, y)
            q = .15
            part = [(-.3, H, 'concrete')]
            if not road and i == 1:                             # warning bands are parts of the pole itself, not a second skin
                part = [(-.3, .2, 'concrete'), *((.2+k*.25, .45+k*.25, 'paint_red' if k % 2 else 'white_plastic') for k in range(6)), (1.7, H, 'concrete')]
            for z0, z1, m in part:
                p.prism([(x-q, y-q*.8), (x+q, y-q*.8), (x+q, y+q*.8), (x-q, y+q*.8)], b+z0, b+z1, m, bottom=False, cap=z1 == H)
            arms = ((H-.35, 1.25), (H-1.5, 1.0)) if road else ((H-.3, 1.0),)
            for h, w in arms:
                p.box(x-.06, y-w, b+h, x+.06, y+w, b+h+.12, 'steel_dark')
                for k in ((-w*.92, -w*.35, w*.35, w*.92) if road else (-w*.9, 0, w*.9)):
                    insulator(p, x, y+k, b+h+.12)
            if i % 2 == 1:
                p.box(x-.32, y+q, b+2.0, x+.32, y+q+.38, b+3.3, 'ac_metal')
            tops.append((x, y, b))
        for (xa, ya, ba), (xb, yb, bb) in zip(tops, tops[1:]):
            d = math.hypot(xb-xa, yb-ya)*.012
            for h, w in arms:
                for k in ((-w*.92, -w*.35, w*.35, w*.92) if road else (-w*.9, 0, w*.9)):
                    cables.tube(sag((xa, ya+k, ba+h+.32), (xb, yb+k, bb+h+.32), d), .013, 'cable', 4, caps=False)
            for k in range(8 if road else 4):                  # telephone and data cables hang lower and looser
                h, o = H*.56-.17*k+R.uniform(-.06, .06), R.choice((-.2, .2))+R.uniform(-.05, .05)
                cables.tube(sag((xa, ya+o, ba+h), (xb, yb+o, bb+h), d*R.uniform(1.6, 3.4)), R.uniform(.012, .034), 'cable', 5, caps=False)
    p.build('Utility poles', W+'Poles and wires')
    cables.build('Wires', W+'Poles and wires')


def lamps(site, z):
    # black lamp post with a flat round cap
    g = Geo()
    g.cyl(0, 0, 0, .06, .14, 'paint_black', 16)
    g.cyl(0, 0, .06, 3.75, .055, 'paint_black', 14)
    g.cyl(0, 0, 3.75, 3.86, .09, 'paint_black', 14, .12, bottom=True)
    g.cyl(0, 0, 3.86, 4.12, .115, 'garden_light', 18, .13, cap=False)
    g.cyl(0, 0, 4.12, 4.16, .36, 'lamp_cap', 28, .30, bottom=True)
    g.cyl(0, 0, 4.16, 4.21, .30, 'lamp_cap', 28, .06)
    post = sharp(g.mesh('Lamp post'))
    for i, (x, y) in enumerate(site['street_lamps']):
        place(f'Lamp post {i+1}', post, W+'Lamps', x, y, z(x, y))
    g = Geo()                                                 # low garden light
    g.cyl(0, 0, 0, .5, .07, 'paint_black', 14)
    g.cyl(0, 0, .5, .64, .062, 'garden_light', 14, cap=False)
    g.cyl(0, 0, .64, .78, .08, 'paint_black', 14, .03, bottom=True)
    low = sharp(g.mesh('Garden light'))
    for i, (x, y) in enumerate(site['garden_lamps']):
        place(f'Garden light {i+1}', low, W+'Lamps', x, y, z(x, y))
    g = Geo()                                                 # road light, arm points to +y
    g.cyl(0, 0, 0, .3, .16, 'steel', 14)
    g.cyl(0, 0, .3, 8.6, .085, 'steel', 12, .05)
    g.tube([(0, 0, 8.4), (0, .25, 8.8), (0, 1.0, 9.05), (0, 2.1, 9.15)], .035, 'steel', 8)
    g.box(-.15, 1.9, 9.1, .15, 2.75, 9.2, 'paint_grey', 'z')
    g.box(-.13, 1.95, 9.085, .13, 2.7, 9.1, 'street_light', 'Z')
    road = sharp(g.mesh('Road light'))
    for i, (x, y, a) in enumerate(site['road_lamps']):
        place(f'Road light {i+1}', road, W+'Lamps', x, y, z(x, y), math.radians(a-90))
    for x, y in ((57.5, -28.5),):                             # white camera mast
        g = Geo()
        g.cyl(0, 0, 0, 3.3, .05, 'white_plastic', 12)
        g.box(-.16, -.16, 0, .16, .16, .03, 'white_plastic')
        for s in (-1, 1):
            g.tube([(0, 0, 3.15), (.0, s*.32, 3.2)], .02, 'white_plastic', 6)
            g.box(-.12, s*.32-.05, 3.13, .14, s*.32+.05, 3.25, 'white_plastic')
        place('Camera mast', sharp(g.mesh('Camera mast')), W+'Lamps', x, y, z(x, y))


# ------------------------------------------------------------------ small things
def small(site, z):
    g = Geo()
    g.box(-.18, -.18, 0, .18, .18, .035, 'cone')
    g.cyl(0, 0, .035, .72, .125, 'cone', 20, .03)
    cone = sharp(g.mesh('Traffic cone'))
    for i, (x, y) in enumerate(site['traffic_cones']):
        place(f'Cone {i+1:02d}', cone, W+'Cones and barriers', x+R.uniform(-.04, .04), y+R.uniform(-.04, .04), z(x, y), R.uniform(0, 3), R.uniform(.96, 1.06))
    for i, y in enumerate((-11.5, -7.4, 1.0, 5.6)):           # inside the parking hall
        place(f'Cone P{i+1}', cone, W+'Cones and barriers', -21.4, y, .69, R.uniform(0, 3))
    # red crowd barrier on wheels
    g = Geo()
    w, h = 1.15, 1.15
    g.tube([(-w, 0, .22), (-w, 0, h-.12), (-w+.12, 0, h), (w-.12, 0, h), (w, 0, h-.12), (w, 0, .22)], .025, 'paint_red', 8)
    for q in (.34, .62):
        g.tube([(-w, 0, q), (w, 0, q)], .02, 'paint_red', 8)
    for k in range(1, 12):
        a = -w+2*w*k/12
        g.tube([(a, 0, .34), (a, 0, h)], .012, 'white_plastic' if k % 2 else 'paint_red', 6)
    for a in (-w, w):
        g.tube([(a, -.32, .1), (a, .32, .1)], .02, 'paint_red', 6)
        g.tube([(a, 0, .1), (a, 0, .3)], .025, 'paint_red', 6)
        for b in (-.32, .32):
            g.tube([(a-.03, b, .09), (a+.03, b, .09)], .09, 'rubber', 14)
    g.box(-.3, -.03, .68, .3, -.02, .98, 'white_plastic')
    m = sharp(g.mesh('Crowd barrier'))
    for i, (x, y, a) in enumerate(site['barriers']):
        place(f'Crowd barrier {i+1}', m, W+'Cones and barriers', x, y, z(x, y), math.radians(a))
    # flags
    for i, (x, y, kind) in enumerate(site['flags']):
        b, h = z(x, y), 3.9
        g = Geo()
        g.cyl(0, 0, 0, .05, .16, 'paint_black', 14)
        g.cyl(0, 0, 0, h, .04, 'paint_black', 10, .032)
        g.cyl(0, 0, h, h+.09, .055, 'paint_black', 10, .0)
        cloth(g, h-.15, kind)
        place(f'Flag {i+1}', g.mesh(f'Flag {i+1}'), W+'Flags', x, y, b, math.radians(R.uniform(-30, 25)))
    # concrete garden tables with stools
    g = Geo()
    g.cyl(0, 0, .0, .1, .24, 'concrete', 20)
    g.cyl(0, 0, .1, .66, .12, 'concrete', 20)
    g.cyl(0, 0, .66, .74, .45, 'concrete', 28, bottom=True)
    for a in (0, 90, 180, 270):
        x, y = .8*math.cos(math.radians(a)), .8*math.sin(math.radians(a))
        g.cyl(x, y, 0, .36, .11, 'concrete', 16)
        g.box(x-.3 if a % 180 else x-.17, y-.17 if a % 180 else y-.3, .36, x+.3 if a % 180 else x+.17, y+.17 if a % 180 else y+.3, .43, 'concrete')
    m = sharp(g.mesh('Garden table'))
    for i, (x, y, a) in enumerate(site['benches']):
        place(f'Garden table {i+1}', m, W+'Tables', x, y, z(x, y), math.radians(a+R.uniform(-15, 15)))
    # green bins by the food centre
    g = Geo()
    g.box(-.28, -.3, .08, .28, .3, .92, 'paint_green')
    g.box(-.3, -.34, .92, .3, .34, 1.0, 'paint_green')
    for a in (-.22, .22):
        g.tube([(a-.03, .3, .1), (a+.03, .3, .1)], .1, 'rubber', 12)
    m = g.mesh('Bin')
    for i in range(7):
        place(f'Bin {i+1}', m, W+'Tables', 73.2+i*.72, 34.1+R.uniform(-.05, .05), z(73.2+i*.72, 34.1), R.uniform(-.1, .1))


def cloth(g, top, kind, w=.62, h=1.35):
    """Flag that hangs from its pole and folds a little."""
    n, m = 9, 12
    ph = R.uniform(0, 6)
    wd = w*R.uniform(.75, 1.0)
    P = [[(0, 0, 0)]*(m+1) for _ in range(n+1)]
    for i in range(n+1):
        s = i/n
        for j in range(m+1):
            t = j/m
            x = .04+wd*s*(1-.28*t)
            y = .10*s*math.sin(ph+5.2*s+2.0*t)+.03*math.sin(ph*2+9*s)
            P[i][j] = (x, y, top-h*t-.42*s*s-.05*s*math.sin(4*t+ph))
    bands = [(0, 'flag_purple')]
    if kind == 'thai':
        bands = [(0, 'flag_red'), (1/6, 'flag_white'), (1/3, 'flag_blue'), (2/3, 'flag_white'), (5/6, 'flag_red')]
    elif kind == 'yellow':
        bands = [(0, 'flag_yellow')]
    for i in range(n):
        for j in range(m):
            mat = [q for t, q in bands if t <= (j+.5)/m][-1]
            f = [P[i][j+1], P[i+1][j+1], P[i+1][j], P[i][j]]
            g.face(f, mat, smooth=True)


def signs(site, z, text):
    # guard booth at the east gate
    q = site['booth']
    x0, y0, x1, y1 = bounds(q['poly'])
    b, h = z((x0+x1)/2, (y0+y1)/2), q['height']
    g = Geo()
    g.box(x0, y0, b, x1, y1, b+.12, 'plinth')
    for a, c, d, e in ((x0+.1, y0+.1, x1-.1, y0+.18), (x0+.1, y1-.18, x1-.1, y1-.1), (x0+.1, y0+.18, x0+.18, y1-.18), (x1-.18, y0+.18, x1-.1, y1-.18)):
        g.box(a, c, b+.12, d, e, b+1.0, 'white_plastic', 'z')
        g.box(a+.035, c+.035, b+1.0, d-.035, e-.035, b+2.05, 'glass_dark', 'zZ')
        g.box(a, c, b+2.05, d, e, b+h-.2, 'white_plastic', 'z')
    for x in (x0+.1, x1-.2):
        for y in (y0+.1, y1-.2):
            g.box(x, y, b+1.0, x+.1, y+.1, b+2.05, 'white_plastic', 'zZ')
    g.box(x0-.05, y0-.05, b+h-.2, x1+.05, y1+.05, b+h, 'roof_red')
    g.build('Guard booth', W+'Signs')
    # information sign on the pavement
    x, y, a = site['info_sign']
    g = Geo()
    g.box(-.42, -.07, 0, .42, .07, 1.85, 'steel')
    g.box(-.36, -.105, .12, .36, .105, 1.75, 'white_plastic', 'yY')
    for a, b, c, d, m in ((-.36, .12, .36, .3, 'white_plastic'), (-.36, .3, -.28, .85, 'white_plastic'), (-.28, .3, .28, .85, 'paint_grey'), (.28, .3, .36, .85, 'white_plastic'),
                          (-.36, .85, .36, 1.05, 'white_plastic'), (-.36, 1.05, .36, 1.55, 'paint_orange'), (-.36, 1.55, .36, 1.75, 'white_plastic')):
        g.box(a, -.105, b, c, .105, d, m, 'xXzZ')               # print on both sides, fields side by side in one surface
    place('Information sign', g.mesh('Information sign'), W+'Signs', x, y, z(x, y), math.radians(a+70))
    # LED board at the end of the gate road
    g = Geo()
    X, Y = -56.6, 49.4
    b = z(X, Y)
    for x in (-1.6, 1.6):
        g.box(X+x-.09, Y+.02, b, X+x+.09, Y+.2, b+1.5, 'steel_dark')
    g.box(X-2.5, Y-.12, b+1.2, X+2.5, Y+.2, b+3.9, 'paint_black')
    g.box(X-2.42, Y-.155, b+1.28, X+2.42, Y-.12, b+3.82, 'led_black', 'Y')
    g.build('LED board', W+'Signs')
    e = (math.pi/2, 0, 0)
    text('LED KMITL', 'KMITL', 'led_red', (X, Y-.19, b+2.62), e, 4.2, 1.0, W+'Signs', .004, 'Kanit-Bold.ttf')
    text('LED FIGHT', 'FIGHT', 'led_white', (X, Y-.19, b+1.45), e, 4.0, 1.0, W+'Signs', .004, 'Kanit-Bold.ttf')
    # blue sign for visitors in front of the gate
    g = Geo()
    X, Y = -61.8, -14.6
    b = z(X, Y)
    for x in (-.3, .3):
        g.cyl(X+x, Y, b, b+2.0, .025, 'steel_dark', 8)
    g.box(X-.38, Y-.03, b+.75, X+.38, Y+.0, b+2.05, 'flag_blue', 'y')
    for x0, z0, x1, z1, m in ((-.38, .75, .38, 1.72, 'flag_blue'), (-.38, 1.72, -.36, 2.02, 'flag_blue'), (-.36, 1.72, .36, 2.02, 'paint_yellow'), (.36, 1.72, .38, 2.02, 'flag_blue'), (-.38, 2.02, .38, 2.05, 'flag_blue')):
        g.face([(X+x0, Y-.03, b+z0), (X+x1, Y-.03, b+z0), (X+x1, Y-.03, b+z1), (X+x0, Y-.03, b+z1)], m)
    g.build('Visitor sign', W+'Signs')
    for i, (s, h, zz) in enumerate((('ผู้มาติดต่อ', .135, 1.79), ('กรุณาเข้า', .14, 1.42), ('ช่องนี', .14, 1.14))):
        text(f'Visitor sign {i+1}', s, 'letters_dark' if i == 0 else 'letters_white', (X, Y-.065, b+zz), e, .56 if i < 2 else .4, h, W+'Signs', .002)
    k = .4/2219                                             # Blender does not lift a tone mark above an upper vowel, so it is a text of its own, placed with the measures of the font
    text('Visitor sign 4', '\u0e49', 'letters_white', (X+1158*k, Y-.065, b+1.14+.14*247/550), e, 383*k, .14, W+'Signs', .002)


def shrine(z):
    """Raised platform with two spirit houses at the south-east corner, simplified."""
    g = Geo()
    x0, y0, x1, y1 = 46.2, -44.2, 53.6, -39.4
    b = z(50, -41)
    t = b+.85
    g.box(x0, y0, b-.1, x1, y1, t-.06, 'concrete', 'zZ')
    g.box(x0-.06, y0-.06, t-.06, x1+.06, y1+.06, t, 'slab_edge')
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0)), ((x1, y1), (x0+2.4, y1))):
        n = max(1, round(math.hypot(bx-ax, by-ay)/1.6))
        for i in range(n+1):
            x, y = ax+(bx-ax)*i/n, ay+(by-ay)*i/n
            g.box(x-.1, y-.1, t, x+.1, y+.1, t+.72, 'slab_edge', 'z')
        g.box(min(ax, bx)-.08, min(ay, by)-.08, t+.5, max(ax, bx)+.08, max(ay, by)+.08, t+.62, 'slab_edge')
    for i in range(4):
        g.box(x0+.2, y1, b-.1, x0+2.2, y1+.35*(4-i), b+(i+1)*.21, 'concrete', 'zy')

    def house(cx, cy, s, h):
        g.box(cx-.75*s, cy-.75*s, t, cx+.75*s, cy+.75*s, t+.35*s, 'wall_smooth', 'z')
        g.box(cx-.6*s, cy-.6*s, t+.35*s, cx+.6*s, cy+.6*s, t+h-.12, 'wall_smooth', 'z')
        g.box(cx-.75*s, cy-.75*s, t+h-.12, cx+.75*s, cy+.75*s, t+h, 'gold')
        q = t+h
        for a in (-.5, .5):
            for c in (-.5, .5):
                g.box(cx+a*s-.06*s, cy+c*s-.06*s, q, cx+a*s+.06*s, cy+c*s+.06*s, q+1.1*s, 'gold', 'z')
        g.box(cx-.2*s, cy-.2*s, q, cx+.2*s, cy+.2*s, q+.65*s, 'gold', 'z')
        r = q+1.1*s
        for k, (w, hh) in enumerate(((.95, .5), (.68, .55), (.42, .7))):   # stacked gable roofs
            w, hh = w*s, hh*s
            for turn in (0, 1):
                P = lambda u, v, zz: (cx+(u if not turn else v), cy+(v if not turn else -u), zz)
                f = [P(-w, -w*.62, r), P(w, -w*.62, r), P(w, 0, r+hh), P(-w, 0, r+hh)]
                k2 = [P(w, w*.62, r), P(-w, w*.62, r), P(-w, 0, r+hh), P(w, 0, r+hh)]
                g.face(f, 'roof_gold')
                g.face(k2, 'roof_gold')
                g.face([P(w, -w*.62, r), P(w, w*.62, r), P(w, 0, r+hh)], 'gold')
                g.face([P(-w, w*.62, r), P(-w, -w*.62, r), P(-w, 0, r+hh)], 'gold')
            r += hh*.62
        g.cyl(cx, cy, r, r+.9*s, .07*s, 'gold', 10, .005)
    house(49.6, -42.2, 1.15, 1.3)
    house(52.3, -41.6, .7, 1.45)
    for x in (47.6, 51.2):
        g.box(x-.3, -43.6, t, x+.3, -43.1, t+.8, 'wall_smooth', 'z')
    g.build('Spirit houses', W+'Shrine')


# ------------------------------------------------------------------ two wheels
def wheel(g, x, y, r, w, rim='steel', n=20, spokes=0):
    """Wheel in the x-z plane at height r."""
    pts = [(x+(r-w)*math.cos(2*math.pi*i/n), y, r+(r-w)*math.sin(2*math.pi*i/n)) for i in range(n)]
    g.tube(pts, w, 'rubber', 7, closed=True)
    g.tube([(x+(p[0]-x)*.93, y, r+(p[2]-r)*.93) for p in pts], w*.55, rim, 5, closed=True)
    for k in range(spokes):
        a = math.pi*2*k/spokes
        g.tube([(x, y, r), (x+(r-w)*.95*math.cos(a), y, r+(r-w)*.95*math.sin(a))], .0025 if spokes > 8 else .012, rim, 3, caps=False)
    g.tube([(x, y-.05, r), (x, y+.05, r)], .022, rim, 8)


def bikes(site, z):
    g = Geo()                                                 # share bike
    r = .33
    wheel(g, -.53, 0, r, .02, 'steel_dark', 24, 14)
    wheel(g, .53, 0, r, .02, 'steel_dark', 24, 14)
    T = lambda pts, rad=.02, m='bike_green': g.tube(pts, rad, m, 8)
    T([(-.53, 0, r), (-.1, 0, .28)], .013)
    T([(-.53, 0, r), (-.2, 0, .72)], .012)
    T([(-.08, 0, .26), (-.24, 0, .88)], .019)
    T([(-.08, 0, .28), (.05, 0, .34), (.36, 0, .72)], .026)
    T([(-.18, 0, .62), (.34, 0, .78)], .018)
    T([(.53, .045, r), (.44, .045, .62), (.38, 0, .70), (.33, 0, 1.02)], .015, 'steel_dark')
    T([(.53, -.045, r), (.44, -.045, .62), (.38, 0, .70)], .013, 'steel_dark')
    T([(.22, .29, 1.02), (.33, .12, 1.05), (.33, -.12, 1.05), (.22, -.29, 1.02)], .012, 'steel_dark')
    for s in (-1, 1):
        T([(.22, s*.29, 1.02), (.14, s*.31, 1.01)], .018, 'rubber')
        fend = [(.53*s+.38*math.cos(math.radians(a)), 0, r+.38*math.sin(math.radians(a))) for a in range(20, 161, 14)]
        for p, q in zip(fend, fend[1:]):
            g.face([(p[0], -.03, p[2]), (q[0], -.03, q[2]), (q[0], .03, q[2]), (p[0], .03, p[2])], 'bike_green')
            g.face([(p[0], -.03, p[2]), (p[0], .03, p[2]), (q[0], .03, q[2]), (q[0], -.03, q[2])], 'bike_green')
    g.box(-.4, -.07, .90, -.14, .07, .95, 'rubber')
    for q, h in ((.40, .74), (.40, .98)):                     # basket
        g.tube([(q, -.17, h), (q+.27, -.17, h), (q+.27, .17, h), (q, .17, h)], .008, 'steel_dark', 5, closed=True)
    for a in range(6):
        for s in (-.17, .17):
            g.tube([(.42+a*.05, s, .74), (.42+a*.05, s, .98)], .004, 'steel_dark', 3, caps=False)
    g.tube([(-.08, -.1, .26), (-.08, .1, .26)], .02, 'steel_dark', 8)
    g.tube([(-.08, .06, .26), (-.02, .1, .1)], .012, 'steel_dark', 6)
    g.tube([(-.08, -.06, .26), (-.14, -.1, .42)], .012, 'steel_dark', 6)
    g.box(-.62, -.05, .66, -.44, .05, .8, 'white_plastic')
    m = sharp(g.mesh('Share bike'))
    q = site['bikes']
    x, y = q['origin']
    k = 0
    for (x, y), n in (((q['origin'][0], q['origin'][1]), q['count']), (q['row2'][:2], q['row2'][2])):
        for i in range(n):
            a, b = x+i*q['pitch']+R.uniform(-.06, .06), y+R.uniform(-.1, .1)
            k += 1
            place(f'Share bike {k:02d}', m, W+'Bicycles and motorbikes', a, b, z(a, b), math.radians(q['heading']+90+R.uniform(-9, 9)), tilt=(math.radians(-7), 0))

    g = Geo()                                                 # step-through motorbike
    wheel(g, -.6, 0, .28, .045, 'steel', 20, 5)
    wheel(g, .62, 0, .28, .045, 'steel', 20, 5)
    g.box(-.42, -.1, .24, .0, .1, .46, 'steel_dark')
    sect = [(-.85, .10, .74, .86), (-.6, .13, .56, .84), (-.3, .13, .5, .80), (-.05, .11, .44, .70), (.1, .09, .36, .52), (.26, .12, .34, .58), (.38, .17, .42, .86), (.47, .16, .56, .98), (.56, .06, .74, .96)]
    for (xa, wa, la, ha), (xb, wb, lb, hb) in zip(sect, sect[1:]):
        A = [(xa, -wa, la), (xa, wa, la), (xa, wa*.8, ha), (xa, -wa*.8, ha)]
        Q = [(xb, -wb, lb), (xb, wb, lb), (xb, wb*.8, hb), (xb, -wb*.8, hb)]
        for i in range(4):
            j = (i+1) % 4
            g.face([A[i], Q[i], Q[j], A[j]][::-1], 'car_paint', smooth=True)
    for i, (xa, wa, la, ha) in ((0, sect[0]), (1, sect[-1])):
        f = [(xa, -wa, la), (xa, wa, la), (xa, wa*.8, ha), (xa, -wa*.8, ha)]
        g.face(f if i else f[::-1], 'car_paint')
    seat = [(-.8, .86), (-.55, .85), (-.3, .80), (-.02, .74)]
    for (xa, za), (xb, zb) in zip(seat, seat[1:]):
        g.face([(xa, -.12, za), (xb, -.12, zb), (xb, .12, zb), (xa, .12, za)], 'rubber')
        g.face([(xa, -.12, za+.07), (xb, -.12, zb+.06), (xb, .12, zb+.06), (xa, .12, za+.07)], 'rubber', smooth=True)
        for s in (-.12, .12):
            f = [(xa, s, za), (xb, s, zb), (xb, s, zb+.06), (xa, s, za+.07)]
            g.face(f if s < 0 else f[::-1], 'rubber')
    for s in (-.07, .07):
        g.tube([(.62, s, .28), (.44, s, .72), (.38, s*.5, .96)], .022, 'steel_dark', 8)
        g.tube([(-.6, s*1.5, .28), (-.52, s*1.6, .66)], .025, 'steel_dark', 8)
    g.tube([(.3, .33, 1.02), (.38, .1, 1.02), (.38, -.1, 1.02), (.3, -.33, 1.02)], .016, 'steel_dark', 8)
    for s in (-1, 1):
        g.tube([(.3, s*.33, 1.02), (.22, s*.36, 1.01)], .02, 'rubber', 8)
        g.tube([(.34, s*.22, 1.02), (.3, s*.27, 1.2)], .006, 'steel_dark', 5)
        g.box(.28, s*.27-.05, 1.18, .30, s*.27+.05, 1.26, 'steel_dark')
    g.box(.47, -.09, .86, .56, .09, .98, 'head_light')
    g.box(-.88, -.08, .76, -.84, .08, .83, 'tail_light')
    g.tube([(-.1, -.14, .26), (-.45, -.16, .3), (-.85, -.17, .4)], .035, 'steel', 10)
    m = sharp(g.mesh('Motorbike'), 50)
    for i, (x, y, a) in enumerate(site['motorbikes']):
        o = place(f'Motorbike {i+1}', m, W+'Bicycles and motorbikes', x, y, z(x, y), math.radians(a+R.uniform(-5, 5)), tilt=(math.radians(8), 0))
        o.color = (*mats.lin(R.choice(('#101113', '#7A1512', '#B9BDC0', '#1B2A55', '#D8DAD9'))), 1)


# ------------------------------------------------------------------ cars
def curve(points, x):
    """Smooth value through (x, y) points, flat beyond the ends."""
    if x <= points[0][0]:
        return points[0][1]
    for (xa, a), (xb, b) in zip(points, points[1:]):
        if x <= xb:
            t = (x-xa)/(xb-xa)
            return a+(b-a)*(t*t*(3-2*t)*.5+t*.5)
    return points[-1][1]


CARS = {
    # top: outline of the roof, bonnet and boot; belt: lower edge of the side windows; screens: x range of rear and front window; axles
    'Sedan': dict(L=4.62, W=.90, top=[(0, .74), (.06, .92), (.22, 1.02), (.78, 1.05), (1.55, 1.39), (2.1, 1.46), (2.75, 1.42), (3.52, 1.0), (4.15, .90), (4.46, .79), (4.58, .68), (4.62, .56)], belt=[(0, .74), (.5, .95), (2.3, .93), (3.6, .91), (4.2, .82), (4.62, .56)],
                  screens=((.84, 1.52), (2.78, 3.46)), side=(1.08, 3.26), pillars=((2.12, 2.20),), axles=(.94, 3.70), r=.325, low=.19, lamp=(.62, .76), rear=(.76, .94)),
    'Hatchback': dict(L=3.92, W=.86, top=[(0, .72), (.05, .98), (.14, 1.12), (.44, 1.43), (1.1, 1.52), (1.9, 1.51), (2.35, 1.42), (3.05, 1.02), (3.5, .92), (3.78, .79), (3.89, .68), (3.92, .55)], belt=[(0, .72), (.4, .99), (2.0, .95), (3.1, .93), (3.6, .84), (3.92, .55)],
                      screens=((.14, .44), (2.36, 2.98)), side=(.5, 2.86), pillars=((1.62, 1.70),), axles=(.68, 3.14), r=.31, low=.19, lamp=(.64, .79), rear=(.8, 1.02)),
    'SUV': dict(L=4.80, W=.93, top=[(0, .92), (.05, 1.14), (.16, 1.30), (.44, 1.66), (1.2, 1.78), (2.4, 1.77), (2.9, 1.68), (3.55, 1.20), (4.2, 1.11), (4.58, 1.0), (4.75, .88), (4.80, .70)], belt=[(0, .92), (.4, 1.14), (2.4, 1.11), (3.6, 1.09), (4.3, 1.02), (4.80, .70)],
                screens=((.17, .46), (2.92, 3.5)), side=(.55, 3.36), pillars=((1.36, 1.44), (2.32, 2.40)), axles=(.92, 3.78), r=.38, low=.26, lamp=(.82, .97), rear=(.92, 1.14)),
    'Pickup': dict(L=5.28, W=.93, top=[(0, 1.0), (.03, 1.11), (1.52, 1.12), (1.62, 1.18), (1.80, 1.70), (2.3, 1.79), (2.95, 1.77), (3.35, 1.68), (4.0, 1.20), (4.7, 1.12), (5.06, 1.02), (5.22, .9), (5.28, .72)], belt=[(0, 1.0), (.03, 1.08), (1.6, 1.11), (3.0, 1.11), (4.1, 1.09), (4.8, 1.03), (5.28, .72)],
                   screens=((1.66, 1.82), (3.38, 3.95)), side=(1.9, 3.82), pillars=((2.72, 2.80),), axles=(1.05, 4.28), r=.385, low=.28, lamp=(.84, .99), rear=(.74, 1.02)),
    'Van': dict(L=4.86, W=.93, top=[(0, 1.0), (.04, 1.5), (.14, 1.96), (.5, 2.07), (3.45, 2.07), (3.78, 1.99), (4.36, 1.30), (4.66, 1.10), (4.80, .92), (4.86, .70)], belt=[(0, 1.0), (.3, 1.13), (3.8, 1.11), (4.4, 1.05), (4.86, .70)],
                screens=((.05, .13), (3.82, 4.34)), side=(.3, 4.12), pillars=((1.42, 1.5), (2.72, 2.82)), axles=(.95, 3.98), r=.33, low=.2, lamp=(.78, .95), rear=(.82, 1.2)),
}


def car_mesh(name, detail=1):
    """Body as a skin over cross-sections, wheel arches cut out. Front looks to +x, middle of the car at x = 0."""
    q = CARS[name]
    g, L, W0, n = Geo(), q['L'], q['W'], 56 if detail else 16
    xs = sorted({round(L*i/n, 4) for i in range(n+1)} | {round(v, 4) for a in (*q['screens'], q['side'], *q['pillars']) for v in a} | {.02, .05, L-.02, L-.05}) if detail else [L*i/n for i in range(n+1)]
    c, r = L/2, q['r']

    def ring(x):
        e = min(x, L-x)
        w = W0*(1-.17*max(0, 1-e/.5)**2.4)
        T, S = curve(q['top'], x), curve(q['belt'], x)
        S = min(S, T-.02)
        lo = q['low']+.13*max(0, 1-e/.4)**1.5
        k = min(max((T-S)/.34, 0), 1)
        rw = w*.78
        p7 = (w*.88*(1-k)+(rw+.035)*k, S+(T-S)*(.55*(1-k)+.86*k))
        p8 = (w*.6*(1-k)+(rw-.07)*k, T-.012)
        return [(0, lo), (w*.80, lo), (w*.955, lo+.08), (w*1.0, lo+(S-lo)*.45), (w*.992, lo+(S-lo)*.72), (w*.968, S-.025), (w*.935, S+.012*k+.002), p7, p8, (0, T+.018)]
    rings = [ring(x) for x in xs]
    inn = lambda x, a: a[0] <= x <= a[1]
    for (xa, A), (xb, Q) in zip(zip(xs, rings), zip(xs[1:], rings[1:])):
        xm = (xa+xb)/2
        for j in range(9):
            m = 'rubber' if j == 0 else 'paint_black' if j == 1 else 'car_paint'
            if j == 6 and inn(xm, q['side']):
                m = 'paint_black' if any(inn(xm, p) for p in q['pillars']) else 'car_glass'
            if j in (7, 8) and any(inn(xm, s) for s in q['screens']):
                m = 'car_glass'
            for s in (-1, 1):
                a, b, d, e = A[j], A[j+1], Q[j], Q[j+1]
                f = [(xa-c, s*a[0], a[1]), (xb-c, s*d[0], d[1]), (xb-c, s*e[0], e[1]), (xa-c, s*b[0], b[1])]
                g.face(f if s < 0 else f[::-1], m, smooth=True)
    for x, r_, s in ((xs[0], rings[0], 1), (xs[-1], rings[-1], -1)):
        P = [(x-c, a, b) for a, b in r_]+[(x-c, -a, b) for a, b in r_[-2:0:-1]]
        g.face(P if s < 0 else P[::-1], 'car_paint')
    body = g.mesh(name+' body', weld=1e-3)
    if detail:
        cut = Geo()
        for ax in q['axles']:
            for s in (-1, 1):
                y0, y1 = sorted((s*(W0-.27), s*(W0+.3)))
                m = 28
                P = [(ax-c+(r+.05)*math.cos(2*math.pi*i/m), r+.01+(r+.05)*math.sin(2*math.pi*i/m)) for i in range(m)]
                for i in range(m):
                    a, b = P[i], P[(i+1) % m]
                    cut.face([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], 'rubber')
                cut.face([(a, y0, b) for a, b in P], 'rubber')
                cut.face([(a, y1, b) for a, b in P[::-1]], 'rubber')
        body = subtract(body, cut.mesh('cut'))
    g = Geo()
    for ax in q['axles']:
        for s in (-1, 1):
            w = ring(ax)[3][0]
            t, back = s*(w-.012), s*(w-.21)
            disc = lambda rr, yy, m=28: [(ax-c+rr*math.cos(2*math.pi*i/m), yy, r+rr*math.sin(2*math.pi*i/m)) for i in range(m)]
            prof = [(r*.96, back), (r, back+s*.02), (r, t-s*.03), (r*.97, t-s*.006), (r*.80, t), (r*.70, t-s*.008), (r*.67, t-s*.045)]
            for k, (p, o) in enumerate(zip(prof, prof[1:])):
                A, Q = disc(*p), disc(*o)
                for i in range(28):
                    j = (i+1) % 28
                    f = [A[i], A[j], Q[j], Q[i]]
                    g.face(f if s < 0 else f[::-1], 'steel' if k == 5 else 'rubber', smooth=True)
            f = disc(r*.67, t-s*.05)
            g.face(f if s < 0 else f[::-1], 'steel_dark')
            f = disc(r*.96, back)
            g.face(f[::-1] if s < 0 else f, 'rubber')
            if detail:
                for k in range(10):                           # five double spokes
                    a = 2*math.pi*(k//2)/5+.3+(.16 if k % 2 else -.16)
                    u, v = math.cos(a), math.sin(a)
                    P = lambda rr, ww, dd: (ax-c+rr*u-ww*v, t-s*dd, r+rr*v+ww*u)
                    f = [P(.03, -.02, .012), P(r*.68, -.012, .022), P(r*.68, .012, .022), P(.03, .02, .012)]
                    g.face(f if s < 0 else f[::-1], 'steel')
                f = disc(.05, t-s*.008)
                g.face(f if s < 0 else f[::-1], 'steel')
    if detail:
        T = lambda x: curve(q['belt'], x)

        def at(ps, h):
            return next((a[0]+(b[0]-a[0])*(h-a[1])/((b[1]-a[1]) or 1) for a, b in zip(ps[1:], ps[2:]) if a[1] <= h <= b[1]), .5)

        def half(x, h):                                       # on the straight skin between two cross-sections
            i = min(max(bisect.bisect_right(xs, x)-1, 0), len(xs)-2)
            t = (x-xs[i])/(xs[i+1]-xs[i])
            return at(rings[i], h)*(1-t)+at(rings[i+1], h)*t

        def patch(xa, xb, za, zb, m, k=12, rows=8, out=.005):
            """Decal that follows the side of the body. za and zb are heights as functions of 0..1."""
            cols = sorted({round(xa+(xb-xa)*i/k, 4) for i in range(k+1)} | {v for v in xs if xa < v < xb})
            P = []
            for x in cols:
                t_ = (x-xa)/(xb-xa)
                h0, h1 = za(t_), min(zb(t_), curve(q['top'], x)-.02)
                P.append([(x-c, half(x, h)+out, h+out*.5) for h in (h0+(max(h1, h0)-h0)*v/rows for v in range(rows+1))])
            for A, Q in zip(P, P[1:]):
                for j in range(rows):
                    f = [A[j], Q[j], Q[j+1], A[j+1]]
                    g.face([(x, -y, h) for x, y, h in f], m, smooth=True)
                    g.face(f[::-1], m, smooth=True)
        (l0, l1), (b0, b1) = q['lamp'], q['rear']
        patch(L-.64, L-.10, lambda t: l0+.07*(1-t), lambda t: l1-.02*t+.05*(1-t), 'paint_black', out=.007)
        patch(L-.60, L-.125, lambda t: l0+.02+.07*(1-t), lambda t: l1-.03-.02*t+.05*(1-t), 'head_light', out=.013)
        patch(.09, .44, lambda t: b0+.05*t, lambda t: b1-.03*t, 'tail_light', out=.008)
        m0 = q['side'][1]-.2
        for s in (-1, 1):
            yb, zb = half(m0, T(m0)-.05), T(m0)
            pts = [(-.11, .02), (-.10, .0), (.05, .03), (.07, .07), (.03, .12), (-.10, .14), (-.11, .12)]
            for y0, y1, k in ((yb+.05, yb+.23, 1),):
                a, b = [(m0+u-c, s*y0, zb+v) for u, v in pts], [(m0+u*.8-.02-c, s*y1, zb+.01+v*.9) for u, v in pts]
                g.face(a if s > 0 else a[::-1], 'car_paint')
                g.face(b[::-1] if s > 0 else b, 'car_paint')
                for i in range(len(pts)):
                    j = (i+1) % len(pts)
                    f = [a[i], a[j], b[j], b[i]]
                    g.face(f[::-1] if s > 0 else f, 'car_glass' if i == 6 else 'car_paint', smooth=False)
            g.box(m0-.03-c, s*(yb-.02), zb+.02, m0+.02-c, s*(yb+.07), zb+.06, 'paint_black')
            for xh in (q['side'][0]+.32, sum(q['pillars'][-1])/2+.1):    # handles
                hh = T(xh)-.12
                g.box(xh-c, s*(half(xh, hh)-.0), hh, xh+.17-c, s*(half(xh, hh)+.022), hh+.028, 'car_paint')
            lo = q['low']+.1
            for xd in [q['side'][0]+.04]+[sum(p)/2 for p in q['pillars']]+[q['side'][1]-.1]:
                if any(abs(xd-ax) < r+.07 for ax in q['axles']):
                    lo_ = 2*r+.12
                else:
                    lo_ = lo
                H = [lo_+(T(xd)-.03-lo_)*i/6 for i in range(7)]
                for z0, z1 in zip(H, H[1:]):
                    f = [(xd-.004-c, s*(half(xd, z0)+.004), z0), (xd+.004-c, s*(half(xd, z0)+.004), z0), (xd+.004-c, s*(half(xd, z1)+.004), z1), (xd-.004-c, s*(half(xd, z1)+.004), z1)]
                    g.face(f if s < 0 else f[::-1], 'paint_black')
        f, lo = L-c, q['low']+.13
        zt = curve(q['top'], L)
        nose = lambda w0, w1, z0, z1, m, d: g.face([(f+d, -w0, z0), (f+d, w0, z0), (f+d, w1, z1), (f+d, -w1, z1)], m)
        nose(.55, .50, lo+.02, lo+(zt-lo)*.46, 'paint_black', .004)       # lower intake, grille, badge
        nose(.40, .46, lo+(zt-lo)*.55, zt-.015, 'paint_black', .004)
        for k in range(3):
            h = lo+(zt-lo)*(.60+.13*k)
            nose(.40+.02*k, .40+.02*k, h, h+.012, 'steel', .007)
        nose(.05, .05, lo+(zt-lo)*.68, lo+(zt-lo)*.68+.08, 'steel', .010)
        nose(.19, .19, lo+(zt-lo)*.30, lo+(zt-lo)*.30+.11, 'white_plastic', .010)
        g.face([(-c-.006, .19, b0-.12), (-c-.006, -.19, b0-.12), (-c-.006, -.19, b0-.01), (-c-.006, .19, b0-.01)], 'white_plastic')
        g.face([(-c-.004, .62, q['low']+.15), (-c-.004, -.62, q['low']+.15), (-c-.004, -.62, q['low']+.27), (-c-.004, .62, q['low']+.27)], 'paint_black')
        if name == 'Pickup':                                  # open bed
            g.box(.12-c, -.78, 1.139, 1.52-c, .78, 1.143, 'rubber', 'z')
        if name == 'SUV':
            for s in (-1, 1):
                g.tube([(x-c, s*.62, curve(q['top'], x)+d) for x, d in ((.85, -.02), (.95, .035), (1.8, .035), (2.6, .035), (2.7, -.02))], .014, 'steel', 8)
        g.tube([(.95-c, 0, curve(q['top'], .95)), (.72-c, 0, curve(q['top'], .95)+.12)], .006, 'paint_black', 4) if name != 'Pickup' else None
    rest = g.mesh(name+' parts', weld=1e-4)
    me = join(name, body, rest)
    return sharp(me, 32)


def subtract(me, cutter):
    """Mesh minus another closed mesh."""
    a, b = bpy.data.objects.new('a', me), bpy.data.objects.new('b', cutter)
    for o in (a, b):
        bpy.context.scene.collection.objects.link(o)
    m = a.modifiers.new('cut', 'BOOLEAN')
    m.operation, m.object, m.solver, m.material_mode = 'DIFFERENCE', b, 'EXACT', 'TRANSFER'
    bpy.context.view_layer.update()
    out = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for o in (a, b):
        d = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(d)
    return out


def join(name, *parts):
    """Several meshes as one, materials kept."""
    import bmesh
    bm, slots = bmesh.new(), []
    for p in parts:
        n = len(bm.faces)
        bm.from_mesh(p)
        bm.faces.ensure_lookup_table()
        idx = []
        for m in p.materials:
            if m not in slots:
                slots.append(m)
            idx.append(slots.index(m))
        for f in bm.faces[n:]:
            f.material_index = idx[f.material_index] if idx else 0
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in slots:
        me.materials.append(m)
    for p in parts:
        bpy.data.meshes.remove(p)
    return me


def cars(site, z):
    kinds = {k: car_mesh(k) for k in CARS}
    far = {k: car_mesh(k, 0) for k in ('Sedan', 'SUV', 'Pickup')}
    R2 = random.Random(5)
    pick = lambda c: R2.choice(('Sedan', 'Sedan', 'Hatchback', 'SUV', 'SUV', 'Pickup') if c != 'navy' else ('Sedan',))
    mats.plain('head_light_off', '#A9B3B8', .12, .5, grain=0)
    mats.plain('tail_light_off', '#6B1411', .2, grain=0)

    def lamps_off(o):
        """Parked cars do not shine. Only the object gets the other paint, the mesh stays shared with the cars on the road."""
        for slot in o.material_slots:
            for k in ('head_light', 'tail_light'):
                if slot.material == mats.get(k):
                    slot.link, slot.material = 'OBJECT', mats.get(k+'_off')
                    break
    i = 0
    for group, where in (('parked', 'Cars/Parked'), ('moving', 'Cars/On the road')):
        for x, y, a, c in site['cars'][group]:
            i += 1
            k = 'Van' if (x, y) == (-28.7, -18.6) or (x, y) == (-28.8, -1.7) else pick(c)
            hall = -38 < x < -7 and -26 < y < 14.9
            o = place(f'Car {i:02d} {k}', kinds[k], where, x, y, .69 if hall else z(x, y), math.radians(a+(R2.uniform(-2.5, 2.5) if group == 'parked' else 0)))
            o.color = (*mats.lin(COLORS[c]), 1)
            if group == 'parked':
                lamps_off(o)
    lot = []                                                  # rows in the two car parks to the east
    for x0, y, a, n, step in ((87.0, -36.0, -90, 8, 3.0), (78.0, -15.4, -90, 11, 3.0), (87.0, -27.0, 90, 6, 3.0)):
        lot += [(x0+step*k, y+R2.uniform(-.25, .25), a+R2.uniform(-2, 2)+(180 if R2.random() < .2 else 0)) for k in range(n) if R2.random() < .78]
    for x, y, a in lot:
        i += 1
        k = R2.choice(('Sedan', 'Hatchback', 'SUV', 'SUV', 'Pickup'))
        o = place(f'Car {i:02d} {k}', kinds[k], 'Cars/Parked', x, y, z(x, y), math.radians(a))
        o.color = (*mats.lin(COLORS[R2.choice(('white', 'white', 'silver', 'black', 'grey', 'red', 'teal', 'brown', 'blue'))]), 1)
        lamps_off(o)
    return far
