import json,sys,os
for f in sys.argv[1:]:
  L=[json.loads(x) for x in open(f)];g={}
  for r in L:g.setdefault(r['m'],[]).append(r)
  n=len(L);w=sum(r['w']=='CT' for r in L)/n;se=(w*(1-w)/n)**.5
  full=[r for r in L if r['bt']==r['bc']=='full'];ms=open(f.replace('.jsonl','.ms')).read().split('\n')
  print(f"{os.path.basename(f):28} {n} rounds | CT {100*w:.1f}±{100*se:.1f} plant {100*sum(r['p'] for r in L)/n:.0f} 1ª morte CT {100*sum(r['f']=='CT' for r in L)/n:.0f} | cheia×cheia CT {100*sum(r['w']=='CT' for r in full)/max(1,len(full)):.0f} ({len(full)}) | AWP CT {sum(r['aCT'] for r in L)/n:.2f} T {sum(r['aT'] for r in L)/n:.2f} | ms",[x.split()[0] for x in ms if x],'erros',sum(int(x.split()[1]) for x in ms if x))
