// a mira de quem anda (ou está parado) bate com a dos prós no mesmo lugar? node olhar.js MAPA [METODO]  (METODO: função do jogador que devolve o ângulo; padrão quina)
// pros_olhar.json: 12 letras por instante (base 64), fuzil na mão, sem inimigo à vista: marca (lado | jeito<<1 | partida<<3; jeito 0 passinho, 1 correndo, 2 parado),
// tempo/2 s, x e z (2 letras cada: n/20-80), rumo, mira (ângulo do jogo, 64 fatias), e onde ele estava 1 s e 2 s depois (dx,dz,dx,dz: (n-32)*0,4)
const {open}=require('./abrir.js'),fs=require('fs');const [,,map,met='quina']=process.argv;
(async()=>{const {b,p}=await open(map);const T=JSON.parse(fs.readFileSync(__dirname+'/pros_olhar.json','utf8'))[map];
const o=await p.evaluate(([T,met])=>{window.requestAnimationFrame=()=>0;const AB='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_',n=c=>AB.indexOf(c),O=[];
 startMatch({side:'T',diff:'normal',half:12,rosters:'real'});if(!G.human.ai)G.human.ai=new IGL(G.human,'normal');G.autoplay=true;beginFreeze();for(let i=0;i<30*17;i++)stepSim(1/30);
 let ms=0;for(let i=0;i<T.length;i+=12){const g=T.substr(i,12),f=n(g[0]),j=f>>1&3,x=(n(g[2])*64+n(g[3]))/20-80,z=(n(g[4])*64+n(g[5]))/20-80,A=c=>n(c)*Math.PI/32,d=c=>(n(c)-32)*.4,ru=A(g[6]),mi=A(g[7]);
  const t=G.teams.find(t=>(t.side==='CT')===!!(f&1)),q=t.players[1];t.swInit();t.sw.fill(-999);t.intel.clear(); // ninguém viu nada ainda
  Object.assign(q,{x,z,moveAng:ru,lookBase:ru,face:ru,path:[{x:x+d(g[8]),z:z+d(g[9])},{x:x+d(g[10]),z:z+d(g[11])}],pi:0,scQ:null,alert:null,cr:0,moving:j<2,emG:null});
  const t0=performance.now();let a=q[met]();ms+=performance.now()-t0;const nu=a==null;if(nu)a=ru;O.push([f&1,j,Math.abs(angDiff(a,mi))*57.3,Math.abs(angDiff(ru,mi))*57.3,nu?1:0,f>>3]);}
 return {O,ms};},[T,met]);
 for(const s of[0,1])for(const j of[0,1,2]){const L=o.O.filter(r=>r[0]===s&&r[1]===j),h=(k,m)=>(100*L.filter(r=>r[k]<=m).length/L.length).toFixed(0)+'%',md=L.map(r=>r[2]).sort((a,b)=>a-b)[L.length>>1];
  console.log(map,s?'CT':'TR',['passinho','correndo','parado'][j],'n',L.length,`| ${met}: até 15° ${h(2,15)} até 30° ${h(2,30)} mediana ${md.toFixed(0)}° sem resposta ${(100*L.filter(r=>r[4]).length/L.length).toFixed(0)}% | só o rumo: até 15° ${h(3,15)}`);}
 console.log(map,'custo por chamada',(o.ms/o.O.length).toFixed(3),'ms');await b.close();process.exit(0);})().catch(e=>{console.log('ERRO',e.message.slice(0,500));process.exit(1)});
