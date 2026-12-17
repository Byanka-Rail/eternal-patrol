"""Procedural WWII submarine builder for Blender (bpy).
Coordinates: x along hull (bow = +x), y = beam (starboard = -y, faces the side camera), z = up, waterline z = 0.
"""
import math, json
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from scipy.interpolate import PchipInterpolator


# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    return sc


def world(color=(0.42, 0.48, 0.55), strength=0.55):
    w = bpy.data.worlds.new('W')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength


def sun(direction, strength, color=(1, 0.97, 0.92), angle_deg=3.0, name='Sun'):
    d = Vector(direction).normalized()
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = strength
    ld.color = color
    ld.angle = math.radians(angle_deg)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    # light points along -Z of its rotation; aim -Z at -d (light travels from d toward origin)
    ob.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return ob


# ---------------------------------------------------------------- materials
def _principled(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    return m, nt, p


def mat_paint(name, upper, lower, split_z=0.25, rough=0.55, grime=0.18, streak=0.12):
    """Two-tone hull paint split at the waterline, with mottling and vertical streaks."""
    m, nt, p = _principled(name)
    N = nt.nodes; L = nt.links
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'LINEAR'
    e0, e1 = ramp.color_ramp.elements
    e0.position = 0.495; e0.color = (*lower, 1)
    e1.position = 0.505; e1.color = (*upper, 1)
    mapz = N.new('ShaderNodeMapRange')
    mapz.inputs['From Min'].default_value = split_z - 40
    mapz.inputs['From Max'].default_value = split_z + 40
    L.new(sep.outputs['Z'], mapz.inputs['Value']); L.new(mapz.outputs['Result'], ramp.inputs['Fac'])
    # mottling
    tc = N.new('ShaderNodeTexCoord')
    noi = N.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = 0.35; noi.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], noi.inputs['Vector'])
    # vertical streaks: stretch noise along z
    mapping = N.new('ShaderNodeMapping'); mapping.inputs['Scale'].default_value = (3.0, 3.0, 0.18)
    L.new(tc.outputs['Object'], mapping.inputs['Vector'])
    st = N.new('ShaderNodeTexNoise'); st.inputs['Scale'].default_value = 2.2; st.inputs['Detail'].default_value = 3
    L.new(mapping.outputs['Vector'], st.inputs['Vector'])
    dark = N.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.blend_type = 'MULTIPLY'
    dark.inputs['Factor'].default_value = grime
    L.new(ramp.outputs['Color'], dark.inputs['A']); L.new(noi.outputs['Color'], dark.inputs['B'])
    rust = N.new('ShaderNodeMix'); rust.data_type = 'RGBA'; rust.blend_type = 'MIX'
    sramp = N.new('ShaderNodeValToRGB'); a, b = sramp.color_ramp.elements
    a.position = 0.58; a.color = (0, 0, 0, 1); b.position = 0.75; b.color = (1, 1, 1, 1)
    L.new(st.outputs['Fac'], sramp.inputs['Fac'])
    fac = N.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.inputs[1].default_value = streak
    L.new(sramp.outputs['Color'], fac.inputs[0])
    L.new(fac.outputs['Value'], rust.inputs['Factor'])
    L.new(dark.outputs['Result'], rust.inputs['A'])
    rust.inputs['B'].default_value = (0.20, 0.13, 0.08, 1)
    # plate seams: vertical every ~2.4 m, horizontal every ~1.1 m
    sx = N.new('ShaderNodeTexWave'); sx.wave_type = 'BANDS'; sx.bands_direction = 'X'; sx.wave_profile = 'SAW'
    sx.inputs['Scale'].default_value = 1.0 / 2.4 / 1.0; sx.inputs['Distortion'].default_value = 0.0
    sz = N.new('ShaderNodeTexWave'); sz.wave_type = 'BANDS'; sz.bands_direction = 'Z'; sz.wave_profile = 'SAW'
    sz.inputs['Scale'].default_value = 1.0 / 1.1; sz.inputs['Distortion'].default_value = 0.0
    msc = N.new('ShaderNodeMapping'); msc.inputs['Scale'].default_value = (1 / (2 * math.pi), 1 / (2 * math.pi), 1 / (2 * math.pi))
    L.new(tc.outputs['Object'], msc.inputs['Vector']); L.new(msc.outputs['Vector'], sx.inputs['Vector']); L.new(msc.outputs['Vector'], sz.inputs['Vector'])
    def seam(w):
        r = N.new('ShaderNodeValToRGB'); a, b = r.color_ramp.elements
        a.position = 0.0; a.color = (0, 0, 0, 1); b.position = 0.035; b.color = (1, 1, 1, 1)
        L.new(w.outputs['Fac'], r.inputs['Fac']); return r
    r1, r2 = seam(sx), seam(sz)
    mn = N.new('ShaderNodeMath'); mn.operation = 'MINIMUM'
    L.new(r1.outputs['Color'], mn.inputs[0]); L.new(r2.outputs['Color'], mn.inputs[1])
    sd = N.new('ShaderNodeMix'); sd.data_type = 'RGBA'; sd.blend_type = 'MULTIPLY'
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    L.new(mn.outputs['Value'], inv.inputs[1])
    f2 = N.new('ShaderNodeMath'); f2.operation = 'MULTIPLY'; f2.inputs[1].default_value = 0.35
    L.new(inv.outputs['Value'], f2.inputs[0]); L.new(f2.outputs['Value'], sd.inputs['Factor'])
    L.new(rust.outputs['Result'], sd.inputs['A']); sd.inputs['B'].default_value = (0.25, 0.25, 0.26, 1)
    L.new(sd.outputs['Result'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    h2 = N.new('ShaderNodeMath'); h2.operation = 'ADD'
    sc = N.new('ShaderNodeMath'); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = 0.3
    L.new(noi.outputs['Fac'], sc.inputs[0]); L.new(sc.outputs['Value'], h2.inputs[0]); L.new(mn.outputs['Value'], h2.inputs[1])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.12; bump.inputs['Distance'].default_value = 0.02
    L.new(h2.outputs['Value'], bump.inputs['Height']); L.new(bump.outputs['Normal'], p.inputs['Normal'])
    return m


def mat_flat(name, color, rough=0.6, metal=0.0):
    m, nt, p = _principled(name)
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    return m


def mat_deck(name, color=(0.075, 0.07, 0.062)):
    """Weathered wooden deck: planks along x."""
    m, nt, p = _principled(name)
    N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.25, 7.0, 1.0)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    wave = N.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'Y'
    wave.inputs['Scale'].default_value = 1.0; wave.inputs['Distortion'].default_value = 0.6
    L.new(mp.outputs['Vector'], wave.inputs['Vector'])
    noi = N.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = 3.0
    L.new(tc.outputs['Object'], noi.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); a, b = ramp.color_ramp.elements
    a.position = 0.0; a.color = (color[0] * 0.55, color[1] * 0.55, color[2] * 0.55, 1)
    b.position = 0.35; b.color = (*color, 1)
    L.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 0.35
    L.new(ramp.outputs['Color'], mix.inputs['A']); L.new(noi.outputs['Color'], mix.inputs['B'])
    L.new(mix.outputs['Result'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.8
    return m


def mat_holdout(name='Holdout'):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    h = nt.nodes.new('ShaderNodeHoldout'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(h.outputs[0], o.inputs['Surface'])
    return m


# ---------------------------------------------------------------- mesh helpers
def _obj(name, verts, faces, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate(); me.update()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def _interp(stations, key_count, step):
    st = np.array(stations, dtype=float)
    u = st[:, 0]
    uu = np.arange(u[0], u[-1] + 1e-9, step)
    if uu[-1] < u[-1] - 1e-6:
        uu = np.append(uu, u[-1])
    out = [uu]
    for k in range(1, key_count):
        out.append(PchipInterpolator(u, st[:, k])(uu))
    return np.stack(out, 1)


def _ring(a, b, n, m):
    t = np.linspace(0, 2 * np.pi, m, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    e = 2.0 / n
    return a * np.sign(c) * np.abs(c) ** e, b * np.sign(s) * np.abs(s) ** e


def loft_x(name, stations, mat, m=64, step=0.25, smooth=True, cap=True):
    """stations: (x, zc, hh, hw, n) — section centred at (x, 0, zc), half height hh, half width hw, superellipse n."""
    S = _interp(stations, 5, step)
    verts, faces = [], []
    for x, zc, hh, hw, n in S:
        y, z = _ring(max(hw, 1e-3), max(hh, 1e-3), max(n, 1.2), m)
        for i in range(m):
            verts.append((x, y[i], zc + z[i]))
    R = len(S)
    for r in range(R - 1):
        for i in range(m):
            a = r * m + i; b = r * m + (i + 1) % m
            faces.append((a, b, b + m, a + m))
    if cap:
        c0 = len(verts); verts.append((S[0, 0], 0, S[0, 1]))
        c1 = len(verts); verts.append((S[-1, 0], 0, S[-1, 1]))
        for i in range(m):
            faces.append((c0, (i + 1) % m, i))
            faces.append((c1, (R - 1) * m + i, (R - 1) * m + (i + 1) % m))
    return _obj(name, verts, faces, mat, smooth)


def loft_z(name, stations, mat, m=64, smooth=True, cap_top=True, cap_bottom=True, center_y=0.0):
    """stations (ordered list, not interpolated): (z, xc, ha, hb, n) — plan superellipse half-length ha (x), half-width hb (y)."""
    verts, faces = [], []
    for z, xc, ha, hb, n in stations:
        x, y = _ring(max(ha, 1e-3), max(hb, 1e-3), n, m)
        for i in range(m):
            verts.append((xc + x[i], center_y + y[i], z))
    R = len(stations)
    for r in range(R - 1):
        for i in range(m):
            a = r * m + i; b = r * m + (i + 1) % m
            faces.append((a, a + m, b + m, b))
    if cap_bottom:
        c = len(verts); z, xc = stations[0][0], stations[0][1]; verts.append((xc, center_y, z))
        for i in range(m):
            faces.append((c, i, (i + 1) % m))
    if cap_top:
        c = len(verts); z, xc = stations[-1][0], stations[-1][1]; verts.append((xc, center_y, z))
        for i in range(m):
            faces.append((c, (R - 1) * m + (i + 1) % m, (R - 1) * m + i))
    return _obj(name, verts, faces, mat, smooth)


def box(name, center, size, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center, rotation=rot)
    ob = bpy.context.active_object; ob.name = name
    ob.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(scale=True)
    if mat:
        ob.data.materials.append(mat)
    return ob


def cyl(name, p0, p1, r, mat, verts=20, smooth=True, r1=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0; L = d.length
    if r1 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=L, location=(p0 + p1) / 2)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r1, depth=L, location=(p0 + p1) / 2)
    ob = bpy.context.active_object; ob.name = name
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.object.transform_apply(rotation=True)
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    if mat:
        ob.data.materials.append(mat)
    return ob


def disc(name, center, r, axis, mat, thick=0.06, verts=24):
    a = Vector(axis).normalized() * thick / 2
    return cyl(name, Vector(center) - a, Vector(center) + a, r, mat, verts, smooth=False)


def plate(name, pts, thick, mat):
    """Flat plate from a polygon in the XY plane at given z: pts = [(x,y,z)...] (convex), extruded along its normal."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=f.normal * thick)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def rake(ob, x0, x1, ztop, k):
    """Shear the bow: vertices with x beyond x0 move aft in proportion to their depth below ztop."""
    me = ob.data
    for v in me.vertices:
        x, z = v.co.x, v.co.z
        if x > x0:
            f = min(1.0, (x - x0) / (x1 - x0))
            f = f * f * (3 - 2 * f)
            v.co.x = x + k * (z - ztop) * f
    me.update()


def deck_faces(ob, deck_mat, nz=0.86):
    """Give upward-facing faces of the object a deck material."""
    me = ob.data
    me.materials.append(deck_mat)
    idx = len(me.materials) - 1
    for p in me.polygons:
        if p.normal.z > nz:
            p.material_index = idx


def holes_row(prefix, x0, x1, step, z, ysurf_fn, w, h, mat, skip=()):
    """Row of free-flooding holes (dark slots) on the starboard (-y) and port side."""
    x = x0; i = 0
    while x <= x1:
        if not any(a <= x <= b for a, b in skip):
            ys = ysurf_fn(x)
            for sgn in (-1, 1):
                box('%s%d%s' % (prefix, i, 'S' if sgn < 0 else 'P'), (x, sgn * (ys + 0.005), z), (w, 0.03, h), mat)
        x += step; i += 1


def railing(prefix, pts, z0, h, mat, r=0.025, post_every=1.4):
    """Railing along a polyline of (x,y) at base height z0."""
    obs = []
    for i in range(len(pts) - 1):
        a = Vector((pts[i][0], pts[i][1], z0 + h)); b = Vector((pts[i + 1][0], pts[i + 1][1], z0 + h))
        obs.append(cyl(prefix + 'top%d' % i, a, b, r, mat, 8))
        L = (b - a).length; n = max(1, int(L / post_every))
        for k in range(n + 1):
            p = a.lerp(b, k / n)
            obs.append(cyl(prefix + 'p%d_%d' % (i, k), (p.x, p.y, z0), (p.x, p.y, p.z), r * 0.8, mat, 6))
    return obs


def join_all(name):
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.get('keep_sep')]
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object; ob.name = name
    return ob


# ---------------------------------------------------------------- cameras & render
def cam_side(xmin, xmax, zmin, zmax, px_per_m):
    cd = bpy.data.cameras.new('CamSide'); cd.type = 'ORTHO'
    w = xmax - xmin; h = zmax - zmin
    cd.ortho_scale = max(w, h)
    cam = bpy.data.objects.new('CamSide', cd); bpy.context.collection.objects.link(cam)
    cam.location = ((xmin + xmax) / 2, -200, (zmin + zmax) / 2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    cd.clip_end = 1000
    sc = bpy.context.scene; sc.camera = cam
    sc.render.resolution_x = int(round(w * px_per_m)); sc.render.resolution_y = int(round(h * px_per_m))
    sc.render.resolution_percentage = 100
    cd.sensor_fit = 'HORIZONTAL'; cd.ortho_scale = w
    return cam


def cam_persp(loc, target, lens, res):
    cd = bpy.data.cameras.new('CamP'); cd.lens = lens; cd.clip_end = 2000
    cam = bpy.data.objects.new('CamP', cd); bpy.context.collection.objects.link(cam)
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc = bpy.context.scene; sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    return cam


def project(cam, p):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    co = world_to_camera_view(sc, cam, Vector(p))
    return [round(co.x * sc.render.resolution_x, 1), round((1 - co.y) * sc.render.resolution_y, 1)]


def fit_lens(cam, pts, frac=0.9):
    """Pick the focal length so every point lands within frac of the frame width/height."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    lo, hi = 10.0, 400.0
    for _ in range(40):
        mid = (lo + hi) / 2; cam.data.lens = mid
        bpy.context.view_layer.update()
        ok = True
        for p in pts:
            co = world_to_camera_view(sc, cam, Vector(p))
            if not ((1 - frac) / 2 <= co.x <= 1 - (1 - frac) / 2 and (1 - frac) / 2 <= co.y <= 1 - (1 - frac) / 2):
                ok = False; break
        if ok: lo = mid
        else: hi = mid
    cam.data.lens = lo
    return lo


def render(path, samples=96):
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
