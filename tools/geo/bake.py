import sys;sys.path.insert(0,'/tmp/geo')
from pl import *
from rg import cen,run
import cv2,gzip,base64,re
LV=[('K',200),('J',1000),('I',2000),('H',3000),('G',4000),('F',5000),('E',6000),('D',7000),('C',8000),('B',9000),('A',10000)]
et=np.array(gzip.open('/tmp/geo/e20.gz').read().split(),float).reshape(540,-1)
elon=np.array(gzip.open('/tmp/geo/etopo20lons.gz').read().split(),float);elat=np.array(gzip.open('/tmp/geo/etopo20lats.gz').read().split(),float)
print(et.shape,elon[[0,-1]],elat[[0,-1]])
rings={}
for c,l in LV:
    R=[]
    for f in L(f'bathymetry_{c}_{l}'):
        g=f['geometry'];
        for p in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']): R.append([np.array(r,float)[:,:2] for r in p])
    rings[l]=R
OUT={}
for t in G:
    w0,h0,a,b,c0,d0=G[t];per=PER[t];w,h,s=json.load(open(f'/tmp/geo/land_{t}.json'));land=np.frombuffer(s.encode(),np.uint8).reshape(h,w)==49
    SS=4;M={}
    for l in rings:
        im=np.zeros((h*SS,w*SS),np.uint8)
        for poly in rings[l]:
            for sh in ((0,360) if t=='PACIFIC' else (0,)):
                q=[]
                for r in poly:
                    x=(r[:,0]+sh-a)/(b-a)*w0*per*SS;y=(r[:,1]-c0)/(d0-c0)*h0*per*SS;q.append(np.stack([x,y],1))
                X=q[0]
                if X[:,0].max()<0 or X[:,0].min()>w*SS or X[:,1].max()<0 or X[:,1].min()>h*SS: continue
                tmp=np.zeros_like(im);cv2.fillPoly(tmp,[np.round(z).astype(np.int32) for z in q],1);im|=tmp
        M[l]=cv2.resize(im.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)>.5
    lon=a+(np.arange(w)+.5)/(w0*per)*(b-a);lat=c0+(np.arange(h)+.5)/(h0*per)*(d0-c0)
    lo_=np.where(lon<elon[0],lon+360,np.where(lon>elon[-1],lon-360,lon));E=-nd.map_coordinates(et,np.meshgrid(np.interp(lat,elat,np.arange(len(elat))),np.interp(lo_,elon,np.arange(len(elon))),indexing='ij'),order=1)
    px=NMC[t]/per;lv=[0]+[l for _,l in LV];mk=[~land]+[M[l]&~land for _,l in LV]
    for i in range(1,len(mk)): mk[i]&=mk[i-1]
    val=np.zeros((h,w))
    for i in range(len(lv)):
        band=mk[i]&(~mk[i+1] if i+1<len(mk) else True)
        if not band.any(): continue
        lo=lv[i];hi=lv[i+1] if i+1<len(lv) else 11000
        outer=nd.distance_transform_edt(np.pad(mk[i],1,mode='edge'))[1:-1,1:-1] if not mk[i].all() else np.full((h,w),1e3)
        inner=nd.distance_transform_edt(~mk[i+1]) if i+1<len(mk) and mk[i+1].any() else np.full((h,w),1e3)
        tt=outer/(outer+inner);
        if i==0: tt=tt**.62
        D=lo+(hi-lo)*np.where(inner>=1e3,np.minimum(.6,outer*px/200),tt)
        w_=np.clip(np.minimum(outer,inner)*px/16,0,1);w_=w_*w_*(3-2*w_)
        ec=np.clip(E,lo+ (hi-lo)*.04 if lo else 22,hi-(hi-lo)*.04)
        v=D*(1-w_)+ec*w_;val[band]=v[band]
    sm=nd.gaussian_filter(val,.7)/np.maximum(1e-6,nd.gaussian_filter((~land).astype(float),.7))
    val=np.where(land,0,np.maximum(18,sm))
    q=np.where(land,0,np.clip(np.round(1+254*np.log(np.maximum(18,val)/18)/np.log(11000/18)),1,255)).astype(np.uint8)
    OUT[t]=dict(w=w,h=h,per=per,b64=base64.b64encode(q.tobytes()).decode());np.save(f'/tmp/geo/v_{t}.npy',val)
    pr=lambda la,lo2:(lambda x,y:round(val[int(y*per),int(x*per)]))(*fg(t,lo2,la))
    T={'ATLANTIC':[('그랜드뱅크',45.5,-50),('비스케이 붕',47,-4),('비스케이 해분',45.5,-6),('로콜',57.5,-13.7),('중앙해령',50,-30),('북해',55,3)],'MEDITERRANEAN':[('가베스',34,10.7),('시칠리아 해협',37,11.3),('이오니아',36,18),('칼립소',36.5,21.1),('북아드리아',45,13)],'PACIFIC':[('순다붕',3,107),('자바해',-5,110),('황해',36,123.5),('마리아나',11.4,142.3),('일본해구',38,144),('필리핀해구',10,126.7),('루손해협',20.5,121)],'EASTPAC':[('몬터레이',36.7,-122.5),('산타바바라',34.2,-119.9),('심해',35,-140),('워싱턴붕',47,-124.6)]}[t]
    print(t,q.shape,[(n,pr(x,y)) for n,x,y in T])
json.dump(OUT,open('/tmp/geo/bathy.json','w'))
print(sum(len(o['b64']) for o in OUT.values()))
for t in G:
    v=np.load(f'/tmp/geo/v_{t}.npy');cv2.imwrite(f'/tmp/geo/v_{t}.png',cv2.applyColorMap((255*np.log1p(v)/9.4).clip(0,255).astype(np.uint8),cv2.COLORMAP_OCEAN))
