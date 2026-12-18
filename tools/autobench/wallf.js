const {chromium}=require('playwright');
const [html,casesF,out,autoTime]=process.argv.slice(2); const cases=JSON.parse(require('fs').readFileSync(casesF));
(async()=>{ const b=await chromium.launch(); const res=[];
  async function run(cs){ const p=await (await b.newContext()).newPage(); await p.addInitScript(()=>{ window.requestAnimationFrame=()=>0; });
    await p.goto('file://'+html); await p.waitForTimeout(600);
    const r=await p.evaluate(([cs,autoTime])=>{ const c=s=>{const e=document.querySelector(s); if(e) e.click();};
      c('#btnQuick'); c('#diffList button[data-diff="'+cs.diff+'"]'); c('#scnList [data-scn="'+cs.scn+'"]'); document.getElementById('qSeed').value=String(cs.seed); const w=document.getElementById('qWeather'); if(w&&cs.weather) w.value=cs.weather; c('#diffGo');
      const U=window.UBOAT,g=U.state(); window.__faults=0; U.on((k,d)=>{ if(k==='fault'&&!(d&&d.fixed)) window.__faults++; }); U.setAskApproach(false); U.startAutoMission({});
      if(autoTime==='0'){ U.setAutoTime&&U.setAutoTime(false); U.requestTimeScale(64); }
      let wall=0, wallAfter=0, fire=null; const by={}; let ackT=0;
      while(!g.outcome && g.time<7200){ const tc=g.timeControl;
        if(tc.brakeUntilAck){ ackT+=0.1; if(ackT>3){ try{U.ackBrake&&U.ackBrake();}catch(e){} tc.brakeUntilAck=false; ackT=0; } }
        g._acc=0.1001; U.advance(0.0001); if(g.pendingApproval) U.approveAttack(true); if(g.pendingDecision) U.decideApproach(g.pendingDecision.auto);
        if(fire==null && (g.stats.torpFired||0)>0) fire=g.time;
        const eff=Math.max(1,tc.effective||1); const dw=0.1/eff; wall+=dw;
        if(fire!=null){ wallAfter+=dw; const k=(tc.capReason||('×'+eff)); by[k]=(by[k]||0)+dw; } }
      return {fire,end:g.time,wall,wallAfter,by,outcome:g.outcome,faults:window.__faults||0}; },[cs,autoTime]);
    await p.close(); return Object.assign({case:cs},r); }
  const q=cases.slice(); await Promise.all([0,1].map(async()=>{ while(q.length){ const cs=q.shift(); res.push(await run(cs)); } }));
  require('fs').writeFileSync(out,JSON.stringify(res)); await b.close(); })();
