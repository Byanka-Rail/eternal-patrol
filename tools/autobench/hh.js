// hedgehog statistics over many games
const {chromium}=require('playwright');
const [html,casesF]=process.argv.slice(2); const cases=JSON.parse(require('fs').readFileSync(casesF));
(async()=>{ const b=await chromium.launch(); const all=[];
  for(const cs of cases){ const p=await (await b.newContext()).newPage(); await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });
    await p.goto('file://'+html); await p.waitForTimeout(900);
    const r=await p.evaluate(cs=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click();};
      c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]'); document.getElementById('qSeed').value=String(cs.seed); document.getElementById('qWeather').value='clear'; c('#diffGo');
      const U=window.UBOAT,g=U.state(); U.setAskApproach(false); U.startAutoMission({}); const sal=[]; let dcPat=0, dcHits=0;
      while(!g.outcome && g.time<7200){ g.timeScale=1; g._acc=0.1001; U.advance(0.0001); if(g.pendingApproval) U.approveAttack(true); if(g.pendingDecision) U.decideApproach(g.pendingDecision.auto);
        const hh=g.charges.filter(z=>z.hedgehog&&!z.__s); if(hh.length){ for(const z of hh) z.__s=1; const cx=hh.reduce((a,z)=>a+z.x,0)/hh.length, cy=hh.reduce((a,z)=>a+z.y,0)/hh.length;
          sal.push({t:g.time,h0:g.stats.hhHits||0,hp0:g.boat.hp,err:Math.round(Math.hypot(cx-g.boat.x,cy-g.boat.y)),kn:+(g.boat.speed/U.KNOT).toFixed(1),d:Math.round(g.boat.depth),silent:!!g.boat.silent}); }
        for(const s of sal) if(s.h1==null && g.time-s.t>70){ s.h1=(g.stats.hhHits||0)-s.h0; } }
      for(const s of sal) if(s.h1==null) s.h1=(g.stats.hhHits||0)-s.h0;
      const esc=g.escorts.map(e=>(e.hedgehog?'H':'-')+(e.profile||e.doctrineId||e.skillId||''));
      return {cs, out:g.outcome, reason:g.outcomeReason, sal, esc, era:g.era, esc8:g.escalation}; },cs);
    all.push(r); await p.close(); }
  let n=0,hit=0,k=0; const byD={}; for(const r of all){ for(const s of r.sal){ n++; if(s.h1>0) hit++; k+=s.h1; const key=(s.d<40?'<40':s.d<80?'40-80':s.d<120?'80-120':'120+')+' '+(s.kn<3?'<3kn':s.kn<5?'3-5kn':'5+kn'); const o=byD[key]=byD[key]||[0,0]; o[0]++; if(s.h1>0)o[1]++; } }
  console.log('games',all.length,'hh salvos',n,'salvos with hit',hit,Math.round(hit/n*100)+'%','projectile hits',k,'salvo/game',(n/all.length).toFixed(1));
  for(const kk of Object.keys(byD).sort()) console.log(' ',kk.padEnd(14),byD[kk][0],'salvos',Math.round(byD[kk][1]/byD[kk][0]*100)+'% hit');
  console.log('errs', all.flatMap(r=>r.sal.map(s=>s.err+(s.h1?'*'+s.h1:''))).join(' '));
  console.log(all.map(r=>r.cs.diff[0]+r.cs.seed+':'+r.out[0]+' '+r.esc.join('')+' era'+r.era).join(' | '));
  await b.close(); })();
