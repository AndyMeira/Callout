const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const ROOT=process.env.CROOT||path.join(__dirname,'..');
module.exports.open=async function(map='dust2'){
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const ctx=await b.newContext({viewport:{width:1000,height:600},serviceWorkers:'block'});
 await ctx.route('http://callout.local/**',r=>{const u=new URL(r.request().url());const f=path.join(ROOT,u.pathname==='/'?'index.html':decodeURIComponent(u.pathname));
  if(!fs.existsSync(f))return r.fulfill({status:404,body:''});r.fulfill({status:200,contentType:f.endsWith('.html')?'text/html':f.endsWith('.js')?'application/javascript':'application/octet-stream',body:fs.readFileSync(f)});});
 await ctx.route(/fonts\.(googleapis|gstatic)/,r=>r.fulfill({status:200,body:''}));
 const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text().slice(0,200))});
 await p.goto('http://callout.local/index.html?map='+map);
 await p.waitForFunction(()=>typeof REAL!=='undefined'&&(IS_MIR||REAL.ctSlabGrid),null,{timeout:60000});
 return {b,p,errs};
};
