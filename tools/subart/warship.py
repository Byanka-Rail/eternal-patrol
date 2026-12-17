"""WWII destroyers & escorts — each class its own layout, built from shared parts (Blender, bpy).
Bow = +x, waterline z = 0. Usage: python3 warship.py <CLASS[,CLASS]|all> <sprites|close> <outdir>
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from lib import *
from mathutils import Vector
from merch import lin, pch, ss, lights_sprite, water

# fine destroyer lines: u = x/(L/2); depth as fraction of draft, half-beam fraction
DZB = [(-1.0, -0.25), (-0.95, -0.55), (-0.85, -0.85), (-0.7, -1.0), (0.55, -1.0), (0.75, -0.92), (0.88, -0.7), (0.96, -0.35), (1.0, 0.25)]
DHW = [(-1.0, 0.70), (-0.95, 0.82), (-0.85, 0.93), (-0.6, 1.0), (0.05, 1.0), (0.35, 0.93), (0.6, 0.74), (0.8, 0.46), (0.93, 0.2), (1.0, 0.02)]
DNN = [(-1.0, 4.0), (-0.85, 3.0), (-0.4, 2.6), (0.4, 2.4), (0.8, 2.0), (1.0, 1.8)]
# whale-catcher / sloop lines (Flower, chasers): fuller, round stern
WZB = [(-1.0, -0.2), (-0.92, -0.6), (-0.75, -0.95), (-0.55, -1.0), (0.45, -1.0), (0.7, -0.9), (0.88, -0.6), (1.0, 0.3)]
WHW = [(-1.0, 0.25), (-0.92, 0.62), (-0.78, 0.88), (-0.55, 1.0), (0.15, 1.0), (0.45, 0.9), (0.7, 0.62), (0.88, 0.32), (1.0, 0.03)]
WNN = [(-1.0, 2.3), (-0.6, 2.6), (0.4, 2.6), (1.0, 2.0)]


def mats(c):
    M = {}
    hc = c.get('hull_col', (92, 99, 106)); sc_ = c.get('sup_col', hc)
    M['hull'] = mat_paint('hull', lin(hc), lin((30, 30, 32)), split_z=0.45, rough=0.78, grime=0.3, streak=0.34)
    M['sup'] = mat_paint('sup', lin(sc_), lin(sc_), split_z=-80, rough=0.78, grime=0.24, streak=0.28)
    M['dark'] = mat_flat('dark', lin((22, 24, 26)), 1.0, 0.0)
    try:
        M['dark'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.05
    except Exception:
        pass
    M['glass'] = mat_flat('glass', (0.01, 0.012, 0.014), 0.15, 0.0)
    M['metal'] = mat_flat('metal', lin((88, 94, 100)), 0.6, 0.2)
    M['hole'] = mat_flat('hole', (0.006, 0.006, 0.007), 0.9)
    M['canvas'] = mat_flat('canvas', lin((150, 150, 140)), 0.9)
    M['wood'] = mat_flat('wood', lin((110, 98, 80)), 0.85)
    return M


def build(c):
    M = mats(c)
    L, B, T_ = c['L'], c['B'], c['T']; h = L / 2; hb = B / 2
    lines = (WZB, WHW, WNN) if c.get('lines') == 'whale' else (DZB, DHW, DNN)
    ZB = pch([(u * h, z * T_) for u, z in lines[0]]); HW = pch([(u * h, w * hb) for u, w in lines[1]]); NN = pch([(u * h, n) for u, n in lines[2]])
    fb_a, fb_f = c['fb']                      # main-deck freeboard aft, at bow (sheer)
    xb, fcr = c.get('fc', (None, 0.0))        # forecastle break x and rise

    def deck(x):
        u = (x + h) / L
        return fb_a + (fb_f - fb_a) * max(0.0, (x - c.get('sheer_from', 0.0)) / (h - c.get('sheer_from', 0.0))) ** 1.6

    def top(x):
        z = deck(x)
        if xb is not None:
            z += fcr * ss(xb - 0.35, xb + 0.35, x)
        return z
    st = []
    xs = sorted(set(list(np.linspace(-h, h, 40)) + ([xb - 0.4, xb - 0.12, xb + 0.12, xb + 0.4] if xb is not None else [])))
    for x in xs:
        st.append((x, (top(x) + ZB(x)) / 2, (top(x) - ZB(x)) / 2, HW(x), NN(x)))
    hull = loft_x('hull', st, M['hull'], m=88, step=0.15)
    for v in hull.data.vertices:
        x, y, z = v.co
        zt, zb = top(x), ZB(x); zc = (zt + zb) / 2; hh = max(1e-3, (zt - zb) / 2); n = NN(x)
        t = (z - zc) / hh
        if t > 0 and abs(y) > 1e-4:
            t = min(t, 0.9999)
            base = (1 - t ** n) ** (1 / n); sq = (1 - t ** 12) ** (1 / 12)
            k = 1.0 if c.get('lines') == 'whale' else 0.85
            v.co.y = y / base * (base + (sq - base) * k)
    hull.data.update()
    # knuckle / bow flare: push the upper bow out slightly (Japanese and modern destroyers)
    sh = (c.get('snip', 0.0))
    if sh:
        for v in hull.data.vertices:
            if v.co.x > h * 0.55 and v.co.z > 0.5:
                v.co.y *= 1 + sh * (v.co.x - h * 0.55) / (h * 0.45) * min(1, v.co.z / 4)
        hull.data.update()
    G = dict(M=M, top=top, HW=HW, h=h, hb=hb, lt=0.0, autoports=c.get('autoports', False))
    for sg in (-1, 1):
        xh = h * 0.86
        cyl('haw%d' % sg, (xh, sg * (HW(xh) - 0.2), top(xh) - 1.0), (xh, sg * (HW(xh) + 0.06), top(xh) - 1.0), 0.28, M['hole'], 12)
        for k in range(c.get('ports', 0)):
            x = c.get('port_x', 0) + k * 1.8
            disc('pt%d_%d' % (sg, k), (x, sg * (HW(x) + 0.01), top(x) - 1.0), 0.15, (0, 1, 0), M['hole'], 0.04, 10)
    for p in c['parts']:
        PART[p[0]](G, *p[1:])
    tallest = c['mast']
    return {'len': L, 'mast': tallest}


# ───────────────────────── parts ─────────────────────────
def P_block(G, xa, xb, hw, hh, zb=None, mat='sup', windows=False, rounded=0.0):
    M, top = G['M'], G['top']
    z0 = top((xa + xb) / 2) if zb is None else (G['lt'] if zb == '+' else zb)
    G['lt'] = z0 + hh
    if rounded:
        n = 2.0 + 6.0 * (1 - rounded)
        loft_z('blk%.1f_%.1f' % (xa, z0), [(z0, (xa + xb) / 2, (xb - xa) / 2, hw, n), (z0 + hh, (xa + xb) / 2, (xb - xa) / 2, hw, n)], M[mat], m=40)
    else:
        box('blk%.1f_%.1f' % (xa, z0), ((xa + xb) / 2, 0, z0 + hh / 2), (xb - xa, hw * 2, hh), M[mat])
        if hh > 1.5:
            box('ldg%.1f_%.1f' % (xa, z0), ((xa + xb) / 2, 0, z0 + hh - 0.06), (xb - xa + 0.3, hw * 2 + 0.3, 0.12), M[mat])
    if G.get('autoports') and hh >= 2.4 and (xb - xa) > 4 and not rounded:
        for sg in (-1, 1):
            for j in range(int((xb - xa - 1.2) / 2.2)):
                disc('apo%.1f_%.1f_%d_%d' % (xa, z0, sg, j), (xa + 1.1 + j * 2.2, sg * (hw + 0.01), z0 + hh * 0.55), 0.17, (0, 1, 0), M['hole'], 0.04, 8)
    if windows:
        for k in range(int(hw * 2 / 0.8)):
            box('win%.1f_%d' % (xa, k), (xb + 0.02, -hw + 0.45 + k * 0.8, z0 + hh * 0.62), (0.05, 0.5, hh * 0.3), M['glass'])


def P_wings(G, x, span, z):
    z = G['lt'] if z == '+' else z
    box('wing%.1f' % x, (x, 0, z), (1.4, span, 0.14), G['M']['sup'])
    for sg in (-1, 1):
        box('wingc%.1f_%d' % (x, sg), (x, sg * (span / 2 - 0.06), z + 0.55), (1.4, 0.1, 1.0), G['M']['sup'])


def P_funnel(G, x, z0, z1, rx, ry, rake=0.0, cap=False, y=0.0, trunk=0.0):
    M = G['M']
    z0 = min(z0, G['top'](x) - 0.2) if z0 > G['top'](x) + 3 else G['top'](x) - 0.2
    xt = x - rake
    loft_z('fn%.1f_%.1f' % (x, y), [(z0, x, rx, ry, 2.2), (z1 - 0.5, xt + rake * 0.5 / max(1, z1 - z0), rx * 0.97, ry * 0.97, 2.2)], M['sup'], m=36, cap_top=False, center_y=y)
    loft_z('fnt%.1f_%.1f' % (x, y), [(z1 - 0.5, xt, rx * 0.97, ry * 0.97, 2.2), (z1, xt, rx * 0.97, ry * 0.97, 2.2), (z1, xt, rx * 0.86, ry * 0.84, 2.2), (z1 - 0.4, xt, rx * 0.86, ry * 0.84, 2.2)], M['dark'], m=36, center_y=y)
    if cap:   # raked cap / cowl on top
        box('fcap%.1f_%.1f' % (x, y), (xt - rx * 0.1, y, z1 + 0.25), (rx * 2.1, ry * 2.1, 0.16), M['sup'], rot=(0, math.radians(-8), 0))


def P_gun(G, x, kind, zb=None, d=None, y=0.0):
    """kind: open (single, shield), twin_open (twin, shield), turret (enclosed single), turret2 (enclosed twin),
    small (3in/12pdr), pompom (quad), bofors (twin 40mm), oerl (20mm)"""
    M, top = G['M'], G['top']
    z = top(x) if zb is None else (G['lt'] if zb == '+' else zb)
    if d is None:
        d = 1 if x > 0 else -1
    nm = 'g%.1f_%.1f_%s' % (x, y, kind)
    if kind in ('open', 'twin_open', 'small'):
        r = {'open': 1.5, 'twin_open': 2.0, 'small': 1.1}[kind]
        cyl(nm + 'b', (x, y, z), (x, y, z + 0.45), r, M['sup'], 20)
        sh = {'open': (1.4, 2.0, 1.7), 'twin_open': (1.9, 3.0, 2.0), 'small': (0.6, 1.5, 1.2)}[kind]
        box(nm + 's', (x + d * 0.5, y, z + 0.45 + sh[2] / 2), (sh[0], sh[1], sh[2]), M['metal'], rot=(0, math.radians(-d * 6), 0))
        for yy in ((0,) if kind != 'twin_open' else (-0.45, 0.45)):
            cyl(nm + 'br%.1f' % yy, (x + d * 1.0, y + yy, z + 1.2), (x + d * (5.0 if kind != 'small' else 3.0), y + yy, z + 1.3), 0.09, M['dark'], 8)
    elif kind in ('turret', 'turret2'):
        L_, W_, H_ = (3.4, 2.8, 2.3) if kind == 'turret' else (4.6, 3.6, 2.5)
        loft_z(nm + 'h', [(z, x - d * 0.3, L_ / 2, W_ / 2, 3.0), (z + H_ * 0.85, x - d * 0.3, L_ / 2, W_ / 2, 3.0), (z + H_, x - d * 0.45, L_ / 2 * 0.85, W_ / 2 * 0.9, 3.0)], M['sup'], m=32)
        for yy in ((0,) if kind == 'turret' else (-0.65, 0.65)):
            cyl(nm + 'br%.1f' % yy, (x + d * L_ * 0.35, y + yy, z + H_ * 0.5), (x + d * (L_ * 0.35 + 4.2), y + yy, z + H_ * 0.55), 0.1, M['dark'], 8)
    elif kind == 'pompom':
        cyl(nm + 'b', (x, y, z), (x, y, z + 0.6), 1.3, M['sup'], 16)
        box(nm + 'h', (x, y, z + 1.2), (1.8, 1.9, 1.0), M['metal'])
        for yy in (-0.55, -0.18, 0.18, 0.55):
            cyl(nm + 'br%.2f' % yy, (x + d * 0.8, y + yy, z + 1.3), (x + d * 2.4, y + yy, z + 1.5), 0.06, M['dark'], 6)
    elif kind == 'bofors':
        loft_z(nm + 't', [(z, x, 1.5, 1.5, 2.0), (z + 1.0, x, 1.5, 1.5, 2.0), (z + 1.0, x, 1.42, 1.42, 2.0), (z + 0.3, x, 1.42, 1.42, 2.0)], M['sup'], m=24, center_y=y)
        for yy in (-0.3, 0.3):
            cyl(nm + 'br%.1f' % yy, (x, y + yy, z + 1.0), (x + d * 2.2, y + yy, z + 1.8), 0.06, M['dark'], 6)
    elif kind == 'oerl':
        loft_z(nm + 't', [(z, x, 0.9, 0.9, 2.0), (z + 1.0, x, 0.9, 0.9, 2.0), (z + 1.0, x, 0.84, 0.84, 2.0), (z + 0.3, x, 0.84, 0.84, 2.0)], M['sup'], m=20, center_y=y)
        cyl(nm + 'br', (x, y, z + 0.8), (x + d * 1.3, y, z + 1.6), 0.05, M['dark'], 6)


def P_tubes(G, x, n, zb=None, y=0.0, length=7.0, shield=False):
    M, top = G['M'], G['top']
    z = top(x) if zb is None else zb
    cyl('tb%.1f_%.1f' % (x, y), (x, y, z), (x, y, z + 0.5), 1.2, M['metal'], 16)
    sp = 0.62
    for k in range(n):
        yy = y + (k - (n - 1) / 2) * sp
        cyl('tt%.1f_%d_%.1f' % (x, k, y), (x - length * 0.45, yy, z + 0.95), (x + length * 0.55, yy, z + 0.95), 0.27, M['sup'], 12)
    if shield:
        box('tsh%.1f' % x, (x - length * 0.1, y, z + 1.15), (length * 0.7, n * sp + 0.5, 1.2), M['sup'])


def P_pole(G, x, ztop, zb=None, rake=0.0, yard=True, radar=None, nest=False):
    M, top = G['M'], G['top']
    z0 = top(x) if zb in (None, '+') else zb
    cyl('pm%.1f' % x, (x, 0, z0), (x - rake, 0, ztop), 0.24, M['sup'], 10, r1=0.13)
    if yard:
        zy = z0 + (ztop - z0) * 0.72
        cyl('yd%.1f' % x, (x - rake * 0.72, -2.4, zy), (x - rake * 0.72, 2.4, zy), 0.07, M['sup'], 6)
    if nest:
        zn = z0 + (ztop - z0) * 0.55
        cyl('nst%.1f' % x, (x - rake * 0.55, 0, zn), (x - rake * 0.55, 0, zn + 1.1), 0.6, M['sup'], 14)
    if radar == 'lantern':
        _radar(G, x - rake * 0.6, z0 + (ztop - z0) * 0.55, radar)
    else:
        _radar(G, x - rake, ztop, radar)


def P_tripod(G, x, ztop, zb=None, spread=2.4, back=2.6, radar=None, platform=True):
    M, top = G['M'], G['top']
    z0 = top(x) if zb in (None, '+') else zb
    cyl('tp%.1f' % x, (x, 0, z0), (x, 0, ztop), 0.32, M['sup'], 12, r1=0.16)
    zj = z0 + (ztop - z0) * 0.62
    for sg in (-1, 1):
        cyl('tl%.1f_%d' % (x, sg), (x - back, sg * spread, z0), (x, 0, zj), 0.18, M['sup'], 8)
    if platform:
        cyl('tpl%.1f' % x, (x, 0, zj), (x, 0, zj + 0.25), 0.9, M['sup'], 14)
    cyl('ty%.1f' % x, (x, -2.6, zj + 1.6), (x, 2.6, zj + 1.6), 0.07, M['sup'], 6)
    if radar == 'lantern':
        _radar(G, x, zj + 0.25, radar)
    else:
        _radar(G, x, ztop, radar)


def _radar(G, x, z, kind):
    M = G['M']
    if kind == 'lantern':      # British Type 271 lantern (perspex cylinder on the bridge)
        cyl('lanb%.1f' % x, (x, 0, z - 0.2), (x, 0, z + 0.1), 1.25, M['sup'], 16)
        cyl('lan%.1f' % x, (x, 0, z + 0.1), (x, 0, z + 1.6), 0.8, M['glass'], 16)
        loft_z('lanr%.1f' % x, [(z + 1.6, x, 0.9, 0.9, 2.0), (z + 2.0, x, 0.5, 0.5, 2.0), (z + 2.1, x, 0.1, 0.1, 2.0)], M['sup'], m=16)
    elif kind == 'sc':         # US SC air search — bedspring
        box('scr%.1f' % x, (x, 0, z + 1.0), (0.2, 4.0, 1.8), M['metal'])
    elif kind == 'sg':         # US SG surface search — small dish
        cyl('sg%.1f' % x, (x, 0, z), (x, 0, z + 0.9), 0.45, M['metal'], 12)
    elif kind == 'yard':
        cyl('ry%.1f' % x, (x, -1.8, z - 0.6), (x, 1.8, z - 0.6), 0.06, M['sup'], 6)


def P_director(G, x, z, r=1.1):
    M = G['M']; z = G['lt'] if z == '+' else z
    loft_z('dir%.1f' % x, [(z, x, r, r, 2.4), (z + 1.4, x, r, r, 2.4), (z + 1.6, x, r * 0.9, r * 0.9, 2.4)], M['sup'], m=24)
    cyl('rf%.1f' % x, (x, -r - 0.6, z + 1.0), (x, r + 0.6, z + 1.0), 0.15, M['sup'], 8)


def P_searchlight(G, x, z, y=0.0):
    M = G['M']; z = G['lt'] if z == '+' else z
    cyl('slp%.1f_%.1f' % (x, y), (x, y, z), (x, y, z + 0.2), 1.0, M['sup'], 14)
    cyl('sl%.1f_%.1f' % (x, y), (x - 0.4, y, z + 0.9), (x + 0.4, y, z + 0.9), 0.45, M['metal'], 14)


def P_dc(G, xa, xb, z=None):
    """Depth-charge racks on the quarterdeck (two rows of drums) + a pair of throwers."""
    M, top, HW = G['M'], G['top'], G['HW']
    for sg in (-1, 1):
        y = sg * (HW(xa) - 1.0)
        box('dcr%d' % sg, ((xa + xb) / 2, y, top(xa) + 0.7), (xb - xa, 0.9, 1.4), M['metal'])
        for x in np.arange(xa + 0.4, xb - 0.3, 0.75):
            cyl('dcd%d_%.1f' % (sg, x), (x, y - 0.42, top(x) + 1.2), (x, y + 0.42, top(x) + 1.2), 0.33, M['dark'], 10)
    xt = xb + 3.0
    for sg in (-1, 1):
        cyl('thr%d' % sg, (xt, sg * (HW(xt) - 1.5), top(xt)), (xt, sg * (HW(xt) - 1.0), top(xt) + 1.1), 0.25, M['metal'], 8)


def P_boat(G, x, z, y, size=1.0):
    M, top = G['M'], G['top']
    zd = top(x) if (z is None or z < top(x) + 2.0) else z - 1.0     # deck, or a deckhouse roof when one is named
    for sg in ((-1, 1) if y > 0 else (1,)):
        yy = sg * abs(y)
        zb = zd + 0.95
        lb = loft_x('bt%.1f_%d' % (x, sg), [(x - 3.2 * size, 0, 0.25, 0.18, 2.0), (x - 2.2 * size, 0, 0.45, 0.7 * size, 2.3), (x, 0, 0.5, 0.9 * size, 2.5), (x + 2.2 * size, 0, 0.45, 0.65 * size, 2.3), (x + 3.2 * size, 0.1, 0.3, 0.12, 2.0)], M['sup'], m=24, step=0.3)
        lb.location = (0, yy, zb)
        for dx in (-1.8 * size, 1.8 * size):
            box('ch%.1f_%d_%.1f' % (x, sg, dx), (x + dx, yy, zd + 0.25), (0.35, 1.4 * size, 0.5), M['sup'])
            cyl('dv%.1f_%d_%.1f' % (x, sg, dx), (x + dx * 1.15, yy - sg * 1.0, zd), (x + dx * 1.15, yy - sg * 1.0, zb + 1.3), 0.1, M['metal'], 8)
            cyl('dva%.1f_%d_%.1f' % (x, sg, dx), (x + dx * 1.15, yy - sg * 1.0, zb + 1.3), (x + dx * 1.15, yy, zb + 1.0), 0.09, M['metal'], 8)


def P_rail(G, xa, xb):
    M, top, HW = G['M'], G['top'], G['HW']
    for sg in (-1, 1):
        xs = np.linspace(xa, xb, max(3, int((xb - xa) / 2.2)))
        for k in range(len(xs) - 1):
            a, b = xs[k], xs[k + 1]
            cyl('rl%d_%.0f_%d' % (sg, xa, k), (a, sg * (HW(a) - 0.1), top(a) + 0.95), (b, sg * (HW(b) - 0.1), top(b) + 0.95), 0.03, M['sup'], 5)
            cyl('rp%d_%.0f_%d' % (sg, xa, k), (a, sg * (HW(a) - 0.1), top(a)), (a, sg * (HW(a) - 0.1), top(a) + 0.95), 0.025, M['sup'], 5)


def P_wire(G, a, b):
    cyl('w%.0f_%.0f' % (a[0], b[0]), a, b, 0.03, G['M']['dark'], 5)


def P_hedgehog(G, x):
    M, top = G['M'], G['top']
    z = top(x)
    box('hh%.1f' % x, (x, 0, z + 0.5), (2.4, 3.0, 1.0), M['metal'], rot=(0, math.radians(-25), 0))
    for i in range(4):
        for j in range(6):
            cyl('hs%.1f_%d_%d' % (x, i, j), (x - 0.6 + i * 0.4, -1.2 + j * 0.48, z + 1.0 + i * 0.2), (x - 0.3 + i * 0.4, -1.2 + j * 0.48, z + 1.6 + i * 0.2), 0.08, M['dark'], 6)


def P_bulwark(G, xa, xb, hgt=1.0):
    """Solid bulwark on the forecastle edge (Flower/Japanese style)."""
    M, top, HW = G['M'], G['top'], G['HW']
    for sg in (-1, 1):
        xs = np.linspace(xa, xb, 14)
        for k in range(len(xs) - 1):
            a, b = xs[k], xs[k + 1]
            pa, pb = Vector((a, sg * HW(a), top(a))), Vector((b, sg * HW(b), top(b)))
            mid = (pa + pb) / 2; d = pb - pa
            o = box('bw%d_%.0f_%d' % (sg, xa, k), (mid.x, mid.y, mid.z + hgt / 2), (d.length + 0.05, 0.08, hgt), M['hull'])
            o.rotation_euler = d.normalized().to_track_quat('X', 'Z').to_euler()


PART = {'block': P_block, 'wings': P_wings, 'funnel': P_funnel, 'gun': P_gun, 'tubes': P_tubes, 'pole': P_pole,
        'tripod': P_tripod, 'director': P_director, 'searchlight': P_searchlight, 'dc': P_dc, 'boat': P_boat,
        'rail': P_rail, 'wire': P_wire, 'hedgehog': P_hedgehog, 'bulwark': P_bulwark}


# ───────────────────────── classes ─────────────────────────
# heights below are absolute z above the waterline (helpers read deck height where zb is None)
SHIPS = {
    # Flower corvette — whale-catcher hull, long forecastle to the bridge, tall single funnel, mast ahead of the bridge
    'FLOWER': dict(L=62.5, B=10.1, T=3.5, fb=(2.6, 6.2), sheer_from=-5, fc=(-4.0, 1.9), lines='whale', mast=14,
        ports=4, port_x=12,
        parts=[('block', 2.0, 11.0, 3.2, 2.3), ('block', 4.5, 10.0, 2.6, 2.0, '+', 'sup', True), ('wings', 9.0, 8.6, '+'),
               ('pole', 13.5, 14.0, None, 0.4, True, None, True), ('gun', 24.0, 'open'),
               ('funnel', -2.5, 6.4, 12.0, 1.5, 1.3, 0.5), ('block', -9.0, -5.0, 2.6, 1.6),
               ('block', -16.5, -13.5, 1.6, 1.4), ('gun', -15.0, 'pompom', '+'), ('dc', -29.0, -24.0), ('boat', -3.0, 7.6, 4.2, 0.85),
               ('hedgehog', 20.5), ('wire', (13.4, 0, 13.6), (30.6, 0, 8.6)), ('wire', (13.4, 0, 13.6), (-30.5, 0, 4.2)), ('rail', -30.0, -4.3), ('searchlight', 7.0, 9.6)]),
    # River frigate — longer, forecastle to amidships, single funnel, lattice-ish tripod
    'RIVER': dict(L=91.8, B=11.1, T=3.9, fb=(2.6, 6.0), sheer_from=0, fc=(-8.0, 2.2), mast=15, ports=5, port_x=16,
        parts=[('block', 9.0, 21.0, 3.6, 2.4), ('block', 12.0, 20.0, 3.0, 2.2, '+', 'sup', True), ('wings', 18.6, 10.0, '+'),
               ('director', 16.0, '+'), ('tripod', 9.5, 15.0, '+', 1.6, 2.0, 'yard'),
               ('gun', 30.0, 'twin_open'), ('hedgehog', 26.0), ('funnel', 0.5, 7.0, 12.5, 1.7, 1.4, 0.8),
               ('gun', -12.0, 'open'), ('block', -8.0, -3.5, 2.4, 2.2), ('gun', -6.0, 'pompom', '+'),
               ('dc', -44.0, -36.0), ('boat', 2.0, 7.8, 4.6), ('rail', -45.0, -8.5), ('wire', (9.5, 0, 14.8), (45.5, 0, 6.6))]),
    # V/W destroyer — superfiring A/B and X/Y 4.7in, two funnels (thin fore, fat aft), two triple tubes, tripod foremast
    'VW': dict(L=95.1, B=9.0, T=3.4, fb=(2.6, 5.6), sheer_from=15, fc=(18.0, 1.8), mast=17,
        parts=[('gun', 37.0, 'open'), ('block', 27.5, 32.0, 1.9, 1.3), ('gun', 29.8, 'open', '+'), ('block', 19.0, 26.5, 2.8, 2.2), ('block', 21.0, 26.0, 2.4, 2.0, '+', 'sup', True),
               ('director', 22.5, '+'), ('wings', 25.2, 8.0, '+'), ('tripod', 18.0, 17.0, '+', 1.8, 2.2),
               ('funnel', 12.5, 4.4, 10.6, 1.1, 0.9, 0.6), ('funnel', 2.5, 4.4, 10.6, 1.7, 1.2, 0.6),
               ('tubes', -5.0, 3), ('block', -12.5, -9.5, 1.3, 1.6), ('searchlight', -11.0, '+'), ('tubes', -16.0, 3),
               ('block', -25.0, -21.5, 1.8, 1.3), ('gun', -23.3, 'open', '+', -1), ('gun', -31.0, 'open', None, -1),
               ('pole', -18.0, 12.0, None, 0.3), ('dc', -46.0, -40.0), ('boat', 8.0, 5.8, 3.4, 0.8), ('rail', -46.5, 17.5)]),
    # Town (ex-US flush-decker in RN service) — four thin funnels, bridge with 271 lantern, Hedgehog, tubes reduced
    'TOWN_DD': dict(L=95.8, B=9.4, T=2.8, fb=(2.4, 5.8), sheer_from=20, fc=(33.0, 1.0), mast=17, hull_col=(98, 104, 110),
        parts=[('gun', 40.0, 'open'), ('block', 28.0, 33.6, 2.2, 2.3), ('block', 29.5, 33.4, 1.9, 1.8, '+', 'sup', True),
               ('wings', 32.6, 7.6, '+'), ('pole', 28.5, 17.0, '+', 0.6, True, 'lantern'), ('hedgehog', 35.5),
               ('funnel', 21.0, 2.5, 10.0, 0.95, 0.85, 0.4), ('funnel', 14.5, 2.5, 10.0, 0.95, 0.85, 0.4),
               ('funnel', 7.5, 2.5, 10.0, 0.95, 0.85, 0.4), ('funnel', 1.0, 2.5, 10.0, 0.95, 0.85, 0.4),
               ('tubes', -6.0, 3), ('block', -14.0, -10.0, 1.6, 1.6), ('searchlight', -12.0, '+'),
               ('gun', -22.0, 'open'), ('pole', -16.0, 11.0, None, 0.4), ('dc', -46.0, -38.0), ('boat', 18.0, 4.0, 3.4, 0.8), ('rail', -47.0, 28.0)]),
    # Clemson — the same flush-deck hull in US service: four stacks, 4in guns, triple tubes both beams, searchlight tower
    'CLEMSON': dict(L=95.8, B=9.4, T=2.8, fb=(2.4, 5.8), sheer_from=20, fc=(33.0, 1.0), mast=17, hull_col=(96, 104, 114),
        parts=[('gun', 40.5, 'open'), ('block', 28.0, 33.6, 2.2, 2.3), ('block', 29.5, 33.4, 1.9, 1.8, '+', 'sup', True),
               ('wings', 32.6, 7.6, '+'), ('gun', 30.5, 'open', '+'), ('pole', 27.5, 17.0, '+', 0.8, True, 'sc'),
               ('funnel', 21.0, 2.5, 10.2, 0.95, 0.85, 0.4), ('funnel', 14.5, 2.5, 10.2, 0.95, 0.85, 0.4),
               ('funnel', 7.5, 2.5, 10.2, 0.95, 0.85, 0.4), ('funnel', 1.0, 2.5, 10.2, 0.95, 0.85, 0.4),
               ('tubes', -4.0, 3, None, 2.8, 6.0), ('tubes', -4.0, 3, None, -2.8, 6.0), ('tubes', -12.0, 3, None, 2.8, 6.0), ('tubes', -12.0, 3, None, -2.8, 6.0),
               ('block', -21.0, -17.0, 1.5, 3.0), ('searchlight', -19.0, '+'), ('gun', -28.0, 'open'), ('pole', -16.0, 12.0, None, 0.6),
               ('dc', -46.0, -40.0), ('boat', 18.0, 4.0, 3.4, 0.8), ('rail', -47.0, 28.0)]),
    # Black Swan sloop — twin 4in HA in A, B, X, Y; single funnel; tripod with lantern
    'BLACKSWAN': dict(L=91.3, B=11.6, T=3.4, fb=(2.8, 5.8), sheer_from=5, fc=(-12.0, 2.2), mast=15, ports=6, port_x=12,
        parts=[('gun', 31.0, 'twin_open'), ('block', 21.5, 26.5, 2.2, 1.4), ('gun', 24.0, 'twin_open', '+'),
               ('block', 11.0, 20.0, 4.2, 2.3), ('block', 13.0, 19.5, 3.2, 2.2, '+', 'sup', True), ('wings', 18.4, 10.6, '+'),
               ('director', 15.0, '+'), ('tripod', 9.5, 15.0, '+', 1.8, 2.2, 'lantern'),
               ('funnel', 1.0, 6.0, 12.6, 1.8, 1.4, 0.7), ('block', -8.5, -3.5, 2.6, 1.6), ('gun', -6.0, 'pompom', '+'),
               ('block', -21.5, -16.5, 2.2, 1.4), ('gun', -19.0, 'twin_open', '+', -1), ('gun', -27.0, 'twin_open', None, -1),
               ('dc', -45.0, -38.0), ('boat', 3.5, 7.6, 5.0), ('rail', -45.5, -12.5), ('wire', (9.5, 0, 14.8), (45.0, 0, 6.4))]),
    # J/K/N — single big funnel, twin 4.7in A, B, X; pentad tubes; short pole mast with lantern
    'JKN': dict(L=108.7, B=10.9, T=3.8, fb=(2.6, 6.0), sheer_from=10, fc=(14.0, 2.0), mast=18, snip=0.06,
        parts=[('gun', 40.0, 'twin_open'), ('block', 31.0, 36.0, 2.0, 1.4), ('gun', 33.5, 'twin_open', '+'),
               ('block', 20.0, 29.5, 3.4, 2.4), ('block', 22.0, 29.0, 2.8, 2.3, '+', 'sup', True), ('wings', 28.0, 9.8, '+'),
               ('director', 24.5, '+'), ('tripod', 19.0, 18.0, '+', 1.8, 2.0, 'lantern'),
               ('funnel', 9.0, 4.6, 12.4, 2.6, 1.6, 0.9, True), ('block', -2.0, 2.0, 2.0, 0.6), ('gun', 0.0, 'pompom', '+'),
               ('tubes', -8.0, 5, None, 0.0, 7.6), ('block', -18.0, -14.0, 1.6, 2.0), ('searchlight', -16.0, '+'),
               ('block', -30.0, -24.0, 2.3, 1.3), ('gun', -27.0, 'twin_open', '+', -1), ('gun', -36.0, 'twin_open', None, -1),
               ('dc', -53.0, -46.0), ('boat', 4.0, 6.0, 4.6, 0.9), ('rail', -54.0, 13.5)]),
    # Hunt escort destroyer — high freeboard, twin 4in A, B, X; quad pom-pom; one funnel; lattice-ish tripod
    'HUNT': dict(L=85.3, B=9.6, T=3.2, fb=(3.0, 5.8), sheer_from=8, fc=(10.0, 1.9), mast=15,
        parts=[('gun', 31.0, 'twin_open'), ('block', 23.5, 28.0, 1.9, 1.3), ('gun', 25.8, 'twin_open', '+'),
               ('block', 13.5, 22.0, 3.2, 2.3), ('block', 15.5, 21.5, 2.7, 2.1, '+', 'sup', True), ('wings', 20.6, 9.0, '+'),
               ('director', 17.5, '+'), ('tripod', 12.5, 15.0, '+', 1.6, 2.0, 'lantern'),
               ('funnel', 3.5, 5.0, 11.0, 1.8, 1.3, 0.7), ('block', -7.5, -2.5, 2.2, 1.0), ('gun', -5.0, 'pompom', '+'),
               ('block', -13.5, -10.5, 1.3, 1.8), ('searchlight', -12.0, '+'), ('gun', -25.0, 'twin_open'), ('dc', -42.0, -35.0), ('boat', 6.5, 6.4, 4.0, 0.85),
               ('rail', -42.5, 9.5)]),
    # Tribal — twin 4.7in A, B, X, Y; two funnels (fore larger), tripod, quad tubes
    'TRIBAL': dict(L=114.9, B=11.1, T=3.9, fb=(2.6, 6.1), sheer_from=12, fc=(16.0, 2.0), mast=18, snip=0.06,
        parts=[('gun', 43.0, 'twin_open'), ('block', 34.0, 39.0, 2.0, 1.4), ('gun', 36.5, 'twin_open', '+'),
               ('block', 22.0, 32.0, 3.4, 2.4), ('block', 24.0, 31.5, 2.8, 2.3, '+', 'sup', True), ('wings', 30.5, 10.0, '+'),
               ('director', 27.0, '+'), ('tripod', 21.0, 18.0, '+', 1.8, 2.2, 'lantern'),
               ('funnel', 13.0, 4.6, 12.0, 2.0, 1.4, 0.8), ('funnel', 3.0, 4.6, 11.4, 1.6, 1.2, 0.8),
               ('tubes', -6.0, 4), ('block', -15.0, -11.0, 2.0, 1.0), ('gun', -13.0, 'pompom', '+'),
               ('block', -29.0, -24.0, 2.2, 1.3), ('gun', -26.5, 'twin_open', '+', -1), ('gun', -35.0, 'twin_open', None, -1),
               ('pole', -18.0, 13.0, None, 0.5), ('dc', -56.0, -50.0), ('boat', 8.0, 6.0, 4.6, 0.9), ('rail', -57.0, 15.5)]),
    # Soldati — Italian: big single funnel, twin 120 mm in enclosed-back shields fore and aft, two triple tube mounts
    'SOLDATI': dict(L=106.7, B=10.2, T=3.5, fb=(2.6, 5.8), sheer_from=10, fc=(20.0, 1.8), mast=18, hull_col=(110, 112, 114),
        parts=[('gun', 40.0, 'turret2'), ('block', 25.0, 34.0, 3.0, 2.4), ('block', 27.0, 33.5, 2.6, 2.2, '+', 'sup', True, 0.6),
               ('wings', 32.5, 8.8, '+'), ('director', 28.5, '+'), ('tripod', 24.0, 18.0, '+', 1.8, 2.4),
               ('funnel', 14.0, 4.4, 12.0, 2.6, 1.6, 1.0, True), ('tubes', 2.0, 3), ('tubes', -10.0, 3),
               ('block', -18.0, -14.0, 1.6, 1.4), ('searchlight', -16.0, '+'), ('gun', -22.0, 'small'),
               ('block', -31.0, -26.5, 2.2, 1.4), ('gun', -28.8, 'turret2', '+', -1), ('gun', -37.0, 'turret2', None, -1),
               ('pole', -20.0, 12.0, None, 0.3), ('dc', -51.0, -46.0), ('boat', 8.0, 6.0, 4.2, 0.9), ('rail', -52.0, 19.5)]),
    # Kaibokan — flush-deck escort: single funnel aft of bridge, 12 cm forward and twin aft, tall pole foremast, DC racks
    'KAIBOKAN': dict(L=78.0, B=9.1, T=3.1, fb=(2.6, 5.4), sheer_from=0, fc=(None, 0), mast=13, hull_col=(98, 104, 106),
        parts=[('gun', 31.0, 'open'), ('block', 17.0, 25.0, 3.0, 2.3), ('block', 19.0, 24.5, 2.5, 2.0, '+', 'sup', True),
               ('wings', 23.6, 8.0, '+'), ('pole', 18.0, 13.0, '+', 0.6, True, 'yard'), ('funnel', 6.0, 3.6, 10.0, 1.6, 1.2, 0.8),
               ('block', -6.0, 3.0, 2.4, 1.6), ('gun', -2.0, 'oerl', '+'), ('gun', -16.0, 'twin_open', None, -1),
               ('pole', -10.0, 10.5, None, 0.3), ('dc', -38.0, -30.0), ('boat', 9.0, 4.8, 3.8, 0.75), ('rail', -38.5, 16.5)]),
    # Japanese sub-chaser (CH) — small, flush, one funnel, 8 cm gun forward, DC aft
    'CH_SC': dict(L=51.0, B=6.7, T=2.4, fb=(1.9, 4.2), sheer_from=0, fc=(None, 0), mast=11, hull_col=(98, 104, 106),
        parts=[('gun', 19.5, 'small'), ('block', 8.0, 14.5, 2.2, 2.0), ('block', 10.0, 14.0, 1.8, 1.6, '+', 'sup', True),
               ('pole', 9.5, 11.0, '+', 0.5, True, 'yard'), ('funnel', 3.0, 3.2, 7.6, 1.0, 0.8, 0.5),
               ('block', -6.0, 0.5, 1.8, 1.2), ('gun', -9.0, 'oerl'), ('dc', -24.5, -18.0), ('rail', -25.0, 7.5)]),
    # Fubuki — big closed bridge, three enclosed twin 5in (1 fwd, 2 aft superfiring), fore funnel large, three triple tubes, tripod
    'FUBUKI': dict(L=118.4, B=10.4, T=3.2, fb=(2.6, 6.4), sheer_from=15, fc=(24.0, 2.0), mast=18, snip=0.12, hull_col=(94, 100, 104),
        parts=[('gun', 44.5, 'turret2'), ('block', 29.0, 37.5, 3.0, 2.6), ('block', 30.5, 37.4, 2.7, 2.4, '+', 'sup', False), ('block', 31.0, 37.2, 2.5, 2.2, '+', 'sup', False), ('block', 31.5, 37.0, 2.3, 2.0, '+', 'sup', True), ('wings', 35.6, 8.0, '+'), ('director', 33.5, '+'),
               ('tripod', 27.5, 18.0, '+', 1.6, 2.0), ('funnel', 20.0, 3.8, 11.6, 2.4, 1.5, 1.4, True), ('funnel', 8.0, 3.8, 10.8, 1.7, 1.2, 1.4, True),
               ('tubes', 14.0, 3, None, 0.0, 8.0, True), ('tubes', 1.0, 3, None, 0.0, 8.0, True), ('tubes', -9.0, 3, None, 0.0, 8.0, True),
               ('block', -21.0, -16.0, 1.8, 2.6), ('pole', -18.5, 14.0, '+', 0.6), ('block', -30.0, -25.5, 2.3, 1.4),
               ('gun', -27.5, 'turret2', '+', -1), ('gun', -36.0, 'turret2', None, -1), ('dc', -57.0, -52.0), ('boat', 2.0, 5.2, 4.4, 0.9), ('rail', -57.5, 23.5)]),
    # Kagero — lower bridge than Fubuki, two funnels of similar size, two quad tubes, mainmast aft
    'KAGERO': dict(L=118.5, B=10.8, T=3.8, fb=(2.6, 6.2), sheer_from=15, fc=(25.0, 2.0), mast=18, snip=0.12, hull_col=(94, 100, 104),
        parts=[('gun', 45.0, 'turret2'), ('block', 30.0, 38.0, 3.0, 2.4), ('block', 31.0, 37.8, 2.7, 2.3, '+', 'sup', False), ('block', 31.5, 37.6, 2.4, 2.1, '+', 'sup', True), ('wings', 36.6, 8.4, '+'), ('director', 34.0, '+'), ('tripod', 28.5, 18.0, '+', 1.5, 1.8),
               ('funnel', 21.0, 3.8, 11.0, 2.0, 1.4, 1.2, True), ('funnel', 8.0, 3.8, 10.6, 1.8, 1.3, 1.2, True),
               ('tubes', 14.5, 4, None, 0.0, 8.4, True), ('tubes', -6.0, 4, None, 0.0, 8.4, True),
               ('block', -2.0, 2.0, 1.6, 2.4), ('gun', 0.0, 'oerl', '+'),
               ('pole', -15.0, 15.0, None, 0.4), ('block', -30.0, -25.5, 2.3, 1.4),
               ('gun', -27.5, 'turret2', '+', -1), ('gun', -36.0, 'turret2', None, -1), ('dc', -57.0, -52.0), ('boat', 3.0, 5.2, 4.6, 0.9), ('rail', -57.5, 24.5)]),
    # Yugumo — Kagero development: bridge front rounded and taller, more 25 mm, aft mainmast with radar yard
    'YUGUMO': dict(L=119.2, B=10.8, T=3.8, fb=(2.6, 6.2), sheer_from=15, fc=(25.0, 2.0), mast=18, snip=0.12, hull_col=(90, 96, 100),
        parts=[('gun', 45.5, 'turret2'), ('block', 30.0, 38.0, 3.0, 2.4), ('block', 30.8, 37.9, 2.8, 2.4, '+', 'sup', False), ('block', 31.2, 37.8, 2.6, 2.2, '+', 'sup', True), ('wings', 36.6, 8.4, '+'), ('director', 34.0, '+'), ('tripod', 28.5, 18.0, '+', 1.5, 1.8, 'yard'),
               ('funnel', 21.0, 3.8, 11.0, 2.0, 1.4, 1.2, True), ('funnel', 8.0, 3.8, 10.6, 1.8, 1.3, 1.2, True),
               ('tubes', 14.5, 4, None, 0.0, 8.4, True), ('tubes', -6.0, 4, None, 0.0, 8.4, True),
               ('block', -2.0, 2.0, 1.6, 2.4), ('gun', 0.0, 'bofors', '+'),
               ('pole', -15.0, 15.0, None, 0.4, True, 'yard'), ('block', -30.0, -25.5, 2.3, 1.4),
               ('gun', -27.5, 'turret2', '+', -1), ('gun', -36.0, 'turret2', None, -1), ('dc', -57.0, -52.0), ('boat', 3.0, 5.2, 4.6, 0.9), ('rail', -57.5, 24.5)]),
    # SC-497 sub-chaser — wooden 110 ft, no funnel (diesel exhausts at the waterline), small pilothouse and pole mast
    'SC_USN': dict(L=33.6, B=5.2, T=1.9, fb=(1.4, 2.9), sheer_from=-5, fc=(None, 0), mast=8, lines='whale', hull_col=(100, 108, 116),
        parts=[('gun', 11.0, 'small'), ('block', 1.5, 6.5, 1.6, 1.9), ('block', 3.5, 6.4, 1.3, 1.1, '+', 'sup', True),
               ('pole', 3.0, 8.0, '+', 0.3, True, 'sg'), ('gun', -3.5, 'oerl'), ('gun', -8.0, 'oerl'), ('dc', -16.2, -12.5), ('rail', -16.5, 1.0)]),
    # Mahan — 5x single 5in/38 (two forward enclosed/open, three aft), two funnels, tripod, three quad tubes
    'MAHAN': dict(L=104.1, B=10.4, T=3.0, fb=(2.6, 5.6), sheer_from=15, fc=(None, 0), mast=18, hull_col=(96, 104, 114),
        parts=[('gun', 38.5, 'turret'), ('block', 30.0, 34.5, 1.8, 1.4), ('gun', 32.0, 'turret', '+'),
               ('block', 21.0, 29.5, 3.2, 2.4), ('block', 23.0, 29.0, 2.8, 2.2, '+', 'sup', True), ('wings', 28.0, 9.4, '+'),
               ('director', 25.5, '+'), ('tripod', 20.5, 18.0, '+', 1.6, 1.8, 'sc'),
               ('funnel', 13.0, 4.4, 11.4, 1.7, 1.3, 0.6, True), ('funnel', 3.0, 4.4, 11.4, 1.7, 1.3, 0.6, True),
               ('tubes', 8.0, 4, None, 0.0, 7.0), ('tubes', -6.0, 4, None, 2.2, 7.0), ('tubes', -6.0, 4, None, -2.2, 7.0),
               ('block', -16.0, -12.0, 2.0, 1.6), ('gun', -14.0, 'turret', '+', -1), ('gun', -24.0, 'open', None, -1), ('gun', -32.0, 'open', None, -1),
               ('dc', -50.0, -45.0), ('boat', 18.0, 5.6, 4.4, 0.85), ('rail', -50.5, 20.5)]),
    # Fletcher — flush deck, 5 enclosed 5in (2 fwd superfiring, 3 aft), two raked capped funnels, two quintuple tubes, pole mast with radars
    'FLETCHER': dict(L=114.7, B=12.0, T=4.2, fb=(2.8, 6.2), sheer_from=10, fc=(None, 0), mast=18, hull_col=(84, 92, 102), snip=0.05,
        parts=[('gun', 42.0, 'turret'), ('block', 34.0, 38.5, 1.9, 1.6), ('gun', 36.0, 'turret', '+'),
               ('block', 22.0, 32.0, 3.6, 2.6), ('block', 24.0, 31.5, 3.2, 2.4, '+', 'sup', True, 0.4), ('wings', 30.0, 11.4, '+'),
               ('director', 27.5, '+'), ('pole', 22.5, 18.0, '+', 0.5, True, 'sc'),
               ('funnel', 14.0, 4.8, 12.4, 1.8, 1.4, 0.9, True), ('funnel', 1.5, 4.8, 12.0, 1.8, 1.4, 0.9, True),
               ('block', 6.0, 10.0, 4.8, 1.6), ('gun', 8.0, 'bofors', '+', None, 3.6), ('gun', 8.0, 'bofors', '+', None, -3.6),
               ('tubes', -4.5, 5, None, 0.0, 7.2), ('tubes', -14.0, 5, None, 0.0, 7.2),
               ('block', -24.0, -19.0, 2.2, 2.2), ('gun', -21.5, 'turret', '+', -1), ('block', -31.0, -27.0, 1.9, 1.4),
               ('gun', -29.0, 'turret', '+', -1), ('gun', -37.0, 'turret', None, -1), ('gun', -42.0, 'bofors', None, -1),
               ('dc', -56.5, -51.5), ('boat', 18.0, 6.0, 5.2, 0.9), ('rail', -57.0, 21.5)]),
}


def sprites(cls, out, step=10, samples=40, ppd=55.0):
    from PIL import Image
    R0 = 600.0
    reset(); m = build(SHIPS[cls]); lights_sprite(); water()
    half = math.degrees(math.atan((m['len'] / 2 + 6) / R0)) + 0.3
    RX = int(2 * half * ppd); HZ = int(math.degrees(math.atan((m['mast'] + 4) / R0)) * ppd + 10); RY = HZ + 24
    os.makedirs(out, exist_ok=True)
    meta = {'R0': R0, 'ppd': ppd, 'step': step, 'views': []}
    ship = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'water']
    base = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in ship}
    cd = bpy.data.cameras.new('C'); cd.sensor_fit = 'HORIZONTAL'; cd.clip_end = 20000; cd.angle = math.radians(RX / ppd)
    cd.shift_y = -(RY / 2 - HZ) / max(RX, RY)
    cam = bpy.data.objects.new('C', cd); bpy.context.collection.objects.link(cam)
    cam.location = (0, 0, 1.6); cam.rotation_euler = (math.radians(90), 0, 0)
    sc = bpy.context.scene; sc.camera = cam; sc.render.resolution_x = RX; sc.render.resolution_y = RY; sc.render.resolution_percentage = 100
    from mathutils import Matrix
    for aob in range(0, 181, step):
        hd = 180 - aob; th = math.radians(90 - hd)
        R = Matrix.Rotation(th, 4, 'Z')
        for o in ship:
            l, re = base[o.name]
            o.matrix_world = Matrix.Translation(Vector((0, R0, 0))) @ R @ Matrix.Translation(l) @ re.to_matrix().to_4x4()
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


def side(classes, out, samples=24):
    """Broadside + 45° review strip for a set of classes (orthographic broadside, quick)."""
    from PIL import Image
    for cls in classes:
        reset(); c = SHIPS[cls]; m = build(c); lights_sprite(); water()
        L = m['len']
        cam = cam_persp((L * 0.5, -L * 0.9, 4.0), (0.0, 0, 5.0), 50, (1400, 420))
        fit_lens(cam, [(-L / 2, -c['B'] / 2, 0), (L / 2, -c['B'] / 2, 0), (-L / 2, c['B'] / 2, 0), (L / 2, c['B'] / 2, 0), (0, 0, m['mast'] + 1)], 0.95)
        render(os.path.join(out, cls + '_q.png'), samples)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    cls, mode, out = args[0], args[1], args[2]
    os.makedirs(out, exist_ok=True)
    ks = list(SHIPS) if cls == 'all' else cls.split(',')
    if mode == 'sprites':
        for k in ks:
            sprites(k, out)
    else:
        side(ks, out)
