"""Three submarines, built from published dimensions and plan proportions.
Run: python3 boats.py <BOAT> <side|quarter|both> <outdir> [samples]
"""
import sys, json, math, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from lib import *
from mathutils import Vector


def lin(c):  # sRGB 0..255 -> linear
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(x) for x in c)


def interp1(stations, k):
    st = np.array(stations, float)
    return lambda x: float(PchipInterpolator(st[:, 0], st[:, k])(np.clip(x, st[0, 0], st[-1, 0])))


def ring_pts(xc, yc, a, b, n=2.6, m=28):
    t = np.linspace(0, 2 * np.pi, m)
    c, s = np.cos(t), np.sin(t)
    return [(xc + a * np.sign(ci) * abs(ci) ** (2 / n), yc + b * np.sign(si) * abs(si) ** (2 / n)) for ci, si in zip(c, s)]


# ======================================================================== Type VIIC (1943)
def build_viic():
    M = {}
    M['paint'] = mat_paint('paintVII', lin((142, 147, 150)), lin((56, 60, 64)), split_z=0.3, rough=0.48)
    M['tower'] = mat_paint('towerVII', lin((150, 155, 158)), lin((150, 155, 158)), split_z=-50, grime=0.14, streak=0.16, rough=0.48)
    M['deck'] = mat_deck('deckVII', lin((74, 70, 62)))
    M['hole'] = mat_flat('hole', (0.004, 0.004, 0.005), 0.9)
    M['metal'] = mat_flat('gunmetal', lin((70, 74, 78)), 0.45, 0.3)
    M['dark'] = mat_flat('darkmetal', lin((34, 36, 38)), 0.5, 0.4)
    M['wire'] = mat_flat('wire', lin((40, 42, 44)), 0.5, 0.6)
    M['prop'] = mat_flat('bronze', lin((120, 92, 58)), 0.35, 0.9)

    hull = [  # x, zc, hh, hw, n
        (-33.5, -1.40, 0.30, 0.06, 2.0), (-32.0, -1.35, 0.95, 0.35, 2.0), (-30.0, -1.45, 1.55, 0.72, 2.1),
        (-27.0, -1.60, 2.10, 1.25, 2.2), (-22.0, -1.80, 2.55, 1.85, 2.3), (-16.0, -1.92, 2.78, 2.30, 2.4),
        (-10.0, -1.92, 2.82, 2.45, 2.5), (0.0, -1.92, 2.82, 2.47, 2.5), (8.0, -1.90, 2.85, 2.45, 2.5),
        (14.0, -1.85, 2.85, 2.30, 2.4), (19.0, -1.72, 2.87, 2.02, 2.3), (24.0, -1.42, 2.88, 1.50, 2.2),
        (28.0, -0.88, 2.73, 0.98, 2.1), (31.0, -0.20, 2.40, 0.55, 2.0), (33.1, 0.55, 1.80, 0.12, 2.0),
    ]
    h = loft_x('hull', hull, M['paint'])
    for sgn in (-1, 1):  # saddle tanks
        sd = [(-20.0, -1.1, 0.20, 0.04, 2.0), (-13.0, -1.30, 1.45, 0.42, 2.1), (-5.0, -1.35, 1.70, 0.50, 2.2),
              (5.0, -1.35, 1.70, 0.50, 2.2), (12.0, -1.30, 1.45, 0.42, 2.1), (19.0, -1.1, 0.20, 0.04, 2.0)]
        s = loft_x('saddle%d' % sgn, sd, M['paint'])
        s.location.y = sgn * 2.26
    D = [(-31.6, 0.78), (-28.0, 1.00), (-20.0, 1.15), (0.0, 1.25), (12.0, 1.30), (20.0, 1.50), (26.0, 1.92), (30.0, 2.36), (33.35, 2.72)]
    W = [(-31.6, 0.22), (-28.0, 0.70), (-20.0, 1.10), (-8.0, 1.30), (8.0, 1.30), (20.0, 1.12), (26.0, 0.82), (30.0, 0.48), (33.35, 0.07)]
    Df = interp1(D, 1); Wf = interp1(W, 1)
    xs = np.linspace(-31.6, 33.35, 40)
    casing = [(x, Df(x) - 0.65, 0.65, Wf(x), 7.0) for x in xs]
    c = loft_x('casing', casing, M['paint'], m=72, step=0.2)
    deck_faces(c, M['deck'], 0.9)
    for o in (h, c):
        rake(o, 24.0, 33.6, 2.7, 0.33)
    # free-flooding holes along the casing sides
    holes_row('fh', -27.5, 30.0, 0.46, 0.0, lambda x: Wf(x) * 0.985, 0.17, 0.30, M['hole'], skip=((-9.0, 3.6),))
    for o in [o for o in bpy.data.objects if o.name.startswith('fh')]:
        o.location.z = Df(o.location.x) - 0.42
    # conning tower + Wintergarten
    tw = [(1.0, -1.45, 4.95, 1.30, 2.1), (1.5, -1.45, 4.80, 1.20, 2.1), (2.6, -1.55, 4.45, 1.10, 2.0), (3.6, -1.65, 4.15, 1.04, 2.0),
          (4.40, -1.72, 3.95, 1.02, 1.9), (4.62, -1.60, 4.22, 1.16, 1.9), (4.86, -1.58, 4.26, 1.18, 1.9),
          (4.86, -1.58, 4.12, 1.03, 1.9), (4.05, -1.58, 3.95, 0.96, 1.9)]
    loft_z('tower', tw, M['tower'], m=72)
    wg = [(1.0, -5.75, 2.05, 1.18, 3.0), (3.45, -5.75, 1.95, 1.02, 3.0), (3.52, -5.75, 2.0, 1.06, 3.0)]
    loft_z('wintergarten', wg, M['tower'], m=48)
    pts = ring_pts(-5.75, 0, 1.92, 0.98, 3.0, 24)
    pts = [p for p in pts if p[0] < -4.2]
    railing('wgr', pts, 3.52, 0.95, M['wire'], 0.028, 0.9)
    # 2 cm flak on the Wintergarten
    cyl('flakped', (-6.3, 0, 3.52), (-6.3, 0, 4.25), 0.12, M['dark'])
    box('flakshield', (-6.0, 0, 4.45), (0.12, 1.0, 0.55), M['metal'])
    cyl('flakbar', (-6.1, 0, 4.42), (-4.9, 0, 4.92), 0.035, M['dark'], 10)
    # bridge rim and fittings
    cyl('scopeA', (-0.9, 0, 4.4), (-0.9, 0, 6.1), 0.19, M['tower'])
    cyl('scopeA2', (-0.9, 0, 6.1), (-0.9, 0, 7.15), 0.085, M['dark'])
    cyl('scopeB', (0.35, 0, 4.4), (0.35, 0, 5.7), 0.17, M['tower'])
    cyl('scopeB2', (0.35, 0, 5.7), (0.35, 0, 6.45), 0.075, M['dark'])
    bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.035, location=(1.6, -0.55, 5.35), rotation=(math.radians(90), 0, 0))
    t = bpy.context.active_object; t.data.materials.append(M['dark'])
    cyl('dfpost', (1.6, -0.55, 4.86), (1.6, -0.55, 5.03), 0.04, M['dark'])
    cyl('compass', (2.1, 0, 4.86), (2.1, 0, 5.12), 0.16, M['dark'])
    # jumping wires
    cyl('wireF', (33.25, 0, 2.78), (2.2, 0, 5.75), 0.035, M['wire'], 6)
    cyl('wireMast', (2.2, 0, 4.86), (2.2, 0, 5.78), 0.05, M['dark'], 8)
    cyl('wireA', (-4.6, 0, 4.45), (-31.0, 0, 1.0), 0.035, M['wire'], 6)
    # 8.8 cm SK C/35 deck gun (no shield)
    gx = 7.2
    cyl('gunped', (gx, 0, 1.25), (gx, 0, 1.95), 0.3, M['metal'])
    box('guncradle', (gx + 0.1, 0, 2.15), (1.25, 0.55, 0.42), M['metal'])
    cyl('gunbarrel', (gx + 0.5, 0, 2.2), (gx + 4.75, 0, 2.33), 0.068, M['dark'], 14)
    cyl('gunrecoil', (gx - 0.3, 0, 2.42), (gx + 1.4, 0, 2.45), 0.1, M['metal'], 12)
    for sgn in (-1, 1):
        cyl('gunwheel%d' % sgn, (gx - 0.1, sgn * 0.33, 2.0), (gx - 0.1, sgn * 0.42, 2.0), 0.2, M['dark'], 14)
    # hydroplanes, rudder, screws
    for sgn in (-1, 1):
        plate('bowplane%d' % sgn, [(29.3, sgn * 0.55, -2.35), (27.9, sgn * 0.55, -2.35), (28.2, sgn * 2.15, -2.35), (29.1, sgn * 2.05, -2.35)], 0.07, M['paint'])
        plate('sternplane%d' % sgn, [(-30.2, sgn * 0.4, -1.95), (-31.9, sgn * 0.4, -1.95), (-31.7, sgn * 2.1, -1.95), (-30.6, sgn * 2.0, -1.95)], 0.07, M['paint'])
        cyl('shaft%d' % sgn, (-29.0, sgn * 0.95, -2.25), (-31.6, sgn * 0.95, -2.35), 0.08, M['dark'], 10)
        hub = (-31.75, sgn * 0.95, -2.36)
        cyl('hub%d' % sgn, (-31.6, sgn * 0.95, -2.36), (-31.95, sgn * 0.95, -2.36), 0.14, M['prop'], 12, r1=0.05)
        for k in range(3):
            a = k * 2 * math.pi / 3 + 0.3
            tip = (hub[0], hub[1] + 0.62 * math.cos(a), hub[2] + 0.62 * math.sin(a))
            cyl('blade%d_%d' % (sgn, k), hub, tip, 0.13, M['prop'], 8, r1=0.2)
    plate('rudder', [(-32.25, -0.04, -3.25), (-33.35, -0.04, -3.1), (-33.35, -0.04, -0.75), (-32.3, -0.04, -0.85)], 0.08, M['paint'])
    box('anchor', (30.4, -0.52, 1.55), (0.7, 0.05, 0.45), M['hole'])
    meta = {'len': 67.1, 'x0': -33.6, 'x1': 33.7, 'z0': -5.35, 'z1': 7.5,
            'zones': {'bow': [21, 33.6], 'fwd': [5, 21], 'ctrl': [-4, 5], 'aft': [-16, -4], 'engine': [-25, -10], 'stern': [-33.6, -25]},
            'mast': (-0.9, 0, 7.15), 'bowtip': (33.4, 0, 2.7), 'sterntip': (-31.4, 0, 0.9)}
    return meta


# ======================================================================== Gato class (1943)
def build_gato():
    M = {}
    M['paint'] = mat_paint('paintGato', lin((54, 58, 62)), lin((34, 36, 39)), split_z=0.2, grime=0.2, streak=0.14)
    M['tower'] = mat_paint('towerGato', lin((58, 62, 66)), lin((58, 62, 66)), split_z=-60, grime=0.16)
    M['deck'] = mat_deck('deckGato', lin((66, 62, 56)))
    M['hole'] = mat_flat('hole', (0.004, 0.004, 0.005), 0.9)
    M['metal'] = mat_flat('gunmetal', lin((62, 66, 70)), 0.45, 0.3)
    M['dark'] = mat_flat('darkmetal', lin((30, 32, 34)), 0.5, 0.4)
    M['wire'] = mat_flat('wire', lin((36, 38, 40)), 0.5, 0.6)
    M['prop'] = mat_flat('bronze', lin((120, 92, 58)), 0.35, 0.9)
    L2 = 47.5
    hull = [
        (-L2, -1.6, 0.35, 0.08, 2.0), (-45.5, -1.7, 1.3, 0.6, 2.0), (-42.0, -1.9, 2.3, 1.45, 2.2), (-36.0, -2.1, 3.0, 2.6, 2.4),
        (-28.0, -2.25, 3.25, 3.65, 2.7), (-15.0, -2.3, 3.3, 4.10, 2.9), (10.0, -2.3, 3.3, 4.15, 2.9), (24.0, -2.2, 3.3, 3.75, 2.7),
        (33.0, -1.85, 3.35, 2.85, 2.4), (39.0, -1.30, 3.30, 1.85, 2.2), (43.5, -0.55, 3.05, 1.00, 2.0), (46.6, 0.40, 2.40, 0.32, 2.0),
        (47.6, 1.20, 1.55, 0.08, 2.0)]
    h = loft_x('hull', hull, M['paint'], m=72)
    D = [(-46.6, 0.9), (-40.0, 1.55), (-28.0, 1.75), (0.0, 1.85), (20.0, 1.95), (32.0, 2.25), (40.0, 2.85), (47.6, 3.55)]
    W = [(-46.6, 0.25), (-40.0, 1.0), (-30.0, 1.65), (-10.0, 1.85), (15.0, 1.85), (30.0, 1.6), (40.0, 1.0), (47.6, 0.08)]
    Df = interp1(D, 1); Wf = interp1(W, 1)
    xs = np.linspace(-46.6, 47.6, 44)
    c = loft_x('casing', [(x, Df(x) - 0.75, 0.75, Wf(x), 7.0) for x in xs], M['paint'], m=72, step=0.2)
    deck_faces(c, M['deck'], 0.9)
    for o in (h, c):
        rake(o, 36.0, 47.6, 3.6, 0.42)
    holes_row('fh', -43.0, 44.0, 0.55, 0.0, lambda x: Wf(x) * 0.985, 0.22, 0.36, M['hole'], skip=((-9.0, 6.5),))
    for o in [o for o in bpy.data.objects if o.name.startswith('fh')]:
        o.location.z = Df(o.location.x) - 0.5
    # cut-down fairwater with gun platforms fore and aft
    tw = [(1.6, -1.0, 7.2, 1.55, 3.2), (2.2, -1.0, 7.0, 1.48, 3.2), (4.6, -0.6, 5.2, 1.35, 2.8),
          (5.4, -0.5, 4.7, 1.35, 2.8), (5.4, -0.5, 4.55, 1.22, 2.8), (4.7, -0.5, 4.45, 1.18, 2.8)]
    loft_z('fairwater', tw, M['tower'], m=72)
    for xc in (5.8, -7.6):
        loft_z('plat%d' % int(xc), [(1.6, xc, 1.9, 1.25, 3.0), (3.9, xc, 1.8, 1.15, 3.0), (3.95, xc, 1.85, 1.18, 3.0)], M['tower'], m=40)
        pts = [p for p in ring_pts(xc, 0, 1.8, 1.12, 3.0, 24) if (p[0] > 4.4 if xc > 0 else p[0] < -5.8)]
        railing('pr%d' % int(xc), pts, 3.95, 0.95, M['wire'], 0.03, 0.9)
        cyl('o20ped%d' % int(xc), (xc, 0, 3.95), (xc, 0, 4.6), 0.11, M['dark'])
        box('o20sh%d' % int(xc), (xc + (0.15 if xc > 0 else -0.15), 0, 4.75), (0.1, 0.95, 0.5), M['metal'])
        cyl('o20b%d' % int(xc), (xc, 0, 4.7), (xc + (1.4 if xc > 0 else -1.4), 0, 5.25), 0.035, M['dark'], 10)
    # periscope shears and radar
    for xs_, top in ((0.6, 10.6), (-1.6, 10.2)):
        cyl('shearA%d' % int(xs_ * 10), (xs_ + 0.5, 0, 5.4), (xs_ + 0.15, 0, top), 0.12, M['tower'], 12)
        cyl('shearB%d' % int(xs_ * 10), (xs_ - 0.5, 0, 5.4), (xs_ - 0.15, 0, top), 0.12, M['tower'], 12)
        cyl('scope%d' % int(xs_ * 10), (xs_, 0, 5.4), (xs_, 0, top + 1.0), 0.09, M['dark'], 12)
    for z in (6.6, 8.2, 9.6):
        cyl('brace%.0f' % (z * 10), (-2.25, 0, z), (1.25, 0, z), 0.06, M['tower'], 8)
    cyl('sjmast', (-3.6, 0, 5.4), (-3.6, 0, 8.4), 0.09, M['dark'], 10)
    box('sjdish', (-3.6, 0, 8.55), (0.25, 0.9, 0.35), M['dark'])
    # 3"/50 deck gun aft
    gx = -14.5
    cyl('gunped', (gx, 0, 1.75), (gx, 0, 2.45), 0.32, M['metal'])
    box('guncradle', (gx - 0.2, 0, 2.65), (1.1, 0.5, 0.45), M['metal'])
    cyl('gunbarrel', (gx - 0.6, 0, 2.7), (gx - 4.6, 0, 2.85), 0.07, M['dark'], 14)
    # wires
    cyl('wireF', (47.3, 0, 3.6), (3.0, 0, 10.4), 0.035, M['wire'], 6)
    cyl('wireA', (-2.0, 0, 10.0), (-46.0, 0, 1.1), 0.035, M['wire'], 6)
    for sgn in (-1, 1):
        plate('sternplane%d' % sgn, [(-43.0, sgn * 0.6, -2.2), (-45.2, sgn * 0.6, -2.2), (-45.0, sgn * 2.7, -2.2), (-43.4, sgn * 2.6, -2.2)], 0.08, M['paint'])
        cyl('shaft%d' % sgn, (-40.5, sgn * 1.6, -3.0), (-44.4, sgn * 1.6, -2.9), 0.1, M['dark'], 10)
        hub = (-44.6, sgn * 1.6, -2.9)
        cyl('hub%d' % sgn, (-44.4, sgn * 1.6, -2.9), (-44.85, sgn * 1.6, -2.9), 0.18, M['prop'], 12, r1=0.06)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            cyl('blade%d_%d' % (sgn, k), hub, (hub[0], hub[1] + 0.9 * math.cos(a), hub[2] + 0.9 * math.sin(a)), 0.15, M['prop'], 8, r1=0.25)
    plate('rudder', [(-45.5, -0.05, -4.6), (-47.0, -0.05, -4.4), (-47.0, -0.05, -1.7), (-45.6, -0.05, -1.8)], 0.09, M['paint'])
    box('anchor', (44.2, -0.6, 2.4), (0.8, 0.05, 0.5), M['hole'])
    return {'len': 95.0, 'x0': -47.8, 'x1': 47.8, 'z0': -5.9, 'z1': 11.8,
            'zones': {'bow': [33, 47.6], 'fwd': [12, 33], 'ctrl': [-6, 12], 'aft': [-20, -6], 'engine': [-38, -14], 'stern': [-47.6, -38]},
            'mast': (0.6, 0, 11.6), 'bowtip': (47.4, 0, 3.6), 'sterntip': (-46.0, 0, 1.1)}


# ======================================================================== I-15 (Type B1, 1942)
def build_i15():
    M = {}
    M['paint'] = mat_paint('paintI', lin((44, 47, 50)), lin((28, 29, 31)), split_z=0.2, grime=0.2, streak=0.12)
    M['tower'] = mat_paint('towerI', lin((50, 53, 56)), lin((50, 53, 56)), split_z=-60, grime=0.15)
    M['deck'] = mat_deck('deckI', lin((60, 57, 52)))
    M['hole'] = mat_flat('hole', (0.004, 0.004, 0.005), 0.9)
    M['metal'] = mat_flat('gunmetal', lin((58, 62, 66)), 0.45, 0.3)
    M['dark'] = mat_flat('darkmetal', lin((26, 27, 29)), 0.5, 0.4)
    M['wire'] = mat_flat('wire', lin((34, 36, 38)), 0.5, 0.6)
    M['prop'] = mat_flat('bronze', lin((120, 92, 58)), 0.35, 0.9)
    hull = [
        (-54.3, -1.5, 0.35, 0.08, 2.0), (-52.0, -1.6, 1.4, 0.65, 2.0), (-47.0, -1.85, 2.5, 1.7, 2.2), (-40.0, -2.05, 3.1, 2.95, 2.5),
        (-28.0, -2.2, 3.3, 4.35, 2.8), (-10.0, -2.25, 3.35, 4.62, 2.9), (12.0, -2.25, 3.35, 4.62, 2.9), (28.0, -2.1, 3.35, 4.0, 2.6),
        (38.0, -1.7, 3.35, 2.95, 2.3), (45.0, -1.05, 3.25, 1.85, 2.1), (50.5, -0.15, 2.95, 0.85, 2.0), (53.4, 0.85, 2.25, 0.25, 2.0),
        (54.4, 1.6, 1.5, 0.07, 2.0)]
    h = loft_x('hull', hull, M['paint'], m=72)
    D = [(-53.2, 0.9), (-46.0, 1.5), (-30.0, 1.75), (0.0, 1.9), (24.0, 2.05), (38.0, 2.5), (47.0, 3.2), (54.4, 4.05)]
    W = [(-53.2, 0.25), (-46.0, 1.0), (-32.0, 1.7), (-10.0, 1.9), (20.0, 1.9), (36.0, 1.55), (46.0, 0.95), (54.4, 0.08)]
    Df = interp1(D, 1); Wf = interp1(W, 1)
    xs = np.linspace(-53.2, 54.4, 48)
    c = loft_x('casing', [(x, Df(x) - 0.8, 0.8, Wf(x), 7.0) for x in xs], M['paint'], m=72, step=0.2)
    deck_faces(c, M['deck'], 0.9)
    for o in (h, c):
        rake(o, 42.0, 54.4, 4.1, 0.45)
    holes_row('fh', -49.0, 51.0, 0.6, 0.0, lambda x: Wf(x) * 0.985, 0.2, 0.34, M['hole'], skip=((-8.0, 18.0),))
    for o in [o for o in bpy.data.objects if o.name.startswith('fh')]:
        o.location.z = Df(o.location.x) - 0.52
    # streamlined conning tower
    tw = [(1.7, -2.0, 6.6, 1.55, 2.6), (2.4, -2.0, 6.3, 1.45, 2.6), (5.2, -2.3, 4.4, 1.3, 2.3),
          (6.1, -2.4, 3.9, 1.28, 2.2), (6.1, -2.4, 3.75, 1.16, 2.2), (5.3, -2.4, 3.65, 1.12, 2.2)]
    loft_z('tower', tw, M['tower'], m=72)
    # aircraft hangar forward of the tower: a horizontal cylinder faired into the tower front
    hg = [(-1.5, 3.70, 2.10, 1.30, 2.2), (1.5, 3.45, 1.85, 1.45, 2.1), (4.5, 3.30, 1.62, 1.55, 2.0), (10.6, 3.30, 1.60, 1.55, 2.0),
          (11.6, 3.28, 1.46, 1.42, 2.0), (12.0, 3.26, 1.10, 1.05, 2.0)]
    loft_x('hangar', hg, M['tower'], m=48, step=0.15)
    disc('hangardoor', (12.02, 0, 3.30), 1.08, (1, 0, 0), M['metal'], 0.06, 32)
    # catapult rails to the bow
    cx0, cx1 = 12.2, 30.5
    for sgn in (-1, 1):
        cyl('cat%d' % sgn, (cx0, sgn * 0.45, Df(cx0) + 0.32), (cx1, sgn * 0.45, Df(cx1) + 0.32), 0.07, M['dark'], 8, smooth=False)
    nseg = 10
    for k in range(nseg + 1):
        x = cx0 + (cx1 - cx0) * k / nseg
        box('catx%d' % k, (x, 0, Df(x) + 0.16), (0.18, 1.05, 0.32), M['metal'])
    # periscopes, mast
    cyl('scopeA', (-1.0, 0, 6.1), (-1.0, 0, 9.0), 0.09, M['dark'], 12)
    cyl('scopeB', (-2.6, 0, 6.1), (-2.6, 0, 8.4), 0.085, M['dark'], 12)
    cyl('mast', (-4.6, 0, 6.1), (-4.6, 0, 9.4), 0.07, M['dark'], 10)
    # 25 mm twin on the tower aft
    cyl('aaped', (-5.6, 0, 5.4), (-5.6, 0, 5.95), 0.12, M['dark'])
    for sgn in (-1, 1):
        cyl('aab%d' % sgn, (-5.6, sgn * 0.12, 6.0), (-4.3, sgn * 0.12, 6.45), 0.03, M['dark'], 8)
    # 14 cm gun aft
    gx = -15.0
    cyl('gunped', (gx, 0, 1.85), (gx, 0, 2.6), 0.38, M['metal'])
    box('gunshield', (gx - 0.1, 0, 2.95), (1.9, 1.3, 0.9), M['metal'])
    cyl('gunbarrel', (gx - 0.9, 0, 3.0), (gx - 6.2, 0, 3.12), 0.085, M['dark'], 14)
    cyl('wireF', (54.1, 0, 4.1), (-1.0, 0, 8.9), 0.035, M['wire'], 6)
    cyl('wireA', (-4.6, 0, 9.3), (-52.5, 0, 1.1), 0.035, M['wire'], 6)
    for sgn in (-1, 1):
        plate('sternplane%d' % sgn, [(-49.5, sgn * 0.6, -2.0), (-51.8, sgn * 0.6, -2.0), (-51.6, sgn * 2.9, -2.0), (-49.9, sgn * 2.8, -2.0)], 0.08, M['paint'])
        cyl('shaft%d' % sgn, (-47.0, sgn * 1.7, -2.8), (-51.2, sgn * 1.7, -2.7), 0.1, M['dark'], 10)
        hub = (-51.4, sgn * 1.7, -2.7)
        cyl('hub%d' % sgn, (-51.2, sgn * 1.7, -2.7), (-51.7, sgn * 1.7, -2.7), 0.18, M['prop'], 12, r1=0.06)
        for k in range(3):
            a = k * 2 * math.pi / 3 + 0.5
            cyl('blade%d_%d' % (sgn, k), hub, (hub[0], hub[1] + 0.95 * math.cos(a), hub[2] + 0.95 * math.sin(a)), 0.16, M['prop'], 8, r1=0.27)
    plate('rudder', [(-52.2, -0.05, -4.6), (-53.9, -0.05, -4.4), (-53.9, -0.05, -1.5), (-52.3, -0.05, -1.6)], 0.09, M['paint'])
    box('anchor', (51.0, -0.55, 2.9), (0.8, 0.05, 0.5), M['hole'])
    return {'len': 108.7, 'x0': -54.6, 'x1': 54.6, 'z0': -5.9, 'z1': 10.2,
            'zones': {'bow': [40, 54.4], 'fwd': [13, 40], 'ctrl': [-8, 13], 'aft': [-22, -8], 'engine': [-44, -20], 'stern': [-54.4, -44]},
            'mast': (-4.6, 0, 9.4), 'bowtip': (54.2, 0, 4.1), 'sterntip': (-52.5, 0, 1.1)}


BUILD = {'VIIC': build_viic, 'GATO': build_gato, 'I15': build_i15}


def lights():
    world((0.36, 0.42, 0.50), 0.38)
    sun((0.32, -0.38, 0.87), 5.2, (1.0, 0.95, 0.88), 1.5, 'Key')
    sun((-0.55, -0.75, 0.12), 0.55, (0.70, 0.82, 1.0), 10.0, 'Fill')
    sun((-0.1, 0.8, 0.6), 1.6, (0.88, 0.94, 1.0), 3.0, 'Rim')


def main():
    boat, mode, out = sys.argv[1], sys.argv[2], sys.argv[3]
    samples = int(sys.argv[4]) if len(sys.argv) > 4 else 96
    os.makedirs(out, exist_ok=True)
    meta = {}
    if mode in ('side', 'both'):
        reset(); m = BUILD[boat](); lights()
        W = 1600
        ppm = W / (m['x1'] - m['x0'])
        cam_side(m['x0'], m['x1'], m['z0'], m['z1'], ppm)
        render(os.path.join(out, boat + '_side.png'), samples)
        meta['side'] = {'w': bpy.context.scene.render.resolution_x, 'h': bpy.context.scene.render.resolution_y,
                        'x0': m['x0'], 'x1': m['x1'], 'z0': m['z0'], 'z1': m['z1'], 'zones': m['zones']}
    if mode in ('quarter', 'both'):
        reset(); m = BUILD[boat](); lights()
        Lh = m['len']
        wp = bpy.data.meshes.new('water'); wob = bpy.data.objects.new('water', wp); bpy.context.collection.objects.link(wob)
        wp.from_pydata([(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)], [], [(0, 1, 2, 3)])
        wp.materials.append(mat_holdout())
        cam = cam_persp((Lh * 0.62, -Lh * 0.50, Lh * 0.06), (Lh * 0.08, 0, 2.0), 50, (2400, 1000))
        bb = [(m['x0'], -Lh * 0.05, 0), (m['x1'], -Lh * 0.05, 0), (m['x0'], Lh * 0.05, 0), (m['x1'], Lh * 0.05, 0), (m['mast'][0], 0, m['mast'][2] + 0.5), m['bowtip'], m['sterntip']]
        fit_lens(cam, bb, 0.97)
        render(os.path.join(out, boat + '_quarter.png'), samples)
        meta['quarter'] = {'w': 2400, 'h': 1000, 'mast': project(cam, m['mast']), 'bow': project(cam, m['bowtip']),
                           'stern': project(cam, m['sterntip'])}
    with open(os.path.join(out, boat + '_%s.json' % mode), 'w') as f:
        json.dump(meta, f)
    print('META', json.dumps(meta))


if __name__ == '__main__':
    main()
