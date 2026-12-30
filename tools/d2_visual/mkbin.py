import pickle,re,numpy as np,fast_simplification as fs,sys
import json
MP=sys.argv[1] if len(sys.argv)>1 else 'dust2'
O=pickle.load(open({'dust2':'d2world.pkl','mirage':'mirworld.pkl'}[MP],'rb'))
GR=json.load(open({'dust2':'../gridnow_dust2.json','mirage':'../gridnow_mir.json'}[MP]));GS=np.array(GR['S']);GH=np.array(GR['HT'])
NAVH=np.load(f'../navH_{MP}.npy')  # pisos andáveis do nav oficial por célula (até 4)
# piso perto: qualquer piso do nav na célula ou vizinhas
NB=NAVH.reshape(256,256,4);NBP=np.pad(NB,((1,1),(1,1),(0,0)),constant_values=np.nan)
NEAR=np.concatenate([NBP[1+dr:257+dr,1+dc:257+dc] for dr in (-1,0,1) for dc in (-1,0,1)],axis=2).reshape(256*256,-1)
CUT=2.6   # acima disto, sobre chão andável, é teto/arco/cobertura
def overhead(P,I):
    T=P[I];cen=T.mean(1);c=((cen[:,0]+76.8)/.6).astype(int).clip(0,255);r=((cen[:,2]+76.8)/.6).astype(int).clip(0,255);k=r*256+c
    nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ln=np.linalg.norm(nrm,axis=1)+1e-9;nrm=nrm/ln[:,None]
    def walk(x,z):
        c=((x+76.8)/.6).astype(int).clip(0,255);r=((z+76.8)/.6).astype(int).clip(0,255);return GS[r*256+c]!=1
    nx,nz=nrm[:,0],nrm[:,2];hl=np.hypot(nx,nz)+1e-9
    both=walk(cen[:,0]+nx/hl*.9,cen[:,2]+nz/hl*.9)&walk(cen[:,0]-nx/hl*.9,cen[:,2]-nz/hl*.9)
    flat=np.abs(nrm[:,1])>.35
    ymin=T[:,:,1].min(1);ymax=T[:,:,1].max(1)
    with np.errstate(invalid='ignore'):
        isfloor=np.nanmin(np.abs(NEAR[k]-ymax[:,None]),axis=1)<.7
    isfloor=np.where(np.isnan(isfloor),False,isfloor)&flat
    return (GS[k]!=1)&(ymin>GH[k]+CUT)&(flat|both)&~isfloor
R={'dust2':dict(px=-2476,py=3239,sc=4.4,e=.034101,o=5.9287),'mirage':dict(px=-3230,py=1713,sc=5.0,e=.03,o=10.5829)}[MP];W=1024*R['sc']
def game(V):
    hx,hy,hz=V[:,2]/.0254,V[:,0]/.0254,V[:,1]/.0254
    return np.c_[(hx-R['px'])/W*153.6-76.8,R['e']*hz+R['o'],(R['py']-hy)/W*153.6-76.8]
def weld(V,I):
    k=np.round(V/0.002).astype(np.int64);u,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel()
    V2=np.zeros((len(u),3));V2[inv]=V;I2=inv[I];I2=I2[(I2[:,0]!=I2[:,1])&(I2[:,1]!=I2[:,2])&(I2[:,0]!=I2[:,2])];return V2,I2
MATS={'dust2':[(r'blocklight|meshset|nomerge',255),(r'metal|container|bars|ac_unit|dish|lamp|lantern|car_|truck|tire|tarp|awning|fabric|cloth|300d',254),
  (r'wood|plank|crate|pallet|door|cart|beam',5),(r'asphalt',1),(r'floortile|brick_ground|tile',3),(r'concrete|stone|curb|step',4),
  (r'sand|ground|dirt|rock',0),(r'plaster|mudbrick|wall|trim|kasbah|brick|arch|column',2)],
 'mirage':[(r'blocklight|meshset|nomerge',255),(r'metal|bars|ac_unit|dish|lamp|lantern|car_|bus|truck|tire|tarp|awning|fabric|cloth|tank|black_simple',254),
  (r'wood|plank|crate|pallet|door|beam|scaffold|ammo',5),(r'blue',3),(r'salmon|pink',4),(r'marble|stonestep|step|curb',1),
  (r'brick|sitebwall|cinder',6),(r'ground|tile|blacktop|sand',0),(r'plaster|top_ver|mid_ver|base|wall|tower|trim|arch',2)]}[MP]
def matid(n):
    for pat,i in MATS:
        if re.search(pat,n):return i
    return 254
pal=[('crate.*painted',(110,140,160)),('plaster_blue|blue',(150,172,190)),('salmo|pink|red_wall',(214,158,138)),('yellow',(222,196,138)),('marble',(226,220,208)),('brick',(178,124,92)),('awning|canopy',(176,92,70)),('crate|pallet|wood|plank|cart|door',(150,105,65)),('tarp|awning|fabric|cloth',(170,120,80)),('metal|container|bars|ac_unit|dish|lamp|lantern|300d|car_|truck|tire',(110,112,115)),
     ('blend|ground|asphalt|floortile|brick_ground|curb',(196,176,140)),('trim|merlon|arch|column|bracket|frame|window',(215,200,170)),('',(205,182,145))]
DROP='nomerge\\d+_(?:dust_\\d+[a-z]?|steam_|lightshaft_)|tree|branches|cables|electric|telephone|wire|power_pole|antenna|insulator|palm|weeds|sagebrush|sumac|agave|grass|plant|pottery|small_rocks|garbage|wire_attach'
LITE='|trim|merlon|bracket|window|bars|lantern|lamp|dish|ac_unit|sign|satellite|rubble|debris|piles_small|cable|pipe|vent|chain'
PISO=json.load(open(f'grade_{MP}.json')) # altura do chão do jogo por célula, nos dois andares (tools/d2_visual/grade.js)
PS=[np.array(PISO['S0']),np.array(PISO['S1'])];PH=[np.array(PISO['P0']),np.array(PISO['P1'])]
def pisa(G,I): # células andáveis em que esta peça é o chão (até 0,5 da altura do jogo)
    T=G[I].astype(float);c=(T[:,:,[0,2]]+76.8)/.6-.5;e1=c[:,1]-c[:,0];e2=c[:,2]-c[:,0];det=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]
    up=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]>0;lo=np.maximum(0,np.ceil(c.min(1)-.02)).astype(int);hi=np.minimum(255,np.floor(c.max(1)+.02)).astype(int);o=set()
    for t in np.nonzero(up&(np.abs(det)>1e-7)&(hi>=lo).all(1))[0]:
        X,Z=np.meshgrid(np.arange(lo[t,0],hi[t,0]+1),np.arange(lo[t,1],hi[t,1]+1));dx=X-c[t,0,0];dz=Z-c[t,0,1];a=(dx*e2[t,1]-dz*e2[t,0])/det[t];b=(e1[t,0]*dz-e1[t,1]*dx)/det[t]
        M=(a>=-.02)&(b>=-.02)&(a+b<=1.02);y=(T[t,0,1]+a*(T[t,1,1]-T[t,0,1])+b*(T[t,2,1]-T[t,0,1]))[M]
        for k,v in zip((Z*256+X)[M],y):
            for L in (0,1):
                if PS[L][k]==0 and abs(PH[L][k]-v)<.5:o.add(int(k)+L*65536)
    return o
for tag,extra in (('full',''),('lite',LITE)):
    pos=[];col=[];idx=[];mid=[];off=0
    for n,V,I in O:
        if re.search(DROP+extra,n):continue
        base=re.search('_s_cb_|blocklight|_s_mesh|blend|ground|asphalt|floortile|plaster|_c\\d+_s_',n)
        V,I=weld(V,I)
        if not base and len(I)>=60:
            V0,I0=V,I
            try:V,I=fs.simplify(V.astype(np.float32),I.astype(np.int32),target_reduction=0.9,agg=7)
            except Exception:pass
            if len(I0)<=400 and I is not I0: # peça em que se pisa (degrau, piso): se a simplificação abriu buraco no chão, vai a original
                a,b_=pisa(game(V0),I0),pisa(game(V),I)if len(I) else set()
                f=len({k%65536 for k in a-b_})
                if f>=4:V,I=V0,I0;print(tag,'inteira',n,len(I),'faces,',f,'células')
        if len(I)==0:continue
        used=np.unique(I);m=-np.ones(len(V),int);m[used]=np.arange(len(used));V=V[used];I=m[I]
        G=game(V);c=next(cc for pat,cc in pal if re.search(pat,n));mi=matid(n)
        pos.append(G.astype(np.float32));col.append(np.tile(np.array(c,np.uint8),(len(G),1)));mid.append(np.full(len(G),mi,np.uint8));idx.append((I+off).astype(np.uint32));off+=len(G)
    pos=np.vstack(pos);col=np.vstack(col);mid=np.concatenate(mid);I3=np.vstack(idx);ov=overhead(pos,I3)
    T=pos[I3];ch=np.nonzero(ov&(np.ptp(T[:,:,1],axis=1)<.6))[0]
    piso=[t for t in ch if pisa(pos,I3[t:t+1])];ov[piso]=False;print(tag,'piso que ia embora como telhado:',len(piso)) # sacada, laje: se o jogador pisa ali, é chão
    idx=np.concatenate([I3[~ov].ravel(),I3[ov].ravel()]);nb=int((~ov).sum())*3
    print(tag,'teto/arcos',int(ov.sum()),'tris')
    q=np.round((pos+np.array([80,20,80]))/np.array([160,60,160])*65535).clip(0,65535).astype(np.uint16)
    body=np.array([len(pos),len(idx),nb],np.uint32).tobytes()+q.tobytes()+col.tobytes()+mid.tobytes()
    body+=b'\0'*((4-len(body)%4)%4)+idx.tobytes()
    open(f'{MP}_{tag}.bin3','wb').write(body);print(tag,'vértices',len(pos),'tris',len(idx)//3,'MB',round(len(body)/1e6,1))
