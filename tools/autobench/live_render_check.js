const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const x=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:1.2,isMobile:true,hasTouch:true});
for(const f of process.argv.slice(2)){const p=await x.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.addInitScript(()=>{window.__opener='NIGHT_CHARGE'});await p.goto('file://'+f);await p.waitForTimeout(1200);
await p.evaluate(()=>{const c=s=>document.querySelector(s).click();c('#btnQuick');c('#diffList button[data-diff="NORMAL"]');c('#scnList [data-scn="PATROL"]');document.getElementById('qSeed').value=2;c('#diffGo');});await p.waitForTimeout(800);
await p.evaluate(()=>{document.querySelector('#viewRow button[data-view="chart"]').click();const g=UBOAT.state(),A=g.air;A.x=g.boat.x+1500;A.y=g.boat.y+600;A.reattackAt=1e9;A.seenX=A.x;A.seenY=A.y;A.seenUntil=1e9;});
const t=[];for(let i=0;i<4;i++){await p.waitForTimeout(1500);t.push(await p.evaluate(()=>+UBOAT.state().time.toFixed(1)))}
await p.screenshot({path:'/home/claude/rev/live.png'});console.log(f.split('/').pop(),'time',t,'errs',errs.length,errs[0]||'');await p.close();}await b.close();})();
