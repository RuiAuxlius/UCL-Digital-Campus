'use strict';
const {chromium}=require('playwright');
const path=require('node:path'),crypto=require('node:crypto'),fs=require('node:fs');
const {pathToFileURL,fileURLToPath}=require('node:url'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),dir=path.dirname(root),out=path.join(root,'tests','Programme17');
const entry=path.join(dir,'放映单.html'),url=pathToFileURL(entry).href;
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const fast=process.argv.includes('--quick');
const sizes=fast?[[1440,922],[390,844]]:[[1488,966],[1194,804],[892,805],[820,1024],[390,844],[320,668],[844,390]];
async function exercise(){
 fs.mkdirSync(out,{recursive:true});
 let catalog=JSON.parse(fs.readFileSync(path.join(root,'logs/Halls16/Showcase17.json'),'utf8'));
 assert.equal(sha(entry),catalog.sha256);
 const report={source:sha(__filename),page:sha(entry),count:catalog.count,names:catalog.titles,views:[],movies:[]};
 const errors=[];
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-audio-output','--disable-dev-shm-usage','--disable-gpu','--renderer-process-limit=2']});
 try{
  const ctx=await browser.newContext({viewport:{width:1400,height:922},deviceScaleFactor:1});
  const p=await ctx.newPage();p.setDefaultTimeout(47000);
  p.on('pageerror',e=>errors.push(String(e)));
  p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  const arrived=async tag=>p.waitForFunction(k=>current.key===k&&!v.error&&v.readyState>=1&&v.videoWidth>0,tag);
  const click=sel=>p.locator(sel).click();
  const pick=async tag=>{
    await click('.tile[data-key="'+tag+'"]');
    await arrived(tag);
    await p.waitForFunction(k=>v.currentSrc===new URL(k,document.baseURI).href, catalog.entries.find(q=>q.key===tag).mp4);
  };
  await p.goto(url,{waitUntil:'domcontentloaded'});await arrived(catalog.entries[0].key);
  assert.deepEqual(await p.evaluate(()=>films),catalog.entries);
  const checkFiles=async()=>{
    for(const a of await p.locator('a[href],video[src],img[src]').evaluateAll(a=>a.map(b=>b.href||b.src))){
      assert.ok(a.startsWith('file:'),a);
      const f=fileURLToPath(a);assert.ok(f.startsWith(dir+path.sep),f);
      assert.ok(fs.statSync(f).isFile(),f);
    }
  };
  const layout=async(w,h,shot)=>{
    await p.setViewportSize({width:w,height:h});
    await p.evaluate(async()=>{await document.fonts.ready;window.scrollTo(0,0);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))});
    const status=await p.evaluate(()=>{
      const a=el('.window').getBoundingClientRect(),b=el('.guide').getBoundingClientRect(),c=el('.show').getBoundingClientRect();
      const clipped=nodes('a,button,h1,.line,.series,#summary,header,footer,.guide,.links').filter(e=>e.offsetWidth&&e.scrollWidth>e.clientWidth+3).map(e=>(e.id||e.className||e.textContent).slice(0,34));
      return {x:innerWidth,y:innerHeight,width:document.documentElement.scrollWidth,clipped,player:[Math.round(a.width),Math.round(a.height)],guide:b.top>c.bottom||b.left>c.right,view:list.clientHeight,title:current.title};
    });
    assert.equal(status.width,w,JSON.stringify(status));assert.deepEqual(status.clipped,[],JSON.stringify(status));
    assert.ok(status.guide&&status.view>=113,JSON.stringify(status));
    if(shot){
     report.views.push(status);
     await p.screenshot({path:path.join(out,'Programme-'+w+'.jpg'),type:'jpeg',quality:88,fullPage:true});
    }
  };
  for(const [w,h] of sizes)await layout(w,h,true);
  await p.setViewportSize({width:1332,height:899});
  await checkFiles();
  for(const [term,sec] of [['JBR',96],['IOE',180.75],['maths building',87.75],['phynieas',246.75],['Student Centre',192],['keyboard',270.75]]){
    await p.fill('#query',term);
    const target=await p.locator('#marks button:visible').first().getAttribute('data-frame');
    const wanted=(term==='keyboard'&&catalog.entries[0].key==='open')?270.75:sec;
    assert.equal(Number(target),Math.round(wanted*24),term);
  }
  await p.fill('#query','zzzUnlisted');assert.ok(await p.locator('#nohits').isVisible());
  await p.fill('#query','IOE');await p.locator('#query').press('Enter');
  await p.waitForFunction(()=>!v.paused&&v.currentTime>=180.75&&v.readyState>=2);
  await p.evaluate(()=>v.pause());
  assert.equal(await p.evaluate(()=>markKeys[spot].dataset.frame),String(180.75*24));
  await p.fill('#query','');await click('#next');
  await p.waitForFunction(()=>v.currentTime>=184.50&&v.readyState>=2);await p.evaluate(()=>v.pause());
  await click('#prev');await p.waitForFunction(()=>v.currentTime>=180.75&&v.currentTime<183&&v.readyState>=2);
  await p.evaluate(()=>v.pause());
  for(const name of ['竖屏','宽银幕','横屏','全部']){
   await click('.choices [data-filter="'+name+'"]');
   assert.equal(await p.locator('.tile:visible').count(),catalog.entries.filter(m=>name==='全部'||m.width===name).length)
  }
  for(const f of catalog.entries){
    await pick(f.key);await checkFiles();
    const facts=await p.evaluate(()=>{
     return {key:current.key,frames:Math.round(v.duration*24),shape:[v.videoWidth,v.videoHeight],stops:markKeys.length,downloads:nodes('#links a').length};
    });
    assert.equal(facts.frames,f.frames);assert.deepEqual(facts.shape,f.shape);assert.equal(facts.stops,f.marks.length);
    assert.ok(facts.downloads>=4);report.movies.push(facts);
    if(f.width==='竖屏')await layout(390,844,false);
    await p.setViewportSize({width:1250,height:781});
    if(!fast||f.key===catalog.entries[0].key){
     if(await p.locator('.lead').isVisible())await click('.lead');
     else {await p.focus('body').catch(()=>{});await p.evaluate(()=>{document.activeElement.blur()});await p.keyboard.press('Space');}
     await p.waitForFunction(()=>v.currentTime>.04&&!v.paused);
     await p.evaluate(()=>v.pause());
     await p.evaluate(()=>playmark(markKeys.length-1));let target=f.marks.at(-1)[0]/24;
     await p.waitForFunction(t=>v.currentTime>=t&&v.readyState>=2&&!v.seeking,target);
     await p.evaluate(()=>v.pause());
     assert.ok(await p.locator('#next').isDisabled());
    }
    console.log('Verified',f.key,facts.frames,facts.stops);
  }
  assert.deepEqual(errors,[]);
  await p.goto(url+'#tall');await arrived('tall');await p.evaluate(()=>v.pause());
  await p.goto(url+'#home');await arrived(catalog.entries[0].key);
  assert.ok(await p.evaluate(()=>!v.error));
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,fast?'Proof.json':'Browser.json'),JSON.stringify(report,null,1)+'\n');
  console.log('Views',report.views.length,'/ edits',report.count);
 }finally{await browser.close()}
}
exercise().catch(e=>{console.error(e);process.exitCode=1});

