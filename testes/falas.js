// node falas.js ARQUIVO.html MAPA LADO ROUNDS SEMENTE SAIDA.json : anota tudo o que o rádio fala, jogando como a pessoa joga (time dela sem cérebro automático).
// Sorte e relógio fixos: duas versões jogam as mesmas partidas (o campo "h" tem de ser igual) e dá para comparar fala por fala.
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const [,,file,map,side,N,seed,out]=process.argv;const ROOT=path.join(__dirname,'..');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const ctx=await b.newContext({viewport:{width:1000,height:600},serviceWorkers:'block'});
 await ctx.addInitScript(()=>{window.__seed=s=>{let a=s>>>0;Math.random=()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296;};};window.__seed(1);window.requestAnimationFrame=()=>0;window.setInterval=()=>0;});
 await ctx.route('http://callout.local/**',r=>{const u=new URL(r.request().url());const f=u.pathname==='/index.html'?file:path.join(ROOT,decodeURIComponent(u.pathname));if(!fs.existsSync(f))return r.fulfill({status:404,body:''});r.fulfill({status:200,contentType:f.endsWith('.html')?'text/html':f.endsWith('.js')?'application/javascript':'application/octet-stream',body:fs.readFileSync(f)});});
 await ctx.route(/fonts\.(googleapis|gstatic)/,r=>r.fulfill({status:200,body:''}));
 const p=await ctx.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('http://callout.local/index.html?map='+map);
 await p.waitForFunction(()=>typeof REAL!=='undefined'&&(IS_MIR||REAL.ctSlabGrid),null,{timeout:60000});await p.waitForTimeout(3000);
 const r=await p.evaluate(([N,seed,side])=>{const pn=performance.now.bind(performance);let ck=1e6;performance.now=()=>ck;window.__seed(seed);
  document.querySelector('#sgSide button[data-v="'+side+'"]').click();document.getElementById('bStart').click();G.autoplay=false;window.__seed(seed+1);
  let h=2166136261;const mix=v=>{const s=String(v);for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}};
  let a2=seed*7919;const rn=()=>(a2=(a2*48271)%2147483647)/2147483647; // sorteio à parte: não mexe no do jogo
  const vz=[],V=SFX.voice;SFX.voice=function(sd,k,f,w){vz.push([rounds,G.R?+G.R.clock.toFixed(2):0,k]);return V.apply(this,arguments);};
  const ST=side==='T'?T_STRATS:CT_STRATS,KS=Object.keys(ST),QK=side==='T'?['execA','execB','mid','hold']:['rotA','rotB','mid','hold'];
  const L=[],seen=new WeakSet(),fone=new Map(),MN=side==='T'?['ace','seg']:['ava','rec'];let last=null,rounds=0,W=null,k=seed*5,ms=0,n=0;
  const tela=()=>{if(typeof radioTela==='function')return radioTela(true);let c=G.comms.filter(c=>G.now-c.t<9).slice(-5);if(c.length>1){const u=c[c.length-1],a=c.filter(c=>c.k==='alert'&&G.now-c.t<2.5).pop();c=[a&&u.k!=='alert'?a:u];}return c;};
  for(let i=0;i<30*60*400&&rounds<=N&&!G.matchOver;i++){
   if(G.phase==='summary')nextRound();
   if(G.phase==='buy'){if(G.human.side!==side||rounds>=N)break;G.autoplay=false;G.humanStrat=KS[k++%KS.length];humanPlan();beginFreeze();}
   ck+=33;const t0=pn();stepSim(STEP);ms+=pn()-t0;n++;const R=G.R;if(G.phase==='live')bombAudio(STEP);
   if(R&&R!==last){last=R;rounds++;W={at:12+rn()*33,o:0,m:0};}
   if(G.phase==='live'&&R&&!R.over){
    if(!W.o&&R.clock>W.at&&!R.planted){W.o=1;quickCall(QK[Math.floor(rn()*QK.length)]);}
    if(side==='CT'&&R.planted&&!W.rt&&R.bomb.t<34){W.rt=1;quickCall('retake');}
    if(R.mn&&R.mn.on===1&&!W.m&&R.mn.left<3){W.m=1;if(rn()<.7)G.human.miniGo(MN[Math.floor(rn()*2)]);}}
   for(const c of G.comms)if(!seen.has(c)||c.p>0&&L[c._i].p===0){seen.add(c);L.push({r:rounds,c:R?+R.clock.toFixed(2):0,ph:G.phase,w:c.who,x:c.text,k:c.k||'',p:c.p===undefined?2:c.p,y:c.y||'',vi:G.human.alive().length,en:G.human.enemy.alive().length,pl:!!(R&&R.planted)});c._i=L.length-1;}
   if(i%6===0){for(const c of tela())if(c._i!==undefined)L[c._i].f=(L[c._i].f||0)+.2;}
   if(i%30===0&&R)for(const t of G.teams){mix(t.score);for(const q of t.players)mix([q.x,q.z,q.face,q.hp,q.money,q.si,q.say,q.nades.smoke,q.nades.flash,q.nades.he,q.nades.molly,q.knife].join());}}
  return {rounds,h:(h>>>0).toString(16),n,ms,L,vz};},[+N,+seed,side]);
 fs.writeFileSync(out,JSON.stringify({map,side,seed,...r,errs}));console.log(map,side,seed,r.rounds,'rounds',r.h,'falas na tela',r.L.filter(l=>l.p).length,'custo',(r.ms/r.n).toFixed(3),errs.slice(0,2));await b.close();})().catch(e=>console.log(map,side,seed,'FALHOU',e.message.slice(0,500)));
