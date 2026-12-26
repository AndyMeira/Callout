// fiscal.js mapa lado seg : joga como o usuário (escolhe jogada, dá call no round) e anota o que um jogador acharia estranho.
// cada regra: vezes por round no MEU time e no RIVAL, com exemplos (round, tempo, jogador, lugar)
const {open}=require('./abrir.js');const fs=require('fs');const [,,map,side,seg,out]=process.argv;(async()=>{const {b,p,errs}=await open(map);
await p.click(`#sgSide button[data-v="${side}"]`);await p.click('#bStart');await p.waitForTimeout(800);
const o=await p.evaluate(([ms,side])=>{window.requestAnimationFrame=()=>0;const N={},EX={};let rn=0,L=null,W=null;const D=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
 const nota=(k,t,q,x)=>{const c=N[k]=N[k]||{meu:0,rival:0};c[t===G.human?'meu':'rival']++;const e=EX[k]=EX[k]||[];if(e.length<6)e.push(`r${rn} ${G.R.clock.toFixed(0)}s ${t===G.human?'meu':'rival'} ${t.side} ${q?q.name+' em '+nearestPlace(q.x,q.z):''} ${x||''}`.trim());};
 const od=Player.prototype.hurt;Player.prototype.hurt=function(d,h,by){if(by&&by!==this&&by.team===this.team&&this.alive&&G.phase==='live'&&d>3)nota('dano em colega',by.team,by,this.name+' -'+Math.round(d));return od.apply(this,arguments);};
 for(const [nm,C] of [['P',Player],['T',Team],['I',IGL]])for(const k of Object.getOwnPropertyNames(C.prototype)){const ds=Object.getOwnPropertyDescriptor(C.prototype,k);if(k==='constructor'||typeof ds.value!=='function'||/^(update|think|runSteps|die|hurt)$/.test(k)||!/setPath|autoUtil|goCover|scan|pk|peek|ping|refrag|brain|reorg|idleJob|duoTick|opnTick|ctFallback|utilUnsafe|pbTick|pbUtil|rtPrep|blastTick|postPlant|give|retake|rotateTo|scanLoot|wall|micro/.test(k))continue;const o=ds.value;C.prototype[k]=function(){const s=performance.now(),r=o.apply(this,arguments);const n=nm+'.'+k;if(window.__pf)__pf[n]=(__pf[n]||0)+performance.now()-s;return r;};}
 const ST=side==='T'?T_STRATS:CT_STRATS,KS=Object.keys(ST),QK=side==='T'?['execA','execB','mid']:['rotA','rotB','mid','retake'];const seen=new WeakSet(),cs=new WeakSet();let n=0;const t0=performance.now();
 const dur=(q,k,cond,lim)=>{const f='_f_'+k;q[f]=cond?(q[f]||0)+STEP:0;if(cond&&q[f]>lim&&q[f]-STEP<=lim)return true;return false;};
 const pedaco=(q,e,d)=>{const ey=hAtPlayer(q,q.x,q.z)+(q.jy||0)+(q.eyU||0)+1.62-.52*(q.cr||0),g=hAtPlayer(e,e.x,e.z)+(e.jy||0)+(e.eyU||0),k=1-.3*(e.cr||0),ux=(e.z-q.z)/d,uz=-(e.x-q.x)/d;for(const [y,o] of [[1.85,0],[1.25,0],[1.25,.3],[1.25,-.3],[.7,0]])if(rayVox(q.x,q.z,ey,e.x+ux*o,e.z+uz*o,g+y*k,d)>=1e8)return true;return false;};
 const RT={},rota=sd=>RT[sd]||(RT[sd]=(()=>{const S=[(sd==='CT'?T_SPAWNS:CT_SPAWNS)[2]],Lx=[];if(sd==='T')S.push(SITE_CENTER.A,SITE_CENTER.B);for(const a of S)for(const c of [SITE_CENTER.A,SITE_CENTER.B,...(IS_MIR?['Janela','Conector','Apartamentos','Topo do Meio','Selva']:['Meio','Topo do Meio','Short','Long','Túneis Superiores']).map(n=>PLACES[n]).filter(x=>x)]){const P=findPath(a.x,a.z,c.x,c.z,0);if(P&&P.length)Lx.push([a,...P]);}return Lx;})());
 const aparece=q=>{const sp=(q.team.side==='CT'?T_SPAWNS:CT_SPAWNS)[2],me=findPath(sp.x,sp.z,q.x,q.z,0),ey=hAtPlayer(q,q.x,q.z)+(q.eyU||0)+1.62-.52*(q.cr||0);let b=null;for(const P of [...rota(q.team.side),me&&me.length?[sp,...me]:[]]){let was=true;for(let i=1;i<P.length;i++){const a=P[i-1],c=P[i],n=Math.max(1,Math.ceil(D(a,c)/.7));for(let j=1;j<=n;j++){const x=a.x+(c.x-a.x)*j/n,z=a.z+(c.z-a.z)*j/n,d=Math.hypot(x-q.x,z-q.z),v=d>4&&d<90&&rayVox(q.x,q.z,ey,x,z,hAtGround(x,z)+1.5,d)>=1e8;if(v&&!was){const g=57.3*Math.abs(angDiff(q.face,Math.atan2(x-q.x,z-q.z)));if(b===null||g<b)b=g;}was=v;}}}return b;};
 while(performance.now()-t0<ms){if(G.matchOver)break;if(G.phase==='summary')nextRound();
  if(G.phase==='buy'){if(G.human.side!==side)break;G.autoplay=false;G.humanStrat=KS[n++%KS.length];humanPlan();beginFreeze();}
  const R0=G.R,pre=[];if(G.phase==='live')for(const t of G.teams)for(const q of t.players)pre.push([q,q.x,q.z,q.sinceShot]);
  window.__pf={};const a0=performance.now();stepSim(STEP);const dt=performance.now()-a0;const R=G.R;if(G.phase!=='live'||!R)continue;
  if(R!==L){L=R;rn++;W={o:null,at:rnd(12,45),sp:{}};for(const t of G.teams)for(const q of t.players)for(const k in q)if(k.startsWith('_f_'))delete q[k];}
  if(R.over)continue;
  if(dt>50)nota('engasgo >50 ms',G.human,null,dt.toFixed(0)+' ms, '+R.projs.length+' granadas no ar '+Object.entries(__pf).sort((a,b)=>b[1]-a[1]).slice(0,3).map(e=>e[0]+' '+e[1].toFixed(0)).join(', '));
  // call no meio do round
  if(!W.o&&R.clock>W.at&&G.human.alive().length){W.o=R.planted?(side==='CT'?'retake':null):QK[n%QK.length];if(W.o==='retake'&&!R.planted)W.o=null;if(W.o){W.t=R.clock;W.p=G.human.alive().map(q=>[q,q.x,q.z]);W.pl=R.planted;quickCall(W.o);}else W.o='-';}
  if(W.p&&R.clock>W.t+6){if(W.pl===R.planted&&W.o!=='mid')for(const [q,x,z] of W.p){const c=W.o==='retake'?R.bomb:SITE_CENTER[W.o.slice(-1)],s=q.steps[q.si];if(q.alive&&Math.hypot(q.x-x,q.z-z)<2&&Math.hypot(q.x-c.x,q.z-c.z)>18&&!q.target&&!(q.vis&&q.vis.length)&&!q.throwing&&!(s&&/sync|pbw/.test(s.t)))nota('call: ficou parado 6 s',q.team,q,W.o+' passo '+(s?s.t:'nenhum'));}W.p=null;}
  for(const g of R.projs)if(!seen.has(g)&&g.by&&g.by.team){seen.add(g);const t=g.by.team;if(!t.enemy.alive().length)nota('granada sem inimigo vivo',t,g.by,g.kind);
   const al={x:g.x1,z:g.z1};if(g.kind==='smoke'&&R.fires.some(f=>f.by&&f.by.team===t&&D(f,al)<5&&f.life-f.t-g.T>1))nota('smoke apaga molotov do time',t,g.by);
   if(g.kind==='molly'&&R.smokes.some(s=>D(s,al)<s.r*.8&&s.life-s.t>3))nota('molotov dentro de smoke',t,g.by);
   if(g.kind==='smoke'&&R.smokes.some(s=>s.side===t.side&&D(s,al)<4&&s.life-s.t>5))nota('smoke em cima de smoke',t,g.by);
   if(g.kind==='flash'){const c=t.alive().filter(q=>q!==g.by&&D(q,al)<9&&gridLOS(q.x,q.z,al.x,al.z)&&Math.abs(angDiff(q.face,Math.atan2(al.x-q.x,al.z-q.z)))<.7).length;if(c>=2)nota('flash na cara de 2 colegas',t,g.by);}}
  for(const c of G.comms)if(!cs.has(c)){cs.add(c);const k=c.who+c.text;if(W.sp[k]&&R.clock-W.sp[k]<8)nota('fala repetida em 8 s',G.human,null,c.text.slice(0,50));W.sp[k]=R.clock;}
  for(const [q,x,z,ss] of pre){const t=q.team;if(!q.alive)continue;const s=q.steps[q.si],mv=Math.hypot(q.x-x,q.z-z),en=t.enemy.alive();
   if(mv>.9)nota('teleporte',t,q,mv.toFixed(1)+' u num passo');
   if(dur(q,'par',solidAt(q.x,q.z)&&!climbAt(q.x,q.z)&&!(q.airT>0)&&!(q.climbT>0),.4))nota('dentro de parede/caixa',t,q,q.x.toFixed(0)+','+q.z.toFixed(0));
   if(q._ax===undefined||Math.hypot(q.x-q._ax,q.z-q._az)>.4){q._ax=q.x;q._az=q.z;q._ap=R.clock;q._aR=R;}if(q._aR!==R){q._aR=R;q._ap=R.clock;}
   const pt=R.clock-q._ap,calm=!q.target&&!(q.vis&&q.vis.length)&&!(q.flashT>0);
   if(dur(q,'go',!!s&&s.t==='go'&&calm&&!q.pending&&pt>.3&&!/^Esperando|^Aguard|Escada/.test(q.say||''),3))nota('quer andar e não anda 3 s',t,q,q.x.toFixed(0)+','+q.z.toFixed(0)+(q.say?' "'+q.say+'"':''));
   if(dur(q,'esp',!!s&&/^Esperando o time/.test(q.say||'')&&calm&&pt>.3,9))nota('espera o time mais de 9 s',t,q,(q.say||'')+' '+t.alive().length+'x'+en.length);
   if(dur(q,'oci',!s&&calm&&!q.pending&&!q.saving&&!q.planting&&!q.defusing,8))nota('sem nada para fazer 8 s',t,q,(R.planted?'pós-plant':'antes')+' '+en.length+' inimigos');
   const vt=q.target&&q.target.alive&&q.vis&&q.vis.includes(q.target);
   if(dur(q,'awp',q.wpn===WEAPONS.awp&&vt&&!(q.relT>0)&&!(q.flashT>0)&&q.sinceShot>1.2,1.6))nota('AWP mira 1,6 s e não atira',t,q,'a '+D(q,q.target).toFixed(0));
   if(dur(q,'arma',q.wpn!==WEAPONS.awp&&vt&&!(q.relT>0)&&!(q.flashT>0)&&q.sinceShot>1.2&&!q.knife,1.6))nota('vê o inimigo 1,6 s e não atira',t,q,'a '+D(q,q.target).toFixed(0)+' '+(s?s.t:'-'));
   /* regras que olham a TELA, não o que o bot diz que viu */
   if(q.hp>0&&!(q.flashT>0)&&!(q.relT>0)&&!(q.swapT>0)&&!q.knife&&!(q.airT>0)&&!q.planting&&!q.defusing&&!q.saving&&q.team.mode!=='save'){let ap=null;for(const e of en){const d=D(e,q);if(d<4||d>70||Math.abs(angDiff(q.face,Math.atan2(e.x-q.x,e.z-q.z)))>.15)continue;if(R.smokes.some(m=>m.r>1&&segCircle(q.x,q.z,e.x,e.z,m.x,m.z,m.r)))continue;if(pedaco(q,e,d)){ap=e;break;}}
    if(dur(q,'tela',!!ap&&q.sinceShot>.7&&!(q.airT>0||ap&&ap.airT>0),.8))nota(q.wpn===WEAPONS.awp?'TELA: inimigo na mira do AWP .8 s e ele não atira':'TELA: inimigo na mira .8 s e ele não atira',t,q,'a '+D(q,ap).toFixed(0)+' em '+nearestPlace(ap.x,ap.z)+(q.vis.includes(ap)?' (viu)':' (não viu)'));}
   if(dur(q,'awpm',q.wpn===WEAPONS.awp&&q.zT>.12&&!q.moving&&calm&&!q.alert&&!(q.st&&q.st.gq),2.5)){const g=aparece(q);if(g===null||g>12)nota('AWP cravado onde ninguém aparece',t,q,(g===null?'sem ponto':g.toFixed(0)+' graus'));else N._awpOk=(N._awpOk||0)+1;}
   if(dur(q,'faca',!!q.knife&&vt,.9))nota('faca na mão com inimigo na frente',t,q);
   if(dur(q,'costas',!(q.flashT>0)&&calm&&!q.saving&&en.some(e=>D(e,q)<7&&Math.abs(hAtPlayer(e,e.x,e.z)-hAtPlayer(q,q.x,q.z))<1.2&&gridLOSsolid(q.x,q.z,e.x,e.z)&&!e.walking&&e.moving),1.5))nota('inimigo corre a 7 u e ele não reage',t,q);
   if(q.vis)for(const e of q.vis){if(q['_sm'+e.id]===R.clock)continue;const sm=R.smokes.find(m=>m.r>2&&segCircle(q.x,q.z,e.x,e.z,m.x,m.z,m.r*.6)&&Math.abs((m.y||0)-hAtPlayer(q,q.x,q.z))<3&&Math.abs((m.y||0)-hAtPlayer(e,e.x,e.z))<3);if(dur(q,'vsm'+e.id,!!sm&&e.alive&&!q.canSee(e),.5))nota('vê através da smoke',t,q,'raio '+sm.r.toFixed(1)+' t'+sm.t.toFixed(1)+' ysm'+(sm.y==null?'-':sm.y.toFixed(1))+' eu'+hAtPlayer(q,q.x,q.z).toFixed(1)+' ele'+hAtPlayer(e,e.x,e.z).toFixed(1)+' agora:'+q.canSee(e)+' d'+D(q,e).toFixed(0));}
   if(dur(q,'junto',pt>1&&t.players.some(c=>c!==q&&c.alive&&c.slot>q.slot&&D(c,q)<.7&&Math.abs(hAtPlayer(c,c.x,c.z)-hAtPlayer(q,q.x,q.z))<1),2.5))nota('dois no mesmo lugar',t,q);
   if(q.hasBomb){q._cb=(q._cb&&q._cR===R?q._cb:0)+mv;q._cR=R;}
  }
  const T=G.teams.find(t=>t.side==='T'),C=T.enemy;
  if(R.bomb.state==='dropped'&&!R.planted){W.bd=(W.bd||0)+STEP;if(W.bd>15&&W.bd-STEP<=15&&T.alive().length)nota('C4 no chão há 15 s',T,null,nearestPlace(R.bomb.x,R.bomb.z)+', '+T.alive().length+' TR vivos, '+R.timeLeft.toFixed(0)+' s');}else W.bd=0;
  if(R.planted&&!T.alive().length&&C.alive().length&&!(R.bomb.defuser&&R.bomb.defuser.alive)){W.nd=(W.nd||0)+STEP;if(W.nd>7&&W.nd-STEP<=7&&!C.alive().some(q=>D(q,R.bomb)>45))nota('todos os TR mortos e ninguém desarma em 7 s',C,C.alive()[0],R.bomb.t.toFixed(0)+' s de bomba');}
  if(R.planted&&!W.pp){W.pp=1;const c=R.bomb.planter||null;}
 }
 const awpOk=N._awpOk||0;delete N._awpOk;return {rn,N,EX,awpOk};},[+seg*1000,side]);
fs.writeFileSync(out||`fis_${map}_${side}.json`,JSON.stringify({map,side,...o,errs}));console.log(map,side,o.rn,'rounds, erros',errs.length,errs[0]||'');await b.close();})().catch(e=>console.log(process.argv.slice(2).join(' '),'FALHOU',e.message.slice(0,400)));
