/** Run the actual embedded controller against a minimal DOM, in one offline CPU process. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const root=process.argv[2]||__dirname;
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const payload=html.match(/<script id="db" type="application\/json">([\s\S]+?)<\/script>/)[1];
const main=html.match(/<script>([\s\S]+?)<\/script>/)[1];
let W=882,H=692,frame=null,touches=0;
function finite(...xs){assert(xs.every(Number.isFinite))}
const draw={translate:finite,scale:finite,rotate:finite,setTransform:finite,transform:finite,
 save(){},restore(){},fillRect:finite,strokeRect:finite,beginPath(){},arc:finite,
 fill(){touches++},stroke(){},drawImage(obj,...v){finite(...v)},strokeText(s,...v){finite(...v)},fillText(s,...v){finite(...v)},
 measureText(s){return {width:s.length*9}},isPointInPath(){return false}};
class Path2D{
 moveTo(...v){finite(...v)}lineTo(...v){finite(...v)}closePath(){}
}
class Element{
 constructor(tag='div'){
   this.tag=tag;this.children=[];this.style={};this.attrs={};this.scrollTop=0;
   this.classList={add(){},remove(){}};this.hidden=false;this.textContent=this.value='';
 }
 append(...els){this.children.push(...els)}
 replaceChildren(...els){this.children=els}
 get firstElementChild(){return this.children[0]}
 get lastElementChild(){return this.children.at(-1)}
 getBoundingClientRect(){return{width:W,height:H,left:0,top:0}}
 setPointerCapture(){}addEventListener(name,fn){this['on'+name]=fn}
 getContext(){return draw}setAttribute(k,v){this.attrs[k]=v}
 close(){this.open=false}showModal(){this.open=true}blur(){}
}
const e={};
for(const [,id]of html.matchAll(/\sid="([^"]+)"/g)){assert(!e[id]);e[id]=new Element(id)}
e.db.textContent=payload;
e.label.hidden=true;e.scale.append(new Element('span'),new Element());
const history={pushState(a,b,v){ctx.location.hash=v},replaceState(a,b,v){ctx.location.hash=v}};
const ctx={Path2D,history,location:{hash:''},requestAnimationFrame(fn){frame=fn},
  document:{getElementById:id=>{assert(e[id],id);return e[id]},createElement:k=>new Element(k)},
  ResizeObserver:class {observe(){}},Image:class{constructor(){this.naturalWidth=500;this.complete=true}},
  window:{devicePixelRatio:1,addEventListener(name,fn){this['on'+name]=fn}}};
const runtime=vm.createContext(ctx), run=src=>vm.runInContext(src,runtime);
function flush(){if(frame){const f=frame;frame=null;f()}}
run(main);flush();
assert(touches>100);const rowCount=run('rows.length');
assert(rowCount>=400);
assert(run('markers.length>5'));assert.equal(e.results.children.length,run('summary.counts.sites'));
assert(run('markers.some(p=>p.d.id==="p-main-quad")'));
for(const [cam,ids] of [[1404,['B11','B12']],[186,['B17','B08']],[1390,['B13','B06']],[1618,['B06','B02','B05']]]){
 const row=run('data.sites.find(r=>r.key==='+cam+')');
 assert.deepStrictEqual([row.part,...row.alsoParts],ids);
 assert(row.partNote&&row.partNote.length>8);
}
run('openItem(index.get("p-main-quad"))');flush();assert.equal(ctx.location.hash,'#p-main-quad');
assert(run('active.walk>0'));assert(run('!!selectedPath'));assert(e.results.hidden);
for(const p of [0,.5,1])assert(run('routeXY(selectedPath,'+p+').every(Number.isFinite)'));
e.back.onclick();flush();assert(!e.results.hidden);
for(const [key,n]of [['institutions',214],['landmarks',21]]){
 e[key].onclick();flush();assert.equal(e.results.children.length,n);assert.equal(run('scope'),'city');
}
e.institutions.onclick();
for(const c of ['U','H','O','?']){
 e.filter.value=c;e.filter.onchange({target:e.filter});flush();
 assert.equal(e.results.children.length,run('summary.counts.categories["'+c+'"]'));
}
e.sites.onclick();flush();
for(const [q,id]of [['主庭院','p-main-quad'],['Huntley','p-the-huntley'],['CAM 1501','p-the-huntley'],['p-Phineas','p-phineas'],['m4256246','m4256246']]){
 e.search.value=q;e.search.oninput({target:e.search});flush();
 assert(run('list.some(d=>d.id==="'+id+'")'),q);
}
e.search.value='zzz not found';e.search.oninput({target:e.search});flush();assert.equal(run('list.length'),0);
e.campus.onclick();flush();
e.next.onclick();flush();e.back.onclick();flush();
run('for(const t of tabKeys){changeTab(t);for(const d of data[t]){openItem(d,false);if(d.walk&&!selectedPath)throw Error(d.id);if(d.guide&&!levelState)throw Error(d.id);if(!Number.isFinite(view.x+view.y+view.k))throw Error(d.id)}}');
for(const dims of [[393,345],[768,403],[955,678]]){
 [W,H]=dims;run('resize()');
 for(const id of ['p-japanese-garden','p-the-huntley','p-phineas','p-science-library','p-archaeology-library','p-main-library','m4960726','g4253646']){
  ctx.location.hash='#'+id;ctx.window.onhashchange();flush();
  assert.equal(run('active.id'),id);assert(run('markers.length>=1'),id);
  assert(run('markers[0].d===active'));assert(run('hit(mapPoint(pos(active)))===active'));
 }
}
e.campus.onclick();flush();const k0=run('view.k');
e.zoomIn.onclick();flush();assert(run('view.k')>k0);
e.zoomOut.onclick();flush();assert(Math.abs(run('view.k')-k0)<1e-6);
const p=(pointerId,clientX,clientY)=>({button:0,pointerId,clientX,clientY});
e.map.onpointerdown(p(1,40,100));e.map.onpointerdown(p(2,170,100));
e.map.onpointermove(p(2,300,100));e.map.onpointerup(p(1,40,100));e.map.onpointerup(p(2,300,100));flush();
assert(run('view.k')>k0*1.91);assert(!run('active'));
e.legend.onclick();flush();assert(!e.label.hidden);
e.about.onclick();assert(e.help.open);e.dismiss.onclick();assert(!e.help.open);
console.log(JSON.stringify({scene:run('summary.scene'),destinations:rowCount,draws:touches,viewportCases:3,ok:true}));
