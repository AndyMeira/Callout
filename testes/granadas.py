# python3 granadas.py PREFIXO : lê PREFIXO_dust2_*.json e PREFIXO_mirage_*.json
import json,glob,sys
B=sys.argv[1]
def load(p):
    r=0;g=[]
    for f in glob.glob(p):
        d=json.load(open(f));r+=d['r'];g+=d['g']
    return r,g
med=lambda a:sorted(a)[len(a)//2] if a else None
pc=lambda a,h:100*sum(map(h,a))/max(1,len(a))
R={}
for m in('dust2','mirage'):
    for w,p in(('BOTS',f'{B}_{m}_*.json'),):
        r,g=load(p)
        if not r:continue
        for s in('T','CT'):
            F=[q for q in g if q['k']=='flash' and q['s']==s];S=[q for q in g if q['k']=='smoke' and q['s']==s];M=[q for q in g if q['k']=='molly' and q['s']==s];H=[q for q in g if q['k']=='he' and q['s']==s]
            big=lambda q:any(z>=1 for z in q['e'])
            c=[q for q in F if q['near']>=1 and not q['pp']]
            print(f"{m:6} {s:2} {w} por round F {len(F)/r:.1f} S {len(S)/r:.1f} M {len(M)/r:.1f} H {len(H)/r:.1f} || FLASH cega inimigo>=1s {pc(F,big):.0f}% (>=2 {pc(F,lambda q:sum(z>=1 for z in q['e'])>=2):.0f}%) cega colega {pc(F,lambda q:any(z>=1 for z in q['a'])):.0f}% | colega avança>=5u em 2s {pc(c,lambda q:q['adv'][1]>=5):.0f}% (qdo cegou {pc([q for q in c if big(q)],lambda q:q['adv'][1]>=5):.0f}%) | morto cego/flash {100*sum(q['kb'] for q in F)/max(1,len(F)):.0f}% abate 2s {pc(F,lambda q:q['ek']>0):.0f}% x perde {pc(F,lambda q:q['ak']>0):.0f}%")
            print(f"          SMOKE colega entra<8u {pc(S,lambda q:q['in'] is not None):.0f}% em mediana {med([q['in'] for q in S if q['in'] is not None])}s | MOLLY inimigo<6u ao cair {pc(M,lambda q:q['e0'] is not None and q['e0']<6):.0f}%, chega depois {pc(M,lambda q:bool(q['ein'])):.0f}%, dano {pc(M,lambda q:q['dm']>0):.0f}% médio {sum(q['dm'] for q in M)/max(1,len(M)):.1f} em colega {pc(M,lambda q:q['am']>0):.0f}% | HE dano {pc(H,lambda q:q['dm']>0):.0f}% médio {sum(q['dm'] for q in H)/max(1,len(H)):.1f}"+(f" | tabela F {pc([q for q in F if q.get('wall') is not None],lambda q:q['wall']>0):.0f}% S {pc([q for q in S if q.get('wall') is not None],lambda q:q['wall']>0):.0f}% M {pc([q for q in M if q.get('wall') is not None],lambda q:q['wall']>0):.0f}%" if w=='BOTS' else ''))
