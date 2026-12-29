'use strict';
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
const D=path.resolve(__dirname,'..'),mode=process.env.UCL_HALLS16==='1'||process.argv.includes('--venues'),L=path.join(D,'logs',mode?'Halls16':'.');
const aim=process.argv.find(x=>x.startsWith('--sample='));
const movie=aim?path.join(D,'tmp','films',mode?'InTheRound16':'InTheRound',aim.split('=')[1],'preview.html'):path.join(D,'video','Campus','UCL in the Round.html');
const log=JSON.parse(fs.readFileSync(aim?path.join(path.dirname(movie),'sample.json'):path.join(L,'RoundPrint15.json'),'utf8'));
const shot=log.plates.map(p=>p.i), url=pathToFileURL(movie).href,store=path.join(D,'tests','Pages16','Sphere');
fs.mkdirSync(store,{recursive:true});
async function test(browser,width,height,all){
 const errors=[],note=[];
 const p=await browser.newPage({viewport:{width,height},reducedMotion:'reduce',deviceScaleFactor:1});
 p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 await p.route(/^https?:/,route=>{errors.push(route.request().url());return route.abort()});
 await p.goto(url+'#'+shot[0],{waitUntil:'domcontentloaded',timeout:50000});
 const wait=async id=>{
  await p.waitForFunction(id=>document.querySelector('main').dataset.shot===id,id,{timeout:15000});
  await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
  const q=await p.evaluate(()=>{
   const c=document.querySelector('canvas'),g=c.getContext('webgl'),samples=[];
   if(!g)throw Error('WebGL unavailable');
   const [w,h]=[c.width,c.height],a=new Uint8Array(4);
   for(let x=1;x<8;x++)for(let y=1;y<7;y++){
    g.readPixels(Math.floor(x*w/8),Math.floor(y*h/7),1,1,g.RGBA,g.UNSIGNED_BYTE,a);
    samples.push(a[0]+a[1]+a[2]);
   }
   const head=document.querySelector('header').getBoundingClientRect(),foot=document.querySelector('footer').getBoundingClientRect();
   const rects=Array.from(document.querySelectorAll('main button,h1,.line,.mono')).filter(n=>n.clientWidth>0).map(n=>n.getBoundingClientRect());
   return {name:document.querySelector('h1').innerText,w,h,spread:Math.max(...samples)-Math.min(...samples),
    outside:rects.some(r=>r.left< -1||r.right>innerWidth+1||r.top< -1||r.bottom>innerHeight+1),
    overlap:head.bottom>=foot.top,err:g.getError(),fallback:!document.querySelector('#plain').hidden};
  });
  assert(q.w>0&&q.h>0&&q.spread>6&&!q.outside&&!q.overlap&&!q.err&&!q.fallback,JSON.stringify(q));
  note.push({id,...q})
 };
 await wait(shot[0]);
 assert.equal(await p.locator('#locations button').count(),shot.length);
 await p.keyboard.press('ArrowRight');await p.waitForFunction(()=>document.querySelector('.direction span').innerText.includes('8'));
 await p.keyboard.press('0');await p.locator('#next').click();await wait(shot[1]);
 await p.keyboard.press('[');await wait(shot[0]);await p.keyboard.press('h');
 await p.waitForFunction(()=>document.body.classList.contains('minimal'));await p.keyboard.press('h');
 await p.mouse.move(width*.6,height*.46);await p.mouse.down();await p.mouse.move(width*.3,height*.47,{steps:4});await p.mouse.up();
 await p.mouse.wheel(0,-120);
 await p.locator('#home').click();
 await p.screenshot({path:path.join(store,'Main-'+width+'.png')});
 await p.locator('#choose').click();await p.locator('input').fill(shot.at(-1));
 assert.equal(await p.locator('#locations button:visible').count(),1);
 await p.locator('#locations button:visible').click();await wait(shot.at(-1));
 await p.locator('#next').click();await wait(shot[0]);
 for(let i=1;i<shot.length;i++){
  if(!all&&![6051,6093,6121,6124].includes(Number(shot[i])))continue;
  await p.evaluate(id=>location.hash=id,shot[i]);await wait(shot[i]);
  if([6037,6051,6093,6121,6124].includes(Number(shot[i])))await p.screenshot({path:path.join(store,shot[i]+'-'+width+'.png')});
 }
 await p.locator('#choose').click();await p.screenshot({path:path.join(store,'Index-'+width+'.png')});
 await p.keyboard.press('Escape');
 assert.deepEqual(errors,[]);await p.close();return {width,height,note}
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--enable-unsafe-swiftshader']});
 const cases=[];
 try{
  for(const [w,h,all]of [[1280,800,true],[390,844,false],[812,375,false]]){
   const rec=await test(browser,w,h,all);cases.push(rec);console.log(w,h,rec.note.length)
  }
  if(!aim)fs.writeFileSync(path.join(L,'RoundWeb15.json'),JSON.stringify({sha256:log.sha256,cases},null,2)+'\n')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
