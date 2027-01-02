// node tools/blocos.js [PASTA] : refaz geo-dust2.bin e geo-mirage.bin (blocos de 30 cm para visão e tiro, piso fino e laje do CT) a partir de
// tools/colisao-*.bin (malha de colisão oficial, AWGQ, projeto awpy-data). Rode quando mudar HT, solid ou a grade no index.html: o piso depende delas.
// node tools/blocos.js confere : só compara com os arquivos que estão na pasta (sai com erro se diferir)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),z=require('zlib');const conf=process.argv[2]==='confere',R=path.resolve(conf?'.':process.argv[2]||'.');
const MONTA=String.raw`(async comp=>{
    const ds=new DecompressionStream('deflate-raw');
    const raw=new Uint8Array(await new Response(new Blob([comp.slice(60)]).stream().pipeThrough(ds)).arrayBuffer());
    const nV=(comp[4]|comp[5]<<8|comp[6]<<16|comp[7]<<24)>>>0,nF=(comp[8]|comp[9]<<8|comp[10]<<16|comp[11]<<24)>>>0;
    const hd=new DataView(comp.buffer,comp.byteOffset,60);
    const x0=hd.getFloat64(12,true),x1=hd.getFloat64(20,true),y0=hd.getFloat64(28,true),y1=hd.getFloat64(36,true),z0=hd.getFloat64(44,true),z1=hd.getFloat64(52,true);
    const qv=new Uint16Array(raw.buffer,raw.byteOffset,nV*3); // 0..65535 SEM sinal (int16 estoura metade dos vertices)
    const fo=Math.ceil(nV*6/4)*4;
    const fc=new Uint32Array(raw.buffer,raw.byteOffset+fo,nF*3);
    /* mesma transformação do radar oficial + âncora Z por quantis (idênticas às
       das tabelas HT: bots e malha coincidem por construção) */
    /* mesma transformação do radar oficial; escala VERTICAL agora é a MESMA
       da horizontal (antes o mundo era achatado a ~30%: paredes/portal menor
       que os bots, que sempre foram tamanho humano real). O e/o são o antigo
       ×fator de descompressão (dust2 ×3.42702, mirage ×2.86024) — malha e
       grade HT continuam casadas por construção. */
    const R_=IS_MIR?{px:-3230,py:1713,sc:5.0,e:.03,o:10.5829}:{px:-2476,py:3239,sc:4.4,e:.034101,o:5.9287};
    const W=1024*R_.sc;
    const pos=new Float32Array(nV*3);
    for(let i=0;i<nV;i++){
      const wx=x0+qv[i*3]*(x1-x0)/65535,wy=y0+qv[i*3+1]*(y1-y0)/65535,wz=z0+qv[i*3+2]*(z1-z0)/65535;
      pos[i*3]=(wx-R_.px)/W*153.6-76.8;
      pos[i*3+1]=R_.e*wz+R_.o;
      pos[i*3+2]=(R_.py-wy)/W*153.6-76.8;
    }
    /* v187: OCLUSÃO 3D REAL (Mirage; v189 também Dust2) — a grade 2D não sabe de janela,
       mureta, varanda nem andar de cima: bloqueava duelos clássicos
       (Selva×Escadas, Conector×Topo do Meio, Van×B) e deixava ver através
       do piso. Rasteriza a malha oficial em voxels de 30 cm; visão e bala
       (rayBlock) passam a usar só isto. Movimento continua na grade. */
    { /* v189: Dust2 também (erro de duelo ~15% → ~4%) */
      const VN=VXN,VC=VXC,VL=VXL,VY0=-3,VD=VXD,V=new Uint32Array(VN*VN*VXW),FL=new Float32Array(VN*VN).fill(NaN);
      for(let f=0;f<nF;f++){const ia=fc[f*3]*3,ib=fc[f*3+1]*3,ic=fc[f*3+2]*3;
        const ax=pos[ia],ay=pos[ia+1],az=pos[ia+2],bx=pos[ib]-ax,by=pos[ib+1]-ay,bz=pos[ib+2]-az,cx=pos[ic]-ax,cy=pos[ic+1]-ay,cz=pos[ic+2]-az;
        const ymn=Math.min(ay,ay+by,ay+cy),ymx=Math.max(ay,ay+by,ay+cy);if(ymx<VY0||ymn>VY0+VL*VD)continue;
        const xmn=Math.min(ax,ax+bx,ax+cx),xmx=Math.max(ax,ax+bx,ax+cx),zmn=Math.min(az,az+bz,az+cz),zmx=Math.max(az,az+bz,az+cz);
        if(xmx<-76.8||xmn>76.8||zmx<-76.8||zmn>76.8)continue;
        const L=Math.max(Math.hypot(bx,by,bz),Math.hypot(cx,cy,cz),Math.hypot(bx-cx,by-cy,bz-cz)),n=Math.max(1,Math.min(3200,Math.ceil(L/(VC*.4))));
        const nx=by*cz-bz*cy,ny=bz*cx-bx*cz,nz=bx*cy-by*cx,up=Math.abs(ny)>.6*Math.hypot(nx,ny,nz);
        for(let i=0;i<=n;i++){const u=i/n;for(let j=0;j<=n-i;j++){const v=j/n;
          const x=ax+bx*u+cx*v,y=ay+by*u+cy*v,z=az+bz*u+cz*v;
          const c=Math.floor((x+76.8)/VC),r=Math.floor((z+76.8)/VC),l=Math.floor((y-VY0)/VD);
          if(c<0||r<0||c>=VN||r>=VN||l<0||l>=VL)continue;
          /* v256: fresta das Portas do Meio (Dust2). O vão real entre as folhas tem 0,6 m; os voxels engordavam cada ponta e fechavam a linha do AWP */
          if(!IS_MIR&&x>-6.92&&x<-6.3&&z>-23.4&&z<-20.1&&y>2.05&&y<6.2)continue;
          V[(r*VN+c)*VXW+(l>>5)]|=1<<(l&31);
          if(up){const k=r*VN+c,g=HT[Math.min(N-1,Math.floor(r*VC/CELL))*N+Math.min(N-1,Math.floor(c*VC/CELL))],o=FL[k];if(Math.abs(y-g)<1.6&&(o!==o||Math.abs(y-g)<Math.abs(o-g)))FL[k]=y;}}}}
      REAL.vox=V;REAL.fl=FL;
      const g=()=>Array.from({length:64},()=>[99,-99]),Z=g(),X=g(),q=VN/64; // até onde vai o cenário: em cada faixa de x (Z) e de z (X)
      for(let r=0;r<VN;r++)for(let c=0;c<VN;c++){let w=0;for(let k=0;k<VXW;k++)w|=V[(r*VN+c)*VXW+k];if(!w)continue;
        const a=Z[c/q|0],b=X[r/q|0],x=c*VC-76.8,z=r*VC-76.8;if(z<a[0])a[0]=z;if(z>a[1])a[1]=z;if(x<b[0])b[0]=x;if(x>b[1])b[1]=x;}
      REAL.bz=Z;REAL.bx=X;}
    const K_SHELL=4;
    const DIST=new Int16Array(N*N).fill(-1);
    {
      const dq=[];
      for(let i=0;i<N*N;i++)if(solid[i]!==1){DIST[i]=0;dq.push(i);}
      for(let h=0;h<dq.length;h++){
        const k=dq[h],cc=k%N,rr=(k/N)|0,dv=DIST[k];
        for(const nk of [cc>0?k-1:-1,cc<N-1?k+1:-1,rr>0?k-N:-1,rr<N-1?k+N:-1]){
          if(nk<0||DIST[nk]>=0)continue;
          DIST[nk]=dv+1;dq.push(nk);
        }
      }
    }
    /* faces da laje CT/Varanda (Dust2): topo = piso da Varanda, o resto = fundo/teto do spawn */
    const iCT=[],iCTd=[];
    if(!IS_MIR)for(let f=0;f<nF;f++){
      const a=fc[f*3],b=fc[f*3+1],c=fc[f*3+2];
      const cx3=(pos[a*3]+pos[b*3]+pos[c*3])/3,cy3=(pos[a*3+1]+pos[b*3+1]+pos[c*3+1])/3,cz3=(pos[a*3+2]+pos[b*3+2]+pos[c*3+2])/3;
      if(!(cx3>=8&&cx3<=32&&cz3>=-60&&cz3<=-34&&cy3>=7.4&&cy3<=9.6))continue;
      if(DIST[Math.max(0,Math.min(N-1,(cz3+HALF)/CELL|0))*N+Math.max(0,Math.min(N-1,(cx3+HALF)/CELL|0))]>K_SHELL)continue;
      const ex=pos[b*3]-pos[a*3],ey=pos[b*3+1]-pos[a*3+1],ez=pos[b*3+2]-pos[a*3+2],fx=pos[c*3]-pos[a*3],fy=pos[c*3+1]-pos[a*3+1],fz=pos[c*3+2]-pos[a*3+2];
      const nx=ey*fz-ez*fy,ny=ez*fx-ex*fz,nz=ex*fy-ey*fx,Ln=Math.sqrt(nx*nx+ny*ny+nz*nz)||1;
      (ny/Ln>.6?iCT:iCTd).push(a,b,c);
    }
    /* GRADE DA LAJE CT/VARANDA: usada por rayBlock (visão e tiro) para
       impedir atravessar o piso/teto nos dois sentidos. Só a laje real,
       não todos os telhados do mapa. */
    {
      const SG=new Float32Array(N*N).fill(-1);
      for(let f=0;f<iCT.length;f+=3){
        const ia=iCT[f]*3,ib=iCT[f+1]*3,ic=iCT[f+2]*3;
        const ax=pos[ia],ay=pos[ia+1],az=pos[ia+2];
        const bx=pos[ib],bz=pos[ib+2],cx2=pos[ic],cz2=pos[ic+2];
        const my=(ay+pos[ib+1]+pos[ic+1])/3;
        const cA=(ax+HALF)/CELL,cB=(bx+HALF)/CELL,cC=(cx2+HALF)/CELL;
        const rA=(az+HALF)/CELL,rB=(bz+HALF)/CELL,rC=(cz2+HALF)/CELL;
        const cLo=Math.max(0,Math.floor(Math.min(cA,cB,cC))),cHi=Math.min(N-1,Math.ceil(Math.max(cA,cB,cC)));
        const rLo=Math.max(0,Math.floor(Math.min(rA,rB,rC))),rHi=Math.min(N-1,Math.ceil(Math.max(rA,rB,rC)));
        for(let r=rLo;r<=rHi;r++)for(let c=cLo;c<=cHi;c++){
          const px=(c+.5)*CELL-HALF,pz=(r+.5)*CELL-HALF;
          const s1=(px-ax)*(bz-az)-(pz-az)*(bx-ax);
          const s2=(px-bx)*(cz2-bz)-(pz-bz)*(cx2-bx);
          const s3=(px-cx2)*(az-cz2)-(pz-cz2)*(ax-cx2);
          if((s1<0||s2<0||s3<0)&&(s1>0||s2>0||s3>0))continue;
          const k=r*N+c;if(SG[k]<0||my>SG[k])SG[k]=my; // topo mais ALTO da Varanda
        }
      }
      /* v207f: o topo do parapeito da borda leste da Varanda (~7,7 m, 1,4 m abaixo do piso) entrava como laje:
         o bot ficava preso em cima dele, nem na Varanda nem no chão. Vira chão comum: a borda inteira é beirada
         de onde se pula para o chão do CT (como nas demos), sem degrau fantasma */
      for(let k=0;k<N*N;k++){if(!(SG[k]>0)||SG[k]>8.5)continue;const x=(k%N)*CELL-HALF+CELL/2,z=((k/N)|0)*CELL-HALF+CELL/2;
        if(x>24.5&&x<28&&z>-50&&z<-33){let hiN=false;for(let d=-3;d<=0;d++){const k2=k+d;if(SG[k2]>8.5)hiN=true;}if(hiN)SG[k]=-1;}}
      REAL.ctSlabGrid=SG;
      /* FUNDO da laje por célula (face de baixo mais baixa). Também marca a
         estrutura sobre o spawn CT ("o spawn fica embaixo do Short"): a malha
         tem ali um fundo a ~8 m e um topo a ~17 m, sem piso andável no nav.
         Ninguém pula da Varanda para dentro dela, e ela bloqueia visão e tiro
         (no mapa real não há visão do A para o B por cima do spawn). */
      const CB=new Float32Array(N*N).fill(-1);
      for(let f=0;f<iCTd.length;f+=3){
        const ia=iCTd[f]*3,ib=iCTd[f+1]*3,ic=iCTd[f+2]*3;
        const ax=pos[ia],az=pos[ia+2],bx=pos[ib],bz=pos[ib+2],cx2=pos[ic],cz2=pos[ic+2];
        const my=(pos[ia+1]+pos[ib+1]+pos[ic+1])/3;
        const cA=(ax+HALF)/CELL,cB=(bx+HALF)/CELL,cC=(cx2+HALF)/CELL;
        const rA=(az+HALF)/CELL,rB=(bz+HALF)/CELL,rC=(cz2+HALF)/CELL;
        const cLo=Math.max(0,Math.floor(Math.min(cA,cB,cC))),cHi=Math.min(N-1,Math.ceil(Math.max(cA,cB,cC)));
        const rLo=Math.max(0,Math.floor(Math.min(rA,rB,rC))),rHi=Math.min(N-1,Math.ceil(Math.max(rA,rB,rC)));
        for(let r=rLo;r<=rHi;r++)for(let c=cLo;c<=cHi;c++){
          const px=(c+.5)*CELL-HALF,pz=(r+.5)*CELL-HALF;
          const s1=(px-ax)*(bz-az)-(pz-az)*(bx-ax);
          const s2=(px-bx)*(cz2-bz)-(pz-bz)*(cx2-bx);
          const s3=(px-cx2)*(az-cz2)-(pz-cz2)*(ax-cx2);
          if((s1<0||s2<0||s3<0)&&(s1>0||s2>0||s3>0))continue;
          const k=r*N+c;if(CB[k]<0||my<CB[k])CB[k]=my;
        }
      }
      /* v207f: a coluna do parapeito leste também não é "prédio sobre o spawn": sem isso não havia beirada para pular */
      for(let k=0;k<N*N;k++){if(!(CB[k]>0)||SG[k]>0)continue;const x=(k%N)*CELL-HALF+CELL/2,z=((k/N)|0)*CELL-HALF+CELL/2;
        if(x>24.5&&x<27&&z>-50&&z<-33&&SG[k-1]>8.5)CB[k]=-1;}
      REAL.ctCeilGrid=CB;
    }

    const b64=u=>{let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s);};
    const nf=VXN*VXN+2*N*N,F=new Float32Array(nf);F.set(REAL.fl);F.set(REAL.ctSlabGrid,VXN*VXN);F.set(REAL.ctCeilGrid,VXN*VXN+N*N);
    const u=new Uint8Array(F.buffer),nb=REAL.vox.byteLength,o=new Uint8Array(nb+nf*4);o.set(new Uint8Array(REAL.vox.buffer));
    for(let j=0;j<4;j++)for(let i=0;i<nf;i++)o[nb+j*nf+i]=u[4*i+j];return b64(o);})`;
(async()=>{let mau=0;const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 for(const m of ['dust2','mirage']){const p=await b.newPage();
  await p.route('http://callout.local/**',r=>{const f=path.join(R,decodeURIComponent(new URL(r.request().url()).pathname));if(!fs.existsSync(f)||/\.bin$/.test(f))return r.fulfill({status:404,body:''});r.fulfill({status:200,contentType:f.endsWith('.html')?'text/html':'application/javascript',body:fs.readFileSync(f)});});
  await p.route(/fonts\./,r=>r.fulfill({status:200,body:''}));await p.goto('http://callout.local/index.html?map='+m);await p.waitForFunction(()=>typeof bombAudio==='function');
  const cru=fs.readFileSync(path.join(__dirname,'colisao-'+m+'.bin')).toString('base64');
  const o=Buffer.from(await p.evaluate(([cod,cru])=>{const t=atob(cru),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return (0,eval)(cod)(u);},[MONTA,cru]),'base64');
  const f=path.join(R,'geo-'+m+'.bin');
  if(conf){const ok=z.inflateRawSync(fs.readFileSync(f).subarray(4)).equals(o);console.log(m,ok?'igual':'DIFERENTE: rode node tools/blocos.js');if(!ok)mau=1;}
  else{const c=Buffer.concat([Buffer.from('CVX1'),z.deflateRawSync(o,{level:9})]);fs.writeFileSync(f,c);console.log(m,o.length,'->',c.length);}await p.close();}
 await b.close();process.exit(mau);})();
