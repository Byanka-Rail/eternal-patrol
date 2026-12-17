import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)
rep("    ui.quick = quickMeta(built);\n","    ui.quick = quickMeta(built); window.EP_LASTQUICK = ui.quick;   /* v6.88 — 한 장 요약이 읽는다 */\n")
rep("    ui.quick = quickMeta(built, { daily: p.key });","    ui.quick = quickMeta(built, { daily: p.key }); window.EP_LASTQUICK = ui.quick;")
rep("    ui.inCampaign = false; ui.quick = null;","    ui.inCampaign = false; ui.quick = null; window.EP_LASTQUICK = null;")
open(p,'w',encoding='utf-8').write(h); print('p13 ok')
