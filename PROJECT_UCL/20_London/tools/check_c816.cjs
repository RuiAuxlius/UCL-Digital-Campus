'use strict';
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL,fileURLToPath}=require('node:url'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'tests','Pages16','C8');
const trial=process.argv.includes('--trial'),quick=process.argv.includes('--quick');
const link=pathToFileURL(path.join(root,'video','Campus','C8','index.html')).href;
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const output=[];
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-gpu']});
 try{
 for(const [width,height]of [[1500,930],[390,844],[1020,780],[768,1024],[320,702]].slice(0,quick?2:5)){
  const p=await b.newPage({viewport:{width,height},deviceScaleFactor:width===390?2:1});p.setDefaultTimeout(23000);
  const err=[];p.on('pageerror',e=>err.push(e.message));p.on('request',r=>{if(!r.url().startsWith('file:'))err.push(r.url())});
  const shot=label=>p.screenshot({path:path.join(dir,(trial?'Scout':'Print')+width+label+'.jpg'),quality:90,fullPage:label==='Page'});
  const fit=async()=>{
   const [page,bad]=await p.evaluate(()=>[document.documentElement.scrollWidth,[...document.querySelectorAll('article,h1,.take,nav,.label,button,.ticket,.music,#post,footer')].filter(q=>q.clientWidth&&q.scrollWidth>q.clientWidth+2).map(q=>q.className||q.id)]);
   assert(page<=width+1,page+'px');assert.deepEqual(bad,[]);
  };
  const match=async j=>{
   await p.waitForFunction(n=>document.querySelector('#take').innerText===String(n).padStart(2,'0'),j,{timeout:6200});
   await p.waitForFunction(()=>[...document.images].every(i=>!i.offsetWidth||(i.complete&&i.naturalWidth>0)));
   assert.equal(await p.locator('#reel [aria-pressed=true]').count(),1);
   await fit();
   if(trial)assert((await p.getAttribute('#still','src')).includes('/0'+j+'/'));
   else{
    await p.waitForFunction(j=>{const q=document.getElementById('feature');return q.readyState>=2&&!q.seeking&&Math.abs(q.currentTime-(j-1)*3)<.08},j);
    assert.deepEqual(await p.$eval('#feature',v=>[v.videoWidth,v.videoHeight,Math.round(v.duration*24)]),[2048,858,576]);
   }
   return p.locator('#plate').getAttribute('href');
  };
  await p.goto(link);
  await p.waitForFunction(()=>document.fonts.ready);
  assert.equal(await p.locator('#feature').isVisible(),!trial);
  await p.locator('.ticket img').scrollIntoViewIfNeeded();await p.evaluate(()=>window.scrollTo(0,0));
  await p.waitForFunction(()=>[...document.images].every(i=>!i.offsetWidth||(i.complete&&i.naturalWidth>0)));
  await fit();
  await shot('Page');
  const score=await p.$eval('#score',async q=>{q.muted=true;await q.play();return q.duration});
  assert(Math.abs(score-24)<.1);
  await p.waitForFunction(()=>document.querySelector('#score').currentTime>.09);
  if(!trial){
   await p.locator('#start').click();
   await p.waitForFunction(()=>document.querySelector('#feature').currentTime>.17&&document.querySelector('#score').paused);
   await p.$eval('#feature',v=>v.pause());
  }else await p.$eval('#score',v=>v.pause());
  let glassCount=0;
  const onGlass=async(j)=>{
   await p.click('#look');
   await p.waitForFunction(()=>document.getElementById('glass').open&&document.getElementById('lenticular').naturalWidth===2048&&!document.getElementById('lenticular').hidden);
   const frame=async(scale)=>{
    await p.waitForFunction(z=>Number(document.getElementById('lenticular').dataset.scale)===z,scale);
    const g=await p.evaluate(()=>{
     const d=document.getElementById('glass'),i=document.getElementById('lenticular'),w=document.getElementById('lensPan');
     const a=i.getBoundingClientRect(),z=w.getBoundingClientRect(),b=d.getBoundingClientRect();
     return [d.scrollWidth-d.clientWidth,a.width*devicePixelRatio/i.naturalWidth,a.height*devicePixelRatio/i.naturalHeight,
       b.left,innerWidth-b.right,a.width-z.width,a.height-z.height,a.left-z.left,a.top-z.top,i.naturalWidth,i.naturalHeight];
    });
    assert(g[0]<2&&g[3]>=0&&g[4]>-1,JSON.stringify(g));
    if(scale)assert(Math.abs(g[1]-scale)<.001&&Math.abs(g[2]-scale)<.001,JSON.stringify(g));
    else assert(g[5]<.32&&g[6]<.32,JSON.stringify(g));
    return g;
   };
   await frame(1);await p.click('#smallLens');await frame(0);
   await p.click('#doubleLens');const x=await frame(2);
   await p.focus('#lensPan');await p.keyboard.press('ArrowLeft');await p.keyboard.press('ArrowUp');
   const y=await frame(2);
   if(x[7]<-12&&x[5]>80)assert(y[7]>x[7],JSON.stringify([x,y]));
   await p.keyboard.press('1');await frame(1);
   if(j===7)await shot('Loupe');
   if(await p.isVisible('#thatRoom')){
    await p.click('#thatRoom');
    await p.waitForFunction(()=>{const u=document.getElementById('lenticular');return Math.max(u.naturalWidth,u.naturalHeight)===3840&&!u.hidden});
    const c=await frame(1);
    if(j===7)assert(c[9]===3840&&c[10]===2559);
    await p.click('#thisFilm');
    await p.waitForFunction(()=>document.getElementById('lenticular').naturalWidth===2048&&!document.getElementById('lenticular').hidden);
    await frame(1);glassCount++;
   }
   if(!trial){
    assert(await p.isVisible('#compare'));
    const link=await p.locator('#compare').evaluate(n=>n.href);
    assert(fs.statSync(fileURLToPath(link)).size>50000);
   }
   await p.keyboard.press('Escape');
   assert(!(await p.isVisible('#glass')));
   await fit();
  };
  const pics=[];
  for(let j=1;j<=8;j++){
   await p.locator('#reel button').nth(j-1).click();
   const file=await match(j);pics.push(file);
   for(const u of await p.$$eval('.take a',a=>a.map(x=>x.href))){
    assert(fs.statSync(fileURLToPath(u)).size>100,u);
   }
   if((j===7||j===2||j===4)&&await p.isVisible('#look'))await onGlass(j);
   if(j===7){
    await p.locator('#screen').evaluate(i=>i.scrollIntoView({block:'start'}));await shot('Rake');
   }
  }
  assert.equal(new Set(pics).size,8);
  await p.click('#next');await match(1);
  await p.click('#prev');await match(8);
  await p.locator('#reel button').last().press('ArrowLeft');await match(7);
  await p.goto(link+'#p3');await match(3);
  if(!trial){
   await p.$eval('#feature',async v=>{v.muted=true;v.currentTime=23.4;await v.play()});
   await p.waitForFunction(()=>document.querySelector('#feature').ended&&document.querySelector('#clock').value==='00:24');
  }
  const mentions=await p.$$eval('a',list=>list.filter(q=>q.offsetWidth).map(q=>q.href).filter(v=>v.startsWith('file:')));
  for(const u of mentions)assert(fs.existsSync(fileURLToPath(u)),u);
  if(!trial)assert(glassCount===3);
  const row={width,height,glassCount,stills:pics.length,score,duration:trial?null:24,links:mentions.length,err};console.log(JSON.stringify(row));output.push(row);
  assert.deepEqual(err,[]);await p.close();
 }
 }finally{await b.close()}
 if(!trial&&!quick){
  const base=path.join(root,'logs','Halls16','C8');
  fs.writeFileSync(path.join(base,'Web.json'),JSON.stringify({assembly:sha(path.join(base,'Programme.json')),code:sha(__filename),checks:output},null,1)+'\n');
 }
})().catch(e=>{console.error(e);process.exitCode=1});
