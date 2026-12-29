'use strict';
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('crypto');
const {pathToFileURL,fileURLToPath}=require('node:url'),{chromium}=require('playwright');
const base=path.resolve(__dirname,'..'),site=path.join(base,'sections','rooms');
const intro=pathToFileURL(path.join(site,'index.html')).href,archive=path.join(base,'tests','Rooms17','Web');
const profiles=[[1472,946],[1100,800],[820,1000],[390,844],[320,680],[800,384]];
const quick=process.argv.includes('--quick'),scout=process.argv.includes('--scout');
const where=process.argv.find(k=>k.startsWith('--at='))?.slice(5)||'';
const one=process.argv.find(k=>k.startsWith('--one='))?.slice(6);
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const receipt={profiles:[],targets:[]};
async function exercise(page){
 const report=await page.evaluate(()=>{
  let attempts=[];
  const stand=v=>JSON.stringify(v);
  const saved=path.route;
  for(let i=0;i<path.routes.length;i++){
   path.landing(i);const a=path.routes[i],dist=a.dist.at(-1);
   let samples=0,zerror=0,low=500,high=-500,detached=0,fall=0,maxTilt=0;
   let old=null;
   for(let n=0;n<=Math.ceil(dist/.016);n++){
    path.position(Math.min(n*.016,dist));
    let f=path.floorAt(...path.foot);
    let atEye=path.floorAt(path.pos[0],path.pos[1],path.foot[2]);
    if(f===null)detached++;
    if(atEye===null)fall++;
    if(old)zerror=Math.max(zerror,Math.abs(old[2]-path.foot[2]));
    if(!Number.isFinite(path.yaw+path.pitch))throw Error('Bad heading');
    maxTilt=Math.max(maxTilt,Math.abs(path.pitch));
    old=path.foot.slice();low=Math.min(low,f);high=Math.max(high,f);samples++;
   }
   path.landing(i);
   let p=path.foot.slice(),maxError=0,blocked=0;
   for(let j=1;j<a.pos.length;j++){
    const e=minus(a.pos[j],path.foot);path.yaw=Math.atan2(e[1],e[0]);
    if(!path.advance(0,Math.hypot(e[0],e[1]),0))blocked++;
    maxError=Math.max(maxError,Math.hypot(...minus(path.foot,a.pos[j])));
    path.follow(1/60);
   }
   const diff=path.foot[2]-p[2];
   attempts.push({name:a.name,samples,zerror,low,high,detached,fall,blocked,maxError,diff,maxTilt});
  }
  path.landing(saved);
  const observations=[];
  for(const [n,c] of Object.entries(path.views)){
   if(c.pos.every(v=>!v))throw Error('Empty camera '+n);
   // Pixel locations for a 3x3 stencil on the physical sensor, with
   // the camera's vertical shift measured in sensor widths.
   const [w,h]=c.size,projection=photograph(c,w,h);
   let error=0;
   for(const u of [.12,.5,.88])for(const v of [.12,.5,.88]){
    const p=plus(c.forward,plus(scale(c.right,(u-.5+c.shift[0])*c.sensor/c.focal),scale(c.up,((v-.5)*h/w+c.shift[1])*c.sensor/c.focal)));
    const x=.5+.5*(dot(p,projection.right)*projection.lens[0]/dot(p,projection.forward)-projection.shift[0]);
    const y=.5+.5*(dot(p,projection.up)*projection.lens[1]/dot(p,projection.forward)-projection.shift[1]);
    error=Math.max(error,Math.hypot((x-u)*w,(y-v)*h));
   }
   observations.push({n,error});
  }
  return {site,attempts,observations};
 });
 console.log(JSON.stringify(report));return report;
}
async function main(){
 fs.mkdirSync(archive,{recursive:true});
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 try{
 for(const [width,height]of(one?[one.split('x').map(Number)]:scout?[[1190,776]]:quick?[profiles[1],profiles[3]]:profiles)){
  const ctx=await b.newContext({viewport:{width,height},deviceScaleFactor:1,hasTouch:width<700});
  let errors=[];
  const page=await ctx.newPage();page.setDefaultTimeout(80000);
  page.on('pageerror',e=>{console.error('Page failure',e);errors.push(e.message);});
  page.on('console',e=>{if(e.type()==='error'){console.error('Console',e.text().slice(0,455));errors.push(e.text().slice(0,170));}});
  page.on('request',r=>{if(!/^file:|^data:|^blob:/.test(r.url()))errors.push('Network '+r.url());});
  const outcome={width,height,steps:[]};receipt.profiles.push(outcome);
  const shot=async name=>{
   const info=await page.evaluate(()=>{
    const boxes=Object.fromEntries(['stage','gate','room','modebox','plane','selection','hints','speed','title','relight','see'].map(id=>{
     const r=el(id).getBoundingClientRect();return [id,[r.x,r.y,r.width,r.height].map(Math.round)];
    }));
    return {mode:path.kind,id:path.id,site,route:path.route,pos:path.pos,err:renderer.g.getError(),metrics:renderer.metrics,
      scroll:[document.body.scrollWidth-innerWidth,document.body.scrollHeight-innerHeight],boxes,position:el('progress').value};
   });
   assert.equal(info.err,0);assert(info.metrics.drawn>100);
   const p=path.join(archive,width+'-'+name+'.png');
   await page.screenshot({path:p,animations:'disabled'});outcome.steps.push({name,...info,image:sha(p)});
   console.log(width,name,info.site,info.mode,info.id,info.scroll,info.metrics.drawn,info.metrics.passes);
  };
  const ready=async space=>{
   await page.waitForFunction(k=>document.body.dataset.ready==='error'||(document.body.dataset.ready==='yes'&&(!k||document.body.dataset.site===k)),space);
   assert.equal(await page.getAttribute('body','data-ready'),'yes',await page.locator('#status').textContent());
  };
  const settled=()=>page.waitForFunction(()=>started&&renderer.metrics.passes>=(el('quality').value==='auto'?5:1)&&!renderer.metrics.moving);
  if(!scout)await page.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>document.getElementById('quality').value='low'));
  console.log('Open',width,height,where);
  await page.goto(intro+(where?'#'+where:''));await ready();
  if(scout){
   await settled();await shot('entry'+where);
   console.log(JSON.stringify(outcome.steps.at(-1).boxes));
   await page.selectOption('#quality','low');
   if(!where)await page.locator('#photo').click();
   await page.waitForFunction(()=>path.kind==='camera'&&!el('see').hidden);
   await page.locator('#see').click();await page.waitForFunction(()=>el('print').naturalWidth>0);
   await shot('reveal'+where);
  }else{
  const click=id=>page.locator('#'+id).click();
  const push=k=>page.keyboard.press(k);
  const test=async(sel,value)=>{assert.equal(await page.evaluate(sel),value)};
  const keyStep=async(key,shift=false)=>{
   await page.focus('#room');const from=await page.evaluate(()=>path.pos.slice());
   if(shift)await page.keyboard.down('Shift');
   await page.keyboard.down(key);
   let diff;
   try{
    await page.waitForFunction(p=>Math.hypot(...minus(path.pos,p))>.003,from);
    diff=await page.evaluate(p=>Math.hypot(...minus(path.pos,p)),from);
   }finally{
    await page.keyboard.up(key);
    if(shift)await page.keyboard.up('Shift');
   }
   assert(diff>.003);await settled();return diff;
  };
  const compare=async external=>{
   await page.waitForFunction(()=>path.kind==='camera'&&!el('see').hidden);
   await settled();await click('see');
   await page.waitForFunction(()=>comparing&&el('print').complete&&el('print').naturalWidth>0);
   const a=await page.evaluate(()=>{
    const links=['model','studio','album'].map(i=>el(i).href);
    const g=el('gate'),im=el('print');
    return {links:links.concat(im.src),key:path.id,actual:[im.naturalWidth,im.naturalHeight],declared:[options.w,options.h],ratio:g.clientWidth/g.clientHeight,aspect:path.views[path.id].size};
   });
   assert.deepEqual(a.actual,a.declared);assert(Math.abs(a.ratio-a.aspect[0]/a.aspect[1])<.02,JSON.stringify(a));
   for(const item of a.links)assert(fs.statSync(fileURLToPath(item)).size>60,item);
   const rail=page.locator('#wipe');
   await rail.press('End');await test(()=>el('screen').style.getPropertyValue('--line'),'100%');
   await rail.press('Home');await test(()=>el('screen').style.getPropertyValue('--line'),'0%');
   await rail.evaluate(x=>{x.value='46';x.dispatchEvent(new Event('input'));});
   if(external)await shot('split-'+a.key);
   await push('Escape');await test(()=>comparing,false);await page.focus('#room');
   outcome.compare??=[];outcome.compare.push({id:a.key,source:a.actual});
  };
  const review=async()=>{
   const result=await exercise(page);
   for(const r of result.attempts){
    assert.equal(r.fall+r.detached+r.blocked,0,JSON.stringify(r));assert(r.maxError<.0001);
   }
   assert.equal(result.attempts.length,4);
   assert(result.observations.every(v=>v.error<.003));
   receipt.targets.push(result);
   await page.evaluate(()=>{readyState();flag(false);});await settled();
  };
  const touchStick=async()=>{
   const x=await page.evaluate(()=>{let b=canvas.getBoundingClientRect();return [b.x+.235*b.width,b.y+.661*b.height,path.pos.slice()];});
   const [px,py,p]=x;
   const dev=await ctx.newCDPSession(page);
   const point=(type,dx,dy)=>dev.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:px+dx,y:py+dy,id:0}]});
   try{
    await point('touchStart',0,0);await point('touchMove',0,-48);
    await page.waitForFunction(p=>stickY>.75&&Math.hypot(...minus(path.pos,p))>.005,p);
    await point('touchEnd',0,0);
    await page.waitForFunction(()=>!stickY&&!touch.size&&!el('stick').style.left);
    outcome.stick=true;
   }finally{await dev.detach();}
  };
  await settled();
  const broad=(!one&&receipt.profiles.length===1)||!!one;
  await shot('initial');
  if(broad){
   await review();await click('help');await test(()=>el('guide').open,true);
   await push('Escape');await test(()=>el('guide').open,false);
   await click('run');await page.waitForFunction(()=>playing&&path.distance>.023);await push('Space');await test(()=>playing,false);
   await page.locator('#progress').evaluate(el=>{el.value=650;el.dispatchEvent(new Event('input'));});await settled();
   await test(()=>Math.abs(path.distance/path.routes[path.route].dist.at(-1)-.65)<.001,true);
   await shot('stairs');
   await click('return');await settled();
   outcome.wasd=await keyStep('w',true);
   await push('r');await push('f');await test(()=>path.kind,'fly');
   outcome.rise=await keyStep('e');
   await click('walk');await test(()=>path.kind,'walk');
   await push('h');await test(()=>document.body.classList.contains('clean'),true);
   await click('ui');await test(()=>document.body.classList.contains('clean'),false);
   if(await page.isVisible('#plane')){
    await click('plane');await test(()=>expanded,true);await click('plane');
   }
   await push('r');await click('photo');await page.selectOption('#camera','3001');await compare(true);
   await page.evaluate(()=>location.hash='Windows-3');await ready('Windows');await test(()=>path.route,2);
   await review();await shot('hall');await page.selectOption('#trip','1');await test(()=>path.route,1);
   await click('photo');await page.selectOption('#camera','3101');await compare(true);
   await page.locator('[data-site=Circle]').click();await ready('Circle');await review();
   await click('photo');await page.selectOption('#camera','3207');await compare(true);
   await page.selectOption('#camera','3209');await compare(true);
   const origin=await page.evaluate(()=>path.pos.slice());
   await push('t');await ready('Panel');await test(()=>path.id,3303);await compare(true);
   await test(()=>path.kind,'camera');
   const x=await page.evaluate(p=>Math.hypot(...minus(path.pos,p)),origin);assert(x<.0001,'Seat change moved camera '+x);
   await click('walk');await click('return');await review();await shot('forum');
   await click('fly');
   const pos=await page.evaluate(()=>path.pos.slice());await click('relight');await ready('Circle');await test(()=>path.kind,'fly');
   assert.deepEqual(await page.evaluate(()=>path.pos),pos);
  }else if(width<700){
   await touchStick();await click('return');
   await click('run');await page.waitForFunction(()=>path.distance>.01);await click('run');
   assert(await page.isVisible('#progress'));await shot('paused');
   await page.evaluate(()=>location.hash='3209');await ready('Circle');await compare(true);
   await click('relight');await ready('Panel');await test(()=>path.id,3303);await settled();await shot('seats');
  }else{
   await click('photo');await page.selectOption('#camera','3001');await compare(true);
   await click('next');await test(()=>path.id!==3001,true);
  }
  }
  assert.deepEqual(errors,[]);
  await ctx.close();
 }
 if(!scout&&!one){
   assert.equal(receipt.targets.length,4);
   assert.equal(receipt.targets.flatMap(q=>q.observations).length,31);
   receipt.files={};
   const assets=['index.html','room.css','index17.js','doors.js','echo.js','travel.js','arrival.js','../../fronts/details-index.js'];
   for(const key of receipt.targets.map(p=>p.site))assets.push('banks/'+key+'.js','banks/'+key+'Field.js','banks/'+key+'Silver.js','banks/'+key+'Direct.js');
   for(const name of assets)receipt.files[name]=sha(path.join(site,name));
   const file=path.join(base,'logs','Halls16',quick?'RoomWebQuick.json':'RoomWeb.json');
   receipt.browser=b.version();
   fs.writeFileSync(file,JSON.stringify(receipt,null,1)+'\n');
   console.log('Verified offline rooms',receipt.profiles.length,'screens.',receipt.targets.flatMap(q=>q.attempts).reduce((sum,item)=>sum+item.samples,0),'route samples');
 }
 }finally{await b.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1});
