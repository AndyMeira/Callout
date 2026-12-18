# bin do gerador -> bin do jogo: só a parte "base" (sem o que fica por cima da rua), vértices compactados, deflate-raw
# CLD3: [nv, ni] uint32 | posições uint16 x3 | cor uint8 x3 | material uint8 | preenchimento até 4 | índices uint32
import numpy as np,zlib,sys
MP=sys.argv[1] if len(sys.argv)>1 else 'dust2';PRE={'dust2':'d2','mirage':'mir'}[MP]
for tag in ['full','lite']:
  b=open(f'{MP}_{tag}.bin3','rb').read()
  nv,ni,nb=np.frombuffer(b,np.uint32,3)
  q=np.frombuffer(b,np.uint16,nv*3,12).reshape(-1,3);co=12+nv*6;col=np.frombuffer(b,np.uint8,nv*3,co).reshape(-1,3)
  mo=co+nv*3;mid=np.frombuffer(b,np.uint8,nv,mo)
  io=mo+nv;io+=(4-io%4)%4;idx=np.frombuffer(b,np.uint32,ni,io)[:nb]
  used=np.unique(idx);remap=np.full(nv,-1,np.int64);remap[used]=np.arange(len(used))
  q2=q[used];c2=col[used];m2=mid[used];i2=remap[idx].astype(np.uint32)
  hdr=np.array([len(used),len(i2)],np.uint32).tobytes()
  body=q2.tobytes()+c2.tobytes()+m2.tobytes();body+=b'\0'*((4-(8+len(body))%4)%4);body+=i2.tobytes()
  raw=hdr+body;c=zlib.compressobj(9,zlib.DEFLATED,-15);z=c.compress(raw)+c.flush()
  open(f'{PRE}-{tag}.bin','wb').write(b'CLD3'+z)
  print(tag,len(used),len(i2)//3,'deflate',round(len(z)/1e6,2),'MB')
