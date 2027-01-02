# portas inteiras: malha pequena só com as portas dos mapas, desenhada sem o corte da "planta limpa".
# Cor = textura original da porta (dd/doortex/*.png, do pak01) x tinta de cada peça (m_vTintColor do .vwnod), gravada nos vértices.
# Uso: python3 mkdoors.py dust2|mirage saida.bin   (na pasta com dd/out_*/world.glb, dd/vw_<mapa>.txt = bloco DATA do n0.vwnod, gridnow_*.json)
import re,json,sys,zlib,struct,glob,numpy as np,fast_simplification as fs
from scipy.spatial import cKDTree
from PIL import Image
M=sys.argv[1];OUT=sys.argv[2]
R={'dust2':dict(px=-2476,py=3239,sc=4.4,e=.034101,o=5.9287),'mirage':dict(px=-3230,py=1713,sc=5.0,e=.03,o=10.5829)}[M];W=1024*R['sc']
def game(V):
    hx,hy,hz=V[:,2]/.0254,V[:,0]/.0254,V[:,1]/.0254
    return np.c_[(hx-R['px'])/W*153.6-76.8,R['e']*hz+R['o'],(R['py']-hy)/W*153.6-76.8]
g=json.load(open({'dust2':'gridnow_dust2.json','mirage':'gridnow_mir.json'}[M]));S=np.array(g['S']).reshape(256,256)!=1;H=np.array(g['HT'],float).reshape(256,256)
def comps(V,I):   # separa em peças ligadas (cada porta é julgada sozinha)
    k=np.round(V/.004).astype(np.int64);u,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel();p=np.arange(len(u))
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    J=inv[I]
    for a,b,c in J:
        ra,rb,rc=f(a),f(b),f(c);p[rb]=ra;p[f(rc)]=ra
    r=np.array([f(a) for a in range(len(u))])[J[:,0]]
    return [I[r==q] for q in np.unique(r)]
def floor_near(a,b):  # chão andável em volta da peça; devolve (chão, tem andável dos dois lados)
    c=(a+b)/2;ex,ez=b[0]-a[0],b[2]-a[2];nx,nz=(1,0) if ex<ez else (0,1);L=[]
    for s in(-1,1):
        q=[]
        for d in np.arange(.3,2.4,.3):
            o=(min(ex,ez)/2+d)*s;C=int((c[0]+nx*o+76.8)/.6);Z=int((c[2]+nz*o+76.8)/.6)
            if 0<=C<256 and 0<=Z<256 and S[Z,C]:q.append(H[Z,C])
        L.append(q)
    return L
def tints():   # tinta por peça: nó -> [rgb,...] na ordem fragment1..N
    L=open(f'dd/vw_{M}.txt',errors='replace').read();T={}
    for b in re.split(r'm_aggregateMeshes = ',L)[1:]:
        n=re.search(r'm_renderableModel = resource:"[^"]*/([^/"]+)\.vmdl"',b)
        if n:T[n.group(1)]=[tuple(map(float,x.split(',')[:3])) for x in re.findall(r'm_vTintColor = \[ ([^\]]+) \]',b[:n.start()])]
    return T
def load():
    f=open(f'dd/out_{"d2" if M=="dust2" else "mir"}/maps/de_{M}/world.glb','rb');f.read(12);n,_=struct.unpack('<II',f.read(8));J=json.loads(f.read(n));f.read(8);o0=f.tell()
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];d,c={5126:('<f4',1),5123:('<u2',1),5125:('<u4',1)}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];w=int(d[2])*k;st=v.get('byteStride',w)
        f.seek(o0+v.get('byteOffset',0)+a.get('byteOffset',0));r=np.frombuffer(f.read(st*a['count']-(st-w)),np.uint8);r=np.r_[r,np.zeros(st-w,np.uint8)].reshape(a['count'],st)[:,:w].copy().view(d)
        return r.reshape(a['count'],k)
    par={c:i for i,x in enumerate(J['nodes']) for c in x.get('children',[])}
    def mat(i):
        x=J['nodes'][i];m=np.eye(4)
        if 'matrix' in x:m=np.array(x['matrix']).reshape(4,4).T
        elif any(k in x for k in('translation','rotation','scale')):
            a,b,c,w=x.get('rotation',[0,0,0,1]);r=np.array([[1-2*(b*b+c*c),2*(a*b-c*w),2*(a*c+b*w)],[2*(a*b+c*w),1-2*(a*a+c*c),2*(b*c-a*w)],[2*(a*c-b*w),2*(b*c+a*w),1-2*(a*a+b*b)]])
            m[:3,:3]=r*np.array(x.get('scale',[1,1,1]));m[:3,3]=x.get('translation',[0,0,0])
        return mat(par[i])@m if i in par else m
    for i,x in enumerate(J['nodes']):
        n=x.get('name','')
        if 'mesh' not in x or not re.search('door|gate',n,re.I) or re.search('awning|refriger|trap_door|corrugated',n):continue
        if M=='dust2' and re.search(r'door_arch_01_0_fragment(2|3)$',n):continue   # postes e vigas do galpão do Long, não são porta
        m=mat(i)
        for q in J['meshes'][x['mesh']]['primitives']:
            I=acc(q['indices']).astype(np.int64).reshape(-1,3);u=np.unique(I);V=acc(q['attributes']['POSITION'])[u].astype(float);UV=acc(q['attributes']['TEXCOORD_0'])[u].astype(float)
            yield n,(np.c_[V,np.ones(len(V))]@m.T)[:,:3],UV,np.searchsorted(u,I)
TX={}
def tex(n,px):
    b=re.sub(r'^n\d+_lr\d+_(agg_merge_)?|_\d+_fragment\d+$|_\d+$','',re.sub(r'_fragment\d+$','',n)).rstrip('_')
    b={'door_a':'doortexture_a','door_c':'doortexture_c','dust_door_46x106_06b':'dust_door_46x106_06_colorb','small_door_b_diffuse':'small_door_b_diffuse','r_dust_blend_rollupdoor_metal_01':'x'}.get(b,b).replace('blend_','')
    if (b,px) not in TX:
        F=sorted(glob.glob(f'dd/doortex/{b}_color*.png')+glob.glob(f'dd/doortex/{b}_diffuse_color*.png'));assert F,(n,b)
        im=Image.open(F[0]).convert('RGB');TX[b,px]=np.asarray(im.resize((px,px*im.size[1]//im.size[0]),Image.BOX)).astype(float)
    return TX[b,px]
def sample(n,UV,px):
    t=tex(n,px);h,w=t.shape[:2];return t[np.floor(UV[:,1]%1*h).astype(int)%h,np.floor(UV[:,0]%1*w).astype(int)%w]
TI=tints()
def tint(n):
    b,k=re.match(r'(.*)_fragment(\d+)$',n).groups();t=TI.get(b);w=.8 if 'door_arch' in n else 1;return w*np.array(t[int(k)-1])/255 if t and int(k)<=len(t) else w*np.ones(3)   # portas grandes: um pouco mais escuras, mesmo tom, para destacar do chão
KEEP=[]
for n,V,UV,I in load():
    for J in comps(V,I):
        G=game(V[np.unique(J)]);a,b=G.min(0),G.max(0)
        if (b-a).max()<.35:continue   # parafuso, maçaneta
        KEEP.append((n,V,J,a,b,UV))
N=len(KEEP);p=list(range(N))
def f(a):
    while p[a]!=a:a=p[a]
    return a
A=np.array([k[3] for k in KEEP]);B=np.array([k[4] for k in KEEP])
for i in range(N):   # folha + batente + verga que se tocam = uma porta
    for j in np.nonzero(((A[i]-.15<B)&(B[i]+.15>A)).all(1))[0]:p[f(int(j))]=f(i)
gr={}
for i in range(N):gr.setdefault(f(i),[]).append(i)
def fine(V,UV,I,mx=.4 if M=='dust2' else .17):   # folha lisa (2 triângulos): divide para a cor da textura aparecer nos vértices
    T=V[I];U=UV[I]
    while True:
        e=np.linalg.norm(T-np.roll(T,-1,1),axis=2);k=e.argmax(1);big=e.max(1)>mx
        if not big.any() or len(T)>2600:break
        r=np.arange(len(T));a,b,c=T[r,k],T[r,(k+1)%3],T[r,(k+2)%3];ua,ub,uc=U[r,k],U[r,(k+1)%3],U[r,(k+2)%3];m=(a+b)/2;um=(ua+ub)/2
        T=np.concatenate([T[~big],np.stack([a,m,c],1)[big],np.stack([m,b,c],1)[big]]);U=np.concatenate([U[~big],np.stack([ua,um,uc],1)[big],np.stack([um,ub,uc],1)[big]])
    return T.reshape(-1,3),U.reshape(-1,2),np.arange(len(T)*3).reshape(-1,3)
BX=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]])
def slat(v):   # peça comprida e fina (ripa, dobradiça) de porta de fachada: vira uma caixa
    c=v.mean(0);_,_,E=np.linalg.svd(v-c,full_matrices=False);q=(v-c)@E.T;a,b=q.min(0),q.max(0);d=b-a
    if d[1]>.3*d[0] or d[1]>.35:return None
    return np.array([[(a,b)[i>>2&1][0],(a,b)[i>>1&1][1],(a,b)[i&1][2]] for i in range(8)])@E+c
pos=[];col=[];idx=[];off=0;ng=0
for ii in gr.values():
    a=A[ii].min(0);b=B[ii].max(0);c=(a+b)/2;w=max(b[0]-a[0],b[2]-a[2])
    if abs(c[0])>74 or abs(c[2])>74 or b[1]-a[1]<1.6:continue
    if any('door_arch' in KEEP[i][0] for i in ii) and w<2.1:continue   # pilar solto
    L=floor_near(a,b);q=L[0]+L[1]
    if not q or not any(abs(h-a[1])<1.3 for h in q):continue
    big=bool(L[0] and L[1]) or w>6;ng+=1;by={}
    for i in ii:by.setdefault(KEEP[i][0],[]).append(i)
    nt=sum(len(KEEP[i][2]) for i in ii);red=min(.96,max(0,1-(9000 if any('door_arch' in KEEP[i][0] for i in ii) else 2200 if big else 500)/nt))
    for n,jj in by.items():
        if not big:   # fachada: ripas viram caixas
            K=[]
            for i in jj:
                V,UV,J=KEEP[i][1],KEEP[i][5],KEEP[i][2];u=np.unique(J);x=slat(V[u]) if len(J)>12 else None
                if x is None:K.append(i);continue
                C=sample(n,UV[u],64).mean(0);pos.append(game(x));col.append(np.tile((C*tint(n)).clip(0,255).round().astype(np.uint8),(8,1)));idx.append(BX+off);off+=8
            jj=K
            if not jj:continue
        V,UV=KEEP[jj[0]][1],KEEP[jj[0]][5];J=np.vstack([KEEP[i][2] for i in jj]);u=np.unique(J);v,uv,t=V[u],UV[u],np.searchsorted(u,J)
        if len(t)<40:v,uv,t=fine(v,uv,t);C=sample(n,uv,96);v2=v
        else:
            c0=sample(n,uv,64);k=np.round(v/.002).astype(np.int64);uu,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel();v2=np.zeros((len(uu),3));v2[inv]=v
            cc=np.zeros((len(uu),3));np.add.at(cc,inv,c0);cc/=np.bincount(inv)[:,None];t=inv[t];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];v0=v2
            if red>0:v2,t=fs.simplify(v2.astype(np.float32),t.astype(np.int32),target_reduction=red,agg=2 if big else 7)
            if not len(t):continue
            v2=np.asarray(v2,float);C=cc[cKDTree(v0).query(v2)[1]]
        k=np.unique(np.c_[np.round(v2/.002),C.round()],axis=0,return_index=True,return_inverse=True);v2,C,t=v2[k[1]],C[k[1]],k[2].ravel()[t]
        if '-v' in sys.argv:print(big,nt,n[14:],len(jj),sum(len(KEEP[i][2]) for i in jj),'->',len(t))
        pos.append(game(v2));col.append((C*tint(n)).clip(0,255).round().astype(np.uint8));idx.append(t+off);off+=len(v2)
pos=np.vstack(pos);col=np.vstack(col);I=np.vstack(idx).astype(np.uint32);mid=np.full(len(pos),254,np.uint8)
q=np.round((pos+[80,20,80])/[160,60,160]*65535).clip(0,65535).astype(np.uint16)
body=np.array([len(pos),I.size],np.uint32).tobytes()+q.tobytes()+col.tobytes()+mid.tobytes();body+=b'\0'*((4-len(body)%4)%4)+I.tobytes()
c=zlib.compressobj(9,zlib.DEFLATED,-15);z=c.compress(body)+c.flush();open(OUT,'wb').write(b'CLD3'+z);print(M,ng,'portas',len(pos),'vértices',len(I),'triângulos',len(z)//1024,'KB, cor média',col.mean(0).round())
