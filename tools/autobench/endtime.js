const {chromium}=require('playwright');
const [html,casesF,out]=process.argv.slice(2); const cases=JSON.parse(require('fs').readFileSync(casesF));
(async()=>{ const b=await chromium.launch(); const res=[]; let i=0;
  async function run(cs){ const p=await (await b.newContext()).newPage(); await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });
    await p.goto('file://'+html); await p.waitForTimeout(600);
    const r=await p.evaluate(cs=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click();};
      c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]'); document.getElementById('qSeed').value=String(cs.seed); const w=document.getElementById('qWeather'); if(w&&cs.weather) w.value=cs.weather; c('#diffGo');
      const U=window.UBOAT,g=U.state(); U.setAskApproach(false); U.startAutoMission({});
      let fire=null,lastFire=null,lastDanger=null,lastShot=0, gripLast=null;
      while(!g.outcome && g.time<7200){ g._acc=0.1001; U.advance(0.0001); if(g.pendingApproval) U.approveAttack(true); if(g.pendingDecision) U.decideApproach(g.pendingDecision.auto);
        const f=g.stats.torpFired||0; if(f>lastShot){ lastShot=f; if(fire==null) fire=g.time; lastFire=g.time; }
        if(g.escorts.some(e=>!e.sunk&&e.alertState==='CONTACT')) gripLast=g.time; }
      const S=g.safety||{};
      return {scn:g.scenarioId||cs.scn,diff:cs.diff,fire,lastFire,end:g.time,outcome:g.outcome,reason:g.outcomeReason,gripLast,lastDanger:g._lastRealDanger||null,everGripped:!!S.everGripped,sunk:g.stats.sunkCount,escorts:g.escorts.length}; },cs);
    await p.close(); return Object.assign({case:cs},r); }
  const PAR=2; const q=cases.slice();
  await Promise.all(Array.from({length:PAR},async()=>{ while(q.length){ const cs=q.shift(); try{ res.push(await run(cs)); }catch(e){ res.push({case:cs,err:String(e)}); } } }));
  require('fs').writeFileSync(out,JSON.stringify(res)); await b.close(); })();
