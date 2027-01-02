// node igual.js ARQUIVO.html MAPA ROUNDS SEMENTE : prova de equivalência: sorte e relógio fixos; imprime um resumo (hash) do estado a cada segundo de jogo
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const [,,file,map,N,seed]=process.argv;const ROOT=path.join(__dirname,'..');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const ctx=await b.newContext({viewport:{width:1000,height:600},serviceWorkers:'block'});
 await ctx.addInitScript(()=>{window.__seed=s=>{let a=s>>>0;Math.random=()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296;};};window.__seed(1);window.requestAnimationFrame=()=>0;const s0=window.setInterval;window.setInterval=()=>0;});
 await ctx.route('http://callout.local/**',r=>{const u=new URL(r.request().url());const f=u.pathname==='/index.html'?file:path.join(ROOT,decodeURIComponent(u.pathname));if(!fs.existsSync(f))return r.fulfill({status:404,body:''});r.fulfill({status:200,contentType:f.endsWith('.html')?'text/html':f.endsWith('.js')?'application/javascript':'application/octet-stream',body:fs.readFileSync(f)});});
 await ctx.route(/fonts\.(googleapis|gstatic)/,r=>r.fulfill({status:200,body:''}));
 const p=await ctx.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('http://callout.local/index.html?map='+map);
 await p.waitForFunction(()=>typeof REAL!=='undefined'&&(IS_MIR||REAL.ctSlabGrid),null,{timeout:60000});await p.waitForTimeout(3000);
 const r=await p.evaluate(([N,seed])=>{G.paused=true;window.requestAnimationFrame=()=>0;const pn=performance.now.bind(performance);let ck=1e6;performance.now=()=>ck;window.__seed(seed);
  document.getElementById('bStart').click();G.paused=true;G.autoplay=true;window.__seed(seed+1);
  let h=2166136261;const mix=v=>{const s=String(v);for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}};const out=[];let last=null,rounds=0,n=0;
  for(let i=0;i<60*60*200&&rounds<=N;i++){if(G.phase==='buy'&&G.phaseT>.2)G.phaseT=.1;ck+=33;stepSim(STEP);n++;if(G.R!==last){last=G.R;rounds++;out.push((h>>>0).toString(16));}
   if(i%30===0&&G.R)for(const t of G.teams){mix(t.score);mix(t.side);for(const q of t.players)mix([q.x,q.z,q.face,q.hp,q.money,q.si,q.say,q.nades.smoke,q.nades.flash,q.nades.he,q.nades.molly,q.knife].join());}}
  out.push((h>>>0).toString(16));return {n,out:out.join(' ')};},[+N,+seed]);
 console.log(map,seed,r.n,r.out,errs.slice(0,2));await b.close();})();
