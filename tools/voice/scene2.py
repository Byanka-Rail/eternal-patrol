# 실제 게임 로그(하드 호송선단 2024) 한 토막을 그대로 합성 — 역할 목소리·분위기·소리 자리·음량까지 게임과 같은 규칙
import sys, numpy as np
sys.path.insert(0,'/home/claude/vtest')
from st3 import synth, save, SR
from fx import trim, room, phone
ROLE={'exec':('M2',0.93,1.0),'nav':('M5',0.95,1.0),'hydro':('M3',0.98,1.0),'weap':('M4',0.96,0.93),'eng':('M5',0.92,0.94),'dc':('M1',0.98,0.89)}
MOOD={'CALM':(0.98,0.88,120,0.99),'ALERT':(1.04,0.95,70,0.99),'URGENT':(1.12,1.0,25,1.0),'STRAINED':(0.93,0.88,150,0.97),'QUIET':(0.92,0.62,180,0.965)}
FX={'exec':room,'nav':room}
def pitch(w,f):
    n=int((len(w)-1)/f); return np.interp(np.arange(n)*f,np.arange(len(w)),w).astype(np.float32)
S=[
    ('hydro','ALERT','청음. 신규 접촉 씨 칠, 방위 둘하나육. 고속 스크류.',0.6),
    ('weap','ALERT','해법 나왔습니다. 구십이 퍼센트, 사격 준비 끝.',0.2),
    ('exec','URGENT','승인! 세 발. 쏴라.',0.05),('weap','URGENT','발사!',2.2),
    ('weap','URGENT','명중! 명중입니다.',0.05),('hydro','ALERT','선체가 부서지는 소리. 가라앉습니다.',0.05),('exec','ALERT','격침 확인.',2.0),
    ('hydro','URGENT','<breath> 우현! 잡혔습니다.',0.02),('exec','URGENT','정숙! 아무도 움직이지 마.',1.6),
    ('hydro','URGENT','폭뢰 투하! 여섯 발.',0.02),('exec','URGENT','폭뢰다! 충격 대비.',2.6),
    ('eng','URGENT','심도 백이십오! 리벳이 웁니다.',0.02),('nav','URGENT','한계입니다! 더는 못 내려갑니다.',2.4),
    ('hydro','QUIET','머리 위를 넘어갔습니다...',1.4),
    ('hydro','QUIET','<breath> 탐신음은 멀리서... 느린 스크류 하나가, 머리 위로 옵니다.',2.0),
    ('hydro','QUIET','<sigh> 멀어집니다. 지금입니다.',0.1),('exec','QUIET','좋아... 빠진다.',1.0)]
out=[]; vol=0.8
for who,mood,text,gap in S:
    v,base,rp=ROLE[who]; sp,g,pause,pm=MOOD[mood]; pm=pm*rp
    w,_=synth(text,v,min(1.35,base*sp)/pm,seed=11); w=pitch(w,pm); w=trim(w)
    w=(FX.get(who,phone))(w)*g*vol
    out+=[w,np.zeros(int(SR*(pause/1000+gap)),dtype=np.float32)]
    print(who,mood,text)
save('/home/claude/vtest/scene2.wav',np.concatenate(out))
