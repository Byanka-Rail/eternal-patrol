"""GitHub Actions 에서 돌린다: 게임 HTML 에 PWA 머리말을 붙여 _site 를 만든다.
원본 ETERNAL_PATROL.html 과 안드로이드 앱은 건드리지 않는다."""
import os, re, shutil, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, '_site'); here = os.path.join(root, 'pwa')
shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
html = open(os.path.join(root, 'ETERNAL_PATROL.html'), encoding='utf-8').read()
m = re.search(r"window\.EP_BUILD='([^']+)'", html); build = m.group(1) if m else 'dev'
head = ('<link rel="manifest" href="manifest.webmanifest">'
        '<link rel="apple-touch-icon" href="apple-touch-icon.png">'
        '<meta name="apple-mobile-web-app-capable" content="yes">'
        '<meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black">'
        '<meta name="apple-mobile-web-app-title" content="Eternal Patrol">'
        '<meta name="theme-color" content="#07151C">')
tail = ("<script id=\"ep-pwa-sw\">if('serviceWorker' in navigator&&location.protocol==='https:')"
        "addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));</script>")
assert '</head>' in html and '</body>' in html
html = html.replace('</head>', head + '</head>', 1)
i = html.rindex('</body>'); html = html[:i] + tail + html[i:]
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html)
for f in os.listdir(here):
    if f.endswith(('.png', '.webmanifest')): shutil.copy(os.path.join(here, f), out)
sw = open(os.path.join(here, 'sw.js'), encoding='utf-8').read().replace('__EP_BUILD__', build)
open(os.path.join(out, 'sw.js'), 'w', encoding='utf-8').write(sw)
open(os.path.join(out, '.nojekyll'), 'w').close()
print('PWA built for v' + build, sorted(os.listdir(out)))
