'use strict';
// Offline reader smoke test. Chrome is local, isolated and muted. No social
// account or clipboard on the laptop is used, and no external page is opened.
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL,fileURLToPath}=require('node:url');
const encore=process.env.UCL_HALLS16==='1'||process.argv.includes('--venues'),filmFolder=encore?'Lectures16':'Lectures';
const D=path.resolve(__dirname,'..'),src=path.join(D,'video','Campus'),tests=path.join(D,'tests',encore?'Pages16':'Pages15');
const demo=process.argv.includes('--draft'),timeTest=process.argv.includes('--timechart'),quick=process.argv.includes('--quick');
const scratch=path.join(D,'tmp','films',filmFolder),note=[];
function link(a,b){
 if(fs.existsSync(b)&&fs.realpathSync(b)===fs.realpathSync(a))return;
 if(fs.lstatSync(b,{throwIfNoEntry:false})?.isSymbolicLink())fs.unlinkSync(b);
 fs.symlinkSync(a,b);
}
fs.mkdirSync(tests,{recursive:true});
function setup(){
 if(!demo&&!timeTest)return src;
 const dir=path.join(tests,'lecture-sample',timeTest?'clock':'proxy','Campus');
 fs.mkdirSync(dir,{recursive:true});
 for(const f of ['index.html','cinema.js','cinema.css','places.js','posts.js','stills.js'])fs.copyFileSync(path.join(src,f),path.join(dir,f));
 if(fs.existsSync(path.join(src,'vistapoints.js')))fs.copyFileSync(path.join(src,'vistapoints.js'),path.join(dir,'vistapoints.js'));
 else fs.writeFileSync(path.join(dir,'vistapoints.js'),'window.UCL_VISTAS=[];');
 const shots=path.join(dir,'..','..','proofs','film');fs.mkdirSync(shots,{recursive:true});
 link(path.join(D,'proofs','film',filmFolder),path.join(shots,filmFolder));
 const small='UCL Between Lectures Tall.mp4',poster='Between Lectures Tall.jpg';
 if(fs.existsSync(path.join(src,small))&&fs.existsSync(path.join(src,poster))){
  for(const f of [small,poster])link(path.join(src,f),path.join(dir,f));
 }else{
  const page=path.join(dir,'index.html');
  fs.writeFileSync(page,fs.readFileSync(page,'utf-8').replace('poster="'+poster+'" src="'+small+'"',''));
 }
 for(const f of ['frames','Between Lectures Feed.jpg','Between Lectures.jpg','Twelve Chapters.jpg'])link(path.join(scratch,'artproof','Campus',f),path.join(dir,f));
 const movie=path.join(scratch,...(timeTest?['timing-test','proof.mp4']:['print','960','preview.mp4']));
 link(movie,path.join(dir,'UCL Between Lectures.mp4'));link(movie,path.join(dir,'..','Between Lectures 4K.mp4'));
 link(path.join(D,'score','Concertino.m4a'),path.join(dir,'Concertino.m4a'));
 return dir
}
(async()=>{
 const loc=pathToFileURL(path.join(setup(),'index.html')).href;
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio']});
 const errors=[];
 try{
 const screens=quick?[[1410,945],[390,840]]:[[1440,960],[393,852],[768,990],[1024,780],[320,660],[1690,1010]];
 for(const [width,height]of screens){
  const p=await browser.newPage({viewport:{width,height},reducedMotion:'reduce'});p.setDefaultTimeout(13500);
  p.on('pageerror',e=>errors.push(String(e)));
  await p.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>window.saved=t}}));
  const txt=s=>p.locator(s).innerText(),click=s=>p.locator(s).first().click();
  const take=async(name)=>p.screenshot({type:'jpeg',quality:91,path:path.join(tests,'lecture-'+name+'-'+width+'.jpg'),animations:'disabled'});
  const checkWidth=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),width);
  const seek=async t=>{
   try{await p.waitForFunction(q=>{const f=document.querySelector('#film');return !f.paused&&!f.seeking&&f.readyState>1&&f.currentTime>=q-.08&&f.currentTime<q+5},t,{timeout:10000,polling:150})}catch(error){console.error('Seeking',t,errors,await p.evaluate(()=>{const f=document.querySelector('#film');return [f.src,f.paused,f.seeking,f.currentTime,f.readyState,f.error?.message,document.querySelector('#chap').innerText,document.querySelector('#directory').open,document.querySelector('.place span')?.innerText]}));throw error}
   await p.evaluate(()=>document.querySelector('#film').pause());
  };
  await p.goto(loc);
  await p.waitForFunction(()=>document.getElementById('film').readyState>=1&&document.images[0].complete);
  await p.evaluate(()=>document.fonts.ready);
  await checkWidth();await take('top');
  assert.equal(await p.locator('.tile').count(),12);
  const info=await p.evaluate(()=>{const f=document.querySelector('#film');return [f.videoWidth,f.videoHeight,f.duration]});
  assert(Math.abs(info[2]-288)<.15,JSON.stringify(info));
  assert.equal(info[0],timeTest?192:demo?960:1920);
  await click('#originBtn');await p.waitForFunction(()=>document.querySelector('#origin').open);
  assert.match(await txt('#waypoint'),/主校区 · 路线 1980/);
  await click('#takeNumber');assert.equal(await p.evaluate(()=>window.saved),'1980');
  await p.keyboard.press('Escape');
  await click('#gallery');
  await p.waitForFunction(()=>{const v=document.getElementById('plate');return v.complete&&v.naturalWidth===3840});
  assert.equal(await txt('#printTitle'),'布卢姆斯伯里上空');
  await take('print');
  await p.keyboard.press('ArrowLeft');assert.equal(await txt('#printTitle'),'回到主庭院');
  await click('#newer');await click('#newer');assert.equal(await txt('#printTitle'),'十字楼');
  await click('#jumpPlate');await seek(12);
  assert.equal((await p.locator('#originBtn').getAttribute('data-shot')),'6014');
  const hasTall=await p.evaluate(()=>!!document.getElementById('mini').getAttribute('src'));
  if(hasTall){
   await click('#openMini');
   await p.waitForFunction(()=>{const v=document.querySelector('#mini');return v.readyState>1&&!v.paused&&v.videoWidth===1080&&v.videoHeight===1920&&Math.abs(v.duration-96)<.1});
   assert(await p.evaluate(()=>document.getElementById('film').paused&&document.getElementById('music').paused));
   await take('portrait');await p.keyboard.press('Escape');
   await p.waitForFunction(()=>document.getElementById('mini').paused);
  }else assert(demo||timeTest);
  await click('#findBtn');
  assert.equal(await p.locator('.place').count(),55);
  const query=p.locator('#query');await query.fill('B40');assert.equal(await p.locator('.place').count(),1);
  await query.fill('IOE');assert(await p.locator('.place').count()>=2);
  await take('search');
  await query.fill('phynieas');assert.equal(await p.locator('.place').count(),1);
  await query.fill('主图书馆');assert.equal(await p.locator('.place').count(),1);
  await query.fill('east');await query.press('Enter');await seek(216);
  assert.equal(await txt('#title'),'东校区');
  await checkWidth();await take('play');
  await click('#next');await seek(240);assert.equal(await txt('#chap'),'11');
  await click('#prev');await seek(216);
  await click('.cue:last-child');
  await seek(await p.evaluate(()=>window.LECTURE_PLACES[9].places.at(-1).at));
  await click('.tile:nth-child(12)');await seek(264);assert.equal(await txt('#title'),'乐池与舞台');
  if(encore){
   await click('#originBtn');await p.waitForFunction(()=>document.querySelector('#origin').open);
   const here=await p.locator('#openCut').evaluate(a=>a.hidden?'':a.href);
   assert.match(here,/sections\/Halls\.html\?frame=\d+#6121$/);
   assert.match(await p.locator('#openFinder').evaluate(a=>a.hidden?'':a.href),/fronts\/Viewfinder\.html#2707$/);
   await p.keyboard.press('Escape');
  }
  await click('#meter button:nth-child(3)');await seek(48);
  assert.equal(await p.locator('#meter button[aria-current]').count(),1);
  await checkWidth();
  if(width===screens[0][0]||width===393||width===390){
   await click('#solo');
   await p.waitForFunction(()=>{const m=document.getElementById('music'),v=document.getElementById('film');return !m.paused&&m.readyState>1&&v.muted&&Math.abs(m.currentTime-v.currentTime)<.25});
   await click('#solo');await p.evaluate(()=>document.querySelector('#film').pause());
   await click('[data-src*="4K"]');
   await p.waitForFunction(w=>{const v=document.getElementById('film');return v.videoWidth===w&&v.readyState>=2&&!v.seeking&&v.currentTime>=48&&v.currentTime<58},timeTest?192:demo?960:3840);
   await click('[data-src*="UCL"]');
   await p.waitForFunction(()=>document.getElementById('film').currentSrc.includes('UCL%20Between')&&document.getElementById('film').readyState>=1);
  }
  assert.equal(await p.locator('#outlets button').count(),7);
  for(let j=1;j<=7;j++){
   await click('#outlets button:nth-child('+j+')');await click('#copy');
   assert(await p.evaluate(i=>window.saved===window.LECTURE_POSTS[i-1].slice(1).join('\n\n'),j));
   await checkWidth();
  }
  await click('#outlets button');await p.locator('#desk').scrollIntoViewIfNeeded();
  await take('press');
  await p.evaluate(()=>document.querySelector('#chapters').scrollIntoView());
  await p.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0));
  await take('grid');
  const urls=await p.evaluate(()=>[...document.querySelectorAll('a[href],img[src],video[src],audio[src]')].map(e=>e.href||e.src));
  if(!timeTest&&!demo)for(const url of urls.filter(v=>v.startsWith('file:'))){
   const file=fileURLToPath(url);
   if(!fs.existsSync(file)&&process.argv.includes('--early'))errors.push('Awaiting '+file);
   else assert(fs.existsSync(file),file);
  }
  const takes=[];
  if(encore&&!timeTest&&!demo){
   for(const [take,view]of (width===screens[0][0]?[[6093,2702],[6051,2705],[6117,2706],[6124,2707]]:[[6093,2702]])){
    await p.goto(loc+'#take'+take+'-25-4k',{waitUntil:'domcontentloaded'});
    const start=await p.evaluate(n=>window.LECTURE_IMAGES.moves.find(m=>m.shot===n).start,take);
    await p.waitForFunction(at=>{
     const v=document.getElementById('film');
     return v.paused&&!v.seeking&&v.readyState>=2&&v.videoWidth===3840&&Math.abs(v.currentTime-at)<1/24;
    },(start-1+24)/24,{timeout:33000});
    await click('#originBtn');
    const frame=await p.locator('#openCut').evaluate(a=>a.href),linkTo=await p.locator('#openFinder').evaluate(a=>a.href);
    assert(frame.endsWith('Halls.html?frame=25#'+take),frame);
    assert(linkTo.endsWith('Viewfinder.html#'+view),linkTo);
    takes.push({take,view,frame:25});
    await p.keyboard.press('Escape');
   }
  }
  note.push({width,height,movie:info,actions:hasTall?19:17,checks:7,links:urls.length,takes});
  console.log('Checked',width,'×',height,info);
  await p.close()
 }
 if(process.argv.includes('--early'))console.log('Unfinished links, if any',Array.from(new Set(errors)));
 assert.deepEqual(errors.filter(e=>!e.startsWith('Awaiting ')),[]);
 if(!demo&&!timeTest&&!quick&&!process.argv.includes('--early'))fs.writeFileSync(path.join(D,'logs',encore?'Halls16':'.','LecturePage15.json'),JSON.stringify({views:note,errors},null,2)+'\n')
 } finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
