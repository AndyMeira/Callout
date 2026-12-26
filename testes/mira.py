# python3 mira.py PREFIXO... : lê PREFIXO_dust2_*.json e PREFIXO_mirage_*.json
import glob,sys,json,statistics as st
def km(E):
    ev=sorted((e['tiro'],1) if e.get('tiro') is not None else (max(0,e['dur']),0) for e in E);n=len(ev);S=1
    for t,d in ev:
        if d:
            S*=1-1/n
            if S<=.5:return round(t,2)
        n-=1
for v in sys.argv[1:]:
    for m in('dust2','mirage'):
        o=[]
        for s in('T','CT'):
            E=[e for e in [x for g in glob.glob(f'{v}_{m}_*.json') for x in json.load(open(g))['out']] if e['d']<50 and not e['cego'] and e['s']==s and 'q' in e]
            c=lambda f:(lambda X:f"{100*sum(e['of']<.35 for e in X)/max(1,len(X)):.0f}%")([e for e in E if f(e['q'])])
            o.append(f"{s} certo {c(lambda q:1)} (correndo {c(lambda q:not q['f'] and not q['kn'] and q['mv']==2)}, devagar {c(lambda q:not q['f'] and not q['kn'] and q['mv']==1)}, parado {c(lambda q:not q['f'] and not q['kn'] and q['mv']==0)}) tiro {km(E)} n {len(E)}")
        print(v.ljust(6),m.ljust(6),' || '.join(o))
