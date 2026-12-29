'use strict';
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL,fileURLToPath}=require('node:url'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'tests','Pages16','Horseshoe');
const trial=process.argv.includes('--trial'),quick=process.argv.includes('--quick');
const link=pathToFileURL(path.join(root,'fronts','Horseshoe.html')).href;
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const output=[];
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-gpu']});
 try{
 for(const [width,height]of [[1500,930],[390,844],[1020,780],[768,1024],[320,702]].slice(0,quick?2:5)){
  const p=await b.newPage({viewport:{width,height}});p.setDefaultTimeout(23000);
  const err=[];p.on('pageerror',e=>err.push(e.message));p.on('request',r=>{if(!r.url().startsWith('file:'))err.push(r.url())});
  const shot=label=>p.screenshot({path:path.join(dir,(trial?'Scout':'Print')+width+label+'.jpg'),quality:90,fullPage:label==='Page'});
  const fit=async()=>{
   const sizes=await p.evaluate(()=>[document.body.scrollWidth,document.documentElement.scrollWidth,
    ...Array.from(document.querySelectorAll('aside,main,header nav,#seats,#seat,#rms,.links,.key,button,.pick')).filter(i=>i.offsetWidth).map(i=>i.scrollWidth-i.clientWidth+innerWidth)]);
   assert(Math.max(...sizes)<=width+1,JSON.stringify(sizes));
  };
  const images=async(cam)=>{
   await p.waitForFunction(cam=>{const s=document.querySelector('#study');return [s,document.querySelector('#ref')].every(i=>i.complete&&i.naturalWidth>0)&&(cam===2807||s.src.includes(cam))},cam);
   if(!trial)assert.equal(await p.$eval('#study',q=>q.naturalWidth),3840);
   assert.equal(await p.textContent('#number'),'CAM '+cam);
   const local=await p.$$eval('#negative,#save,#evidence',list=>list.map(e=>e.href));
   for(const i of local)assert(fs.statSync(fileURLToPath(i)).size>20,i);
  };
  await p.goto(link,{waitUntil:'load'});
  await images(2807);
  assert.equal(await p.isDisabled('#old'),trial);
  const after=Number(await p.textContent('#rms'));assert(after>12&&after<13);
  await fit();await shot('Page');
  const ratio=()=>p.inputValue('#ratio');await p.click('#render');assert.equal(await ratio(),'0');
  await p.press('#gate','ArrowRight');assert.equal(await ratio(),'5');
  await p.press('#gate','Space');assert.equal(await ratio(),'100');
  const box=await p.locator('#gate').boundingBox();
  await p.mouse.move(box.x+box.width*.2,box.y+box.height*.65);
  await p.mouse.down();await p.mouse.move(box.x+box.width*.69,box.y+box.height*.52,{steps:6});await p.mouse.up();
  assert(Math.abs(Number(await ratio())-69)<=1);
  await p.click('#overlay');assert.equal(await p.locator('#rays circle').count(),5);
  const checks=[];
  for(const id of ['0','1','2','3','4']){
    await p.selectOption('#dot',id);
    checks.push(parseFloat(await p.textContent('#individual')));
  }
  assert(Math.abs(Math.hypot(...checks)/Math.sqrt(5)-after)<.02,JSON.stringify(checks));
  await fit();
  let before=null;
  if(!trial){
   await p.click('#old');await images(2707);await fit();before=Number(await p.textContent('#rms'));
   assert(before>119&&before<120);
   await p.click('#new');await images(2807);
  }
  await p.click('#picture');assert.equal(await ratio(),'100');await p.click('#overlay');
  const sel=()=>p.getAttribute('[data-selection]','data-selection');
  assert.equal(await sel(),'S-C8');
  assert.equal(await p.locator('[data-seat]').count(),341);
  await p.locator('[data-seat="S-C12"]').click();assert.equal(await sel(),'S-C12');
  await p.click('#c');await fit();assert.equal(await sel(),'C-A8');
  assert.equal(await p.locator('[data-seat]').count(),156);
  await p.locator('#seats').scrollIntoViewIfNeeded();await shot('Circle');
  const seats=await p.evaluate(()=>{
    const d=s=>document.querySelector('#'+s);
    const ids=new Set();
    for(const [level,total]of [['s',341],['c',156]]){
     d(level).click();let k=0;
     for(const opt of [...d('family').options]){
       d('family').value=opt.value;d('family').dispatchEvent(new Event('change'));
       for(const place of Array.from(d('place').options)){
        const id=place.value;d('place').value=id;d('place').dispatchEvent(new Event('change'));
        const s=window.AUDITORIUM.seats.find(r=>r.id===id);
        if(!s||ids.has(id)||d('seat').textContent!==s.letter+' '+String(s.n).padStart(2,'0')||
          document.querySelector('[data-selection]').dataset.selection!==id||
          !document.querySelector('[data-seat="'+id+'"]')||
          d('height').textContent!=='+'+(s.z-2.338).toFixed(2)+' m'||
          d('depth').textContent!==(-s.y).toFixed(2)+' m')throw Error('Seat '+id);
        ids.add(id);k++;
       }
     }
     if(k!==total)throw Error(level+' seats '+k);
    }
    return ids.size;
  });
  assert.equal(seats,497);await p.click('#go');assert.equal(await sel(),'S-C8');await fit();
  await p.goto(link+'#C-A8');await p.waitForSelector('[data-selection="C-A8"]');
  await p.goto(link+'#C8');await p.waitForSelector('[data-selection="S-C8"]');
  await p.locator('#seats').scrollIntoViewIfNeeded();await shot('Stalls');
  const loaded=await p.$eval('#study',i=>i.naturalWidth);
  const row={width,height,seats,after,before,checks,loaded,err};console.log(JSON.stringify(row));output.push(row);
  assert.deepEqual(err,[]);await p.close();
 }
 }finally{await b.close()}
 if(!trial&&!quick){
  const base=path.join(root,'logs','Halls16','C8');
  fs.writeFileSync(path.join(base,'PlateWeb.json'),JSON.stringify({assembly:sha(path.join(base,'Plate.json')),code:sha(__filename),checks:output},null,1)+'\n');
 }
})().catch(e=>{console.error(e);process.exitCode=1});
