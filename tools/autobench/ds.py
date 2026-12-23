import json,sys,collections as C
r=json.load(open(sys.argv[1]))
for scn in('CONVOY','LONE'):
  for d in('CAUTIOUS','BALANCED','AGGRESSIVE'):
    v=[x for x in r if x['scn']==scn and x['d']==d]
    if v: print(scn,d,len(v),'attacks',dict(sorted(C.Counter(x['n'] for x in v).items())),'avg',round(sum(x['n']for x in v)/len(v),2),'fired',round(sum(x['fired']for x in v)/len(v),1),'sunk',round(sum(x['sunk']for x in v)/len(v),2),dict(C.Counter(x['out'] for x in v)),'min',round(sum(x['t']for x in v)/len(v)))
