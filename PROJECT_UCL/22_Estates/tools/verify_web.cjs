/* Offline, CPU-only interface contract. No browser, headless driver, network,
 * native dependencies, shader compiler or GL. The canvas records arguments.
 * Run: node --single-threaded --expose-gc --max-semi-space-size=1 --max-old-space-size=24 tools/verify_web.cjs
 */
'use strict';
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),read=p=>fs.readFileSync(path.join(root,p),'utf8');
const html=read('index.html'), elements={}, modes=[], handlers={}, links=new Set();
let triangles=0,passes=0,bytes=0,shadow=0;
const noop=()=>{};
const canvas={
  ARRAY_BUFFER:34962,ELEMENT_ARRAY_BUFFER:34963,VERTEX_SHADER:35633,FRAGMENT_SHADER:35632,
  createProgram:()=>({}),createShader:()=>({}),getUniformLocation:(g,k)=>k,
  createBuffer:()=>({}),bufferData(t,buffer){bytes=buffer.length;},
  getShaderParameter:()=>true,getProgramParameter:()=>true,isContextLost:()=>false,isBuffer:()=>true,
  uniform1i(k,v){if(k==='shadow'){shadow=v;passes++;}},
  uniform3fv(k,a){assert(a.length===3&&a.every(Number.isFinite),k);},
  uniform2f(k,a,b){assert(Number.isFinite(a+b),k);},
  uniform1f(k,v){assert(Number.isFinite(v),k);},
  vertexAttribPointer(i,n,t,norm,stride,at){assert(at>=0&&at+12<=bytes&&at%4===0);},
  drawElements(type,count,unit,at){
    assert(unit===5123||unit===5125);
    assert(Number.isInteger(count/3)&&at+count*(unit===5125?4:2)<=bytes);
    if(!shadow)triangles+=count/3;
  }
};
for(const k of 'shaderSource compileShader attachShader deleteShader linkProgram useProgram clearColor enableVertexAttribArray enable disable bindBuffer deleteBuffer viewport clear'.split(' '))canvas[k]=noop;
function element(name){
  const state=new Set();
  return {
    id:name,nodeName:'DIV',src:'',textContent:'',value:'',attrs:{},hidden:false,
    classList:{contains:k=>state.has(k),toggle(k,v){if(v)state.add(k);else state.delete(k);}},
    innerHTML:'', clientWidth:816,clientHeight:435,
    getContext:()=>canvas,addEventListener:noop,remove:noop,blur:noop,
    setAttribute(k,v){this.attrs[k]=v;},removeAttribute(k){delete this.attrs[k];},
    getBoundingClientRect:()=>({left:0,top:0,width:816,height:435}),querySelector:()=>null
  };
}
for(const [,id] of html.matchAll(/ id="(.+?)"/g)){assert(!elements[id],id);elements[id]=element(id);}
for(const [,mode] of html.matchAll(/ data-mode="(.+?)"/g))modes.push(Object.assign(element(mode),{dataset:{mode}}));
function load(file) {
  const abs=path.join(root,file);
  delete require.cache[abs];
  require(abs);
  delete require.cache[abs];
}
const gl=elements.gl;
global.requestAnimationFrame=f=>f();
global.window={scrollTo:noop,addEventListener:(k,v)=>{handlers[k]=v;}};
global.location={hash:''};
global.document={
  getElementById:(k)=>{assert(elements[k],k);return elements[k];},
  querySelectorAll:v=>{assert.equal(v,'[data-mode]');return modes;},
  createElement:element,head:{append(script){
    assert(/^plates\/[a-z]+\.js$/.test(script.src),script.src);
    load(script.src);script.onload();
  }},body:element('body')
};
function linksInMarkup(){
  for(const value of Object.values(elements))for(const [,u] of value.innerHTML.matchAll(/href="([^"]+)"/g))
    links.add(u.replaceAll('&#47;','/').replaceAll('&amp;','&'));
}
function visit(id){location.hash='#'+id;handlers.hashchange();}
function count(id,re){return Array.from(elements[id].innerHTML.matchAll(re)).length;}
const click=mode=>modes.find(b=>b.dataset.mode===mode).onclick();
const e=elements;
async function run() {
  // The WebGL2 vertex default int precision differs from fragment default.
  // Keep both explicit in the two source strings. Actual link needs a browser.
  const shaders=read('web/turn.js').split('#version 300 es').slice(1).map(t=>t.split(String.fromCharCode(96))[0]);
  assert.equal(shaders.length,2);
  for(const s of shaders)for(const type of ['float','int'])assert(s.includes('precision highp '+type+';'));
  for(const file of ['web/data.js','web/turn.js','web/atlas.js'])load(file);
  const db=window.ESTATES,y=Object.keys(db.entries),sites=Object.keys(db.sites);
  assert.equal(count('cards',/<img /g),y.length);
  e.gap.onclick();assert.equal(count('cards',/<img /g),y.filter(k=>db.entries[k].ids.some(a=>db.records[a].state==='未建立对应')).length);
  e.maybe.onclick();assert.equal(count('cards',/<img /g),y.filter(k=>db.entries[k].ids.some(a=>db.records[a].state==='候选待核')).length);
  e.clear.onclick();e.query.value='A075';e.query.oninput();assert.equal(count('cards',/<img /g),1);
  assert(e.cards.innerHTML.includes('broadcast'));
  e.clear.onclick();
  visit('registry');assert.equal(count('rows',/class="regline/g),171);linksInMarkup();
  e.orphans.onclick();assert.equal(count('rows',/class="regline/g),69);
  e.ra.onclick();e.rq.value='The Huntley';e.rq.oninput();assert(e.rows.innerHTML.includes('p-the-huntley'));
  for(const i of Object.keys(db.records)){
    visit(i);assert.equal(count('rows',/class="regline/g),1,i);assert(e.rows.innerHTML.includes(i));
  }
  visit('about');linksInMarkup();
  visit('region');linksInMarkup();
  assert.equal(count('groups',/<a href/g),sites.length);
  for(const site of sites){
    visit('group-'+site);assert.equal(count('cards',/<img /g),db.sites[site].entries.length);
  }
  e.clear.onclick();
  const expected=y.reduce((n,k)=>n+db.entries[k].triangles,0);
  let one=0,many=0;
  for (const site of sites) {
    global.gc?.();
    const entries=db.sites[site].entries;
    for (const id of entries) {
      visit(id);
      assert.equal(e.name.textContent,db.entries[id].en);
      assert(fs.existsSync(path.join(root,e.hero.src)));
      assert(fs.existsSync(path.join(root,e.asset.href)));
      if(db.blend){
        assert(!e.allBlend.hidden&&e.allBlend.href===db.blend);
        assert(fs.existsSync(path.join(root,e.allBlend.href)));
      }
      linksInMarkup();
      await click('plan');
      assert(e.plan.innerHTML.includes('viewBox="0 0 760 460"'));
      assert(!/NaN|Infinity|undefined/.test(e.plan.innerHTML));
      await click('model');
      const before=triangles;
      assert(!gl.hidden,e.hint.textContent);
      e.reset.onclick();
      assert.equal(triangles-before,db.entries[id].triangles,id);
      one+=triangles-before;
      if(entries.length>1&&entries[0]===id){
        await click('site');
        const at=triangles;e.plus.onclick();
        assert.equal(triangles-at,db.sites[site].tris,site);
        many++;
      }
      await click('photo');assert(gl.hidden&&!e.hero.hidden);
    }
  }
  assert.equal(one,expected);
  assert(passes>0&&passes%2===0);
  global.gc?.();
  const atlas=Buffer.from(read('../20_London/atlas/index.html').split('"sections":',1)[0]);
  let anchors=0;
  for(const u of links){
    if(u.startsWith('https://')||u.startsWith('http://'))continue;
    const [file,ref]=u.split('#');
    if(file)assert(fs.existsSync(path.join(root,decodeURIComponent(file))),u);
    if(file.endsWith('/atlas/index.html')&&ref){
      assert(atlas.includes('"id":"'+ref+'"'),ref);
      anchors++;
    }
    if(!file)assert(db.entries[ref]||db.records[ref]||['registry','about'].includes(ref)||(ref.startsWith('group-')&&db.sites[ref.slice(6)]),u);
  }
  const report={client:'Node '+process.version,scope:'CPU-only DOM and draw-command contract. No browser or shader execution.',
    cards:y.length,plates:sites.length,groupPreviews:many,triangles:one,sitesRead:sites.length,registryIDs:Object.keys(db.records).length,
    links:links.size,priorAtlasLinks:anchors,peakMiB:Math.ceil(process.resourceUsage().maxRSS/1024)};
  fs.writeFileSync(path.join(root,'tests','web_contract.json'),JSON.stringify(report,null,2)+'\n');
  console.log(report);
}
run().catch(e=>{console.error(e);process.exitCode=1;});
