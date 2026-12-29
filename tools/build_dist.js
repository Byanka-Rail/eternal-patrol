/* 배포본 만들기 — 원본(주석 많은 ETERNAL_PATROL.html)은 그대로 두고, 앱·업데이트로 나가는 사본만
   각 <script> 의 주석과 공백을 걷어 낸다. 코드 자체(이름·구조)는 바꾸지 않는다(compress·mangle 끔). */
const fs = require('fs'), path = require('path');
const zlib = require('zlib');
/* 배포본이 LIMIT 를 넘으면 만들지 않는다.
   한도 30MB: 앱(v7.21.1 부터)은 64MB 까지 열고 받지만, 시험판을 올리는 비공개 페이지가 파일 하나에 32MB 까지다.
   v7.21.0 까지의 옛 앱은 16MB 넘는 게임 파일을 못 연다.
   v7.61.2 까지는 16MB 에 맞추려고 스크립트를 압축해 담았으나(PACK), 켤 때마다 푸느라 느려서 그만둔다. 두 형제 게임만 압축한다. */
const LIMIT = 30 * 1024 * 1024;
const FLEET = { 'ep-fleet-LD': 'LAST_DATUM.html', 'ep-fleet-HT': 'HIGH_TEA.html' };   /* src/fleet/ — 혼자서도 도는 게임 파일을 통째로 압축해 담는다 */
const pack = raw => { const head = Buffer.alloc(4); head.writeUInt32LE(raw.length); return Buffer.concat([head, zlib.deflateRawSync(raw, { level: 9 })]).toString('base64'); };
const UNPACK = `window.EP_UNPACK=function(b64){var bin=atob(b64),n=bin.length,s=new Uint8Array(n),i;for(i=0;i<n;i++)s[i]=bin.charCodeAt(i);
var size=s[0]|s[1]<<8|s[2]<<16|s[3]<<24,o=new Uint8Array(size),op=0,ip=4,bb=0,bc=0;
function bits(k){while(bc<k){bb|=s[ip++]<<bc;bc+=8}var v=bb&((1<<k)-1);bb>>>=k;bc-=k;return v}
function tree(l){var c=new Uint16Array(16),f=new Uint16Array(16),y=new Uint16Array(l.length),i;for(i=0;i<l.length;i++)c[l[i]]++;c[0]=0;for(i=1;i<16;i++)f[i]=f[i-1]+c[i-1];for(i=0;i<l.length;i++)if(l[i])y[f[l[i]]++]=i;return{c:c,y:y}}
function sym(t){var code=0,first=0,idx=0,k,c;for(k=1;k<16;k++){if(!bc){bb=s[ip++];bc=8}code|=bb&1;bb>>>=1;bc--;c=t.c[k];if(code-c<first)return t.y[idx+code-first];idx+=c;first=(first+c)<<1;code<<=1}throw new Error("unpack")}
var LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],LX=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],DX=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13],OR=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
var last,ty,L,D,l,a,b,c,j,v,p,len,d;do{last=bits(1);ty=bits(2);if(ty===0){bb=0;bc=0;len=s[ip]|s[ip+1]<<8;ip+=4;while(len--)o[op++]=s[ip++];continue}
if(ty===1){l=[];for(i=0;i<288;i++)l.push(i<144?8:i<256?9:i<280?7:8);L=tree(l);l=[];for(i=0;i<30;i++)l.push(5);D=tree(l)}else{a=bits(5)+257;b=bits(5)+1;c=bits(4)+4;l=new Uint8Array(19);for(i=0;i<c;i++)l[OR[i]]=bits(3);L=tree(l);l=new Uint8Array(a+b);for(i=0;i<a+b;){v=sym(L);if(v<16)l[i++]=v;else{p=v===16?l[i-1]:0;j=v===16?3+bits(2):v===17?3+bits(3):11+bits(7);while(j--)l[i++]=p}}L=tree(l.subarray(0,a));D=tree(l.subarray(a))}
for(;;){v=sym(L);if(v<256)o[op++]=v;else if(v===256)break;else{v-=257;len=LB[v]+bits(LX[v]);v=sym(D);d=DB[v]+bits(DX[v]);for(p=op-d;len--;)o[op++]=o[p++]}}}while(!last);
if(op!==size)throw new Error("unpack size");return new TextDecoder("utf-8").decode(o)};`;
const terser = require(path.join(require('child_process').execSync('npm root -g').toString().trim(), 'terser'));
(async () => {
  const [src, out] = process.argv.slice(2);
  let s = fs.readFileSync(src, 'utf8');
  const re = /<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/g;
  const parts = []; let last = 0, m, n = 0, saved = 0, fails = 0, fleet = 0, wx = 0;
  while ((m = re.exec(s))) {
    parts.push(s.slice(last, m.index));
    const attrs = m[1], body = m[2];
    let code = body;
    if (!/type=["'](?!text\/javascript|module)/i.test(attrs) && body.trim()) {
      try {
        const r = await terser.minify(body, { compress: false, mangle: false, module: false, ecma: 2020,
          format: { comments: false, beautify: false, ascii_only: false, semicolons: true } });
        if (r.code && r.code.length < body.length) { saved += body.length - r.code.length; code = r.code; n++; }
      } catch (e) { fails++; }
    }
    const id = (attrs.match(/\bid="([^"]+)"/) || [])[1];
    if (id === 'ep-build') code += UNPACK;
    if (FLEET[id]) { /* 승조원 3D 틀은 본편에 있으니 두 게임에서는 뺀다(parent.CREW3D_ENGINE 을 빌린다) */
      const g = fs.readFileSync(path.join(path.dirname(src), 'fleet', FLEET[id]), 'utf8').replace(/(<script id="crew3d-engine">)[\s\S]*?(<\/script>)/, '$1$2').replace(/(<script id="(?:reel|poster|wire|radar)-font">)[\s\S]*?(<\/script>)/g, '$1$2').replace(/\nconst (WXSIM|WXCLOUD|SEACOL) = \(\(\) => \{[\s\S]*?\n\}\)\(\);/g, (_, k) => { wx++; return '\nconst ' + k + ' = window.parent.' + k + ';'; });      /* 기상 시뮬레이터(v7.56)와 물빛 표(v7.63)도 본편 것을 빌린다 */
      code = pack(Buffer.from(g, 'utf8')); fleet++; }
    parts.push('<script' + attrs + '>' + code + '</script>');
    last = re.lastIndex;
  }
  parts.push(s.slice(last));
  /* v7.60 — <style> 의 주석과 들여쓰기도 걷는다. 앞에서 <script> 는 이미 parts 에 따로 담겼으니 그 사이(HTML)만 만진다 */
  for (let i = 0; i < parts.length; i += 2) parts[i] = parts[i].replace(/(<style[^>]*>)([\s\S]*?)(<\/style>)/g, (_, a, c, z) => { const t = c.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\n\s+/g, '\n'); saved += c.length - t.length; return a + t + z; });
  const outS = parts.join(''), size = Buffer.byteLength(outS);
  if (wx !== 6) { console.error('두 게임의 기상 시뮬레이터와 물빛을 못 찾음 ' + wx + '/6'); process.exit(1); }
  if (fleet !== 2) { console.error('형제 게임을 못 담음 ' + fleet + '/2'); process.exit(1); }
  if (size > LIMIT) { console.error('배포본이 너무 큼 ' + size + ' > ' + LIMIT); process.exit(1); }
  fs.writeFileSync(out, outS);
  console.log(JSON.stringify({ scripts: n, fails, savedKB: Math.round(saved / 1024), bytes: Buffer.byteLength(outS) }));
})();
