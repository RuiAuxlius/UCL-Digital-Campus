'use strict';
// Compare both moving integrators with repeated independent subpixel
// exposures from a fixed eye at every tested animation frame.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const D=path.resolve(__dirname,'..'),folder=path.join(D,'sections','rooms');
const opt=(name,def)=>process.argv.slice(2).find(k=>k.startsWith('--'+name+'='))?.slice(name.length+3)||def;
const name=opt('name','Motion'),width=+opt('width',512),count=+opt('count',10);
const height=Math.round(width*.61),shots=opt('camera','3001,3101,3202,3209,3305').split(',').map(Number);
const channels=opt('channels','still,plain,timed').split(',');
const dest=path.join(D,'tests','Rooms17',name);
const src=process.argv.includes('--draft')?path.join(D,'tmp','Rooms17','reproject.js'):path.join(folder,'echo.js');
const steps=+opt('passes',5),msaa=process.argv.includes('--multisample');
async function main(){
 assert(/^[A-Za-z_0-9]+$/.test(name)&&width>180&&width<1500&&count>2&&count<=72&&[5,7].includes(steps));
 fs.mkdirSync(dest,{recursive:true});
 const chrome=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 const errors=[];
 try{
  const p=await chrome.newPage({viewport:{width:990,height:698}});
  p.on('pageerror',e=>{errors.push(e.message);console.error(e.message);});
  p.on('console',e=>{if(e.type()==='error'){errors.push(e.text());console.error(e.text());}});
  await p.goto(pathToFileURL(path.join(folder,'echo.js')).href);await p.evaluate(()=>document.body.replaceChildren());
  for(let file of [path.join(folder,'index17.js'),src,path.join(folder,'travel.js')])await p.addScriptTag({url:pathToFileURL(file).href});
  await p.evaluate(()=>{window.canvas=document.createElement('canvas');document.body.append(canvas);window.room=new WindowLight(canvas);});
  for(const n of shots){
   const ref=await p.evaluate(async n=>{
    const key=Object.keys(STOPS).find(k=>STOPS[k].order.includes(n));
    if(room.key!==key)window.data=await room.open(key,()=>{});
    return data.views[n];
   },n);
   for(const pass of channels){
    const logs=[];
    console.log(n,pass,width,count);
    for(let i=0;i<count;i++){
     const target=path.join(dest,n+'-'+pass+'-'+String(i).padStart(2,'0')+'.png');
     const rec=await p.evaluate(({ref,width,height,i,pass,steps})=>{
      const v=photograph(ref,width,height);
      const t=i*.068;
      // Dolly in and a slight lateral drift and pan. Real matrices,
      // regenerated culling and depth at every stop. Half a metre total.
      const a=.0043*i+.00041*Math.sin(i*1.4);
      v.forward=plus(scale(ref.forward,Math.cos(a)),scale(ref.right,Math.sin(a)));
      v.right=plus(scale(ref.right,Math.cos(a)),scale(ref.forward,-Math.sin(a)));
      v.pos=plus(ref.pos,plus(scale(ref.forward,t*.64),scale(ref.right,t*.35)));
      if(i===0)room.history=null;
      const active=pass!=='still';
      room.motion=pass==='timed';
      const from=performance.now();
      for(let j=0;j<(active?1:steps);j++)room.render(v,width,height,active,j);
      const url=canvas.toDataURL('image/png'),ms=performance.now()-from;
      return {url,ms:Math.round(ms),count:room.metrics.drawn,reuse:room.metrics.reuse,samples:room.metrics.samples,error:room.g.getError(),eye:v.pos};
     },{ref,width,height,i,pass,steps});
     const png=Buffer.from(rec.url.split(',')[1],'base64');delete rec.url;
     assert(!rec.error&&rec.count>0&&png.length>1000);
     if(msaa){assert([2,4].includes(rec.samples));}else assert.equal(!!rec.reuse,pass==='timed'&&i>0);
     fs.writeFileSync(target,png);logs.push(rec);
    }
    fs.writeFileSync(path.join(dest,n+'-'+pass+'.json'),JSON.stringify(logs)+'\n');
    console.log(n,pass,'total ms',logs.reduce((s,e)=>s+e.ms,0));
   }
  }
  assert.deepEqual(errors,[]);
 }finally{await chrome.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1});
