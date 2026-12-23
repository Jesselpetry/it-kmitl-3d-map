"""Export a lightweight, material-accurate WebGL GLB and Y-up cameras JSON from models/kmitl_exterior.blend.

Usage (read-only on models/kmitl_exterior.blend; never saves over the .blend):
  ./map export-web
  bash src/kmitl_exterior/bl.sh -b models/kmitl_exterior.blend --python-exit-code 1 -P src/kmitl_exterior/export_web.py -- \
      [--out web/public/models/kmitl_web.glb] \
      [--cameras-out web/src/data/cameras_yup.json] \
      [--max-diff 1024] [--max-nor 512] [--draco-level 6] [--image-quality 80] [--no-cars]
"""
import argparse
import json
import math
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))

# Collections to exclude from the web GLB:
# - 'Plants' has 13.2M-vertex realistic trees + Geometry-Node grass (replaced by lightweight 'Plants for the toon look')
# - 'Night lights', 'Lamps inside', 'Canteen lamps', 'Hall under the building' are Blender light/probe objects
# - 'Cameras' are exported separately as cameras_yup.json
# - 'Far trees' and 'Traffic' are 0-poly Geometry-Node point-cloud scatterers
EXCLUDED_COLLECTIONS = {
    'Plants',
    'Night lights',
    'Cameras',
    'Far trees',
    'Traffic',
    'Lamps inside',
    'Canteen lamps',
    'Hall under the building',
}

# Collections to explicitly ensure are un-excluded and visible (in particular 'Plants for the toon look')
FORCE_ENABLE_COLLECTIONS = {
    'kmitl_exterior',
    'Building',
    'Inside',
    'Canteen',
    'Site',
    'Surroundings',
    'Cars',
    'Plants for the toon look',
}

# Road markings use asphalt/concrete photo textures blended with paint in Blender;
# for glTF we preserve their solid paint color (with optional normal map) so stripes don't turn dark asphalt grey.
ROAD_PAINT_PREFIXES = ('KMITL mark_', 'KMITL gate_', 'KMITL conc_')

# Transparent / see-through glass and veil materials (converted to BLEND Principled BSDF so interior is visible!)
TRANSPARENT_OVERRIDES = {
    'KMITL glass_lobby': {'hex': '#8EB5B8', 'rough': 0.08, 'metal': 0.05, 'alpha': 0.28, 'ior': 1.50},
    'KMITL glass_clear': {'hex': '#CBE2DE', 'rough': 0.06, 'metal': 0.05, 'alpha': 0.22, 'ior': 1.50},
    'KMITL canteen_frosted': {'hex': '#C2D4D0', 'rough': 0.28, 'metal': 0.00, 'alpha': 0.42, 'ior': 1.50},
    'KMITL chainlink': {'hex': '#A9AEB0', 'rough': 0.45, 'metal': 0.70, 'alpha': 0.35, 'ior': 1.50},
    'KMITL spray': {'hex': '#EFF6FA', 'rough': 0.20, 'metal': 0.00, 'alpha': 0.45, 'ior': 1.33},
}

# Architectural reflective windows (opaque by day, clean dark blue-grey reflective tint;
# frontend can toggle warm interior emissive glow on these material names in Night mode).
WINDOW_OVERRIDES = {
    'KMITL glass_ribbon': {'hex': '#234A6E', 'rough': 0.08, 'metal': 0.35, 'ior': 1.52},
    'KMITL glass_window': {'hex': '#1C3752', 'rough': 0.08, 'metal': 0.35, 'ior': 1.52},
    'KMITL glass_curtain': {'hex': '#183046', 'rough': 0.08, 'metal': 0.35, 'ior': 1.52},
    'KMITL glass_dark': {'hex': '#111E28', 'rough': 0.08, 'metal': 0.30, 'ior': 1.52},
    'KMITL canteen_pane': {'hex': '#16222B', 'rough': 0.08, 'metal': 0.30, 'ior': 1.52},
    'KMITL glass_far': {'hex': '#1A2B36', 'rough': 0.10, 'metal': 0.25, 'ior': 1.50},
    'KMITL car_glass': {'hex': '#0B1014', 'rough': 0.06, 'metal': 0.20, 'ior': 1.52},
}

# Emissive lamps, signs, LEDs, skylights & backlit screens.
# Night-only lamps get a gentle daytime emissiveStrength (0.08-0.12) so their exact warm emissiveFactor color
# is preserved in the GLB and the Three.js frontend can boost emissiveIntensity cleanly in Night mode.
EMISSIVE_OVERRIDES = {
    'KMITL tube_light': {'emit': '#EAF3FF', 'strength': 1.20},
    'KMITL downlight': {'emit': '#F3F5FF', 'strength': 1.40},
    'KMITL downlight_warm': {'emit': '#FFCF94', 'strength': 1.30},
    'KMITL canteen_tube': {'emit': '#EAF3FF', 'strength': 0.55},
    'KMITL canteen_globe': {'emit': '#FFE9C4', 'strength': 0.45},
    'KMITL street_light': {'emit': '#FFE2B0', 'strength': 0.10},
    'KMITL garden_light': {'emit': '#FFD9A0', 'strength': 0.10},
    'KMITL sign_light': {'emit': '#FFFFFF', 'strength': 0.10},
    'KMITL head_light': {'emit': '#FFF4DE', 'strength': 0.30},
    'KMITL tail_light': {'emit': '#FF1D0F', 'strength': 0.25},
    'KMITL beacon': {'emit': '#FF3A20', 'strength': 0.85},
    'KMITL led_red': {'emit': '#FF2A12', 'strength': 1.25},
    'KMITL led_white': {'emit': '#FFFFFF', 'strength': 1.20},
    'KMITL room_glow': {'emit': '#FFF0DA', 'strength': 0.50},
    'KMITL screen_blue': {'emit': '#2C3FC4', 'strength': 1.00},
    'KMITL skylight': {'emit': '#EAF2FF', 'strength': 1.00},
    'KMITL canteen_skylight': {'emit': '#F6F9FF', 'strength': 0.85},
    'KMITL canteen_daylight': {'emit': '#DDEBFA', 'strength': 0.85},
    'KMITL cove': {'emit': '#A9CBEA', 'strength': 0.55},
    'KMITL perforated': {'emit': '#FFF3DC', 'strength': 0.08},
    'KMITL canteen_louvre': {'emit': '#DDE8E0', 'strength': 0.06},
}

# Natural photo-texture tint adjustments where mats.py mixes extra procedural color over photo()
PHOTO_TINT_OVERRIDES = {
    'KMITL lawn': '#7EA642',
    'KMITL field': '#9BB564',
    'KMITL asphalt': '#B2B0AC',
    'KMITL asphalt_gate': '#8A8A88',
    'KMITL road_concrete': '#C9C0B1',
    'KMITL pavement': '#F0E4CD',
    'KMITL concrete_floor': '#F2EEE4',
    'KMITL yard': '#EEE6D7',
    'KMITL aggregate': '#D6CCB9',
    'KMITL soil': '#C1B09A',
    'KMITL gravel': '#7B7872',
    'KMITL gravel_red': '#CEAAA0',
    'KMITL herringbone': '#EED0B7',
    'KMITL brick': '#96624F',
    'KMITL dirt': '#D5C0A1',
    'KMITL bare': '#DAC29D',
    'KMITL ballast': '#B2927F',
}


def hex_to_linear(h):
    """Convert #RRGGBB sRGB hex string to linear (r, g, b) tuple."""
    rgb = (int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)


def linear_to_hex(rgb):
    """Convert linear (r, g, b) tuple to #RRGGBB sRGB hex string."""
    out = []
    for c in rgb[:3]:
        c = max(0.0, min(1.0, float(c)))
        s = 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055
        out.append(f'{int(round(max(0.0, min(1.0, s)) * 255)):02X}')
    return ''.join(out)


def clamp(v, lo, hi):
    return max(lo, min(hi, float(v)))


def eval_float(socket, default=0.5, depth=0):
    """Recursively evaluate a representative scalar value from a Blender shader socket."""
    if socket is None or depth > 14:
        return default
    if not socket.is_linked:
        val = socket.default_value
        if isinstance(val, (int, float)):
            return float(val)
        if hasattr(val, '__len__') and len(val) >= 3:
            return float(0.2126 * val[0] + 0.7152 * val[1] + 0.0722 * val[2])
        return default

    link = socket.links[0]
    nd = link.from_node
    t = nd.type

    if t == 'VALUE':
        return float(nd.outputs[0].default_value)
    if t == 'MATH':
        a = eval_float(nd.inputs[0], 0.5, depth + 1)
        b = eval_float(nd.inputs[1], 0.5, depth + 1) if len(nd.inputs) > 1 else 0.0
        op = nd.operation
        if op == 'ADD':
            res = a + b
        elif op == 'SUBTRACT':
            res = a - b
        elif op == 'MULTIPLY':
            res = a * b
        elif op == 'DIVIDE':
            res = a / b if abs(b) > 1e-6 else default
        elif op == 'MULTIPLY_ADD':
            c = eval_float(nd.inputs[2], 0.0, depth + 1) if len(nd.inputs) > 2 else 0.0
            res = a * b + c
        elif op == 'MINIMUM':
            res = min(a, b)
        elif op == 'MAXIMUM':
            res = max(a, b)
        elif op == 'ABSOLUTE':
            res = abs(a)
        elif op == 'POWER':
            res = (max(a, 0.0) ** b) if a >= 0 else 0.0
        elif op == 'LESS_THAN':
            res = 0.25
        elif op == 'GREATER_THAN':
            res = 0.25
        elif op == 'EXPONENT':
            res = math.exp(clamp(a, -10.0, 10.0))
        else:
            res = default
        return clamp(res, 0.0, 1.0) if nd.use_clamp else res
    if t == 'MIX' and nd.data_type == 'FLOAT':
        f = clamp(eval_float(nd.inputs[0], 0.5, depth + 1), 0.0, 1.0)
        a = eval_float(nd.inputs[2], default, depth + 1)
        b = eval_float(nd.inputs[3], default, depth + 1)
        return a * (1.0 - f) + b * f
    if t == 'MAP_RANGE':
        x = eval_float(nd.inputs[0], 0.5, depth + 1)
        fmin = eval_float(nd.inputs[1], 0.0, depth + 1)
        fmax = eval_float(nd.inputs[2], 1.0, depth + 1)
        tmin = eval_float(nd.inputs[3], 0.0, depth + 1)
        tmax = eval_float(nd.inputs[4], 1.0, depth + 1)
        if abs(fmax - fmin) < 1e-6:
            return 0.5 * (tmin + tmax)
        u = clamp((x - fmin) / (fmax - fmin), 0.0, 1.0)
        return tmin + u * (tmax - tmin)
    if t == 'TEX_BRICK':
        # Fac output is mortar mask (~5-10% mortar, mostly brick)
        return 0.08 if link.from_socket == nd.outputs[1] else 0.5
    if t in ('TEX_NOISE', 'TEX_WHITE_NOISE', 'TEX_VORONOI'):
        return 0.5
    if t == 'ATTRIBUTE':
        if nd.attribute_name == 'lights_on':
            return 0.0
        if nd.attribute_name == 'room_light':
            return 1.0
        return 0.5
    if t == 'CAMERA':
        return 15.0
    return default


def find_primary_bsdf(nt):
    """Find the primary Principled BSDF in a material node tree (bypassing Haze and MixShader)."""
    out_node = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None)
    if out_node is None:
        out_node = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)

    visited = set()

    def walk(node):
        if node is None or node in visited:
            return None
        visited.add(node)
        if node.type == 'BSDF_PRINCIPLED':
            return node
        if node.type == 'GROUP' and (node.name == 'Haze' or (node.node_tree and node.node_tree.name == 'KMITL Haze')):
            if node.inputs and node.inputs[0].is_linked:
                return walk(node.inputs[0].links[0].from_node)
        if node.type in ('MIX_SHADER', 'ADD_SHADER'):
            # Prefer Principled BSDF branch over Transparent/Translucent/Glossy/Emission
            for idx in (1, 2, 0):
                if idx < len(node.inputs) and node.inputs[idx].is_linked:
                    found = walk(node.inputs[idx].links[0].from_node)
                    if found is not None:
                        return found
        return None

    if out_node and out_node.inputs[0].is_linked:
        found = walk(out_node.inputs[0].links[0].from_node)
        if found is not None:
            return found

    return next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)


def extract_photo_info(mat):
    """Inspect a material's node tree for CC0 photo diffuse/normal textures and Mapping scale.

    Returns dict with keys: diff_img, nor_img, uv_scale, nor_strength, uv_map
    or None if the material has no TEX_IMAGE nodes.
    """
    if not mat.use_nodes or not mat.node_tree:
        return None
    nt = mat.node_tree
    tex_nodes = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image is not None]
    if not tex_nodes:
        return None

    diff_node = None
    nor_node = None
    nor_strength = 0.55
    uv_map = 'UVMap'

    # Find normal map node first so we identify the exact normal image & strength
    for n in nt.nodes:
        if n.type == 'NORMAL_MAP':
            if n.uv_map:
                uv_map = n.uv_map
            nor_strength = clamp(eval_float(n.inputs['Strength'], 0.55), 0.1, 1.0)
            if n.inputs['Color'].is_linked:
                src = n.inputs['Color'].links[0].from_node
                if src.type == 'TEX_IMAGE' and src.image is not None:
                    nor_node = src
            break

    # Pick the unrotated (Rotation Z == 0) diffuse TEX_IMAGE if multiple exist (mats.photo uses 0 deg + 37 deg)
    diff_candidates = [
        n for n in tex_nodes
        if n != nor_node and n.image.colorspace_settings.name != 'Non-Color' and '_nor' not in n.image.name
    ]
    for cand in diff_candidates:
        if cand.inputs['Vector'].is_linked:
            vec_src = cand.inputs['Vector'].links[0].from_node
            if vec_src.type == 'MAPPING' and abs(vec_src.inputs['Rotation'].default_value[2]) < 1e-4:
                diff_node = cand
                break
    if diff_node is None and diff_candidates:
        diff_node = diff_candidates[0]

    # Extract UV scale from Mapping node feeding diff_node (or nor_node)
    uv_scale = (1.0, 1.0, 1.0)
    ref_node = diff_node or nor_node
    if ref_node and ref_node.inputs['Vector'].is_linked:
        vec_src = ref_node.inputs['Vector'].links[0].from_node
        if vec_src.type == 'MAPPING':
            s = vec_src.inputs['Scale'].default_value
            uv_scale = (float(s[0]), float(s[1]), float(s[2]))

    return {
        'diff_img': diff_node.image if diff_node else None,
        'nor_img': nor_node.image if nor_node else None,
        'uv_scale': uv_scale,
        'nor_strength': nor_strength,
        'uv_map': uv_map,
    }


def convert_material(mat):
    """Rebuild a material into a clean glTF 2.0-compliant Principled BSDF -> Material Output graph."""
    name = mat.name
    mat.use_nodes = True
    nt = mat.node_tree

    # Extract properties from the original graph BEFORE clearing it
    orig_bsdf = find_primary_bsdf(nt)
    photo = extract_photo_info(mat)

    rough = 0.65
    metal = 0.0
    ior = 1.5
    spec = 0.5
    coat = 0.0
    coat_rough = 0.05

    if orig_bsdf is not None:
        rough = clamp(eval_float(orig_bsdf.inputs['Roughness'], 0.65), 0.04, 1.0)
        metal = clamp(eval_float(orig_bsdf.inputs['Metallic'], 0.0), 0.0, 1.0)
        ior = clamp(eval_float(orig_bsdf.inputs['IOR'], 1.5), 1.0, 2.5)
        if 'Specular IOR Level' in orig_bsdf.inputs:
            spec = clamp(eval_float(orig_bsdf.inputs['Specular IOR Level'], 0.5), 0.0, 1.0)
        if 'Coat Weight' in orig_bsdf.inputs:
            coat = clamp(eval_float(orig_bsdf.inputs['Coat Weight'], 0.0), 0.0, 1.0)
        if 'Coat Roughness' in orig_bsdf.inputs:
            coat_rough = clamp(eval_float(orig_bsdf.inputs['Coat Roughness'], 0.05), 0.02, 1.0)

    # Base linear color: prefer brand property (exact sRGB faculty colors) -> diffuse_color
    if mat.get('brand'):
        base_rgb = hex_to_linear(mat['brand'])
    else:
        base_rgb = tuple(float(c) for c in mat.diffuse_color[:3])

    alpha = 1.0
    use_blend = False
    use_backface_culling = True
    emit_rgb = None
    emit_strength = 0.0

    # Category 1: Transparent glass & veils
    if name in TRANSPARENT_OVERRIDES:
        cfg = TRANSPARENT_OVERRIDES[name]
        base_rgb = hex_to_linear(cfg['hex'])
        rough = cfg['rough']
        metal = cfg['metal']
        alpha = cfg['alpha']
        ior = cfg['ior']
        use_blend = True
        use_backface_culling = False
        photo = None

    # Category 2: Architectural reflective windows
    elif name in WINDOW_OVERRIDES:
        cfg = WINDOW_OVERRIDES[name]
        base_rgb = hex_to_linear(cfg['hex'])
        rough = cfg['rough']
        metal = cfg['metal']
        ior = cfg['ior']
        photo = None

    # Category 3: Horizon rim -> keep opaque so it never breaks WebGL transparent depth sorting
    elif name == 'KMITL farland_rim':
        rough = 1.0
        metal = 0.0
        alpha = 1.0
        use_blend = False

    # Category 4: Emissive lamps, signs, LEDs, skylights
    if name in EMISSIVE_OVERRIDES:
        ecfg = EMISSIVE_OVERRIDES[name]
        emit_rgb = hex_to_linear(ecfg['emit'])
        emit_strength = float(ecfg['strength'])

    # Rebuild clean glTF-compliant node tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (420, 0)

    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (80, 0)
    bsdf.inputs['Base Color'].default_value = (*base_rgb, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['IOR'].default_value = ior
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = spec
    if 'Coat Weight' in bsdf.inputs and coat > 0.01:
        bsdf.inputs['Coat Weight'].default_value = coat
        if 'Coat Roughness' in bsdf.inputs:
            bsdf.inputs['Coat Roughness'].default_value = coat_rough
    bsdf.inputs['Alpha'].default_value = alpha

    if emit_rgb is not None and emit_strength > 0.0:
        bsdf.inputs['Emission Color'].default_value = (*emit_rgb, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    else:
        bsdf.inputs['Emission Color'].default_value = (0.0, 0.0, 0.0, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 0.0

    # Category 5: Photo-textured ground/surfaces (with UV Mapping scale -> KHR_texture_transform)
    is_road_paint = name.startswith(ROAD_PAINT_PREFIXES)
    if photo is not None and (photo['diff_img'] or photo['nor_img']):
        uv_node = nt.nodes.new('ShaderNodeUVMap')
        uv_node.uv_map = photo['uv_map']
        uv_node.location = (-900, 0)

        mapping = nt.nodes.new('ShaderNodeMapping')
        mapping.location = (-700, 0)
        mapping.inputs['Scale'].default_value = photo['uv_scale']
        nt.links.new(uv_node.outputs['UV'], mapping.inputs['Vector'])

        if photo['diff_img'] is not None and not is_road_paint:
            tex_diff = nt.nodes.new('ShaderNodeTexImage')
            tex_diff.image = photo['diff_img']
            tex_diff.location = (-440, 180)
            nt.links.new(mapping.outputs['Vector'], tex_diff.inputs['Vector'])

            tint_hex = PHOTO_TINT_OVERRIDES.get(name)
            tint_rgb = hex_to_linear(tint_hex) if tint_hex else base_rgb

            # Blender 4.5 glTF exporter recognizes Mix(RGBA, MULTIPLY, Fac=1.0) and exports
            # BOTH baseColorTexture and baseColorFactor!
            mix_mul = nt.nodes.new('ShaderNodeMix')
            mix_mul.data_type = 'RGBA'
            mix_mul.blend_type = 'MULTIPLY'
            mix_mul.clamp_factor = True
            mix_mul.location = (-160, 180)
            mix_mul.inputs[0].default_value = 1.0
            mix_mul.inputs[7].default_value = (*tint_rgb, 1.0)
            nt.links.new(tex_diff.outputs['Color'], mix_mul.inputs[6])
            nt.links.new(mix_mul.outputs[2], bsdf.inputs['Base Color'])

        if photo['nor_img'] is not None:
            tex_nor = nt.nodes.new('ShaderNodeTexImage')
            tex_nor.image = photo['nor_img']
            tex_nor.location = (-440, -180)
            nt.links.new(mapping.outputs['Vector'], tex_nor.inputs['Vector'])

            nmap = nt.nodes.new('ShaderNodeNormalMap')
            nmap.space = 'TANGENT'
            nmap.uv_map = photo['uv_map']
            nmap.inputs['Strength'].default_value = 0.35 if is_road_paint else photo['nor_strength']
            nmap.location = (-160, -180)
            nt.links.new(tex_nor.outputs['Color'], nmap.inputs['Color'])
            nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])

    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    # Configure Blender 4.5 transparency / culling properties for glTF alphaMode
    if use_blend:
        mat.surface_render_method = 'BLENDED'
        mat.use_backface_culling = use_backface_culling
        if hasattr(mat, 'blend_method'):
            mat.blend_method = 'BLEND'
    else:
        mat.surface_render_method = 'DITHERED'
        mat.use_backface_culling = False
        if hasattr(mat, 'blend_method'):
            mat.blend_method = 'OPAQUE'


def split_car_paint_materials(kept_objects):
    """Split shared 'KMITL car_paint' into per-color materials linked to OBJECT slots so instanced cars keep their colors."""
    car_paint_orig = bpy.data.materials.get('KMITL car_paint')
    if car_paint_orig is None:
        return 0

    cache = {}
    assigned = 0
    for obj in kept_objects:
        if obj.type != 'MESH' or not obj.data:
            continue
        has_car_paint = any(s.material == car_paint_orig for s in obj.material_slots)
        if not has_car_paint:
            continue
        rgb = tuple(float(c) for c in obj.color[:3])
        key = linear_to_hex(rgb)
        mat = cache.get(key)
        if mat is None:
            mat = bpy.data.materials.new(f'KMITL car_paint_{key}')
            mat.use_nodes = True
            mat.diffuse_color = (*rgb, 1.0)
            nt = mat.node_tree
            nt.nodes.clear()
            out = nt.nodes.new('ShaderNodeOutputMaterial')
            out.location = (300, 0)
            bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
            bsdf.location = (0, 0)
            bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
            bsdf.inputs['Roughness'].default_value = 0.24
            bsdf.inputs['Metallic'].default_value = 0.35
            if 'Coat Weight' in bsdf.inputs:
                bsdf.inputs['Coat Weight'].default_value = 1.0
            if 'Coat Roughness' in bsdf.inputs:
                bsdf.inputs['Coat Roughness'].default_value = 0.04
            nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
            cache[key] = mat

        for slot in obj.material_slots:
            if slot.material == car_paint_orig:
                slot.link = 'OBJECT'
                slot.material = mat
                assigned += 1

    return len(cache)


def prepare_scene(include_cars=True):
    """Switch to KMITL 1 Day, prune excluded collections/objects, enable toon plants, and return kept mesh objects."""
    excluded = set(EXCLUDED_COLLECTIONS)
    if not include_cars:
        excluded.add('Cars')

    # Switch to KMITL 1 Day scene and remove all other scenes + worlds (drops 8K EXR sky references)
    scene = bpy.data.scenes.get('KMITL 1 Day') or bpy.context.scene
    if bpy.context.window:
        bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
    scene.world = None
    for w in list(bpy.data.worlds):
        bpy.data.worlds.remove(w)

    # First ensure LayerCollections for included collections are enabled and excluded ones are disabled
    vl = scene.view_layers[0]

    def walk_layer(lc, parent_ex=False):
        ex = parent_ex or (lc.name in excluded)
        lc.exclude = ex
        lc.hide_viewport = ex
        lc.collection.hide_viewport = ex
        lc.collection.hide_render = ex
        for child in lc.children:
            walk_layer(child, ex)

    walk_layer(vl.layer_collection)

    # Unlink excluded sub-collections from the hierarchy so export_hierarchy_full_collections stays super clean
    def prune_collections(col):
        for child in list(col.children):
            if child.name in excluded:
                col.children.unlink(child)
            else:
                prune_collections(child)

    prune_collections(scene.collection)

    # Collect kept mesh objects and unlink non-mesh / 0-poly GN scatter objects from kept collections
    kept_objects = []
    seen = set()

    def clean_collection_objects(col):
        col.hide_viewport = False
        col.hide_render = False
        for obj in list(col.objects):
            is_valid_mesh = (obj.type == 'MESH' and obj.data is not None and len(obj.data.polygons) > 0)
            if not is_valid_mesh:
                col.objects.unlink(obj)
                continue
            obj.hide_viewport = False
            obj.hide_render = False
            obj.hide_set(False)
            if obj not in seen:
                seen.add(obj)
                kept_objects.append(obj)
        for child in col.children:
            clean_collection_objects(child)

    clean_collection_objects(scene.collection)

    # Re-ensure all remaining LayerCollections are un-excluded
    def enable_all_layers(lc):
        lc.exclude = False
        lc.hide_viewport = False
        for child in lc.children:
            enable_all_layers(child)

    enable_all_layers(vl.layer_collection)

    # Select only kept mesh objects
    bpy.ops.object.select_all(action='DESELECT')
    for obj in kept_objects:
        obj.select_set(True)
    if kept_objects:
        vl.objects.active = kept_objects[0]

    return scene, kept_objects


def downscale_used_images(used_materials, max_diff=1024, max_nor=512):
    """Remove unused images (including 8K EXRs) and downscale kept diffuse/normal images in memory."""
    used_images = set()
    for mat in used_materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        for nd in mat.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image is not None:
                used_images.add(nd.image)

    # Drop unused images (especially 4x 8K EXR skies and heavy realistic bark maps)
    removed = 0
    for im in list(bpy.data.images):
        if im not in used_images:
            bpy.data.images.remove(im, do_unlink=True)
            removed += 1

    resized = []
    for im in sorted(used_images, key=lambda x: x.name):
        w, h = im.size[0], im.size[1]
        if w == 0 or h == 0:
            continue
        is_normal = ('_nor' in im.name) or (im.colorspace_settings.name == 'Non-Color')
        limit = max_nor if is_normal else max_diff
        if max(w, h) > limit:
            scale = limit / float(max(w, h))
            nw = max(1, int(round(w * scale)))
            nh = max(1, int(round(h * scale)))
            im.scale(nw, nh)
            # Re-pack in memory so glTF exporter reads the resized pixel buffer (never writes to disk)
            im.pack()
            resized.append((im.name, f'{w}x{h}->{nw}x{nh}'))

    return len(used_images), removed, resized


def export_cameras_yup(cameras_in, cameras_out):
    """Convert models/cameras.json (Blender Z-up) to glTF/Three.js Y-up (x, z, -y)."""
    if not os.path.exists(cameras_in):
        raise FileNotFoundError(f'Input cameras.json not found: {cameras_in}')

    with open(cameras_in, 'r', encoding='utf-8') as f:
        src = json.load(f)

    kmitl = src.get('kmitl_exterior', {})
    views_in = kmitl.get('views', {})

    def to_yup(v):
        x, y, z = float(v[0]), float(v[1]), float(v[2])
        return [round(x, 3), round(z, 3), round(-y, 3)]

    views_out = {}
    for key, cam in views_in.items():
        views_out[key] = {
            'loc': to_yup(cam['loc']),
            'target': to_yup(cam['target']),
            'fov': cam['fov'],
        }

    payload = {
        'title': kmitl.get('title', 'KMITL School of IT (glTF Y-up cameras)'),
        'source': 'models/cameras.json (converted by src/kmitl_exterior/export_web.py)',
        'coordinateSystem': 'glTF Y-up (x, z, -y from Blender Z-up)',
        'views': views_out,
    }

    os.makedirs(os.path.dirname(cameras_out), exist_ok=True)
    with open(cameras_out, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write('\n')

    return len(views_out)


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    p = argparse.ArgumentParser(description='Export lightweight web GLB + Y-up cameras from kmitl_exterior.blend')
    p.add_argument('--out', default=os.path.join(ROOT, 'web', 'public', 'models', 'kmitl_web.glb'))
    p.add_argument('--cameras-out', default=os.path.join(ROOT, 'web', 'src', 'data', 'cameras_yup.json'))
    p.add_argument('--cameras-in', default=os.path.join(ROOT, 'models', 'cameras.json'))
    p.add_argument('--max-diff', type=int, default=1024)
    p.add_argument('--max-nor', type=int, default=512)
    p.add_argument('--draco-level', type=int, default=6)
    p.add_argument('--image-quality', type=int, default=80)
    p.add_argument('--no-cars', action='store_true')
    return p.parse_args(argv)


def main():
    t0 = time.time()
    args = parse_args()

    out_glb = os.path.abspath(args.out)
    out_cams = os.path.abspath(args.cameras_out)
    in_cams = os.path.abspath(args.cameras_in)

    print(f'[export_web] Preparing scene (include_cars={not args.no_cars})...')
    _, kept_objects = prepare_scene(include_cars=not args.no_cars)
    total_polys = sum(len(o.data.polygons) for o in kept_objects)
    unique_meshes = len({o.data for o in kept_objects})
    print(f'[export_web] Kept {len(kept_objects)} mesh objects ({unique_meshes} unique meshes, {total_polys:,} polygons)')

    car_variants = split_car_paint_materials(kept_objects)
    if car_variants:
        print(f'[export_web] Split KMITL car_paint into {car_variants} distinct car paint colors (preserving mesh instancing)')

    # Gather all materials referenced by kept objects (both DATA and OBJECT material slots)
    used_materials = set()
    for obj in kept_objects:
        for slot in obj.material_slots:
            if slot.material is not None:
                used_materials.add(slot.material)

    converted = 0
    for mat in sorted(used_materials, key=lambda m: m.name):
        if mat.name.startswith('KMITL car_paint_'):
            continue
        convert_material(mat)
        converted += 1
    print(f'[export_web] Converted {converted} materials to glTF-compliant Principled BSDF (total exported mats: {len(used_materials)})')

    kept_imgs, removed_imgs, resized_imgs = downscale_used_images(
        used_materials, max_diff=args.max_diff, max_nor=args.max_nor
    )
    print(f'[export_web] Images: kept {kept_imgs}, dropped {removed_imgs} unused/EXR, resized {len(resized_imgs)}: {resized_imgs}')

    # Export GLB with Draco + WebP compression
    os.makedirs(os.path.dirname(out_glb), exist_ok=True)
    export_kwargs = dict(
        filepath=out_glb,
        export_format='GLB',
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_hierarchy_full_collections=True,
        export_materials='EXPORT',
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
        export_attributes=False,
        export_all_vertex_colors=False,
        export_unused_images=False,
        export_unused_textures=False,
        export_lights=False,
        export_cameras=False,
        export_animations=False,
        export_image_format='WEBP',
        export_image_quality=args.image_quality,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=args.draco_level,
        export_draco_position_quantization=14,
        export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=12,
    )

    try:
        bpy.ops.export_scene.gltf(**export_kwargs)
    except Exception as exc:
        print(f'[export_web] WEBP export failed ({exc}); falling back to JPEG')
        export_kwargs['export_image_format'] = 'JPEG'
        bpy.ops.export_scene.gltf(**export_kwargs)

    size_mb = os.path.getsize(out_glb) / (1024 * 1024)
    cam_count = export_cameras_yup(in_cams, out_cams)
    elapsed = time.time() - t0
    print(f'[export_web] Done in {elapsed:.1f}s -> {os.path.relpath(out_glb, ROOT)} ({size_mb:.2f} MB), {cam_count} Y-up cameras -> {os.path.relpath(out_cams, ROOT)}')


if __name__ == '__main__':
    main()
