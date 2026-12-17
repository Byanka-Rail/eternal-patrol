const {chromium}=require('playwright');
const [html,casesF]=process.argv.slice(2); const cases=JSON.parse(require('fs').readFileSync(casesF));
(async()=>{ const b=await chromium.launch(); const out=[];
  for(const cs of cases){ const p=await (await b.newContext()).newPage(); await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });
    await p.goto('file://'+html); await p.waitForTimeout(900);
    const r=await p.evaluate(cs=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click();};
      c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]'); document.getElementById('qSeed').value=String(cs.seed); document.getElementById('qWeather').value='clear'; c('#diffGo');
      const U=window.UBOAT,g=U.state(); U.setAskApproach(false); U.startAutoMission({}); let starts=0, drops=[], was=null, lead=0;
      while(!g.outcome && g.time<7200){ g._acc=0.1001; U.advance(0.0001); if(g.pendingApproval) U.approveAttack(true); if(g.pendingDecision) U.decideApproach(g.pendingDecision.auto);
        const cr=g.escortNet.creep; if(cr&&!was){ starts++; } was=cr;
        for(const pt of (g.replay.asw||[])) if(pt.kind==='PATTERN'&&pt.mode==='CREEP'&&!pt.__c&&pt.effect!=null&&pt.minDistance!=null){ pt.__c=1; drops.push(Math.round(pt.minDistance)+pt.effect[0]); } }
      const pats=(g.replay.asw||[]).filter(x=>x.kind==='PATTERN'); 
      return cs.diff[0]+cs.seed+' '+g.outcome[0]+' doctrines '+g.escorts.map(e=>e.doctrine[0]).join('')+' creepStarts '+starts+' creepDrops '+drops.join(',')+' patterns '+pats.length+' modes '+[...new Set(pats.map(x=>x.mode))].join('/')+' why '+(g._creepWhy||[]).join(' '); },cs);
    out.push(r); await p.close(); }
  console.log(out.join('\n')); await b.close(); })();
