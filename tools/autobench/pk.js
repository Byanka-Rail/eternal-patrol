// 압축본 검사: 풀린 자료가 압축 전 판과 같은가, 푸는 데 얼마나 걸리는가
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const out=[];
for(const f of process.argv.slice(2)){const p=await b.newPage({viewport:{width:412,height:915}});const er=[];p.on('pageerror',e=>er.push(e.message));
const c=await p.context().newCDPSession(p);await c.send('Emulation.setCPUThrottlingRate',{rate:4});
const t=Date.now();await p.goto('file://'+f);await p.waitForTimeout(1500);
const r=await p.evaluate(async()=>{const h=async x=>{const d=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(x)).catch(()=>null);return d?[...new Uint8Array(d)].slice(0,6).join('.'):x.length};
let ms=null;if(window.EP_UNPACK){const t=performance.now();document.querySelectorAll('script[id]').forEach(s=>{const m=/^EP_RUN\("(.*)"\)$/.exec(s.textContent);if(m)EP_UNPACK(m[1])});ms=Math.round(performance.now()-t)}
const n=performance.getEntriesByType('navigation')[0];
return{dcl:Math.round(n.domContentLoadedEventEnd),geo:await h(JSON.stringify(EP_GEO)),i659:await h(JSON.stringify(EP_I18N_V659)),learn:await h(JSON.stringify(UBOAT_LEARNING)),coast:await h(JSON.stringify(['ATLANTIC','MEDITERRANEAN','PACIFIC','EASTPAC'].map(i=>COASTLINES.polygons(i)))),live:typeof LiveLang,unpackMs4x:ms}});
console.log(f.split('/').pop(),JSON.stringify(r),er)}await b.close()})()
