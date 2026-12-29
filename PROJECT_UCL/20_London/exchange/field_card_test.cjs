/** Offline worksheet regression driven by the real embedded scripts and card artwork. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const folder=path.resolve(__dirname,'../../17_Exports/London/Field');
const html=fs.readFileSync(path.join(folder,'align.html'),'utf8');
const payload=html.match(/<script id="plates" type="application\/json">([\s\S]+?)<\/script>/)[1];
const examples=JSON.parse(payload);
const scripts=[...html.matchAll(/<script>([\s\S]+?)<\/script>/g)].map(m=>m[1]);
assert.equal(examples.length,2);assert.equal(scripts.length,2);
let loaded=0;
for(const page of examples){
 assert.equal(page.controls.length,8);
 if(fs.existsSync(path.join(folder,'..',page.part+'.glb'))){
  assert(page.pointToleranceM!==null && page.pointToleranceM<.00003);loaded++;
 }
 assert(page.localToleranceM<.00003);
 const ids=new Set();
 for(const p of page.images){
   assert.equal(p.markers.length,4);
   const b=Buffer.from(p.src.split(',')[1],'base64');
   assert.equal(b.toString('ascii',8,12),'WEBP');assert(b.length>1200);
   for(const [idx,x,y,cx,cy] of p.markers){
     assert(!ids.has(idx));ids.add(idx);
     assert(0<x&&x<p.w&&0<y&&y<p.h);
     assert(22<cx&&cx<p.w-22&&22<cy&&cy<p.h-22);
   }
 }
 assert.equal(ids.size,8);
}
const downloads=[];
class Element{
 constructor(name='node'){
   this.name=name;this.style={};this.textContent='';this.attrs={};this.dataset={};
   this.hidden=this.disabled=this.checked=false;this.value='';this.options=[];this.children=[];
   this.classList={toggle:(c,v)=>{this.attrs[c]=v;}};
 }
 setAttribute(k,v){this.attrs[k]=String(v);}
 replaceChildren(...els){this.children=[...els];}
 append(...els){this.children.push(...els);}
 focus(){if(this.onfocus)this.onfocus();}
 click(){if(this.name==='a')downloads.push({file:this.download,blob:this.href});else if(this.onclick)this.onclick();}
 remove(){}
}
const e={};
for(const [,key] of html.matchAll(/[\s]id="([^"]+)"/g)){assert(!e[key],key);e[key]=new Element();}
e.plates.textContent=payload;
const ctx={setTimeout(){},Blob,URL:{createObjectURL(x){return x;},revokeObjectURL(){}},confirm(){return true;},
 location:{hash:''},history:{replaceState(a,b,t){ctx.location.hash=t;}},
 document:{getElementById:id=>{assert(e[id],id);return e[id];},createElement:n=>new Element(n),
 createElementNS:(a,n)=>new Element(n),body:new Element('body')}};
const runtime=vm.createContext(ctx);
const run=(s)=>vm.runInContext(s,runtime,{timeout:1600});
for(const src of scripts)run(src);
(async()=>{
 for(const [id,place] of [['east','East'],['garden','Bloomsbury']]){
  e[id].click();assert.equal(ctx.location.hash,'#'+id);
  assert.equal(e.rows.children.length,8);
  assert.equal(e.art.children.length,2);
  assert(!run('result')&&e.save.disabled);
  const p=e.art.children[0].children[0].children[2];
  p.click();assert.equal(p.dataset.on,'yes');assert(e.landmark.textContent.startsWith('点 2'));
  e.example.click();assert(!e.save.disabled,e.status.textContent);assert(run('result.synthetic'));
  const res=run('result');assert.equal(res.site,place);
  assert.equal(res.fit.count,5);assert.equal(res.check.count,3);
  assert(Math.abs(res.check.maxM-.012)<1e-6);
  assert(res.fit.rmsM<1e-6);assert.equal(res.appliedScale,1);
  e.save.click();e.export.click();let csv=downloads.pop(),json=downloads.pop();
  assert(csv.file.startsWith('SYNTHETIC_')&&json.file.startsWith('SYNTHETIC_'));
  const exported=JSON.parse(await json.blob.text());assert.equal(exported.synthetic,true);
  assert.equal(exported.blenderMatrixRows.length,4);
  assert((await csv.blob.text()).includes('SIM_'));
  const first=run('inputs[0].first');const old=first.value;
  first.value='3f';first.oninput();assert.equal(run('result'),null);
  first.value=old;first.oninput();assert(run('result'));
  const role=run('inputs[7].role');
  role.value='skip';role.onchange();assert(run('result.check.maxM')<1e-6);
  role.value='fit';role.onchange();assert(run('result.fit.rmsM')>.0001);
  e.scale.checked=true;e.scale.onchange();assert.notEqual(run('result.appliedScale'),1.);
  e.csv.files=[csv.blob];await e.csv.onchange();
  assert.equal(run('current'),2);assert(run('result.synthetic'));
  e.more.click();assert(!run('result'));e.reset.click();assert.equal(e.rows.children.length,6);
  e[id].click();e.reset.click();assert(!run('result'));
 }
 for(const file of ['japan_monument.csv','marshgate.csv']){
   const csv=fs.readFileSync(path.join(__dirname,file),'utf8');
   e.csv.files=[new Blob([csv])];await e.csv.onchange();
   assert(!run('result'));assert.equal(e.rows.children.length,8);
   for(let i=0;i<8;i++){
     const row=run('inputs['+i+']');
     for(let k=0;k<3;k++){
       row.fields[k].value=row.fields[k+3].value;row.fields[k].oninput();
     }
   }
   const r=run('result');
   assert(r.fit.rmsM<1e-8&&!r.synthetic&&r.check.rmsM<1e-8);
   e.save.click();const save=downloads.pop();assert(!save.file.startsWith('SYNTHETIC_'));
 }
 for(const bad of ['','bad.csv','point,role,scan_x,scan_y,scan_z,model_x,model_y,model_z\n=x,fit,0,1,2,3,4,5']){
   e.csv.files=[new Blob([bad])];await e.csv.onchange();assert(e.status.className.includes('warn'));
 }
 console.log('PASS · two offline landmark templates,',loaded,'distributed assets, 16 model controls, 4 diagrams, 12 mm check, JSON, CSV, custom input, invalid rows');
})().catch(e=>{console.error(e);process.exitCode=1;});
