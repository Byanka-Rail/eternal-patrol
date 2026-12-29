// node make.js <sc.json> <나갈 파일>
const fs=require('fs'),d=JSON.parse(fs.readFileSync(process.argv[2]));let p=d.pal.slice();
for(let i=0;i<21;i++)if(!p[i])p[i]=p[i-1]||p[i+1];
fs.writeFileSync(process.argv[3],fs.readFileSync(__dirname+'/head.js','utf8')+"const SEACOL = (() => {\n  const PAL = "+JSON.stringify(p.map(q=>q.slice(0,3).map(v=>Math.round(v*1e4))))+",\n    YEAR = '"+d.a+"',\n    SEASON = '"+d.d+"';\n"+fs.readFileSync(__dirname+'/body.js','utf8'));
