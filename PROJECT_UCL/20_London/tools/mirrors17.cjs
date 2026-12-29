'use strict';
// Three bounced-light probes per site in Blender Z-up coordinates.
// At capture time reflections are disabled, the film response is bypassed
// and radiance is packed with a power of 1/2. The film uses Cycles instead.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const D=path.resolve(__dirname,'..'),book=path.join(D,'sections/rooms'),scratch=path.join(D,'tmp/Rooms17');
const out=path.join(D,'tests/Rooms17',process.argv.includes('--draft')?'MirrorDraft':'Mirrors'),render=path.join(book,'echo.js');
const layout={
 Mezzanine:[
  [3001,[24,69.1,-.25],[47,86.6,6.4]],
  [3002,[25,60,1.2],[47,81.9,15.8]],
  [3005,[25,54,2.9],[48,71.8,11.1]]
 ],
 Windows:[
  [3101,[-11.5,36,1.2],[11.9,55.5,6.56]],
  [3105,[-11.5,36,1.2],[11.9,55.5,6.56]],
  [3109,[-41,20,-.1],[-11.45,58,22]]
 ],
 Circle:[
  [3202,[-12.2,56.9,2.7],[8.35,73.2,13.7]],
  [3208,[-8.42,69.7,1.1],[4.44,76.13,6.12]],
  [3206,[-11.8,57.1,2.83],[8.31,86,13.64]]
 ],
 Panel:[
  [3302,[-12.2,56.9,2.7],[8.35,73.2,13.7]],
  [3306,[-11.8,64.5,2.28],[8.25,76.45,9.05]],
  [3305,[-11.8,57.1,2.83],[8.31,86,13.64]]
 ]
};
const axes=[
 [[1,0,0],[0,0,-1],[0,-1,0]],[[-1,0,0],[0,0,1],[0,-1,0]],
 [[0,1,0],[1,0,0],[0,0,1]],[[0,-1,0],[1,0,0],[0,0,-1]],
 [[0,0,1],[1,0,0],[0,-1,0]],[[0,0,-1],[-1,0,0],[0,-1,0]]
];
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const options=process.argv.slice(2),test=options.includes('--draft'),check=options.includes('--check');
const size=256,requests=options.filter(s=>!s.startsWith('--'));
const keys=requests.length?requests:Object.keys(layout);
const readView=test?path.join(scratch,'beam.js'):render;
const geo=key=>path.join(test&&key==='Mezzanine'?path.join(scratch,'StreetExtension','banks'):path.join(book,'banks'),key+'.js');
const direct=key=>path.join(test?scratch:path.join(book,'banks'),key+'Direct.js');
const destination=key=>path.join(test?scratch:path.join(book,'banks'),key+'Silver.js');
async function main(){
 fs.mkdirSync(out,{recursive:true});
 for(const key of keys)assert(Object.hasOwn(layout,key));
 if(check){
  for(const key of keys){
   const filename=destination(key),str=fs.readFileSync(filename,'utf8');
   const data=JSON.parse(str.substring(str.indexOf('=')+1,str.lastIndexOf(';')));
   const rec=JSON.parse(fs.readFileSync(path.join(out,key+'.json'),'utf8'));
   assert.equal(sha(filename),rec.sha256);
   assert.equal(rec.script,sha(__filename));assert.equal(rec.renderer,sha(readView));
   assert.equal(rec.room,sha(geo(key)));
   assert.equal(rec.direct,sha(direct(key)));
   assert.equal(rec.mode,Object.keys(layout).indexOf(key));
   assert.equal(rec.field,sha(path.join(book,'banks',key+'Field.js')));
   assert.equal(data.key,key);assert.equal(data.views.length,3);
   for(const s of data.views){
    assert.equal(s.faces.length,6);assert(s.faces.every(b=>b.length>1350));
    for(let i=0;i<3;i++)assert(s.pos[i]>s.lo[i]&&s.pos[i]<s.hi[i]);
   }
   console.log(key,rec.bytes,'bytes',rec.maps,'faces confirmed');
  }
  return;
 }
 const chrome=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 try{
  const page=await chrome.newPage({viewport:{width:810,height:650}});
  const errors=[];
  page.on('pageerror',e=>{console.error(e.message);errors.push(e.message);});
  page.on('console',e=>{if(e.type()==='error'){errors.push(e.text());console.error(e.text());}});
  await page.goto(pathToFileURL(render).href);
  await page.evaluate(()=>document.body.replaceChildren());
  for(const p of [path.join(book,'index17.js'),readView,path.join(book,'travel.js')])await page.addScriptTag({url:pathToFileURL(p).href});
  await page.evaluate(()=>{
   window.glass=document.createElement('canvas');document.body.append(glass);
   window.lens=new WindowLight(glass);lens.reflecting=true;
  });
  for(const key of keys){
   const doc={key,views:[],size};let maps=0;
   const stage=await page.evaluate(async key=>{
    const a=await lens.open(key,()=>{});return {views:a.views,source:a.field.sha256,mode:lens.mode};
   },key);
   assert.equal(stage.mode,Object.keys(layout).indexOf(key));
   doc.source=stage.source;
   for(const [id,lo,hi]of layout[key]){
    const pos=stage.views[id].pos;
    assert(pos.every((v,i)=>v>lo[i]&&v<hi[i]));
    const row={id,pos,lo,hi,faces:[]};doc.views.push(row);
    for(const [forward,right,up]of axes){
     const data=await page.evaluate(({pos,forward,right,up,size})=>{
      const near=.036,far=220;
      const view={pos,forward,right,up,lens:[1,1,(far+near)/(far-near),2*far*near/(far-near)],shift:[0,0]};
      lens.render(view,size,size,false,0);
      const jpg=glass.toDataURL('image/jpeg',.957).split(',')[1];
      return {jpg,error:lens.g.getError()};
     },{pos,forward,right,up,size});
     assert.equal(data.error,0);assert(data.jpg.length>1350);
     row.faces.push(data.jpg);
     fs.writeFileSync(path.join(out,id+'-'+row.faces.length+'.jpg'),Buffer.from(data.jpg,'base64'));maps++;
    }
    console.log(key,id,'faces',maps);
   }
   assert.deepEqual(errors,[]);
   const file=destination(key),temp=file+'.next';
   fs.writeFileSync(temp,'window.SILVER='+JSON.stringify(doc)+';\n');
   fs.renameSync(temp,file);
   const meta={key,sha256:sha(file),renderer:sha(readView),script:sha(__filename),room:sha(geo(key)),
         mode:stage.mode,direct:sha(direct(key)),field:sha(path.join(book,'banks',key+'Field.js')),maps,size,bytes:fs.statSync(file).size,source:stage.source};
   fs.writeFileSync(path.join(out,key+'.json'),JSON.stringify(meta,null,1)+'\n');
   console.log('Wrote',path.basename(file),meta.bytes);
  }
 }finally{await chrome.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
