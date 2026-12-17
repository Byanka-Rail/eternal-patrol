// node bench.js <html> <out.json> [cases.json]  — headless auto-battle bench.
// Each case: {scn, diff, seed, era?, doctrine?}. The battle is opened through the quick-battle UI (same options the player gets),
// auto mission is switched on, approvals are granted at once, and the engine is stepped in a tight loop until the outcome.
const {chromium}=require('playwright'); const fs=require('fs');
const [html,out,casesFile]=process.argv.slice(2);
const CASES=JSON.parse(fs.readFileSync(casesFile));
const PAR=+(process.env.PAR||2), LIMIT=+(process.env.LIMIT||7200);
async function runCase(browser,cs){
  const p=await (await browser.newContext({viewport:{width:412,height:915}})).newPage();
  const errs=[]; p.on('pageerror',e=>errs.push(e.message));
  await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });           // no UI loop: we step the engine ourselves
  await p.goto('file://'+html); await p.waitForTimeout(1200);
  await p.evaluate(cs=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click(); return !!e;};
    c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]');
    if(cs.era){ const e=document.querySelector('[data-era="'+cs.era+'"]'); if(e) e.click(); }
    document.getElementById('qSeed').value=String(cs.seed); document.getElementById('qWeather').value=cs.wx||'clear'; c('#diffGo'); },cs);
  await p.waitForTimeout(600);
  const res=await p.evaluate(async ([cs,LIMIT])=>{
    const U=window.UBOAT, g=U.state(); if(!g) return {err:'no game'};
    U.setAskApproach(!!cs.ask); U.startAutoMission(cs.doctrine?{doctrine:cs.doctrine}:{});
    const log=[]; let lastState=null, approvals=0, decisions=0; const stateSec={}; const t0=performance.now();
    const boat0={x:g.boat.x,y:g.boat.y};
    while(!g.outcome && g.time<LIMIT){
      g.timeScale=1; g._acc=0;
      for(let i=0;i<10;i++){ if(g.outcome||!g.running) break; g._acc=0.1001; U.advance(0.0001); }
      if(g.pendingApproval){ U.approveAttack(); approvals++; }
      if(g.pendingDecision){ decisions++; const o=g.pendingDecision.options||[]; U.decideApproach(g.pendingDecision.auto||'AMBUSH'); }
      const m=g.autoMission; const st=m.enabled?m.state:'OFF';
      stateSec[st]=(stateSec[st]||0)+1;
      if(st!==lastState){ log.push([Math.round(g.time),st,(m._why||m.abortReason||'')+'']); lastState=st; }
      if(!g.running && !g.outcome) break;
      if(performance.now()-t0>150000) { log.push([Math.round(g.time),'WALLCLOCK','']); break; }
    }
    const a=U.aar(), f=U.funnel(), shots=U.shots();
    const why={}; for(const s of shots){ const k=s.result||s.why||s.miss||'?'; why[k]=(why[k]||0)+1; }
    return {outcome:a.outcome,reason:a.reason,t:Math.round(g.time),sunk:a.sunkCount,tons:Math.round(a.sunkTons),fired:a.torpFired,hit:a.torpHit,dud:a.torpDud,
      hp:Math.round(g.boat.hp),dcNear:a.dcNear,detSec:Math.round(a.detectedSec||0),approvals,decisions,stateSec,log:log.slice(0,80),nlog:log.length,
      funnel:{fired:f.fired,hit:f.hit,detected:f.detected,dcFirst:f.dcFirst,repositions:f.repositions,cycles:f.cycles,transitions:f.transitions,fireDec:f.fireDec,modeSec:f.modeSec,longHunt:f.longHunt,evadeReason:f.evadeReason,lastFireScore:f.lastFireScore,periUp:f.periUp},
      shots:shots.slice(0,40), why, torpLeft:(g.boat.torpedoes!=null?g.boat.torpedoes:null), wall:Math.round(performance.now()-t0), enabled:g.autoMission.enabled};
  },[cs,LIMIT]);
  await p.context().close();
  return Object.assign({cs,errs:errs.slice(0,3)},res);
}
(async()=>{ const b=await chromium.launch(); const results=[]; let i=0;
  async function worker(){ while(i<CASES.length){ const cs=CASES[i++]; try{ const r=await runCase(b,cs); results.push(r);
      console.log(cs.scn,cs.diff,cs.seed,cs.doctrine||'-','→',r.outcome,'t',r.t,'sunk',r.sunk,'fired',r.fired,'hit',r.hit,'hp',r.hp,'wall',r.wall,(r.errs||[]).join('|')); }
    catch(e){ console.log('FAIL',JSON.stringify(cs),e.message.slice(0,200)); results.push({cs,err:e.message}); } } }
  await Promise.all(Array.from({length:PAR},worker));
  fs.writeFileSync(out,JSON.stringify(results)); await b.close(); })();
