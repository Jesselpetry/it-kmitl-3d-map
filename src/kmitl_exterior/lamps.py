"""Real lamps. The hall under the building is lit in every scene, the street and the garden only when it is dark.

Collections: 'Lamps/Hall' (always on) and 'Night lights' (left out of the daylight scenes).
"""
import bpy
import math
from kit import SHIFT, col

WARM, SODIUM, COOL = (1.0, .74, .47), (1.0, .60, .28), (.86, .94, 1.0)


def lamp(name, kind, where, at, watt, color, size=.1, turn=(0, 0, 0), reach=None, **more):
    data = bpy.data.lights.get(name.rstrip(' 0123456789')) or bpy.data.lights.new(name.rstrip(' 0123456789'), kind)
    data.energy, data.color = watt, color
    if kind == 'AREA':
        data.shape, data.size, data.size_y = 'RECTANGLE', *size
    else:
        data.shadow_soft_size = size
    data.shadow_maximum_resolution = .04                      # finer shadows of all lamps together overflow the buffer of EEVEE
    for k, v in more.items():
        setattr(data, k, v)
    if reach:
        data.use_custom_distance, data.cutoff_distance = True, reach
    o = bpy.data.objects.new(name, data)
    o.location, o.rotation_euler = [a+b for a, b in zip(at, SHIFT)], turn
    col(where).objects.link(o)
    return o


def build(site, plan):
    z, N, H = plan.z, 'Night lights', 'Site/Lamps/Hall under the building'
    for i, (x, y) in enumerate(((-14.5, -19.5), (-14.5, -7.5), (-14.5, 5.0), (-24.0, -19.5), (-24.0, -7.5), (-24.0, 5.0), (-32.5, -19.5), (-32.5, -7.5), (-32.5, 5.0))):
        lamp(f'Hall light {i+1}', 'AREA', H, (x, y, 3.85), 90, COOL, (7.0, 9.0), reach=22)
    for i, (x, y, a) in enumerate(site['road_lamps']):
        a = math.radians(a)
        lamp(f'Road lamp {i+1}', 'SPOT', N, (x+2.3*math.cos(a), y+2.3*math.sin(a), z(x, y)+9.0), 2600, SODIUM, .12, reach=45, spot_size=math.radians(150), spot_blend=.7)
    for i, (x, y) in enumerate(site['street_lamps']):
        lamp(f'Path lamp {i+1}', 'POINT', N, (x, y, z(x, y)+3.7), 900, WARM, .16, reach=30, use_shadow=False)
    for i, (x, y) in enumerate(site['garden_lamps']):
        lamp(f'Garden lamp {i+1}', 'POINT', N, (x, y, z(x, y)+.95), 150, WARM, .1, reach=12, use_shadow=False)
    for i, (x, y) in enumerate(((-55.8, -30.2), (-55.8, -23.0), (-55.8, -14.0))):
        lamp(f'Gate canopy lamp {i+1}', 'AREA', N, (x, y, 4.7), 1000, WARM, (8.0, 4.0), reach=22)
    for i, (x, y, w, sx, sy) in enumerate(((36.8, -11.0, 1200, 5.0, 7.0), (29.5, -20.5, 1200, 9.0, 3.0))):
        lamp(f'Entrance lamp {i+1}', 'AREA', N, (x, y, 7.2), w, WARM, (sx, sy), reach=26, specular_factor=0.0)
    lamp('Stair lamp', 'SPOT', N, (51.2, -4.0, 9.5), 2600, WARM, .2, (math.radians(38), 0, math.radians(150)), 40, spot_size=math.radians(100), spot_blend=1.0)
    # flood lights in the planting strip wash the south front from below, three more stand on the terrace
    up = (math.radians(162), 0, 0)
    for i in range(9):
        lamp(f'Front flood light {i+1}', 'SPOT', N, (-44.0+i*6.4, -29.6, .4), 2400, (1.0, .80, .58), .25, up, 40, spot_size=math.radians(120), spot_blend=1.0)
    for i, x in enumerate((39.0, 44.0, 49.0)):
        lamp(f'Terrace flood light {i+1}', 'SPOT', N, (x, -3.4, 3.1), 2000, (1.0, .80, .58), .25, up, 40, spot_size=math.radians(120), spot_blend=1.0)
