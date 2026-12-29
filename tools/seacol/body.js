  const AB = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_', LA0 = -36, NY = 216, NX = 720, SY = 54, SX = 180; let Y = null, S = null; const kept = new Map();
  function un(s, n) { const o = new Uint8Array(n), V = {}; for (let i = 0; i < 64; i++) V[AB[i]] = i; let p = 0; for (let i = 0; i < s.length; i++) { const v = V[s[i]]; if (s[i + 1] === '!') { const r = V[s[i + 2]] * 64 + V[s[i + 3]]; o.fill(v, p, p + r); p += r; i += 3; } else o[p++] = v; } return o; }
  function open() { if (!Y) { Y = un(YEAR, NX * NY); S = un(SEASON, SX * SY * 6); } }
  /* 때 — 짝수 달 가운데에서 가운데로 부드럽게 잇는다 */
  const when = ms => { const d = new Date(ms), m = d.getUTCMonth() + (d.getUTCDate() - 15) / 30.5, z = ((m - 1) / 2 + 6) % 6, a = Math.floor(z); return [a % 6, (a + 1) % 6, z - a]; }, key = ms => Math.floor(ms / 864e6);
  const pick = (A, o, nx, ny, x, y) => { const i = Math.floor(x), j = Math.max(0, Math.min(ny - 2, Math.floor(y))), u = x - i, v = Math.max(0, Math.min(1, y - j)), a = (i % nx + nx) % nx, b = (a + 1) % nx, p = o + j * nx, q = p + nx; return (A[p + a] * (1 - u) + A[p + b] * u) * (1 - v) + (A[q + a] * (1 - u) + A[q + b] * u) * v; };
  /* 그 자리, 그 때의 포렐-울레 눈금 */
  function at(lon, lat, ms, W) { open(); const w = W || when(ms), x = (lon + 180) * 2 - .5, y = (lat - LA0) * 2 - .5, X = (lon + 180) / 2 - .5, Z = (lat - LA0) / 2 - .5, N = SX * SY, f = 1 + 20 * Math.pow(pick(Y, 0, NX, NY, x, y) / 63, 1 / .6) + (pick(S, w[0] * N, SX, SY, X, Z) * (1 - w[2]) + pick(S, w[1] * N, SX, SY, X, Z) * w[2] - 32) / 8; return f < 1 ? 1 : f > 21 ? 21 : f; }
  /* 눈금의 물빛(0~255). g 는 밝기 배수(선형) */
  function rgb(f, g) { const i = Math.min(19, Math.floor(f - 1)), u = f - 1 - i; return [0, 1, 2].map(k => { const v = Math.max(0, PAL[i][k] * (1 - u) + PAL[i + 1][k] * u) / 1e4 * (g || 1); return Math.min(255, 255 * (v <= .0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - .055)); }); }
  /* 해도용 — 같은 밝기의 회색을 조금 섞어 눈에 덜 튀게 */
  function ink(f, g) { const c = rgb(f, g), q = lum(c); return c.map(v => v + (q - v) * .24); }
  /* 바탕색 c 를 밝기는 그대로 두고 물빛 쪽으로 k 만큼 물들인다 */
  const lum = c => c[0] * .3 + c[1] * .59 + c[2] * .11;
  function tint(c, f, k) { const w = rgb(f, 4), q = lum(c) / Math.max(1, lum(w)); return c.map((v, i) => v + (w[i] * q - v) * k); }
  /* 지도 한 장. box [서, 동, 남, 북](도), w×h 화소, merc 면 메르카토르. f(눈금) → [r, g, b, a]. 같은 것은 열흘 동안 다시 쓴다.
     inner 를 주면 그 상자 밖(해안선을 그리지 않는 여백)은 바깥으로 갈수록 옅어진다(뭍과 흙탕물의 색도 쓰지 않는다) */
  function map(id, box, w, h, ms, f, merc, inner) {
    const k = id + '|' + key(ms), had = kept.get(k); if (had) return had; for (const q of kept.keys()) if (q.split('|')[0] === String(id)) kept.delete(q);
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const x = cv.getContext('2d'), im = x.createImageData(w, h), D = im.data, W = when(ms), L = []; for (let i = 0; i <= 400; i++) L.push(f(1 + i / 20));
    const M = l => Math.log(Math.tan(Math.PI / 4 + l * Math.PI / 360)), a = merc ? M(box[3]) : 0, b = merc ? M(box[2]) : 0;
    for (let j = 0, o = 0; j < h; j++) { const v = (j + .5) / h, la = merc ? (Math.atan(Math.exp(a + (b - a) * v)) * 360 / Math.PI - 90) : box[3] + (box[2] - box[3]) * v; for (let i = 0; i < w; i++, o += 4) { const lo = box[0] + (box[1] - box[0]) * (i + .5) / w, u = at(lo, la, ms, W), e = inner ? Math.min(1, (lo - box[0]) / (inner[0] - box[0]), (box[1] - lo) / (box[1] - inner[1]), (la - box[2]) / (inner[2] - box[2]), (box[3] - la) / (box[3] - inner[3])) : 1, c = L[Math.round(((e < 1 && u > 5 ? 5 : u) - 1) * 20)]; D[o] = c[0]; D[o + 1] = c[1]; D[o + 2] = c[2]; D[o + 3] = c[3] * e; } }
    x.putImageData(im, 0, 0); kept.set(k, cv); return cv;
  }
  return { at, rgb, ink, tint, map, key };
})();
