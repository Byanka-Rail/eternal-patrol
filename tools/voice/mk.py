import sys, numpy as np, json, subprocess
sys.path.insert(0,'/home/claude/vtest')
from st3 import synth, save, SR
from fx import trim, room, phone
lines=[('hydro','M1',1.04*1.03,'신규 접촉 C2 — 방위 224도, 저속 대형 스크류.','','phone'),
       ('weap','M3',0.96*1.03,'C1 해법 신뢰도 51%, 침로 108도 8.5kn — 사격 준비됐습니다.','','phone'),
       ('hydro','M1',1.04*1.11,'폭뢰 투하음 — 6발이 떨어진다.','<breath> ','phone'),
       ('dc','M5',1.03*0.91,'후부 구획 침수 통제 중입니다. 곧 막겠습니다.','<sigh> ','phone'),
       ('exec','M2',0.92*1.03,'공격 승인 — C1 3발.','','room')]
conv=json.loads(subprocess.check_output(['node','-e',"global.window={};require('/home/claude/tools/voice/epspeech.js');console.log(JSON.stringify(%s.map(t=>window.EPSpeech.convert(t))))"%json.dumps([l[3] for l in lines])]))
oldp=lambda t: t.replace('—',', ').replace('kn',' 노트').replace('%',' 퍼센트')
A=[];B=[];gap=np.zeros(int(SR*0.5),dtype=np.float32)
for (r,v,sp,t,tag,fx),c in zip(lines,conv):
    w0,_=synth(oldp(t),v,sp,seed=5); A+= [w0,gap]
    w1,_=synth(tag+c,v,sp,seed=5); w1=trim(w1); w1=phone(w1) if fx=='phone' else room(w1); B+=[w1,gap]
    print(r,'|',c)
save('/home/claude/vtest/before.wav',np.concatenate(A)); save('/home/claude/vtest/after.wav',np.concatenate(B))
