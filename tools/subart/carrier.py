"""WWII aircraft carriers and seaplane carriers — each from its own design (Blender, bpy).
Adds: flight decks (closed/open hangar, galleries, markings), islands, Japanese downturned side funnels,
parked carrier aircraft, gun sponsons, big seaplane cranes, a flying boat.
Usage: python3 carrier.py <CLASS[,CLASS]|all> <sprites|side> <outdir>
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import warship as W
import cruiser as CR
import battleship as BB
from lib import *
from merch import lin
from mathutils import Vector, Matrix


def _m(G, key, rgb, rough=0.85):
    if key not in G['M']:
        G['M'][key] = mat_flat(key, lin(rgb), rough)
    return G['M'][key]


def P_fdeck(G, xa, xb, hw, z, deck='us', open_sides=True, bow_round=0.35, stern_round=0.25, gallery=True):
    """Flight deck: a thin plate on the hangar. open_sides → visible stanchions over an open hangar (US/CVE);
    otherwise the hangar side is plated up to the deck (British/Japanese). Markings: edge lines + centreline."""
    M, top, HW = G['M'], G['top'], G['HW']
    col = {'us': (70, 76, 84), 'uk': (96, 100, 102), 'jp': (118, 100, 78)}[deck]
    dm = _m(G, 'fdeck_' + deck, col, 0.9); wm = _m(G, 'fmark', (196, 198, 194), 0.8)
    # deck outline: rounded at both ends (superellipse in plan)
    xm = (xa + xb) / 2; a = (xb - xa) / 2
    loft_z('fd%.0f' % xa, [(z - 0.25, xm, a, hw, 6.0), (z, xm, a, hw, 6.0)], dm, m=64)
    for sg in (-1, 1):
        box('fde%d' % sg, (xm, sg * (hw - 0.6), z + 0.01), (2 * a * 0.9, 0.25, 0.02), wm)
    for k in range(int(2 * a / 9)):
        box('fdc%d' % k, (xa + 6 + k * 9, 0, z + 0.01), (4.0, 0.35, 0.02), wm)
    # hangar / supports between the hull and the flight deck
    xs = np.linspace(xa + 3, xb - 3, max(6, int((xb - xa) / 8)))
    for x in xs:
        zt = top(x)
        if open_sides or z - zt > 1.4:     # open hangar, or open bow/stern under an overhanging deck
            for sg in (-1, 1):
                cyl('fs%.0f_%d' % (x, sg), (x, sg * min(hw - 0.6, HW(x) - 0.4), zt), (x, sg * min(hw - 0.6, HW(x) - 0.4), z - 0.25), 0.28, M['sup'], 8)
    if open_sides:
        box('hgbox', (xm, 0, (top(0) + z) / 2), ((xb - xa) * 0.82, (HW(0) - 2.4) * 2, z - top(0) - 0.3), M['hole'])
    if gallery:
        for sg in (-1, 1):
            box('gal%d' % sg, (xm, sg * (hw + 0.6), z - 1.6), ((xb - xa) * 0.86, 1.4, 0.25), M['sup'])
            for x in np.linspace(xa + 8, xb - 8, int((xb - xa) / 6)):
                cyl('galr%d_%.0f' % (sg, x), (x, sg * (hw + 1.25), z - 1.6), (x, sg * (hw + 1.25), z - 0.6), 0.03, M['sup'], 4, smooth=False)
    G['fdz'] = z


def P_island(G, x, l, w, h, y=None, funnel=None, mast='tripod', radar='sc', style='us'):
    """Carrier island on the starboard edge: 3-4 decks, bridge windows, optional big funnel trunked into it, mast and radar."""
    M = G['M']; z = G['fdz']
    y = -(G['hb'] * 0.92 - w) if y is None else y
    levels = max(3, int(h / 2.6)); hh = h / levels
    for k in range(levels):
        t = k / max(1, levels - 1); ll = l * (1 - 0.25 * t); ww = w * (1 - 0.15 * t)
        box('is%d' % k, (x + (l - ll) * 0.4, y, z + k * hh + hh / 2), (ll, ww * 2, hh * 0.94), M['sup'])
        box('isl%d' % k, (x + (l - ll) * 0.4, y, z + (k + 1) * hh - 0.05), (ll + 0.4, ww * 2 + 0.4, 0.1), M['sup'])
        if k >= levels - 2:
            box('isw%d' % k, (x + (l - ll) * 0.4 + ll / 2 + 0.02, y, z + k * hh + hh * 0.6), (0.05, ww * 1.6, hh * 0.3), M['glass'])
        else:
            for j in range(max(1, int(ll / 2.2))):
                disc('isp%d_%d' % (k, j), (x - ll / 2 + 1.2 + j * 2.2, y + ww + 0.01, z + k * hh + hh * 0.55), 0.17, (0, 1, 0), M['hole'], 0.04, 8)
    ztop = z + h
    if funnel:   # (x offset, length, width, height, rake)
        fx, fl, fw, fh, rk = funnel
        loft_z('isf', [(z + h * 0.4, x + fx, fl / 2, fw, 2.6), (z + h + fh - 0.6, x + fx - rk, fl / 2 * 0.96, fw * 0.96, 2.6)], M['sup'], m=36, center_y=y)
        loft_z('isft', [(z + h + fh - 0.6, x + fx - rk, fl / 2 * 0.96, fw * 0.96, 2.6), (z + h + fh, x + fx - rk, fl / 2 * 0.96, fw * 0.96, 2.6), (z + h + fh, x + fx - rk, fl / 2 * 0.84, fw * 0.8, 2.6), (z + h + fh - 0.4, x + fx - rk, fl / 2 * 0.84, fw * 0.8, 2.6)], M['dark'], m=36, center_y=y)
    BB._dirbox(G, x + l * 0.25, y, ztop, 1.0, 3.6, 'isd')
    mx = x - l * 0.1
    if mast == 'tripod':
        cyl('ism', (mx, y, ztop), (mx, y, ztop + 11), 0.3, M['sup'], 10, r1=0.18)
        for sg in (-1, 1):
            cyl('isml%d' % sg, (mx - 2.5, y + sg * 1.6, ztop), (mx, y, ztop + 7), 0.16, M['sup'], 8)
        W._radar(G, mx, ztop + 11, radar)
    elif mast == 'lattice':
        for sg in (-1, 1):
            for sx in (-1, 1):
                cyl('islt%d%d' % (sg, sx), (mx + sx * 1.2, y + sg * 1.2, ztop), (mx + sx * 0.3, y + sg * 0.3, ztop + 9), 0.08, M['metal'], 5)
        W._radar(G, mx, ztop + 9, radar)
    elif mast == 'pole':
        cyl('ism', (mx, y, ztop), (mx, y, ztop + 7), 0.22, M['sup'], 8)
        W._radar(G, mx, ztop + 7, radar)
    BB._plat(G, x - l * 0.45, z + h * 0.55, 1.8, w * 0.8, 'ispl')


def P_sfun(G, x, z, r=1.6, out=4.0, down=35.0, n=1, gap=4.0):
    """Japanese carrier funnels: trunked out of the starboard side under the flight deck, turned down toward the sea."""
    M, HW = G['M'], G['HW']
    for i in range(n):
        xx = x - i * gap; y0 = -(HW(xx) - 0.5)
        a = math.radians(down)
        p1 = (xx, y0 - out, z - 0.5)
        p2 = (xx, y0 - out - math.cos(a) * 4.0, z - 0.5 - math.sin(a) * 4.0)
        cyl('sf%d' % i, (xx, y0, z), p1, r, M['sup'], 20)
        cyl('sfb%d' % i, p1, p2, r * 1.02, M['sup'], 20)
        disc('sfm%d' % i, p2, r * 0.9, (0, -math.cos(a), -math.sin(a)), M['dark'], 0.1, 20)


def _cvplane(G, x, y, z, s=1.0, fold=False, name='cp', a=0.0):
    M = G['M']
    parts = [loft_x(name + 'f', [(-4.5 * s, 0.6, 0.22, 0.22, 2.2), (-1.0 * s, 0.75, 0.55, 0.5, 2.2), (2.6 * s, 0.75, 0.6, 0.55, 2.2), (4.2 * s, 0.7, 0.55, 0.55, 2.2)], M['sup'], m=14, step=0.5)]
    span = (5.0 if fold else 13.0) * s
    parts.append(box(name + 'w', (0.8 * s, 0, 0.55), (1.9 * s, span, 0.16), M['sup']))
    if fold:
        for sg in (-1, 1):
            parts.append(box(name + 'wf%d' % sg, (0.2 * s, sg * 2.6 * s, 2.2), (1.7 * s, 0.14, 3.6 * s), M['sup']))
    parts.append(box(name + 't', (-4.2 * s, 0, 0.8), (0.9 * s, 4.0 * s, 0.1), M['sup']))
    parts.append(box(name + 'v', (-4.3 * s, 0, 1.4), (0.9 * s, 0.1, 1.3), M['sup']))
    parts.append(cyl(name + 'p', (4.3 * s, 0, 0.75), (4.4 * s, 0, 0.75), 1.1 * s, M['dark'], 10))
    for o in parts:
        o.matrix_world = Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(a, 4, 'Z') @ o.matrix_world


def P_parked(G, xa, xb, rows=2, fold=True, s=1.0, gapx=10.0):
    z = G['fdz']
    k = 0
    x = xb
    while x > xa:
        for r in range(rows):
            y = (r - (rows - 1) / 2) * 9.0 * s
            _cvplane(G, x, y, z, s, False, 'pk%d_%d' % (k, r))
        x -= gapx * s; k += 1


def P_sponson(G, x, y, kind='turret2', z=None, d=None, w=3.6):
    """Gun on a sponson outside the hull: a bracketed platform, the mount on top."""
    M, top, HW = G['M'], G['top'], G['HW']
    zz = (G.get('fdz', top(x)) - 1.8) if z is None else z
    side = 1 if y > 0 else -1
    yy = side * (HW(x) + abs(y))
    box('sp%.0f_%d' % (x, side), (x, side * (HW(x) + abs(y) / 2), zz - 0.15), (w * 1.6, abs(y) + 1.0, 0.3), M['sup'])
    cyl('spb%.0f_%d' % (x, side), (x, side * (HW(x) - 0.2), zz - 3.0), (x, yy, zz - 0.3), 0.25, M['sup'], 6)
    if kind in ('turret', 'turret2', 'open', 'twin_open', 'bofors', 'pompom', 'oerl'):
        k2 = 'turret' if kind == 'turret2' else kind
        W.P_gun(G, x, k2, zz, d, yy)
    else:
        CR.P_tur(G, x, 2, w, zz, d, 5.5, None, 2.2, yy)


def P_bigcrane(G, x, y, h, jib, ang=0.0, zb=None):
    """Heavy derrick/crane: lattice post, long lattice jib, hook block (Akitsu's 35-t crane, AV cranes)."""
    M, top = G['M'], G['top']
    z = top(x) if zb is None else zb
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('bcp%.0f%d%d' % (x, sx, sy), (x + sx * 1.0, y + sy * 1.0, z), (x + sx * 0.5, y + sy * 0.5, z + h), 0.14, M['metal'], 6)
    for k in range(5):
        zz = z + h * (k + 0.5) / 5
        box('bcx%.0f_%d' % (x, k), (x, y, zz), (1.6 - k * 0.15, 1.6 - k * 0.15, 0.1), M['metal'])
    box('bch%.0f' % x, (x, y, z + h + 0.6), (2.4, 2.0, 1.4), M['sup'])
    a = math.radians(ang)
    tip = (x + math.cos(a) * jib, y + math.sin(a) * jib, z + h + 6.0)
    for sy in (-0.5, 0.5):
        cyl('bcj%.0f_%.1f' % (x, sy), (x, y + sy, z + h + 0.4), (tip[0], tip[1] + sy * 0.3, tip[2]), 0.14, M['metal'], 6)
    cyl('bcw%.0f' % x, tip, (tip[0], tip[1], tip[2] - 7.0), 0.03, M['dark'], 4)
    box('bck%.0f' % x, (tip[0], tip[1], tip[2] - 7.4), (0.5, 0.5, 0.6), M['dark'])
    cyl('bcs%.0f' % x, (x - 0.6, y, z + h + 1.3), tip, 0.04, M['dark'], 4)


def P_flyingboat(G, x, y, z=None, a=0.0, s=1.0):
    """H8K-class four-engined flying boat sitting on the stern ramp."""
    M, top = G['M'], G['top']
    zz = top(x) + 1.0 if z is None else z
    parts = [loft_x('fbh', [(-13 * s, 2.4, 0.5, 0.4, 2.2), (-6 * s, 1.8, 1.6, 1.2, 2.4), (4 * s, 1.6, 2.0, 1.4, 2.4), (11 * s, 1.6, 1.4, 1.1, 2.2), (14 * s, 1.8, 0.4, 0.4, 2.0)], M['sup'], m=20, step=0.6)]
    parts.append(box('fbw', (1.5 * s, 0, 3.9), (3.4 * s, 38 * s, 0.4), M['sup']))
    parts.append(box('fbt', (-12 * s, 0, 3.2), (2.2 * s, 9 * s, 0.25), M['sup']))
    parts.append(box('fbv', (-12.5 * s, 0, 5.0), (2.4 * s, 0.25, 3.6), M['sup']))
    for e in (-9.5, -4.0, 4.0, 9.5):
        parts.append(cyl('fbe%.0f' % e, (0.2 * s, e * s, 3.7), (4.4 * s, e * s, 3.7), 0.6 * s, M['sup'], 12))
        parts.append(disc('fbpr%.0f' % e, (4.6 * s, e * s, 3.7), 1.7 * s, (1, 0, 0), M['dark'], 0.05, 14))
    for sg in (-1, 1):
        parts.append(box('fbf%d' % sg, (1.0 * s, sg * 15 * s, 2.3), (2.2 * s, 0.6, 0.5), M['sup']))
    for o in parts:
        o.matrix_world = Matrix.Translation(Vector((x, y, zz))) @ Matrix.Rotation(a, 4, 'Z') @ o.matrix_world


def P_ports(G, xa, xb, z, rows=2, step=3.0):
    M, HW = G['M'], G['HW']
    for r in range(rows):
        for x in np.arange(xa, xb, step):
            for sg in (-1, 1):
                disc('pp%d_%.0f_%d' % (r, x, sg), (x, sg * (HW(x) + 0.01), z - r * 2.6), 0.2, (0, 1, 0), M['hole'], 0.04, 8)


W.PART.update({'ports': P_ports, 'fdeck': P_fdeck, 'island': P_island, 'sfun': P_sfun, 'parked': P_parked, 'sponson': P_sponson,
               'bigcrane': P_bigcrane, 'flyingboat': P_flyingboat})

C = {
    # Illustrious — armoured box hangar plated to the flight deck, island with trunked funnel, 4.5in twins at the deck corners
    'ILLUST': dict(L=230.0, B=29.2, T=8.5, fb=(16.6, 16.9), sheer_from=40, fc=(None, 0), mast=30, snip=0.03,
        parts=[('fdeck', -106.0, 104.0, 14.2, 18.4, 'uk', False), ('ports', -90.0, 90.0, 14.0, 3),
               ('island', 22.0, 28.0, 3.4, 11.0, None, (-5.0, 9.0, 2.2, 4.0, 0.4), 'lattice', 'lantern', 'uk'),
               ('sponson', 84.0, 2.6, 'tur'), ('sponson', 84.0, -2.6, 'tur'), ('sponson', 62.0, 2.6, 'tur'), ('sponson', 62.0, -2.6, 'tur'),
               ('sponson', -60.0, 2.6, 'tur'), ('sponson', -60.0, -2.6, 'tur'), ('sponson', -84.0, 2.6, 'tur'), ('sponson', -84.0, -2.6, 'tur'),
               ('sponson', 40.0, -3.0, 'pompom'), ('sponson', 0.0, 3.0, 'pompom'), ('parked', -100.0, -40.0, 3, True, 1.0, 10.0),
               ('boat', -20.0, 9.0, 14.0, 1.3)]),
    # Bogue — C3 hull, open hangar on stanchions, small island forward to starboard, pole mast with SK radar, 5in at the stern
    'BOGUE': dict(L=151.1, B=21.2, T=7.9, fb=(6.0, 8.0), sheer_from=30, fc=(None, 0), mast=24, hull_col=(84, 92, 102),
        parts=[('fdeck', -66.0, 68.0, 12.0, 16.0, 'us', True),
               ('island', 34.0, 10.0, 2.2, 5.6, None, None, 'pole', 'sc', 'us'),
               ('sponson', 66.0, 2.0, 'bofors'), ('sponson', 66.0, -2.0, 'bofors'), ('sponson', -30.0, 2.4, 'bofors'), ('sponson', -30.0, -2.4, 'bofors'),
               ('gun', -70.0, 'turret', None, -1), ('sponson', 10.0, 2.0, 'oerl'), ('sponson', -10.0, -2.0, 'oerl'),
               ('parked', -62.0, -20.0, 2, True, 0.9, 10.0)]),
    # Attacker — the same C3 conversion in RN service: different island with lattice mast and 'lantern'
    'ATTACKER': dict(L=150.0, B=21.2, T=7.6, fb=(6.0, 8.0), sheer_from=30, fc=(None, 0), mast=24, hull_col=(98, 102, 104),
        parts=[('fdeck', -64.0, 66.0, 12.0, 16.0, 'uk', True),
               ('island', 30.0, 12.0, 2.4, 6.0, None, None, 'lattice', 'lantern', 'uk'),
               ('sponson', 62.0, 2.0, 'twin_open'), ('sponson', 62.0, -2.0, 'twin_open'), ('sponson', -40.0, 2.4, 'bofors'), ('sponson', -40.0, -2.4, 'bofors'),
               ('sponson', 0.0, 2.0, 'oerl'), ('sponson', 0.0, -2.0, 'oerl'), ('parked', -60.0, -24.0, 2, True, 0.9, 10.0)]),
    # Shokaku — long low deck, small island forward to starboard, two downturned side funnels amidships, 12.7cm twins in sponsons, open bow
    'SHOKAKU': dict(L=257.5, B=26.0, T=8.9, fb=(13.4, 9.0), sheer_from=40, fc=(None, 0), mast=32, snip=0.14, hull_col=(94, 100, 104),
        parts=[('fdeck', -122.0, 104.0, 14.0, 15.4, 'jp', False), ('ports', -100.0, 60.0, 10.6, 2),
               ('island', 50.0, 10.0, 2.4, 5.2, None, None, 'pole', 'yard', 'jp'),
               ('sfun', 4.0, 12.0, 1.8, 4.6, 32.0, 2, 6.0),
               ('sponson', 80.0, 2.6, 'tur'), ('sponson', 80.0, -2.6, 'tur'), ('sponson', 40.0, 2.6, 'tur'), ('sponson', 40.0, -2.6, 'tur'),
               ('sponson', -70.0, 2.6, 'tur'), ('sponson', -70.0, -2.6, 'tur'), ('sponson', -100.0, 2.6, 'tur'), ('sponson', -100.0, -2.6, 'tur'),
               ('sponson', 20.0, 2.6, 'bofors'), ('sponson', -30.0, -2.6, 'bofors'), ('parked', -116.0, -60.0, 3, False, 0.9, 11.0),
               ('gun', 116.0, 'oerl'), ('boat', -10.0, 8.0, 13.2, 1.2)]),
    # Hiyo — converted liner, high closed sides, island carrying a funnel canted 26 degrees outboard
    'HIYO': dict(L=219.3, B=26.7, T=8.2, fb=(15.4, 13.0), sheer_from=40, fc=(None, 0), mast=30, snip=0.1, hull_col=(94, 100, 104),
        parts=[('fdeck', -104.0, 96.0, 13.4, 17.4, 'jp', False), ('ports', -90.0, 70.0, 13.0, 3),
               ('island', 30.0, 11.0, 2.6, 6.0, None, None, 'pole', 'yard', 'jp'),
               ('sponson', 70.0, 2.6, 'tur'), ('sponson', 70.0, -2.6, 'tur'), ('sponson', -60.0, 2.6, 'tur'), ('sponson', -60.0, -2.6, 'tur'),
               ('sponson', 0.0, -2.6, 'bofors'), ('sponson', -30.0, 2.6, 'bofors'), ('parked', -100.0, -50.0, 3, False, 0.9, 11.0), ('boat', -20.0, 9.0, 13.4, 1.2)]),
    # Zuiho — flush flight deck with no island, one downturned funnel to starboard, open bow, bridge under the deck front
    'ZUIHO': dict(L=205.5, B=18.2, T=6.6, fb=(12.6, 8.4), sheer_from=40, fc=(None, 0), mast=27, snip=0.12, hull_col=(94, 100, 104),
        parts=[('fdeck', -100.0, 86.0, 11.6, 14.6, 'jp', False), ('ports', -86.0, 50.0, 9.8, 2), ('sfun', 4.0, 11.6, 1.7, 4.0, 32.0, 1),
               ('block', 86.0, 90.0, 6.0, 2.2, 12.4, 'sup', True), ('sponson', 60.0, 2.4, 'tur'), ('sponson', 60.0, -2.4, 'tur'),
               ('sponson', -50.0, 2.4, 'tur'), ('sponson', -50.0, -2.4, 'tur'), ('sponson', 20.0, -2.4, 'bofors'),
               ('pole', 70.0, 27.0, 14.6, 0.0, True), ('parked', -96.0, -50.0, 2, False, 0.9, 11.0), ('boat', 0.0, 8.0, 10.0, 1.1)]),
    # Lexington — huge flat funnel and island to starboard, twin 8in turrets fore and aft of the island, long closed hull
    'LEXINGTON': dict(L=270.7, B=32.2, T=9.3, fb=(17.0, 17.2), sheer_from=40, fc=(None, 0), mast=34, hull_col=(84, 92, 102), snip=0.03,
        parts=[('fdeck', -126.0, 126.0, 16.0, 18.8, 'us', False), ('ports', -110.0, 110.0, 14.4, 3),
               ('island', 32.0, 16.0, 3.4, 8.0, None, (-22.0, 30.0, 3.4, 14.0, 0.0), 'tripod', 'sc', 'us'),
               ('tur', 56.0, 2, 5.4, 18.8, None, 9.0, None, 2.8, -13.0), ('tur', 26.0, 2, 5.4, 18.8, 1, 9.0, None, 2.8, -13.0),
               ('tur', -24.0, 2, 5.4, 18.8, -1, 9.0, None, 2.8, -13.0), ('tur', -42.0, 2, 5.4, 18.8, -1, 9.0, None, 2.8, -13.0),
               ('sponson', 90.0, 2.6, 'turret'), ('sponson', 90.0, -2.6, 'turret'), ('sponson', -90.0, 2.6, 'turret'), ('sponson', -90.0, -2.6, 'turret'),
               ('parked', -120.0, -60.0, 3, False, 0.9, 11.0)]),
    # Yorktown — open hangar, island with tripod and big trunked funnel, 5in/25 in galleries, deck park aft
    'YORKTOWN': dict(L=246.7, B=25.3, T=7.9, fb=(6.6, 9.6), sheer_from=40, fc=(None, 0), mast=31, hull_col=(84, 92, 102), snip=0.03,
        parts=[('fdeck', -112.0, 112.0, 13.6, 17.0, 'us', True),
               ('island', 20.0, 22.0, 2.8, 10.0, None, (-6.0, 11.0, 2.4, 6.0, 0.0), 'tripod', 'sc', 'us'),
               ('sponson', 80.0, 2.6, 'open'), ('sponson', 80.0, -2.6, 'open'), ('sponson', 70.0, 2.6, 'open'), ('sponson', 70.0, -2.6, 'open'),
               ('sponson', -80.0, 2.6, 'open'), ('sponson', -80.0, -2.6, 'open'), ('sponson', -90.0, 2.6, 'open'), ('sponson', -90.0, -2.6, 'open'),
               ('sponson', 50.0, -2.6, 'bofors'), ('sponson', -40.0, 2.6, 'bofors'), ('parked', -108.0, -40.0, 3, False, 0.9, 11.0),
               ('boat', 0.0, 8.0, 12.0, 1.2)]),
    # Chitose (seaplane carrier) — tall forward superstructure, twin 12.7cm forward, long low aircraft deck with rails, four catapults, stern cranes
    'CHITOSE': dict(L=192.5, B=18.8, T=7.2, fb=(4.6, 8.0), sheer_from=20, fc=(30.0, 3.0), mast=24, snip=0.12, hull_col=(94, 100, 104),
        parts=[('tur', 80.0, 2, 4.2, None, None, 6.0), ('block', 56.0, 72.0, 7.0, 2.6), ('tower2', 64.0, 18.0, '+', 9.0, 5.0, 'jp', 15.0), ('tripod', 56.0, 24.0, None, 2.0, 2.6, 'yard'),
               ('block', 32.0, 52.0, 8.0, 7.0), ('funnel', 40.0, 0, 21.0, 3.0, 2.0, 1.6, True), ('tur', 36.0, 2, 4.2, '+', -1, 6.0),
               ('block', -80.0, 30.0, 8.4, 0.6), ('cat', -20.0, 20.0, 0.0, '+', True, 4.0), ('cat', -20.0, 20.0, 0.0, '+', True, -4.0),
               ('cat', -50.0, 20.0, 0.0, '+', True, 4.0), ('cat', -50.0, 20.0, 0.0, '+', True, -4.0),
               ('plane', 0.0, 4.0, None, 0.0), ('plane', 0.0, -4.0, None, 0.0), ('plane', 12.0, 0.0, None, 0.0),
               ('crane', -82.0, 6.0, 10.0, 14.0, 160.0), ('crane', -82.0, -6.0, 10.0, 14.0, 200.0), ('rail', -96.0, 30.0)]),
    # Nisshin — similar layout, single funnel, heavier gun armament forward, big crane aft
    'NISSHIN': dict(L=174.0, B=19.7, T=7.0, fb=(4.6, 8.0), sheer_from=20, fc=(30.0, 3.0), mast=24, snip=0.12, hull_col=(94, 100, 104),
        parts=[('tur', 74.0, 2, 4.2, None, None, 6.0), ('block', 60.0, 68.0, 3.0, 2.4), ('tur', 64.0, 2, 4.2, '+', None, 6.0),
               ('block', 44.0, 58.0, 7.0, 2.6), ('tower2', 52.0, 18.0, '+', 9.0, 5.0, 'jp', 15.0), ('tripod', 44.0, 24.0, None, 2.0, 2.6, 'yard'),
               ('block', 22.0, 40.0, 7.4, 6.0), ('funnel', 30.0, 0, 20.0, 3.2, 2.2, 1.6, True), ('tur', 26.0, 2, 4.2, '+', -1, 6.0),
               ('block', -72.0, 20.0, 8.2, 0.6), ('cat', -10.0, 20.0, 0.0, '+', True, 4.0), ('cat', -10.0, 20.0, 0.0, '+', True, -4.0),
               ('plane', -36.0, 4.0, None, 0.0), ('plane', -36.0, -4.0, None, 0.0),
               ('bigcrane', -70.0, 0.0, 9.0, 16.0, 0.0), ('rail', -86.0, 30.0)]),
    # Akitsushima — small hull, bridge forward, single funnel, and the huge stern crane over a ramp carrying a four-engined flying boat
    'AKITSU': dict(L=114.8, B=15.8, T=5.4, fb=(3.6, 6.8), sheer_from=10, fc=(14.0, 2.4), mast=19, hull_col=(94, 100, 104),
        parts=[('tur', 46.0, 2, 3.6, None, None, 5.4), ('block', 22.0, 36.0, 5.6, 2.4), ('tower2', 30.0, 15.0, '+', 8.0, 4.2, 'jp', 12.0), ('pole', 22.0, 19.0, None, 0.4, True, 'yard'),
               ('funnel', 10.0, 0, 15.0, 2.4, 1.8, 1.2, True), ('block', 0.0, 16.0, 5.0, 2.4), ('tur', -4.0, 2, 3.6, None, -1, 5.4),
               ('block', -56.0, -10.0, 7.0, 0.8), ('bigcrane', -14.0, 0.0, 13.0, 24.0, 180.0),
               ('flyingboat', -42.0, 0.0, None, math.radians(180), 1.0), ('rail', -57.0, -10.0)]),
    # Curtiss — big midships superstructure, one funnel, long open seaplane deck aft with two heavy cranes
    'CURTISS': dict(L=160.6, B=21.1, T=6.4, fb=(5.0, 8.6), sheer_from=20, fc=(-20.0, 2.4), mast=22, hull_col=(84, 92, 102),
        parts=[('gun', 70.0, 'turret'), ('block', 58.0, 64.0, 2.6, 2.2), ('gun', 61.0, 'turret', '+'),
               ('block', 10.0, 54.0, 8.6, 3.0), ('block', 14.0, 52.0, 7.6, 3.0, '+'), ('tower2', 44.0, 20.0, '+', 10.0, 5.6, 'us', 18.0), ('pole', 36.0, 24.0, None, 0.4, True, 'sc'),
               ('funnel', 22.0, 0, 20.0, 3.4, 2.4, 0.4, True), ('block', 0.0, 10.0, 6.0, 2.6),
               ('bigcrane', -12.0, 6.0, 10.0, 18.0, 200.0), ('bigcrane', -12.0, -6.0, 10.0, 18.0, 160.0),
               ('plane', -40.0, 4.0, None, 0.0), ('plane', -40.0, -4.0, None, 0.0), ('plane', -58.0, 0.0, None, 0.0),
               ('gun', -74.0, 'turret', None, -1), ('rail', -80.0, -20.5)]),
    # Tangier — C3 hull converted: midships house, funnel aft of it, heavy cranes over the after hatches, seaplanes on deck
    'TANGIER': dict(L=150.3, B=21.2, T=7.3, fb=(4.4, 7.6), sheer_from=25, fc=(40.0, 2.5), mast=22, hull_col=(84, 92, 102),
        parts=[('gun', 66.0, 'turret'), ('block', -6.0, 20.0, 8.0, 2.6), ('tower2', 12.0, 16.0, '+', 9.0, 5.4, 'us', 17.0), ('pole', 22.0, 22.0, None, 0.4, True, 'sc'),
               ('funnel', -4.0, 0, 18.0, 3.2, 2.2, 1.0, True), ('kingp', 0, 0),
               ('bigcrane', -26.0, 6.0, 9.0, 16.0, 200.0), ('bigcrane', -26.0, -6.0, 9.0, 16.0, 160.0),
               ('plane', -46.0, 4.0, None, 0.0), ('plane', -46.0, -4.0, None, 0.0), ('gun', -68.0, 'turret', None, -1),
               ('pole', 44.0, 20.0, None, 0.0, True), ('rail', -75.0, 40.0)]),
}


def P_island2(G, x, l, w, h, y=None, funnel=None, mast='tripod', radar='sc', style='us'):
    """Island built with the detailed tower generator (levels, rails, wings, directors), moved out to the deck edge."""
    M = G['M']; z = G['fdz']
    y = -(G['hb'] * 0.92 - w) if y is None else y
    before = set(bpy.data.objects.keys())
    st = {'us': 'us', 'uk': 'brit', 'jp': 'jp'}[style]
    BB.P_tower2(G, x, z + h, z, l, w, st, w * 2 + 3.0, False)
    for nm in set(bpy.data.objects.keys()) - before:
        bpy.data.objects[nm].location.y += y
    ztop = G['lt']
    if funnel:
        fx, fl, fw, fh, rk = funnel
        loft_z('isf', [(z - 0.3, x + fx, fl / 2, fw, 2.6),           # stands on the flight deck (Lexington's slab is mostly clear of the island)
                        (z + h + fh - 0.6, x + fx - rk, fl / 2 * 0.96, fw * 0.96, 2.6)], M['sup'], m=36, center_y=y)
        loft_z('isft', [(z + h + fh - 0.6, x + fx - rk, fl / 2 * 0.96, fw * 0.96, 2.6), (z + h + fh, x + fx - rk, fl / 2 * 0.96, fw * 0.96, 2.6), (z + h + fh, x + fx - rk, fl / 2 * 0.84, fw * 0.8, 2.6), (z + h + fh - 0.4, x + fx - rk, fl / 2 * 0.84, fw * 0.8, 2.6)], M['dark'], m=36, center_y=y)
        for k in range(3):   # funnel cap bands
            zz = z + h + fh - 2.0 - k * 1.6
            loft_z('isfb%d' % k, [(zz, x + fx - rk * 0.9, fl / 2 + 0.06, fw + 0.06, 2.6), (zz + 0.18, x + fx - rk * 0.9, fl / 2 + 0.06, fw + 0.06, 2.6)], M['sup'], m=36, center_y=y, cap_top=False, cap_bottom=False)
    mx = x - l * 0.15
    if mast == 'tripod':
        cyl('ism', (mx, y, ztop - 1.0), (mx, y, ztop + 10), 0.3, M['sup'], 10, r1=0.18)
        for sg in (-1, 1):
            cyl('isml%d' % sg, (mx - 2.5, y + sg * 1.6, ztop - 2.0), (mx, y, ztop + 6), 0.16, M['sup'], 8)
        cyl('isy', (mx, y - 2.6, ztop + 7.5), (mx, y + 2.6, ztop + 7.5), 0.07, M['sup'], 6)
        W._radar(G, mx, ztop + 10, radar)
    elif mast == 'lattice':
        for sg in (-1, 1):
            for sx in (-1, 1):
                cyl('islt%d%d' % (sg, sx), (mx + sx * 1.2, y + sg * 1.2, ztop - 1.0), (mx + sx * 0.3, y + sg * 0.3, ztop + 8), 0.08, M['metal'], 5)
            for k in range(3):
                zz = ztop + k * 2.8
                cyl('islx%d%d' % (sg, k), (mx - 1.0 + k * 0.25, y + sg * (1.0 - k * 0.25), zz), (mx + 1.0 - k * 0.25, y - sg * (1.0 - k * 0.25), zz + 2.8), 0.05, M['metal'], 4)
        W._radar(G, mx, ztop + 8, radar)
    elif mast == 'pole':
        cyl('ism', (mx, y, ztop - 1.0), (mx, y, ztop + 7), 0.22, M['sup'], 8)
        cyl('isy', (mx, y - 2.0, ztop + 5.0), (mx, y + 2.0, ztop + 5.0), 0.06, M['sup'], 6)
        W._radar(G, mx, ztop + 7, radar)
    # AA tubs at the island ends on the flight deck edge
    for dx in (l * 0.62, -l * 0.62):
        BB._tub(G, x + dx, y, z, 1.4, 'ist%.0f' % dx, 'aa2')


W.PART['island'] = P_island2

W.PART['kingp'] = lambda G, *a: None
for _c in C.values():
    _c['autoports'] = True
W.SHIPS.update(C)

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    cls, mode, out = args[0], args[1], args[2]
    os.makedirs(out, exist_ok=True)
    ks = list(C) if cls == 'all' else cls.split(',')
    if mode == 'sprites':
        for k in ks:
            W.sprites(k, out)
    else:
        W.side(ks, out)
