'use strict';
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL,fileURLToPath}=require('node:url'),crypto=require('node:crypto');
const base=path.resolve(__dirname,'..'),book=path.join(base,'fronts/Details.html'),address=pathToFileURL(book).href;
const short=process.argv.includes('--quick'),cover=process.argv.includes('--cover');
const mode=process.argv.find(k=>/^--mode=/.test(k))?.slice(7)||'print';
assert(['print','pilot','draft'].includes(mode));
const trials=[[1432,945,1],[390,844,2],[1024,768,2],[821,1075,1],[344,746,2],[1280,710,1]];
const dir=path.join(base,'tests/Pages17/Details'),checks=[];
fs.mkdirSync(dir,{recursive:true});
const sha=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const roll='Details-'+mode;
const folder=path.join(base,'logs/Halls16');
async function main(){
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-gpu','--disable-background-networking']});
 try{
  for(const [width,height,ratio]of trials.slice(0,short?2:6)){
   const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:ratio,hasTouch:width<850});
   const q=id=>page.locator('#'+id),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
   page.on('response',r=>{if(!r.ok())errors.push(r.status()+' '+r.url())});
   const shot=tag=>page.screenshot({path:path.join(dir,mode+'-'+width+'-'+tag+'.jpg'),fullPage:true,quality:92,scale:'css'});
   page.setDefaultTimeout(25000);
   const loaded=async(id,compare=false)=>{
    await page.waitForFunction(([i,c])=>{const k=id=>document.getElementById(id);
     return k('board').dataset.id===String(i)&&k('board').getAttribute('aria-busy')==='false'&&k('loading').hidden&&k('before').hidden!==c;
    },[id,compare]);
    await page.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok()))));
    assert.equal(new URL(page.url()).hash,'#'+id+(compare?'-compare':''))
   };
   const measure=async p=>{
    const m=await page.evaluate(()=>{
      const k=id=>document.getElementById(id),r=id=>k(id).getBoundingClientRect(),a=r('now'),b=r('board'),d=r('before');
      return {image:[k('now').naturalWidth,k('now').naturalHeight],width:a.width,height:a.height,
       scale:k('board').dataset.scale,dw:a.width-b.width,dh:a.height-b.height,
       cx:Math.abs((a.x+a.width/2)-(b.x+b.width/2)),cy:Math.abs((a.y+a.height/2)-(b.y+b.height/2)),
       overflow:document.documentElement.scrollWidth-innerWidth,
       strip:k('frames').querySelectorAll('[aria-pressed=true]').length,
       long:[...document.querySelectorAll('header button,.bottom>*,.tools button,#title,#work,nav#sites span')].filter(i=>i.scrollWidth>i.clientWidth+2).map(i=>i.textContent),
       matched:k('before').hidden||Math.abs(d.x-a.x)+Math.abs(a.width-d.width)<.1,
       valid:[...document.querySelectorAll('#frames img')].every(e=>e.naturalWidth>0)
      };
    });
    assert.equal(m.overflow,0,[width,p.id,'overflow',JSON.stringify(m)].join('/'));
    assert.equal(m.strip,1);assert(m.valid);assert(m.matched);
    assert.deepEqual(m.long,[],[width,p.id,'type',JSON.stringify(m.long)].join('/'));
    assert.deepEqual(m.image,[p.w,p.h]);assert(m.dw<1&&m.dh<1&&m.cx<.9&&m.cy<.9);
    assert(Math.min(Math.abs(m.dw),Math.abs(m.dh))<1.1);
   };
   await page.goto(address+'#3001');
   const app=await page.evaluate(()=>HALLS);assert.equal(app.mode,mode);
   const test={width,height,ratio,pictures:[],pairs:[],notes:[],zoom:0,pan:0};
   await loaded(3001);await shot('Open');
   for(const [index,c]of app.sets.entries()){
    await q('sites').locator('button').nth(index).click();await loaded(c.plate);
    await shot(c.code);
    if(cover)continue;
    const blend=fileURLToPath(new URL(await q('blend').getAttribute('href'),address));
    assert.equal(path.basename(blend),c.en+'.blend');assert.equal(fs.statSync(blend).size,c.bytes);
    await q('notes').click();assert(await q('journal').isVisible());
    assert.equal(await q('scenes').locator(':scope > *').count(),c.count);
    assert.equal(await q('scenes').locator('button').count(),c.plates.length);
    if(index===2)await shot('Journal');
    await page.keyboard.press('Escape');test.notes.push(c.count);
    for(const [j,p]of c.plates.entries()){
     if(short&&!p.prior&&j>2)continue;
     await q('frames').locator('button').nth(j).click();await loaded(p.id);
     assert.equal(await q('title').textContent(),p.title);
     await measure(p);test.pictures.push(p.id);
     if(!p.prior)continue;
     await q('compare').click();await loaded(p.id,true);
     await measure(p);
     const divider=await q('compareMark').boundingBox();const start={x:divider.x+divider.width*.5,y:divider.y+divider.height*.44};
     await page.mouse.move(start.x,start.y);await page.mouse.down();
     await page.mouse.move(divider.x+divider.width*.71,start.y,{steps:4});await page.mouse.up();
     assert(Math.abs(Number(await q('cut').inputValue())-71)<=1);
     if(p.prior.alternate){assert.equal(await q('new').textContent(),'常规 · 545 席');assert.equal(await q('old').textContent(),'乐池 · 497 席')}await shot(c.code+'-pair'+(p.prior.alternate?p.id:''));test.pairs.push(p.id);
     await q('cut').focus();await page.keyboard.press('ArrowLeft');assert.equal(Number(await q('cut').inputValue()),70);
     await q('one').click();
     assert.equal(Number(await q('board').getAttribute('data-scale')),1);
     await q('two').click();
     assert.equal(Number(await q('board').getAttribute('data-scale')),2);test.zoom++;
     await q('compare').click();await loaded(p.id);
     if(await q('map').isVisible()){
      const edge=await q('board').boundingBox(),xx=edge.x+edge.width*.5,yy=edge.y+edge.height*.5;
      const before=await q('now').boundingBox();
      await page.mouse.move(xx,yy);await page.mouse.down();await page.mouse.move(xx-40,yy-31,{steps:8});await page.mouse.up();
      const after=await q('now').boundingBox();
      assert(Math.abs(after.x-before.x)+Math.abs(after.y-before.y)>.25);test.pan++;
     }
     await q('fit').click();await measure(p);
     await q('stage').click();await page.waitForFunction(()=>document.body.classList.contains('focus'));
     assert(await q('restore').isVisible());
     assert(Math.abs((await q('board').boundingBox()).width-width)<1);
     if(index===1)await shot('Expanded');
     await page.keyboard.press('Escape');assert(!(await q('restore').isVisible()));
    }
    const alternate=c.plates.find(e=>!e.prior);
    await page.evaluate(id=>location.hash='#'+id,alternate.id);await loaded(alternate.id);
    await q('compareJump').click();await loaded(c.compare,true);
    await q('compare').click();await loaded(c.compare);
   }
   if(!cover)assert.deepEqual(test.pairs,[3001,3109,3203,3303,3302]);
   assert.deepEqual(errors,[]);
   console.log(width,JSON.stringify(test));checks.push(test);
   await page.close();
  }
 }finally{await browser.close()}
 if(!cover&&!short){
  const audit={mode,sheet:sha(book),source:sha(__filename),book:sha(path.join(folder,roll+'.json')),checks};
  fs.writeFileSync(path.join(folder,roll+'-Web.json'),JSON.stringify(audit,null,1)+'\n');
 }
}
main().catch(e=>{console.error(e);process.exitCode=1});
