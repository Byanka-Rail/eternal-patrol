import re,json
s=open('/home/claude/eternal-patrol/src/ETERNAL_PATROL.src.html',encoding='utf-8').read()
H=re.compile('[가-힣]')
def args(i):
  k=i;d=1;q=None;out=[];st=i
  while d and k<len(s) and k-i<3000:
    c=s[k]
    if q:
      if c=='\\':k+=1
      elif c==q:q=None
    elif c in "'\"`":q=c
    elif c in '([{':d+=1
    elif c in ')]}':
      d-=1
      if d==0:break
    elif c==',' and d==1: out.append(s[st:k]);st=k+1
    k+=1
  out.append(s[st:k]);return out
def split(e,op):
  d=0;q=None;o=[];st=0;k=0
  while k<len(e):
    c=e[k]
    if q:
      if c=='\\':k+=1
      elif c==q:q=None
    elif c in "'\"`":q=c
    elif c in '([{':d+=1
    elif c in ')]}':d-=1
    elif c==op and d==0: o.append(e[st:k]);st=k+1
    k+=1
  o.append(e[st:]);return o
def ev(e,dep=0):
  e=re.sub(r'/\*.*?\*/','',e,flags=re.S).strip()
  if dep>6:return ['12']
  p=split(e,'+')
  if len(p)>1:
    r=['']
    for x in p:
      v=ev(x,dep+1); r=[a+b for a in r for b in v][:24]
    return r
  q=split(e,'?')
  if len(q)>=2:
    rest='?'.join(q[1:]); c=split(rest,':')
    if len(c)>=2:
      out=[]
      # simple nested ternary
      a=c[0]; b=':'.join(c[1:])
      return (ev(a,dep+1)+ev(b,dep+1))[:12]
  if e.startswith('(') and e.endswith(')'): return ev(e[1:-1],dep+1)
  m=re.fullmatch(r"'((?:[^'\\]|\\.)*)'",e)
  if m:return [m.group(1).replace("\\'","'").replace('\\n','\n')]
  if e in('null',"undefined"):return ['']
  if re.search(r'\bname\b|\.id\b|brgName',e): return ['C1']
  return ['12']
out=set()
def add(k,e):
  for v in ev(e):
    v=v.strip()
    if H.search(v): out.add(k+'|'+v)
for m in re.finditer(r"\breport\(\s*'?P?",s):
  a=args(s.index('(',m.start())+1)
  if len(a)>=3:add('report',a[2])
for m in re.finditer(r"replayEvent\(",s):
  a=args(m.end())
  if len(a)>=4:add('replay',a[3])
for m in re.finditer(r"\breason:\s*",s):
  a=args(m.end()); add('brake',a[0])
for m in re.finditer(r"\bfinish\(",s):
  a=args(m.end())
  if len(a)>1:add('end',a[1])
for m in re.finditer(r"\blogMsg\(",s): add('log',args(m.end())[0])
for m in re.finditer(r"\bcrisis\w*\(|openCrisis\(",s):
  a=args(m.end())
  if len(a)>1:add('crisis',a[1])
for m in re.finditer(r"type: 'report'[^}]*?text:\s*",s): add('report',args(m.end())[0])
json.dump({'all':sorted(out)},open('tr_all.json','w'),ensure_ascii=False);print(len(out))
