/* v6.91.0 선체 압궤 경고 — 안전심도 아래에 있는 동안 화면 위에 붉은 띠를 띄운다.
   배속은 묶지 않는다. 선체가 곧 무너질 때만 엔진이 시계를 붙들고, 이 띠가 그 이유를 말한다. */
(function(){
  const css=`#epHullWarn{position:fixed;left:50%;top:calc(env(safe-area-inset-top,0px) + 54px);transform:translateX(-50%);z-index:60;
    pointer-events:none;display:none;min-width:270px;max-width:94vw;white-space:nowrap;padding:7px 14px 8px;border-radius:8px;
    background:rgba(70,8,8,.86);border:1px solid #d33;box-shadow:0 0 0 1px rgba(0,0,0,.5),0 0 18px rgba(220,40,40,.35);
    color:#ffd9d4;font:600 12.5px/1.35 system-ui,-apple-system,"Noto Sans KR",sans-serif;text-align:center}
  #epHullWarn.on{display:block}
  #epHullWarn .t{font-size:13.5px;letter-spacing:.04em;color:#fff}
  #epHullWarn .m{margin-top:3px;font-weight:500;color:#f3b7ae;font-variant-numeric:tabular-nums}
  #epHullWarn .bar{position:relative;height:5px;margin-top:6px;border-radius:3px;background:rgba(255,255,255,.12);overflow:hidden}
  #epHullWarn .bar i{position:absolute;left:0;top:0;bottom:0;background:linear-gradient(90deg,#f0a04b,#e33)}
  #epHullWarn.crit{animation:epHullPulse .9s ease-in-out infinite}
  @keyframes epHullPulse{50%{background:rgba(120,10,10,.94);border-color:#ff6b5e}}`;
  const st=document.createElement('style'); st.textContent=css; document.head.appendChild(st);
  const el=document.createElement('div'); el.id='epHullWarn';
  el.innerHTML='<div class="t"></div><div class="m"></div><div class="bar"><i></i></div>';
  document.body.appendChild(el);
  const T=el.querySelector('.t'), M=el.querySelector('.m'), B=el.querySelector('.bar i');
  function mmss(s){ s=Math.max(0,Math.round(s)); const m=Math.floor(s/60); return m>=60?'1시간 이상':(m?m+'분 ':'')+(s%60)+'초'; }
  function tick(){
    let h=null; try{ h=window.UBOAT&&window.UBOAT.hullStatus&&window.UBOAT.hullStatus(); }catch(e){}
    const show=!!(h&&!h.outcome&&h.zone==='CRUSH');
    el.classList.toggle('on',show);
    if(!show) return;
    const crit=h.life!=null&&h.life<600;
    el.classList.toggle('crit',crit);
    T.textContent=crit?'⚠ 선체 붕괴 임박 — 상승':'⚠ 선체 압궤 진행 중';
    const life=h.life==null?'':' · 예상 '+mmss(h.life);
    M.textContent='심도 '+Math.round(h.depth)+'m / 안전 '+Math.round(h.safe)+' · 압궤 '+Math.round(h.crush)+' · 선체 '+Math.round(h.hp)+'%'+life;
    B.style.width=Math.round(Math.max(0,Math.min(1,h.risk))*100)+'%';
  }
  setInterval(tick,250);
})();
