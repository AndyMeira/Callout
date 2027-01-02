# alturas por célula a partir do nav oficial: lista de pisos andáveis por célula (coordenadas do jogo)
import json,numpy as np,sys
from matplotlib.path import Path
TR={'dust2':dict(px=-2476,py=3239,sc=4.4,e=.034101,o=5.9287),'mirage':dict(px=-3230,py=1713,sc=5.0,e=.03,o=10.5829)}
def layers(mp,navfile):
  R=TR[mp];W=1024*R['sc'];N=256
  cells=[[] for _ in range(N*N)]
  for a in json.load(open(navfile)):
    c=np.array(a['c'],float);gx=(c[:,0]-R['px'])/W*153.6-76.8;gz=(R['py']-c[:,1])/W*153.6-76.8;gy=R['e']*c[:,2]+R['o']
    A=np.c_[gx,gz,np.ones(len(gx))];coef=np.linalg.lstsq(A,gy,rcond=None)[0]
    poly=Path(np.c_[gx,gz]);c0=max(0,int((gx.min()+76.8)/.6)-1);c1=min(N-1,int((gx.max()+76.8)/.6)+1);r0=max(0,int((gz.min()+76.8)/.6)-1);r1=min(N-1,int((gz.max()+76.8)/.6)+1)
    xs,zs=np.meshgrid((np.arange(c0,c1+1)+.5)*.6-76.8,(np.arange(r0,r1+1)+.5)*.6-76.8)
    pts=np.c_[xs.ravel(),zs.ravel()];m=poly.contains_points(pts,radius=.35)
    for (x,z) in pts[m]:
      k=int((z+76.8)/.6)*N+int((x+76.8)/.6);cells[k].append(coef[0]*x+coef[1]*z+coef[2])
  return cells
if __name__=='__main__':
  mp,nav=sys.argv[1],sys.argv[2];C=layers(mp,nav)
  H=np.full((256*256,4),np.nan)
  for k,v in enumerate(C):
    v=sorted(v);out=[]
    for h in v:
      if not out or h-out[-1]>2.2:out.append(h)
      else:out[-1]=max(out[-1],h)
    for i,h in enumerate(out[:4]):H[k,i]=h
  np.save(f'navH_{mp}.npy',H);print(mp,'células com 2+ pisos',int((~np.isnan(H[:,1])).sum()))
