import sys;sys.path.insert(0,'/tmp/geo')
from pl import *
def cen(g):
    # 가장 큰 조각의 무게중심
    ps=[g['coordinates']] if g['type']=='Polygon' else g['coordinates'] if g['type']=='MultiPolygon' else None
    if ps is None: return g['coordinates'],0
    best=None;A=0;tot=[0,0,0]
    for p in ps:
        r=np.array(p[0],float);x,y=r[:,0],r[:,1];c=x[:-1]*y[1:]-x[1:]*y[:-1];a=c.sum()/2
        if abs(a)>1e-9:
            q=((x[:-1]+x[1:])*c).sum()/(6*a),((y[:-1]+y[1:])*c).sum()/(6*a)
            if abs(a)>A:A=abs(a);best=q
    b=np.concatenate([np.array(p[0],float) for p in ps]);return best,A
def run(show=False):
  R={}
  for t in G:
    o=[];w,h=G[t][0],GH[t]
    for f in L('geography_marine_polys')+L('geography_regions_polys')+L('geography_regions_points'):
        p=f['properties'];fc=P(p,'featurecla').lower()
        if fc in('range/mtn','plateau','desert','geoarea','coast','plain','delta','basin','continent','valley','waterfall','pole','river','lagoon','wetlands','tundra','gorge','lowland','foothills','depression','lake','isthmus','dragons-be-here','reef') and not (fc=='reef'): continue
        ko=P(p,'name_ko');en=P(p,'name_en') or P(p,'name')
        c,a=cen(f['geometry'])
        if c is None: continue
        x,y=fg(t,*c)
        if not(0<x<w and 0<y<h): continue
        k='S' if fc in('sea','gulf','bay','strait','sound','channel','fjord','ocean','generic','inlet') else 'C' if 'cape' in fc or fc=='peninsula' else 'I'
        o.append((k,P(p,'scalerank'),ko,en,P(p,'name_ja'),x,y,fc))
    R[t]=o
    if show: 
        for k in 'SCI': print(t,k,' '.join(f"{(q[2] or '?').replace(' ','')}/{q[3]}/{q[1]}" for q in sorted(o,key=lambda q:q[1]) if q[0]==k))
  return R
if __name__=='__main__': run(True)
