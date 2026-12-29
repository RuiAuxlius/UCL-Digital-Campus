/* Read-only local viewer tests. Run with playwright on the Node module path.
   Headless Chromium uses its normal file:// restrictions. It is muted only
   inside this process, and a test double receives clipboard writes. */
'use strict';
const { chromium }=require('playwright'),path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {pathToFileURL,fileURLToPath}=require('node:url');
const D=path.resolve(__dirname,'..'),out=path.join(D,'tests','Pages15');
const argv=process.argv.slice(2),demo=argv.includes('--draft'),base=path.join(D,'video');
const entries=[['camera','fronts/Registration.html'],['south','fronts/South.html'],['share','video/Share/index.html'],['steps','video/Footsteps.html']];
const subset=argv.filter(x=>!x.startsWith('-'));
const shots=[[1430,930],[393,852],[1024,768],[768,1000],[320,612]],records=[];
const links=new Set();
fs.mkdirSync(out,{recursive:true});
// Stage preview-only HTML in a test directory, keeping release paths untouched.
// Use relative assets under the project root and no external network access.
function edition(key,file){
 if(!demo||!['share','steps'].includes(key))return path.join(D,file);
 const dir=fs.mkdtempSync(path.join(out,'proof-'));
 const link=(dest,source)=>{
  const p=path.join(dir,dest),src=path.join(D,source);
  fs.mkdirSync(path.dirname(p),{recursive:true});
  fs.symlinkSync(path.relative(path.dirname(p),src),p);
 };
 link('score','score');link('fronts','fronts');
 if(key==='share'){
  fs.mkdirSync(path.join(dir,'video/Share'),{recursive:true});
  for(const f of ['index.html','copy.js','share.js','print.css','发布文案.txt','发片指南.txt'])
   fs.copyFileSync(path.join(D,'video/Share',f),path.join(dir,'video/Share',f));
  for(const f of ['UCL 48s.mp4','UCL 48s EN.mp4','UCL 96s.mp4','UCL Tall.jpg','UCL Feed.jpg','UCL Lamp.jpg','UCL Wide.jpg'])
   link('video/Share/'+f,'tmp/films/Letterpress/proof/'+f);
  link('video/Share/UCL 15s.mp4','tmp/films/Crossing/proof.mp4');
  link('video/Share/Refrain 4K.mp4','tmp/films/Refrain/960/preview.mp4');
  link('video/Between Two Gates 4K.mp4','tmp/films/Passage/960/preview.mp4');
 }else{
  link('video/Steps','video/Steps');
  for(const f of ['Footsteps.html','footsteps.js','footsteps.css'])
   fs.copyFileSync(path.join(D,'video',f),path.join(dir,'video',f));
  link('video/Flagstones 4K.mp4','tmp/films/OneTake/960/review.mp4');
 }
 return path.join(dir,file);
}
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'chrome',args:['--mute-audio']});
 try{
 for(const [key,file] of entries){
  if(subset.length&&!subset.includes(key))continue;
  const page=await browser.newPage({deviceScaleFactor:1,viewport:{width:1430,height:930},reducedMotion:'reduce'});
  page.setDefaultTimeout(12000);
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.addInitScript(()=>{Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async v=>{window.copied=v}}})});
  const url=pathToFileURL(edition(key,file)).href+(demo&&key==='camera'?'?dailies':'');
  const attr=async(s,k)=>page.locator(s).getAttribute(k),txt=s=>page.locator(s).innerText();
  const clip=async(id)=>page.screenshot({path:path.join(out,id+'.jpg'),quality:89,animations:'disabled',type:'jpeg'});
  const dimensions=async()=>page.evaluate(()=>({w:innerWidth,d:document.documentElement.scrollWidth,scroll:scrollY,h:document.documentElement.scrollHeight}));
  const checkSize=async()=>{
   const size=await dimensions();
   assert.ok(size.d<=size.w+1,JSON.stringify(size));return size;
  };
  const point=async(s)=>page.locator(s).click();
  const addLinks=async()=>{
   for(const href of await page.locator('a[href],video[src],audio[src],img[src]').evaluateAll(nodes=>nodes.map(n=>n.href||n.src)))
    if(href&&href.startsWith('file:'))links.add(fileURLToPath(href));
  };
  const duration=async(s,secs)=>{
   await page.waitForFunction(([s,t])=>Math.abs(document.querySelector(s).duration-t)<.075,[s,secs]);
   return page.locator(s).evaluate(v=>[v.videoWidth,v.videoHeight,v.duration]);
  };
  for(const [width,height]of (argv.includes('--quick')?shots.slice(0,2):shots)){
   const id=key+'-'+width,rec={key,width,height};
   await page.setViewportSize({width,height});
   await page.goto(url,{waitUntil:'load'});
   await page.addStyleTag({content:'html,body{scroll-behavior:auto!important}'});
   await page.evaluate(async()=>{await document.fonts.ready});
   if(key==='camera'){
    rec.size=await checkSize();rec.anchors=0;
    const decode=()=>page.evaluate(()=>Promise.all([document.getElementById('photo').decode(),document.getElementById('render').decode()]));
    await decode();await clip(id);
    await point('#targets');assert.equal(await attr('#targets','aria-pressed'),'true');
    for(const k of [6,7,8,0,1,2,3,4,5]){
     await page.locator('#row button').nth(k).click();await decode();
     assert.equal(await txt('#cam'),'CAM '+(2520+k));
     assert.equal(await txt('#warning'),'');assert.equal(await txt('#after'),demo?'试渲':'Cycles');
     await checkSize();rec.anchors+=await page.locator('#pins .spot').count();
     await addLinks();if([0,1,4,8].includes(k)&&width===1430)await clip(id+'-'+k);
    }
    assert.equal(rec.anchors,149);
    await point('[data-mode="veil"]');assert.ok(await page.locator('#fade').isVisible());
    await page.locator('#local').setInputFiles(path.join(D,'tests/LensesI/015-2525.png'));await decode();
    assert.ok(await page.locator('#reset').isVisible());assert.ok(await page.locator('#targets').isDisabled());
    await point('#reset');await decode();assert.equal(await attr('#before','hidden'),null);
    assert.equal(await txt('#before'),'现场');await point('#prev');assert.equal(await txt('#cam'),'CAM 2524');
   }
   if(key==='south'){
    await page.evaluate(()=>Promise.all(['now','past'].map(k=>document.getElementById(k).decode())));
    assert.equal(await attr('#compare','aria-valuetext'),'新版占 79%');
    assert.equal(await page.locator('#reference figure').count(),9);
    await clip(id);rec.size=await checkSize();
    if(width>400||width===393){
     await point('[data-cut="50"]');await point('#next');
     assert.equal(await txt('#folio'),'CAM 2403');assert.equal(await attr('#compare','aria-valuetext'),'新版占 50%');
     await point('#wide');await page.keyboard.press('ArrowRight');await page.keyboard.press('3');
     assert.equal(await txt('#folio'),'CAM 2404');assert.equal(await attr('#compare','aria-valuetext'),'新版占 100%');
     await page.keyboard.press('Escape');assert.equal(await attr('#wide','aria-pressed'),'false');
     await page.locator('#tabs button').nth(3).click();assert.equal(await txt('#folio'),'CAM 2441');
     assert.equal(await txt('#walkno'),'路线 2501');
     await page.goto(url+'#cam-2453');await page.waitForFunction(()=>document.getElementById('folio').textContent==='CAM 2453');
     await page.evaluate(()=>Promise.all(['now','past'].map(k=>document.getElementById(k).decode())));
     await clip(id+'-stock');await checkSize();
    }
    if(width===1430){
     rec.cameras=await page.evaluate(async()=>{
      const unique=new Set();
      for(let i=0;i<41;i++){
       const el=document.getElementById('now'),old=document.getElementById('past');
       await Promise.all([el.decode(),old.decode()]);
       if(el.naturalWidth!==1600||old.naturalWidth!==1600||!document.getElementById('problem').hidden)throw new Error(el.src);
       unique.add(el.src);
       document.getElementById('next').click();
      }
      return unique.size;
     });
     assert.equal(rec.cameras,41);
     if(!demo){
      await page.evaluate(()=>Promise.all([...document.images].map(im=>{im.loading='eager';return im.decode()})));
      await page.locator('#program button').nth(2).click();rec.movie=await duration('#cut',96);
      await page.waitForFunction(()=>document.getElementById('cut').currentTime>=48);
      await page.locator('#cut').evaluate(v=>v.pause());await clip(id+'-film');
     }
    }
   }
   if(key==='share'){
    rec.movie=await duration('#feature',48);
    assert.equal(rec.movie[0],1080);
    await clip(id);rec.size=await checkSize();
    for(const i of [0,1,3,2]){
     if(i===0)await page.locator('#feature').evaluate(v=>{v.currentTime=6});
     await point('[data-i="'+i+'"]');
     await duration('#feature',i===2?96:i===3?15:48);
     assert.equal(await page.locator('#feature').evaluate(v=>v.loop),i===3);
     if(i===1)await page.waitForFunction(()=>Math.abs(document.querySelector('#feature').currentTime-6)<.1);
     assert.equal(await attr('.save','href'),['UCL 48s.mp4','UCL 48s EN.mp4','UCL 96s.mp4','UCL 15s.mp4'][i]);
     await addLinks();await checkSize();
    }
    await page.evaluate(()=>scrollTo(0,0));await clip(id+'-wide');
    await point('#listen');await page.waitForFunction(()=>!document.querySelector('#tune').paused);
    await point('#listen');assert.ok(await page.locator('#tune').evaluate(x=>x.paused));
    for(const i of [0,1,2,3,4]){
     await page.locator('.pills button').nth(i).click();await point('#copytext');
     const words=await txt('#words'),copy=await page.evaluate(()=>window.copied);
     assert.ok(copy.includes(words.trim()),'caption '+i);await checkSize();
    }
    await point('#copycredit');assert.ok((await page.evaluate(()=>window.copied)).includes('ODbL'));
    await page.evaluate(()=>Promise.all([...document.images].map(im=>{im.loading='eager';return im.decode()})));
   }
   if(key==='steps'){
    rec.movie=await duration('#screen',4413/24);
    assert.equal(await page.locator('#chapters button').count(),10);
    await clip(id);rec.size=await checkSize();
    await point('#next');assert.equal(await txt('#place'),'South Gate passage');
    await page.locator('#chapters button').nth(7).click();
    assert.equal(await txt('#place'),'Institute of Making');
    await page.waitForFunction(()=>!document.getElementById('screen').seeking);
    const scene=page.locator('#screen');await scene.evaluate(v=>v.play());
    await point('#room');
    await page.waitForFunction(()=>{const v=document.getElementById('screen'),a=document.getElementById('audio');
     return !v.paused && (v.audioTracks?.[1]?.enabled||(!a.paused&&Math.abs(v.currentTime-a.currentTime)<.2))});
    await page.waitForFunction(()=>document.getElementById('screen').currentTime>133.75);
    await point('#score');await scene.evaluate(v=>v.pause());
    assert.ok(await page.locator('#audio').evaluate(a=>a.paused));assert.ok(await page.locator('#alert').isHidden());
    await page.locator('#plan').evaluate(el=>{
     const mat=el.getScreenCTM(),p=new DOMPoint(91.5,6.59).matrixTransform(mat);
     el.dispatchEvent(new MouseEvent('click',{clientX:p.x,clientY:p.y,bubbles:true}));
    });
    assert.ok(Math.abs((await scene.evaluate(v=>v.currentTime))-63)<.75);
    await page.locator('#chapters button').last().click();assert.ok(await page.locator('#next').isDisabled());
    await checkSize();
    if(!demo)assert.equal(rec.movie[0],3840);
   }
   await addLinks();assert.deepEqual(errors,[]);
   console.log(id,JSON.stringify(rec));records.push(rec);
  }
  await page.close();
 }
 const missing=[...links].filter(p=>!fs.existsSync(p)).map(p=>path.relative(D,p));
 if(missing.length)console.log('missing',missing.join('\n'));
 if(!demo)assert.deepEqual(missing,[]);
 if(!demo&&!subset.length&&!argv.includes('--quick')){
  fs.writeFileSync(path.join(D,'logs','Pages15.json'),JSON.stringify({records,local:links.size,missing},null,1)+'\n');
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
