import sys,re
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
js=open('/home/claude/tools/voice/epspeech.js',encoding='utf-8').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:60],s.count(old)); s=s.replace(old,new)
# 1) markup: fx row after voice mode note
rep('''<div class="startOptNote" id="voiceModeNoteV6241">웹판 또는 음성팩 미설치 상태에서는 기존 텍스트 보고만 사용합니다.</div>''',
'''<div class="startOptNote" id="voiceModeNoteV6241">웹판 또는 음성팩 미설치 상태에서는 기존 텍스트 보고만 사용합니다.</div>
<div class="lampRow" id="voiceFxRowV689" style="margin-top:7px">
<button class="mini on" data-voice-fx="auto">자리 소리</button>
<button class="mini" data-voice-fx="off">맨 목소리</button>
</div>
<div class="startOptNote" id="voiceFxNoteV689">부장·항해사는 발령소 안 육성, 청음수·어뢰실·기관실·손상통제는 함내 전화로 들립니다.</div>''')
# 2) EPSpeech module before EPVoice
rep('''  window.EPVoice = (function(){''', js.rstrip()+'\n\n  window.EPVoice = (function(){')
# 3) state + fx/tag helpers
rep('''    let mode='off';
    let stressUntilReal=0;''','''    let mode='off';
    let stressUntilReal=0;
    /* v6.89.0 소리 자리 — 곁에서 말하는 사람과 함내 전화로 부르는 사람을 귀로 구분한다 */
    const FX_KEY='ep.voice.fx.v689';
    const FX_ROLE={exec:'room',nav:'room',hydro:'phone',weap:'phone',eng:'phone',dc:'phone'};
    let fxMode='auto', lastTagAt=0;
    try{ const f=localStorage.getItem(FX_KEY); if(f==='off'||f==='auto') fxMode=f; }catch(e){}
    function fxFor(who){ return fxMode==='off'?'dry':(FX_ROLE[who]||'room'); }
    function setFx(v){
      fxMode=v==='off'?'off':'auto'; try{localStorage.setItem(FX_KEY,fxMode);}catch(e){}
      document.querySelectorAll('#voiceFxRowV689 [data-voice-fx]').forEach(b=>b.classList.toggle('on',b.dataset.voiceFx===fxMode));
      const n=document.getElementById('voiceFxNoteV689');
      if(n) n.textContent=fxMode==='off'?'모든 승조원이 효과 없는 맨 목소리로 말합니다.':'부장·항해사는 발령소 안 육성, 청음수·어뢰실·기관실·손상통제는 함내 전화로 들립니다.';
      return fxMode;
    }
    /* 숨·한숨은 드물게 — 매번 붙으면 연기가 된다. 12초 안에는 다시 넣지 않는다. */
    function tagFor(r,mood){
      if(!status.tags) return '';
      const now=Date.now(); if(now-lastTagAt<12000) return '';
      const p=String(r&&r.priority||'P2'), who=String(r&&r.who||''), t=String(r&&r.text||'');
      let tag='';
      if(p==='P0'&&mood==='URGENT'&&/^(hydro|exec|weap|nav)$/.test(who)&&Math.random()<0.5) tag='<breath> ';
      else if(mood==='STRAINED'&&/^(dc|eng)$/.test(who)&&Math.random()<0.4) tag='<sigh> ';
      else if(p!=='P0'&&/(멎었|멀어집니다|멀어지는|떨쳐|따돌|벗어났|조용해)/.test(t)&&Math.random()<0.5) tag='<sigh> ';
      if(tag) lastTagAt=now;
      return tag;
    }''')
# 4) speechText → EPSpeech
rep('''    function speechText(text){
      let s=String(text==null?'':text)''','''    function speechText(text){
      if(window.EPSpeech) try{ return window.EPSpeech.convert(text); }catch(e){}
      let s=String(text==null?'':text)''')
# 5) nativeSpeak with fx
rep('''      const n=native(); if(!n) return false;
      /* v6.30.1 음높이''','''      const n=native(); if(!n) return false;
      if(n.speakStyled3){
        n.speakStyled3(String(role),String(voice),String(text||''),String(priority||'P2'),
          Number(style.speed||1),Number(style.gain||1)*voiceVolume,Number(style.pauseMs||0),String(style.mood||'CALM'),Number(style.pitch||1),String(style.fx||'dry'));
        return true;
      }
      /* v6.30.1 음높이''')
# 6) onReport
rep('''        const st=styledArgs(r);
        return nativeSpeak(r.who,st.voice,speechText(r.text),r.priority,st);''','''        const st=styledArgs(r); st.fx=fxFor(r.who);
        return nativeSpeak(r.who,st.voice,tagFor(r,st.mood)+speechText(r.text),r.priority,st);''')
# testMood
rep('''        const st=styledArgs(fake,mood);
        nativeSpeak('exec','M2',speechText(sample),fake.priority,st);''','''        const st=styledArgs(fake,mood); st.fx=fxFor('exec');
        nativeSpeak('exec','M2',speechText(sample),fake.priority,st);''')
# boot binding
rep('''      const tb=document.getElementById('voiceTestBtnV6241'); if(tb)tb.addEventListener('click',test);''','''      const tb=document.getElementById('voiceTestBtnV6241'); if(tb)tb.addEventListener('click',test);
      document.querySelectorAll('#voiceFxRowV689 [data-voice-fx]').forEach(b=>b.addEventListener('click',()=>setFx(b.dataset.voiceFx)));
      setFx(fxMode);''')
# export
rep('''    return {boot,refresh,nativeStatus:parseStatus,onReport,''','''    return {boot,refresh,nativeStatus:parseStatus,onReport,fxFor,setFx,getFx:()=>fxMode,speechText,''')
# 7) voice tune per-role test uses fx + speech conversion
rep('''    try { if (n.clearError) n.clearError();
      if (n.speakStyled2 && Math.abs((cfg.pitch || 1) - 1) > 0.004)''','''    try { if (n.clearError) n.clearError();
      if (n.speakStyled3) { n.speakStyled3(r.id, cfg.voice, v.speechText ? v.speechText(r.line) : r.line, 'P1', speed, gain, m.pauseMs, 'CALM', cfg.pitch || 1, v.fxFor ? v.fxFor(r.id) : 'dry'); return; }
      if (n.speakStyled2 && Math.abs((cfg.pitch || 1) - 1) > 0.004)''')
# tune sample lines → naval numbers in display too
rep("line: '침로 이삼공, 속력 사 노트 유지합니다.'","line: '침로 둘삼공, 속력 사 노트 유지합니다.'")
rep("line: '청음, 방위 이삼공에 스크류 소리. 느린 대형 스크류입니다.'","line: '청음, 방위 둘삼공에 스크류 소리. 느린 대형 스크류입니다.'")
open(p,'w',encoding='utf-8').write(s)
print('ok')
