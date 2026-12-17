const {chromium}=require('playwright');
const [html,casesF]=process.argv.slice(2); const cases=JSON.parse(require('fs').readFileSync(casesF));
(async()=>{ const b=await chromium.launch(); const tot={};
  for(const cs of cases){ const p=await (await b.newContext()).newPage(); await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });
    await p.goto('file://'+html); await p.waitForTimeout(800);
    const r=await p.evaluate(cs=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click();};
      c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]'); document.getElementById('qSeed').value=String(cs.seed); document.getElementById('qWeather').value='clear'; c('#diffGo');
      const U=window.UBOAT,g=U.state(); U.setAskApproach(false); U.startAutoMission({});
      while(!g.outcome && g.time<7200){ g._acc=0.1001; U.advance(0.0001); if(g.pendingApproval) U.approveAttack(true); if(g.pendingDecision) U.decideApproach(g.pendingDecision.auto); }
      return g._noteStats||{}; },cs);
    for(const k in r) tot[k]=(tot[k]||0)+r[k]; await p.close(); }
  console.log(Object.entries(tot).filter(([k,v])=>/attack|blind|track|reacq/.test(k)).sort((a,b)=>b[1]-a[1]).slice(0,30).map(([k,v])=>k+' '+v).join('\n')); await b.close(); })();
