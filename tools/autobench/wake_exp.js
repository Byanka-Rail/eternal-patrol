// Controlled experiment: one merchant on a steady course, a perfect firing solution, N trials per configuration.
// Measures hit rate of wake (steam) torpedoes against the wake-spotting evasion, by range, run depth and fan shift.
const {chromium}=require('playwright');
const html=process.argv[2]; const seed=+process.argv[3]||2037;
(async()=>{ const b=await chromium.launch(); const p=await (await b.newContext()).newPage();
  await p.addInitScript(cfg=>{ window.requestAnimationFrame=()=>0; window.__cfg=cfg; },require('fs').readFileSync(process.argv[4]||'/tmp/cfg1.json','utf8'));
  await p.goto('file://'+html); await p.waitForTimeout(1200);
  const res=await p.evaluate(async seed=>{ const out=[]; const c=s=>{const e=document.querySelector(s); if(e) e.click(); return !!e;};
    const U=window.UBOAT;
    function fresh(n){ c('#btnQuick'); c('#diffList button[data-diff="EASY"]'); c('#scnList [data-scn="LONE"]'); document.getElementById('qSeed').value=String(seed); document.getElementById('qWeather').value='clear'; c('#diffGo'); const g=U.state(); U.seedRandom(1000+n*7919); return g; }
    function trial(n,cfg){ const g=fresh(n); const KN=U.KNOT; for(const e of g.escorts){ e.alive=false; e.sunk=true; e.x=9e5; }
      const s=g.convoy.ships[0]; for(const o of g.convoy.ships) if(o!==s){ o.alive=false; o.x=8e5; }
      if(cfg.night!=null) g.night=cfg.night; const bt=g.boat; bt.depth=U.UB.periscopeDepth; g.orders.depth.value=bt.depth; bt.speed=0; g.orders.speed.value=0; bt.heading=0; g.orders.heading.value=0;
      const ta=(cfg.track||90)*Math.PI/180;                 // track angle: 90 = beam shot
      s.heading=(cfg.track||90); s.speed=(cfg.kn||8)*KN; s.zigzag=false; s.zigUntil=1e9; s.sawWake=false;
      // place ship so that it crosses dead ahead at range R when the torpedoes arrive (roughly): start it back along its track
      const R=cfg.R, tof=R/U.UB.torpedoSpeed; s.x=bt.x - Math.sin(ta)*s.speed*tof; s.y=bt.y+R - Math.cos(ta)*s.speed*tof;
      // contact with exact solution
      let ct=g.contacts.find(z=>z.unitId===s.id); if(!ct){ g.contacts[0].unitId=s.id; ct=g.contacts[0]; }
      ct.obs=[{t:g.time,x:s.x,y:s.y}]; ct.courseEstimate=s.heading; ct.speedEstimate=s.speed; ct.solutionConfidence=0.95; ct.rangeEstimate=Math.hypot(s.x-bt.x,s.y-bt.y); ct.visualUpdatedAt=g.time; ct.rangeError=cfg.rerr||40; ct.aspect=1; ct.apparentLen=(s.len||110);
      const tubes=[]; for(let i=0;i<bt.torp.bowLoaded.length && tubes.length<cfg.n;i++) if(bt.torp.bowLoaded[i] && i<(bt.torp.bow||U.UB.tubes)){ if(cfg.type) bt.torp.tubeType[i]=cfg.type; tubes.push(i); }
      ct.rangeEstimate=Math.hypot(s.x-bt.x,s.y-bt.y);
      let autoOffs=null; if(cfg.auto){ const AM=window.AutoMission; const info={wake:true,wakeSpeed:U.UB.torpedoSpeed}; const pos={x:s.x,y:s.y}; const tof=Math.max(10,ct.rangeEstimate/U.UB.torpedoSpeed); const plan=AM.fanPlan(ct,tof,g.time,tubes.length)||{offsets:tubes.map((_,i)=>(i-(tubes.length-1)/2)*60)}; const vis=g.weather.vis,night=g.night||0,sea=g.weather.sea||1; const env={wakeSeeM:2000*(0.35+0.65*vis)*(1-0.75*night)*Math.min(1,Math.max(0.55,1.15-0.12*sea))}; const aim=AM.wakeAim({x:bt.x,y:bt.y},pos,ct,info,env); autoOffs=AM.wakeFan(plan,aim,ct,tof,g.time); window.__lastOffs=autoOffs.map(Math.round).join(',')+' aim '+(aim?aim.map(Math.round).join('/'):'-'); cfg.offs=autoOffs; }
      const fan=cfg.offs?{offsets:cfg.offs.slice(0,tubes.length),width:Math.max(...cfg.offs)-Math.min(...cfg.offs),ok:true}:null;
      const hp0=s.hits||0; const r=U.fire(tubes,cfg.depth,ct.id,fan); if(!r||r.ok===false) return {err:r&&r.err};
      let guard=0; while(g.torpedoes.some(t=>!t.dead) && guard++<4000){ g.timeScale=1; g._acc=0.1001; U.advance(0.0001); ct.obs[0].t=g.time; }
      const sh=U.shots(); return {hits:(s.hits||0)-hp0, sunk:!s.alive, saw:!!s.sawWake, dm:sh.filter(x=>x.depthMiss).length, dud:sh.filter(x=>x.dud).length, draft:s.draft, tons:s.tonnage, len:Math.round(s.len||0)}; }
    const CFG=JSON.parse(window.__cfg||'[]');
    for(const cfg of CFG){ let hit=0,any=0,sunk=0,saw=0,dm=0,dud=0,n=0,err=0,draft=0; for(let i=0;i<cfg.N;i++){ const r=trial(i,cfg); if(r.err){ err++; if(err===1) out.push('ERR '+r.err); continue; } n++; hit+=r.hits; if(r.hits>0) any++; if(r.sunk) sunk++; if(r.saw) saw++; dm+=r.dm; dud+=r.dud; draft=r.draft; }
      out.push(JSON.stringify(cfg).padEnd(86)+' n'+n+' anyHit '+Math.round(any/n*100)+'% hits/salvo '+(hit/n).toFixed(2)+' sunk '+Math.round(sunk/n*100)+'% saw '+Math.round(saw/n*100)+'% depthMiss '+dm+' dud '+dud+' draft '+draft+(cfg.auto?' offs '+window.__lastOffs:'')); }
    return out; },seed).catch(e=>['EVAL '+e.message]);
  console.log(res.join('\n')); await b.close(); })();
