// efeito de cada granada (cega, dano, colega entra atrás): node granadas.js MAPA SEG SAIDA.json
const {open}=require('./abrir.js');const fs=require('fs');const [,,map,seg,out]=process.argv;
(async()=>{const {b,p,errs}=await open(map);await p.waitForTimeout(400);
const o=await p.evaluate(ms=>{window.requestAnimationFrame=()=>0;const out=[];let nr=0,R0=null,PO=[],EV=[],KL=[],HU=[],last=-1,PT=null;
 const other=s=>s==='T'?'CT':'T';
 const od=Player.prototype.die;Player.prototype.die=function(by,w,h){if(this.alive&&G.R&&G.phase==='live')KL.push([G.R.clock,this.id,this.team.side]);return od.call(this,by,w,h);};
 const oh=Player.prototype.hurt;Player.prototype.hurt=function(d,h,by,w){const a=this.hp,r=oh.apply(this,arguments);if((w===MOLLY_W||w===HE_W)&&by&&by.team&&G.R)HU.push([G.R.clock,w===HE_W?'he':'molly',by.id,this.team.side,a-Math.max(0,this.hp)]);return r;};
const ob=Player.prototype.burn;Player.prototype.burn=function(dt,by){const a=this.hp,al=this.alive,r=ob.apply(this,arguments);if(by&&by.team&&G.R&&al)HU.push([G.R.clock,'molly',by.id,this.team.side,a-Math.max(0,this.hp)]);return r;};
 const fin=()=>{const at=t=>PO[Math.max(0,Math.min(PO.length-1,Math.floor(t*4)))]||[];
  for(const e of EV){const q={k:e.k,s:e.s,t:e.t,pp:PT!==null&&e.t>PT,wall:e.w},P0=at(e.t),es=other(e.s),dist=(t,s,ex)=>{const r={};for(const z of at(t))if(z[3]===s&&z[0]!==ex)r[z[0]]=Math.hypot(z[1]-e.x,z[2]-e.z);return r;};
   const ex=e.k==='flash'?e.by:null,m0=dist(e.t,e.s,ex);q.near=Object.values(m0).filter(v=>v<30).length;q.adv=[1,2,3].map(dt=>{const m1=dist(e.t+dt,e.s,ex);return Math.max(0,...Object.keys(m1).filter(i=>i in m0&&m0[i]<40).map(i=>m0[i]-m1[i]))||0;});
   if(e.k==='flash'){q.e=e.L.filter(z=>z[2]===es).map(z=>z[1]);q.a=e.L.filter(z=>z[2]===e.s&&z[0]!==e.by).map(z=>z[1]);q.self=[];const ek={};for(const z of e.L)if(z[2]===es&&z[1]>=1)ek[z[0]]=z[1];q.kb=KL.filter(k=>k[0]>e.t&&k[1] in ek&&k[0]<=e.t+ek[k[1]]).length;q.ek=KL.filter(k=>k[0]>e.t&&k[0]<=e.t+2&&k[2]===es).length;q.ak=KL.filter(k=>k[0]>e.t&&k[0]<=e.t+2&&k[2]===e.s).length;}
   if(e.k==='smoke'||e.k==='molly'){q.in=null;for(let i=0;i<73;i++)if(Object.values(dist(e.t+i/4,e.s)).some(v=>v<8)){q.in=i/4;break;}q.ein=null;q.emin=99;for(let i=0;i<29;i++){const v=Math.min(99,...Object.values(dist(e.t+i/4,es)));if(v<6&&q.ein===null)q.ein=i/4;q.emin=Math.min(q.emin,v);}q.e0=Math.min(99,...Object.values(dist(e.t,es)));}
   if(e.k==='molly'||e.k==='he'){const h=HU.filter(u=>u[1]===e.k&&u[2]===e.by&&u[0]>=e.t-.05&&u[0]<=e.t+(e.k==='molly'?7.5:.1));q.dm=Math.round(h.filter(u=>u[3]===es).reduce((a,u)=>a+u[4],0));q.am=Math.round(h.filter(u=>u[3]===e.s).reduce((a,u)=>a+u[4],0));}
   out.push(q);}
  nr++;};
 const novo=()=>{localStorage.clear();const K=Object.keys(REAL_TEAMS).sort(()=>Math.random()-.5);startMatch({side:Math.random()<.5?'T':'CT',diff:'normal',half:12,rosters:'real',teamYou:K[0],teamFoe:K[1]});G.autoplay=true;if(!G.human.ai)G.human.ai=new IGL(G.human,'normal');if(G.phase==='buy')beginFreeze();};
 const t0=performance.now();let seen=null;
 while(performance.now()-t0<ms){if(!G.R||G.matchOver||G.phase==='matchend')novo();const lv=G.phase==='live',R=G.R;
  if(lv&&R!==R0){R0=R;PO=[];EV=[];KL=[];HU=[];PT=null;seen=new Set();const fp=R.flashPop;R.flashPop=function(x,z,by,y){const A=G.teams.flatMap(t=>t.players),f=A.map(q=>q.flashT);const r=fp.apply(this,arguments);if(by)EV.push({k:'flash',s:by.team.side,by:by.id,t:R.clock,x,z,w:R._w||0,L:A.map((q,i)=>[q.id,q.flashT,q.team.side,q.flashT>f[i]+.01&&q.alive]).filter(z=>z[3])});return r;};
   const hb=R.heBlast;R.heBlast=function(x,z,by){if(by)EV.push({k:'he',s:by.team.side,by:by.id,t:R.clock,x,z,w:R._w||0});return hb.apply(this,arguments);};}
  if(lv&&R){for(const q of R.projs)if(!q._v){q._v=1;const w=(q.bn||[]).filter(b=>b.w).length;(R._pw=R._pw||[]).push([q.kind,q.x1,q.z1,w]);}}
  stepSim(lv?STEP:.2);
  if(lv&&R===G.R&&!R.over){const i=Math.floor(R.clock*4);if(i>=PO.length)PO.push(G.teams.flatMap(t=>t.players.filter(q=>q.alive).map(q=>[q.id,q.x,q.z,t.side])));
   if(R.planted&&PT===null)PT=R.clock;
   for(const m of R.smokes)if(!seen.has(m)){seen.add(m);const by=m.by;EV.push({k:'smoke',s:m.side||by&&by.team.side,by:by&&by.id,t:R.clock,x:m.x,z:m.z});}
   for(const f of R.fires)if(!seen.has(f)&&f.by){seen.add(f);EV.push({k:'molly',s:f.by.team.side,by:f.by.id,t:R.clock,x:f.x,z:f.z});}}
  if(R&&R.over&&R0===R&&PO.length){for(const e of EV){const c=(R._pw||[]).filter(v=>v[0]===e.k).sort((a,b)=>Math.hypot(a[1]-e.x,a[2]-e.z)-Math.hypot(b[1]-e.x,b[2]-e.z))[0];e.w=c&&Math.hypot(c[1]-e.x,c[2]-e.z)<3?c[3]:null;}fin();PO=[];}
 }
 return {r:nr,g:out};},seg*1000);o.m=map;fs.writeFileSync(out,JSON.stringify(o));console.log(map,o.r,o.g.length,errs.length);await b.close();})().catch(e=>{console.log('ERRO',e.message.slice(0,500));process.exit(1)});
