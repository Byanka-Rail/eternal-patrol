# v6.86.1 — icons: crew figures in the boat section, side silhouettes in the sea section,
# plotting-board marks on the chart (own boat plan view, fixes ×, contacts ◆/■)
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)

# ---------- shared drawing helpers (one block, before the sea section) ----------
rep("""  /* ── 바다 단면 ── */
""","""  /* ══════════ v6.86.1 — 기호 ══════════
     동그라미와 점을 버린다. 해도는 작도판의 표기(× 관측점 · ◆ 군함 · ■ 상선/미상 · 위에서 본 잠수함),
     바다 단면은 옆모습, 배 단면은 사람이다. */
  const SUB_SIDE_KEY = { TYPE_VIIC: 'VIIC', GATO: 'GATO', I_15: 'I15' };
  const subSideImg = {};
  function sectSubImage(g) {
    const k = SUB_SIDE_KEY[g && g.spec && g.spec.id];
    const D = window.EP_SUBART_DATA;
    if (!k || !D || !D[k] || !D[k].side) return null;
    let im = subSideImg[k];
    if (!im) { im = new Image(); im.decoding = 'async'; im.src = D[k].side; subSideImg[k] = im; }
    return im.complete && im.naturalWidth > 0 ? im : null;
  }
  /* 옆모습 — 뱃머리 +x, 흘수선 y=0, 위가 음수. 길이 1 기준 */
  const SIDE_SHAPES = {
    mer: {
      hull: [[-0.50,-0.10],[-0.47,-0.16],[-0.35,-0.16],[-0.35,-0.12],[0.30,-0.12],[0.30,-0.17],
             [0.45,-0.17],[0.53,-0.19],[0.47,0.05],[-0.45,0.05]],
      boxes: [[-0.07,-0.27,0.17,0.15],[-0.02,-0.36,0.07,0.09]],
      lines: [[0.24,-0.12,0.24,-0.44],[-0.27,-0.12,-0.27,-0.40],[0.24,-0.30,0.36,-0.14],[-0.27,-0.28,-0.39,-0.14]],
    },
    esc: {
      hull: [[-0.50,-0.08],[0.04,-0.08],[0.04,-0.13],[0.47,-0.13],[0.54,-0.16],[0.47,0.05],[-0.46,0.05]],
      boxes: [[0.06,-0.28,0.13,0.15],[-0.10,-0.25,0.08,0.17],[0.27,-0.18,0.06,0.05]],
      lines: [[0.13,-0.28,0.13,-0.46],[0.33,-0.16,0.43,-0.19],[-0.36,-0.08,-0.36,-0.15]],
    },
  };
  function drawSideShip(c, x, y, len, kind, dir, stroke, lw) {
    const S = SIDE_SHAPES[kind] || SIDE_SHAPES.mer;
    const X = v => x + v * len * dir, Y = v => y + v * len;
    c.save();
    c.lineJoin = 'round'; c.strokeStyle = stroke; c.lineWidth = lw; c.fillStyle = '#0a1620';
    c.beginPath();
    S.hull.forEach((q, i) => i ? c.lineTo(X(q[0]), Y(q[1])) : c.moveTo(X(q[0]), Y(q[1])));
    c.closePath(); c.fill(); c.stroke();
    for (const bx of S.boxes) {
      const x0 = X(bx[0]), x1 = X(bx[0] + bx[2]);
      c.beginPath(); c.rect(Math.min(x0, x1), Y(bx[1]), Math.abs(x1 - x0), bx[3] * len); c.fill(); c.stroke();
    }
    c.lineWidth = Math.max(1, lw * 0.7);
    c.beginPath();
    for (const ln of S.lines) { c.moveTo(X(ln[0]), Y(ln[1])); c.lineTo(X(ln[2]), Y(ln[3])); }
    c.stroke();
    c.restore();
  }
  /* 위에서 본 잠수함 — 뱃머리 방향 hr(라디안, 해도 기준) */
  function drawPlanSub(c, x, y, hr, L, stroke) {
    const pts = [[0,-0.5],[0.10,-0.30],[0.12,0.22],[0.07,0.42],[0,0.5],[-0.07,0.42],[-0.12,0.22],[-0.10,-0.30]];
    c.save(); c.translate(x, y); c.rotate(hr);
    c.fillStyle = '#0c2a20'; c.strokeStyle = stroke; c.lineWidth = 1.4; c.lineJoin = 'round';
    c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(q[0] * L, q[1] * L) : c.moveTo(q[0] * L, q[1] * L));
    c.closePath(); c.fill(); c.stroke();
    c.beginPath(); c.rect(-0.055 * L, -0.12 * L, 0.11 * L, 0.24 * L); c.stroke();
    c.restore();
  }
  /* 승조원 — 머리·어깨·몸. 자리마다 들고 있는 것이 다르다 */
  function drawCrewFigure(c, x, y, role, on, t, busy) {
    const col = on ? '#3dffa0' : '#5d717d';
    c.save(); c.strokeStyle = col; c.fillStyle = on ? 'rgba(61,255,160,.22)' : 'rgba(93,113,125,.18)';
    c.lineWidth = 1.3; c.lineJoin = 'round'; c.lineCap = 'round';
    /* 몸 — 아래가 넓은 사다리꼴, 머리 */
    c.beginPath(); c.moveTo(x - 3.2, y + 7); c.lineTo(x - 2.6, y - 1); c.lineTo(x + 2.6, y - 1); c.lineTo(x + 3.2, y + 7);
    c.closePath(); c.fill(); c.stroke();
    c.beginPath(); c.arc(x, y - 4, 2.4, 0, 7); c.fill(); c.stroke();
    /* 정모 챙 */
    c.beginPath(); c.moveTo(x - 2.8, y - 5.6); c.lineTo(x + 3.4, y - 5.6); c.stroke();
    if (role === 'hydro') {                          /* 헤드폰 */
      c.beginPath(); c.arc(x, y - 4, 3.6, Math.PI * 1.05, Math.PI * 1.95); c.stroke();
      c.fillStyle = col; c.fillRect(x - 4.1, y - 5, 1.6, 2.6); c.fillRect(x + 2.5, y - 5, 1.6, 2.6);
    } else if (role === 'observer') {                /* 두 손을 잠망경 손잡이에 */
      c.beginPath(); c.moveTo(x, y - 7); c.lineTo(x, y - 15); c.stroke();
      c.beginPath(); c.moveTo(x - 2.6, y); c.lineTo(x - 3.6, y - 6.5); c.moveTo(x + 2.6, y); c.lineTo(x + 3.6, y - 6.5); c.stroke();
      c.beginPath(); c.moveTo(x - 4.2, y - 6.5); c.lineTo(x + 4.2, y - 6.5); c.stroke();
    } else if (role === 'tdc') {                     /* 계산기 상자 */
      c.strokeRect(x + 5, y - 1, 7, 8);
      c.beginPath(); c.moveTo(x + 6.5, y + 2); c.lineTo(x + 10.5, y + 2); c.stroke();
    } else if (role === 'nav') {                     /* 해도대 */
      c.beginPath(); c.moveTo(x + 4.5, y + 1.5); c.lineTo(x + 13, y + 1.5); c.moveTo(x + 6, y + 1.5); c.lineTo(x + 6, y + 7);
      c.moveTo(x + 11.5, y + 1.5); c.lineTo(x + 11.5, y + 7); c.stroke();
    } else if (role === 'reload') {                  /* 어뢰를 민다 — 장전 중이면 움직인다 */
      const k = busy ? Math.sin(t * 3) * 1.6 : 0;
      c.beginPath(); c.moveTo(x - 2.6, y + 1); c.lineTo(x - 6 + k, y + 2); c.stroke();
      c.beginPath(); c.moveTo(x - 7 + k, y + 0.2); c.lineTo(x - 19 + k, y + 0.2); c.lineTo(x - 21 + k, y + 2);
      c.lineTo(x - 19 + k, y + 3.8); c.lineTo(x - 7 + k, y + 3.8); c.closePath(); c.stroke();
    } else if (role === 'damage') {                  /* 렌치 */
      c.beginPath(); c.moveTo(x + 2.6, y + 1); c.lineTo(x + 7, y - 3); c.stroke();
      c.beginPath(); c.arc(x + 8, y - 4, 1.8, 0.6, 5.6); c.stroke();
    }
    c.restore();
  }

  /* ── 바다 단면 ── */
""")

# ---------- sea section contacts ----------
rep("""      c.strokeStyle = esc ? '#ff6a5a' : (sel ? '#3dffa0' : '#8fd0ff'); c.lineWidth = sel ? 2.2 : 1.5;
      c.beginPath();
      c.moveTo(x - 11, y); c.lineTo(x + 11, y); c.lineTo(x + 7, y + 7); c.lineTo(x - 7, y + 7); c.closePath();
      c.stroke();
      c.beginPath(); c.moveTo(x, y); c.lineTo(x, y - 8); c.stroke();""",
"""      /* v6.86.1 — 옆모습. 군함으로 들리는 것은 호위함 꼴, 나머지는 상선 꼴. 뱃머리는 추정 침로 쪽 */
      const sDir = ct.courseEstimate != null && Math.cos((ct.courseEstimate - axis) * Math.PI / 180) < 0 ? -1 : 1;
      drawSideShip(c, x, y + 5, esc ? 26 : 30, esc ? 'esc' : 'mer', sDir,
                   esc ? '#ff6a5a' : (sel ? '#3dffa0' : '#8fd0ff'), sel ? 1.8 : 1.2);""")
rep("""      c.fillText(ct.id + (ct.identified ? '' : ' ?'), x, y + 22);""","""      c.fillText(ct.id + (ct.identified ? '' : ' ?'), x, y + 23);""")
rep("""      '사다리꼴 = 수상 접촉(붉은색은 호위함) · 흐린 가로띠 = 거리 추정 오차<br>' +""",
    """      '배 옆모습 = 수상 접촉(붉은색은 군함으로 들리는 것, 뱃머리는 추정 침로) · 흐린 가로띠 = 거리 추정 오차<br>' +""")

# ---------- sea section own boat ----------
rep("""    const HL = Math.max(26, Math.min(70, plotW * 0.06));
    c.fillStyle = '#0e2c22'; c.strokeStyle = '#3dffa0'; c.lineWidth = 1.8;
    c.beginPath();
    c.ellipse(bx, by, HL / 2, Math.max(4, HL / 9), 0, 0, 7);
    c.fill(); c.stroke();
    /* 사령탑 */
    c.beginPath(); c.rect(bx - HL * 0.10, by - HL / 9 - 5, HL * 0.22, 5); c.fill(); c.stroke();""",
"""    const HL = Math.max(26, Math.min(70, plotW * 0.06));
    /* v6.86.1 — 우리 배는 우리 배의 옆모습으로(함 상태 측면도와 같은 그림). 뱃머리는 실제 침로 쪽 */
    const subIm = sectSubImage(g);
    const bowR = Math.cos((b.heading - axis) * Math.PI / 180) >= 0;
    if (subIm) {
      const iw = HL * 1.3, ih = iw * subIm.naturalHeight / subIm.naturalWidth;
      c.save(); c.translate(bx, by); if (!bowR) c.scale(-1, 1);
      c.globalAlpha = 0.95; c.drawImage(subIm, -iw / 2, -ih * 0.70, iw, ih);
      c.restore();
      /* 자함 표시 — 선체 아래 초록 괄호 */
      c.strokeStyle = '#3dffa0'; c.lineWidth = 1.4;
      c.beginPath(); c.moveTo(bx - iw / 2, by + ih * 0.22); c.lineTo(bx - iw / 2, by + ih * 0.30);
      c.lineTo(bx + iw / 2, by + ih * 0.30); c.lineTo(bx + iw / 2, by + ih * 0.22); c.stroke();
    } else {
      c.fillStyle = '#0e2c22'; c.strokeStyle = '#3dffa0'; c.lineWidth = 1.8;
      c.beginPath();
      c.ellipse(bx, by, HL / 2, Math.max(4, HL / 9), 0, 0, 7);
      c.fill(); c.stroke();
      /* 사령탑 */
      c.beginPath(); c.rect(bx - HL * 0.10, by - HL / 9 - 5, HL * 0.22, 5); c.fill(); c.stroke();
    }""")

# ---------- chart: contact estimate mark ----------
rep("""        c.strokeStyle = isSel ? '#3dffa0' : '#ffb020'; c.lineWidth = 1.4;
        c.beginPath(); c.moveTo(p[0] - 5, p[1]); c.lineTo(p[0] + 5, p[1]);
        c.moveTo(p[0], p[1] - 5); c.lineTo(p[0], p[1] + 5); c.stroke();""",
"""        /* v6.86.1 — 공격 탭 표적판과 같은 말: ◆ 군함 · ■ 상선/미상 */
        c.strokeStyle = isSel ? '#3dffa0' : '#ffb020'; c.lineWidth = 1.5;
        c.fillStyle = 'rgba(10,22,32,.85)';
        c.beginPath();
        if (contactHostile(ct)) { c.moveTo(p[0], p[1] - 6); c.lineTo(p[0] + 6, p[1]); c.lineTo(p[0], p[1] + 6); c.lineTo(p[0] - 6, p[1]); c.closePath(); }
        else c.rect(p[0] - 4.5, p[1] - 4.5, 9, 9);
        c.fill(); c.stroke();""")
# fixes: small × instead of circles, older ones fainter
rep("""      for (const o of ct.obs) {
        const p = px(o.x, o.y);
        c.strokeStyle = '#ffb020'; c.beginPath(); c.arc(p[0], p[1], 3.5, 0, 7); c.stroke();
      }""","""      /* 관측점 — 작도판의 × . 오래된 것일수록 흐리다 */
      ct.obs.forEach((o, oi) => {
        const p = px(o.x, o.y), a = 0.35 + 0.65 * (oi + 1) / ct.obs.length;
        c.strokeStyle = 'rgba(255,176,32,' + a.toFixed(2) + ')'; c.lineWidth = 1.3;
        c.beginPath(); c.moveTo(p[0] - 3, p[1] - 3); c.lineTo(p[0] + 3, p[1] + 3);
        c.moveTo(p[0] + 3, p[1] - 3); c.lineTo(p[0] - 3, p[1] + 3); c.stroke();
      });""")
# own boat on chart
rep("""    const p = px(b.x, b.y), hr = b.heading * Math.PI / 180;
    c.strokeStyle = '#3dffa0'; c.lineWidth = 2;
    c.beginPath(); c.moveTo(p[0], p[1]);
    c.lineTo(p[0] + Math.sin(hr) * 14, p[1] - Math.cos(hr) * 14); c.stroke();
    c.beginPath(); c.arc(p[0], p[1], 4, 0, 7); c.stroke();""",
"""    const p = px(b.x, b.y), hr = b.heading * Math.PI / 180;
    /* v6.86.1 — 위에서 본 잠수함. 뱃머리 앞으로 짧은 침로선 */
    c.strokeStyle = 'rgba(61,255,160,.8)'; c.lineWidth = 1.2;
    c.beginPath(); c.moveTo(p[0] + Math.sin(hr) * 10, p[1] - Math.cos(hr) * 10);
    c.lineTo(p[0] + Math.sin(hr) * 20, p[1] - Math.cos(hr) * 20); c.stroke();
    drawPlanSub(c, p[0], p[1], hr, 20, '#3dffa0');""")

# ---------- boat section crew ----------
rep("""    const seats = [
      { k: 'reload',   x: 0.30, y: 0.86, ko: '재장전' },
      { k: 'hydro',    x: 0.33, y: 0.34, ko: '청음수' },
      { k: 'observer', x: 0.50, y: 0.24, ko: '관측원' },
      { k: 'tdc',      x: 0.44, y: 0.58, ko: '어뢰사관' },
      { k: 'nav',      x: 0.55, y: 0.86, ko: '항해사' },
      { k: 'damage',   x: 0.90, y: 0.82, ko: '손상통제' },
    ];
    for (const s of seats) {
      const x = cx + hw * s.x, y = cy + hh * s.y;
      const lx = Math.min(W - 26, Math.max(26, x));
      const on = !!ac[s.k];
      c.fillStyle = on ? '#3dffa0' : '#31414b';
      c.beginPath(); c.arc(x, y, 4.5, 0, 7); c.fill();
      if (on) { c.strokeStyle = 'rgba(61,255,160,.35)'; c.lineWidth = 1;
                c.beginPath(); c.arc(x, y, 8, 0, 7); c.stroke(); }
      c.fillStyle = on ? '#3dffa0' : '#4e5f6b'; c.font = '8.5px system-ui'; c.textAlign = 'center';
      c.fillText(s.ko, lx, y - 8);
    }""","""    /* v6.86.1 — 점 대신 사람. 자리마다 손에 든 것이 다르다(청음수 헤드폰 · 관측원 잠망경 ·
       어뢰사관 계산기 · 항해사 해도대 · 재장전 어뢰 · 손상통제 렌치). 이름은 발밑에. */
    const seats = [
      { k: 'reload',   x: 0.31, y: 0.80, ko: '재장전' },
      { k: 'hydro',    x: 0.375, y: 0.30, ko: '청음수' },
      { k: 'observer', x: 0.50, y: 0.34, ko: '관측원' },
      { k: 'tdc',      x: 0.43, y: 0.58, ko: '어뢰사관' },
      { k: 'nav',      x: 0.53, y: 0.78, ko: '항해사' },
      { k: 'damage',   x: 0.91, y: 0.70, ko: '손상통제' },
    ];
    const reloading = (b.torp.reloadJobs || []).length > 0;
    for (const s of seats) {
      const x = cx + hw * s.x, y = cy + hh * s.y;
      const lx = Math.min(W - 26, Math.max(26, x));
      const on = !!ac[s.k];
      drawCrewFigure(c, x, y, s.k, on, g.time, s.k === 'reload' && reloading);
      c.fillStyle = on ? '#3dffa0' : '#6f8390'; c.font = '8.5px system-ui'; c.textAlign = 'center';
      c.fillText(L(s.ko), lx, y + 17);
    }""")
rep("""      '초록 점 = 자동 승조원이 맡은 자리 · 회색 점 = 사람이 직접 하는 자리 · ✕ = 손상<br>' +""",
    """      '초록 사람 = 자동 승조원이 맡은 자리 · 회색 사람 = 함장이 직접 하는 자리 · ✕ = 손상<br>' +""")
open(p,'w',encoding='utf-8').write(h); print('p9 ok')

h=open(p,encoding='utf-8').read()
# layer labels overlapped (both drawn just above the same line) — thermocline label goes inside its band
a="""    c.fillText(LL('주 수온약층 ', 'Main thermocline ', '主水温躍層 ') + Math.round(tb.top) + '–' + Math.round(tb.bottom) + 'm', PADL + 6, ly0 - 3);"""
assert h.count(a)==1
h=h.replace(a,"""    /* v6.86.1 — 혼합층 글씨와 같은 높이에 겹쳐 찍혀 읽을 수 없었다. 약층 띠 안쪽(오른쪽)으로 */
    c.textAlign = 'right';
    c.fillText(LL('주 수온약층 ', 'Main thermocline ', '主水温躍層 ') + Math.round(tb.top) + '–' + Math.round(tb.bottom) + 'm', PADL + plotW - 6, Math.min(ly1 - 3, ly0 + 11));
    c.textAlign = 'left';""")
# bigger own sub and contacts in the sea section
a="""      const iw = HL * 1.3, ih = iw * subIm.naturalHeight / subIm.naturalWidth;"""
assert h.count(a)==1
h=h.replace(a,"""      const iw = Math.max(84, Math.min(150, plotW * 0.20)), ih = iw * subIm.naturalHeight / subIm.naturalWidth;""")
a="""      drawSideShip(c, x, y + 5, esc ? 26 : 30, esc ? 'esc' : 'mer', sDir,"""
assert h.count(a)==1
h=h.replace(a,"""      drawSideShip(c, x, y + 5, esc ? 34 : 40, esc ? 'esc' : 'mer', sDir,""")
# crew figures 1.35x
a="""  function drawCrewFigure(c, x, y, role, on, t, busy) {
    const col = on ? '#3dffa0' : '#5d717d';
    c.save(); c.strokeStyle = col;"""
assert h.count(a)==1
h=h.replace(a,"""  function drawCrewFigure(c, x, y, role, on, t, busy) {
    const col = on ? '#3dffa0' : '#5d717d';
    c.save(); c.translate(x, y); c.scale(1.35, 1.35); x = 0; y = 0; c.strokeStyle = col;""")
a="""      c.fillText(L(s.ko), lx, y + 17);"""
h=h.replace(a,"""      c.fillText(L(s.ko), lx, y + 21);""")
open(p,'w',encoding='utf-8').write(h); print('p9b ok')

h=open(p,encoding='utf-8').read()
# «거리 미상 접촉» sat at 40 px under the surface — exactly where a boat at periscope depth draws its depth
a="""'), PADL + plotW / 2, PADT + 40);"""
assert h.count(a)==1
h=h.replace(a,"""'), PADL + 6, PADT + plotH - 22);""")
a="""      c.fillStyle = 'rgba(143,208,255,.6)'; c.font = '9.5px system-ui'; c.textAlign = 'center';
      c.fillText(LL('거리 미상 접촉 '"""
assert h.count(a)==1
h=h.replace(a,"""      c.fillStyle = 'rgba(143,208,255,.6)'; c.font = '9.5px system-ui'; c.textAlign = 'left';
      c.fillText(LL('거리 미상 접촉 '""")
a="""      { k: 'hydro',    x: 0.375, y: 0.30, ko: '청음수' },"""
assert h.count(a)==1
h=h.replace(a,"""      { k: 'hydro',    x: 0.405, y: 0.30, ko: '청음수' },""")
open(p,'w',encoding='utf-8').write(h); print('p9c ok')
