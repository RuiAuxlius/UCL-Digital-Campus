'use strict';
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict'),{pathToFileURL,fileURLToPath}=require('node:url');
const crypto=require('node:crypto');
const D=path.resolve(__dirname,'..'),T=path.join(D,'video/Campus'),L=path.join(D,'logs/Halls16');
const F=path.join(D,'tests/Pages16/Focus'),draft=process.argv.includes('--draft'),mini=process.argv.includes('--quick');
const top='In Focus.html',file=path.join(T,top),err=[],out=[];
const sha=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const wait=p=>p.waitForFunction(()=>{
 const box=document.querySelector('#table');
 return box.getAttribute('aria-busy')==='false'&&document.querySelector('#error').hidden&&['#left','#right','#small'].every(s=>{
 const im=document.querySelector(s);return im.complete&&im.naturalWidth&&im.src.includes(location.hash.slice(1)+'-')})
});
const snapshot=async p=>{
 await wait(p);
 const sizes=await p.evaluate(()=>({
  scroll:document.documentElement.scrollWidth,window:document.documentElement.clientWidth,
  title:document.querySelector('#en').textContent,
  preset:[...'left right small'.split(' ')].map(k=>document.getElementById(k).naturalWidth),
  ratio:window.devicePixelRatio,actual:document.querySelector('.frame').getBoundingClientRect().width,
  current:document.querySelectorAll('[aria-current=true]').length,
  at:+document.querySelector('#slider').value,
  picture:document.querySelector('#table').clientWidth,
  id:location.hash.slice(1),width:document.querySelector('section').clientWidth
 }));
 assert(sizes.window+1>=sizes.scroll,JSON.stringify(sizes));
 assert.equal(sizes.current,1);
 assert(sizes.picture>260&&sizes.picture===sizes.width);
 return sizes
};
(async()=>{
 fs.mkdirSync(F,{recursive:true});
 let home=T;
 if(draft){
   home=path.join(F,'draft');fs.mkdirSync(home,{recursive:true});
   for(const fn of [top,'focus.css','focus.js'])fs.copyFileSync(path.join(T,fn),path.join(home,fn));
   if(!fs.existsSync(path.join(home,'focus')))fs.symlinkSync(path.join(D,'tmp/films/Lectures16/focus/tests'),path.join(home,'focus'));
 }
 const check=JSON.parse(fs.readFileSync(draft?path.join(D,'tmp/films/Lectures16/focus/tests.json'):path.join(L,'InFocus16.json')));
 const rows=check.rows;assert(rows.length>0);
 const ref=pathToFileURL(path.join(home,top)).href;
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-gpu']});
 try{
 for(const [width,height,dpr] of (mini?[[1340,936,1],[375,819,2]]:[[1476,940,1],[1180,820,2],[802,1030,1],[812,375,2],[390,844,3],[320,684,2]])){
  const i=Math.min(9,rows.length-1);
  const p=await b.newPage({viewport:{width,height},deviceScaleFactor:dpr});
  p.on('pageerror',e=>err.push(e.message));p.on('requestfailed',r=>err.push(r.url()));
  await p.goto(ref+'#'+rows[i].number);
  const state=await snapshot(p);assert.deepEqual(state.preset,[288,1152,960]);
  assert.equal(state.title,rows[i].place);
  await p.screenshot({path:path.join(F,'v'+width+'.jpg'),quality:89,scale:'css',fullPage:true});
  const r=await p.locator('#slider').boundingBox();
  await p.mouse.move(r.x+r.width*.22,r.y+r.height*.48);
  await p.mouse.down();await p.mouse.move(r.x+r.width*.75,r.y+r.height*.51,{steps:3});await p.mouse.up();
  assert(Math.abs((await snapshot(p)).at-75)<3);
  await p.locator('[data-h="1080"]').click();await p.locator('#size').click();
  const zoom=await snapshot(p);
  assert(zoom.preset[0]===576&&Math.abs(zoom.ratio*zoom.actual-1152)<1,JSON.stringify(zoom));
  await p.keyboard.press('j');assert.equal(+(await snapshot(p)).id,rows[(i+rows.length-1)%rows.length].number);
  await p.locator('#next').click();assert.equal(+(await snapshot(p)).id,rows[i].number);
  await p.locator('#items button').first().click();assert.equal(+(await snapshot(p)).id,rows[0].number);
  await p.locator('#prev').click();assert.equal(+(await snapshot(p)).id,rows.at(-1).number);
  if(!draft){
   const files=await p.evaluate(()=>Array.from(document.querySelectorAll('a'),v=>v.href));
   for(const url of files)assert(fs.statSync(fileURLToPath(url)).size>0,url)
  }
  let checks=0;
  if(width>=1300){
   for(const z of rows){
    await p.goto(ref+'#'+z.number);
    const val=await snapshot(p);assert.equal(val.title,z.place);checks++
   }
  }
  out.push({width,height,state,zoom,checks});await p.close()
 }
 if(err.length)throw Error(err.join('\n'));
 if(!(draft||mini))fs.writeFileSync(path.join(L,'InFocusWeb16.json'),JSON.stringify({tests:out,frames:sha(path.join(T,'focus/frames.js')),report:sha(path.join(L,'InFocus16.json'))},null,1)+'\n');
 console.log('Compared',rows.length,'frames on',out.length,'displays')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
