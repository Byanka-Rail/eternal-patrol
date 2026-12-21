const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const [opener,scn,seeds,auto]=[process.argv[2],process.argv[3],process.argv[4].split(',').map(Number),process.argv[5]==='1'];
for(const seed of seeds){ const p=await (await b.newContext()).newPage(); const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript((o)=>{ window.requestAnimationFrame=()=>0; window.__opener=(o==='none'?false:o); },opener); await p.goto('file:///home/claude/eternal-patrol/ETERNAL_PATROL.html');await p.waitForTimeout(700);
 const r=await p.evaluate(([seed,scn,auto])=>{const c=s=>{const e=document.querySelector(s); if(e) e.click();};c('#btnQuick');c('#diffList button[data-diff="NORMAL"]');c('#scnList [data-scn="'+scn+'"]');document.getElementById('qSeed').value=String(seed);c('#diffGo');
  const U=UBOAT,g=U.state(), A=g.air, b=g.boat; const info={op:g.opener, bat:+b.battery.toFixed(2), d:b.depth, night:g.night, air:A&&(A.label+' '+A.radar+'/'+A.rwr+' '+Math.round(Math.hypot(A.x-b.x,A.y-b.y))),
   esc:g.escorts.map(e=>Math.round(Math.hypot(e.x-b.x,e.y-b.y))).join('/'), conv:g.convoy.ships.length?Math.round(Math.min(...g.convoy.ships.map(m=>Math.hypot(m.x-b.x,m.y-b.y)))):null};
  const reps=[]; U.on((k,d)=>{ if(k==='report'&&/항공|Metox|Naxos|SD|견시|폭뢰가|충전|수상 항해/.test(d.text)) reps.push(Math.round(g.time)+' '+d.text.slice(0,34)+' d'+Math.round(b.depth)); });
  if(auto){ U.setAskApproach(false); U.startAutoMission({}); }
  let diveAt=null; for(let i=0;i<40000&&!g.outcome;i++){ g._acc=0.1001; U.advance(0.0001); if(g.pendingApproval) U.approveAttack(true); if(g.pendingDecision) U.decideApproach(g.pendingDecision.auto); if(diveAt==null&&b.depth>15) diveAt=Math.round(g.time);}
  info.dive=diveAt; info.st=g.autoMission&&g.autoMission.state; info.fired=g.stats.torpFired; info.sunk=g.convoy.ships.filter(m=>!m.alive).length; info.end=Math.round(g.time/60)+'m '+(g.outcome||'')+' '+(g.outcomeReason||'').slice(0,26); info.hp=Math.round(b.hp); info.bat2=+b.battery.toFixed(2); info.drops=A?A.drops:0; info.reps=reps.slice(0,6); return info; },[seed,scn,auto]);
 console.log(JSON.stringify(r), errs.slice(0,2).join('|')); await p.close(); }
await b.close();})();
