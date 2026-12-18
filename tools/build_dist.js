/* 배포본 만들기 — 원본(주석 많은 ETERNAL_PATROL.html)은 그대로 두고, 앱·업데이트로 나가는 사본만
   각 <script> 의 주석과 공백을 걷어 낸다. 코드 자체(이름·구조)는 바꾸지 않는다(compress·mangle 끔). */
const fs = require('fs'), path = require('path');
const terser = require(path.join(require('child_process').execSync('npm root -g').toString().trim(), 'terser'));
(async () => {
  const [src, out] = process.argv.slice(2);
  let s = fs.readFileSync(src, 'utf8');
  const re = /<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/g;
  const parts = []; let last = 0, m, n = 0, saved = 0, fails = 0;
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
    parts.push('<script' + attrs + '>' + code + '</script>');
    last = re.lastIndex;
  }
  parts.push(s.slice(last));
  const outS = parts.join('');
  fs.writeFileSync(out, outS);
  console.log(JSON.stringify({ scripts: n, fails, savedKB: Math.round(saved / 1024), bytes: Buffer.byteLength(outS) }));
})();
