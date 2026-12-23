const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const mode of ['off','on','onThenOff']){const x=await b.newContext({viewport:{width:360,height:780},isMobile:true,hasTouch:true});const p=await x.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+process.argv[2]);await p.waitForTimeout(900);
const tap=()=>p.evaluate(()=>{for(let k=0;k<5;k++)document.getElementById('ttl').click()});
if(mode!=='off')await tap();
await p.evaluate(()=>{document.querySelector('#btnQuick').click();document.querySelector('#scnList [data-scn="CONVOY"]')&&document.querySelector('#scnList [data-scn="CONVOY"]').click();document.getElementById('qSeed').value=3;document.getElementById('diffGo').click()});await p.waitForTimeout(700);
if(mode==='onThenOff'){await tap();await p.waitForTimeout(300);}
const flag=await p.evaluate(()=>UBOAT.aar().devUsed);
await p.evaluate(()=>{const g=UBOAT.state();g.stats.sunkTons=9000;g.stats.sunkCount=2;g.stats.torpHit=2;g.stats.torpFired=3;g.time=300;g.battleLimit=301;g.boat.hp=0;g.running=true;for(let i=0;i<600&&!g.outcome;i++){g._acc=.1001;const tc=g.timeControl;tc.brakeUntilAck=false;UBOAT.advance(.0001)}});await p.waitForTimeout(1200);
const r=await p.evaluate(()=>({out:UBOAT.state().outcome,career:localStorage.getItem('ep.captain.career'),row:[...document.querySelectorAll('#endTable *')].map(e=>e.textContent).find(t=>/개발자 모드/.test(t))||null}));
/* 초계 정산 */
const c=await p.evaluate(m=>{const run=dev=>{Campaign.newPatrol({theater:'ATLANTIC',seed:5});const C=Campaign.state();const e0={id:'x',grid:'AK',route:null,x:C.x,y:C.y};C.pendingEncounter=e0;const h=(C.hunts||[]).length;const d={devUsed:dev,hp:70,torpFired:3,torpHit:2,reserve:2,loaded:1,battery:.5,air:.9,sunkTons:9000,sunkCount:2,sunkList:[{name:'A',tonnage:9000}],sunkTankers:1,sunkTankerTons:5000,elapsed:600,survived:true};const w=d.devUsed?Object.assign({},d,{real:d,sunkTons:0,sunkCount:0,sunkTankers:0,sunkTankerTons:0,sunkList:[],torpHit:0}):d;Campaign.resolveEncounter(w);const q=Campaign.state();return {tons:q.tonnage,kills:q.kills.length,tank:q.tankers,hull:q.hull,res:q.torpReserve,hunts:JSON.stringify(q).split('REVENGE').length-1}};return [run(false),run(true)]});
console.log(mode,flag,JSON.stringify(r),mode==='off'?JSON.stringify(c):'');if(mode==='on')await p.screenshot({path:'dm.png'});await x.close()}
await b.close()})();
