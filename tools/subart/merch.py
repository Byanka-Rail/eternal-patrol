"""Parametric WWII merchant / tanker builder (Blender, bpy). Bow = +x, waterline z = 0, loaded.
Each class is a dict in SHIPS; build(cfg) makes the model; sprites(cls, out) renders the periscope views.
Usage: python3 merch.py <CLASS|all> <sprites|close> <outdir>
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


def ss(a, b, x):
    if a > b:
        a, b = b, a; t = min(1.0, max(0.0, (x - a) / (b - a))); return 1 - t * t * (3 - 2 * t)
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


# normalised Liberty-derived lines: u = x / (L/2), values scaled by draft / half-beam
_ZB = [(-1.0, -0.07), (-0.975, -0.355), (-0.921, -0.709), (-0.847, -0.946), (-0.743, -1.0), (0.743, -1.0), (0.847, -0.993), (0.906, -0.922), (0.951, -0.650), (0.987, -0.260), (1.0, 0.095)]
_HW = [(-1.0, 0.064), (-0.975, 0.393), (-0.921, 0.728), (-0.847, 0.925), (-0.743, 0.994), (-0.446, 1.0), (0.446, 1.0), (0.669, 0.977), (0.773, 0.890), (0.847, 0.728), (0.906, 0.520), (0.951, 0.289), (0.987, 0.110), (1.0, 0.017)]
_NN = [(-1.0, 2.3), (-0.921, 3.2), (-0.817, 6.0), (-0.669, 9.0), (0.669, 9.0), (0.817, 5.0), (0.906, 3.0), (1.0, 2.2)]


def mats(c):
    M = {}
    hull = c.get('hull_col', (84, 90, 96)); sup = c.get('sup_col', (112, 118, 123))
    M['hull'] = mat_paint('hull', lin(hull), lin((26, 26, 27)), split_z=0.5, rough=0.8, grime=0.38, streak=0.4)
    M['sup'] = mat_paint('sup', lin(sup), lin(sup), split_z=-80, rough=0.8, grime=0.3, streak=0.34)
    M['dark'] = mat_flat('dark', lin((22, 24, 26)), 1.0, 0.0)
    try:
        M['dark'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.05
    except Exception:
        pass
    M['glass'] = mat_flat('glass', (0.01, 0.012, 0.014), 0.15, 0.0)
    M['metal'] = mat_flat('metal', lin((96, 102, 108)), 0.6, 0.2)
    M['wood'] = mat_flat('wood', lin((96, 88, 74)), 0.85)
    M['crate'] = mat_flat('crate', lin((92, 86, 72)), 0.85)
    M['tarp'] = mat_flat('tarp', lin((78, 82, 70)), 0.9)
    M['hole'] = mat_flat('hole', (0.006, 0.006, 0.007), 0.9)
    M['band'] = mat_flat('band', lin(c.get('band', (40, 42, 44))), 0.8)
    return M


def build(c):
    M = mats(c)
    L, B, T = c['L'], c['B'], c['T']; h = L / 2; hb = B / 2
    ZB = pch([(u * h, z * T) for u, z in _ZB]); HW = pch([(u * h, w * hb) for u, w in _HW]); NN = pch([(u * h, n) for u, n in _NN])
    fb = c['fb']; sf, sa = c.get('sheer', (2.0, 1.0))

    def deck(x):
        return fb + (sf * (x / h) ** 2 if x > 0 else sa * (x / h) ** 2)
    isl = c.get('islands', [])   # (xa, xb, rise)

    def top(x):
        z = deck(x)
        for xa, xb, r in isl:
            z += r * min(ss(xa - 0.4, xa + 0.4, x), ss(xb + 0.4, xb - 0.4, x))
        return z
    edges = sorted(set([-h, h] + [e for a, b, r in isl for e in (a, b)]))
    xs = []
    for i in range(len(edges) - 1):
        a, b = edges[i], edges[i + 1]
        xs += list(np.linspace(a + (0.6 if i else 0), b - (0.6 if i < len(edges) - 2 else 0), max(3, int((b - a) / 6))))
        if i < len(edges) - 2:
            xs += [b - 0.45, b - 0.15, b + 0.15, b + 0.45]
    xs = sorted(set(round(x, 3) for x in xs))
    st = [(x, (top(x) + ZB(x)) / 2, (top(x) - ZB(x)) / 2, HW(x), NN(x)) for x in xs]
    hull = loft_x('hull', st, M['hull'], m=96, step=0.2)
    for v in hull.data.vertices:      # flare: square the upper half so the deck carries full beam
        x, y, z = v.co
        zt, zb = top(x), ZB(x); zc = (zt + zb) / 2; hh = max(1e-3, (zt - zb) / 2); n = NN(x)
        t = (z - zc) / hh
        if t > 0 and abs(y) > 1e-4:
            t = min(t, 0.9999)
            base = (1 - t ** n) ** (1 / n); sq = (1 - t ** 14) ** (1 / 14)
            k = min(1.0, max(0.0, (x + h - 7) / 8)) if x < 0 else 1.0
            v.co.y = y / base * (base + (sq - base) * k)
    hull.data.update()

    # portholes under the islands, hawse pipes + anchors
    for sgn in (-1, 1):
        for xa, xb, r in isl:
            n = int((xb - xa - 2) / 1.8)
            for k in range(max(0, n)):
                x = xa + 1.2 + k * 1.8
                disc('pt%d_%.1f' % (sgn, x), (x, sgn * (HW(x) + 0.01), deck(x) + r * 0.45), 0.17, (0, 1, 0), M['hole'], 0.04, 10)
        xh = h - 4.0
        cyl('haw%d' % sgn, (xh, sgn * (HW(xh) - 0.2), top(xh) - 1.6), (xh, sgn * (HW(xh) + 0.08), top(xh) - 1.6), 0.36, M['hole'], 14)

    # hatches (with tarps) and deck cargo
    rng = np.random.default_rng(c.get('seed', 3))
    for i, (a, b) in enumerate(c.get('hatches', [])):
        xm = (a + b) / 2; z = top(xm); w = min(B * 0.42, 7.0)
        box('coam%d' % i, (xm, 0, z + 0.45), (b - a, w, 0.9), M['sup'])
        box('tarp%d' % i, (xm, 0, z + 0.95), (b - a - 0.2, w - 0.2, 0.12), M['tarp'])
        if i in c.get('cargo', []):
            x = a + 0.6
            while x < b - 1.4:
                ww = 1.8 + rng.random() * 1.2; hh = 1.2 + rng.random() * 1.0
                box('cr%d_%.1f' % (i, x), (x + ww / 2, 0, z + 1.0 + hh / 2), (ww, w - 0.8, hh), M['crate'])
                x += ww + 0.3

    # tanker deck: centreline catwalk on trestles, pipe runs, expansion-trunk lids
    if c.get('tanker'):
        za, zb_ = c['catwalk']
        x0, x1 = za, zb_
        for x in np.arange(x0, x1, 4.0):
            cyl('trs%.0f' % x, (x, 0, top(x)), (x, 0, top(x) + 2.2), 0.08, M['metal'], 6)
        xs_ = np.linspace(x0, x1, 18)
        for k in range(len(xs_) - 1):
            a_, b_ = xs_[k], xs_[k + 1]
            box('cw%d' % k, ((a_ + b_) / 2, 0, (top(a_) + top(b_)) / 2 + 2.25), (b_ - a_ + 0.02, 1.0, 0.1), M['sup'])
            for sg in (-1, 1):
                cyl('cwr%d_%d' % (k, sg), (a_, sg * 0.5, top(a_) + 3.2), (b_, sg * 0.5, top(b_) + 3.2), 0.025, M['sup'], 5)
        for yy in (-1.6, -0.9, 0.9, 1.6):
            for k in range(len(xs_) - 1):
                a_, b_ = xs_[k], xs_[k + 1]
                cyl('pp%.1f_%d' % (yy, k), (a_, yy, top(a_) + 0.35), (b_, yy, top(b_) + 0.35), 0.16, M['dark'], 8)
        for x in np.arange(x0 + 3, x1 - 2, 9.0):
            for sg in (-1, 1):
                cyl('lid%.0f%d' % (x, sg), (x, sg * 3.6, top(x)), (x, sg * 3.6, top(x) + 0.55), 0.7, M['sup'], 14)

    # superstructure blocks: (xa, xb, half-width, height, z-base or None=deck/top of previous)
    for i, blk in enumerate(c.get('houses', [])):
        xa, xb, hw, hh = blk[:4]
        zb = blk[4] if len(blk) > 4 and blk[4] is not None else top((xa + xb) / 2)
        box('hs%d' % i, ((xa + xb) / 2, 0, zb + hh / 2), (xb - xa, hw * 2, hh), M['sup'])
        if hh > 1.8:      # rows of portholes / windows on each long side
            for sg in (-1, 1):
                for x in np.arange(xa + 1.0, xb - 0.6, 1.9):
                    disc('ph%d_%d_%.1f' % (i, sg, x), (x, sg * (hw + 0.01), zb + hh * 0.55), 0.18, (0, 1, 0), M['hole'], 0.04, 10)
    # wheelhouse with windows facing forward, bridge wings
    if 'wheel' in c:
        xw, lw, hw, zb = c['wheel']
        box('wheel', (xw, 0, zb + 1.2), (lw, hw * 2, 2.4), M['sup'])
        box('wroof', (xw, 0, zb + 2.5), (lw + 0.6, hw * 2 + 0.6, 0.18), M['sup'])
        for k in range(int(hw * 2 / 0.9)):
            box('wf%d' % k, (xw + lw / 2 + 0.02, -hw + 0.5 + k * 0.9, zb + 1.5), (0.05, 0.6, 0.7), M['glass'])
        box('wing', (xw + lw / 2 - 0.8, 0, zb - 0.08), (1.6, c.get('wingspan', B) , 0.16), M['sup'])
        for sg in (-1, 1):
            box('wingc%d' % sg, (xw + lw / 2 - 0.8, sg * (c.get('wingspan', B) / 2 - 0.1), zb + 0.5), (1.6, 0.12, 1.1), M['sup'])

    # funnels: (x, y, zbase, ztop, rx, ry, rake_m)
    for i, (fx, fy, z0, z1, rx, ry, rk) in enumerate(c.get('funnels', [])):
        loft_z('fn%d' % i, [(z0, fx, rx, ry, 2.0), (z1 - 1.0, fx - rk * (z1 - 1 - z0) / (z1 - z0), rx * 0.98, ry * 0.98, 2.0)], M['sup'], m=40, cap_top=False, center_y=fy)
        xt = fx - rk
        loft_z('fnt%d' % i, [(z1 - 1.0, xt + rk / (z1 - z0), rx * 0.98, ry * 0.98, 2.0), (z1, xt, rx * 0.98, ry * 0.98, 2.0), (z1, xt, rx * 0.88, ry * 0.85, 2.0), (z1 - 0.6, xt, rx * 0.88, ry * 0.85, 2.0)], M['dark'], m=40, center_y=fy)
        if c.get('band'):
            zm = z0 + (z1 - z0) * 0.62
            loft_z('fnb%d' % i, [(zm, fx - rk * (zm - z0) / (z1 - z0), rx * 1.01, ry * 1.01, 2.0), (zm + 1.0, fx - rk * (zm + 1 - z0) / (z1 - z0), rx * 1.01, ry * 1.01, 2.0)], M['band'], m=40, cap_top=False, cap_bottom=False, center_y=fy)

    # cowl ventilators
    def cowl(name, x, y, zbase, hgt, r, facing=1):
        cyl(name + 'p', (x, y, zbase), (x, y, zbase + hgt), r, M['sup'], 12)
        tp = (x, y, zbase + hgt); mo = (x + facing * r * 1.3, y, zbase + hgt + r * 1.1)
        cyl(name + 'b', tp, mo, r * 1.25, M['sup'], 14, r1=r * 1.55)
        disc(name + 'm', (mo[0] + facing * 0.02, y, mo[2] + 0.02), r * 1.35, (facing * 0.76, 0, 0.64), M['hole'], 0.05, 14)
    for i, (x, y, zb, hg, r, f) in enumerate(c.get('cowls', [])):
        cowl('cv%d' % i, x, y, zb if zb is not None else top(x), hg, r, f)

    # masts (pole masts with booms) and kingposts (goalposts)
    for i, m in enumerate(c.get('masts', [])):
        x, ztop = m['x'], m['top']; z0 = top(x)
        if m.get('house', True):
            box('mh%d' % i, (x, 0, z0 + 1.2), (3.6, 4.6, 2.4), M['sup'])
        cyl('ms%d' % i, (x, 0, z0 + 2.4), (x, 0, ztop), 0.36, M['sup'], 12, r1=0.18)
        zx = z0 + (ztop - z0) * 0.55
        cyl('mx%d' % i, (x, -2.0, zx), (x, 2.0, zx), 0.1, M['sup'], 6)
        for d in m.get('booms', (-1, 1)):
            for yy in (-1.4, 1.4):
                toe = (x + d * m.get('blen', 11.0), yy, z0 + 4.2)
                cyl('bm%d_%d_%.1f' % (i, d, yy), (x + d * 0.6, yy * 0.4, z0 + 3.0), toe, 0.18, M['metal'], 8, r1=0.11)
            cyl('tl%d_%d' % (i, d), (x, 0, ztop - 1.0), (x + d * (m.get('blen', 11.0) - 0.5), 0, z0 + 4.4), 0.035, M['dark'], 5)
        for sg in (-1, 1):
            for dx in (-1.5, 0.0, 1.5):
                cyl('sh%d_%d_%.1f' % (i, sg, dx), (x, sg * 0.3, ztop - 2.0), (x + dx, sg * (HW(x) - 0.1), top(x) + 1.0), 0.03, M['dark'], 5)
        if m.get('nest'):
            cyl('nest%d' % i, (x, 0, ztop - 4.5), (x, 0, ztop - 3.1), 0.7, M['sup'], 14)
    for i, kp in enumerate(c.get('kingposts', [])):
        x, ztop, sp = kp['x'], kp['top'], kp.get('span', 3.4); z0 = top(x)
        for sg in (-1, 1):
            cyl('kp%d_%d' % (i, sg), (x, sg * sp, z0), (x, sg * sp, ztop), 0.3, M['sup'], 12, r1=0.2)
        if kp.get('cross', True):
            box('kx%d' % i, (x, 0, ztop - 0.8), (0.5, sp * 2 + 0.6, 0.5), M['sup'])
        for d in kp.get('booms', (-1, 1)):
            for sg in (-1, 1):
                cyl('kb%d_%d_%d' % (i, d, sg), (x + d * 0.5, sg * sp, z0 + 2.4), (x + d * kp.get('blen', 10.0), sg * sp * 0.4, z0 + 3.6), 0.17, M['metal'], 8, r1=0.1)
    # stays: fore/back along the masts
    tops = sorted([(m['x'], m['top']) for m in c.get('masts', [])])
    if tops:
        xb_ = h - 1.2; cyl('fstay', (tops[-1][0], 0, tops[-1][1] - 0.4), (xb_, 0, top(xb_) + 0.6), 0.035, M['dark'], 5)
        xs_ = -h + 1.2; cyl('bstay', (tops[0][0], 0, tops[0][1] - 0.4), (xs_, 0, top(xs_) + 0.6), 0.035, M['dark'], 5)
        for (xa, za), (xb, zb_) in zip(tops, tops[1:]):
            cyl('st%.0f' % xa, (xa, 0, za - 0.6), (xb, 0, zb_ - 0.6), 0.033, M['dark'], 5)

    # lifeboats with davits: (x, zbase, side half-width)
    for i, (x, zb, yw) in enumerate(c.get('boats', [])):
        for sg in (-1, 1):
            lb = loft_x('lb%d_%d' % (i, sg), [(x - 3.3, 0, 0.3, 0.2, 2.0), (x - 2.5, 0, 0.5, 0.8, 2.3), (x, 0, 0.55, 1.05, 2.6), (x + 2.5, 0, 0.5, 0.75, 2.3), (x + 3.3, 0.1, 0.32, 0.15, 2.0)], M['sup'], m=28, step=0.3)
            lb.location = (0, sg * (yw + 0.6), zb + 1.0)
            for dx in (-2.4, 2.4):
                cyl('dv%d_%d_%.1f' % (i, sg, dx), (x + dx, sg * (yw - 0.2), zb), (x + dx, sg * (yw - 0.2), zb + 2.6), 0.09, M['metal'], 8)
                cyl('dvt%d_%d_%.1f' % (i, sg, dx), (x + dx, sg * (yw - 0.2), zb + 2.6), (x + dx, sg * (yw + 0.6), zb + 2.3), 0.08, M['metal'], 8)

    # guns in tubs: (x, kind) kind 'big' = 4-5 in, 'small' = 3 in, 'aa' = 20 mm pair
    for i, (x, kind) in enumerate(c.get('guns', [])):
        z = top(x); r = {'big': 2.8, 'small': 2.2, 'aa': 0.95}[kind]
        ys = (0,) if kind != 'aa' else (-hb * 0.55, hb * 0.55)
        for y in ys:
            loft_z('gt%d_%.1f' % (i, y), [(z, x, r, r, 2.0), (z + 1.1, x, r, r, 2.0), (z + 1.1, x, r * 0.94, r * 0.94, 2.0), (z + 0.35, x, r * 0.94, r * 0.94, 2.0)], M['sup'], m=28)
            d = 1 if x > 0 else -1
            if kind == 'aa':
                cyl('ga%d_%.1f' % (i, y), (x, y, z + 0.9), (x + d * 1.3, y, z + 1.7), 0.05, M['dark'], 8)
            else:
                box('gs%d' % i, (x - d * 0.3, 0, z + 1.75), (1.6, 2.0, 1.3), M['metal'])
                cyl('gb%d' % i, (x, 0, z + 1.65), (x + d * (4.0 if kind == 'big' else 3.2), 0, z + 1.8), 0.1, M['dark'], 10)

    # rails along open main deck
    for sg in (-1, 1):
        for a, b in c.get('rails', []):
            xs_ = np.linspace(a, b, max(3, int((b - a) / 2.5)))
            for k in range(len(xs_) - 1):
                x0_, x1_ = xs_[k], xs_[k + 1]
                cyl('rl%d_%.0f_%d' % (sg, a, k), (x0_, sg * (HW(x0_) - 0.15), top(x0_) + 1.05), (x1_, sg * (HW(x1_) - 0.15), top(x1_) + 1.05), 0.035, M['sup'], 5)
                cyl('rp%d_%.0f_%d' % (sg, a, k), (x0_, sg * (HW(x0_) - 0.15), top(x0_)), (x0_, sg * (HW(x0_) - 0.15), top(x0_) + 1.05), 0.03, M['sup'], 5)
    return {'len': L, 'mast': max([m['top'] for m in c.get('masts', [])] + [k['top'] for k in c.get('kingposts', [])] + [f[3] for f in c.get('funnels', [])])}


# ───────────────────────────── classes ─────────────────────────────
def T(x, L):
    return x


SHIPS = {
    # 78 m coaster, three-island, engines/bridge amidships
    'COASTER': dict(L=78.0, B=12.2, T=5.0, fb=1.6, sheer=(1.6, 0.8), seed=1,
        islands=[(28.5, 39.0, 2.2), (-8.0, 6.0, 2.2), (-39.0, -29.0, 2.1)],
        hatches=[(18.0, 25.0), (9.0, 15.5), (-19.0, -12.0), (-27.0, -22.0)], cargo=[1],
        houses=[(-6.5, 4.5, 4.3, 2.3), (-3.0, 4.0, 3.2, 2.3, 6.1)], wheel=(2.6, 2.6, 2.6, 8.4), wingspan=10.0,
        funnels=[(-3.6, 0, 6.1, 12.8, 1.2, 0.95, 0.9)],
        cowls=[(-0.2, 2.2, 6.1, 2.4, 0.35, 1), (-0.2, -2.2, 6.1, 2.4, 0.35, 1)],
        masts=[dict(x=21.0, top=13.0, blen=8.0), dict(x=-17.0, top=12.0, blen=8.0)],
        boats=[(-3.0, 6.1, 4.0)], guns=[(-35.0, 'small'), (-2.0, 'aa')], rails=[(7.0, 28.0), (-28.5, -8.5)]),
    # 112 m tramp (1920s/30s), three-island, tall thin funnel
    'TRAMP': dict(L=112.0, B=15.6, T=7.0, fb=2.0, sheer=(2.2, 1.1), seed=2,
        islands=[(43.0, 56.0, 2.4), (-14.0, 13.0, 2.4), (-56.0, -42.0, 2.3)],
        hatches=[(32.0, 40.0), (20.0, 29.0), (-26.0, -18.0), (-38.0, -30.0)], cargo=[2],
        houses=[(-10.0, 9.0, 5.8, 2.5), (-1.0, 8.0, 4.2, 2.4, 6.9)], wheel=(6.2, 3.2, 3.4, 9.3), wingspan=13.4,
        funnels=[(-5.2, 0, 6.9, 17.5, 1.45, 1.25, 1.2)],
        cowls=[(-1.8, 3.0, 6.9, 3.4, 0.45, 1), (-1.8, -3.0, 6.9, 3.4, 0.45, 1), (-8.8, 2.4, 6.9, 2.8, 0.4, -1), (-8.8, -2.4, 6.9, 2.8, 0.4, -1)],
        masts=[dict(x=30.5, top=18.0, blen=10.0, nest=True), dict(x=-28.0, top=17.0, blen=10.0)],
        boats=[(-7.0, 6.9, 5.2), (0.5, 6.9, 5.2)], guns=[(-50.0, 'big'), (50.0, 'small'), (-8.0, 'aa')], rails=[(13.5, 43.0), (-42.0, -14.5)]),
    # 149 m C3, long raised forecastle, big midship house, kingposts
    'C3': dict(L=149.3, B=21.2, T=8.8, fb=2.6, sheer=(2.6, 1.2), seed=4,
        islands=[(52.0, 74.6, 2.6), (-12.0, 16.0, 2.5)],
        hatches=[(42.0, 50.0), (26.0, 36.0), (18.5, 24.0), (-24.0, -16.0), (-40.0, -30.0), (-56.0, -46.0)], cargo=[1, 4],
        houses=[(-10.0, 15.0, 8.0, 2.6), (-7.5, 13.0, 7.2, 2.5, 7.6), (3.0, 12.0, 6.0, 2.5, 10.1)], wheel=(9.5, 4.0, 4.6, 12.6), wingspan=18.0,
        funnels=[(-6.0, 0, 10.1, 19.5, 3.4, 2.3, 1.4)],
        cowls=[(-1.0, 4.0, 10.1, 2.6, 0.5, 1), (-1.0, -4.0, 10.1, 2.6, 0.5, 1)],
        masts=[dict(x=56.0, top=23.0, blen=10.0, booms=(-1,), nest=True), dict(x=-62.0, top=20.0, blen=9.0, booms=(1,))],
        kingposts=[dict(x=38.0, top=19.0, span=3.8), dict(x=22.0, top=17.5, span=3.8, booms=(1,)), dict(x=-28.0, top=17.5, span=3.8), dict(x=-44.0, top=17.5, span=3.8)],
        boats=[(-6.0, 7.6, 7.4), (3.0, 7.6, 7.4)], guns=[(-70.0, 'big'), (68.0, 'small'), (-12.0, 'aa'), (60.0, 'aa')], rails=[(16.5, 52.0), (-74.0, -12.5)]),
    # 136 m reefer, sleek, long midship house, two masts with short kingposts
    'REEFER': dict(L=136.0, B=18.0, T=7.6, fb=2.5, sheer=(2.4, 1.1), seed=5, sup_col=(122, 128, 133),
        islands=[(50.0, 68.0, 2.5), (-16.0, 18.0, 2.5), (-68.0, -56.0, 2.3)],
        hatches=[(38.0, 46.0), (24.0, 33.0), (-28.0, -20.0), (-44.0, -34.0)], cargo=[],
        houses=[(-14.0, 17.0, 7.0, 2.6), (-9.0, 15.0, 6.2, 2.5, 7.6), (6.0, 14.0, 5.0, 2.4, 10.1)], wheel=(12.0, 3.4, 4.0, 12.5), wingspan=16.0,
        funnels=[(-5.0, 0, 10.1, 18.5, 2.7, 2.0, 2.2)],
        cowls=[(-10.5, 3.0, 7.6, 3.0, 0.45, -1), (-10.5, -3.0, 7.6, 3.0, 0.45, -1)],
        masts=[dict(x=36.0, top=22.0, blen=10.0, nest=True), dict(x=-36.0, top=20.0, blen=10.0)],
        kingposts=[dict(x=22.0, top=12.0, span=3.0, cross=False, booms=(1,)), dict(x=-22.0, top=12.0, span=3.0, cross=False, booms=(-1,))],
        boats=[(-10.0, 7.6, 6.4), (-2.0, 7.6, 6.4)], guns=[(-62.0, 'big'), (60.0, 'small'), (-14.0, 'aa')], rails=[(18.5, 50.0), (-56.0, -16.5)]),
    # 109 m coastal tanker: forecastle, bridge island amidships, engines/funnel aft
    'SMALLTANK': dict(L=109.0, B=15.2, T=6.6, fb=1.5, sheer=(1.8, 0.8), seed=6, tanker=True, catwalk=(-38.0, 44.0),
        islands=[(44.0, 54.5, 2.3), (2.0, 14.0, 2.3), (-54.5, -37.0, 2.3)],
        houses=[(3.0, 12.5, 5.2, 2.3, 3.8), (5.5, 12.0, 4.0, 2.3, 6.1)], wheel=(10.2, 2.6, 3.0, 8.4), wingspan=12.0,
        funnels=[(-47.0, 0, 6.0, 16.0, 1.9, 1.5, 1.0)],
        cowls=[(-41.0, 3.0, 3.8, 3.0, 0.45, 1), (-41.0, -3.0, 3.8, 3.0, 0.45, 1)],
        masts=[dict(x=40.0, top=18.0, blen=7.0, booms=(-1,)), dict(x=-30.0, top=16.0, blen=6.0, booms=(1,))],
        boats=[(-47.0, 3.8, 5.6)], guns=[(-52.0, 'big'), (50.0, 'aa')], rails=[(14.5, 44.0), (-37.0, 2.0)]),
    # 159 m T2 tanker: bridge amidships, big after house + funnel
    'T2': dict(L=159.2, B=20.7, T=9.2, fb=2.2, sheer=(2.0, 0.9), seed=7, tanker=True, catwalk=(-56.0, 60.0),
        islands=[(60.0, 79.6, 2.6), (6.0, 24.0, 2.5), (-79.6, -55.0, 2.6)],
        houses=[(8.0, 22.0, 6.8, 2.5, 4.7), (11.0, 21.0, 5.6, 2.4, 7.2)], wheel=(18.6, 3.0, 4.0, 9.6), wingspan=17.0,
        extra_houses=[],
        funnels=[(-68.0, 0, 7.6, 18.5, 3.0, 2.3, 1.6)],
        cowls=[(-61.0, 4.0, 7.6, 3.2, 0.55, 1), (-61.0, -4.0, 7.6, 3.2, 0.55, 1), (-73.0, 3.6, 7.6, 2.8, 0.5, -1), (-73.0, -3.6, 7.6, 2.8, 0.5, -1)],
        masts=[dict(x=56.0, top=23.0, blen=8.0, booms=(-1,), nest=True), dict(x=-50.0, top=21.0, blen=8.0, booms=(1,))],
        boats=[(-66.0, 7.6, 8.0), (-58.0, 7.6, 8.0)], guns=[(-76.0, 'big'), (74.0, 'small'), (-70.0, 'aa'), (68.0, 'aa')], rails=[(24.5, 60.0), (-55.0, 6.0)]),
    # 170 m fleet oiler (Cimarron type): bridge forward, twin funnels side by side aft, kingposts
    'FLEETTANK': dict(L=170.0, B=22.9, T=9.5, fb=2.6, sheer=(2.2, 0.9), seed=8, tanker=True, catwalk=(-58.0, 52.0),
        islands=[(52.0, 85.0, 2.6), (-85.0, -57.0, 2.6)],
        houses=[(54.0, 64.0, 7.0, 2.5, None), (55.0, 63.0, 6.0, 2.4, 8.7)], wheel=(61.0, 3.4, 4.4, 11.1), wingspan=17.0,
        funnels=[(-72.0, -3.3, 7.7, 20.0, 1.7, 1.5, 1.2), (-72.0, 3.3, 7.7, 20.0, 1.7, 1.5, 1.2)],
        cowls=[(-64.0, 4.6, 7.7, 2.8, 0.5, 1), (-64.0, -4.6, 7.7, 2.8, 0.5, 1)],
        masts=[dict(x=70.0, top=24.0, blen=7.0, booms=(), house=False, nest=True), dict(x=-60.0, top=22.0, blen=8.0, booms=(1,))],
        kingposts=[dict(x=30.0, top=16.0, span=5.0), dict(x=0.0, top=16.0, span=5.0), dict(x=-30.0, top=16.0, span=5.0)],
        boats=[(-76.0, 7.7, 8.6), (-68.0, 7.7, 8.6)], guns=[(-82.0, 'big'), (80.0, 'big'), (-66.0, 'aa'), (66.0, 'aa'), (48.0, 'aa')], rails=[(-57.0, 52.0)]),
}
# after-house for tankers (engine room), added as plain blocks on the poop
SHIPS['SMALLTANK']['houses'] += [(-53.0, -40.0, 6.2, 2.3, 3.8)]
SHIPS['T2']['houses'] += [(-78.0, -57.0, 8.8, 2.6, 5.0), (-76.0, -60.0, 7.6, 2.4, 7.6)]
SHIPS['FLEETTANK']['houses'] += [(-83.0, -60.0, 9.6, 2.5, 5.2), (-80.0, -63.0, 8.6, 2.4, 7.7)]
SHIPS['FLEETTANK']['boats'] = [(-76.0, 10.1, 8.6), (-68.0, 10.1, 8.6)]


def lights_sprite():
    world((0.62, 0.66, 0.70), 0.9)
    sun((0.2, -0.45, 0.87), 1.6, (1.0, 0.98, 0.95), 25.0, 'Key')
    sun((-0.3, 0.5, 0.8), 0.5, (0.9, 0.94, 1.0), 30.0, 'Back')


def water():
    wp = bpy.data.meshes.new('water'); wob = bpy.data.objects.new('water', wp); bpy.context.collection.objects.link(wob)
    wp.from_pydata([(-5000, -5000, 0), (5000, -5000, 0), (5000, 5000, 0), (-5000, 5000, 0)], [], [(0, 1, 2, 3)])
    wp.materials.append(mat_holdout())


def sprites(cls, out, step=10, samples=40, ppd=55.0):
    from PIL import Image
    R0 = 600.0
    reset(); m = build(SHIPS[cls]); lights_sprite(); water()
    half = math.degrees(math.atan((m['len'] / 2 + 4) / R0)) + 0.3
    RX = int(2 * half * ppd); above = math.degrees(math.atan((m['mast'] + 3) / R0)) * ppd + 8
    HZ = int(above); RY = HZ + 26
    os.makedirs(out, exist_ok=True)
    meta = {'R0': R0, 'ppd': ppd, 'step': step, 'views': []}
    ship = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'water']
    base = {o.name: (o.location.copy(), o.rotation_euler.z) for o in ship}
    cd = bpy.data.cameras.new('C'); cd.sensor_fit = 'HORIZONTAL'; cd.clip_end = 20000; cd.angle = 2 * math.atan(math.tan(math.radians(half)))
    cd.angle = math.radians(RX / ppd)
    cd.shift_y = -(RY / 2 - HZ) / max(RX, RY)
    cam = bpy.data.objects.new('C', cd); bpy.context.collection.objects.link(cam)
    cam.location = (0, 0, 1.6); cam.rotation_euler = (math.radians(90), 0, 0)
    sc = bpy.context.scene; sc.camera = cam; sc.render.resolution_x = RX; sc.render.resolution_y = RY; sc.render.resolution_percentage = 100
    if RY > RX:
        cd.sensor_fit = 'HORIZONTAL'
    for aob in range(0, 181, step):
        hd = 180 - aob; th = math.radians(90 - hd)
        for o in ship:
            l, rz = base[o.name]
            o.rotation_euler.z = rz + th
            o.location = Vector((l.x * math.cos(th) - l.y * math.sin(th), l.x * math.sin(th) + l.y * math.cos(th), l.z)) + Vector((0, R0, 0))
        bpy.context.view_layer.update()
        ax, ay = project(cam, (0, R0, 0))
        p = os.path.join(out, '%s_%03d.png' % (cls, aob))
        render(p, samples)
        im = Image.open(p); bb = im.getchannel('A').point(lambda a: 255 if a > 6 else 0).getbbox()
        x0, y0, x1, y1 = max(0, bb[0] - 2), max(0, bb[1] - 2), min(RX, bb[2] + 2), RY
        im = im.crop((x0, y0, x1, y1)); im.save(p)
        im.save(p.replace('.png', '.webp'), 'WEBP', quality=80, method=6)
        meta['views'].append({'aob': aob, 'w': x1 - x0, 'h': y1 - y0, 'ax': round(ax - x0, 1), 'ay': round(ay - y0, 1)})
    json.dump(meta, open(os.path.join(out, cls + '.json'), 'w'))


def close(cls, out, samples=32):
    reset(); c = SHIPS[cls]; m = build(c); lights_sprite(); water()
    L = m['len']
    cam = cam_persp((L * 0.55, -L * 0.95, 8.0), (0.0, 0, 6.0), 50, (1600, 640))
    fit_lens(cam, [(-L / 2, -c['B'] / 2, 0), (L / 2, -c['B'] / 2, 0), (-L / 2, c['B'] / 2, 0), (L / 2, c['B'] / 2, 0), (0, 0, m['mast'])], 0.94)
    render(os.path.join(out, cls + '_close.png'), samples)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    cls, mode, out = args[0], args[1], args[2]
    os.makedirs(out, exist_ok=True)
    for k in (SHIPS if cls == 'all' else cls.split(',')):
        (sprites if mode == 'sprites' else close)(k, out)
