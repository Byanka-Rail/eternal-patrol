const fs=require('fs'); const r=JSON.parse(fs.readFileSync(process.argv[2]));
const by={}; for(const x of r){ const k=x.cs.scn+' '+x.cs.diff; (by[k]=by[k]||[]).push(x); }
const pct=(a,b)=>b?Math.round(a/b*100)+'%':'-';
console.log('scn diff      n  WIN DRAW LOSE | sunk/g  fired/g hit%  | dead  avgT  det%  | noShot');
const tot={n:0,W:0,D:0,L:0,sunk:0,fired:0,hit:0,dead:0,noshot:0};
for(const k of Object.keys(by)){ const g=by[k]; const n=g.length; const W=g.filter(x=>x.outcome==='WIN').length,D=g.filter(x=>x.outcome==='DRAW').length,L=g.filter(x=>x.outcome==='LOSE').length;
  const sunk=g.reduce((a,x)=>a+(x.sunk||0),0), fired=g.reduce((a,x)=>a+(x.fired||0),0), hit=g.reduce((a,x)=>a+(x.hit||0),0);
  const dead=g.filter(x=>x.hp<=0).length, T=Math.round(g.reduce((a,x)=>a+x.t,0)/n), det=g.filter(x=>x.funnel&&x.funnel.detected!=null).length, ns=g.filter(x=>!x.fired).length;
  console.log(k.padEnd(18),String(n).padStart(2),String(W).padStart(4),String(D).padStart(4),String(L).padStart(4),'|',(sunk/n).toFixed(2).padStart(5),(fired/n).toFixed(1).padStart(7),pct(hit,fired).padStart(5),'|',String(dead).padStart(3),String(T).padStart(6),pct(det,n).padStart(5),'|',ns);
  if(!/PATROL|WARSHIP/.test(k)){ tot.n+=n;tot.W+=W;tot.D+=D;tot.L+=L;tot.sunk+=sunk;tot.fired+=fired;tot.hit+=hit;tot.dead+=dead;tot.noshot+=ns; } }
console.log('MERCHANT TOTAL'.padEnd(18),tot.n,' W',tot.W,'D',tot.D,'L',tot.L,'| sunk/g',(tot.sunk/tot.n).toFixed(2),'fired/g',(tot.fired/tot.n).toFixed(1),'hit',pct(tot.hit,tot.fired),'| dead',tot.dead,'noShot',tot.noshot);
const why={}; let shots=0; for(const x of r) for(const s of (x.shots||[])){ why[s.cause]=(why[s.cause]||0)+1; shots++; }
console.log('salvo causes',shots,JSON.stringify(why));
const reasons={}; for(const x of r){ const k=x.outcome+': '+(x.reason||'').replace(/[0-9,.]+/g,'#').slice(0,60); reasons[k]=(reasons[k]||0)+1; }
for(const [k,v] of Object.entries(reasons).sort((a,b)=>b[1]-a[1]).slice(0,25)) console.log(String(v).padStart(4),k);
const ss={}; let tt=0; for(const x of r) if(!/PATROL|WARSHIP/.test(x.cs.scn)) for(const [k,v] of Object.entries(x.stateSec||{})){ ss[k]=(ss[k]||0)+v; tt+=v; }
console.log('state share (merchant scns):',Object.entries(ss).sort((a,b)=>b[1]-a[1]).map(([k,v])=>k+' '+Math.round(v/tt*100)+'%').join(', '));
