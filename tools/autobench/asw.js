const {chromium}=require('playwright');
const [html,csj]=process.argv.slice(2); const cs=JSON.parse(csj);
(async()=>{ const b=await chromium.launch(); const p=await (await b.newContext()).newPage();
  await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });
  await p.goto('file://'+html); await p.waitForTimeout(1200);
  const res=await p.evaluate(cs=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click();};
    c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]'); document.getElementById('qSeed').value=String(cs.seed); document.getElementById('qWeather').value='clear'; c('#diffGo');
    const U=window.UBOAT, g=U.state(); U.setAskApproach(false); U.startAutoMission({}); const out=[]; const sp={}; let seen=0;
    out.push('boat '+g.spec.id+' thermo '+JSON.stringify(g.thermo)+' seabed '+g.seabed+' safe '+U.UB.safeDepth+' maxSub '+(U.UB.maxSubmergedSpeed/U.KNOT).toFixed(1)+' esc '+g.escorts.map(e=>e.id+':'+(e.profile||e.skillName||'')+' dc'+e.dcAmmo+' hh'+(e.hhAmmo||0)+(e.hedgehog?'H':'')).join(' '));
    while(!g.outcome && g.time<7200){ g.timeScale=1; g._acc=0.1001; U.advance(0.0001);
      if(g.pendingApproval) U.approveAttack(true); if(g.pendingDecision) U.decideApproach(g.pendingDecision.auto);
      const hh=g.charges.filter(c=>c.hedgehog&&!c.__s); if(hh.length){ for(const c of hh) c.__s=1; const cx=hh.reduce((a,c)=>a+c.x,0)/hh.length, cy=hh.reduce((a,c)=>a+c.y,0)/hh.length; let ne=null,nr=1e9; for(const e of g.escorts){ const r=Math.hypot(e.x-g.boat.x,e.y-g.boat.y); if(r<nr){nr=r;ne=e;} } const brgE=Math.atan2(ne.x-g.boat.x,ne.y-g.boat.y)*180/Math.PI; let rel=((brgE-g.boat.heading+540)%360)-180; const m=g.autoMission._mem||{}; out.push(Math.round(g.time)+' HEDGEHOG n'+hh.length+' from '+ne.id+' escRange '+Math.round(nr)+' escSpd '+(ne.speed/U.KNOT).toFixed(0)+'kn patternCentreErr '+Math.round(Math.hypot(cx-g.boat.x,cy-g.boat.y))+'m boat '+(g.boat.speed/U.KNOT).toFixed(1)+'kn d'+Math.round(g.boat.depth)+' escRelBow '+Math.round(rel)+' st '+g.autoMission.state+'/'+m.evPhase+' hp '+Math.round(g.boat.hp)+' silent '+(g.boat.silent?1:0)); }
      const a=(g.replay&&g.replay.asw)||[]; 
      for(const r of a){ if(r.kind==='PATTERN' && !r.__s){ r.__s=1; const e=g.escorts.find(z=>z.id===r.escort); r.__escR=e?Math.round(Math.hypot(e.x-r.aimX,e.y-r.aimY)):null; r.__kn=(g.boat.speed/U.KNOT).toFixed(1); r.__aimErr=Math.round(Math.hypot(g.boat.x-r.aimX,g.boat.y-r.aimY)); r.__ph=(g.autoMission._mem||{}).evPhase; r.__st=g.autoMission.state; r.__d=Math.round(g.boat.depth); r.__hp=Math.round(g.boat.hp); } } }
    for(const r of (g.replay.asw||[])) if(r.kind==='PATTERN') out.push('   DC '+Math.round(r.t)+' '+r.escort+' '+r.mode+' age '+Math.round(r.solutionAge)+' escToAim '+r.__escR+'m aimErrAtDrop '+r.__aimErr+'m boat '+r.__kn+'kn d'+r.__d+' guess '+(r.depthGuess==null?'-':Math.round(r.depthGuess))+' st '+r.__st+'/'+r.__ph+' hp '+r.__hp+' → min '+(r.minDistance==null?'-':Math.round(r.minDistance))+' (h '+(r.minHorizontal==null?'-':Math.round(r.minHorizontal))+' v '+(r.minVertical==null?'-':Math.round(r.minVertical))+') '+r.effect);
    out.push('END '+g.outcome+' '+(g.outcomeReason||'')+' t'+Math.round(g.time)); return out; },cs);
  console.log(res.join('\n')); await b.close(); })();
