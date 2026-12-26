import json,struct,re,numpy as np
CT={5126:('f',4),5123:('H',2),5125:('I',4),5121:('B',1)}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def load(path):
    f=open(path,'rb');f.read(12);L,_=struct.unpack('<II',f.read(8));J=json.loads(f.read(L));L2,_=struct.unpack('<II',f.read(8));B=f.read(L2)
    def acc(i):
        a=J['accessors'][i];bv=J['bufferViews'][a['bufferView']];t,s=CT[a['componentType']];n=NC[a['type']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0);st=bv.get('byteStride',s*n)
        if st==s*n:
            arr=np.frombuffer(B,dtype=np.dtype(t).newbyteorder('<'),count=a['count']*n,offset=off)
            return arr.reshape(a['count'],n) if n>1 else arr
        raw=np.frombuffer(B[off:off+st*a['count']],np.uint8).reshape(a['count'],st)[:,:s*n].copy().view(np.dtype(t).newbyteorder('<'))
        return raw.reshape(a['count'],n)
    # transforms mundiais
    par={};[par.__setitem__(c,i) for i,n in enumerate(J['nodes']) for c in n.get('children',[])]
    def mat(i):
        n=J['nodes'][i];M=np.eye(4)
        if 'matrix' in n:M=np.array(n['matrix']).reshape(4,4).T
        elif any(k in n for k in('translation','rotation','scale')):
            T=np.eye(4);T[:3,3]=n.get('translation',[0,0,0])
            x,y,z,w=n.get('rotation',[0,0,0,1]);R=np.eye(4);R[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
            S=np.diag(list(n.get('scale',[1,1,1]))+[1]);M=T@R@S
        return mat(par[i])@M if i in par else M
    out=[]
    for i,n in enumerate(J['nodes']):
        if 'mesh' not in n:continue
        M=mat(i)
        for p in J['meshes'][n['mesh']]['primitives']:
            V=acc(p['attributes']['POSITION']).astype(np.float64);I=acc(p['indices']).astype(np.int64).reshape(-1,3) if 'indices' in p else np.arange(len(V)).reshape(-1,3)
            V=(np.c_[V,np.ones(len(V))]@M.T)[:,:3]
            out.append((n.get('name',''),V,I))
    return out
