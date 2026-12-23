import json,re,sys
d=json.load(open('tr_all.json'));e=d['out']['o']['en'];j=d['out']['o']['ja']
P=re.compile(r'^(부장|항해사|청음수|관측원|어뢰사관|기관장|손상통제): ')
S={}
for k in set(e)|set(j):
  s,t=k.split('|',1); t=P.sub('',t); t=re.sub('^■ ','',t)
  t=re.sub(r"[A-Z][A-Z'.]+(?: [A-Z][A-Z'.]*)+|[A-Z]{5,}",'<N>',t)
  t=re.sub(r'(<N>|\S+급) ?(중순양함|구축함|수상기모함|경순양함|전함|항공모함)?','<N>' ,t) if '급 ' in t else t
  t=re.sub(r'秋津洲 수상기모함','<N>',t)
  if '보이는 것' in t: t=re.sub(r'보이는 것 — .*?(\. 결심 탭|$)',r'보이는 것 — …\1',t)
  t=re.sub(r'\([CE]#','(C#',t)
  S.setdefault(t,set()).add(s)
L=sorted(S)
print(len(L))
for t in L: print(','.join(sorted(x[:6] for x in S[t])),'|',t)
