# v6.87.1 — result screen alignment: labels never wrap, values right-aligned, score breakdown as a two-column list,
# photo cards in a fixed 2-column grid with equal heights
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)
rep("""        '<div style="font-size:10.5px;color:var(--dim);line-height:1.7;margin-top:6px">' +
        sc.rows.map(r => r.ko + ' ' + (r.v >= 0 ? '+' : '') + r.v +
          (r.note ? ' <span style="opacity:.7">(' + r.note + ')</span>' : '')).join('<br>') +
        '</div>' +""","""        '<div class="epScRows">' +
        sc.rows.map(r => '<div><span>' + r.ko + (r.note ? ' <i>' + r.note + '</i>' : '') + '</span><b>' +
          (r.v >= 0 ? '+' : '') + r.v + '</b></div>').join('') +
        '</div>' +""")
rep("""  function row(k, v) { return '<tr><td>' + k + '</td><td>' + v + '</td></tr>'; }""",
    """  function row(k, v) { return '<tr><td class="k">' + k + '</td><td class="v">' + v + '</td></tr>'; }""")
rep("""  .ov td{ padding:6px 4px; border-bottom:1px solid var(--steel); }""","""  .ov td{ padding:6px 4px; border-bottom:1px solid var(--steel); }
  /* v6.87.1 — 결과표 오와 열: 이름 칸은 줄바꿈 없이 한 폭, 값은 모두 오른쪽 끝에 */
  #endTable{ width:100%; border-collapse:collapse; }
  #endTable td{ vertical-align:baseline; line-height:1.45; }
  #endTable td.k{ white-space:nowrap; width:1%; padding-right:16px; color:var(--dim); }
  #endTable td.v{ text-align:right; }
  #endTable td.v .mini{ margin:0; }
  #endScore .epScRows{ font-size:11px; color:var(--dim); line-height:1.75; margin:8px 0 0; text-align:left; }
  #endScore .epScRows div{ display:flex; justify-content:space-between; gap:12px; border-bottom:1px dotted rgba(120,140,150,.25); }
  #endScore .epScRows i{ font-style:normal; opacity:.7; }
  #endScore .epScRows b{ color:var(--ink); font-weight:600; font-variant-numeric:tabular-nums; }""")
open(p,'w',encoding='utf-8').write(h); print('p12 ok')
