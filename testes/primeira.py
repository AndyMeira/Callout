# python3 primeira.py PASTA : lê PASTA/dust2.* e PASTA/mirage.*
import json,glob,sys
from collections import Counter
f=lambda v:sum(v)/max(1,len(v));md=lambda v:sorted(v)[len(v)//2] if v else 0
for m in('mirage','dust2'):
  J=[json.load(open(g)) for g in glob.glob(f'{sys.argv[1]}/{m}.*json')];E=[e for j in J for e in j['E']];print('##',m,sum(j['rn'] for j in J),'rounds',len(E),'mortes')
  for s in('CT','T'):
    q=[e for e in E if e['s']==s];n=len(q);a=[e for e in q if e['av'] is not None]
    print(f"  morre {s} {n} | dist {md([e['d'] for e in q]):.0f} | parado {100*f([not e['mv'] for e in q]):.0f}% matador parado {100*f([not e['mk'] for e in q]):.0f}% | matador vê há {md([e['tk'] for e in q]):.2f}s vítima vê há {md([e['tv'] for e in q]):.2f}s | nunca viu {100*f([e['tv']==0 for e in q]):.0f}% | viu depois {100*f([0<e['tv']<e['tk']-.1 for e in q]):.0f}% | olhava a >45° do matador {100*f([e['av']>45 for e in a]):.0f}%  >90° {100*f([e['av']>90 for e in a]):.0f}% | matador já mirando (<15°) {100*f([e['ak']<15 for e in a]):.0f}% vítima {100*f([e['av']<15 for e in a]):.0f}% | cega {100*f([bool(e['fl']) for e in q]):.0f}% | faca {100*f([bool(e['kn']) for e in q]):.0f}% | já ferida {100*f([(e['hp'] or 100)<100 for e in q]):.0f}%")
    print('    passo',Counter(e['st'] for e in q).most_common(5),'fala',Counter(e['say'] for e in q).most_common(6))
    print('    arma vítima',Counter(e['w'] for e in q).most_common(4),'matador',Counter(e['kw'] for e in q).most_common(4));print('    onde',Counter(e['pl']+'<'+e['kl'] for e in q).most_common(7))
