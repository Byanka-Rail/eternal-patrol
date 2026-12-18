/* v6.91.0 선체 압궤 경고 — 안전심도 아래에 있는 동안 화면 위에 붉은 띠를 띄운다.
   배속은 묶지 않는다. 선체가 곧 무너질 때만 엔진이 시계를 붙들고, 이 띠가 그 이유를 말한다. */
(function(){
  const css=`#epHullWarn{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom,0px) + 122px);   /* v6.93 — 위쪽 긴급 단추 줄(긴급 잠항 등)을 가리지 않게 아래로 */transform:translateX(-50%);z-index:60;
    pointer-events:none;display:none;min-width:270px;max-width:94vw;white-space:nowrap;padding:7px 14px 8px;border-radius:8px;
    background:rgba(70,8,8,.86);border:1px solid #d33;box-shadow:0 0 0 1px rgba(0,0,0,.5),0 0 18px rgba(220,40,40,.35);
    color:#ffd9d4;font:600 12.5px/1.35 system-ui,-apple-system,"Noto Sans KR",sans-serif;text-align:center}
  #epHullWarn.on{display:block}
  #epHullWarn .t{font-size:13.5px;letter-spacing:.04em;color:#fff}
  #epHullWarn .m{margin-top:3px;font-weight:500;color:#f3b7ae;font-variant-numeric:tabular-nums;white-space:pre-line}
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
    const F=h&&h.faults, deep=!!(h&&h.zone==='CRUSH');
    const lines=[];
    if(F&&F.planes){ const P=F.planes; lines.push((P.aft?'함미':'함수')+' 수평타 고착 — '+(P.dir>0?'하강각 ':'상승각 ')+P.ang+'° · 수리 '+mmss(P.left)+(P.dir>0?' · 감속하라':' · 떠오른다')); }
    if(F&&F.floodEnd) lines.push((F.floodEnd>0?'후부':'전부')+' 침수 — '+(F.floodEnd>0?'고물':'이물')+'이 무거움 '+Math.abs(Math.round(h.pitch))+'° · 물 '+Math.round(F.flood*100)+'%');
    if(F&&F.lights>0) lines.push('주 조명 고장 — 비상등 · 복구 '+mmss(F.lights));
    if(F&&F.battery){ const BT=F.battery; lines.push((BT.gas>0.02?'염소가스 — 공기 '+Math.round((F.air||0)*100)+'% · ':'')+'전지 셀 파손 — '+Math.round(BT.lost*100)+'% 상실'+(BT.cut>0?' · 셀 떼어내기 '+mmss(BT.cut):'')); }
    if(F&&F.periscope!=null) lines.push('잠망경 파손 — 물 위에서 수리 '+mmss(Math.max(0,120-F.periscope)));
    if(F&&F.airLeak>0) lines.push('공기 계통 누설 — 수리 '+mmss(F.airLeak));
    const show=!!(h&&!h.outcome&&(deep||lines.length));
    el.classList.toggle('on',show);
    if(!show) return;
    const crit=deep&&h.life!=null&&h.life<600;
    el.classList.toggle('crit',crit||!!(F&&F.planes&&F.planes.dir>0&&h.depth>h.safe-20));
    if(deep){
      T.textContent=crit?'⚠ 선체 붕괴 임박 — 상승':'⚠ 선체 압궤 진행 중';
      const life=h.life==null?'':' · 예상 '+mmss(h.life);
      M.textContent='심도 '+Math.round(h.depth)+'m / 안전 '+Math.round(h.safe)+' · 압궤 '+Math.round(h.crush)+' · 선체 '+Math.round(h.hp)+'%'+life+(lines.length?'\n'+lines.join('\n'):'');
      B.parentNode.style.display=''; B.style.width=Math.round(Math.max(0,Math.min(1,h.risk))*100)+'%';
    } else {
      T.textContent='⚠ '+lines[0].split(' — ')[0];
      M.textContent=[lines[0].split(' — ').slice(1).join(' — ')].concat(lines.slice(1)).join('\n');
      B.parentNode.style.display='none';
    }
  }
  setInterval(tick,250);
})();
