// 공통: 전쟁 하나를 만들고 접촉 하나를 놓는다 (진짜 교전과 자동전투가 같은 장면을 쓴다)
const {chromium}=require('playwright');
exports.open=async(html)=>{const b=await chromium.launch({executablePath:process.env.CHROME||undefined,args:['--no-sandbox']});
 const p=await(await b.newContext({viewport:{width:412,height:915}})).newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{window.requestAnimationFrame=()=>0;let a=1;window.__sr=s=>{a=s>>>0||1};Math.random=()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}});
 await p.goto('file://'+html);await p.waitForTimeout(1200);
 await p.evaluate(()=>{window.__scene=cs=>{__sr(cs.s*7919+3);const T=cs.th;War.newWar({theater:T,seed:cs.s*13+5});const w=War.state();w.warDay=cs.mo*30;w.months=cs.mo;
  Campaign.newPatrol(War.patrolOptions());const C=Campaign.state(),TH=THEATERS,rt=TH.THEATERS[T].routes,r0=rt[cs.s%rt.length].pts;const q=r0[Math.floor(r0.length/2)];C.x=q[0];C.y=q[1];C.surfaced=true;C.pendingEncounter=null;C.seabed=TH.seabedAt?TH.seabedAt(T,C.x,C.y):null;
  C.hours=48+cs.s*7%24;if(cs.set)Object.assign(C,cs.set);const e=Campaign._makeEncounter(cs.kind);if(!C.pendingEncounter)C.pendingEncounter=e;return C;}});
 return{b,p,errs}};
exports.cases=n=>{const L=[],TH=['ATLANTIC','MEDITERRANEAN','PACIFIC','EASTPAC','INDIAN'],K=['CONVOY','CONVOY','LONE','STRAGGLER','CONVOY','PATROL','WARSHIP'],D=['CAUTIOUS','BALANCED','AGGRESSIVE'];for(let s=0;s<n;s++)L.push({s,th:TH[s%5],kind:K[Math.floor(s/5)%7],doc:D[Math.floor(s/35)%3],mo:[1,5,9,11.5][(s*7>>2)%4]});return L};
