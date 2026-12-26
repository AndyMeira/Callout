// régua única (roda dentro da página do jogo): exposições "linha limpa" de cada jogador para cada inimigo
window.Regua=function(hu,fo){ // fo: folga lateral em unidades do CS2, no corpo e no olho
 fo=fo||0; // hu: unidades do jogo por unidade do CS2 (só nas demos)
 const CO=hu?[[66,0],[62,4.5],[62,-4.5],[50,0],[50,10],[50,-10],[38,7],[38,-7],[20,5],[20,-5]].map(q=>[q[0]*hu,q[1]*hu]):null;
 const S={},out=[];const EY=c=>hu?(64-18*c)*hu:1.62-.52*c;
 // P: [{x,y,z,f,v,c,s,k}] y = chão do pé, f = olhar, v = vivo, c = agachado 0..1, s = lado, k = com faca/granada na mão, b = cego
 const linha=(a,b,sm)=>{const dx=b.x-a.x,dz=b.z-a.z,d=Math.hypot(dx,dz);if(d>VIS_RANGE||d<.5)return 0;if(doorBlocks(a.x,a.z,b.x,b.z))return 0;const eye=a.y+EY(a.c),g=b.y,s=1-.3*b.c,ux=dz/d,uz=-dx/d;let ok=0;
  if(CO){const k=1-.25*b.c;for(const e of fo?[0,fo*hu,-fo*hu]:[0])for(let i=0;i<CO.length&&!ok;i++){const [y,o0]=CO[i],o=o0+Math.sign(o0)*fo*hu;if(rayBlock(a.x+ux*e,a.z+uz*e,eye,b.x+ux*o,b.z+uz*o,g+(y+(i<3?fo*.3*hu:0))*k)>=d-.05)ok=i<3?2:1;}
   if(!ok)return 0;for(const q of sm)if(segCircle(a.x,a.z,b.x,b.z,q.x,q.z,q.r))return 0;return ok;}
  const hd=g+2*s-.15;if(rayBlock(a.x,a.z,eye,b.x,b.z,hd)>=d)ok=2;else for(let i=1;i<BODY.length&&!ok;i++){const [y,o]=BODY[i];if(rayBlock(a.x,a.z,eye,b.x+ux*o,b.z+uz*o,g+y*s)>=d-.05)ok=1;}
  if(!ok)return 0;for(const q of sm)if(segCircle(a.x,a.z,b.x,b.z,q.x,q.z,q.r)){if(q.y!=null&&((eye<q.y-.6&&hd<q.y-.6)||(eye>q.y+4.8&&hd>q.y+4.8)))continue;return 0;}return ok;};
 const fim=(e,m)=>{e.fim=m;out.push(e);};
 return {out,S,linha,
  passo(t,P,sm,shots,ex){for(let i=0;i<P.length;i++){const a=P[i];for(let j=0;j<P.length;j++){const b=P[j];if(a.s===b.s||i===j)continue;const k=i*32+j,q=S[k]||(S[k]={l:-9,e:null});
   if(!a.v||!b.v){if(q.e){q.e.dur=t-q.e.t0;fim(q.e,!a.v?'morri':'morreu');q.e=null;}continue;}
   const L=linha(a,b,sm);if(!L){if(q.e&&t-q.l>.3){q.e.dur=q.l-q.e.t0;fim(q.e,'sumiu');q.e=null;}continue;}
   const off=Math.abs(angDiff(a.f,Math.atan2(b.x-a.x,b.z-a.z)));
   if(!q.e){if(t-q.l>1&&t>1.5)q.e={t0:t,of:off,d:Math.hypot(b.x-a.x,b.z-a.z),s:a.s,L,faca:a.k?1:0,cego:a.b?1:0,mv:Math.hypot(a.vx||0,a.vz||0),i,j,ax:+a.x.toFixed(1),az:+a.z.toFixed(1),bx:+b.x.toFixed(1),bz:+b.z.toFixed(1),n:P.filter(z=>z.v&&z.s===a.s).length};q.l=t;if(!q.e)continue;}q.l=t;
   const e=q.e;if(a.b&&t-e.t0<1)e.cego=1;if(e.fov==null&&off<1.15)e.fov=t-e.t0;if(e.on==null&&off<.1)e.on=t-e.t0;if(e.tiro==null&&shots.has(i)&&off<.16)e.tiro=t-e.t0;if(ex)ex(e,i,j,t-e.t0,off);}}},
  fecha(){for(const k in S){const q=S[k];if(q.e){q.e.dur=q.l-q.e.t0;fim(q.e,'fimround');}delete S[k];}}};};
