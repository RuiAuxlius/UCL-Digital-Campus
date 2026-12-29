// Exercise the offline catalogue event handlers in a synthetic DOM. No browser and no network.
'use strict';
const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('assert').strict;
const folder=path.join(__dirname,'../../17_Exports/London');
const html=fs.readFileSync(path.join(folder,'index.html'),'utf8');
const state=html.match(/<script id="assets" type="application\/json">([\s\S]*?)<\/script>/)[1];
const code=html.match(/<script>([\s\S]*?)<\/script>/)[1];
class Node {
 constructor(){this.children=[];this.attrs={};this.dataset={};this.value='';this.textContent='';this.offsetTop=0;this.checked=false;}
 replaceChildren(...args){this.children=[...args];}
 append(...args){this.children.push(...args);}
 setAttribute(k,v){this.attrs[k]=String(v);}
 querySelector(){return this.children.find(x=>x.attrs['aria-current']==='true');}
 showModal(){this.open=true;}close(){this.open=false;}
}
const e={};
for(const [,id] of html.matchAll(/[\s]id="([^"]+)"/g)){
 assert(!e[id],id);e[id]=new Node();
}
e.assets.textContent=state;
const ctx={document:{getElementById:id=>{assert(e[id],id);return e[id];},createElement:()=>new Node()},
 window:{addEventListener(){}},location:{hash:''},history:{replaceState(a,b,key){ctx.location.hash=key;}}};
vm.runInNewContext(code,ctx,{timeout:2500});
const records=JSON.parse(state).parts;
assert.equal(records.length,e.list.children.length);
for(const row of records){
 e.q.value=row.id;e.q.oninput();
 assert(e.list.children.some(b=>b.children[0].textContent===row.id));
 e.list.children.find(b=>b.children[0].textContent===row.id).onclick();
 assert.equal(e.code.textContent,row.id);
 assert.equal(e.download.href,row.file);
 assert.equal(e.calibrate.hidden,!['B06','E02'].includes(row.id));
 if(!e.calibrate.hidden)assert.equal(e.anchor.href,'Field/align.html#'+(row.id==='B06'?'garden':'east'));
 assert(fs.statSync(path.join(folder,row.file)).size===row.bytes);
 assert.equal(e.heading.textContent,row.cn);
 assert.equal(e.digest.textContent,'SHA-256  '+row.sha256);
 assert.equal(e.contents.children.length,row.collections.length);
 const im=Buffer.from(e.plate.src.split(',')[1],'base64');
 assert.equal(im.toString('ascii',8,12),'WEBP');
 e.zoom.onclick();assert(e.modal.open);e.close.onclick();assert(!e.modal.open);
 e.related.children.at(-1).onclick();assert(e.recipe.textContent.includes(' '+row.id));
 e.related.children.at(-1).onclick();assert(e.clear.disabled);
 e.q.value='';e.q.oninput();
}
for(const preset of e.presets.children){
 preset.onclick();assert(e.picks.children.length>1);
 assert(!e.recipe.hidden && e.recipe.textContent.endsWith('.glb'));
 if(!e.eastOnly.hidden){
  e.local.checked=true;e.local.onchange();
  assert(e.recipe.textContent.includes('--local-east'));
 }
 e.clear.onclick();assert(e.recipe.hidden);
}
for(const b of e.tabs.children){b.onclick();assert(e.list.children.length>0);}
console.log('PASS',records.length,'asset links and selection actions,',e.presets.children.length,'group presets and',e.tabs.children.length,'areas.');

