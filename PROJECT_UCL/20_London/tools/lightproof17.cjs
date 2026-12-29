'use strict';
// Read the same non-reprojected raster from each static lens. These are
// independent web tests. No frame goes into the film or any lightmap.
const assert=require('node:assert/strict'),crypto=require('node:crypto'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const D=path.resolve(__dirname,'..'),R=path.join(D,'sections/rooms'),temp=path.join(D,'tmp/Rooms17');
const list=['Mezzanine','Windows','Circle','Panel'],argv=process.argv.slice(2);
const test=argv.includes('--trial'),checking=argv.includes('--check');
const recorded=path.join(D,'tests','Rooms17',test?'Rehearsal':'HouseKey');
const book=path.join(R,'index17.js'),travel=path.join(R,'travel.js');
const render=test?path.join(temp,'beam.js'):path.join(R,'echo.js');
const selected=argv.filter(v=>!v.startsWith('--')),sites=selected.length?selected:list;
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
function write(p,obj){fs.writeFileSync(p+'.tmp',JSON.stringify(obj,null,1)+'\n');fs.renameSync(p+'.tmp',p)}
function source(key){
 const base=path.join(R,'banks');
 return {name:key,script:hash(__filename),renderer:hash(render),cam:hash(travel),index:hash(book),
  geometry:hash(path.join(test&&key==='Mezzanine'?path.join(temp,'StreetExtension','banks'):base,key+'.js')),
  indirect:hash(path.join(base,key+'Field.js')),
  direct:hash(path.join(test?temp:base,key+'Direct.js')),
  reflections:hash(path.join(test?temp:base,key+'Silver.js'))};
}
function file(i){return path.join(recorded,String(i)+'.png');}
async function inspect(key){
 const info=source(key), id=list.indexOf(key);
 const p=path.join(recorded,key+'.json');
 const order=JSON.parse(fs.readFileSync(path.join(D,'logs/Halls16',key+'.json'))).cameras;
 if(checking){
  const receipt=JSON.parse(fs.readFileSync(p));
  assert.deepEqual(info,receipt.asset);
  assert.deepEqual(Object.keys(receipt.image).sort(),Object.keys(order).sort());
  for(const [n,obj] of Object.entries(receipt.image)){
   const img=fs.readFileSync(file(n));assert.equal(img.readUInt32BE(16),obj.w);assert.equal(img.readUInt32BE(20),obj.h);
   assert.equal(hash(file(n)),obj.png);assert.equal(obj.mode,id);
   assert(obj.stop>=-2&&obj.stop<2.5&&obj.triangles>12000);
  }
  return console.log(key,'checked views',Object.keys(receipt.image).length);
 }
 const browser=await require('playwright').chromium.launch({channel:'chrome',headless:true,args:
   ['--mute-audio','--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 const errors=[];
 try{
  const page=await browser.newPage({viewport:{width:768,height:680}});
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('console',e=>{if(e.type()==='error')errors.push(e.text())});
  await page.goto(pathToFileURL(path.join(R,'echo.js')).href);
  await page.evaluate(()=>document.body.replaceChildren());
  for(const f of [book,render,travel])await page.addScriptTag({url:pathToFileURL(f).href});
  const state=await page.evaluate(async area=>{
   window.testCanvas=document.createElement('canvas');document.body.append(testCanvas);
   window.view=new WindowLight(testCanvas);
   window.data=await view.open(area,()=>{});
   return {ids:Object.keys(data.views),mode:view.mode,source:data.field.sha256,probes:view.shine.length};
  },key);
  assert.deepEqual(state.ids.sort(),Object.keys(order).sort());
  assert.equal(state.mode,id);assert.equal(state.probes,3);
  const rec={asset:info,browser:browser.version(),scene:state.source,image:{}};
  for(const frame of state.ids){
   let {coded,error,...r}=await page.evaluate(n=>{
    const cam=data.views[n],w=Math.round(622*cam.size[0]/Math.max(...cam.size)),h=Math.round(w*cam.size[1]/cam.size[0]);
    const lens=photograph(cam,w,h);
    view.render(lens,w,h,false,0);
    const coded=testCanvas.toDataURL('image/png').split(',')[1];
    return {coded,w,h,mode:view.mode,stop:lens.stop,error:view.g.getError(),triangles:view.metrics.drawn,calls:view.metrics.calls};
   },frame);
   assert.equal(error,0);assert.equal(r.mode,id);assert.equal(r.stop,order[frame].exposure??order[frame].camera.ev);
   assert.deepEqual(errors,[]);assert(r.triangles>12000);
   const name=file(frame);
   fs.writeFileSync(name,Buffer.from(coded,'base64'));rec.image[frame]={...r,png:hash(name)};
   console.log(frame,r.w,r.h,r.triangles,'triangles');
  }
  assert.deepEqual(source(key),info);
  write(p,rec);
 }finally{await browser.close();}
}
async function run(){
 fs.mkdirSync(recorded,{recursive:true});
 for(const key of sites){assert(list.includes(key));await inspect(key);}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
