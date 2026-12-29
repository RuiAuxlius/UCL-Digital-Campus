'use strict';
const {chromium}=require('playwright');
const path=require('node:path'),crypto=require('node:crypto'),fs=require('node:fs');
const {pathToFileURL,fileURLToPath}=require('node:url'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..'),dir=path.join(base,'video','Campus'),out=path.join(base,'tests','Evening17');
const url=pathToFileURL(path.join(dir,'Evening.html')).href;
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const flag=n=>process.argv.includes('--'+n);
const arg=n=>process.argv.find(k=>k.startsWith('--'+n+'='))?.split('=')[1];
const scout=flag('scout'),quick=flag('quick'),preview=arg('film'),more=flag('all');
const sizes=[[1512,982],[1190,784],[920,911],[820,1130],[390,844],[320,668],[856,390]];
const report={screens:[],films:{},optical:[]};
async function main(){
 fs.mkdirSync(out,{recursive:true});const errors=[];
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-audio-output','--mute-audio','--disable-gpu','--disable-dev-shm-usage']});
 try{
 const ctx=await browser.newContext({deviceScaleFactor:1,viewport:{width:1366,height:900}});
 const p=await ctx.newPage();
 p.setDefaultTimeout(24000);
 p.on('pageerror',e=>{console.error(e);errors.push(e.message);});
 p.on('console',e=>{if(e.type()==='error'){console.error(e.text());errors.push(e.text());}});
 p.on('request',r=>{if(!/^(file|data|blob):/.test(r.url()))errors.push('external '+r.url());});
 p.on('requestfailed',r=>{if(r.failure()?.errorText!=='net::ERR_ABORTED')errors.push([r.url(),r.failure()]);});
 const shot=async name=>{
  const f=path.join(out,name+'.png');
  await p.screenshot({path:f,animations:'disabled',fullPage:true});
  return sha(f);
 };
 const ready=async k=>{await p.waitForFunction(key=>document.body.dataset.ready===film.key&&(!key||film.key===key),k);};
 const click=id=>p.locator('#'+id).click(),key=x=>p.keyboard.press(x);
 const eq=async(a,b)=>assert.deepEqual(await p.evaluate(a),b);
 const arrived=async k=>{
  await p.waitForFunction(n=>!video.seeking&&settle===-1&&Math.abs(frame-n)<1&&(n===0||Math.abs(current()-n)<1),k);
 };
 const visible=async()=>p.waitForFunction(()=>optic.open&&loaded===sequence&&!still.hidden&&still.naturalWidth===2048);
 await p.goto(url+(preview?'#'+preview:''));
 await ready();
 const vol=await p.evaluate(()=>({stage:PROGRAMME.stage,keys:films.map(f=>f.key)}));
 report.stage=vol.stage;
 console.log('Evening',vol);
 for(const [width,height]of(scout?[sizes[0],sizes[4]]:quick?[sizes[1],sizes[4]]:sizes)){
  await p.setViewportSize({width,height});await p.evaluate(()=>Promise.all(Array.from(strip.querySelectorAll('img')).map(im=>im.decode())));
  const measure=await p.evaluate(()=>{
   let boxes={},over=[];
   for(const id of ['name','intro','watch','tc','toggle','location','cue','glass','find','strip','files','details','enter','issue','side','bill','forward','speed','locate']){
    const el=document.getElementById(id),r=el.getBoundingClientRect();
    if(!r.width)continue;
    boxes[id]=[r.x,r.y,r.width,r.height].map(Math.round);
    if(r.left<-.1||r.right>innerWidth+.1)over.push(id);
   }
   return {boxes,over,extra:document.documentElement.scrollWidth-innerWidth};
  });
  const uid=await shot((preview||vol.stage)+'-'+width);
  console.log(width,height,measure.extra,measure.over,measure.boxes.watch,measure.boxes.cue);
  assert.equal(measure.extra,0);assert.deepEqual(measure.over,[]);
  report.screens.push({width,height,...measure,image:uid});
 }
 if(scout){
  await click('issue');await shot((preview||vol.stage)+'-files');await key('Escape');
  return;
 }
 await p.setViewportSize({width:1074,height:804});
 for(const keyName of vol.keys){
  const go=p.locator('[data-key="'+keyName+'"]');await go.click();await ready(keyName);
  const row=await p.evaluate(()=>film);
  const checks=report.films[keyName]={cuts:[],raw:[],links:[]};
  console.log('Check',keyName,row.frames,row.shots.length);
  assert.equal(row.frames,row.shots.reduce((n,r)=>n+r.n,0));
  await eq(()=>[video.videoWidth,video.videoHeight],row.size);
  checks.cover=await shot(row.key+'-cover');
  await click('files');
  const targets=await p.locator('#downloads a').evaluateAll(list=>list.map(a=>a.href));
  for(const target of targets){
   const file=fileURLToPath(target);
   assert(fs.statSync(file).size>0);checks.links.push(path.relative(dir,file));
  }
  assert.equal(targets.length,Object.keys(row.links).length);
  if(row.text)await eq(()=>el('social').value,row.text);
  await key('Escape');await p.evaluate(()=>video.muted=true);await click('watch');
  await p.waitForFunction(()=>!intro&&!video.paused&&current()>4);
  await click('toggle');await eq(()=>video.paused,true);
  await click('audio');await eq(()=>video.muted,false);await click('audio');
  await click('speed');await eq(()=>video.playbackRate,.75);await p.evaluate(()=>video.playbackRate=1);
  await click('find');
  const end=row.shots.at(-1);
  await p.fill('#query',end.title[0].toLowerCase());
  assert((await p.locator('#jump button:visible').count())>0);
  await p.locator('#jump button').last().click();await arrived(end.a);
  await eq(()=>selected, row.shots.length-1);
  await p.locator('.cell').first().click();await arrived(0);
  await click('forward');await arrived(row.shots[1].a);
  await key('ArrowLeft');await arrived(row.shots[1].a-1);
  await eq(()=>selected,0);
  await key('ArrowRight');await arrived(row.shots[1].a);
  await eq(()=>selected,1);
  if(!quick)await shot(keyName+'-playing');
  const look=quick?[row.shots[1],end]:row.shots;
  for(const [index,r]of look.entries()){
   await p.evaluate(n=>goTo(n),r.index-1);await arrived(r.a);
   await eq(()=>selected,r.index-1);
   await eq(()=>el('glass').hidden,!r.folder);
   if(r.room){
    const f=await p.locator('#enter').evaluate(a=>a.href);assert(f.endsWith('#'+r.room));assert(fs.existsSync(fileURLToPath(f)));
   }
   checks.cuts.push(r.a);
   if(!r.folder)continue;
   await click('glass');await visible();await eq(()=>opt.n,1);
   await key('ArrowRight');await visible();await eq(()=>opt.n,2);
   await p.locator('#shuttlebar').evaluate(a=>{a.value=36;a.dispatchEvent(new Event('input'));});
   await visible();
   const pair=await p.isVisible('#twin');
   assert.equal(pair,[2,4,7].includes(r.cam)&&vol.keys.includes('doors')&&vol.keys.includes('ticket'));
   if(pair){
    const old=await p.evaluate(()=>still.src);await click('rev');await visible();
    const first=await p.evaluate(()=>still.src);await click('second');await visible();
    const second=await p.evaluate(()=>still.src);assert.notEqual(first,second);
    assert.equal(r.plate==='orig'?first:second,old);
    const four=async()=>p.waitForFunction(()=>optic.open&&loaded===sequence&&!still.hidden&&still.naturalWidth===3840&&still.naturalHeight===1608);
    assert(await p.isVisible('#scope'));
    await key('ArrowRight');await visible();await eq(()=>opt.n,37);
    await click('scope');await four();await eq(()=>opt.n,36);
    await eq(()=>el('scope').getAttribute('aria-pressed'),'true');
    const local=await p.evaluate(()=>[still.src,el('png').href,opt.rows[1].photo]);
    assert.equal(local[0],local[1]);
    assert.equal(fileURLToPath(local[0]),path.resolve(dir,local[2].png));
    const digest=sha(fileURLToPath(local[0]));
    if(row.key==='doors'){
     await p.setViewportSize({width:320,height:668});
     await p.waitForFunction(()=>document.documentElement.scrollWidth===320);
     await eq(()=>el('head').scrollWidth<=320,true);
     await click('one');await eq(()=>still.getBoundingClientRect().width,3840);
     await shot('wide-'+r.cam+'-phone');
     await click('one');await p.setViewportSize({width:1074,height:804});
    }
    await click('one');await eq(()=>still.getBoundingClientRect().width,3840);
    await key('2');await visible();await eq(()=>still.getBoundingClientRect().width,2048);
    await eq(()=>still.src,second);
    await key('3');await four();await eq(()=>still.getBoundingClientRect().width,3840);
    if(row.key==='doors')await shot('wide-'+r.cam);
    await key('ArrowRight');await visible();await eq(()=>[opt.id,opt.n],[1,37]);
    await key('ArrowLeft');await visible();await eq(()=>[opt.id,opt.n],[1,36]);
    await click('one');
    report.optical.push([row.key,r.cam,digest]);
   }
   await click('one');await eq(()=>still.getBoundingClientRect().width,2048);
   if(index===0||r.cam===2||r.cam===7)await shot(keyName+'-frame-'+r.cam);
   await key('Escape');await arrived(r.a+35);
   checks.raw.push([r.index,pair]);
  }
  await p.evaluate(()=>seek(film.frames-1));await arrived(row.frames-1);
  await eq(()=>el('problem').hidden,true);
  assert.deepEqual(errors,[]);
 }
 if(!quick){
  await p.setViewportSize({width:390,height:844});
  for(const f of vol.keys){
   await p.locator('[data-key="'+f+'"]').click();await ready(f);
   await eq(()=>document.documentElement.scrollWidth,390);await shot(f+'-phone');
  }
 }
 assert.deepEqual(errors,[]);
 const meta=path.join(base,'logs','Halls16','Evening');
 fs.mkdirSync(meta,{recursive:true});
 report.files={};
 for(const n of ['Evening.html','edition/projection.css','edition/projection.js','edition/programme.js'])report.files[n]=sha(path.join(dir,n));
 report.browser=browser.version();
 fs.writeFileSync(path.join(meta,vol.stage+(quick?'Quick':'Web')+'.json'),JSON.stringify(report,null,1)+'\n');
 console.log('OK',vol.keys.length,'films,',report.screens.length,'sizes,',Object.values(report.films).flatMap(f=>f.cuts).length,'cuts');
 }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1});
