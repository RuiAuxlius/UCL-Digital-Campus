'use strict';
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL,fileURLToPath}=require('node:url'),crypto=require('node:crypto');
const base=path.resolve(__dirname,'..');
const study=path.join(base,'fronts','Light.html'),folder=path.join(base,'tests','Pages16','Light');
const url=pathToFileURL(study),proof=process.argv.includes('--proof'),short=process.argv.includes('--quick');
const H=path.join(base,'logs','Halls16'),checks=[];
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
fs.mkdirSync(folder,{recursive:true});
async function run(){
 const context=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-gpu']});
 try{
 for(const [width,height,ratio] of [[1432,945,1],[390,844,2],[1024,768,2],[821,1075,1],[344,746,2]].slice(0,short?2:5)){
  const page=await context.newPage({viewport:{width,height},deviceScaleFactor:ratio,hasTouch:width<800});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
  page.setDefaultTimeout(21500);
  await page.goto(url.href+'#2906');const k=a=>page.locator('#'+a);
  const snapshot=name=>page.screenshot({path:path.join(folder,(proof?'Pilot':'Print')+'-'+width+'-'+name+'.jpg'),fullPage:true,quality:90,scale:'css'});
  const ready=async id=>{await k(id).evaluate(i=>i.decode());await page.waitForFunction(()=>document.querySelector('output').hidden)};
  const doc=await page.evaluate(()=>DAYLIGHT);assert.equal(doc.proof,proof);
  assert.equal(doc.plates.length,8);assert.equal(await k('title').innerText(),'映在门上的树');
  let compare=0,one=0,pans=0;
  for(const [j,item]of doc.plates.entries()){
   await k('index').locator('button').nth(j).click();await ready('current');
   assert.equal(new URL(page.url()).hash,'#'+item.id);
   assert.equal(await k('title').innerText(),item.title);
   assert.equal(await k('site').innerText(),item.site);
   const metrics=await page.evaluate(()=>{
    const a=document.querySelector('#current'),bound=a.getBoundingClientRect(),s=document.querySelector('#board').getBoundingClientRect();
    return [document.body.scrollWidth,document.documentElement.clientWidth,
     a.naturalWidth,a.naturalHeight,Math.abs(bound.x-s.x+(bound.width-s.width)/2),Math.abs(bound.y-s.y+(bound.height-s.height)/2)];
   });
   assert(metrics[0]<=metrics[1]&&metrics[4]<.75&&metrics[5]<.75,String(metrics));
   assert.deepEqual(metrics.slice(2,4),[item.original.w,item.original.h]);
   if(!proof)assert.equal(Math.max(...metrics.slice(2,4)),3840);
   if(j===0||j===3||j===4||j===7)await snapshot('open'+j);
   for(const a of ['download','model','source']){
    const to=await k(a).evaluate(n=>n.href);
    assert(fs.existsSync(fileURLToPath(to)),to);
   }
   if(item.compare){
    compare++;
    await k('compare').click();await ready('before');
    const previous=await k('before').evaluate(n=>n.naturalWidth);assert.equal(previous,item.compare.w);
    await k('cut').fill('61');
    assert.equal(await k('mask').evaluate(n=>n.style.getPropertyValue('--split')),'61%');
    if(j===0||j===5)await snapshot('split'+j);
   }else assert(!(await k('compare').isVisible()));
   await k('one').click();
   for(let m=1;m<=2;m++){
    if(m===2)await k('two').click();
    const result=await k('current').evaluate(n=>n.getBoundingClientRect().width*devicePixelRatio/n.naturalWidth);
    assert(Math.abs(result-m)<.0002,'Pixel ratio '+result);
    if(m===1)one++;
   }
   if(j===7){
    const r=await k('board').boundingBox();
    const x=await k('current').evaluate(n=>n.getBoundingClientRect().x);
    await page.mouse.move(r.x+r.width*.33,r.y+r.height*.5);await page.mouse.down();
    await page.mouse.move(r.x+r.width*.33-72,r.y+r.height*.5,{steps:4});await page.mouse.up();
    const dx=Math.abs(await k('current').evaluate(n=>n.getBoundingClientRect().x)-x);
    assert(dx>50,'Drag distance '+dx);pans++;await snapshot('detail'+j);
   }
   await k('fit').click();
   if(item.compare)await k('compare').click();
   assert(await k('mask').isHidden());
  }
  await k('next').click();await ready('current');assert.equal(new URL(page.url()).hash,'#2902');
  await page.keyboard.press('ArrowLeft');await ready('current');assert.equal(new URL(page.url()).hash,'#2807');
  assert.equal(compare,6);assert.equal(one,8);assert.equal(pans,1);assert.deepEqual(errors,[]);
  checks.push({width,height,ratio,compare,one,pans,errors});
  console.log('Checked',width,ratio,one,compare,pans);
  await page.close();
 }
 }finally{await context.close()}
 if(!proof&&!short)fs.writeFileSync(path.join(H,'LightWeb16.json'),JSON.stringify({article:sha(path.join(H,'Light16.json')),checks},null,1)+'\n');
}
run().catch(e=>{console.error(e);process.exitCode=1});
