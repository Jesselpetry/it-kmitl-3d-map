"""
engine/blender/it_kmitl_logo.py — Reusable IT-KMITL Logo Asset Builder & Loader (Blender 4.5 LTS).

Turns the official IT-KMITL SVG logo into clean, bevel-safe 3D meshes, lightweight PNG decals,
and Asset-Browser-ready .blend / .glb assets for use across `kmitl_exterior` and any new 3D/2.5D models.

Coordinate Convention (Standard Blender Front Signage):
- Local Width  (X): centered at 0, span = [-width/2, +width/2], aspect = 1.265 (W / H)
- Local Height (Z): upright along +Z (pivot='center' -> [-H/2, +H/2], pivot='bottom' -> [0, +H])
- Local Depth  (Y): back mounting plane flush at Y = 0.0, 3D relief protrudes forward toward -Y
  (so Blender Front View Numpad 1 looks straight at the readable, un-mirrored front of the logo).

CLI Usage (rebuild all assets + textures + QA preview sheet):
    /Applications/Blender.app/Contents/MacOS/Blender --background --python engine/blender/it_kmitl_logo.py -- --build-all
"""

import argparse
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

# Optional bpy import so pure-SVG/PNG utilities can also be inspected outside Blender if needed
try:
    import bpy
    import bmesh
    from mathutils import Euler, Matrix, Vector
    HAS_BPY = True
except ImportError:
    HAS_BPY = False


# ---------------------------------------------------------------------------
# Paths & Brand Constants
# ---------------------------------------------------------------------------
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ASSET_DIR = os.path.join(REPO_ROOT, 'assets', 'logos', 'it_kmitl')
SOURCE_SVG = os.path.join(ASSET_DIR, 'it_kmitl_logo_source.svg')
CLEAN_SVG = os.path.join(ASSET_DIR, 'it_kmitl_logo_clean.svg')
TIGHT_SVG = os.path.join(ASSET_DIR, 'it_kmitl_logo_clean_tight.svg')
BLEND_ASSET = os.path.join(ASSET_DIR, 'it_kmitl_logo_3d.blend')
GLB_ASSET = os.path.join(ASSET_DIR, 'it_kmitl_logo_3d.glb')
TEXTURE_DIR = os.path.join(ASSET_DIR, 'textures')
PREVIEW_DIR = os.path.join(ASSET_DIR, 'preview')

BRAND_BLUE = '#2255A4'    # Official IT-KMITL Blue (i + network nodes + T)
BRAND_ORANGE = '#FD6612'  # Official KMITL Orange (swoosh arc)
BRAND_WHITE = '#F4F6FA'   # Clean architectural white (monochrome variant)
BRAND_DARK = '#162642'    # Deep IT-KMITL navy (dark monochrome variant)

# Exact cleaned logo bounding box in original 512x512 SVG coordinates
SVG_BBOX = (1.5, 54.5, 507.5, 454.5)  # (min_x, min_y, max_x, max_y)
LOGO_ASPECT = (SVG_BBOX[2] - SVG_BBOX[0]) / (SVG_BBOX[3] - SVG_BBOX[1])  # 506 / 400 = 1.265

ASSET_VARIANTS = (
    'IT_KMITL_Logo_3D',
    'IT_KMITL_Logo_Flat',
    'IT_KMITL_Logo_Backlit',
    'IT_KMITL_Logo_White',
    'IT_KMITL_Logo_Toon',
)


# ---------------------------------------------------------------------------
# Color & Geometry Helpers
# ---------------------------------------------------------------------------
def hex_to_linear_rgba(hex_str, alpha=1.0):
    """Convert '#RRGGBB' sRGB hex string to Blender linear RGBA tuple."""
    s = hex_str.lstrip('#')
    if len(s) == 3:
        s = ''.join(c * 2 for c in s)
    r, g, b = (int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

    def srgb_to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), alpha)


def _parse_svg_polygon(d_attr):
    pts = [(float(x), float(y)) for x, y in re.findall(r'([0-9.]+),([0-9.]+)', d_attr)]
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    # Remove consecutive duplicates
    dedup = []
    for p in pts:
        if not dedup or math.hypot(p[0] - dedup[-1][0], p[1] - dedup[-1][1]) > 1e-4:
            dedup.append(p)
    if len(dedup) > 1 and math.hypot(dedup[0][0] - dedup[-1][0], dedup[0][1] - dedup[-1][1]) <= 1e-4:
        dedup.pop()
    return dedup


def _poly_area(pts):
    if len(pts) < 3:
        return 0.0
    return abs(sum(
        pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
        for i in range(len(pts))
    )) / 2.0


def _vertex_angle_deg(a, b, c):
    v1 = (a[0] - b[0], a[1] - b[1])
    v2 = (c[0] - b[0], c[1] - b[1])
    l1 = math.hypot(*v1) or 1e-9
    l2 = math.hypot(*v2) or 1e-9
    cos_a = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))
    return math.degrees(math.acos(cos_a))


def _rdp_open(seg, eps):
    if len(seg) <= 2:
        return seg
    a, b = seg[0], seg[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    denom = math.hypot(dx, dy)
    best_d, best_i = -1.0, 0
    for i in range(1, len(seg) - 1):
        p = seg[i]
        if denom < 1e-9:
            d = math.hypot(p[0] - a[0], p[1] - a[1])
        else:
            d = abs(dy * p[0] - dx * p[1] + b[0] * a[1] - b[1] * a[0]) / denom
        if d > best_d:
            best_d, best_i = d, i
    if best_d > eps:
        return _rdp_open(seg[:best_i + 1], eps)[:-1] + _rdp_open(seg[best_i:], eps)
    return [seg[0], seg[-1]]


def _simplify_closed_polygon(pts, eps=0.75, sharp_deg=125.0):
    """Corner-preserving Ramer-Douglas-Peucker simplification for closed SVG polygons."""
    n = len(pts)
    if n <= 4:
        return pts
    anchors = [i for i in range(n) if _vertex_angle_deg(pts[i - 1], pts[i], pts[(i + 1) % n]) < sharp_deg]
    if len(anchors) < 2:
        # Split at two opposite extreme vertices so closed loop simplifies symmetrically
        i_min = min(range(n), key=lambda i: (pts[i][0], pts[i][1]))
        i_max = max(range(n), key=lambda i: (pts[i][0], pts[i][1]))
        anchors = sorted({i_min, i_max})
    out = []
    for k in range(len(anchors)):
        i0 = anchors[k]
        i1 = anchors[(k + 1) % len(anchors)]
        seg = pts[i0:i1 + 1] if i1 > i0 else (pts[i0:] + pts[:i1 + 1])
        out.extend(_rdp_open(seg, eps)[:-1])
    return out


def _resample_open(seg, step=4.0):
    """Resample an open polyline by uniform arc length while preserving exact endpoints."""
    dists = [0.0]
    for a, b in zip(seg, seg[1:]):
        dists.append(dists[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = dists[-1]
    if total < 1e-6:
        return [seg[0], seg[-1]]
    n = max(2, int(round(total / step)))
    out = []
    j = 0
    for k in range(n + 1):
        target = total * k / n
        while j < len(dists) - 2 and dists[j + 1] < target:
            j += 1
        d0, d1 = dists[j], dists[j + 1]
        t = 0.0 if d1 == d0 else (target - d0) / (d1 - d0)
        p0, p1 = seg[j], seg[j + 1]
        out.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))
    return out


def _taubin_smooth_open(seg, iters=18, lam=0.45, mu=-0.47):
    """Curvature-preserving Taubin smoothing on an open polyline with pinned endpoints."""
    pts = list(seg)
    if len(pts) <= 2:
        return pts
    for _ in range(iters):
        for w in (lam, mu):
            nxt = [pts[0]]
            for i in range(1, len(pts) - 1):
                mx = 0.5 * (pts[i - 1][0] + pts[i + 1][0])
                my = 0.5 * (pts[i - 1][1] + pts[i + 1][1])
                nxt.append((pts[i][0] + w * (mx - pts[i][0]), pts[i][1] + w * (my - pts[i][1])))
            nxt.append(pts[-1])
            pts = nxt
    return pts


def _dedup_ring(pts, tol=0.25):
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > tol:
            out.append(p)
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out


def _clean_it_kmitl_contour(pts, role, shape_index, curve_step=1.0):
    """
    Denoise the bitmap-traced IT-KMITL contours into mathematically smooth, silhouette-exact
    polygons (zero 1px stair-steps, exact rounded caps, razor-sharp 90-deg T corners & swoosh tips).
    """
    n = len(pts)
    if n < 3:
        return pts

    # 1) Orange swoosh: two smooth arcs meeting at two sharp tips
    if role == 'orange':
        angles = [(_vertex_angle_deg(pts[i - 1], pts[i], pts[(i + 1) % n]), i) for i in range(n)]
        angles.sort()
        i0, i1 = sorted([angles[0][1], angles[1][1]])
        seg1 = pts[i0:i1 + 1]
        seg2 = pts[i1:] + pts[:i0 + 1]
        step = max(3.5, 8.0 / curve_step)
        s1 = _resample_open(_taubin_smooth_open(_resample_open(seg1, 2.5), iters=36), step=step)
        s2 = _resample_open(_taubin_smooth_open(_resample_open(seg2, 2.5), iters=36), step=step)
        return _dedup_ring(s1[:-1] + s2[:-1])

    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = x1 - x0, y1 - y0

    # 2) 'i' vertical capsule stem (tall, narrow, 0 sharp inner corners)
    if shape_index == 1 and h > w * 2.5:
        cx = 0.5 * (x0 + x1)
        r = 0.5 * (x1 - x0)
        seg_n = max(12, int(round(20 * curve_step)))
        out = []
        for k in range(seg_n + 1):
            a = math.pi * k / seg_n
            out.append((cx - r * math.cos(a), (y0 + r) - r * math.sin(a)))
        for k in range(seg_n + 1):
            a = math.pi * k / seg_n
            out.append((cx + r * math.cos(a), (y1 - r) + r * math.sin(a)))
        return _dedup_ring(out)

    # 3) 'T' letter (rounded horizontal bar + rounded vertical stem + two crisp 90-deg inner corners)
    if shape_index == 2 and w > 200 and h > 200:
        corners = [pts[i] for i in range(n) if _vertex_angle_deg(pts[i - 1], pts[i], pts[(i + 1) % n]) < 110.0]
        if len(corners) >= 2:
            corners.sort(key=lambda p: p[0])
            sx0, by = corners[0]
            sx1, _ = corners[-1]
            r_bar = 0.5 * (by - y0)
            cy_bar = y0 + r_bar
            r_stem = 0.5 * (sx1 - sx0)
            cx_stem = 0.5 * (sx0 + sx1)
            seg_n = max(12, int(round(18 * curve_step)))
            out = []
            for k in range(seg_n + 1):
                a = math.pi / 2.0 + math.pi * k / seg_n
                out.append(((x0 + r_bar) + r_bar * math.cos(a), cy_bar + r_bar * math.sin(a)))
            for k in range(seg_n + 1):
                a = -math.pi / 2.0 + math.pi * k / seg_n
                out.append(((x1 - r_bar) + r_bar * math.cos(a), cy_bar + r_bar * math.sin(a)))
            out.append((sx1, by))
            for k in range(seg_n + 1):
                a = math.pi * k / seg_n
                out.append((cx_stem + r_stem * math.cos(a), (y1 - r_stem) + r_stem * math.sin(a)))
            out.append((sx0, by))
            return _dedup_ring(out)

    # 4) Network 'i' dot emblem: preserve sharp arm junctions, Taubin-smooth circular arcs
    edge_lens = [math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]) for i in range(n)]
    anchors = set()
    for i in range(n):
        if edge_lens[i] > 14.0:
            anchors.add(i)
            anchors.add((i + 1) % n)
        elif _vertex_angle_deg(pts[i - 1], pts[i], pts[(i + 1) % n]) < 120.0:
            anchors.add(i)
    anchors = sorted(anchors)
    if len(anchors) < 2:
        return _dedup_ring(_simplify_closed_polygon(pts, eps=0.75))

    step = max(2.5, 4.5 / curve_step)
    out = []
    for k in range(len(anchors)):
        i0 = anchors[k]
        i1 = anchors[(k + 1) % len(anchors)]
        seg = pts[i0:i1 + 1] if i1 > i0 else (pts[i0:] + pts[:i1 + 1])
        if len(seg) <= 2:
            out.append(seg[0])
        else:
            s = _resample_open(_taubin_smooth_open(_resample_open(seg, 2.0), iters=20), step=step)
            out.extend(s[:-1])
    return _dedup_ring(out)


def load_logo_shapes(svg_path=None, smooth_contours=True, curve_step=1.0, min_area=10.0):
    """
    Parse IT-KMITL SVG and return cleaned shapes grouped by role ('blue' | 'orange'):
        [{'role': 'blue'|'orange', 'fill': '#RRGGBB', 'points': [(x, y), ...]}, ...]
    Drops tiny bitmap-tracer debris paths (area < min_area).
    """
    # Always prefer raw source SVG when smoothing from scratch, or pre-cleaned SVG when already smoothed
    path = svg_path or (CLEAN_SVG if os.path.exists(CLEAN_SVG) else SOURCE_SVG)
    is_precleaned = (os.path.abspath(path) in (os.path.abspath(CLEAN_SVG), os.path.abspath(TIGHT_SVG)))

    tree = ET.parse(path)
    root = tree.getroot()
    ns = {'svg': 'http://www.w3.org/2000/svg'}

    shapes = []
    groups = root.findall('svg:g', ns)
    if not groups:
        groups = [root]

    shape_idx = 0
    for g in groups:
        fill = (g.attrib.get('fill') or BRAND_BLUE).upper()
        role = 'orange' if fill in ('#FD6612', '#E2571E', '#FF6600') else 'blue'
        for p in g.findall('svg:path', ns):
            p_fill = (p.attrib.get('fill') or fill).upper()
            p_role = 'orange' if p_fill in ('#FD6612', '#E2571E', '#FF6600') else role
            pts = _parse_svg_polygon(p.attrib.get('d', ''))
            if _poly_area(pts) < min_area:
                continue
            if smooth_contours and not is_precleaned:
                pts = _clean_it_kmitl_contour(pts, p_role, shape_idx, curve_step=curve_step)
            shapes.append({'role': p_role, 'fill': p_fill, 'points': pts})
            shape_idx += 1
    return shapes


def write_clean_svgs(source_svg=SOURCE_SVG, clean_svg=CLEAN_SVG, tight_svg=TIGHT_SVG):
    """Generate artifact-free, curve-smoothed 512x512 and tight-cropped SVGs from the raw source SVG."""
    shapes = load_logo_shapes(source_svg, smooth_contours=True, curve_step=1.15, min_area=10.0)
    os.makedirs(os.path.dirname(clean_svg), exist_ok=True)

    def _fmt_path(pts, ox=0.0, oy=0.0):
        coords = [f'{p[0] - ox:.2f},{p[1] - oy:.2f}' for p in pts]
        return 'M ' + ' L '.join(coords) + ' Z'

    def _build_svg_xml(viewbox, ox=0.0, oy=0.0):
        blue_paths = [s for s in shapes if s['role'] == 'blue']
        orange_paths = [s for s in shapes if s['role'] == 'orange']
        lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" fill="none">',
            f'  <g id="it-kmitl-blue" fill="{BRAND_BLUE}">',
        ]
        for s in blue_paths:
            lines.append(f'    <path d="{_fmt_path(s["points"], ox, oy)}" fill-rule="evenodd" />')
        lines.append('  </g>')
        lines.append(f'  <g id="it-kmitl-orange" fill="{BRAND_ORANGE}">')
        for s in orange_paths:
            lines.append(f'    <path d="{_fmt_path(s["points"], ox, oy)}" fill-rule="evenodd" />')
        lines.append('  </g>')
        lines.append('</svg>')
        return '\n'.join(lines) + '\n'

    with open(clean_svg, 'w', encoding='utf-8') as f:
        f.write(_build_svg_xml('0 0 512 512', 0.0, 0.0))

    all_pts = [p for s in shapes for p in s['points']]
    min_x = min(p[0] for p in all_pts)
    min_y = min(p[1] for p in all_pts)
    max_x = max(p[0] for p in all_pts)
    max_y = max(p[1] for p in all_pts)
    w, h = max_x - min_x, max_y - min_y
    with open(tight_svg, 'w', encoding='utf-8') as f:
        f.write(_build_svg_xml(f'0 0 {w:.2f} {h:.2f}', min_x, min_y))

    return shapes


# ---------------------------------------------------------------------------
# Blender Material Builders (EEVEE Next + Cycles Compatible)
# ---------------------------------------------------------------------------
def _ensure_collection(collection):
    if collection is None:
        return bpy.context.scene.collection
    if isinstance(collection, str):
        # Support hierarchical path like 'Building/Signs'
        parent = bpy.context.scene.collection
        for part in [p for p in collection.split('/') if p]:
            found = next((c for c in parent.children if c.name == part), None)
            if found is None:
                found = bpy.data.collections.get(part) or bpy.data.collections.new(part)
                if found.name not in parent.children:
                    parent.children.link(found)
            parent = found
        return parent
    return collection


def _add_kmitl_lights_driver(nt, strength_socket, max_strength):
    """Drive emission strength from active World['lights_on'] (with fallback to max_strength)."""
    attr = nt.nodes.new('ShaderNodeAttribute')
    attr.attribute_type = 'VIEW_LAYER'
    # Use a Value node driven by bpy.context.scene.world["lights_on"] via Python driver?
    # Even safer without driver security warnings: Principled emission works directly,
    # and we attach a World custom-property Attribute/Driver cleanly if lights_on exists.
    nt.nodes.remove(attr)
    val = nt.nodes.new('ShaderNodeValue')
    val.outputs[0].default_value = float(max_strength)
    nt.links.new(val.outputs[0], strength_socket)
    world = bpy.context.scene.world
    if world is not None and 'lights_on' in world:
        drv = val.outputs[0].driver_add('default_value').driver
        drv.type = 'SCRIPTED'
        var = drv.variables.new()
        var.name = 'lights_on'
        var.type = 'SINGLE_PROP'
        t = var.targets[0]
        t.id_type = 'WORLD'
        t.id = world
        t.data_path = '["lights_on"]'
        drv.expression = f'max(0.0, min(1.0, lights_on)) * {float(max_strength):.3f}'


def make_logo_material(name, hex_color, style='standard', emit_strength=2.5, kmitl_world_driver=False):
    """Build or reuse a clean Blender 4.5 material for IT-KMITL logo parts."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (450, 0)
    rgba = hex_to_linear_rgba(hex_color)

    if style == 'toon':
        # 2-Level Cel Shading matching engine/blender/core.py
        diff = nt.nodes.new('ShaderNodeBsdfDiffuse')
        diff.inputs['Color'].default_value = (1.0, 1.0, 1.0, 1.0)
        diff.location = (-360, 0)

        s2rgb = nt.nodes.new('ShaderNodeShaderToRGB')
        s2rgb.location = (-180, 0)

        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.location = (20, 0)
        ramp.color_ramp.interpolation = 'CONSTANT'
        # Deep shadow tint (55% luminance, slightly cooler/richer)
        shadow = (rgba[0] * 0.48, rgba[1] * 0.48, rgba[2] * 0.56, 1.0)
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = shadow
        ramp.color_ramp.elements[1].position = 0.36
        ramp.color_ramp.elements[1].color = rgba

        emit = nt.nodes.new('ShaderNodeEmission')
        emit.location = (250, 0)
        emit.inputs['Strength'].default_value = 1.0

        nt.links.new(diff.outputs['BSDF'], s2rgb.inputs['Shader'])
        nt.links.new(s2rgb.outputs['Color'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], emit.inputs['Color'])
        nt.links.new(emit.outputs['Emission'], out.inputs['Surface'])
        return mat

    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (120, 0)
    bsdf.inputs['Base Color'].default_value = rgba

    if style == 'metallic':
        bsdf.inputs['Metallic'].default_value = 0.85
        bsdf.inputs['Roughness'].default_value = 0.24
        if 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = 0.35
    elif style == 'flat':
        bsdf.inputs['Metallic'].default_value = 0.0
        bsdf.inputs['Roughness'].default_value = 0.35
    elif style == 'white':
        bsdf.inputs['Metallic'].default_value = 0.05
        bsdf.inputs['Roughness'].default_value = 0.28
        if 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = 0.25
    elif style == 'dark':
        bsdf.inputs['Metallic'].default_value = 0.10
        bsdf.inputs['Roughness'].default_value = 0.30
    elif style == 'backlit':
        bsdf.inputs['Metallic'].default_value = 0.0
        bsdf.inputs['Roughness'].default_value = 0.22
        if 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = 0.40
        if 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = rgba
            if kmitl_world_driver:
                _add_kmitl_lights_driver(nt, bsdf.inputs['Emission Strength'], emit_strength)
            else:
                bsdf.inputs['Emission Strength'].default_value = float(emit_strength)
    else:
        # 'standard': crisp architectural satin acrylic / painted aluminum sign
        bsdf.inputs['Metallic'].default_value = 0.08
        bsdf.inputs['Roughness'].default_value = 0.24
        if 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = 0.35
            bsdf.inputs['Coat Roughness'].default_value = 0.12

    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return mat


# ---------------------------------------------------------------------------
# 3D Vector Geometry Builder
# ---------------------------------------------------------------------------
def _signed_area_2d(pts):
    return sum(
        pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
        for i in range(len(pts))
    ) * 0.5


def _make_watertight_mesh_from_shapes(
    name,
    shapes,
    scale,
    cx,
    cy,
    z_offset,
    depth,
    bevel,
    mat=None,
):
    """
    Build a 100% watertight, 0-non-manifold-edge 3D mesh via clean bmesh extrusion.
    - Back mounting face sits flush at Y = 0.0 (normal +Y).
    - Front face protrudes to Y = -depth (normal -Y, facing Blender Front View Numpad 1).
    - Front & back caps are beauty-triangulated and strictly flat-shaded (glass-smooth reflections,
      zero shading bands across flat letter faces!).
    - Curved side walls & front/back bevel strips are smooth-shaded with sharp corner creases.
    """
    bm = bmesh.new()
    safe_depth = max(0.001, float(depth))
    safe_bevel = 0.0
    if bevel and safe_depth > 0.006:
        safe_bevel = min(float(bevel), safe_depth * 0.28, 0.006 * (400.0 * scale))

    rim_edges = []

    for sh in shapes:
        pts_svg = sh['points']
        if len(pts_svg) < 3:
            continue

        # Map SVG (sx, sy) -> canonical local (x, z)
        pts_xz = [((sx - cx) * scale, -(sy - cy) * scale + z_offset) for sx, sy in pts_svg]
        # Ensure consistent CCW winding in XZ plane so front face (-Y) has outward normal (0, -1, 0)
        if _signed_area_2d(pts_xz) < 0:
            pts_xz = pts_xz[::-1]

        # Build back loop at Y = 0.0 and front loop at Y = -safe_depth
        back_verts = [bm.verts.new((x, 0.0, z)) for x, z in pts_xz]
        front_verts = [bm.verts.new((x, -safe_depth, z)) for x, z in pts_xz]
        n = len(pts_xz)

        # Side quads (CCW viewed from outside -> outward normals!)
        for i in range(n):
            j = (i + 1) % n
            f_side = bm.faces.new((back_verts[i], back_verts[j], front_verts[j], front_verts[i]))
            f_side.smooth = True

        # Front cap (facing -Y) and back cap (facing +Y)
        f_front = bm.faces.new(front_verts)
        f_front.smooth = False
        f_back = bm.faces.new(back_verts[::-1])
        f_back.smooth = False

        # Collect front & back perimeter edges for optional bevel
        if safe_bevel > 0.0:
            for e in f_front.edges:
                rim_edges.append(e)
            for e in f_back.edges:
                rim_edges.append(e)

    bm.normal_update()

    # Optional clean chamfer/bevel with clamp_overlap=True (guaranteed zero self-intersection!)
    if safe_bevel > 0.0 and rim_edges:
        bmesh.ops.bevel(
            bm,
            geom=list(set(rim_edges)),
            offset=safe_bevel,
            offset_type='OFFSET',
            segments=2,
            profile=0.5,
            affect='EDGES',
            clamp_overlap=True,
        )

    # Identify planar front/back cap faces (|normal.y| > 0.98) and beauty-triangulate them
    # so concave shapes ('T', network nodes, swoosh) render identically across EEVEE, Cycles, GLB & Freestyle!
    cap_faces = [f for f in bm.faces if abs(f.normal.y) > 0.98]
    if cap_faces:
        res = bmesh.ops.triangulate(bm, faces=cap_faces, quad_method='BEAUTY', ngon_method='BEAUTY')
        for f in res.get('faces', []):
            f.smooth = False

    # Keep all bevel & side faces smooth, while strictly enforcing flat shading on cap faces
    for f in bm.faces:
        if abs(f.normal.y) > 0.98:
            f.smooth = False
        else:
            f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Normalized front-projection UVs in [0, 1] x [0, 1]
    uv_layer = bm.loops.layers.uv.verify()
    half_w = (SVG_BBOX[2] - SVG_BBOX[0]) * 0.5 * scale
    full_w = max(1e-6, half_w * 2.0)
    full_h = max(1e-6, (SVG_BBOX[3] - SVG_BBOX[1]) * scale)
    z_min = -full_h * 0.5 + z_offset
    for face in bm.faces:
        for loop in face.loops:
            co = loop.vert.co
            u = (co.x + half_w) / full_w
            v = (co.z - z_min) / full_h
            loop[uv_layer].uv = (u, v)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    # Mark edges sharper than 38 deg as sharp (preserves crisp 90-deg T corners & swoosh tips,
    # while keeping rounded caps & circular node walls silky-smooth!)
    if hasattr(mesh, 'set_sharp_from_angle'):
        mesh.set_sharp_from_angle(angle=math.radians(38.0))

    if mat is not None:
        mesh.materials.append(mat)

    mesh.update()
    return mesh


def _merge_meshes_multi_mat(name, mesh_list):
    """Combine multiple single-material meshes into one clean multi-material mesh."""
    bm_all = bmesh.new()
    uv_all = bm_all.loops.layers.uv.verify()
    materials = []

    for src_mesh in mesh_list:
        mat_idx = len(materials)
        materials.append(src_mesh.materials[0] if src_mesh.materials else None)

        bm_src = bmesh.new()
        bm_src.from_mesh(src_mesh)
        uv_src = bm_src.loops.layers.uv.active

        vert_map = {}
        for v in bm_src.verts:
            vert_map[v.index] = bm_all.verts.new(v.co)
        bm_all.verts.ensure_lookup_table()

        for f in bm_src.faces:
            try:
                nf = bm_all.faces.new([vert_map[v.index] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = mat_idx
            nf.smooth = f.smooth
            if uv_src:
                for l_src, l_dst in zip(f.loops, nf.loops):
                    l_dst[uv_all].uv = l_src[uv_src].uv
        bm_src.free()

    out_mesh = bpy.data.meshes.new(name)
    bm_all.to_mesh(out_mesh)
    bm_all.free()

    for m in materials:
        out_mesh.materials.append(m)

    if hasattr(out_mesh, 'set_sharp_from_angle'):
        out_mesh.set_sharp_from_angle(angle=math.radians(38.0))
    out_mesh.update()

    # Free intermediate meshes
    for m in mesh_list:
        bpy.data.meshes.remove(m, do_unlink=True)

    return out_mesh


# ---------------------------------------------------------------------------
# Public Blender API
# ---------------------------------------------------------------------------
def create_logo_3d(
    name='IT_KMITL_Logo',
    height=1.0,
    width=None,
    depth=0.06,
    bevel=0.005,
    style='standard',
    pivot='center',
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    collection=None,
    blue_mat=None,
    orange_mat=None,
    emit_strength=2.5,
    kmitl_world_driver=False,
    curve_resolution=16,
    as_single_mesh=True,
    svg_path=None,
):
    """
    Create a 3D IT-KMITL Logo object in the active Blender scene.

    Args:
        name: Object name.
        height: Target logo height in meters (default 1.0m -> width = 1.265m).
        width: Optional target width in meters (overrides height if provided).
        depth: Extrusion thickness along -Y in meters (use 0.004 for flat sticker).
        bevel: Edge bevel radius in meters (safely clamped automatically).
        style: 'standard' | 'flat' | 'backlit' | 'white' | 'dark' | 'metallic' | 'toon'.
        pivot: 'center' (origin at center-back) | 'bottom' (origin at bottom-center-back).
        location: World XYZ tuple.
        rotation: Euler XYZ radians (default (0, 0, 0) faces -Y).
        collection: Target bpy.types.Collection or collection path string.
        blue_mat / orange_mat: Optional custom bpy.types.Material overrides.
        emit_strength: Emission intensity when style='backlit'.
        kmitl_world_driver: If True and style='backlit', binds glow to World['lights_on'].
        curve_resolution: Bezier curve tessellation (12–24 recommended).
        as_single_mesh: True -> single multi-material object; False -> Empty parent with Blue & Orange children.
        svg_path: Optional override path to SVG file.

    Returns:
        bpy.types.Object (the mesh object if as_single_mesh=True, else parent Empty).
    """
    if width is not None:
        target_h = float(width) / LOGO_ASPECT
    else:
        target_h = float(height)

    if style == 'flat':
        depth = min(float(depth), 0.004)
        bevel = 0.0

    shapes = load_logo_shapes(svg_path, smooth_contours=True, curve_step=max(0.6, curve_resolution / 16.0), min_area=10.0)
    blue_shapes = [s for s in shapes if s['role'] == 'blue']
    orange_shapes = [s for s in shapes if s['role'] == 'orange']

    min_x, min_y, max_x, max_y = SVG_BBOX
    cx = (min_x + max_x) * 0.5
    cy = (min_y + max_y) * 0.5
    svg_h = max_y - min_y  # 400.0 px
    scale = target_h / svg_h
    z_offset = (target_h * 0.5) if pivot == 'bottom' else 0.0

    # Resolve materials
    suffix = '' if style == 'standard' else f'_{style.capitalize()}'
    if style == 'white':
        m_blue = blue_mat or make_logo_material(f'IT_KMITL_White{suffix}', BRAND_WHITE, style='white')
        m_orange = orange_mat or m_blue
    elif style == 'dark':
        m_blue = blue_mat or make_logo_material(f'IT_KMITL_Dark{suffix}', BRAND_DARK, style='dark')
        m_orange = orange_mat or m_blue
    else:
        m_blue = blue_mat or make_logo_material(
            f'IT_KMITL_Blue{suffix}', BRAND_BLUE, style=style,
            emit_strength=emit_strength, kmitl_world_driver=kmitl_world_driver,
        )
        m_orange = orange_mat or make_logo_material(
            f'IT_KMITL_Orange{suffix}', BRAND_ORANGE, style=style,
            emit_strength=emit_strength, kmitl_world_driver=kmitl_world_driver,
        )

    mesh_blue = _make_watertight_mesh_from_shapes(
        f'{name}_Blue', blue_shapes, scale, cx, cy, z_offset, depth, bevel, m_blue
    )
    mesh_orange = _make_watertight_mesh_from_shapes(
        f'{name}_Orange', orange_shapes, scale, cx, cy, z_offset, depth, bevel, m_orange
    )

    col = _ensure_collection(collection)

    if as_single_mesh:
        combined = _merge_meshes_multi_mat(name, [mesh_blue, mesh_orange])
        obj = bpy.data.objects.new(name, combined)
        obj.location = location
        obj.rotation_euler = rotation
        col.objects.link(obj)
        return obj

    parent = bpy.data.objects.new(name, None)
    parent.empty_display_type = 'PLAIN_AXES'
    parent.empty_display_size = target_h * 0.25
    parent.location = location
    parent.rotation_euler = rotation
    col.objects.link(parent)

    obj_b = bpy.data.objects.new(f'{name}_Blue', mesh_blue)
    obj_o = bpy.data.objects.new(f'{name}_Orange', mesh_orange)
    for child in (obj_b, obj_o):
        child.parent = parent
        col.objects.link(child)
    return parent


def place_logo_on_wall(
    name,
    wall_point,
    outward_normal=(0.0, -1.0, 0.0),
    height=1.5,
    wall_offset=0.03,
    **kwargs,
):
    """
    Mount the 3D IT-KMITL logo flush/offset onto any vertical or tilted wall.
    Default wall_offset = 0.03m (3 cm) to strictly prevent Z-fighting in EEVEE Next & Cycles.

    Common outward_normal values:
        (0, -1, 0) -> South facade (facing front / -Y)
        (0, +1, 0) -> North facade (facing back / +Y)
        (-1, 0, 0) -> West facade  (facing left / -X, e.g. IT-KMITL West Tower!)
        (+1, 0, 0) -> East facade  (facing right / +X)
    """
    n = Vector(outward_normal).normalized()
    # Local front is -Y, so rotate -Y to align with outward normal n while keeping +Z upright
    quat = n.to_track_quat('-Y', 'Z')
    loc = Vector(wall_point) + n * float(wall_offset)
    return create_logo_3d(
        name=name,
        height=height,
        location=tuple(loc),
        rotation=tuple(quat.to_euler('XYZ')),
        **kwargs,
    )


def place_logo_on_plane(
    name,
    plane,
    a_center,
    z_center,
    height=2.0,
    offset_d=0.03,
    shift=(9.3, 14.7, 0.0),
    **kwargs,
):
    """
    Drop-in mount helper for `engine/blender/kmitl_exterior/house.py` Plane objects.
    Automatically converts reference-frame coordinates via `shift` (kit.SHIFT).
    """
    px, py, pz = plane.p(a_center, z_center, offset_d)
    loc = (px + shift[0], py + shift[1], pz + shift[2])
    normal = (plane.s, 0.0, 0.0) if plane.axis == 'x' else (0.0, plane.s, 0.0)
    # Offset already baked into plane.p(..., offset_d), so pass wall_offset=0.0
    return place_logo_on_wall(
        name=name,
        wall_point=loc,
        outward_normal=normal,
        height=height,
        wall_offset=0.0,
        **kwargs,
    )


def create_logo_decal(
    name='IT_KMITL_Decal',
    height=0.5,
    width=None,
    variant='color',
    pivot='center',
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    collection=None,
    emit_strength=0.0,
):
    """
    Create a super-lightweight 1-quad (2-tri) transparent PNG decal plane.
    Ideal for glass doors, information boards, laptops, lanyards, and distant signs.
    """
    tex_map = {
        'color': os.path.join(TEXTURE_DIR, 'it_kmitl_logo_color_2048.png'),
        'white': os.path.join(TEXTURE_DIR, 'it_kmitl_logo_white_2048.png'),
        'dark': os.path.join(TEXTURE_DIR, 'it_kmitl_logo_dark_2048.png'),
    }
    img_path = tex_map.get(variant, tex_map['color'])
    if not os.path.exists(img_path):
        raise FileNotFoundError(
            f'Logo texture not found: {img_path}. Run --build-all first.'
        )

    # PNG canvas is 512x512 square where the logo height occupies 400/512 of canvas height
    # Scale quad so the visible logo artwork itself equals `height` (or `width`).
    if width is not None:
        target_h = float(width) / LOGO_ASPECT
    else:
        target_h = float(height)
    quad_size = target_h * (512.0 / 400.0)
    half = quad_size * 0.5
    z_shift = (target_h * 0.5) if pivot == 'bottom' else 0.0

    # Front-facing quad at Y = 0, normal pointing -Y
    verts = [
        (-half, 0.0, -half + z_shift),
        (half, 0.0, -half + z_shift),
        (half, 0.0, half + z_shift),
        (-half, 0.0, half + z_shift),
    ]
    faces = [(0, 1, 2, 3)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    uv_layer = mesh.uv_layers.new(name='UVMap')
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for i, uv in enumerate(uvs):
        uv_layer.data[i].uv = uv

    mat_name = f'IT_KMITL_Decal_{variant.capitalize()}'
    mat = bpy.data.materials.get(mat_name)
    if mat is None:
        mat = bpy.data.materials.new(mat_name)
        mat.use_nodes = True
        if hasattr(mat, 'blend_method'):
            mat.blend_method = 'BLEND'
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        tex = nt.nodes.new('ShaderNodeTexImage')
        img = bpy.data.images.load(img_path, check_existing=True)
        img.pack()
        tex.image = img
        tex.extension = 'CLIP'
        bsdf.inputs['Roughness'].default_value = 0.25
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
        if emit_strength > 0 and 'Emission Color' in bsdf.inputs:
            nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
            bsdf.inputs['Emission Strength'].default_value = float(emit_strength)
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    mesh.materials.append(mat)
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    _ensure_collection(collection).objects.link(obj)
    return obj


def load_logo_asset(
    variant='IT_KMITL_Logo_3D',
    link=False,
    height=None,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    collection=None,
    blend_path=BLEND_ASSET,
):
    """
    Append (editable copy) or Link (shared instance) a pre-built logo variant from
    `shared/assets/logos/it_kmitl/it_kmitl_logo_3d.blend`.
    """
    if not os.path.exists(blend_path):
        raise FileNotFoundError(
            f'Logo .blend library not found: {blend_path}. Run --build-all first.'
        )

    with bpy.data.libraries.load(blend_path, link=link) as (data_from, data_to):
        if variant not in data_from.objects:
            raise ValueError(
                f'Variant "{variant}" not in {blend_path}. Available: {list(data_from.objects)}'
            )
        data_to.objects = [variant]

    obj = data_to.objects[0]
    _ensure_collection(collection).objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    if height is not None:
        s = float(height)  # Base assets are normalized to height = 1.0 m
        obj.scale = (s, s, s)
    return obj


# ---------------------------------------------------------------------------
# Asset Pack Build Pipeline (--build-all)
# ---------------------------------------------------------------------------
def _setup_preview_engine(width=1280, height=720, samples=32, transparent=False):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    if hasattr(scene.eevee, 'taa_render_samples'):
        scene.eevee.taa_render_samples = samples
    if hasattr(scene.eevee, 'use_shadows'):
        scene.eevee.use_shadows = True
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    scene.render.film_transparent = transparent
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        scene.view_settings.look = 'None'
    return scene


def _build_png_textures_via_blender():
    """
    Render ultra-crisp 2048x2048 transparent PNG textures directly from the smooth Bezier vector
    geometry using an orthographic camera in Blender (zero jaggedness, exact brand colors).
    """
    os.makedirs(TEXTURE_DIR, exist_ok=True)
    variants = [
        ('it_kmitl_logo_color_2048.png', BRAND_BLUE, BRAND_ORANGE),
        ('it_kmitl_logo_white_2048.png', '#FFFFFF', '#FFFFFF'),
        ('it_kmitl_logo_dark_2048.png', BRAND_DARK, BRAND_DARK),
    ]

    for filename, c_blue, c_orange in variants:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = _setup_preview_engine(2048, 2048, samples=16, transparent=True)
        scene.view_settings.view_transform = 'Standard'
        scene.view_settings.look = 'None'

        # Exact emission shaders so rendered hex colors match brand hex 1:1
        def _flat_emit(mname, hx):
            m = bpy.data.materials.new(mname)
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            out = nt.nodes.new('ShaderNodeOutputMaterial')
            em = nt.nodes.new('ShaderNodeEmission')
            em.inputs['Color'].default_value = hex_to_linear_rgba(hx)
            em.inputs['Strength'].default_value = 1.0
            nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
            return m

        mb = _flat_emit('TexBlue', c_blue)
        mo = _flat_emit('TexOrange', c_orange)
        create_logo_3d(
            name='TexLogo',
            height=400.0 / 512.0,  # Matches 512x512 canvas padding
            depth=0.002,
            bevel=0.0,
            blue_mat=mb,
            orange_mat=mo,
            curve_resolution=32,
        )

        cam_data = bpy.data.cameras.new('OrthoCam')
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = 1.0
        cam_obj = bpy.data.objects.new('OrthoCam', cam_data)
        cam_obj.location = (0.0, -2.0, 0.0)
        cam_obj.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj

        out_path = os.path.join(TEXTURE_DIR, filename)
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        print(f'[it_kmitl_logo] Rendered texture: {out_path}')

    # Generate alpha mask PNG from white variant's alpha channel using Blender Image API
    white_img = bpy.data.images.load(os.path.join(TEXTURE_DIR, 'it_kmitl_logo_white_2048.png'))
    w, h = white_img.size
    px = list(white_img.pixels)
    # Set R=G=B=A, A=1.0
    for i in range(0, len(px), 4):
        a = px[i + 3]
        px[i] = a
        px[i + 1] = a
        px[i + 2] = a
        px[i + 3] = 1.0
    alpha_img = bpy.data.images.new('AlphaMask', width=w, height=h, alpha=False)
    alpha_img.pixels.foreach_set(px)
    alpha_path = os.path.join(TEXTURE_DIR, 'it_kmitl_logo_alpha_2048.png')
    alpha_img.filepath_raw = alpha_path
    alpha_img.file_format = 'PNG'
    alpha_img.save()
    print(f'[it_kmitl_logo] Saved alpha mask: {alpha_path}')


def _build_asset_blend_and_glb():
    """Create the Asset-Browser-ready .blend library (5 variants) and portable .glb export."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = _setup_preview_engine(1024, 1024, samples=24, transparent=False)

    # Soft studio world so opening the .blend file immediately looks great
    world = bpy.data.worlds.new('StudioWorld')
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value = (0.045, 0.055, 0.075, 1.0)
        bg.inputs['Strength'].default_value = 0.8
    scene.world = world

    # Arrange the 5 canonical 1.0m-tall assets neatly on X=0..7.2m for instant visual inspection
    # while keeping each object's own origin at center-back (ready for Asset Browser drag-and-drop!)
    specs = [
        ('IT_KMITL_Logo_3D',      'standard', 0.06,  0.005, 0.0,  'Official IT-KMITL 3D extruded & beveled logo (height=1.0m, aspect=1.265, back at Y=0, faces -Y).'),
        ('IT_KMITL_Logo_Flat',    'flat',     0.004, 0.0,   1.8,  'Flat thin 3D vector sticker logo (4mm depth) for glass doors, boards, and laptops.'),
        ('IT_KMITL_Logo_Backlit', 'backlit',  0.06,  0.005, 3.6,  'Self-illuminated architectural backlit IT-KMITL sign for dusk/night exterior scenes.'),
        ('IT_KMITL_Logo_White',   'white',    0.05,  0.004, 5.4,  'Monochrome white 3D relief IT-KMITL logo for blue sign walls and dark surfaces.'),
        ('IT_KMITL_Logo_Toon',    'toon',     0.06,  0.004, 7.2,  '2-Level cel-shaded Toon IT-KMITL logo for 3d-story / 2.5d-hybrid animations.'),
    ]

    created = []
    for obj_name, style, depth, bevel, xpos, desc in specs:
        obj = create_logo_3d(
            name=obj_name,
            height=1.0,
            depth=depth,
            bevel=bevel,
            style=style,
            pivot='center',
            location=(xpos, 0.0, 0.0),
            collection='IT_KMITL_Logos',
            emit_strength=2.8,
            curve_resolution=20,
        )
        # Mark as Blender Asset Browser asset with rich metadata
        obj.asset_mark()
        if obj.asset_data is not None:
            obj.asset_data.description = desc
            obj.asset_data.author = 'IT-KMITL Asset Pipeline (Blender Story Engine v2)'
            for tag in ('IT-KMITL', 'KMITL', 'logo', 'signage', style):
                obj.asset_data.tags.new(tag)
        created.append(obj)

    # Add basic lighting & preview camera in a separate collection (not marked as assets)
    studio_col = _ensure_collection('Studio_Preview')
    key = bpy.data.lights.new('KeyLight', type='AREA')
    key.energy = 350.0
    key.size = 4.0
    key_obj = bpy.data.objects.new('KeyLight', key)
    key_obj.location = (3.6, -4.5, 3.5)
    key_obj.rotation_euler = (math.radians(55), 0.0, 0.0)
    studio_col.objects.link(key_obj)

    cam = bpy.data.cameras.new('OverviewCam')
    cam.lens = 50.0
    cam_obj = bpy.data.objects.new('OverviewCam', cam)
    cam_obj.location = (3.6, -9.5, 0.6)
    cam_obj.rotation_euler = (math.radians(87), 0.0, 0.0)
    studio_col.objects.link(cam_obj)
    scene.camera = cam_obj

    # Generate asset thumbnails if supported in headless mode
    for obj in created:
        try:
            obj.asset_generate_preview()
        except Exception:
            pass

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_ASSET, compress=True)
    print(f'[it_kmitl_logo] Saved Asset Library: {BLEND_ASSET}')

    # Export clean standalone GLB of primary IT_KMITL_Logo_3D centered at origin
    bpy.ops.object.select_all(action='DESELECT')
    primary = bpy.data.objects['IT_KMITL_Logo_3D']
    primary.location = (0.0, 0.0, 0.0)
    primary.select_set(True)
    bpy.context.view_layer.objects.active = primary
    bpy.ops.export_scene.gltf(
        filepath=GLB_ASSET,
        export_format='GLB',
        use_selection=True,
        export_materials='EXPORT',
        export_normals=True,
        export_texcoords=True,
    )
    print(f'[it_kmitl_logo] Exported GLB: {GLB_ASSET}')


def _render_qa_preview_sheet():
    """
    Render a 6-panel visual QA sheet in `shared/assets/logos/it_kmitl/preview/`:
      1. Front Orthographic (Standard 3D) — verifies silhouette & brand colors
      2. 3/4 Hero Perspective (Standard 3D) — verifies depth, shadows & specular bevels
      3. Close-up Swoosh & Network Node Bevel — verifies zero tip spikes or artifacts
      4. Backlit Night Glow — verifies architectural night signage look
      5. Monochrome White on Blue Wall — verifies signage wall mounting & Z-offset
      6. 2-Level Toon + Freestyle Ink — verifies animation pipeline compatibility
    """
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    panels = []

    def _add_light(name, kind, loc, rot, energy, size=2.0, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, type=kind)
        ld.energy = energy
        ld.color = color
        if kind == 'AREA':
            ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = rot
        bpy.context.scene.collection.objects.link(lo)
        return lo

    def _add_cam(loc, target, lens=50.0, ortho_scale=None):
        cd = bpy.data.cameras.new('Cam')
        if ortho_scale is not None:
            cd.type = 'ORTHO'
            cd.ortho_scale = ortho_scale
        else:
            cd.lens = lens
        co = bpy.data.objects.new('Cam', cd)
        co.location = loc
        direction = Vector(target) - Vector(loc)
        co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.collection.objects.link(co)
        bpy.context.scene.camera = co
        return co

    def _add_backdrop(hex_col, y_pos=0.05, size=10.0, roughness=0.75):
        bpy.ops.mesh.primitive_plane_add(size=size, location=(0.0, y_pos, 0.0), rotation=(math.pi / 2.0, 0.0, 0.0))
        plane = bpy.context.active_object
        mat = make_logo_material(f'Backdrop_{hex_col}', hex_col, style='flat')
        bsdf = mat.node_tree.nodes.get('Principled BSDF')
        if bsdf:
            bsdf.inputs['Roughness'].default_value = roughness
        plane.data.materials.append(mat)
        return plane

    def _setup_world(hex_col, strength=0.6):
        w = bpy.data.worlds.new('W')
        w.use_nodes = True
        bg = w.node_tree.nodes.get('Background')
        bg.inputs['Color'].default_value = hex_to_linear_rgba(hex_col)
        bg.inputs['Strength'].default_value = strength
        bpy.context.scene.world = w

    panel_specs = [
        ('01_front_standard.png',   '1. Front Standard 3D (#2255A4 / #FD6612)'),
        ('02_hero_34_bevel.png',    '2. 3/4 Perspective & Depth Bevel'),
        ('03_closeup_detail.png',   '3. Close-Up: Nodes & Swoosh Tips'),
        ('04_backlit_night.png',    '4. Backlit Architectural Night Sign'),
        ('05_white_on_blue.png',    '5. Monochrome White on Sign Wall'),
        ('06_toon_freestyle.png',   '6. 2-Level Toon + Freestyle Ink'),
    ]

    W, H = 800, 560

    # --- Panel 1: Front Standard 3D ---
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = _setup_preview_engine(W, H, samples=24)
    _setup_world('#EAEFF5', 0.9)
    _add_backdrop('#F2F4F8', y_pos=0.015, roughness=0.85)
    create_logo_3d(name='Logo1', height=1.0, depth=0.06, bevel=0.005, style='standard')
    _add_light('Key', 'AREA', (-1.5, -2.8, 2.0), (math.radians(55), 0, math.radians(-28)), 220, 2.5)
    _add_light('Fill', 'AREA', (2.0, -2.2, 0.5), (math.radians(78), 0, math.radians(40)), 80, 3.0)
    _add_cam((0.0, -3.0, 0.0), (0.0, 0.0, 0.0), ortho_scale=1.65)
    p1 = os.path.join(PREVIEW_DIR, panel_specs[0][0])
    scene.render.filepath = p1
    bpy.ops.render.render(write_still=True)
    panels.append((p1, panel_specs[0][1]))

    # --- Panel 2: 3/4 Perspective & Specular Bevel ---
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = _setup_preview_engine(W, H, samples=32)
    _setup_world('#1E2633', 0.6)
    _add_backdrop('#D8DFE8', y_pos=0.02, roughness=0.55)
    create_logo_3d(name='Logo2', height=1.0, depth=0.075, bevel=0.006, style='standard')
    _add_light('Key', 'AREA', (-1.8, -2.2, 2.2), (math.radians(48), 0, math.radians(-35)), 260, 1.8)
    _add_light('Rim', 'AREA', (1.8, -1.0, 1.6), (math.radians(55), 0, math.radians(55)), 160, 1.5, (1.0, 0.94, 0.86))
    _add_cam((-1.45, -1.95, -0.25), (0.04, -0.02, 0.0), lens=55.0)
    p2 = os.path.join(PREVIEW_DIR, panel_specs[1][0])
    scene.render.filepath = p2
    bpy.ops.render.render(write_still=True)
    panels.append((p2, panel_specs[1][1]))

    # --- Panel 3: Close-up Swoosh Tips & Node Bevel ---
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = _setup_preview_engine(W, H, samples=32)
    _setup_world('#263040', 0.7)
    _add_backdrop('#E4E8EE', y_pos=0.02, roughness=0.6)
    create_logo_3d(name='Logo3', height=1.0, depth=0.07, bevel=0.005, style='standard')
    _add_light('Key', 'AREA', (-1.2, -1.8, 1.6), (math.radians(50), 0, math.radians(-30)), 220, 1.5)
    _add_light('Rim', 'AREA', (1.6, -1.4, 0.8), (math.radians(70), 0, math.radians(45)), 120, 1.5)
    _add_cam((0.55, -1.25, 0.25), (0.22, -0.03, 0.14), lens=72.0)
    p3 = os.path.join(PREVIEW_DIR, panel_specs[2][0])
    scene.render.filepath = p3
    bpy.ops.render.render(write_still=True)
    panels.append((p3, panel_specs[2][1]))

    # --- Panel 4: Backlit Architectural Night Sign ---
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = _setup_preview_engine(W, H, samples=32)
    _setup_world('#070B14', 0.35)
    _add_backdrop('#18202C', y_pos=0.03, roughness=0.45)
    create_logo_3d(name='Logo4', height=1.0, depth=0.06, bevel=0.005, style='backlit', emit_strength=3.2)
    # Compositor subtle glow matching engine/blender/core.py
    scene.use_nodes = True
    ct = scene.node_tree
    ct.nodes.clear()
    rl = ct.nodes.new('CompositorNodeRLayers')
    gl = ct.nodes.new('CompositorNodeGlare')
    gl.glare_type = 'FOG_GLOW'
    gl.quality = 'MEDIUM'
    if 'Threshold' in gl.inputs:
        gl.inputs['Threshold'].default_value = 1.0
    elif hasattr(gl, 'threshold'):
        gl.threshold = 1.0
    if 'Mix' in gl.inputs:
        gl.inputs['Mix'].default_value = -0.25
    elif hasattr(gl, 'mix'):
        gl.mix = -0.25
    if 'Size' in gl.inputs:
        gl.inputs['Size'].default_value = 0.65
    elif hasattr(gl, 'size'):
        gl.size = 7
    cp = ct.nodes.new('CompositorNodeComposite')
    ct.links.new(rl.outputs['Image'], gl.inputs['Image'])
    ct.links.new(gl.outputs['Image'], cp.inputs['Image'])
    _add_light('Moon', 'AREA', (-1.5, -2.5, 2.5), (math.radians(45), 0, math.radians(-25)), 25, 3.0, (0.65, 0.78, 1.0))
    _add_cam((-0.85, -2.15, -0.12), (0.02, -0.02, 0.0), lens=50.0)
    p4 = os.path.join(PREVIEW_DIR, panel_specs[3][0])
    scene.render.filepath = p4
    bpy.ops.render.render(write_still=True)
    panels.append((p4, panel_specs[3][1]))

    # --- Panel 5: Monochrome White Mounted on KMITL Blue Sign Wall ---
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = _setup_preview_engine(W, H, samples=32)
    _setup_world('#2A3950', 0.7)
    _add_backdrop('#1A3B7A', y_pos=0.03, roughness=0.42)
    place_logo_on_wall(
        name='Logo5',
        wall_point=(0.0, 0.03, 0.0),
        outward_normal=(0.0, -1.0, 0.0),
        height=1.0,
        wall_offset=0.03,
        depth=0.05,
        bevel=0.004,
        style='white',
    )
    _add_light('Key', 'AREA', (-1.6, -2.2, 2.0), (math.radians(52), 0, math.radians(-30)), 250, 2.0)
    _add_light('Fill', 'AREA', (1.8, -2.0, -0.4), (math.radians(100), 0, math.radians(35)), 70, 2.5)
    _add_cam((0.95, -2.15, 0.12), (0.0, -0.02, 0.0), lens=50.0)
    p5 = os.path.join(PREVIEW_DIR, panel_specs[4][0])
    scene.render.filepath = p5
    bpy.ops.render.render(write_still=True)
    panels.append((p5, panel_specs[4][1]))

    # --- Panel 6: 2-Level Toon + Freestyle Ink ---
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = _setup_preview_engine(W, H, samples=24)
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = 'RELATIVE'
    scene.render.line_thickness = 1.15
    vl = scene.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(130.0)
    while len(fs.linesets) > 0:
        fs.linesets.remove(fs.linesets[0])
    ls = fs.linesets.new('ComicInk')
    ls.select_silhouette = True
    ls.select_crease = True
    ls.select_border = True
    ls.select_external_contour = True
    ls.linestyle.color = (0.05, 0.05, 0.07)
    ls.linestyle.thickness = 2.4
    _setup_world('#FFF8EE', 1.0)
    _add_backdrop('#F6F1E7', y_pos=0.02, roughness=1.0)
    create_logo_3d(name='Logo6', height=1.0, depth=0.06, bevel=0.004, style='toon')
    _add_light('Sun', 'SUN', (0, 0, 5), (math.radians(48), math.radians(-18), math.radians(-25)), 3.2)
    _add_cam((-1.05, -2.10, -0.10), (0.02, -0.02, 0.0), lens=50.0)
    p6 = os.path.join(PREVIEW_DIR, panel_specs[5][0])
    scene.render.filepath = p6
    bpy.ops.render.render(write_still=True)
    panels.append((p6, panel_specs[5][1]))

    print(f'[it_kmitl_logo] Rendered {len(panels)} QA preview panels to {PREVIEW_DIR}')
    return panels


def build_all(source_svg=SOURCE_SVG):
    """Full deterministic rebuild of SVGs, PNG textures, .blend Asset Library, .glb, and QA renders."""
    print('[it_kmitl_logo] 1/4 Cleaning SVG geometry...')
    write_clean_svgs(source_svg=source_svg, clean_svg=CLEAN_SVG, tight_svg=TIGHT_SVG)

    print('[it_kmitl_logo] 2/4 Rendering 2048x2048 PNG textures...')
    _build_png_textures_via_blender()

    print('[it_kmitl_logo] 3/4 Building Asset-Browser .blend library & .glb...')
    _build_asset_blend_and_glb()

    print('[it_kmitl_logo] 4/4 Rendering 6-panel visual QA previews...')
    _render_qa_preview_sheet()
    print('[it_kmitl_logo] Done!')


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------
def _parse_cli_args():
    argv = sys.argv
    if '--' in argv:
        argv = argv[argv.index('--') + 1:]
    else:
        argv = []
    parser = argparse.ArgumentParser(description='IT-KMITL Logo Asset Builder')
    parser.add_argument('--build-all', action='store_true', help='Build clean SVGs, PNGs, .blend, .glb, and QA previews')
    parser.add_argument('--source-svg', default=SOURCE_SVG, help='Source SVG path')
    return parser.parse_args(argv)


if __name__ == '__main__':
    args = _parse_cli_args()
    if args.build_all:
        build_all(source_svg=args.source_svg)
    else:
        print('Run with: blender --background --python engine/blender/it_kmitl_logo.py -- --build-all')
