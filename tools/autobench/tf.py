import json,re,sys
r=json.load(open('tx.json'))
s=open('/home/claude/eternal-patrol/src/ETERNAL_PATROL.src.html',encoding='utf-8').read()
keys=set()
for m in re.finditer(r'"((?:[^"\\\n]|\\.)*[가-힣](?:[^"\\\n]|\\.)*)": "',s): keys.add(m[1])
n=lambda t: re.sub(r'[\s@]+','',re.sub(r'\{[^}]*\}','@',t.replace('\\"','"')))
K={n(k) for k in keys}
r=[x for x in r if n(x[2]) not in K]
json.dump(r,open('tx2.json','w'),ensure_ascii=False)
from collections import Counter,defaultdict
c=Counter(x[0] for x in r);L=defaultdict(int)
for x in r:L[x[0]]+=len(x[2])
print(len(r));print([(k,v,L[k]) for k,v in c.most_common(45)])
