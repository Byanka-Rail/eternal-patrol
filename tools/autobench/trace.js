// node trace.js <html> '<case json>' [every=15]
const {chromium}=require('playwright');
const [html,csj,every]=process.argv.slice(2); const cs=JSON.parse(csj);
(async()=>{ const b=await chromium.launch(); const p=await (await b.newContext({viewport:{width:412,height:915}})).newPage();
  await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });
  await p.goto('file://'+html); await p.waitForTimeout(1200);
  await p.evaluate(cs=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click(); return !!e;};
    c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]');
    document.getElementById('qSeed').value=String(cs.seed); document.getElementById('qWeather').value=cs.wx||'clear'; c('#diffGo'); },cs);
  await p.waitForTimeout(600);
  const res=await p.evaluate(([cs,every])=>{ const U=window.UBOAT, g=U.state(); U.setAskApproach(!!cs.ask); U.startAutoMission(cs.doctrine?{doctrine:cs.doctrine}:{}); const out=[]; let nextT=0, lastRep=0;
    const D=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
    out.push('boat '+g.spec.id+' theater '+g.theater+' night '+(g.night||0).toFixed(2)+' wx '+g.weather.id+' ships '+g.convoy.ships.length+' esc '+g.escorts.length+' startState '+g.startState+' depth0 '+g.boat.depth.toFixed(0));
    while(!g.outcome && g.time<(cs.limit||7200)){ g.timeScale=1; g._acc=0.1001; U.advance(0.0001);
      if(g.pendingApproval){ out.push(Math.round(g.time)+' APPROVE '+JSON.stringify(g.pendingApproval).slice(0,160)); U.approveAttack(); }
      if(g.pendingDecision){ out.push(Math.round(g.time)+' DECISION '+JSON.stringify(g.pendingDecision).slice(0,200)); U.decideApproach(g.pendingDecision.auto||'AMBUSH'); }
      for(const r of g.reports){ if(r.__seen) continue; r.__seen=1; if((r.priority==='P0'||r.priority==='P1') && g.time>=(cs.from||0)) out.push('      '+Math.round(g.time)+' ['+r.priority+'] '+(r.text||'').slice(0,120)); }
      if(g.time>=nextT && g.time>=(cs.from||0)){ nextT=g.time+every; const m=g.autoMission; const es=g.escorts.filter(e=>e.alive).map(e=>Math.round(D(e,g.boat))).sort((a,b)=>a-b); const ms=g.convoy.ships.filter(s=>s.alive).map(s=>Math.round(D(s,g.boat))).sort((a,b)=>a-b);
        out.push(String(Math.round(g.time)).padStart(5)+' '+(m.state+(g.funnel.mode?'/'+g.funnel.mode:'')).padEnd(22)+' d'+g.boat.depth.toFixed(0).padStart(3)+' ord'+String(Math.round(g.orders.depth.value)).padStart(3)+'('+g.orders.depth.source+')'+' '+(g.boat.speed/U.KNOT).toFixed(1)+'kn peri'+(g.boat.periscope?1:0)+' hp'+Math.round(g.boat.hp)+' esc['+es.slice(0,3)+'] mer['+ms.slice(0,3)+'] tgt '+(m.targetContactId||'-')+' torp '+g.torpedoes.length); } }
    out.push('END '+g.outcome+' '+g.outcomeReason+' t'+Math.round(g.time)); return out; },[cs,+(every||15)]);
  console.log(res.join('\n')); await b.close(); })();
