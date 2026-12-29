import numpy as np, glob, sys
from collections import defaultdict
M=(2,4,6,8,10,12); N=720*1440
acc={}
wl=np.arange(400,701,10.)
def g(x,m,a,b): return np.exp(-.5*((x-m)/np.where(x<m,a,b))**2)
X=1.056*g(wl,599.8,37.9,31)+.362*g(wl,442,16,26.7)-.065*g(wl,501.1,20.4,26.2)
Y=.821*g(wl,568.8,46.9,40.5)+.286*g(wl,530.9,16.3,31.1)
Z=1.217*g(wl,437,11.8,36)+.681*g(wl,459,26,13.8)
def spec(S):  # S(4,n)
    a,b,c,d=S
    d=np.clip(d,0,None)
    s=np.clip(a/b,.4,1.3); v=np.empty((len(wl),a.size),'f4')
    for i,w in enumerate(wl):
        if w<=442.5: v[i]=a*s**((442.5-w)/47.5*.55)
        elif w<=490: v[i]=a+(b-a)*(w-442.5)/47.5
        elif w<=560: v[i]=b*(c/b)**((w-490)/70)
        elif w<=665: t=(w-560)/105; v[i]=c+(d-c)*(1-(1-t)**1.6)     # 물의 흡수로 580~600nm 에서 먼저 꺾인다
        else: v[i]=d*(1-.5*(w-665)/35)
    return v
def xyz(S):
    v=spec(S); n=Y.sum(); return np.stack([(X[:,None]*v).sum(0)/X.sum(),(Y[:,None]*v).sum(0)/n,(Z[:,None]*v).sum(0)/Z.sum()])
def month(m):
    fs=sorted(glob.glob(f'/tmp/wc/out/{m:02d}_*.npz')); I=[];V=[]
    for f in fs:
        d=np.load(f); I.append(d['idx']); V.append(np.concatenate([d['S'],d['n'][None].astype('f4')]))
    I=np.concatenate(I); V=np.concatenate(V,1)
    x=xyz(V[:4]); s=x.sum(0); hue=np.degrees(np.arctan2(x[1]/s-1/3,x[0]/s-1/3))%360
    # 칸마다 지나간 횟수 가운데값(색상각으로 줄 세움)
    o=np.lexsort((hue,I)); I=I[o]; V=V[:,o]; hue=hue[o]
    u,st,c=np.unique(I,return_index=True,return_counts=True); k=st+(c-1)//2
    H=np.full(N,np.nan,'f4'); H[u]=hue[k]; L=np.full(N,np.nan,'f4'); L[u]=x[1][o][k]
    B=np.full((4,N),np.nan,'f4'); B[:,u]=V[:4,k]
    return H.reshape(720,1440),L.reshape(720,1440),B.reshape(4,720,1440),len(fs)
if __name__=='__main__':
    R=[month(m) for m in M]; print([r[3] for r in R])
    H=np.stack([r[0] for r in R]); np.savez('/tmp/wc/hue.npz',H=H,L=np.stack([r[1] for r in R]),B=np.stack([r[2] for r in R]))
    print('valid',[round(float(np.isfinite(h[160:640]).mean()),2) for h in H])
    P={'아이슬란드 남쪽':(60,-22),'북대서양 한가운데':(50,-30),'비스케이':(45,-7),'그랜드뱅크스':(45,-50),'아조레스 남':(36,-30),'영국해협':(50,-2),'북해 남부':(53,3),'티레니아':(40,12),'이오니아':(36,18),'동지중해':(34,28),'나일 앞':(31.75,31.5),'아드리아 북':(45,13),'황해':(35,123),'동중국해 장강앞':(31,122.6),'쿠로시오':(29,134),'필리핀해':(18,132),'남중국해':(14,114),'일본 동쪽':(40,146),'하와이':(20,-155),'캘리포니아 앞':(36,-122.5),'시애틀 앞':(47,-125),'동태평양 한가운데':(33,-140),'아라비아해 서':(17,58),'페르시아만':(27,51),'벵골만':(14,88),'갠지스 앞':(21.2,89.5),'마르타반':(16,96.5),'인도양 남':(-22,75),'아덴만':(12,47),'믈라카':(3.5,100),'자바해':(-5,111)}
    for k,(a,o) in P.items():
        i=int((a+90)*4); j=int((o+180)*4); w=H[:,i-2:i+3,j-2:j+3]
        print(k,[int(np.nanmedian(q)) if np.isfinite(q).any() else None for q in w])
