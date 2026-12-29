'use strict';
// Compare RGBA8 in the same WebGL2 framebuffer with and without per-instance
// frustum/section rejection. Compare the full untrimmed room on each reload.
const {chromium}=require('playwright'),{pathToFileURL}=require('node:url');
const fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),proof=path.join(root,'tests','Pages16','Geometry'),
 early=process.argv.includes('--draft'),tiny=process.argv.includes('--quick'),book=early?proof:path.join(root,'sections');
const src=pathToFileURL(path.join(book,'Halls.html')).href;
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
(async()=>{
 fs.mkdirSync(proof,{recursive:true});
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 try{
  const results=[],files={};let failed=[];
  for(const id of (tiny?['student','bentham','theatre']:['student','sky','bentham','theatre','pit','foyer'])){
   const p=await browser.newPage({viewport:{width:1280,height:932}});
   p.setDefaultTimeout(120000);
   p.on('pageerror',e=>{failed.push(e.message);console.log(e.message)});
   p.on('requestfailed',r=>{const u=r.url();failed.push(u);console.log(u)});
   p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,250))});
   await p.goto(src+'#'+id);
   await p.waitForFunction(k=>active&&!forced&&!dirty&&latest&&plate.key===k,id);
   await p.screenshot({path:path.join(proof,'cut-'+id+'.jpg'),quality:84,fullPage:true});
   const shots=await p.evaluate(async mini=>{
    const all=[],gl=renderer.g,w=416,h=234;
    const frame=(v,reference)=>{
     renderer.uncut=reference;
     const buf=new Uint8Array(w*h*4);
     renderer.draw(v,w,h,false);
     gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,buf);
     if(gl.getError()!==0||gl.isContextLost())throw Error('WebGL error');
     return {count:renderer.total,draws:renderer.calls,buf}
    };
    for(const mode of (mini?['axon']:['axon','eye','plan'])){
     view=mode;
     f=Math.floor(steps.length*.46);
     if(mode==='plan'){state.h=plate.cut+.32;q('glass').checked=true;q('axis').value='1';q('lateral').value='39'}
     const v=viewpoint(w,h);
     const candidate=frame(v,false),ref=frame(v,true);let error=0,delta=0,n=0;
     for(let i=0;i<ref.buf.length;i++){
       const dif=Math.abs(ref.buf[i]-candidate.buf[i]);
       if(dif)error++;
       if(dif>delta)delta=dif;
       if(ref.buf[i]<160)n++;
     }
     const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',ref.buf))).map(n=>n.toString(16).padStart(2,'0')).join('');
     all.push({id:plate.key,mode,course:course.id,frame:f+1,base:ref.count,candidate:candidate.count,calls:candidate.draws,plainCalls:ref.draws,sha,n,error,delta})
    }
    return all
   },tiny);
   await p.close();
   for(const r of shots){
    console.log(id,r.mode,r.candidate,'/',r.base,r.error,r.delta,r.n);
    assert(r.error===0&&r.delta===0&&r.n>20&&r.candidate>0&&r.base>=r.candidate,JSON.stringify(r));
    results.push(r)
   }
  }
  assert.deepEqual(failed,[]);
  for(const name of ['venues.js','views16.js','mirror16.js','Halls.html','parts/H161.js','parts/H162.js','parts/H163.js'])files[name]=hash(path.join(book,name));
  if(!tiny){
   const fn=early?path.join(proof,'Optimize.json'):path.join(root,'logs','Frustum16.json');
   fs.writeFileSync(fn,JSON.stringify({files,frames:results},null,1)+'\n')
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
