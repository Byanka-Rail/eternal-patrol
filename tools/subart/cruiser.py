"""WWII cruisers — each laid out from its own design. Shares hull + parts with warship.py and adds
cruiser parts: multi-gun turrets, barbettes, catapults with floatplanes, cranes, hangars, casemates.
Usage: python3 cruiser.py <CLASS[,CLASS]|all> <sprites|side> <outdir>
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import warship as W
from lib import *
from mathutils import Vector


def P_tur(G, x, n, w=4.0, zb=None, d=None, blen=9.0, l=None, h=2.6, y=0.0):
    """Enclosed turret with n guns (1-3), width w. zb '+' sits on the last block (superfiring barbette)."""
    M, top = G['M'], G['top']
    z = top(x) if zb is None else (G['lt'] if zb == '+' else zb)
    if d is None:
        d = 1 if x > 0 else -1
    l = l or w * 1.45
    cyl('bar%.1f_%.1f' % (x, y), (x, y, z - 0.6), (x, y, z + 0.4), w * 0.52, M['sup'], 28)
    xc = x - d * l * 0.1
    loft_z('tur%.1f_%.1f' % (x, y), [(z + 0.35, xc, l / 2, w / 2, 5.0), (z + h * 0.78, xc, l / 2, w / 2, 5.0), (z + h, xc - d * l * 0.08, l / 2 * 0.84, w / 2 * 0.93, 5.0)], M['sup'], m=36)
    sp = min(1.25, w / (n + 0.6))
    for k in range(n):
        yy = y + (k - (n - 1) / 2) * sp
        cyl('tg%.1f_%d_%.1f' % (x, k, y), (x + d * l * 0.38, yy, z + h * 0.52), (x + d * (l * 0.38 + blen), yy, z + h * 0.58), 0.17 + 0.03 * (blen > 9), M['dark'], 10, r1=0.13)
    G['lt'] = z + h


def P_cat(G, x, L=17.0, ang=0.0, zb=None, plane=True, y=0.0):
    """Trainable catapult with a floatplane. ang in degrees from the centreline (positive to port)."""
    M, top = G['M'], G['top']
    z = top(x) if zb is None else (G['lt'] if zb == '+' else zb)
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a)
    cyl('cpv%.1f' % x, (x, y, z), (x, y, z + 1.0), 1.2, M['metal'], 16)
    p0 = Vector((x - dx * L * 0.45, y - dy * L * 0.45, z + 1.3)); p1 = Vector((x + dx * L * 0.55, y + dy * L * 0.55, z + 1.5))
    o = box('cpr%.1f' % x, ((p0 + p1) / 2), ((p1 - p0).length, 1.0, 0.6), M['metal'])
    o.rotation_euler = (0, 0, a)
    if plane:
        _plane(G, x + dx * 1.0, y + dy * 1.0, z + 2.0, a)


def _plane(G, x, y, z, a=0.0, s=1.0):
    """Float seaplane (Walrus/Seagull/E13A-ish): fuselage, wing, main float, wingtip floats, tail."""
    M = G['M']
    parts = []
    parts.append(loft_x('pf%.1f_%.1f' % (x, y), [(-4.5 * s, 0.5, 0.25, 0.25, 2.2), (-1.0 * s, 0.75, 0.6, 0.55, 2.2), (2.5 * s, 0.75, 0.6, 0.55, 2.2), (4.2 * s, 0.6, 0.35, 0.4, 2.2)], M['sup'], m=16, step=0.4))
    parts.append(box('pw%.1f_%.1f' % (x, y), (0.8 * s, 0, 1.6), (1.8 * s, 13.5 * s, 0.18), M['sup']))
    parts.append(box('pt%.1f_%.1f' % (x, y), (-4.2 * s, 0, 1.1), (0.9 * s, 4.0 * s, 0.12), M['sup']))
    parts.append(box('pv%.1f_%.1f' % (x, y), (-4.3 * s, 0, 1.7), (0.9 * s, 0.12, 1.4), M['sup']))
    parts.append(loft_x('pfl%.1f_%.1f' % (x, y), [(-2.5 * s, -0.9, 0.3, 0.35, 2.2), (0.5 * s, -0.9, 0.42, 0.45, 2.2), (3.2 * s, -0.75, 0.25, 0.3, 2.2)], M['sup'], m=14, step=0.4))
    parts.append(cyl('pst%.1f_%.1f' % (x, y), (0.6 * s, 0, -0.5), (0.6 * s, 0, 0.2), 0.1, M['metal'], 6))
    for sg in (-1, 1):
        parts.append(box('ptf%.1f_%.1f_%d' % (x, y, sg), (0.6 * s, sg * 5.8 * s, 0.9), (1.4 * s, 0.35, 0.3), M['sup']))
    parts.append(cyl('pp%.1f_%.1f' % (x, y), (4.3 * s, 0, 0.6), (4.45 * s, 0, 0.6), 1.1 * s, M['dark'], 12))
    for o in parts:
        o.matrix_world = Matrix_T((x, y, z)) @ Matrix_R(a) @ o.matrix_world


def Matrix_T(v):
    from mathutils import Matrix
    return Matrix.Translation(Vector(v))


def Matrix_R(a):
    from mathutils import Matrix
    return Matrix.Rotation(a, 4, 'Z')


def P_crane(G, x, y, h=7.0, jib=10.0, ang=150.0, zb=None):
    M, top = G['M'], G['top']
    z = top(x) if zb is None else (G['lt'] if zb == '+' else zb)
    cyl('crp%.1f_%.1f' % (x, y), (x, y, z), (x, y, z + h), 0.45, M['sup'], 12)
    a = math.radians(ang)
    tip = (x + math.cos(a) * jib, y + math.sin(a) * jib, z + h * 0.6)
    cyl('crj%.1f_%.1f' % (x, y), (x, y, z + h * 0.35), tip, 0.22, M['metal'], 8, r1=0.12)
    cyl('crw%.1f_%.1f' % (x, y), (x, y, z + h), tip, 0.03, M['dark'], 5)


def P_casemate(G, x, y, zb=None, d=1):
    """Single gun in a hull/deckhouse casemate (Omaha's beam 6-in), shown as a recess with a barrel."""
    M, top = G['M'], G['top']
    z = top(x) - 1.6 if zb is None else (G['lt'] - 1.2 if zb == '+' else zb)
    box('cm%.1f_%.1f' % (x, y), (x, y, z), (2.0, 0.2, 1.4), M['hole'])
    cyl('cmg%.1f_%.1f' % (x, y), (x, y, z), (x + d * 6.0, y + math.copysign(0.4, y), z + 0.15), 0.12, M['dark'], 8)


def P_hangar(G, xa, xb, hw, hh, zb=None):
    M, top = G['M'], G['top']
    W.P_block(G, xa, xb, hw, hh, zb)
    box('hgd%.1f' % xa, (xb + 0.02, 0, G['lt'] - hh * 0.45), (0.05, hw * 1.4, hh * 0.75), M['hole'])


W.PART.update({'tur': P_tur, 'cat': P_cat, 'crane': P_crane, 'casemate': P_casemate, 'hangar': P_hangar,
               'plane': lambda G, x, y, z, a=0.0: _plane(G, x, y, (G['top'](x) + 0.9) if z is None else z, math.radians(a))})

C = {
    # Dido — five twin 5.25in (A, B, Q stepped forward; X, Y aft), two upright evenly sized funnels, tripod fore, pole main
    'DIDO': dict(L=156.0, B=15.4, T=5.0, fb=(4.6, 8.0), sheer_from=20, fc=(-30.0, 2.4), mast=24, snip=0.04,
        parts=[('tur', 62.0, 2, 3.6, None, None, 6.0), ('block', 52.0, 58.0, 2.4, 1.6), ('tur', 55.0, 2, 3.6, '+', None, 6.0),
               ('block', 44.5, 50.5, 2.4, 3.2), ('tur', 47.5, 2, 3.6, '+', None, 6.0),
               ('block', 31.0, 43.0, 5.0, 2.6), ('block', 33.0, 42.5, 4.4, 2.6, '+'), ('block', 35.0, 42.0, 3.4, 2.4, '+', 'sup', True),
               ('wings', 41.0, 12.0, '+'), ('director', 38.0, '+'), ('tripod', 31.5, 24.0, None, 2.4, 3.0, 'lantern'),
               ('funnel', 20.0, 0, 17.5, 2.6, 2.0, 0.8, True), ('funnel', 4.0, 0, 17.5, 2.6, 2.0, 0.8, True),
               ('block', -2.0, 26.0, 4.0, 2.6), ('gun', 12.0, 'pompom', '+', None, 3.0), ('gun', 12.0, 'pompom', '+', None, -3.0),
               ('tubes', -8.0, 3, None, 5.6, 6.0), ('tubes', -8.0, 3, None, -5.6, 6.0),
               ('pole', -16.0, 21.0, None, 0.6, True), ('block', -30.0, -18.0, 4.0, 2.4), ('director', -24.0, '+'),
               ('block', -43.5, -37.5, 2.4, 1.6), ('tur', -40.5, 2, 3.6, '+', -1, 6.0), ('tur', -49.0, 2, 3.6, None, -1, 6.0),
               ('boat', 12.0, None, 5.8, 1.1), ('rail', -77.0, -30.5)]),
    # County — very high flush freeboard, three tall thin funnels, four twin 8in, tripods fore and main, catapult + crane amidships
    'COUNTY': dict(L=192.9, B=20.8, T=6.3, fb=(7.6, 10.2), sheer_from=40, fc=(None, 0), mast=28,
        parts=[('tur', 70.0, 2, 5.2, None, None, 10.0, None, 3.0), ('block', 59.5, 65.5, 2.8, 2.2), ('tur', 62.5, 2, 5.2, '+', None, 10.0, None, 3.0),
               ('block', 42.0, 57.0, 5.6, 3.0), ('block', 44.0, 56.0, 4.6, 2.6, '+'), ('block', 46.0, 55.0, 3.8, 2.4, '+', 'sup', True),
               ('wings', 54.0, 14.0, '+'), ('director', 50.5, '+'), ('tripod', 41.0, 28.0, None, 2.4, 3.4, 'yard'),
               ('funnel', 30.0, 0, 26.5, 2.2, 1.9, 0.4), ('funnel', 18.0, 0, 26.5, 2.2, 1.9, 0.4), ('funnel', 6.0, 0, 26.5, 2.2, 1.9, 0.4),
               ('block', -16.0, 36.0, 6.0, 2.6), ('gun', 24.0, 'twin_open', '+', None, 5.0), ('gun', 24.0, 'twin_open', '+', None, -5.0),
               ('gun', 12.0, 'twin_open', '+', None, 5.0), ('gun', 12.0, 'twin_open', '+', None, -5.0), ('gun', 0.0, 'pompom', '+', None, 4.0), ('gun', 0.0, 'pompom', '+', None, -4.0),
               ('cat', -10.0, 16.0, 0.0, '+'), ('crane', -6.0, 5.0, 9.0, 12.0, 200.0, '+'),
               ('tripod', -24.0, 25.0, None, 2.2, 3.0), ('block', -36.0, -26.0, 4.0, 2.4), ('director', -31.0, '+'),
               ('block', -51.5, -45.5, 2.8, 2.2), ('tur', -48.5, 2, 5.2, '+', -1, 10.0, None, 3.0), ('tur', -58.0, 2, 5.2, None, -1, 10.0, None, 3.0),
               ('boat', 18.0, 13.0, 7.2, 1.2), ('rail', -96.0, 40.0)]),
    # Crown Colony (Fiji) — four triple 6in, two raked funnels, tripods, hangar + cross-deck catapult abaft the fore funnel
    'CROWN': dict(L=169.3, B=18.9, T=6.0, fb=(5.0, 8.0), sheer_from=25, fc=(-38.0, 2.4), mast=26, snip=0.04,
        parts=[('tur', 62.0, 3, 5.0, None, None, 8.0), ('block', 51.5, 57.5, 2.6, 2.0), ('tur', 54.5, 3, 5.0, '+', None, 8.0),
               ('block', 36.0, 49.0, 5.0, 2.8), ('block', 38.0, 48.5, 4.2, 2.6, '+'), ('block', 40.0, 48.0, 3.4, 2.4, '+', 'sup', True),
               ('wings', 47.0, 12.6, '+'), ('director', 43.5, '+'), ('tripod', 36.0, 26.0, None, 2.4, 3.2, 'yard'),
               ('funnel', 26.0, 0, 20.0, 2.8, 2.0, 2.4, True), ('hangar', 6.0, 20.0, 6.2, 4.6), ('cat', 13.0, 16.0, 90.0, '+'),
               ('funnel', 0.0, 0, 20.0, 2.8, 2.0, 2.4, True), ('crane', 10.0, 7.0, 7.0, 10.0, 160.0, '+'), ('crane', 10.0, -7.0, 7.0, 10.0, 200.0, '+'),
               ('block', -24.0, -6.0, 5.4, 2.6), ('gun', -10.0, 'twin_open', '+', None, 4.4), ('gun', -10.0, 'twin_open', '+', None, -4.4),
               ('tripod', -18.0, 23.0, '+', 2.0, 2.6), ('block', -36.0, -26.0, 4.0, 2.4), ('director', -30.5, '+'),
               ('block', -49.5, -43.5, 2.6, 2.0), ('tur', -46.5, 3, 5.0, '+', -1, 8.0), ('tur', -56.0, 3, 5.0, None, -1, 8.0),
               ('boat', 14.0, 12.4, 7.6, 1.1), ('rail', -84.0, -38.5)]),
    # Leander — one big trunked funnel, four twin 6in, tripod fore, catapult between funnel and mainmast
    'LEANDER': dict(L=169.0, B=17.3, T=5.8, fb=(4.8, 8.0), sheer_from=25, fc=(-36.0, 2.4), mast=25, snip=0.03,
        parts=[('tur', 62.0, 2, 4.6, None, None, 8.0), ('block', 51.5, 57.5, 2.6, 2.0), ('tur', 54.5, 2, 4.6, '+', None, 8.0),
               ('block', 36.0, 49.0, 4.8, 2.8), ('block', 38.0, 48.5, 4.0, 2.6, '+'), ('block', 40.0, 48.0, 3.2, 2.4, '+', 'sup', True),
               ('wings', 47.0, 12.0, '+'), ('director', 43.5, '+'), ('tripod', 35.5, 25.0, None, 2.4, 3.2, 'yard'),
               ('funnel', 18.0, 0, 21.0, 4.6, 2.4, 1.4, True), ('block', 6.0, 30.0, 4.0, 2.6),
               ('gun', 26.0, 'twin_open', '+', None, 4.0), ('gun', 26.0, 'twin_open', '+', None, -4.0),
               ('cat', -4.0, 16.0, 0.0), ('crane', 2.0, -5.0, 8.0, 11.0, 210.0),
               ('pole', -16.0, 22.0, None, 1.0, True), ('block', -34.0, -24.0, 3.8, 2.4), ('director', -29.0, '+'),
               ('block', -49.5, -43.5, 2.6, 2.0), ('tur', -46.5, 2, 4.6, '+', -1, 8.0), ('tur', -56.0, 2, 4.6, None, -1, 8.0),
               ('boat', 10.0, 10.0, 6.8, 1.1), ('rail', -84.0, -36.5)]),
    # Condottieri (Duca d'Aosta) — four twin 152mm, two funnels well apart, round tower bridge, catapult amidships
    'CONDOT': dict(L=182.8, B=17.5, T=6.5, fb=(4.6, 7.6), sheer_from=25, fc=(-20.0, 2.0), mast=25, hull_col=(112, 114, 116),
        parts=[('tur', 70.0, 2, 4.8, None, None, 8.4), ('block', 59.5, 65.5, 2.6, 2.0), ('tur', 62.5, 2, 4.8, '+', None, 8.4),
               ('block', 45.0, 57.0, 4.8, 2.8, None, 'sup', False), ('block', 47.0, 56.0, 3.6, 3.0, '+', 'sup', False), ('block', 48.5, 55.0, 2.8, 2.6, '+', 'sup', True),
               ('director', 51.5, '+'), ('tripod', 46.0, 25.0, None, 2.0, 2.8),
               ('funnel', 34.0, 0, 19.0, 2.6, 1.8, 1.0, True), ('cat', 14.0, 16.0, 0.0), ('crane', 20.0, 5.0, 7.0, 10.0, 150.0),
               ('funnel', -2.0, 0, 18.0, 2.6, 1.8, 1.0, True), ('block', -14.0, 8.0, 4.4, 2.4),
               ('gun', -6.0, 'twin_open', '+', None, 4.0), ('gun', -6.0, 'twin_open', '+', None, -4.0), ('tubes', 24.0, 2, None, 6.0, 6.0), ('tubes', 24.0, 2, None, -6.0, 6.0),
               ('pole', -22.0, 21.0, None, 0.6, True), ('block', -40.0, -30.0, 3.8, 2.4), ('director', -35.0, '+'),
               ('block', -53.5, -47.5, 2.6, 2.0), ('tur', -50.5, 2, 4.8, '+', -1, 8.4), ('tur', -60.0, 2, 4.8, None, -1, 8.4),
               ('boat', 26.0, 10.0, 6.8, 1.1), ('rail', -91.0, -20.5)]),
    # Zara — catapult on the forecastle ahead of A turret, tall tower bridge, two funnels, four twin 203mm
    'ZARA': dict(L=182.8, B=20.6, T=7.2, fb=(5.0, 8.4), sheer_from=25, fc=(-30.0, 2.4), mast=29, hull_col=(112, 114, 116),
        parts=[('cat', 80.0, 16.0, 0.0), ('tur', 64.0, 2, 5.4, None, None, 9.6, None, 3.0), ('block', 53.0, 59.0, 2.8, 2.2), ('tur', 56.0, 2, 5.4, '+', None, 9.6, None, 3.0),
               ('block', 38.0, 51.0, 5.4, 3.0, None, 'sup', False), ('block', 40.0, 50.0, 4.4, 3.0, '+', 'sup', False), ('block', 41.5, 49.0, 3.6, 3.0, '+', 'sup', False),
               ('block', 43.0, 48.5, 2.8, 2.6, '+', 'sup', True), ('director', 46.0, '+'), ('pole', 44.0, 30.0, '+', 0.4, True),
               ('funnel', 26.0, 0, 20.5, 2.6, 2.0, 1.0, True), ('funnel', 8.0, 0, 20.0, 2.6, 2.0, 1.0, True),
               ('block', -6.0, 22.0, 5.4, 2.6), ('gun', 16.0, 'twin_open', '+', None, 5.0), ('gun', 16.0, 'twin_open', '+', None, -5.0),
               ('gun', 0.0, 'twin_open', '+', None, 5.0), ('gun', 0.0, 'twin_open', '+', None, -5.0),
               ('crane', 74.0, 4.0, 6.0, 9.0, 200.0), ('pole', -14.0, 22.0, None, 0.6, True),
               ('block', -32.0, -22.0, 4.0, 2.4), ('director', -27.0, '+'),
               ('block', -45.5, -39.5, 2.8, 2.2), ('tur', -42.5, 2, 5.4, '+', -1, 9.6, None, 3.0), ('tur', -52.0, 2, 5.4, None, -1, 9.6, None, 3.0),
               ('boat', 14.0, 12.0, 8.0, 1.1), ('rail', -91.0, -30.5)]),
    # Agano — sleek, single trunked funnel, twin 15cm (two forward, one aft), catapult amidships, quad tubes
    'AGANO': dict(L=174.1, B=15.2, T=5.6, fb=(4.4, 8.0), sheer_from=30, fc=(-10.0, 2.2), mast=25, snip=0.12, hull_col=(94, 100, 104),
        parts=[('tur', 62.0, 2, 4.4, None, None, 7.6), ('block', 52.0, 58.0, 2.4, 2.0), ('tur', 55.0, 2, 4.4, '+', None, 7.6),
               ('block', 38.0, 49.0, 4.0, 2.8), ('block', 39.0, 48.8, 3.6, 2.6, '+'), ('block', 39.5, 48.6, 3.2, 2.4, '+', 'sup', True),
               ('wings', 47.6, 10.4, '+'), ('director', 44.0, '+'), ('tripod', 36.0, 25.0, None, 2.0, 2.8, 'yard'),
               ('funnel', 22.0, 0, 18.0, 3.4, 2.2, 2.6, True), ('tubes', 6.0, 4, None, 0.0, 8.4, True),
               ('cat', -10.0, 18.0, 0.0), ('crane', -2.0, 4.0, 7.0, 11.0, 200.0), ('pole', -22.0, 21.0, None, 1.0, True),
               ('block', -40.0, -32.0, 3.6, 2.4), ('director', -36.0, '+'),
               ('block', -51.5, -45.5, 2.4, 2.0), ('tur', -48.5, 2, 4.4, '+', -1, 7.6), ('boat', 10.0, 10.0, 6.0, 1.0), ('rail', -87.0, -10.5)]),
    # Myoko — pagoda tower bridge, five twin 20cm (3 forward, pyramid), fore funnel large and raked/trunked, aft smaller, tripod main
    'MYOKO': dict(L=203.8, B=19.0, T=6.4, fb=(4.8, 9.0), sheer_from=20, fc=(-20.0, 2.6), mast=30, snip=0.14, hull_col=(94, 100, 104),
        parts=[('tur', 80.0, 2, 5.0, None, None, 9.6), ('block', 69.0, 75.0, 2.8, 2.2), ('tur', 72.0, 2, 5.0, '+', None, 9.6), ('tur', 63.0, 2, 5.0, None, None, 9.6),
               ('block', 44.0, 58.0, 5.4, 3.0), ('block', 44.5, 58.0, 5.0, 2.8, '+'), ('block', 45.5, 57.6, 4.6, 2.8, '+'), ('block', 46.5, 57.2, 4.2, 2.6, '+'),
               ('block', 47.5, 56.8, 3.8, 2.4, '+', 'sup', True), ('director', 52.0, '+'), ('pole', 50.0, 30.0, '+', 0.3, True, 'yard'),
               ('funnel', 34.0, 0, 21.0, 4.0, 2.4, 3.4, True), ('funnel', 16.0, 0, 18.5, 2.6, 1.8, 2.0, True),
               ('block', 0.0, 28.0, 5.4, 2.6), ('gun', 22.0, 'twin_open', '+', None, 5.0), ('gun', 22.0, 'twin_open', '+', None, -5.0),
               ('gun', 8.0, 'twin_open', '+', None, 5.0), ('gun', 8.0, 'twin_open', '+', None, -5.0),
               ('cat', -6.0, 18.0, 30.0, None, True, 5.0), ('cat', -6.0, 18.0, -30.0, None, True, -5.0), ('crane', -16.0, 0.0, 9.0, 12.0, 180.0),
               ('tripod', -22.0, 26.0, None, 2.2, 3.0), ('block', -40.0, -30.0, 3.8, 2.4), ('director', -35.0, '+'),
               ('block', -53.5, -47.5, 2.8, 2.2), ('tur', -50.5, 2, 5.0, '+', -1, 9.6), ('tur', -60.0, 2, 5.0, None, -1, 9.6),
               ('tubes', 4.0, 4, None, 6.6, 8.0, True), ('tubes', 4.0, 4, None, -6.6, 8.0, True), ('boat', 18.0, 12.0, 8.0, 1.1), ('rail', -101.0, -20.5)]),
    # Tone — all four twin 20cm turrets forward, whole after deck for floatplanes, single trunked funnel, tower bridge
    'TONE': dict(L=201.6, B=19.4, T=6.2, fb=(4.4, 9.0), sheer_from=20, fc=(-30.0, 2.6), mast=30, snip=0.14, hull_col=(94, 100, 104),
        parts=[('tur', 86.0, 2, 5.0, None, None, 9.6), ('block', 75.0, 81.0, 2.8, 2.2), ('tur', 78.0, 2, 5.0, '+', None, 9.6),
               ('tur', 68.0, 2, 5.0, None, None, 9.6), ('block', 56.0, 62.0, 2.8, 2.2), ('tur', 59.0, 2, 5.0, '+', None, 9.6),
               ('block', 36.0, 51.0, 5.4, 3.0), ('block', 36.5, 51.0, 5.0, 2.8, '+'), ('block', 37.5, 50.6, 4.6, 2.8, '+'),
               ('block', 38.5, 50.2, 4.0, 2.4, '+', 'sup', True), ('director', 45.0, '+'), ('pole', 42.0, 30.0, '+', 0.3, True, 'yard'),
               ('funnel', 22.0, 0, 20.0, 4.2, 2.6, 3.6, True), ('block', 2.0, 30.0, 5.4, 2.6),
               ('gun', 20.0, 'twin_open', '+', None, 5.0), ('gun', 20.0, 'twin_open', '+', None, -5.0), ('gun', 8.0, 'twin_open', '+', None, 5.0), ('gun', 8.0, 'twin_open', '+', None, -5.0),
               ('tripod', -8.0, 26.0, None, 2.2, 3.0), ('cat', -16.0, 18.0, 25.0, None, True, 5.5), ('cat', -16.0, 18.0, -25.0, None, True, -5.5),
               ('plane', -40.0, 4.5, None, 0.0), ('plane', -40.0, -4.5, None, 0.0), ('plane', -62.0, 0.0, None, 0.0),
               ('crane', -74.0, 0.0, 8.0, 11.0, 0.0), ('tubes', 10.0, 3, None, 7.2, 8.0, True), ('tubes', 10.0, 3, None, -7.2, 8.0, True),
               ('boat', 22.0, 11.0, 8.0, 1.1), ('rail', -100.0, -30.5)]),
    # Omaha — four tall thin funnels, twin 6in turrets fore and aft, beam casemates, tall pole masts, catapults amidships
    'OMAHA': dict(L=169.3, B=16.9, T=6.1, fb=(5.0, 8.2), sheer_from=25, fc=(-38.0, 2.4), mast=25, hull_col=(96, 104, 114),
        parts=[('tur', 64.0, 2, 4.4, None, None, 7.6), ('block', 44.0, 56.0, 4.4, 2.8), ('block', 46.0, 55.0, 3.6, 2.6, '+', 'sup', True),
               ('wings', 54.0, 11.0, '+'), ('director', 50.0, '+'), ('tripod', 44.0, 25.0, None, 2.0, 3.0, 'sc'),
               ('funnel', 32.0, 0, 21.0, 1.5, 1.3, 0.5), ('funnel', 22.0, 0, 21.0, 1.5, 1.3, 0.5), ('funnel', 12.0, 0, 21.0, 1.5, 1.3, 0.5), ('funnel', 2.0, 0, 21.0, 1.5, 1.3, 0.5),
               ('casemate', 50.0, 8.2, None, 1), ('casemate', 50.0, -8.2, None, 1), ('casemate', -44.0, 8.2, None, -1), ('casemate', -44.0, -8.2, None, -1),
               ('cat', -8.0, 16.0, 30.0, None, True, 5.5), ('cat', -8.0, 16.0, -30.0, None, True, -5.5), ('crane', -16.0, 0.0, 8.0, 10.0, 180.0),
               ('block', -24.0, -16.0, 3.6, 2.6), ('tripod', -20.0, 23.0, '+', 2.0, 2.6), ('block', -40.0, -30.0, 3.6, 2.4),
               ('tur', -52.0, 2, 4.4, None, -1, 7.6), ('gun', 28.0, 'open', None, None, 6.0), ('gun', 28.0, 'open', None, None, -6.0),
               ('boat', 18.0, 11.0, 7.0, 1.0), ('rail', -84.0, -38.5)]),
    # New Orleans — triple 8in (2 fwd, 1 aft), two funnels close together, tower bridge, hangar + catapults amidships
    'NEWORL': dict(L=179.2, B=18.8, T=6.9, fb=(5.0, 8.2), sheer_from=25, fc=(-30.0, 2.4), mast=29, hull_col=(84, 92, 102), snip=0.04,
        parts=[('tur', 62.0, 3, 5.6, None, None, 9.6, None, 3.0), ('block', 51.5, 57.5, 3.0, 2.4), ('tur', 54.5, 3, 5.6, '+', None, 9.6, None, 3.0),
               ('block', 34.0, 49.0, 5.6, 3.0), ('block', 36.0, 48.5, 4.6, 2.8, '+'), ('block', 38.0, 48.0, 3.8, 2.6, '+', 'sup', True),
               ('wings', 47.0, 14.0, '+'), ('director', 43.0, '+'), ('tripod', 35.0, 29.0, '+', 2.2, 3.0, 'sc'),
               ('funnel', 24.0, 0, 20.0, 2.6, 2.0, 0.6, True), ('funnel', 14.0, 0, 20.0, 2.6, 2.0, 0.6, True),
               ('block', 2.0, 30.0, 5.4, 2.6), ('gun', 24.0, 'turret', '+', None, 6.0), ('gun', 24.0, 'turret', '+', None, -6.0), ('gun', 10.0, 'turret', '+', None, 6.0), ('gun', 10.0, 'turret', '+', None, -6.0),
               ('hangar', -14.0, 2.0, 6.4, 5.0), ('cat', -6.0, 16.0, 25.0, '+', True, 5.0), ('cat', -6.0, 16.0, -25.0, '+', True, -5.0),
               ('crane', -16.0, 6.0, 8.0, 11.0, 150.0), ('pole', -22.0, 25.0, None, 0.8, True), ('block', -36.0, -26.0, 4.0, 2.4), ('director', -31.0, '+'),
               ('tur', -46.0, 3, 5.6, None, -1, 9.6, None, 3.0), ('boat', 18.0, 13.0, 7.6, 1.1), ('rail', -89.0, -30.5)]),
    # Brooklyn — five triple 6in (3 forward, 2 aft), transom stern hangar with cranes and catapults on the fantail
    'BROOKLYN': dict(L=185.4, B=18.6, T=6.9, fb=(4.8, 8.4), sheer_from=25, fc=(-30.0, 2.4), mast=26, hull_col=(84, 92, 102), snip=0.04,
        parts=[('tur', 70.0, 3, 5.0, None, None, 8.0), ('block', 59.5, 65.5, 2.8, 2.2), ('tur', 62.5, 3, 5.0, '+', None, 8.0),
               ('block', 50.0, 56.0, 2.8, 4.0), ('tur', 53.0, 3, 5.0, '+', None, 8.0),
               ('block', 34.0, 48.0, 5.6, 3.0), ('block', 36.0, 47.5, 4.6, 2.8, '+'), ('block', 38.0, 47.0, 3.8, 2.6, '+', 'sup', True),
               ('wings', 46.0, 14.0, '+'), ('director', 42.0, '+'), ('tripod', 33.0, 26.0, '+', 2.2, 3.0, 'sc'),
               ('funnel', 22.0, 0, 20.0, 2.6, 2.0, 0.4, True), ('funnel', 8.0, 0, 20.0, 2.6, 2.0, 0.4, True),
               ('block', -6.0, 28.0, 5.4, 2.6), ('gun', 20.0, 'turret', '+', None, 6.0), ('gun', 20.0, 'turret', '+', None, -6.0), ('gun', 2.0, 'turret', '+', None, 6.0), ('gun', 2.0, 'turret', '+', None, -6.0),
               ('pole', -12.0, 23.0, None, 0.8, True), ('block', -26.0, -16.0, 4.0, 2.4), ('director', -21.0, '+'),
               ('block', -41.5, -35.5, 2.8, 2.2), ('tur', -38.5, 3, 5.0, '+', -1, 8.0), ('tur', -48.0, 3, 5.0, None, -1, 8.0),
               ('cat', -72.0, 14.0, 20.0, None, True, 5.0), ('cat', -72.0, 14.0, -20.0, None, True, -5.0), ('crane', -86.0, 0.0, 9.0, 10.0, 0.0),
               ('boat', 12.0, 13.0, 7.6, 1.1), ('rail', -92.0, -30.5)]),
    # Pensacola — twin + triple 8in at each end (triple superfiring), very tall tripods fore and main, two funnels
    'PENSA': dict(L=178.5, B=19.9, T=5.9, fb=(5.0, 8.2), sheer_from=25, fc=(-30.0, 2.4), mast=29, hull_col=(84, 92, 102),
        parts=[('tur', 62.0, 2, 5.0, None, None, 9.6), ('block', 51.5, 57.5, 3.0, 2.4), ('tur', 54.5, 3, 5.6, '+', None, 9.6, None, 3.0),
               ('block', 36.0, 49.0, 5.4, 3.0), ('block', 38.0, 48.5, 4.4, 2.6, '+', 'sup', True),
               ('wings', 47.5, 13.0, '+'), ('tripod', 38.0, 34.0, None, 2.6, 3.6, 'sc'), ('director', 38.0, 27.5),
               ('funnel', 24.0, 0, 19.0, 2.6, 2.0, 0.6, True), ('funnel', 10.0, 0, 19.0, 2.6, 2.0, 0.6, True),
               ('block', -2.0, 30.0, 5.4, 2.6), ('gun', 20.0, 'turret', '+', None, 6.0), ('gun', 20.0, 'turret', '+', None, -6.0), ('gun', 4.0, 'turret', '+', None, 6.0), ('gun', 4.0, 'turret', '+', None, -6.0),
               ('cat', -8.0, 16.0, 25.0, None, True, 5.5), ('cat', -8.0, 16.0, -25.0, None, True, -5.5), ('crane', -16.0, 0.0, 8.0, 11.0, 180.0),
               ('tripod', -24.0, 31.0, None, 2.4, 3.2), ('director', -24.0, 24.5),
               ('block', -40.5, -34.5, 3.0, 2.4), ('tur', -37.5, 3, 5.6, '+', -1, 9.6, None, 3.0), ('tur', -47.0, 2, 5.0, None, -1, 9.6),
               ('boat', 16.0, 12.0, 7.6, 1.1), ('rail', -89.0, -30.5)]),
}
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
