// quando a linha para o inimigo abre: o bot já olhava para lá? em quanto tempo atira? node mira.js MAPA SEG SAIDA.json
const {open}=require('./abrir.js'),fs=require('fs');const [,,map,SEG,out]=process.argv;(async()=>{const {b,p,errs}=await open(map);await p.addScriptTag({content:fs.readFileSync(__dirname+'/regua_mira.js','utf8')});
const o=await p.evaluate(SEG=>{window.requestAnimationFrame=()=>0;$('menu').hidden=true;hideAll();$('hud').hidden=false;hudBuilt='';
 const novo=()=>startMatch({side:'T',diff:'normal',half:12,rosters:'real'});novo();const T=Regua();let nr=0,R=null,sh=new Map();const os=Player.prototype.shoot;let all=[];Player.prototype.shoot=function(t){sh.set(all.indexOf(this),t);return os.apply(this,arguments);};
 const t0=performance.now();let teve=false;
 while(performance.now()-t0<SEG*1000){if(G.matchOver||G.phase==='matchend')novo();if(G.phase==='summary')nextRound();if(G.phase==='buy'){G.autoplay=true;humanPlan();beginFreeze();}
  sh.clear();stepSim(1/30);if(G.phase!=='live'){if(teve){T.fecha();teve=false;}continue;}
  if(G.R!==R){T.fecha();R=G.R;nr++;all=G.teams.flatMap(t=>t.players);}teve=true;
  const P=all.map(q=>({x:q.x,z:q.z,y:hAtPlayer(q,q.x,q.z)+(q.jy||0)+(q.eyU||0),f:q.face,v:q.alive,c:q.cr||0,s:q.team.side,k:!!q.knife||q.swapT>0,b:q.flashT>0}));
  const sm=R.smokes.filter(s=>s.r>1.2).map(s=>({x:s.x,y:s.y,z:s.z,r:s.r*.88}));
  T.passo(R.clock,P,sm,new Set(sh.keys()),(e,i,j,dt,off)=>{const a=all[i],bb=all[j];if(dt===0){const c=a.steps&&a.steps[a.si],an=Math.atan2(bb.x-a.x,bb.z-a.z);e.q={f:a.target&&a.target.alive?1:0,kn:a.knife?1:0,mv:a.moving?(a.walking?1:2):0,st:c?c.t:'-',md:a.curMode(),al:a.alert?1:0,ma:Math.abs(angDiff(a.moveAng||0,an)),ap:a.apA!=null&&!a.moving?1:0,cl:R.clock,pl:R.planted?1:0,i1:a.team.intel.get(bb.id)?R.clock-a.team.intel.get(bb.id).t:99,sc:a.scA!=null?Math.abs(angDiff(a.scA,an)):null,say:a.say||''};}if(e.vis==null&&a.vis.includes(bb))e.vis=dt;if(e.tg==null&&a.target===bb){e.tg=dt;e.rt=a.reactT;}
   if(e.tg!=null&&e.tiro==null&&a.target===bb){const w=a.reactT>0?'reacao':a.knife?'faca':a.swapT>0?'troca':a.strafeNow?'passinho':a.airT>0?'ar':a.cd>0?'cadencia':!a.canShoot()?'sem bala':off>.22?'mira longe':(a.zT<.2&&a.wpn===WEAPONS.awp)?'luneta':'outro';e.w=e.w||{};e.w[w]=(e.w[w]||0)+1/30;}
   else if(e.tiro==null&&e.vis==null){const w=off>=1.15?'fora do olhar':a.flashT>0?'cego':'varredura';e.w=e.w||{};e.w[w]=(e.w[w]||0)+1/30;}});}
 T.fecha();return {out:T.out,nr};},+SEG);fs.writeFileSync(out,JSON.stringify(o));console.log(map,o.nr,'rounds',o.out.length,'exposições',errs.slice(0,2));await b.close();})().catch(e=>{console.log(e.message.slice(0,500));process.exit(1)});
