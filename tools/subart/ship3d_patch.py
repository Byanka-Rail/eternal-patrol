import sys, json, base64
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
meta=json.load(open('/home/claude/renders/lspr/spr.json'))
views=[]
for v in meta['views']:
    b=base64.b64encode(open('/home/claude/renders/lspr/spr_%03d.webp'%v['aob'],'rb').read()).decode()
    views.append(dict(v,src=b))
data={'LIBERTY':{'R0':meta['R0'],'ppd':round(meta['ppd'],4),'step':meta['step'],'views':views}}
import glob, os
for jf in sorted(glob.glob('/home/claude/renders/mspr/*.json')+glob.glob('/home/claude/renders/wspr/*.json')+glob.glob('/home/claude/renders/cspr/*.json')+glob.glob('/home/claude/renders/bspr/*.json')+glob.glob('/home/claude/renders/vspr/*.json')):
    cls=os.path.basename(jf)[:-5]; m=json.load(open(jf)); vs=[]
    for v in m['views']:
        vs.append(dict(v,src=base64.b64encode(open(os.path.join(os.path.dirname(jf),'%s_%03d.webp'%(cls,v['aob'])),'rb').read()).decode()))
    data[cls]={'R0':m['R0'],'ppd':round(m['ppd'],4),'step':m['step'],'views':vs}
js='window.EP_SHIP3D_DATA='+json.dumps(data,separators=(',',':'))+';'
def upsert(bid, js):
    global h
    tag='<script id="%s">\n'%bid
    if tag in h:
        a=h.index(tag)+len(tag); b=h.index('\n</script>',a); h=h[:a]+js+h[b:]
    else:
        h=h.replace('</body>', tag+js+'\n</script>\n</body>',1)
upsert('ep-v678-ship3d-data', js)
upsert('ep-v678-ship3d', open('/home/claude/tools/subs/ep_ship3d.js',encoding='utf-8').read())
# engine: pass the true angle on the bow
old="        v.mirror = rel2 > 0;\n"
if 'v.aob = aob;' not in h:
    assert h.count(old)==1; h=h.replace(old, old+"        v.aob = aob;                                         /* v6.78 — 3D 그림이 사각별 장을 고른다 */\n")
old2="      if (!silCanvas(c, spec, { x: x0, waterlineY: waterline, width: w, height: h,\n"
new2="      const drew3d = !!(window.EP_SHIP3D && window.EP_SHIP3D.draw(c, v, { x: x0, waterline: waterline, pxPerDeg: pxPerDeg,\n                       paint: { night: g.night || 0, wx: g.weather.id, vis: g.weather.vis, hor: fxp ? fxp.hor : null, dusk: fxp ? fxp.dusk : null } }));\n      if (!drew3d && !silCanvas(c, spec, { x: x0, waterlineY: waterline, width: w, height: h,\n"
if 'const drew3d' not in h:
    assert h.count(old2)==1; h=h.replace(old2,new2)
open(p,'w',encoding='utf-8').write(h); print('ok', len(h))
