import sys,re
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
js=open('/home/claude/tools/subs/ep_debrief.js',encoding='utf-8').read()
assert '</script' not in js
blk='<script id="ep-v687-debrief">\n'+js+'\n</script>\n'
if '<script id="ep-v687-debrief">' in h:
    h=re.sub(r'<script id="ep-v687-debrief">.*?</script>\n', lambda m: blk, h, count=1, flags=re.S)
else:
    a='<script id="ep-v682-wreck">'; assert h.count(a)==1; h=h.replace(a, blk+a)
open(p,'w',encoding='utf-8').write(h); print('debrief injected')
