/* Deterministic command-line smoke test. Browser painting is outside its scope. */
'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const html = fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
const models = JSON.parse(html.match(/id="data">([^]*?)<\/script>/)[1]);
const main = html.match(/<script>([^]*?)<\/script>/)[1];
class Element {
  constructor(name) {
    this.name = name;
    this.children = [];
    this.style = {};
    this.clientHeight = 470;
    this.clientWidth = 368;
  }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = [...items]; }
  setAttribute(key, value) { this[key] = String(value); }
}
const elements = Object.fromEntries([...html.matchAll(/\bid="(\w+)"/g)].map(m=>[m[1],new Element(m[1])]));
elements.data.textContent=JSON.stringify(models);
const location={hash:''};
const listeners={};
let callback,reads=0,views=0,levels=0,stills=0;
const ctx=vm.createContext({
  performance:{ now: ()=>0 },
  location,
  history:{replaceState:(_,__,h)=>{location.hash=h;}},
  document:{
    getElementById:id=>elements[id],
    querySelector:s=>elements[s.slice(1)],
    createElement:n=>new Element(n),
    createTextNode:t=>({textContent:t}),
    addEventListener:(k,f)=>{listeners[k]=f;}
  },
  window:{addEventListener:(k,f)=>{listeners[k]=f;}},
  cancelAnimationFrame:()=>{callback=null;},
  requestAnimationFrame:f=>{callback=f;return 99;}
});
vm.runInContext(main,ctx,{filename:'index.html',timeout:1200});
const e = elements;
function assertDrawing() {
  assert.match(e.paper.href,/^data:image\/png;base64,/);
  assert.match(e.photo.src,/^data:image\/png;base64,/);
  assert.match(e.ink.innerHTML,/rotate\(/);
  assert(!/NaN|undefined|Infinity/.test(e.ink.innerHTML));
  assert(!/NaN|undefined|Infinity/.test(e.position.textContent));
}
assert.equal(e.tabs.children.length,5);
for (const [code,room] of Object.entries(models)) {
  location.hash='#'+code+'/W1';
  listeners.hashchange();
  assert.equal(e.title.textContent,room.meta.title);
  assert.equal(e.study.href,'research/'+code+'.md');
  assert.equal(e.source.href,room.link);
  assert(e.locator.href.startsWith('https://www.openstreetmap.org/'));
  assert.equal(e.levels.children.length,room.plans.length);
  assert.equal(e.stillMenu.children.length,Object.keys(room.gallery).length);
  for (const [j,ident] of Object.keys(room.gallery).entries()) {
    e.stillMenu.children[j].onclick();
    assert.equal(e.photo.src,room.gallery[ident]);
    assert.equal(e.readout.textContent,room.meta.cameras[ident].name);
    assertDrawing();
    stills++;
  }
  e.views.onclick();
  assert.equal(e.schedule.children.length,Object.keys(room.meta.cameras).length);
  for (let [j,key] of Object.keys(room.meta.cameras).entries()) {
    e.schedule.children[j].onclick();
    assert(e.bar.hidden);
    assertDrawing();
    assert.equal(e.readout.textContent,room.meta.cameras[key].name);
    assert.equal(location.hash,'#'+code+'/'+key);
    views++;
  }
  for (const b of e.levels.children) {b.onclick();listeners.resize();levels++;}
  e.walks.onclick();
  for (let [j,t] of room.tracks.entries()) {
    e.schedule.children[j].onclick();
    assert(!e.bar.hidden);
    assert.equal(location.hash,'#'+code+'/W'+(j+1));
    assert.equal(e.readout.textContent,t.name);
    for(let f=t.first;f<=t.last;f+=7) {
      e.slider.value=f;
      e.slider.oninput();
      assertDrawing();
      assert.equal(e.frame.textContent,f+' / '+t.last);
      reads++;
    }
    e.play.onclick();
    callback(1e9);
    assert.equal(e.frame.textContent,t.last+' / '+t.last);
    assert.equal(e.play.textContent,'播放');
  }
}
location.hash='#bad/bad';
listeners.hashchange();
assertDrawing();
console.log({sites:Object.keys(models).length,levels,views,stills,walkSamples:reads});

