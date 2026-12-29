'use strict';
// Offline comparisons, source links and local zoom. Never fetch a source
// outside the machine. Distinguish the 960 testing page from the release.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright'),{pathToFileURL,fileURLToPath}=require('node:url');
const base=path.resolve(__dirname,'..'),folder=path.join(base,'tests','Pages16'),args=process.argv;
const draft=args.includes('--draft'),quick=args.includes('--quick'),output=[];
const src=pathToFileURL(path.join(base,'fronts','Three Halls.html')).href;
const check=async p=>{
 await p.waitForFunction(()=>Array.from(document.querySelectorAll('#stage img')).every(v=>!v.offsetWidth||(v.complete&&v.naturalWidth)));
 const info=await p.evaluate(()=>({
   gallery:document.querySelector('h2').textContent,
   width:document.body.scrollWidth,outer:document.documentElement.clientWidth,x:scrollX,
   stage:document.querySelector('#stage').offsetWidth,
   imgs:Array.from(document.querySelectorAll('#stage img')).filter(v=>v.offsetWidth).map(v=>v.naturalWidth)
 }));
 assert(info.width<=info.outer+1&&info.x===0,info.gallery+' overflow '+JSON.stringify(info));
 assert(info.imgs.length>=1&&info.imgs.every(n=>n>100));
 assert(info.stage>=Math.min(272,info.outer*.75));
 return info
};
(async()=>{
 fs.mkdirSync(folder,{recursive:true});
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-gpu']});
 try{
 for(const [width,height]of (quick?[[1360,930],[375,790]]:[[1500,1040],[1092,802],[740,900],[390,844],[320,701]])){
   const p=await b.newPage({viewport:{width,height}}),errors=[],links=[],shots=[],plates=[];
   p.on('pageerror',v=>errors.push(String(v)));p.on('requestfailed',r=>{if(!/ERR_ABORTED/.test(r.failure()?.errorText||''))errors.push(r.url())});
   await p.route(/^https?:/,r=>{errors.push(r.request().url());return r.abort()});
   p.setDefaultTimeout(13000);
   await p.goto(src+'#2604');
   const initial=await check(p);
   const manifest=await p.evaluate(()=>window.ROOMS);
   assert.equal(manifest.sections.length,3);assert.equal(manifest.width,draft?960:1600);
   const deep=!quick&&output.length===0;
   const snap=async tag=>{const name='Three-'+(draft?'scout-':'')+width+'-'+tag+'.jpg';
     await p.screenshot({fullPage:true,type:'jpeg',quality:90,path:path.join(folder,name)});shots.push(name)};
   const active=async (id)=>assert.equal(await p.locator('#'+id).getAttribute('aria-pressed'),'true');
   const count=async (n)=>{let f=await check(p);assert.equal(f.imgs.length,n);return f};
   await snap('start');
   for(const [i,group]of manifest.sections.entries()){
    await p.locator('#compare').click();await p.locator('.sections button').nth(i).click();
    assert(p.url().endsWith('#'+group.cover));await active('compare');
    assert.deepEqual((await count(2)).imgs,[manifest.width,manifest.width]);
    for(const mark of draft?['#module','#info']:['#module','#info','#solid','#exhibit']){
      const f=await p.locator(mark).evaluate(e=>e.href);assert(fs.existsSync(fileURLToPath(f)),f)
    }
    for(const [n,item]of group.views.entries()){
      if(!deep&&item.id!==group.cover)continue;
      await p.locator('.rail button').nth(n).click();let v=await count(2);
      assert.deepEqual(v.imgs,[manifest.width,manifest.width]);assert(p.url().endsWith('#'+item.id));
      assert.equal(v.gallery,item.name);assert(item.name);
      const row={id:item.id};
      if(item.source){
        await p.click('#real');await active('real');await count(2);
        const s=await p.locator('#source').evaluate(el=>el.href);assert.equal(s,new URL(item.source.url).href);
        links.push(item.id);
      }
      await p.click('#single');await active('single');
      const shot=async(name,url)=>{
       const f=await count(1);row[name]=f.imgs[0];
       assert.equal(row[name],url===item.now?manifest.width:3840);
       const file=await p.locator('#one a').evaluate(el=>el.href);
       assert.equal(file,new URL(url,src).href);assert(fs.existsSync(fileURLToPath(file)))
      };
      await shot('day',item.day||item.now);
      if(item.eve){await p.click('#time');await shot('evening',item.eve);await p.click('#time')}
      if(item.trace){
        await p.click('#trace');await active('trace');await shot('cycles',item.trace.path);
        if(item.id===group.cover&&deep)await snap('path-'+item.id);
        await p.click('#trace');
      }
      plates.push(row);await p.click('#compare')
    }
    await p.locator('#cut').focus();await p.keyboard.press('Home');
    assert.equal(await p.locator('#wipe').evaluate(v=>v.style.getPropertyValue('--split')),'0%');
    await p.locator('#cut').fill('745');
    assert.equal(await p.locator('#wipe').evaluate(v=>v.style.getPropertyValue('--split')),'74.5%');
    await p.locator('#cut').fill('405');
    const prev=p.url();await p.click('#next');assert.notEqual(p.url(),prev);await count(2);
    await p.keyboard.press('ArrowLeft');assert.equal(prev,p.url());
    await p.click('#real');await active('real');await count(2);
    const listed=group.views.filter(v=>v.source);assert(listed.length);
    assert.equal(await p.locator('.rail button:visible').count(),listed.length);
    if(i===1||deep)await snap('reference-'+(i+1));
    for(let h=0;h<(deep?listed.length:1);h++){
      const before=p.url();await p.click('#next');if(listed.length>1)assert.notEqual(before,p.url());
      assert(listed.some(v=>p.url().endsWith('#'+v.id)));await count(2);
    }
    await p.click('#single');await count(1);
    await p.locator('#one img').click();
    assert(await p.locator('#one img.closeup').count());
    await p.locator('#one img').click();
    assert.equal(await p.locator('#one img.closeup').count(),0);
    if(i===2)await snap('single')
   }
   if(!draft){
    const urls=await p.locator('a[href]').evaluateAll(els=>els.map(v=>v.href));
    for(const u of urls.filter(v=>v.startsWith('file:')))assert(fs.existsSync(fileURLToPath(u)),u)
   }
   if(manifest.show){
    assert.equal(manifest.show.takes.length,7);
    await p.click('#openFilm');
    assert(p.url().endsWith('#screening'));
    for(const id of [8011,8017,8024]){
     const at=manifest.show.starts[id];
     const e=p.locator('#screening [data-shot="'+id+'"]');
     await e.click();
     await p.waitForFunction(t=>{
       const v=document.querySelector('#ribbon');
       return v.readyState>=2&&!v.seeking&&!v.paused&&v.currentTime>=t&&v.currentTime<t+2
     },at);
     await p.locator('#ribbon').evaluate(v=>v.pause());
     assert.equal(await e.getAttribute('aria-current'),'true')
    }
    const player=await p.locator('#ribbon').evaluate(v=>[v.duration,v.videoWidth,v.videoHeight,v.poster]);
    assert(Math.abs(player[0]-48)<.06&&player[1]===1920&&player[2]===804);
    assert(fs.existsSync(fileURLToPath(player[3])));
    await p.click('#listen summary');
    const ids=manifest.show.takes.map(t=>t.shot);
    for(const n of (deep?ids:[0,8014,8029])){
     const el=p.locator('[data-listen="'+n+'"]');await el.click();
     await p.waitForFunction(i=>{
      const v=document.querySelector('#sound');
      return v.currentSrc.endsWith('/'+i+'.wav')&&v.readyState>1&&!v.paused&&v.currentTime>0
     },n);
     assert.equal(await el.getAttribute('aria-pressed'),'true');
     const s=await p.locator('#sound').evaluate(t=>[t.duration,t.currentSrc]);
     assert(Math.abs(s[0]-5.5)<.0001);
     assert(fs.existsSync(fileURLToPath(s[1])))
    }
    assert(await p.locator('#ribbon').evaluate(v=>v.paused));
    await p.locator('#screening [data-shot="8017"]').click();
    await p.waitForFunction(()=>document.querySelector('#sound').paused);
    await p.locator('#ribbon').evaluate(v=>v.pause());await check(p);
    await p.locator('#screening').screenshot({path:path.join(folder,'Study-'+width+'.jpg'),quality:87,type:'jpeg'})
   }else assert(draft);
   if(deep)assert.equal(links.length,manifest.pairs);
   assert.deepEqual(errors,[]);await p.close();
   output.push({width,height,initial,shots,links,plates,master:manifest.master,movie:manifest.show?.booklet});console.log(width,links.length,plates.length);
 }
 if(!draft&&!quick)fs.writeFileSync(path.join(base,'logs','ThreeHallsWeb16.json'),JSON.stringify(output,null,1)+'\n');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
