"""WWII battleships — each laid out from its own design (Blender, bpy). Shares hull + parts with warship.py / cruiser.py
and adds: cage (lattice) masts, pagoda masts, round tower bridges, big rangefinders.
Usage: python3 battleship.py <CLASS[,CLASS]|all> <sprites|side> <outdir>
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import warship as W
import cruiser as CR
from lib import *
from mathutils import Vector


def P_cage(G, x, ztop, zb=None, r0=3.2, r1=1.6, n=14):
    """US lattice 'cage' mast: two rings of crossed steel tubes forming a hyperboloid, with a fire-control top."""
    M, top = G['M'], G['top']
    z0 = top(x) if zb in (None, '+') else zb
    zt = ztop - 3.0
    for k in range(n):
        a0 = 2 * math.pi * k / n
        for tw in (0.9, -0.9):
            a1 = a0 + tw
            cyl('cg%.1f_%d_%.1f' % (x, k, tw), (x + r0 * math.cos(a0), r0 * math.sin(a0), z0), (x + r1 * math.cos(a1), r1 * math.sin(a1), zt), 0.07, M['metal'], 5)
    for zz, rr in ((z0 + (zt - z0) * 0.33, r0 * 0.82), (z0 + (zt - z0) * 0.66, r0 * 0.62)):
        loft_z('cgr%.1f_%.1f' % (x, zz), [(zz, x, rr, rr, 2.0), (zz + 0.12, x, rr, rr, 2.0)], M['metal'], m=24, cap_top=False, cap_bottom=False)
    loft_z('cgt%.1f' % x, [(zt, x, 2.4, 2.4, 2.6), (zt + 2.2, x, 2.4, 2.4, 2.6), (zt + 2.4, x, 2.0, 2.0, 2.6)], M['sup'], m=24)
    cyl('cgp%.1f' % x, (x, 0, zt + 2.4), (x, 0, ztop + 1.5), 0.16, M['sup'], 8)


def P_pagoda(G, x, ztop, zb=None, levels=7, w0=6.0, w1=2.6, l0=9.0, l1=4.0):
    """Japanese pagoda foremast: a tripod core wrapped in stacked platforms and bridges, wider below."""
    M, top = G['M'], G['top']
    z0 = top(x) if zb in (None, '+') else zb
    W.P_tripod(G, x - 1.0, ztop, z0, 2.4, 3.6, None, False)
    h = (ztop - 4.0 - z0) / levels
    for k in range(levels):
        t = k / (levels - 1)
        ww = w0 + (w1 - w0) * t; ll = l0 + (l1 - l0) * t
        zk = z0 + k * h
        if k % 2 == 0:
            box('pg%.1f_%d' % (x, k), (x, 0, zk + h * 0.5), (ll, ww * 2, h * 0.9), M['sup'])
        else:
            box('pgp%.1f_%d' % (x, k), (x + 0.4, 0, zk + h * 0.85), (ll + 1.6, ww * 2 + 1.4, 0.2), M['sup'])
            box('pgw%.1f_%d' % (x, k), (x + ll / 2 + 0.3, 0, zk + h * 0.5), (0.05, ww * 1.6, h * 0.35), M['glass'])
    box('pgrf%.1f' % x, (x, 0, ztop - 3.2), (2.2, 9.0, 1.1), M['sup'])
    loft_z('pgd%.1f' % x, [(ztop - 2.6, x, 1.8, 1.8, 2.4), (ztop - 1.2, x, 1.8, 1.8, 2.4)], M['sup'], m=20)


def P_tower(G, x, z1, zb=None, l=9.0, w=6.0, levels=4, round_=0.8, rf=10.0):
    """Tower bridge: tapering stack of decks with window bands, crowned by a rangefinder arm."""
    M, top = G['M'], G['top']
    z0 = top(x) if zb is None else (G['lt'] if zb == '+' else zb)
    hh = (z1 - z0) / levels
    n = 2.0 + 6.0 * (1 - round_)
    if round_ > 0.3:
        # one continuous rounded tower (no stacked "tyres"), with thin deck rings and a dark window band per level
        nn = max(3.6, 2.0 + 6.0 * (1 - round_))
        st = []
        for k in range(levels + 1):
            t = k / levels; ll = l * (1 - 0.22 * t); ww = w * (1 - 0.18 * t)
            st.append((z0 + k * hh, x + (l - ll) / 2, ll / 2, ww, nn))
        loft_z('twr%.1f' % x, st, M['sup'], m=40)
        for k in range(1, levels + 1):
            zk, xc, a_, b_, n_ = st[k]
            loft_z('twrl%.1f_%d' % (x, k), [(zk - 0.12, xc, a_ + 0.25, b_ + 0.25, n_), (zk, xc, a_ + 0.25, b_ + 0.25, n_)], M['sup'], m=40)
            zw = zk - hh * 0.45
            loft_z('twrw%.1f_%d' % (x, k), [(zw, xc + 0.02, a_ + 0.03, b_ + 0.03, n_), (zw + hh * 0.22, xc + 0.02, a_ + 0.03, b_ + 0.03, n_)], M['glass'], m=40, cap_top=False, cap_bottom=False)
    else:
      for k in range(levels):
        t = k / max(1, levels - 1); ll = l * (1 - 0.18 * t); ww = w * (1 - 0.14 * t); zk = z0 + k * hh
        xc = x + (l - ll) / 2            # fronts in one plane; only the back steps in
        box('tw%.1f_%d' % (x, k), (xc, 0, zk + hh / 2), (ll, ww * 2, hh), M['sup'])
        box('twl%.1f_%d' % (x, k), (xc, 0, zk + hh - 0.06), (ll + 0.3, ww * 2 + 0.3, 0.12), M['sup'])
        box('tww%.1f_%d' % (x, k), (xc + ll / 2 + 0.02, 0, zk + hh * 0.6), (0.05, ww * 1.4, hh * 0.25), M['glass'])
    loft_z('twd%.1f' % x, [(z1, x, 2.2, 2.2, 2.4), (z1 + 2.0, x, 2.2, 2.2, 2.4), (z1 + 2.3, x, 1.9, 1.9, 2.4)], M['sup'], m=24)
    cyl('twrf%.1f' % x, (x, -rf / 2, z1 + 1.4), (x, rf / 2, z1 + 1.4), 0.5, M['sup'], 12)
    G['lt'] = z1 + 2.3


W.PART.update({'cage': P_cage, 'pagoda': P_pagoda, 'tower': P_tower})

# ───────────── detailed superstructure (v6.83) ─────────────
def _rail_ring(G, xc, z, a, b, name, front_only=False, step=1.1):
    """Railing round a rectangular platform edge (half sizes a along x, b along y)."""
    M = G['M']
    pts = [(xc + a, -b), (xc + a, b), (xc - a, b), (xc - a, -b), (xc + a, -b)]
    segs = pts[:2] if front_only else pts
    for i in range(len(segs) - 1):
        (x0, y0), (x1, y1) = segs[i], segs[i + 1]
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / step))
        cyl('%sr%d' % (name, i), (x0, y0, z + 1.0), (x1, y1, z + 1.0), 0.03, M['sup'], 4, smooth=False)
        for k in range(n + 1):
            t = k / n
            cyl('%sp%d_%d' % (name, i, k), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z + 1.0), 0.025, M['sup'], 4, smooth=False)


def _plat(G, xc, z, a, b, name, rail=True):
    box(name, (xc, 0, z - 0.08), (a * 2, b * 2, 0.16), G['M']['sup'])
    if rail:
        _rail_ring(G, xc, z, a, b, name)


def _dirbox(G, x, y, z, s=1.0, rf=4.0, name='d'):
    """Fire-control director: squat housing with a rangefinder bar across it."""
    M = G['M']
    loft_z(name + 'h', [(z, x, 1.3 * s, 1.1 * s, 3.0), (z + 1.4 * s, x, 1.3 * s, 1.1 * s, 3.0), (z + 1.7 * s, x - 0.2 * s, 1.0 * s, 0.9 * s, 3.0)], M['sup'], m=24, center_y=y)
    cyl(name + 'rf', (x - 0.1, y - rf / 2, z + 1.05 * s), (x - 0.1, y + rf / 2, z + 1.05 * s), 0.22 * s, M['sup'], 10)
    for sg in (-1, 1):
        disc(name + 'e%d' % sg, (x - 0.1, y + sg * rf / 2, z + 1.05 * s), 0.25 * s, (0, 1, 0), M['dark'], 0.05, 10)


def _sl(G, x, y, z, name):
    M = G['M']
    cyl(name + 'b', (x, y, z), (x, y, z + 0.5), 0.35, M['sup'], 8)
    cyl(name, (x - 0.5, y, z + 1.0), (x + 0.5, y, z + 1.0), 0.55, M['metal'], 14)
    disc(name + 'g', (x + 0.52, y, z + 1.0), 0.5, (1, 0, 0), M['glass'], 0.04, 14)


def _tub(G, x, y, z, r, name, kind='aa'):
    M = G['M']
    loft_z(name, [(z, x, r, r, 2.0), (z + 1.0, x, r, r, 2.0), (z + 1.0, x, r * 0.92, r * 0.92, 2.0), (z + 0.3, x, r * 0.92, r * 0.92, 2.0)], M['sup'], m=20, center_y=y)
    for yy in ((-0.3, 0.3) if kind == 'aa2' else (0.0,)):
        cyl(name + 'g%.1f' % yy, (x, y + yy, z + 0.9), (x + 1.6, y + yy, z + 1.7), 0.06, M['dark'], 6)


def P_tower2(G, x, z1, zb=None, l=10.0, w=6.0, style='brit', span=None, back_legs=True):
    """Detailed tower bridge. Every level is different: enclosed decks with portholes, an AA/searchlight platform,
    the navigating bridge with wings and windscreen, the admiral's/compass platform, then the main director."""
    M, top, HW = G['M'], G['top'], G['HW']
    z0 = top(x) if zb is None else (G['lt'] if zb == '+' else zb)
    H = z1 - z0; n = max(4, int(round(H / 2.7))); hh = H / n
    span = span or HW(x) * 1.55
    rnd_ = 0.0 if style in ('brit', 'us') else 0.7
    nn = 2.0 + 6.0 * (1 - rnd_) if rnd_ else None
    front = x + l / 2
    # exposed tripod / pole legs behind the tower
    if back_legs:
        for sg in (-1, 1):
            cyl('tlg%.1f_%d' % (x, sg), (x - l / 2 - 3.0, sg * w * 0.9, z0), (x - l * 0.15, sg * 0.4, z1 + 2.0), 0.35, M['sup'], 10)
        cyl('tlc%.1f' % x, (x - l * 0.1, 0, z0), (x - l * 0.1, 0, z1 + 6.0), 0.55, M['sup'], 12, r1=0.3)
    bridge_k = int(n * 0.62)
    for k in range(n):
        t = k / max(1, n - 1)
        ll = l * (1 - 0.30 * t); ww = w * (1 - 0.28 * t); xc = front - ll / 2; zk = z0 + k * hh
        if k == n - 1 and style == 'jp':
            ll *= 0.8; xc = front - ll / 2
        nm = 'T%.1f_%d' % (x, k)
        if nn:
            loft_z(nm, [(zk, xc, ll / 2, ww, nn), (zk + hh * 0.92, xc, ll / 2, ww, nn)], M['sup'], m=36)
        else:
            box(nm, (xc, 0, zk + hh * 0.46), (ll, ww * 2, hh * 0.92), M['sup'])
        # deck at the top of each level: a little wider than the house, sometimes a full platform
        if k == bridge_k:
            # navigating bridge: wide window band, wings out to near the ship's side, windscreen
            box(nm + 'wb', (front - ll * 0.05 + 0.02 - (l - ll) * 0, 0, zk + hh * 0.6), (ll * 0.1 + 0.05, ww * 1.85, hh * 0.32), M['glass'])
            box(nm + 'wf', (xc + ll / 2 + 0.03, 0, zk + hh * 0.6), (0.06, ww * 1.85, hh * 0.32), M['glass'])
            box(nm + 'wg', (xc + ll * 0.25, 0, zk + hh * 0.92), (ll * 0.5, span, 0.18), M['sup'])
            for sg in (-1, 1):
                box(nm + 'wc%d' % sg, (xc + ll * 0.25, sg * (span / 2 - 0.08), zk + hh * 0.92 + 0.55), (ll * 0.5, 0.12, 1.1), M['sup'])
                _sl(G, xc + ll * 0.15, sg * (span / 2 - 1.2), zk + hh * 0.92, nm + 'sl%d' % sg)
            box(nm + 'ws', (xc + ll / 2 + 0.3, 0, zk + hh * 0.92 + 0.6), (0.1, ww * 2, 1.2), M['sup'])
        elif k == bridge_k - 2 or (k == 1 and n > 6):
            # AA / searchlight platform round the tower
            a, b = ll / 2 + 1.6, ww + 2.2
            _plat(G, xc, zk + hh * 0.92, a, b, nm + 'pl')
            for sg in (-1, 1):
                if style == 'us':
                    _tub(G, xc + a * 0.4, sg * (b - 1.1), zk + hh * 0.92, 1.4, nm + 'aa%d' % sg, 'aa2')
                elif style == 'jp':
                    _tub(G, xc + a * 0.3, sg * (b - 1.0), zk + hh * 0.92, 1.1, nm + 'aa%d' % sg, 'aa2')
                    _sl(G, xc - a * 0.4, sg * (b - 0.9), zk + hh * 0.92, nm + 'sl%d' % sg)
                else:
                    _tub(G, xc + a * 0.3, sg * (b - 1.1), zk + hh * 0.92, 1.2, nm + 'aa%d' % sg, 'aa')
                    _sl(G, xc - a * 0.45, sg * (b - 0.8), zk + hh * 0.92, nm + 'sl%d' % sg)
        else:
            box(nm + 'lg', (xc, 0, zk + hh * 0.92 + 0.06), (ll + 0.5, ww * 2 + 0.5, 0.12), M['sup'])
            if k < bridge_k:
                for sg in (-1, 1):
                    for j in range(max(1, int(ll / 2.0))):
                        disc(nm + 'po%d_%d' % (sg, j), (xc - ll / 2 + 1.0 + j * 2.0, sg * (ww + 0.01), zk + hh * 0.55), 0.18, (0, 1, 0), M['hole'], 0.04, 8)
            else:
                box(nm + 'wf', (xc + ll / 2 + 0.03, 0, zk + hh * 0.6), (0.06, ww * 1.6, hh * 0.25), M['glass'])
        if k == bridge_k + 1 or (k == n - 2 and style != 'jp'):
            # secondary directors on the flanks (HACS / Mk37 / 94-type)
            for sg in (-1, 1):
                _dirbox(G, xc - ll * 0.1, sg * (ww + 0.4), zk + hh * 0.92, 0.8, 3.0, nm + 'sd%d' % sg)
    zt = z0 + n * hh
    # crown: main director with a long rangefinder (Japanese: rangefinder turret; Italian: twin rangefinders)
    if style == 'jp':
        loft_z('crn%.1f' % x, [(zt, front - 3.0, 2.6, 2.4, 3.0), (zt + 2.2, front - 3.0, 2.6, 2.4, 3.0), (zt + 2.6, front - 3.2, 2.2, 2.0, 3.0)], M['sup'], m=28)
        cyl('crf%.1f' % x, (front - 3.4, -7.5, zt + 1.4), (front - 3.4, 7.5, zt + 1.4), 0.45, M['sup'], 12)
        _dirbox(G, front - 3.0, 0, zt + 2.6, 1.0, 4.0, 'crd%.1f' % x)
        top_z = zt + 4.4
    elif style == 'it':
        loft_z('crn%.1f' % x, [(zt, front - 3.0, 2.8, 2.8, 2.2), (zt + 2.4, front - 3.0, 2.8, 2.8, 2.2)], M['sup'], m=28)
        cyl('crf%.1f' % x, (front - 3.0, -6.5, zt + 1.5), (front - 3.0, 6.5, zt + 1.5), 0.45, M['sup'], 12)
        loft_z('crn2%.1f' % x, [(zt + 2.4, front - 3.2, 2.0, 2.0, 2.2), (zt + 4.0, front - 3.2, 2.0, 2.0, 2.2)], M['sup'], m=24)
        cyl('crf2%.1f' % x, (front - 3.2, -4.5, zt + 3.2), (front - 3.2, 4.5, zt + 3.2), 0.35, M['sup'], 10)
        top_z = zt + 4.0
    elif style == 'us':
        _dirbox(G, front - 2.5, 0, zt, 1.3, 5.0, 'crd%.1f' % x)
        box('crr%.1f' % x, (front - 2.7, 0, zt + 3.0), (0.3, 3.4, 1.4), M['metal'])          # Mk 12/22 radar
        top_z = zt + 3.8
    else:
        _dirbox(G, front - 2.5, 0, zt, 1.3, 5.5, 'crd%.1f' % x)
        cyl('crl%.1f' % x, (front - 4.6, 0, zt), (front - 4.6, 0, zt + 2.4), 0.6, M['glass'], 12)  # 284/271 lantern
        top_z = zt + 2.6
    G['lt'] = top_z


def P_pagoda2(G, x, ztop, zb=None, w0=6.4, l0=11.0, span=None):
    """Kongo-style pagoda: a tripod core (legs visible between decks) carrying irregular platforms, enclosed
    bridges at three heights, searchlight sponsons, rangefinders and the main director on top."""
    M, top, HW = G['M'], G['top'], G['HW']
    z0 = top(x) if zb in (None, '+') else zb
    H = ztop - z0
    span = span or HW(x) * 1.5
    # tripod legs and centre pole
    cyl('pgc%.1f' % x, (x, 0, z0), (x, 0, ztop + 3.0), 0.7, M['sup'], 12, r1=0.35)
    for sg in (-1, 1):
        cyl('pgl%.1f_%d' % (x, sg), (x - 5.0, sg * 3.6, z0), (x - 0.6, sg * 0.5, z0 + H * 0.82), 0.45, M['sup'], 10)
    cyl('pgb%.1f' % x, (x + 4.5, 0, z0), (x + 0.4, 0, z0 + H * 0.6), 0.4, M['sup'], 10)
    # level plan: (height fraction, kind, length, half-width)
    plan = [(0.00, 'house', 1.00, 1.00), (0.14, 'plat', 1.15, 1.35), (0.20, 'house', 0.85, 0.80), (0.31, 'sl', 0.90, 1.55),
            (0.37, 'house', 0.80, 0.72), (0.48, 'bridge', 0.95, 0.85), (0.58, 'plat', 0.85, 1.10), (0.63, 'house', 0.62, 0.60),
            (0.72, 'sl', 0.70, 1.25), (0.77, 'house', 0.55, 0.50), (0.85, 'rf', 0.50, 0.50), (0.91, 'top', 0.40, 0.40)]
    for i, (f, kind, lf, wf) in enumerate(plan):
        z = z0 + f * H; ll = l0 * lf; ww = w0 * wf; nm = 'pg%.1f_%d' % (x, i)
        nxt = plan[i + 1][0] if i + 1 < len(plan) else 1.0
        hgt = (nxt - f) * H
        if kind == 'house':
            box(nm, (x + 0.6, 0, z + hgt * 0.45), (ll, ww * 2, hgt * 0.9), M['sup'])
            box(nm + 'lg', (x + 0.6, 0, z + hgt * 0.9), (ll + 0.5, ww * 2 + 0.5, 0.14), M['sup'])
            box(nm + 'w', (x + 0.6 + ll / 2 + 0.02, 0, z + hgt * 0.55), (0.05, ww * 1.5, hgt * 0.22), M['glass'])
        elif kind == 'plat':
            _plat(G, x, z + 0.2, ll / 2 + 0.5, ww, nm)
            for sg in (-1, 1):
                _tub(G, x + ll * 0.25, sg * (ww - 1.0), z + 0.2, 1.0, nm + 't%d' % sg, 'aa2')
        elif kind == 'sl':
            _plat(G, x, z + 0.2, ll / 2, ww, nm)
            for sg in (-1, 1):
                _sl(G, x + 0.5, sg * (ww - 0.8), z + 0.2, nm + 's%d' % sg)
                _sl(G, x - 1.6, sg * (ww - 0.8), z + 0.2, nm + 'r%d' % sg)
        elif kind == 'bridge':
            box(nm, (x + 0.8, 0, z + hgt * 0.45), (ll, ww * 2, hgt * 0.9), M['sup'])
            box(nm + 'w', (x + 0.8 + ll / 2 + 0.03, 0, z + hgt * 0.55), (0.06, ww * 1.8, hgt * 0.35), M['glass'])
            box(nm + 'wg', (x + 1.6, 0, z + hgt * 0.9), (ll * 0.5, span, 0.18), M['sup'])
            for sg in (-1, 1):
                box(nm + 'wc%d' % sg, (x + 1.6, sg * (span / 2 - 0.06), z + hgt * 0.9 + 0.5), (ll * 0.5, 0.12, 1.0), M['sup'])
        elif kind == 'rf':
            box(nm, (x + 0.4, 0, z + hgt * 0.45), (ll, ww * 2, hgt * 0.9), M['sup'])
            cyl(nm + 'rf', (x + 0.2, -5.0, z + hgt * 0.7), (x + 0.2, 5.0, z + hgt * 0.7), 0.38, M['sup'], 10)
        elif kind == 'top':
            _dirbox(G, x + 0.4, 0, z, 1.2, 4.5, nm + 'd')
    cyl('pgy%.1f' % x, (x, -4.0, ztop + 1.2), (x, 4.0, ztop + 1.2), 0.08, M['sup'], 6)


W.PART.update({'tower2': P_tower2, 'pagoda2': P_pagoda2})


T_ = lambda *a: ('tur',) + a
BIG = 11.0   # main-turret width scale for 14-18 in


def sec(xs, y, w=3.6, n=2, blen=5.5, zb=None):
    out = []
    for x in xs:
        for sg in (-1, 1):
            out.append(('tur', x, n, w, zb, 1 if x > 0 else -1, blen, None, 2.4, sg * y))
    return out


C = {
    # King George V — quad 14in A, twin B superfiring, quad Y; boxy tower; two upright funnels; tripods; hangars + cross-deck catapult; 5.25in twins
    'KGV': dict(L=227.1, B=31.4, T=9.9, fb=(7.0, 10.0), sheer_from=40, fc=(None, 0), mast=36,
        parts=[('tur', 76.0, 4, BIG, None, None, 15.0, 15.0, 3.6), ('block', 63.0, 70.0, 5.0, 3.0), ('tur', 66.5, 2, 9.0, '+', None, 15.0, 13.0, 3.4),
               ('block', 38.0, 58.0, 10.0, 3.0), ('tower2', 50.0, 27.0, '+', 12.0, 7.0, 'brit'), ('pole', 43.0, 36.0, None, 0.4, True, 'yard'),
               ('funnel', 28.0, 0, 27.0, 4.2, 3.0, 0.4, True), ('hangar', 8.0, 22.0, 9.0, 6.0), ('cat', 15.0, 18.0, 90.0, '+'),
               ('funnel', 0.0, 0, 27.0, 4.2, 3.0, 0.4, True), ('crane', 14.0, 9.0, 8.0, 12.0, 150.0, '+'), ('crane', 14.0, -9.0, 8.0, 12.0, 210.0, '+'),
               ('block', -30.0, -6.0, 10.0, 3.0), ('tripod', -16.0, 33.0, '+', 3.0, 4.0), ('director', -24.0, '+', 2.0),
               ('tur', -60.0, 4, BIG, None, -1, 15.0, 15.0, 3.6)]
              + sec([46.0, 36.0], 11.5, 4.0, 2, 6.0) + sec([-26.0, -36.0], 11.5, 4.0, 2, 6.0)
              + [('gun', 36.0, 'pompom', None, None, 7.5), ('gun', 36.0, 'pompom', None, None, -7.5), ('boat', 4.0, 13.0, 12.0, 1.3), ('rail', -113.0, 113.0)]),
    # Renown (rebuilt) — twin 15in A, B, Y; Queen-Anne's-Mansion tower; two funnels; hangars between; twin 4.5in turrets
    'RENOWN': dict(L=242.0, B=27.4, T=9.0, fb=(6.6, 9.8), sheer_from=40, fc=(None, 0), mast=35, snip=0.03,
        parts=[('tur', 84.0, 2, 10.0, None, None, 16.0, 14.0, 3.4), ('block', 70.0, 78.0, 4.8, 3.0), ('tur', 74.0, 2, 10.0, '+', None, 16.0, 14.0, 3.4),
               ('block', 46.0, 64.0, 9.0, 3.0), ('tower2', 57.0, 28.0, '+', 13.0, 7.0, 'brit'), ('pole', 49.0, 35.0, None, 0.4, True, 'yard'),
               ('funnel', 32.0, 0, 25.0, 4.0, 2.8, 0.4, True), ('hangar', 10.0, 24.0, 8.0, 6.0), ('cat', 17.0, 18.0, 90.0, '+'),
               ('funnel', 2.0, 0, 25.0, 4.0, 2.8, 0.4, True), ('crane', 16.0, 8.0, 8.0, 12.0, 150.0, '+'),
               ('block', -40.0, -8.0, 9.0, 3.0), ('pole', -22.0, 30.0, None, 0.6, True), ('director', -30.0, '+', 2.0),
               ('tur', -66.0, 2, 10.0, None, -1, 16.0, 14.0, 3.4)]
              + sec([42.0, -14.0, -30.0], 10.5, 3.6, 2, 5.5) + [('boat', 8.0, 13.0, 10.5, 1.3), ('rail', -120.0, 120.0)]),
    # Queen Elizabeth (Warspite rebuild) — twin 15in A, B, X, Y; tower; single trunked funnel; hangar/catapult; casemate 6in
    'QE': dict(L=196.8, B=31.7, T=9.3, fb=(6.0, 9.4), sheer_from=30, fc=(None, 0), mast=34,
        parts=[('tur', 66.0, 2, 10.0, None, None, 16.0, 14.0, 3.4), ('block', 52.0, 60.0, 4.8, 3.0), ('tur', 56.0, 2, 10.0, '+', None, 16.0, 14.0, 3.4),
               ('block', 30.0, 48.0, 9.6, 3.0), ('tower2', 41.0, 27.0, '+', 12.0, 7.0, 'brit'), ('pole', 33.0, 33.0, None, 0.4, True, 'yard'),
               ('funnel', 16.0, 0, 24.0, 5.2, 3.4, 0.6, True), ('hangar', -6.0, 10.0, 9.0, 6.0), ('cat', -12.0, 20.0, 90.0, None),
               ('crane', 2.0, 9.5, 8.0, 12.0, 150.0, '+'), ('crane', 2.0, -9.5, 8.0, 12.0, 210.0, '+'),
               ('tripod', -26.0, 30.0, None, 3.0, 4.0), ('block', -36.0, -26.0, 6.0, 2.8), ('director', -31.0, '+', 2.0),
               ('block', -56.0, -48.0, 4.8, 3.0), ('tur', -52.0, 2, 10.0, '+', -1, 16.0, 14.0, 3.4), ('tur', -64.0, 2, 10.0, None, -1, 16.0, 14.0, 3.4),
               ('casemate', 40.0, 15.6, None, 1), ('casemate', 40.0, -15.6, None, 1), ('casemate', 30.0, 15.8, None, 1), ('casemate', 30.0, -15.8, None, 1),
               ('casemate', 20.0, 15.8, None, 1), ('casemate', 20.0, -15.8, None, 1), ('gun', 24.0, 'pompom', None, None, 9.0), ('gun', 24.0, 'pompom', None, None, -9.0),
               ('boat', 6.0, 13.0, 11.0, 1.3), ('rail', -98.0, 98.0)]),
    # Littorio — clipper bow, triple 381 A, B superfiring, C aft; tall round tower with big rangefinder; two capped funnels; triple 152 secondaries; stern catapult
    'LITTORIO': dict(L=237.8, B=32.9, T=9.6, fb=(6.2, 10.4), sheer_from=30, fc=(None, 0), mast=36, snip=0.05, hull_col=(112, 114, 116),
        parts=[('tur', 74.0, 3, BIG, None, None, 17.0, 15.0, 3.6), ('block', 60.0, 68.0, 5.0, 3.4), ('tur', 64.0, 3, BIG, '+', None, 17.0, 15.0, 3.6),
               ('block', 40.0, 56.0, 9.6, 3.0), ('tower2', 49.0, 31.0, '+', 11.0, 6.0, 'it'), ('pole', 43.0, 37.0, None, 0.4, True),
               ('funnel', 26.0, 0, 24.0, 3.8, 2.6, 1.0, True), ('funnel', 6.0, 0, 23.0, 3.8, 2.6, 1.0, True),
               ('block', -40.0, 18.0, 10.0, 3.0), ('pole', -16.0, 30.0, '+', 0.6, True), ('director', -26.0, '+', 2.0),
               ('tur', -56.0, 3, BIG, None, -1, 17.0, 15.0, 3.6), ('cat', -104.0, 20.0, 0.0), ('crane', -96.0, 6.0, 7.0, 10.0, 180.0)]
              + sec([34.0, -18.0], 13.0, 5.0, 3, 8.0) + [('boat', 6.0, 13.0, 12.0, 1.3), ('rail', -118.0, 118.0)]),
    # Kongo — pagoda foremast, twin 14in A, B forward, C between the funnels, D aft; two funnels, fore one raked; casemates; tripod main
    'KONGO': dict(L=222.0, B=31.0, T=9.7, fb=(6.0, 10.0), sheer_from=20, fc=(-10.0, 1.6), mast=36, snip=0.12, hull_col=(94, 100, 104),
        parts=[('tur', 78.0, 2, 9.0, None, None, 15.0, 13.0, 3.2), ('block', 64.0, 72.0, 4.8, 3.0), ('tur', 68.0, 2, 9.0, '+', None, 15.0, 13.0, 3.2),
               ('pagoda2', 50.0, 36.0, None, 6.4, 11.0),
               ('funnel', 32.0, 0, 24.0, 4.0, 2.8, 2.6, True), ('tur', 14.0, 2, 9.0, None, -1, 15.0, 13.0, 3.2), ('funnel', -2.0, 0, 21.0, 3.6, 2.6, 1.4, True),
               ('tripod', -16.0, 30.0, None, 3.0, 4.0), ('cat', -30.0, 18.0, 40.0, None, True, 7.0), ('crane', -24.0, 0.0, 9.0, 12.0, 180.0),
               ('block', -60.0, -50.0, 4.8, 3.0), ('tur', -55.0, 2, 9.0, '+', -1, 15.0, 13.0, 3.2), ('tur', -68.0, 2, 9.0, None, -1, 15.0, 13.0, 3.2),
               ('casemate', 44.0, 15.0, None, 1), ('casemate', 44.0, -15.0, None, 1), ('casemate', 36.0, 15.2, None, 1), ('casemate', 36.0, -15.2, None, 1),
               ('casemate', 22.0, 15.4, None, 1), ('casemate', 22.0, -15.4, None, 1),
               ('boat', 4.0, 14.0, 12.0, 1.3), ('rail', -111.0, -10.5)]),
    # Yamato — wave deck, triple 46cm A, B, C; huge tower with 15 m rangefinder; one big raked funnel; triple 15.5cm fore and aft; stern aircraft deck
    'YAMATO': dict(L=263.0, B=38.9, T=11.0, fb=(6.6, 11.0), sheer_from=10, fc=(None, 0), mast=39, snip=0.16, hull_col=(94, 100, 104),
        parts=[('tur', 84.0, 3, 14.0, None, None, 20.0, 20.0, 4.4), ('block', 68.0, 78.0, 6.0, 3.8), ('tur', 73.0, 3, 14.0, '+', None, 20.0, 20.0, 4.4),
               ('block', 54.0, 64.0, 5.0, 3.8), ('tur', 59.0, 3, 6.4, '+', None, 10.0, 9.0, 3.0),
               ('block', 24.0, 50.0, 13.0, 3.4), ('tower2', 41.0, 35.0, '+', 13.0, 6.6, 'jp'),
               ('funnel', 14.0, 0, 27.0, 5.6, 4.0, 4.0, True), ('pole', 0.0, 34.0, None, 0.6, True, 'yard'),
               ('block', -40.0, 10.0, 13.0, 3.0), ('tur', -30.0, 3, 6.4, '+', -1, 10.0, 9.0, 3.0),
               ('tur', -58.0, 3, 14.0, None, -1, 20.0, 20.0, 4.4),
               ('cat', -110.0, 19.0, 20.0, None, True, 8.0), ('cat', -110.0, 19.0, -20.0, None, True, -8.0), ('crane', -124.0, 0.0, 10.0, 14.0, 0.0),
               ('plane', -92.0, 6.0, None, 0.0), ('plane', -92.0, -6.0, None, 0.0)]
              + [('gun', x, 'bofors', None, None, s * 15.0) for x in (30.0, 18.0, 6.0) for s in (-1, 1)]
              + [('boat', 0.0, 14.0, 14.0, 1.4), ('rail', -131.0, 131.0)]),
    # Colorado — lattice cage masts fore and aft, twin 16in A, B, X, Y; single funnel; casemate 5in
    'COLORADO': dict(L=190.2, B=29.7, T=9.1, fb=(5.6, 8.8), sheer_from=30, fc=(None, 0), mast=34, hull_col=(96, 104, 114),
        parts=[('tur', 64.0, 2, 10.0, None, None, 16.0, 14.0, 3.4), ('block', 50.0, 58.0, 4.8, 3.0), ('tur', 54.0, 2, 10.0, '+', None, 16.0, 14.0, 3.4),
               ('block', 30.0, 46.0, 9.0, 3.0), ('block', 33.0, 45.0, 6.4, 3.0, '+', 'sup', True), ('cage', 38.0, 34.0, '+', 3.4, 1.8),
               ('funnel', 16.0, 0, 22.0, 3.4, 2.6, 0.0, True), ('block', -6.0, 26.0, 8.0, 2.8),
               ('gun', 22.0, 'turret', '+', None, 7.0), ('gun', 22.0, 'turret', '+', None, -7.0), ('gun', 6.0, 'turret', '+', None, 7.0), ('gun', 6.0, 'turret', '+', None, -7.0),
               ('cage', -14.0, 31.0, None, 3.2, 1.7), ('crane', -4.0, 0.0, 9.0, 12.0, 180.0),
               ('block', -52.0, -44.0, 4.8, 3.0), ('tur', -48.0, 2, 10.0, '+', -1, 16.0, 14.0, 3.4), ('tur', -60.0, 2, 10.0, None, -1, 16.0, 14.0, 3.4),
               ('casemate', 40.0, 14.6, None, 1), ('casemate', 40.0, -14.6, None, 1), ('casemate', 30.0, 14.8, None, 1), ('casemate', 30.0, -14.8, None, 1),
               ('cat', -84.0, 18.0, 25.0, None, True, 6.0), ('boat', 2.0, 12.0, 10.0, 1.2), ('rail', -95.0, 95.0)]),
    # North Carolina — triple 16in A, B, C; tower bridge; two funnels with caps; ten twin 5in/38 mounts; tower mainmast; fantail catapults
    'NC': dict(L=222.1, B=33.0, T=10.0, fb=(6.0, 10.0), sheer_from=30, fc=(None, 0), mast=36, hull_col=(84, 92, 102), snip=0.04,
        parts=[('tur', 76.0, 3, 12.0, None, None, 17.0, 16.0, 3.8), ('block', 62.0, 70.0, 5.4, 3.4), ('tur', 66.0, 3, 12.0, '+', None, 17.0, 16.0, 3.8),
               ('block', 34.0, 56.0, 12.0, 3.0), ('tower2', 47.0, 29.0, '+', 12.0, 6.4, 'us'), ('pole', 40.0, 36.0, None, 0.2, True, 'sc'),
               ('funnel', 26.0, 0, 25.0, 3.6, 2.8, 1.0, True), ('funnel', 8.0, 0, 24.0, 3.6, 2.8, 1.0, True),
               ('block', -30.0, 2.0, 11.0, 3.0), ('tower2', -13.0, 21.0, '+', 8.0, 4.2, 'us', None, False), ('pole', -14.0, 30.0, '+', 0.2, True, 'sg'),
               ('tur', -56.0, 3, 12.0, None, -1, 17.0, 16.0, 3.8),
               ('cat', -100.0, 18.0, 20.0, None, True, 7.0), ('cat', -100.0, 18.0, -20.0, None, True, -7.0), ('crane', -108.0, 0.0, 9.0, 12.0, 0.0)]
              + sec([40.0, 30.0, 18.0, -18.0, -30.0], 13.5, 3.8, 2, 5.5) + [('gun', 58.0, 'bofors', None, None, 0.0), ('boat', 0.0, 13.0, 11.5, 1.3), ('rail', -111.0, 111.0)]),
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
