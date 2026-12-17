"""Liberty ship (EC2-S-C1), loaded, 1943 wartime fit. Bow = +x, starboard = -y, waterline z = 0.
LOA 134.6 m, beam 17.3 m, draught 8.46 m. Five holds (3 fwd, 2 aft), midship house of three decks,
three steel masts with mast houses, 3"/50 bow gun, 5"/38 stern gun, 20 mm tubs, four lifeboats, rafts on shrouds.
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from lib import *
from mathutils import Vector


def lin(c):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(x) for x in c)


def pch(pts):
    a = np.array(pts, float)
    return lambda x: float(PchipInterpolator(a[:, 0], a[:, 1])(np.clip(x, a[0, 0], a[-1, 0])))


def deck_z(x):
    """Main (upper) deck height above the loaded waterline, with sheer."""
    return 2.9 + (2.1 * (x / 67.3) ** 2 if x > 0 else 1.0 * (x / 67.3) ** 2)


ZB = pch([(-67.3, -0.6), (-65.6, -3.0), (-62.0, -6.0), (-57.0, -8.0), (-50.0, -8.46), (50.0, -8.46), (57.0, -8.4), (61.0, -7.8), (64.0, -5.5), (66.4, -2.2), (67.3, 0.8)])
HW = pch([(-67.3, 0.55), (-65.6, 3.4), (-62.0, 6.3), (-57.0, 8.0), (-50.0, 8.6), (-30.0, 8.65), (30.0, 8.65), (45.0, 8.45), (52.0, 7.7), (57.0, 6.3), (61.0, 4.5), (64.0, 2.5), (66.4, 0.95), (67.3, 0.15)])
NN = pch([(-67.3, 2.3), (-62.0, 3.2), (-55.0, 6.0), (-45.0, 9.0), (45.0, 9.0), (55.0, 5.0), (61.0, 3.0), (67.3, 2.2)])


def build():
    M = {}
    M['hull'] = mat_paint('hullL', lin((84, 90, 96)), lin((26, 26, 27)), split_z=0.55, rough=0.8, grime=0.38, streak=0.4)
    M['sup'] = mat_paint('supL', lin((112, 118, 123)), lin((112, 118, 123)), split_z=-80, rough=0.8, grime=0.3, streak=0.34)
    M['dark'] = mat_flat('darkL', lin((22, 24, 26)), 1.0, 0.0)
    try:
        M['dark'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.05
    except Exception:
        pass
    M['glass'] = mat_flat('glassL', (0.01, 0.012, 0.014), 0.15, 0.0)
    M['metal'] = mat_flat('metalL', lin((104, 110, 116)), 0.5, 0.3)
    M['wood'] = mat_flat('woodL', lin((96, 88, 74)), 0.8)
    M['crate'] = mat_flat('crateL', lin((92, 86, 72)), 0.85)
    M['tarp'] = mat_flat('tarpL', lin((78, 82, 70)), 0.9)
    M['hole'] = mat_flat('holeL', (0.006, 0.006, 0.007), 0.9)
    M['rust'] = mat_flat('rustL', lin((92, 58, 36)), 0.8)

    # ---------------- hull to the main deck
    def ss(a, b, x):
        t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
    def top(x):
        return deck_z(x) + 2.5 * ss(51.2, 52.0, x) + 2.3 * ss(-51.2, -52.0, x)
    xs = np.concatenate([np.linspace(-67.3, -53, 12), np.linspace(-52.4, -50.8, 5), np.linspace(-48, 48, 10), np.linspace(50.8, 52.4, 5), np.linspace(53, 67.3, 14)])
    st = []
    for x in xs:
        zt = top(x); zb = ZB(x)
        st.append((x, (zt + zb) / 2, (zt - zb) / 2, HW(x), NN(x)))
    hull = loft_x('hull', st, M['hull'], m=96, step=0.2)
    for v in hull.data.vertices:
        x, y, z = v.co
        zt, zb = top(x), ZB(x); zc = (zt + zb) / 2; hh = max(1e-3, (zt - zb) / 2); hw = HW(x); n = NN(x)
        t = (z - zc) / hh
        if t > 0 and abs(y) > 1e-4:
            t = min(t, 0.9999)
            base = (1 - t ** n) ** (1 / n); sq = (1 - t ** 14) ** (1 / 14)
            k = min(1.0, max(0.0, (x + 60) / 8)) if x < 0 else 1.0
            v.co.y = y / base * (base + (sq - base) * k)
    hull.data.update()
    # boot topping and a faint rubbing line are in the paint split; hawse pipes, anchors, portholes
    for sgn in (-1, 1):
        cyl('hawse%d' % sgn, (63.2, sgn * 2.55, 5.0), (63.2, sgn * 2.95, 5.0), 0.42, M['hole'], 16)
        box('anchor%d' % sgn, (63.0, sgn * 2.95, 3.9), (1.0, 0.12, 1.5), M['dark'], rot=(0, math.radians(8), 0))
        box('streak%d' % sgn, (63.1, sgn * 3.0, 2.6), (0.5, 0.05, 2.8), M['rust'])
        for k in range(6):
            x = 56.0 + k * 1.6
            disc('pf%d_%d' % (sgn, k), (x, sgn * (HW(x) + 0.01), deck_z(x) + 1.0), 0.18, (0, 1, 0), M['hole'], 0.04, 12)
        for k in range(7):
            x = -63.0 + k * 1.6
            disc('pa%d_%d' % (sgn, k), (x, sgn * (HW(x) + 0.01), deck_z(x) + 1.0), 0.18, (0, 1, 0), M['hole'], 0.04, 12)

    # ---------------- hatches with deck cargo
    hatches = [(44.0, 50.0), (28.0, 38.0), (12.0, 22.0), (-26.0, -16.0), (-44.0, -34.0)]
    for i, (a, b) in enumerate(hatches):
        xm = (a + b) / 2; z = deck_z(xm)
        box('coam%d' % i, (xm, 0, z + 0.45), (b - a, 6.4, 0.9), M['sup'])
        box('tarp%d' % i, (xm, 0, z + 0.95), (b - a - 0.2, 6.2, 0.12), M['tarp'])
    # deck cargo: crates on #2 and #4, a truck pair on #3
    rng = np.random.default_rng(7)
    for (a, b) in (hatches[1], hatches[3]):
        x = a + 0.8
        while x < b - 1.5:
            w = 2.0 + rng.random() * 1.2; h = 1.6 + rng.random() * 1.0
            for yy in (-1.7, 1.7):
                box('crate%.1f_%.1f' % (x, yy), (x + w / 2, yy, deck_z(x) + 1.0 + h / 2), (w, 3.0, h), M['crate'])
            x += w + 0.25
    for k, x in enumerate((13.5, 17.8)):
        z = deck_z(x) + 1.0
        box('truckbed%d' % k, (x, 0, z + 0.9), (3.2, 2.3, 1.4), M['tarp'])
        box('truckcab%d' % k, (x + 2.3, 0, z + 0.8), (1.5, 2.2, 1.6), M['sup'])

    # ---------------- midship house
    zd = deck_z(0)
    box('house1', (-2.0, 0, zd + 1.3), (20.0, 14.8, 2.6), M['sup'])
    box('house2', (-2.0, 0, zd + 2.6 + 1.25), (16.0, 12.0, 2.5), M['sup'])
    box('boatdeck', (-2.0, 0, zd + 2.6 + 0.06), (20.4, 16.4, 0.12), M['sup'])
    box('house3', (4.0, 0, zd + 5.1 + 1.25), (7.0, 11.0, 2.5), M['sup'])
    box('wings', (5.8, 0, zd + 7.6 + 0.08), (3.0, 17.0, 0.16), M['sup'])
    box('wheel', (5.6, 0, zd + 7.6 + 1.2), (4.2, 7.0, 2.4), M['sup'])
    box('flying', (5.6, 0, zd + 10.0 + 0.55), (4.6, 7.6, 1.1), M['sup'])
    # windows: wheelhouse front and sides, house portholes
    for k in range(7):
        y = -2.7 + k * 0.9
        box('wf%d' % k, (7.72, y, zd + 8.75), (0.05, 0.62, 0.7), M['glass'])
    for sgn in (-1, 1):
        for k in range(3):
            box('ws%d_%d' % (sgn, k), (4.3 + k * 1.1, sgn * 3.52, zd + 8.75), (0.7, 0.05, 0.6), M['glass'])
        for k in range(10):
            x = -11.2 + k * 1.9
            disc('ph%d_%d' % (sgn, k), (x, sgn * 7.42, zd + 1.5), 0.2, (0, 1, 0), M['hole'], 0.04, 12)
        for k in range(6):
            x = -9.0 + k * 2.3
            disc('ph2%d_%d' % (sgn, k), (x, sgn * 6.02, zd + 4.0), 0.2, (0, 1, 0), M['hole'], 0.04, 12)
        # 20 mm tubs on the bridge wings
        loft_z('wingtub%d' % sgn, [(zd + 7.6, 5.8, 1.0, 1.0, 2.0), (zd + 8.75, 5.8, 1.0, 1.0, 2.0), (zd + 8.75, 5.8, 0.92, 0.92, 2.0), (zd + 8.1, 5.8, 0.92, 0.92, 2.0)], M['sup'], m=24, center_y=sgn * 7.6)
        cyl('wingo%d' % sgn, (5.8, sgn * 7.6, zd + 8.3), (6.9, sgn * 7.6, zd + 9.2), 0.05, M['dark'], 8)
        # 20 mm tubs aft on the boat deck
        loft_z('btub%d' % sgn, [(zd + 5.1, -9.4, 1.0, 1.0, 2.0), (zd + 6.2, -9.4, 1.0, 1.0, 2.0), (zd + 6.2, -9.4, 0.92, 0.92, 2.0), (zd + 5.6, -9.4, 0.92, 0.92, 2.0)], M['sup'], m=24, center_y=sgn * 4.6)
        cyl('bo%d' % sgn, (-9.4, sgn * 4.6, zd + 5.8), (-10.6, sgn * 4.6, zd + 6.6), 0.05, M['dark'], 8)
        # lifeboats on the boat deck with davits
        for xb in (-7.5, 0.5):
            loft_x('lb%d_%.1f' % (sgn, xb), [(xb - 3.6, 0, 0.3, 0.2, 2.0), (xb - 2.8, 0, 0.55, 0.85, 2.3), (xb, 0, 0.6, 1.15, 2.6), (xb + 2.8, 0, 0.55, 0.8, 2.3), (xb + 3.6, 0.1, 0.35, 0.15, 2.0)], M['sup'], m=32, step=0.3)
            o = bpy.data.objects['lb%d_%.1f' % (sgn, xb)]; o.location = (0, sgn * 7.7, zd + 3.75)
            for dx in (-2.6, 2.6):
                cyl('dav%d_%.1f_%.1f' % (sgn, xb, dx), (xb + dx, sgn * 7.0, zd + 2.7), (xb + dx, sgn * 7.0, zd + 5.6), 0.1, M['metal'], 8)
                cyl('davt%d_%.1f_%.1f' % (sgn, xb, dx), (xb + dx, sgn * 7.0, zd + 5.6), (xb + dx, sgn * 7.9, zd + 5.2), 0.09, M['metal'], 8)
    # funnel with rake and a dark top
    fx = -4.5
    fz0, fz1 = zd + 5.1, zd + 15.6
    loft_z('funnel', [(fz0, fx, 2.0, 1.45, 2.0), (fz1 - 1.0, fx - 1.3, 1.9, 1.38, 2.0)], M['sup'], m=40, cap_top=False)
    loft_z('funneltop', [(fz1 - 1.0, fx - 1.3, 1.9, 1.38, 2.0), (fz1, fx - 1.45, 1.9, 1.38, 2.0), (fz1, fx - 1.45, 1.75, 1.25, 2.0), (fz1 - 0.6, fx - 1.4, 1.75, 1.25, 2.0)], M['dark'], m=40)
    cyl('whistle', (fx + 1.2, 0, fz1 - 2.2), (fx + 1.2, 0, fz1 + 0.3), 0.08, M['metal'], 8)
    # big cowl ventilators either side of the funnel and smaller ones near the hatches
    def cowl(name, x, y, zbase, h, r, facing=1):
        cyl(name + 'p', (x, y, zbase), (x, y, zbase + h), r, M['sup'], 14)
        # bent mouth: a short fat cylinder tilted toward the facing direction, dark inside
        top = (x, y, zbase + h); mouth = (x + facing * r * 1.3, y, zbase + h + r * 1.1)
        cyl(name + 'b', top, mouth, r * 1.25, M['sup'], 16, r1=r * 1.55)
        disc(name + 'm', (mouth[0] + facing * 0.02, y, mouth[2] + 0.02), r * 1.35, (facing * 0.76, 0, 0.64), M['hole'], 0.05, 16)
    for sgn in (-1, 1):
        cowl('vf%d' % sgn, fx + 2.6, sgn * 3.4, zd + 5.1, 4.2, 0.55)
        cowl('va%d' % sgn, fx - 3.0, sgn * 3.6, zd + 5.1, 3.6, 0.45, -1)
        for x in (40.0, 24.6, -31.0):
            cowl('vh%d_%.0f' % (sgn, x), x - 1.8, sgn * 2.6, deck_z(x), 3.4, 0.4, 1 if x > 0 else -1)

    # ---------------- masts, booms, rigging, rafts
    masts = [(40.6, 26.5, 'fore'), (24.8, 26.5, 'main'), (-30.4, 24.5, 'mizzen')]
    for x, top, nm in masts:
        z0 = deck_z(x)
        box('mh_' + nm, (x, 0, z0 + 1.3), (4.2, 5.4, 2.6), M['sup'])
        cyl('mast_' + nm, (x, 0, z0 + 2.6), (x, 0, top), 0.38, M['sup'], 14, r1=0.2)
        cyl('xtree_' + nm, (x, -2.3, z0 + 12.5), (x, 2.3, z0 + 12.5), 0.12, M['sup'], 8)
        for d in (-1, 1):
            heel = (x + d * 0.6, 0, z0 + 3.2)
            for yy in (-1.6, 1.6):
                toe = (x + d * 13.0, yy, z0 + 4.6)
                cyl('boom_%s%d_%.1f' % (nm, d, yy), (heel[0], yy * 0.4, heel[2]), toe, 0.2, M['metal'], 10, r1=0.12)
                cyl('crutch_%s%d_%.1f' % (nm, d, yy), (toe[0] - d * 0.6, yy, z0 + 1.0), (toe[0] - d * 0.6, yy, toe[2] - 0.2), 0.09, M['metal'], 8)
            cyl('topl_%s%d' % (nm, d), (x, 0, top - 1.0), (x + d * 12.4, 0, z0 + 4.8), 0.035, M['dark'], 6)
        for sgn in (-1, 1):  # shrouds
            for dx in (-1.6, 0.0, 1.6):
                cyl('shr_%s%d_%.1f' % (nm, sgn, dx), (x, sgn * 0.3, top - 2.0), (x + dx, sgn * (HW(x) - 0.1), z0 + 1.0), 0.03, M['dark'], 5)
            if nm != 'main':  # life rafts slanted on the shrouds
                r = box('raft_%s%d' % (nm, sgn), (x + 1.2, sgn * (HW(x) - 1.4), z0 + 4.2), (2.6, 0.45, 2.6), M['wood'], rot=(sgn * math.radians(-28), 0, 0))
    cyl('crowsnest', (40.6, 0, 22.5), (40.6, 0, 24.0), 0.75, M['sup'], 16)
    stem_top = (66.9, 0, deck_z(66.9) + 2.5)
    cyl('forestay', (40.6, 0, 26.2), stem_top, 0.04, M['dark'], 6)
    cyl('stay1', (40.6, 0, 25.5), (24.8, 0, 25.5), 0.035, M['dark'], 6)
    cyl('stay2', (24.8, 0, 25.0), (-4.5, 0, 22.0), 0.035, M['dark'], 6)
    cyl('stay3', (-4.5, 0, 21.5), (-30.4, 0, 24.0), 0.035, M['dark'], 6)
    cyl('backstay', (-30.4, 0, 24.0), (-66.6, 0, deck_z(-66.6) + 2.3), 0.035, M['dark'], 6)

    # ---------------- guns
    zf = deck_z(62.4) + 2.5
    loft_z('bowtub', [(zf, 62.4, 2.4, 2.4, 2.0), (zf + 1.1, 62.4, 2.4, 2.4, 2.0), (zf + 1.1, 62.4, 2.25, 2.25, 2.0), (zf + 0.3, 62.4, 2.25, 2.25, 2.0)], M['sup'], m=32)
    cyl('bowped', (62.4, 0, zf), (62.4, 0, zf + 1.3), 0.3, M['metal'])
    box('bowshield', (62.9, 0, zf + 1.8), (0.15, 1.8, 1.2), M['metal'])
    cyl('bowgun', (62.4, 0, zf + 1.6), (66.3, 0, zf + 1.75), 0.08, M['dark'], 12)
    for sgn in (-1, 1):
        loft_z('fwd20_%d' % sgn, [(zf, 57.0, 0.95, 0.95, 2.0), (zf + 1.05, 57.0, 0.95, 0.95, 2.0), (zf + 1.05, 57.0, 0.88, 0.88, 2.0), (zf + 0.4, 57.0, 0.88, 0.88, 2.0)], M['sup'], m=20, center_y=sgn * 4.6)
        cyl('fwd20b_%d' % sgn, (57.0, sgn * 4.6, zf + 0.8), (58.3, sgn * 4.6, zf + 1.6), 0.05, M['dark'], 8)
    zp = deck_z(-60.0) + 2.3
    box('gunhouse', (-59.8, 0, zp + 1.25), (6.2, 6.0, 2.5), M['sup'])
    loft_z('sterntub', [(zp + 2.5, -60.2, 3.0, 3.0, 2.0), (zp + 3.7, -60.2, 3.0, 3.0, 2.0), (zp + 3.7, -60.2, 2.85, 2.85, 2.0), (zp + 2.9, -60.2, 2.85, 2.85, 2.0)], M['sup'], m=36)
    cyl('sternped', (-60.2, 0, zp + 2.5), (-60.2, 0, zp + 4.1), 0.4, M['metal'])
    box('sternshield', (-60.5, 0, zp + 4.6), (2.2, 2.4, 1.5), M['metal'])
    cyl('sterngun', (-61.2, 0, zp + 4.5), (-66.0, 0, zp + 4.65), 0.1, M['dark'], 12)
    for sgn in (-1, 1):
        loft_z('aft20_%d' % sgn, [(zp, -55.0, 0.95, 0.95, 2.0), (zp + 1.05, -55.0, 0.95, 0.95, 2.0), (zp + 1.05, -55.0, 0.88, 0.88, 2.0), (zp + 0.4, -55.0, 0.88, 0.88, 2.0)], M['sup'], m=20, center_y=sgn * 5.2)

    # ---------------- railings along the main deck edges (between the islands and the house)
    for sgn in (-1, 1):
        for a, b in ((8.4, 51.0), (-51.0, -12.4)):
            n = int((b - a) / 1.8)
            for k in range(n + 1):
                x = a + (b - a) * k / n; y = sgn * (HW(x) - 0.15)
                cyl('st%d_%.1f' % (sgn, x), (x, y, deck_z(x)), (x, y, deck_z(x) + 1.1), 0.03, M['sup'], 5)
            xs_ = np.linspace(a, b, 12)
            for k in range(len(xs_) - 1):
                x0_, x1_ = xs_[k], xs_[k + 1]
                cyl('rl%d_%d_%.0f' % (sgn, k, a), (x0_, sgn * (HW(x0_) - 0.15), deck_z(x0_) + 1.1), (x1_, sgn * (HW(x1_) - 0.15), deck_z(x1_) + 1.1), 0.035, M['sup'], 5)
    return {'len': 134.6, 'x0': -67.6, 'x1': 67.6, 'z0': -9.0, 'z1': 27.5, 'mast': (40.6, 0, 26.5)}




def lights_day():
    world((0.50, 0.58, 0.66), 0.42)
    sun((0.55, 0.35, 0.60), 3.2, (1.0, 0.96, 0.90), 1.0, 'Key')
    sun((-0.4, 0.6, 0.5), 0.9, (0.85, 0.92, 1.0), 8.0, 'Fill')


def lights_dusk():
    world((0.30, 0.26, 0.30), 0.30)
    sun((0.25, 0.96, 0.10), 2.6, (1.0, 0.62, 0.38), 0.8, 'Key')     # low sun behind-left of the ship
    sun((-0.3, -0.9, 0.3), 0.25, (0.55, 0.62, 0.85), 8.0, 'Fill')


def water():
    wp = bpy.data.meshes.new('water'); wob = bpy.data.objects.new('water', wp); bpy.context.collection.objects.link(wob)
    wp.from_pydata([(-5000, -5000, 0), (5000, -5000, 0), (5000, 5000, 0), (-5000, 5000, 0)], [], [(0, 1, 2, 3)])
    wp.materials.append(mat_holdout())


def lights_sprite():
    # overcast: soft sky, a high soft key — no hard sun so the baked shading reads in any game light
    world((0.62, 0.66, 0.70), 0.9)
    sun((0.2, -0.45, 0.87), 1.6, (1.0, 0.98, 0.95), 25.0, 'Key')
    sun((-0.3, 0.5, 0.8), 0.5, (0.9, 0.94, 1.0), 30.0, 'Back')


def sprites(out, step=10, samples=48):
    from PIL import Image
    R0 = 600.0; RX, RY, HZ = 1000, 200, 170; FOV = 14.0; ppd = RX / FOV
    meta = {'R0': R0, 'ppd': ppd, 'step': step, 'views': []}
    reset(); m = build(); lights_sprite(); water()
    ship = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'water']
    base = {o.name: (o.location.copy(), o.rotation_euler.z) for o in ship}
    cd = bpy.data.cameras.new('C'); cd.sensor_fit = 'HORIZONTAL'; cd.clip_end = 20000; cd.angle = math.radians(FOV)
    cd.shift_y = -(RY / 2 - HZ) / RX
    cam = bpy.data.objects.new('C', cd); bpy.context.collection.objects.link(cam)
    cam.location = (0, 0, 1.6); cam.rotation_euler = (math.radians(90), 0, 0)
    sc = bpy.context.scene; sc.camera = cam; sc.render.resolution_x = RX; sc.render.resolution_y = RY; sc.render.resolution_percentage = 100
    for aob in range(0, 181, step):
        hd = 180 - aob; th = math.radians(90 - hd)
        for o in ship:
            l, rz = base[o.name]
            o.rotation_euler.z = rz + th
            o.location = Vector((l.x * math.cos(th) - l.y * math.sin(th), l.x * math.sin(th) + l.y * math.cos(th), l.z)) + Vector((0, R0, 0))
        bpy.context.view_layer.update()
        ax, ay = project(cam, (0, R0, 0))
        p = os.path.join(out, 'spr_%03d.png' % aob)
        render(p, samples)
        im = Image.open(p); bb = im.getchannel('A').point(lambda a: 255 if a > 6 else 0).getbbox()
        x0, y0, x1, y1 = max(0, bb[0] - 2), max(0, bb[1] - 2), min(RX, bb[2] + 2), RY
        im.crop((x0, y0, x1, y1)).save(p)
        meta['views'].append({'aob': aob, 'w': x1 - x0, 'h': y1 - y0, 'ax': round(ax - x0, 1), 'ay': round(ay - y0, 1)})
    json.dump(meta, open(os.path.join(out, 'spr.json'), 'w'))


if __name__ == '__main__':
    import json
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    mode = args[0]; out = args[1]
    os.makedirs(out, exist_ok=True)
    if mode == 'sprites':
        sprites(out, int(args[2]) if len(args) > 2 else 10)
    elif mode == 'close':
        reset(); m = build(); lights_day(); water()
        L = m['len']
        cam = cam_persp((L * 0.62, -L * 0.70, 10.0), (0.0, 0, 8.0), 50, (2400, 1100))
        fit_lens(cam, [(m['x0'], -9, 0), (m['x1'], -9, 0), (m['x0'], 9, 0), (m['x1'], 9, 0), (40.6, 0, 26.5)], 0.96)
        render(os.path.join(out, 'close.png'), int(args[2]) if len(args) > 2 else 64)
    else:
        # scope cases: json list of {id, range, heading, night, W, H, baseY}
        cases = json.load(open(args[2]))
        for c in cases:
            reset(); m = build(); (lights_dusk if c.get('night', 0) >= 0.3 else lights_day)(); water()
            ship = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'water']
            th = math.radians(90 - c['heading'])
            for o in ship:
                o.rotation_euler.z += th
                o.location = Vector((o.location.x * math.cos(th) - o.location.y * math.sin(th), o.location.x * math.sin(th) + o.location.y * math.cos(th), o.location.z)) + Vector((0, c['range'], 0))
            W, H, by = c['W'], c['H'], c['baseY']
            ppd = (W / 2 - 10) / 5.0
            cd = bpy.data.cameras.new('C'); cd.sensor_fit = 'HORIZONTAL'; cd.clip_end = 20000
            fov = W / ppd
            cd.angle = 2 * math.atan(math.tan(math.radians(fov / 2)))
            cd.shift_y = (H / 2 - by) / W * (-1)
            cam = bpy.data.objects.new('C', cd); bpy.context.collection.objects.link(cam)
            cam.location = (0, 0, 1.6); cam.rotation_euler = (math.radians(90), 0, 0)
            sc = bpy.context.scene; sc.camera = cam
            sc.render.resolution_x = W * 2; sc.render.resolution_y = H * 2; sc.render.resolution_percentage = 100
            bpy.context.view_layer.update()
            print('HORIZON', project(cam, (0, 1e4, 1.6)), 'WL', project(cam, (0, c['range'], 0)))
            render(os.path.join(out, 'r3d_' + c['id'] + '.png'), c.get('samples', 48))
