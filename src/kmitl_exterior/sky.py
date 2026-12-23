"""Four skies for the KMITL School of IT model. Each one is a World: the photo sky gives light, sun, shadows and reflections.

EEVEE Next pulls the sun out of the picture and turns it into a sun lamp with sharp shadows, Cycles samples it directly,
so no lamp has to be added or moved. Turn the sky with the 'Rotation Z' value of the Mapping node.
"""
import bpy
import math

# the rotation puts the sun where it stands over Bangkok in winter: day in the south-east, gold low in the south-east, sunset
# in the west-south-west, moon in the south-east. tint colours the light, fill is extra light from the sky without the sun (softer shadows),
# look is (brightness, saturation) of the sky the camera sees
SKIES = {
    'day': {'title': 'KMITL Sky 1 Day', 'src': 'kloofendal_48d_partly_cloudy_puresky', 'rot': 15.7, 'strength': 2.4, 'tint': (1, 1, 1), 'fill': 1.0, 'look': (1.25, .92), 'exposure': -0.05, 'lights': 0.0, 'room': .16, 'haze': (.56, .67, .86), 'far': 6000},
    'gold': {'title': 'KMITL Sky 2 Gold', 'src': 'table_mountain_2_puresky', 'rot': -6.8, 'strength': 3.0, 'tint': (1.19, .96, .68), 'fill': 1.35, 'look': (.9, 1.0), 'exposure': 0.15, 'lights': .25, 'room': .10, 'haze': (1.15, .89, .56), 'far': 8000},
    'sunset': {'title': 'KMITL Sky 3 Sunset', 'src': 'belfast_sunset_puresky', 'rot': 119.3, 'strength': 1.1, 'tint': (1.06, .96, .94), 'fill': 1.0, 'look': (.85, 1.1), 'exposure': 0.25, 'lights': .7, 'room': .10, 'haze': (1.0, .62, .50), 'far': 9000},
    'night': {'title': 'KMITL Sky 4 Night', 'src': 'qwantani_moon_noon_puresky', 'rot': 23.5, 'strength': .10, 'tint': (.50, .74, 1.30), 'fill': 1.0, 'look': (.8, 1.1), 'exposure': 1.5, 'lights': 1.0, 'room': .004, 'haze': (.012, .020, .040), 'far': 3000},
}
SUN = 10                                    # pixels brighter than this belong to the sun
GROUND = {'day': (.20, .19, .15), 'gold': (.20, .19, .15), 'sunset': (.20, .19, .17), 'night': (.18, .18, .17)}


def make_world(key, folder):
    s = SKIES[key]
    w = bpy.data.worlds.new(s['title'])
    w.use_nodes = True
    t = w.node_tree
    bg, out = t.nodes['Background'], t.nodes['World Output']
    env, mp, tc = (t.nodes.new('ShaderNode'+k) for k in ('TexEnvironment', 'Mapping', 'TexCoord'))
    env.image = bpy.data.images.load(f'{folder}/kmitl_sky_{key}.exr', check_existing=True)
    env.image.colorspace_settings.name = 'Linear Rec.709'
    env.label, mp.label, bg.label = 'Sky photo (CC0, Poly Haven)', 'Turn the sky: Rotation Z', 'Brightness of sky and sun'
    mp.inputs['Rotation'].default_value[2] = math.radians(s['rot'])
    bg.inputs[1].default_value = s['strength']
    t.links.new(tc.outputs['Generated'], mp.inputs[0])
    t.links.new(mp.outputs[0], env.inputs[0])
    tint, look, pick, ray, low, more, both = (t.nodes.new('ShaderNode'+k) for k in ('Mix', 'HueSaturation', 'Mix', 'LightPath', 'VectorMath', 'VectorMath', 'VectorMath'))
    tint.data_type = pick.data_type = 'RGBA'
    tint.blend_type, tint.label, look.label, pick.label = 'MULTIPLY', 'Colour of the light', 'Sky seen by the camera', 'Camera or light'
    tint.inputs[0].default_value, tint.inputs[7].default_value = 1.0, (*s['tint'], 1)
    look.inputs['Value'].default_value, look.inputs['Saturation'].default_value = s['look']
    t.links.new(env.outputs[0], tint.inputs[6])
    t.links.new(tint.outputs[2], look.inputs['Color'])
    t.links.new(ray.outputs['Is Camera Ray'], pick.inputs[0])
    low.operation, more.operation, both.operation = 'MINIMUM', 'SCALE', 'ADD'
    low.label, more.label, both.label = 'Sky without the sun', 'More light in the shadows (Scale)', 'Light on the model'
    low.inputs[1].default_value, more.inputs['Scale'].default_value = (SUN,)*3, s['fill']-1
    t.links.new(tint.outputs[2], low.inputs[0])
    t.links.new(low.outputs[0], more.inputs[0])
    t.links.new(more.outputs[0], both.inputs[0])
    t.links.new(tint.outputs[2], both.inputs[1])
    t.links.new(both.outputs[0], pick.inputs[6])
    t.links.new(look.outputs[0], pick.inputs[7])
    t.links.new(pick.outputs[2], bg.inputs[0])
    for n, x, y in ((tc, -1300, 0), (mp, -1100, 0), (env, -850, 0), (tint, -550, 0), (look, 50, -250), (low, -350, 0), (more, -150, 0), (both, 50, 0), (ray, 50, 250), (pick, 250, 0), (bg, 450, 0), (out, 650, 0)):
        n.location = (x, y)
    w.use_sun_shadow, w.sun_threshold, w.sun_angle = True, SUN*s['strength']*s['fill'], math.radians(.6)
    w.sun_shadow_filter_radius, w.sun_shadow_maximum_resolution = 1.0, .001
    w.probe_resolution = '2048'
    w['mood'], w['exposure'] = key, s['exposure']           # the story engine reads both
    w['lights_on'], w['room_light'] = s['lights'], s['room']
    w['haze_color'], w['haze_density'] = [*s['haze'], 1.0], 1.0/s['far']
    for k, d, m in (('lights_on', 'Windows, lamps and signs shine: 0 off, 1 night', 1.0), ('room_light', 'Daylight inside the rooms behind the windows', 1.0), ('haze_density', 'Air haze per metre, 0 = none', .01)):
        w.id_properties_ui(k).update(min=0.0, max=m, soft_min=0.0, soft_max=m, description=d)
    w.id_properties_ui('haze_color').update(subtype='COLOR', min=0.0, max=4.0, description='Colour of the haze, close to the sky at the horizon')
    w.use_fake_user = True
    return w


def convert(src, dst, key):
    """8K .hdr to a half-float EXR of about 12 MB. The lower half becomes light that the ground would throw back."""
    import numpy as np
    import OpenImageIO as oiio
    im = oiio.ImageBuf(src).get_pixels(oiio.FLOAT)[..., :3]
    h, w = im.shape[:2]
    el = (.5-(np.arange(h)+.5)/h)*180
    k = np.cos(np.radians(el))*np.sin(np.radians(np.maximum(el, 0)))*(2*np.pi/w)*(np.pi/h)
    ground = np.array(GROUND[key])*(im.sum(1)*k[:, None]).sum(0)/np.pi
    row = im[(el > .15) & (el < .6)].mean(0)
    n = 2*int(w*6/360)+1
    row = np.stack([np.convolve(np.r_[row[-n:, c], row[:, c], row[:n, c]], np.ones(n)/n, 'same')[n:-n] for c in range(3)], -1)
    t = np.clip(-el/14, 0, 1)
    t = (t*t*(3-2*t))[:, None, None]
    low = el < 0
    im[low] = row[None]*(1-t[low])+ground[None, None]*t[low]
    spec = oiio.ImageSpec(w, h, 3, 'half')
    spec.attribute('compression', 'dwaa:35')
    b = oiio.ImageBuf(spec)
    b.set_pixels(oiio.ROI(), np.minimum(im, 60000).astype(np.float32).copy())
    if not b.write(dst):
        raise RuntimeError(b.geterror())
