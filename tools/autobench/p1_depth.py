# v6.85 fix 1 — "hide below the layer" must never turn into "surface".
# LAYER_BELOW is null when the boat cannot safely reach below the thermocline (Gato 90 m, shallow seabed).
# The auto mission passed that null to the depth order, which the engine read as 0 m = surface.
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:70],h.count(a)); h=h.replace(a,b)
# host: always hand the auto mission a usable hide depth
rep("                 LAYER_BELOW: getDepthPreset('LAYER_BELOW'), BOTTOM: getDepthPreset('BOTTOM') },",
    """                 LAYER_BELOW: getDepthPreset('LAYER_BELOW'), BOTTOM: getDepthPreset('BOTTOM'),
                 /* v6.85 — 층 아래로 못 내려가는 배·바다에서도 숨을 깊이는 있어야 한다(없으면 0m = 부상 명령이 됐다) */
                 HIDE: (function () { const lb = getDepthPreset('LAYER_BELOW'); if (lb != null) return lb;
                   const lim = Math.min(safeDepthNow(G.boat) - 12, G.seabed ? G.seabed - 20 : 9999);
                   return Math.max(UB.periscopeDepth + 12, lim); })() },""")
# engine: a depth order without a number is not an order
rep("    stamp(o, Math.max(0, m), source);\n    o.preset = presetId || null;",
    "    if (m == null || !isFinite(m)) return false;          /* v6.85 — 값 없는 심도 명령은 부상(0m)이 아니다 */\n    stamp(o, Math.max(0, m), source);\n    o.preset = presetId || null;")
# decide(): one name for "where we hide"
rep("    const order = (kind, value) => out.push({ type: kind, value: value, source: 'AUTOMISSION' });",
    """    const order = (kind, value) => out.push({ type: kind, value: value, source: 'AUTOMISSION' });
    /* v6.85 — 숨는 깊이. 수온약층 아래가 닿으면 거기, 못 닿으면 이 배가 안전하게 갈 수 있는 가장 깊은 곳. */
    const layerOpen = !!(inp.presets && inp.presets.LAYER_BELOW != null);
    const hideDepth = inp.presets ? (inp.presets.HIDE != null ? inp.presets.HIDE
                    : (inp.presets.LAYER_BELOW != null ? inp.presets.LAYER_BELOW : (inp.presets.PERISCOPE || 14) + 12)) : 40;""")
rep("        order('depth', inp.presets.LAYER_BELOW);\n        order('speed', 2.2);","        order('depth', hideDepth);\n        order('speed', 2.2);")
rep("              ? Math.max(inp.presets.LAYER_BELOW, inp.limits.safeDepth - 15)\n              : inp.presets.LAYER_BELOW);",
    "              ? Math.max(hideDepth, inp.limits.safeDepth - 15)\n              : hideDepth);")
rep("          ? Math.max(pr.LAYER_BELOW, inp.limits.safeDepth - 15) : pr.LAYER_BELOW;","          ? Math.max(hideDepth, inp.limits.safeDepth - 15) : hideDepth;")
rep("          order('depth', (d.depthCharging || d.activeContact) ? deepMax : pr.LAYER_BELOW);","          order('depth', (d.depthCharging || d.activeContact) ? deepMax : hideDepth);")
rep("          order('depth', pr.LAYER_BELOW);\n          order('course', Math.round(away));\n          order('speed', Math.min(doc.transitKn * 0.75, 4.5));",
    "          order('depth', hideDepth);\n          order('course', Math.round(away));\n          order('speed', Math.min(doc.transitKn * 0.75, 4.5));")
rep("order('depth', Math.max(pr.LAYER_BELOW + 15, Math.min(deepMax, pr.LAYER_BELOW + 40)));",
    "order('depth', layerOpen ? Math.max(pr.LAYER_BELOW + 15, Math.min(deepMax, pr.LAYER_BELOW + 40)) : deepMax);", 2)
rep("          const hideEstablished = !!inp.own.bottomed || belowLayer;",
    "          /* 층 아래가 닿지 않는 배는 갈 수 있는 가장 깊은 곳에 닿은 것으로 숨기를 마친다 */\n          const hideEstablished = !!inp.own.bottomed || belowLayer || (!layerOpen && inp.own.depth >= deepMax - 5);")
rep("        order('depth', stayBottom ? inp.presets.BOTTOM : inp.presets.LAYER_BELOW);","        order('depth', stayBottom ? inp.presets.BOTTOM : hideDepth);")
open(p,'w',encoding='utf-8').write(h); print('p1 ok')
