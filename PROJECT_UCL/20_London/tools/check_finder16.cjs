'use strict';
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL,fileURLToPath}=require('node:url'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'tests','Pages16','Viewfinder');
const survey=process.argv.includes('--survey'),test=process.argv.includes('--proof');
const quick=process.argv.includes('--quick'),cap=(test?'Proof':survey?'Rays':'Print');
const link=pathToFileURL(path.join(root,'fronts','Viewfinder.html')).href;
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
fs.mkdirSync(dir,{recursive:true});
const measure=async p=>{
 await p.waitForFunction(()=>Array.from(document.querySelectorAll('.plane img')).every(i=>!i.offsetWidth||(i.complete&&i.naturalWidth>0)));
 return p.evaluate(()=>{
  const g=document.querySelector('#glass'),v=g.getBoundingClientRect();
  const i=[...document.querySelectorAll('#paper img')];
  return [document.documentElement.clientWidth,document.body.scrollWidth,
     Math.abs(v.width-i.reduce((a,b)=>a+b.getBoundingClientRect().width,0)),
     document.querySelector('#render').naturalWidth,document.querySelector('#paper img').naturalWidth]
 })
};
(async()=>{
 let output=[];
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-gpu']});
 try{
 const sizes=[[1440,940],[390,844],[865,721],[768,1024],[344,730]];
 for(const [width,height]of sizes.slice(0,quick?2:sizes.length)){
  const p=await b.newPage({viewport:{width,height}});p.setDefaultTimeout(17000);
  const err=[];p.on('pageerror',e=>err.push(e.message));p.on('request',r=>{if(!r.url().startsWith('file:'))err.push(r.url())});
  await p.goto(link+'#2702');
  assert.equal(await p.locator('#name').innerText(),'大阶梯');
  const f=await p.evaluate(()=>FINDER);assert.equal(f.survey,survey);assert.equal(f.test,test);
  let all=0,extra=0;
  for(let i=0;i<f.views.length;i++){
   const d=f.views[i];
   await p.locator('#row button').nth(i).click();
   let [a,c,diff,w,source]=await measure(p);
   assert(a>=c&&diff<1.4,[a,c,diff].join());
   assert.equal(d.photos[0].wh[0],source);assert.equal(new URL(p.url()).hash,'#'+d.id);
   assert.equal(await p.locator('#name').innerText(),d.name);
   assert.equal(await p.locator('#paper img').count(),d.photos.length);
   assert.equal(new URL(await p.locator('#movieLink').evaluate(a=>a.href)).hash,'#take'+[6091,6093,6051,6051,6051,6117,6124][i]+'-25-4k');
   if(!survey){
    assert.equal(Math.max(w,await p.locator('#render').evaluate(n=>n.naturalHeight)),d.video.long);
    for(const m of ['model','photo','veil','split']){
     await p.locator('[data-mode='+m+']').click();
     assert.equal(await p.locator('[data-mode='+m+']').getAttribute('aria-pressed'),'true');
     assert.equal(await p.locator('#slider').isVisible(),m==='veil');
    }
    await p.locator('#bar').fill('60');
    assert.equal(await p.locator('#glass').evaluate(g=>g.style.getPropertyValue('--cut')),'60%');
   }
   if(await p.locator('#targets').getAttribute('aria-pressed')==='false')await p.locator('#targets').click();
   assert.equal(await p.locator('#pins .spot').count(),d.markers.length);
   assert.equal(await p.locator('#focus option').count(),d.markers.length+1);
   all+=d.markers.length;
   if(([2702,2706,2707].includes(d.id)&&width>=1000)||(width===390&&d.id===2706)){
    await p.evaluate(()=>scrollTo(0,0));
    await p.screenshot({path:path.join(dir,cap+'-'+d.id+'-'+width+'.jpg'),quality:88,fullPage:true});
   }
   await p.locator('#focus').selectOption('2');
   assert.equal(await p.locator('#pins .spot').count(),1);
   assert((await p.locator('#details').innerText()).includes('px'));
   if((survey&&d.previous_fit)||d.control){
    await p.locator('#repeat').click();
    const old=await measure(p);
    if(!survey)assert.equal(old[4],d.control.long>d.size[1]&&d.size[0]>=d.size[1]?d.control.long:Math.round(d.control.long*d.size[0]/Math.max(...d.size)));
    assert.equal(await p.locator('#repeat').getAttribute('aria-pressed'),'true');
    await p.locator('#site').click();await measure(p);
    extra++;
   }
   await p.locator('#focus').selectOption('0');
   if(!survey)await p.locator('#targets').click();
  }
  await p.locator('#next').click();assert.equal(await p.locator('#name').innerText(),f.views[0].name);
  await p.keyboard.press('ArrowLeft');assert.equal(await p.locator('#name').innerText(),f.views.at(-1).name);
  assert.equal(extra,survey?2:3);assert.deepEqual(err,[]);
  assert.equal(f.count,all);
  for(const h of await p.locator('a[href]').evaluateAll(nodes=>nodes.map(a=>a.href))){
   if(h.startsWith('file:'))assert(fs.existsSync(fileURLToPath(h)),h)
  }
  output.push({width,height,all,images:f.views.length,extra,model:f.model});
  console.log(width,all,f.views.length,extra);await p.close();
 }
 }finally{await b.close()}
 if(!quick&&!test&&!survey){
  const base=path.join(root,'logs','Halls16');
  fs.writeFileSync(path.join(base,'FinderWeb16.json'),JSON.stringify({book:sha(path.join(base,'FinderBook16.json')),checks:output},null,1)+'\n');
 }
})().catch(e=>{console.error(e);process.exitCode=1});
