const {chromium}=require('playwright');
const [html,csj]=process.argv.slice(2); const cs=JSON.parse(csj);
(async()=>{ const b=await chromium.launch(); const p=await (await b.newContext()).newPage(); await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });
  await p.goto('file://'+html); await p.waitForTimeout(1000);
  const r=await p.evaluate(cs=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click();};
    c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]'); document.getElementById('qSeed').value=String(cs.seed); document.getElementById('qWeather').value='clear'; c('#diffGo');
    const U=window.UBOAT,g=U.state(); U.setAskApproach(false); U.startAutoMission({}); const out=[]; let last='', real=0; const byTs={};
    while(!g.outcome && g.time<7200){ const tc=g.timeControl; const eff=Math.max(tc.effective,0.5); g._acc=0.1001; U.advance(0.0001); real+=0.1/eff; byTs[tc.effective]=(byTs[tc.effective]||0)+0.1/eff;
      if(g.pendingApproval) U.approveAttack(true); if(g.pendingDecision) U.decideApproach(g.pendingDecision.auto);
      const k=g.autoMission.state+' ×'+tc.requested+(tc.effective!==tc.requested?'(eff ×'+tc.effective+(tc.capReason?' '+tc.capReason:'')+')':''); if(k!==last){ out.push(Math.round(g.time)+'s  '+k); last=k; } }
    out.push('END '+g.outcome+' game '+Math.round(g.time)+'s → real '+Math.round(real)+'s; real seconds by eff scale '+JSON.stringify(Object.fromEntries(Object.entries(byTs).map(([k,v])=>[k,Math.round(v)]))));
    return out; },cs);
  console.log(r.join('\n')); await b.close(); })();
