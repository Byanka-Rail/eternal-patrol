# 해색 자료 모으기: 센티널-3 OLCI WRR(1km) 네 띠를 0.25도 칸으로 평균해 궤도마다 저장
import h5py, numpy as np, subprocess, re, sys, os, shutil
from concurrent.futures import ProcessPoolExecutor
B='https://meeo-s3.s3.amazonaws.com/'; OUT='/tmp/wc/out/'
def ls(pre):
    x=subprocess.run(['curl','-s','-m','40',B+'?list-type=2&delimiter=/&max-keys=400&prefix='+pre],capture_output=True,text=True).stdout
    return [p for p in re.findall(r'<Prefix>([^<]+)</Prefix>',x) if p.endswith('.SEN3/')]
def rd(f,n):
    h=h5py.File(f,'r')[n]; v=h[:]; return v
def one(a):
    p,tag=a; o=OUT+tag+'.npz'
    if os.path.exists(o): return 'skip'
    d='/tmp/wc/dl/'+tag; os.makedirs(d,exist_ok=True)
    try:
        fs=['Oa03_reflectance','Oa04_reflectance','Oa06_reflectance','Oa08_reflectance','tie_geo_coordinates']
        ps=[subprocess.Popen(['curl','-s','-f','--retry','3','-m','200','-o',f'{d}/{f}.nc',B+p+f+'.nc']) for f in fs]
        if any(q.wait() for q in ps): return 'dl '+tag
        la=rd(d+'/tie_geo_coordinates.nc','latitude')*1e-6; lo=rd(d+'/tie_geo_coordinates.nc','longitude')*1e-6
        bs=[rd(f'{d}/{f}.nc',f) for f in fs[:4]]; nc=bs[0].shape[1]
        ok=np.ones(bs[0].shape,bool)
        for b in bs: ok&=b!=65535
        r,c=np.nonzero(ok); st=(nc-1)/(la.shape[1]-1); t=c/st; i=np.minimum(t.astype(int),la.shape[1]-2); u=t-i
        a0=la[r,i]; La=a0+(la[r,i+1]-a0)*u; l0=lo[r,i]; dl=lo[r,i+1]-l0; dl=(dl+540)%360-180; Lo=(l0+dl*u+540)%360-180
        v=[b[r,c].astype('f4')*1.8311106e-05-.2 for b in bs]
        g=(v[1]>1e-3)&(v[2]>5e-4)&(v[0]>0)&(La>-50)&(La<72)
        k=((La[g]+90)*4).astype(int)*1440+((Lo[g]+180)*4).astype(int)%1440
        n=np.bincount(k,minlength=720*1440); idx=np.nonzero(n>=12)[0]
        S=np.stack([np.bincount(k,w[g],720*1440)[idx]/n[idx] for w in v]).astype('f4')
        np.savez(o,idx=idx.astype('i4'),S=S,n=n[idx].astype('i4')); return 'ok'
    except Exception as e: return tag+' '+repr(e)
    finally: shutil.rmtree(d,ignore_errors=True)
if __name__=='__main__':
    J=[]
    for d in (4,14,24,9,19,28):
        for m in (2,4,6,8,10,12):
            for p in ls(f'NTC/S3A/OL_2_WRR___/2023/{m:02d}/{d:02d}/'):
                J.append((p,f'{m:02d}_{d:02d}_'+p.split('____')[1][9:15]))
    print(len(J),flush=True)
    with ProcessPoolExecutor(5) as ex:
        for i,r in enumerate(ex.map(one,J)):
            if r not in('ok','skip') or i%25==0: print(i,r,flush=True)
