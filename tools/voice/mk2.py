import sys, numpy as np, json, subprocess, re
sys.path.insert(0,'/home/claude/vtest')
from st3 import synth, save, SR
from fx import trim, room, phone
def deliver(s,mood):
    if mood=='URGENT':
        s=re.sub(r'[,.]\s*',"! ",s).strip(); s=re.sub(r'!\s*$','!',s)
        if not s.endswith('!'): s+='!'
    elif mood=='ALERT':
        s=re.sub(r'^([^,.!?]+)[,.]',r'\1!',s,count=1)
    return s
def pitch(w,f):
    n=int((len(w)-1)/f); return np.interp(np.arange(n)*f,np.arange(len(w)),w).astype(np.float32)
L=[('hydro','M1',1.04,'신규 접촉 C2 — 방위 224도, 저속 대형 스크류.','ALERT','phone'),
   ('weap','M3',0.96,'C1 해법 신뢰도 51%, 침로 108도 8.5kn — 사격 준비됐습니다.','ALERT','phone'),
   ('hydro','M1',1.04,'폭뢰 투하음 — 6발이 떨어진다.','URGENT','phone'),
   ('dc','M5',1.03,'후부 구획 침수 통제 중입니다. 곧 막겠습니다.','STRAINED','phone'),
   ('exec','M2',0.92,'어뢰 항적 — 우현 30도, 가까워집니다.','URGENT','room')]
OLD={'CALM':0.96,'ALERT':1.03,'URGENT':1.11,'STRAINED':0.91}
NEW={'CALM':(1.0,1.0),'ALERT':(1.08,1.025),'URGENT':(1.2,1.055),'STRAINED':(0.95,0.985)}
conv=json.loads(subprocess.check_output(['node','-e',"global.window={};require('/home/claude/tools/voice/epspeech.js');console.log(JSON.stringify(%s.map(t=>window.EPSpeech.convert(t))))"%json.dumps([l[3] for l in L])]))
A=[];B=[];gap=np.zeros(int(SR*0.45),dtype=np.float32)
for (r,v,sp,t,mood,fx),c in zip(L,conv):
    tag='<breath> ' if mood=='URGENT' and r=='hydro' else ('<sigh> ' if mood=='STRAINED' else '')
    fxf=phone if fx=='phone' else room
    w0,_=synth(tag+c,v,min(1.35,sp*OLD[mood]),seed=5); A+=[fxf(trim(w0)),gap]
    s2,p2=NEW[mood]; txt=tag+deliver(c,mood); spd=min(1.35,sp*s2)
    w1,_=synth(txt,v,spd/p2,seed=5); w1=pitch(w1,p2); B+=[fxf(trim(w1)),gap]
    print(mood,'|',txt)
save('a.wav',np.concatenate(A)); save('b.wav',np.concatenate(B))
