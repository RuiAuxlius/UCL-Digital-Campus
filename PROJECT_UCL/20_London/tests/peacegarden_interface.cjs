/* A fast check of the self-contained atlas in an isolated JS context.
   Runs its event handlers against a tiny in-memory document, without a browser.
   This checks geometry, state transitions and labels, not browser layout. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const info=fs.readFileSync(path.join(__dirname,'../research/peacegarden_guide.html'),'utf-8');
const script=info.match(/<script>([\s\S]+)<\/script>/)[1];
class Item {
    constructor(id,attrs=''){
        this.id=id;this.attrs={};this.style={};this.children=[];this.dataset={};
        this.clientWidth=734;this.clientHeight=548;this.offsetLeft=9;this.offsetWidth=64;
        this.value='';this.innerHTML='';this.classList={add(){},remove(){}};
        for(const [,k,v] of attrs.matchAll(/data-(\w+)="([^"]*)"/g))this.dataset[k]=v;
    }
    get innerHTML(){return this.content}
    set innerHTML(v){
        this.content=v;this.children=[];
        for(const [,attrs]of v.matchAll(/<button\s+([^>]+)>/g))this.children.push(new Item('',attrs));
    }
    setAttribute(k,v){this.attrs[k]=v}
    getAttribute(k){return k==='src'?this.src:this.attrs[k]}
    querySelector(){return this.children.find(x=>x.attrs['aria-pressed'])}
    addEventListener(){} blur(){} showModal(){} close(){} setPointerCapture(){}
    closest(sel){if(sel.startsWith('[data-')&&this.dataset[sel.slice(6,-1)]!=null)return this;return null}
}
const elements={};
for(const [,id] of info.slice(0,info.indexOf('<script>')).matchAll(/[<\s]id="([^"]+)"/g)){
    assert.equal(elements[id],undefined,'duplicate '+id);
    elements[id]=new Item(id);
}
elements.cursor=new Item('cursor');elements.speed.value=2;
let counter=0;
const ctx={document:{getElementById(id){assert.ok(elements[id],'undefined DOM #'+id);return elements[id]},addEventListener(){}},window:{addEventListener(){}},
    location:{hash:''},history:{replaceState(a,b,k){ctx.location.hash=k}},assert,console,performance:{now(){return 1}},requestAnimationFrame(){counter++}};
const tests=`
let audit={plans:0,cameras:0,walks:0,previews:0,routeSamples:0,uncaught:[],emptyLevels:[],outsideBounds:[]};
function check(){
 const svg=$('vectors').innerHTML;
 assert.ok(!/undefined|NaN|Infinity/.test(svg));
 assert.ok($('plan').src.startsWith('data:image/png;base64,'));
 assert.ok($('under').innerHTML.length>0);
 const p=geom.point(selectedPoint());
 if(p[0]<-1||p[0]>geom.w+1||p[1]<-1||p[1]>geom.h+1)audit.outsideBounds.push([state.site,state.mode,state.id,selectedPoint(),p]);
}
for (const [key,entry] of Object.entries(sites)){
 openState(key,'shot',0);
 assert.equal(state.site,key);assert.equal(state.id,entry.hero);
 audit.plans+=entry.levels.length;
 for(const [id,cam]of Object.entries(entry.cams)){
   openState(key,'shot',+id);check();audit.cameras++;
   if(entry.previews[id]){assert.ok($('photo').src.startsWith('data:image/jpeg;base64,'));assert.equal($('figure').hidden,false);audit.previews++}
   else assert.equal($('figure').hidden,true);
   $('focus').onclick();check();$('fit').onclick();check();
   advance(1);advance(-1);assert.equal(state.id,+id);
   $('query').value='CAM '+id;lookup();result(0);assert.equal(state.id,+id);
 }
 for(let i=0;i<entry.levels.length;i++){
   openState(key,'shot',0);chooseLevel(i);check();
   if(state.floor!==i)audit.emptyLevels.push([key,i,state.floor]);
 }
 for(let j=0;j<s.walks.length;j++){
   openState(key,'walk',j);check();audit.walks++;
   assert.equal(state.mode,'walk');assert.ok(currentPath.total>0);
   for(let i=0;i<=30;i++){seek(i/30);check();audit.routeSamples++}
   seek(0);
   for(const [i,ps]of currentPath.pieces.entries())if(ps.length){chooseLevel(i);assert.equal(state.floor,i)}
   $('play').onclick();tick(15);stop();fromHash();assert.equal(state.id,j);
 }
}
console.log(JSON.stringify(audit));
`;
vm.runInNewContext(script.replace(/\}\)\(\);\s*$/,tests+'\n})();'),ctx,{timeout:11000});
assert.ok(counter>0);
