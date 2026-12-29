import numpy as np, json, sys
sys.path.insert(0,'/tmp/wc'); from proc import xyz
z=np.load('/tmp/wc/hue.npz'); H,B=z['H'],z['B']
FA=np.array([234,227.168,220.977,209.994,190.779,163.084,132.999,109.054,94.037,83.346,74.572,67.957,62.186,56.435,50.665,45.129,39.769,34.906,30.439,26.337,22.741])   # 포렐-울레 1~21 의 색상각
fu=lambda h: np.interp(-h,-FA,np.arange(1,22))
F=np.where(np.isfinite(H),fu(np.nan_to_num(H)),np.nan)       # (6,720,1440)
# 팔레트: 단계마다 실제 반사율 평균 → sRGB(선형)
XR=np.array([[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.2040,1.0570]]); W=np.array([.9505,1,1.089])
pal=[]
f=F.ravel(); b=B.transpose(1,0,2,3).reshape(4,-1)
for k in range(1,22):
    m=np.abs(f-k)<.25 if k>1 else f<1.25
    if m.sum()<40: pal.append(None); continue
    v=b[:,m]; v=np.median(v,1)[:,None]; x=xyz(v)[:,0]; c=XR@(x*W); pal.append([round(float(q),5) for q in c]+[int(m.sum())])
for k,p in enumerate(pal): print(k+1,p)
# 0.5도
G=np.nanmedian if 0 else None
q=F.reshape(6,360,2,720,2).transpose(0,1,3,2,4).reshape(6,360,720,4)
import warnings; warnings.simplefilter('ignore')
q=np.nanmedian(q,-1)
def med3(a):
    s=np.stack([np.roll(np.roll(a,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1)]); m=np.nanmedian(s,0); n=np.isfinite(s).sum(0)
    out=a.copy(); bad=np.isfinite(a)&(n>=4)&(np.abs(a-m)>1.2); out[bad]=m[bad]; return out
q=np.stack([med3(a) for a in q])
land=~np.isfinite(q).any(0)
# 호수와 강은 뺀다: 바다와 이어지지 않은 물
from scipy import ndimage as nd
wat=np.concatenate([~land]*2,1); lb,_=nd.label(wat); big=np.bincount(lb.ravel()); big[0]=0; ok=(big[lb]>400); ok=ok[:,:720]|ok[:,720:]
for (a,b,c,d) in [(36.5,47.5,46.5,55.5),(41,49.5,-93,-75.5)]: ok[int((a+90)*2):int((b+90)*2),int((c+180)*2):int((d+180)*2)]=False      # 카스피해, 오대호
land=~ok; q[:,land]=np.nan
def blur(a,s):
    r=int(s*3)+1; k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); 
    a=sum(k[i+r]*np.roll(a,i,-1) for i in range(-r,r+1)); return sum(k[i+r]*np.roll(a,i,-2) for i in range(-r,r+1))
def fill(a,w,ss):
    o=np.where(w>0,a,0.); done=w>0
    for s in ss:
        n=blur(o*(w>0),s); d=blur((w>0)*1.,s); t=(~done)&(d>1e-3); o=np.where(t,n/np.maximum(d,1e-9),o); done|=t
    return np.where(done,o,2.)
A=np.nanmedian(q,0); A0=fill(np.nan_to_num(A),np.isfinite(A)*1,[1,2.5,7])
w1=np.isfinite(A)*1.; sm=blur(np.nan_to_num(A)*w1,1.3)/np.maximum(blur(w1,1.3),1e-3); t=np.clip((A0-3.2)/2.3,0,1); t=t*t*(3-2*t); A0=np.where(w1>0,sm*(1-t)+A0*t,A0)      # 먼바다의 관측 얼룩만 고른다. 연안은 그대로
# 달마다의 차이: 2도로 뭉쳐서
D=q-A0; w=np.isfinite(D); d0=np.where(w,np.clip(D,-5,5),0)
S=lambda a:a.reshape(6,90,4,180,4).sum((2,4))
n=S(w*1.); s=S(d0); 
n=blur(n,.8); s=blur(s,.8)
s=s+.35*(np.roll(s,1,0)+np.roll(s,-1,0)); n=n+.35*(np.roll(n,1,0)+np.roll(n,-1,0))       # 앞뒤 달을 조금 섞어 빈 달을 메운다
D2=s/(n+2.5); D2-=D2.mean(0)
AB='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
def pack(v):
    o=[];i=0
    while i<len(v):
        j=i
        while j<len(v) and v[j]==v[i] and j-i<4095: j+=1
        r=j-i; o.append(AB[v[i]]*r if r<4 else AB[v[i]]+'!'+AB[r>>6]+AB[r&63]); i=j
    return ''.join(o)
la0,la1=-36,72  # 쓰는 위도
r0,r1=int((la0+90)*2),int((la1+90)*2)
lon=np.arange(720)/2-180
use=((lon>=-162)&(lon<=24))|((lon>=28)&(lon<=180))|(lon<=-172)
Ai=np.clip(np.round(63*(np.clip(A0-1,0,20)/20)**.6),0,63).astype(int)      # 파란 쪽을 촘촘히
# 땅과 안 쓰는 자리는 왼쪽 값을 이어 압축이 잘 되게 한다. 바다에서 두 칸 안쪽까지는 채운 값을 둔다
near=blur((~land)*1.,1)>.02
def hold(r,k,base=16):
    return np.where(k,r,base)
Ar=[hold(Ai[r],near[r]&use) for r in range(r0,r1)]
Di=np.clip(np.round(D2*8)+32,0,63).astype(int)
near2=n.sum(0)>.5
Dr=[hold(Di[m,r],near2[r],32) for m in range(6) for r in range((la0+90)//2,(la1+90)//2)]
pa=pack(np.concatenate(Ar).tolist()); pd=pack(np.concatenate(Dr).tolist()); print(len(pa),len(pd))
json.dump(dict(a=pa,d=pd,pal=pal),open('/tmp/wc/sc.json','w'))
np.savez('/tmp/wc/fu.npz',A=A0,D=D2,land=land)
