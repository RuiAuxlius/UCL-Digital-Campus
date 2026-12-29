'use strict';
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const root=path.resolve(__dirname,'..'),book=path.join(root,'sections','rooms'),d=path.join(root,'tests','Rooms17');
async function main(){
 const width=Number(process.argv[2]),keys=process.argv.slice(3);
 const dir=keys[0].startsWith('--folder=')?keys.shift().split('=')[1]:'';
 if(!/^[A-Za-z0-9_-]*$/.test(dir))throw Error('Folder');
 const out=path.join(d,dir);fs.mkdirSync(out,{recursive:true});
 const max=keys.length===0||keys[0]==='--all';
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 try{
  const page=await browser.newPage({viewport:{width:1024,height:960}});
  page.on('pageerror',e=>console.error('Page',String(e)));page.on('console',e=>console.log(e.type(),e.text().substring(0,280)));
  await page.goto(pathToFileURL(path.join(book,'echo.js')).href);
  await page.evaluate(()=>document.body.replaceChildren());
  for(const file of ['index17.js','echo.js','travel.js'])await page.addScriptTag({url:pathToFileURL(path.join(book,file)).href});
  await page.evaluate(()=>{window.pilot=document.createElement('canvas');document.body.append(pilot);window.view=new WindowLight(pilot);});
  const sequence=max?await page.evaluate(()=>Object.values(STOPS).flatMap(s=>s.order.map(String))):keys;
  for(let n of sequence){
   const p=await page.evaluate(async({n,width,max})=>{
    let k=Number(n.slice(0,4)),area=Object.keys(STOPS).find(id=>STOPS[id].order.includes(k));
    if(view.key!==area)window.data=await view.open(area,console.log);
    const camera=data.views[k];
    if(max)width=Math.round(width*camera.size[0]/Math.max(...camera.size));const h=Math.round(width*camera.size[1]/camera.size[0]);
    const optics=photograph(camera,width,h);
    const steps=Number(n.split('-')[1]||1),start=performance.now();
    for(let j=0;j<steps;j++)view.render(optics,width,h,false,j);
    const url=pilot.toDataURL('image/png');
    return {url,m:view.metrics,time:Math.round(performance.now()-start),err:view.g.getError()};
   },{n,width,max});
   console.log(n,p.time,p.m,p.err);
   if(p.err||!p.m.drawn)throw Error('GL failure');
   fs.writeFileSync(path.join(out,n+'.png'),Buffer.from(p.url.split(',')[1],'base64'));
  }
 }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1});
