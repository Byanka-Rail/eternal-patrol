import json,math,numpy as np
from scipy import ndimage as nd
exec(open('/tmp/geo/nm.py').read().split('\nfor f in')[0])
PER={'ATLANTIC':20,'MEDITERRANEAN':16,'PACIFIC':30,'EASTPAC':14};NMC={'ATLANTIC':160,'MEDITERRANEAN':80,'PACIFIC':240,'EASTPAC':110}; GH={'ATLANTIC':16,'MEDITERRANEAN':10,'PACIFIC':18,'EASTPAC':20}
def fg(t,lon,lat):
    w,h,a,b,c,d=G[t]
    if t=='PACIFIC' and lon<0: lon+=360
    return (lon-a)/(b-a)*w,(lat-c)/(d-c)*h
def L(f): return json.load(open('/tmp/geo/'+f+'.json'))['features']
def P(p,k): return p.get(k,p.get(k.upper()))
if __name__=='__main__':
  out={}
  for t in G:
    w,h,s=json.load(open(f'/tmp/geo/land_{t}.json'));land=np.frombuffer(s.encode(),np.uint8).reshape(h,w)==49
    per=PER[t];ds=nd.distance_transform_edt(land)*NMC[t]/per
    lab,_=nd.label(~land)
    big=np.bincount(lab.ravel());big[0]=0;main=big.argmax();dsm=nd.distance_transform_edt(lab!=main)*NMC[t]/per
    C=[]
    for f in L('populated_places'):
        p=f['properties'];lon,lat=f['geometry']['coordinates'];x,y=fg(t,lon,lat)
        if not(0<x<w/per and 0<y<h/per): continue
        if dsm[int(y*per),int(x*per)]>14: continue
        C.append((P(p,'pop_max'),P(p,'name_ko') or '?',P(p,'name_en'),P(p,'name_ja'),round(lon,3),round(lat,3),x*NMC[t],y*NMC[t],P(p,'adm0name')))
    C.sort(key=lambda q:-q[0]);K=[]
    gap={'ATLANTIC':60,'MEDITERRANEAN':45,'PACIFIC':75,'EASTPAC':45}[t]
    for c in C:
        if all(math.hypot(c[6]-k[6],c[7]-k[7])>gap for k in K): K.append(c)
    out[t]=[k[1:6] for k in K];print(t,len(C),len(K));print(' '.join(k[1].replace(' ','')+'('+k[2]+')' for k in K))
  json.dump(out,open('/tmp/geo/towns.json','w'),ensure_ascii=False)
