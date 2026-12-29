'use strict';
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {pathToFileURL,fileURLToPath}=require('node:url');
const base=path.resolve(__dirname,'..'),dir=path.join(base,'tests/Pages16/Arcade');
fs.mkdirSync(dir,{recursive:true});
const proof=process.argv.includes('--proof'),quick=process.argv.includes('--quick');
const checks=[],sizes=[[1456,938],[390,849],[1024,729],[768,1024],[320,710]];
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-gpu']});
 try{
  for(const [width,height]of sizes.slice(0,quick?2:5)){
   const err=[];
   const p=await browser.newPage({viewport:{width,height}});
   p.setDefaultTimeout(19200);
   p.on('request',r=>{if(!r.url().startsWith('file:'))err.push(r.url())});
   p.on('pageerror',e=>err.push(e.message));
   await p.goto(pathToFileURL(path.join(base,'fronts/Arcade.html')).href);
   const measure=async(f,w)=>{
    await p.waitForFunction(()=>[...document.images].every(x=>x.complete&&x.naturalWidth>0));
    const a=await p.evaluate(()=>{
     const g=document.querySelector('#field').getBoundingClientRect();
     const old=document.querySelector('#ref'),now=document.querySelector('#current'),v=old.getBoundingClientRect();
     const spot=document.querySelector('#split').getBoundingClientRect();
     const edge=document.querySelector('#plot').getBoundingClientRect();
     const clip=getComputedStyle(old).clipPath;
     const mask=Number((/inset\(\S+ ([-.\d]+)%/.exec(clip)||[])[1]);
     return {w:document.body.scrollWidth,root:document.documentElement.clientWidth,clip,
      e:Math.abs(v.right-mask*.01*v.width-spot.left),r:g.width/g.height,q:edge.width/edge.height,
      a:old.naturalWidth,b:now.naturalWidth};
    });
    assert(a.w<=a.root+1&&a.e<1.05&&Math.abs(a.r-(f?178/86:1.5))<.004&&Math.abs(a.q-178/86)<.004,JSON.stringify(a));
    assert.equal(a.b,w);return a;
   };
   const full=proof?768:3840;
   const initial=await measure(false,full);
   assert.equal(initial.a,498);
   const snap=async s=>p.screenshot({path:path.join(dir,(proof?'Proof':'Print')+width+s+'.jpg'),quality:88,fullPage:true});
   await snap('');
   await p.click('#focus');await measure(true,full);await p.fill('#ratio','67.5');await measure(true,full);
   await p.click('#versions');const r=await measure(true,768);assert.equal(r.a,768);
   await p.click('#left');assert(!await p.isVisible('#current'));
   await p.click('#right');assert(!await p.isVisible('#ref'));
   await p.click('#photo');await measure(true,full);
   assert.equal(await p.locator('#plot circle.obs').count(),6);
   const peaks=[];
   for(const id of ['#arch','#flat']){
    await p.click(id);peaks.push(Number(await p.innerText('#rms')));
    await p.selectOption('#mark','-1');
    await p.setChecked('#check',false);
    assert.equal(await p.locator('circle.obs').count(),16);
    for(const k of [0,5,7,9,14,15]){
     await p.selectOption('#mark',String(k));
     assert.equal(await p.locator('circle.obs').count(),1);assert((await p.innerText('#distance')).endsWith(' px'));
    }
    await p.setChecked('#check',true);
   }
   assert.deepEqual(peaks,[1.73,7.4]);
   if(width>1280||width===390)await snap('Focus');
   const links=await p.locator('a[href]').evaluateAll(a=>a.map(k=>k.href));
   for(const link of links)if(link.startsWith('file:'))assert(fs.existsSync(fileURLToPath(link)),link);
   assert.deepEqual(err,[]);
   checks.push({width,height,study:full,peaks,error:initial.e,links:links.length,err});
   console.log('Plate 2804',width,initial.e,peaks);await p.close();
  }
 }finally{await browser.close()}
 if(!proof&&!quick){
  const L=path.join(base,'logs/Halls16');
  fs.writeFileSync(path.join(L,'ArcWeb.json'),JSON.stringify({checks,script:sha(__filename),sheet:sha(path.join(L,'ArcPrint.json'))},null,1)+'\n');
 }
})().catch(e=>{console.error(e);process.exitCode=1});
