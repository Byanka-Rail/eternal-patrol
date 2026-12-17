const {chromium}=require('playwright');
const [html,casesF]=process.argv.slice(2); const cases=JSON.parse(require('fs').readFileSync(casesF));
(async()=>{ const b=await chromium.launch(); const md=[], eff={}, modes={}; let n=0;
  for(const cs of cases){ const p=await (await b.newContext()).newPage(); await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });
    await p.goto('file://'+html); await p.waitForTimeout(800);
    const r=await p.evaluate(cs=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click();};
      c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]'); document.getElementById('qSeed').value=String(cs.seed); document.getElementById('qWeather').value='clear'; c('#diffGo');
      const U=window.UBOAT,g=U.state(); U.setAskApproach(false); U.startAutoMission({});
      while(!g.outcome && g.time<7200){ g._acc=0.1001; U.advance(0.0001); if(g.pendingApproval) U.approveAttack(true); if(g.pendingDecision) U.decideApproach(g.pendingDecision.auto); }
      return (g.replay.asw||[]).filter(x=>x.kind==='PATTERN').map(x=>({m:x.mode,d:x.minDistance,h:x.minHorizontal,v:x.minVertical,e:x.effect})); },cs);
    for(const x of r){ n++; if(x.d!=null) md.push(x.d); eff[x.e]=(eff[x.e]||0)+1; modes[x.m]=(modes[x.m]||0)+1; } await p.close(); }
  md.sort((a,b)=>a-b); const q=f=>Math.round(md[Math.floor(md.length*f)]);
  console.log('patterns',n,'per game',(n/cases.length).toFixed(1),'minDist q25/50/75',q(.25),q(.5),q(.75),JSON.stringify(eff),JSON.stringify(modes)); await b.close(); })();
