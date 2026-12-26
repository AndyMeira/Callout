import json,glob,sys
from collections import defaultdict
D=[json.load(open(f)) for f in sorted(glob.glob(sys.argv[1]+'/*.json'))];n=sum(d['rn'] for d in D);A=defaultdict(lambda:[0,0]);E=defaultdict(list)
for d in D:
  for k,v in d['N'].items():A[k][0]+=v['meu'];A[k][1]+=v['rival'];E[k]+=[f"{d['map']}/{d['side']} {x}" for x in d['EX'][k][:3]]
print(n,'rounds; por 10 rounds: meu | rival')
for k,v in sorted(A.items(),key=lambda x:-sum(x[1])):
  print(f"{10*v[0]/n:6.1f} |{10*v[1]/n:6.1f}  {k}");[print('            ',e[:150]) for e in E[k][:5]]
