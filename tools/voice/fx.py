import numpy as np, math
SR=44100
def biquad(x,b0,b1,b2,a1,a2):
    y=np.zeros_like(x); x1=x2=y1=y2=0.0
    for i in range(len(x)):
        v=b0*x[i]+b1*x1+b2*x2-a1*y1-a2*y2; x2=x1;x1=x[i];y2=y1;y1=v; y[i]=v
    return y
def coef(kind,f,q=0.707,gdb=0):
    w=2*math.pi*f/SR; c=math.cos(w); s=math.sin(w); al=s/(2*q); A=10**(gdb/40)
    if kind=='lp': b=[(1-c)/2,1-c,(1-c)/2]; a=[1+al,-2*c,1-al]
    elif kind=='hp': b=[(1+c)/2,-(1+c),(1+c)/2]; a=[1+al,-2*c,1-al]
    else: b=[1+al*A,-2*c,1-al*A]; a=[1+al/A,-2*c,1-al/A]
    return [b[0]/a[0],b[1]/a[0],b[2]/a[0],a[1]/a[0],a[2]/a[0]]
def f(x,kind,fr,q=0.707,g=0): return biquad(x,*coef(kind,fr,q,g))
def rms(x): return float(np.sqrt(np.mean(x*x))+1e-9)
def trim(x,th=0.0025,pre=0.03,post=0.08):
    fr=int(SR*0.01); n=len(x)//fr
    e=[rms(x[i*fr:(i+1)*fr]) for i in range(n)]
    on=[i for i,v in enumerate(e) if v>th]
    if not on: return x
    a=max(0,on[0]*fr-int(SR*pre)); b=min(len(x),(on[-1]+1)*fr+int(SR*post))
    y=x[a:b].copy(); fl=min(len(y)//4,int(SR*0.008))
    y[:fl]*=np.linspace(0,1,fl); y[-fl:]*=np.linspace(1,0,fl); return y
def delay(x,ms): d=int(SR*ms/1000); y=np.zeros(len(x)+d,dtype=np.float32); y[d:]=x; return y[:len(x)]
def room(x):
    x=np.concatenate([x,np.zeros(int(SR*0.12),dtype=np.float32)])
    y=f(x,'hp',110)
    er=0.20*delay(y,6.5)+0.13*delay(y,11.8)+0.09*delay(y,17.3)
    er=f(er,'lp',3800)
    # small damped comb tail
    d=int(SR*0.0247); t=np.zeros_like(y); lp=0
    for i in range(len(y)):
        fb=t[i-d] if i>=d else 0.0
        lp=lp+0.45*(fb-lp)
        t[i]=y[i]+0.42*lp
    out=y+er+0.07*f(t-y,'lp',3000)
    return out*(rms(x)/rms(out))
def phone(x,seed=3):
    rng=np.random.default_rng(seed)
    pad=int(SR*0.06)
    x=np.concatenate([np.zeros(pad,dtype=np.float32),x,np.zeros(int(SR*0.1),dtype=np.float32)])
    y=f(f(x,'hp',380),'hp',380)
    y=f(f(y,'lp',3100),'lp',3100)
    y=f(y,'pk',1700,1.1,5)
    y=y/ (np.max(np.abs(y))+1e-9)*0.9
    k=2.4; y=np.tanh(k*y)/math.tanh(k)
    y=y+0.18*delay(y,3.1)  # small handset/box resonance
    # line hiss gated by keyed region
    hiss=f(f(rng.standard_normal(len(y)).astype(np.float32),'hp',900),'lp',4000)*0.006
    key=np.zeros(len(y),dtype=np.float32); key[int(pad*0.4):len(y)-int(SR*0.05)]=1
    key=np.convolve(key,np.ones(441)/441,'same')
    y=y+hiss*key
    # key clicks
    for at in [int(pad*0.4), len(y)-int(SR*0.05)]:
        c=f(rng.standard_normal(int(SR*0.006)).astype(np.float32),'hp',1200)*np.linspace(1,0,int(SR*0.006))*0.12
        y[at:at+len(c)]+=c
    y=f(y,'hp',300)
    return (y*(rms(x)/rms(y))*0.95).astype(np.float32)
