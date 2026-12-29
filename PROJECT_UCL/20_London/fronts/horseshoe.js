'use strict';
(() => {
 const $=s=>document.getElementById(s), a=window.AUDITORIUM;
 const SVG='http://www.w3.org/2000/svg';
 const put=(g,tag,attrs,txt)=>{
  const e=document.createElementNS(SVG,tag);
  for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);
  if(txt)e.textContent=txt;
  g.append(e);return e;
 };
 const fixed=x=>Number(x).toFixed(2);
 $('visual').href=a.url;
 $('plan3').href=a.drawing+'#page=3';
 $('plan5').href=a.drawing+'#page=5';
 $('sag').textContent=fixed(a.arc.sag);
 $('evidence').href=a.body;
 $('evidence').textContent=a.tests.toLocaleString('en-GB');
 const gate=$('gate'),ratio=$('ratio'),ref=$('ref'),study=$('study');
 let old=false,hasRef=true,dots=false;
 function compare(value){
  const t=hasRef?Math.max(0,Math.min(100,Math.round(value))):0;
  ratio.value=t;gate.style.setProperty('--view',t+'%');
  $('split').hidden=t===100||!t;
  ratio.setAttribute('aria-valuetext',t+'% 现场照片');
 }
 function measure(){
  const q=old?a.previous:a.current;
  const g=$('rays');g.replaceChildren();
  if(!dots)return;
  q.rays.filter(m=>!m.fit).forEach((point,i)=>{
   const [x,y]=point.obs,[u,v]=point.uv;
   const chosen=i===Number($('dot').value);
   const n=put(g,'g',{opacity:chosen?1:.8,stroke:chosen?'#ffcd54':'#fff3d9','stroke-width':chosen?4:3,fill:'none',style:'filter: drop-shadow(1px 1px 2px #120609)'});
   put(n,'path',{d:'M'+x+' '+y+'L'+u+' '+v});
   put(n,'circle',{cx:x,cy:y,r:chosen?17:11});
   put(n,'path',{d:'M'+(u-10)+' '+v+'h20M'+u+' '+(v-10)+'v20'});
   if(chosen)$('individual').textContent=fixed(point.error)+' px';
  });
 }
 $('ref').onerror=()=>{
  hasRef=false;gate.classList.add('no-photo');
  $('picture').disabled=ratio.disabled=true;compare(0);
  $('picture').textContent='原图见来源';
 };
 ref.src=a.source;
 study.onload=()=>{
  $('progress').hidden=true;
  $('quality').textContent=(a.test?'Cycles 试帧':'Cycles')+'　/　'+study.naturalWidth+' × '+study.naturalHeight;
 };
 study.onerror=()=>{$('progress').hidden=false;$('progress').textContent='缺少渲染图，请检查工程目录'};
 function load(isOld){
  old=!!(isOld&&a.old);
  const q=old?a.previous:a.current;
  $('new').setAttribute('aria-pressed',String(!old));$('old').setAttribute('aria-pressed',String(old));
  $('number').textContent='CAM '+q.id;
  $('lens').textContent=fixed(q.lens)+' mm';
  $('save').href=old?a.base:a.house;
  $('negative').href=study.src=old?a.old:a.plaster;
  $('rms').textContent=fixed(q.other.rms);
  $('dot').replaceChildren(...q.rays.filter(n=>!n.fit).map((r,i)=>new Option(r.title+(r.title==='出口灯'?' '+(i+1):''),i)));
  $('dot').selectedIndex=3;
  measure();
 }
 function toggle(){
  dots=!dots;$('overlay').setAttribute('aria-pressed',String(dots));
  $('choose').hidden=$('legend').hidden=!dots;measure();
 }
 $('dot').onchange=measure;
 $('new').onclick=()=>load(false);
 $('old').onclick=()=>load(true);
 $('old').disabled=!a.old;
 $('picture').onclick=()=>compare(100);$('render').onclick=()=>compare(0);
 $('overlay').onclick=toggle;
 ratio.oninput=()=>compare(Number(ratio.value));
 const move=e=>{const b=gate.getBoundingClientRect();compare(100*(e.clientX-b.x)/b.width)};
 gate.addEventListener('pointerdown',e=>{if(e.button!==0)return;gate.setPointerCapture(e.pointerId);move(e)});
 gate.addEventListener('pointermove',e=>{if(gate.hasPointerCapture(e.pointerId))move(e)});
 gate.addEventListener('keydown',e=>{
  if(e.key===' ')compare(Number(ratio.value)>49?0:100);
  else if(e.key==='ArrowLeft'||e.key==='ArrowRight')compare(+ratio.value+(e.key==='ArrowLeft'?-5:5));
  else return;
  e.preventDefault();
 });
 compare(48);load(false);
 const family=$('family'),place=$('place'),chart=$('seats');
 const pretty=(s)=>s.place==='Stalls'?'池座':s.place==='Circle'?'楼座':(s.place==='Upper slips'?'高侧座':'低侧座')+(s.x<0?' · 西':' · 东');
 const zone=r=>r.place==='Stalls';
 const key=r=>pretty(r)+'　'+r.letter+' 排';
 const seatName=r=>r.letter+' '+String(r.n).padStart(2,'0');
 const svg=put(chart,'svg',{viewBox:'-12 -2.4 24 21.6','aria-label':'座位平面，舞台位于图上方'});
 let selected=null;
 const locate=()=>location.hash==='#C8'?'S-C8':location.hash.slice(1);
 const paper='#f0e7d7',ink='#311f1a',violet='#b32e28';
 const path=(pts,col,stroke,attr={})=>put(svg,'polyline',{points:pts.map(([x,y])=>x+','+(-y)).join(' '),fill:'none',stroke:col,'stroke-width':stroke,...attr});
 function diagram(b){
  svg.replaceChildren();
  for(let j=2;j<19;j+=2)path([[-11,-j],[11,-j]],'#d5c9b9',.013);
  for(let j=-10;j<11;j+=2)path([[j,-.21],[j,-18.1]],'#d5c9b9',.013);
  const left=[[-4.564,.08],[-7.1,-1.25],[-9.33,-5.4],[-10.52,-10.5],[-9.98,-15.3],[-8.97,-17.1]];
  path([...left,[0,-18.2],...left.slice().reverse().map(p=>[-p[0],p[1]])],ink,.043);
  path([[-4.564,.09],[4.564,.09]],ink,.13);
  put(svg,'text',{x:0,y:-.94,fill:ink,'text-anchor':'middle','font-size':.48,'letter-spacing':.125},'STAGE');
  if(b){
   const edge=Array.from({length:61},(_,i)=>{const q=(i/30-1)*6.384;return [q,-5.65+23-Math.sqrt(23*23-q*q)]});
   let shape=[[-4.56,0],[4.56,0],[6.384,-1.31],...edge.slice().reverse(),[-6.384,-1.31],[-4.56,0]];
   path(shape,'#796b58',.03,{fill:'#dac8af'});
   put(svg,'text',{x:0,y:2.85,'text-anchor':'middle','font-size':.39,'letter-spacing':.09,fill:'#66513e'},'ORCHESTRA PIT');
  }
  path(Array.from({length:75},(_,i)=>{const x=(i/37-1)*8.345;return [x,65.228-75.457+.026*x*x]}),'#806653',.049,{'stroke-dasharray':'.12 .123'});
  path(a.outline,ink,.093);
  const locs=a.seats.filter(r=>zone(r)===b);
  locs.forEach(r=>{
   const g=put(svg,'g',{transform:'translate('+r.x+' '+(-r.y)+') rotate('+(-(r.turn-Math.PI)*180/Math.PI)+')',color:b?'#925345':'#8b3d35','data-seat':r.id});
   put(g,'title',{},pretty(r)+' · '+seatName(r));
   put(g,'rect',{x:-.265,y:-.32,width:.53,height:.64,fill:'transparent'});
   put(g,'path',{d:'M-.216 -.19H.216V.132Q.216 .249 0 .249Q-.216 .249-.216 .132Z',fill:'currentColor'});
   put(g,'path',{d:'M-.201 .121 Q0 .252 .201 .121',fill:'none',stroke:paper,'stroke-width':.034});
   g.onclick=()=>choose(r.id);
  });
  const scale=put(svg,'g',{transform:'translate(-10.46 18.61)',stroke:ink,'stroke-width':.048});
  put(scale,'path',{d:'M0 -.14V0H2V-.14',fill:'none'});
  put(svg,'text',{x:-8.17,y:18.74,fill:ink,'font-size':.398},'2 m');
  family.replaceChildren(...[...new Set(locs.map(key))].map(k=>new Option(k,k)));
 }
 function choose(id){
  const r=a.seats.find(n=>n.id===id)||a.seats.find(n=>n.id==='S-C8');
  id=r.id;
  if(selected&&id!==locate()){
   const u=id==='S-C8'?'C8':id;
   try{history.replaceState(null,'','#'+u)}catch(e){}
  }
  const down=zone(r);if(!selected||zone(selected)!==down)diagram(down);
  $('s').setAttribute('aria-pressed',String(down));$('c').setAttribute('aria-pressed',String(!down));
  if(!selected||key(selected)!==key(r)){
   family.value=key(r);
   const options=a.seats.filter(n=>key(n)===key(r));
   place.replaceChildren(...options.map(m=>new Option('第 '+m.n+' 座',m.id)));
  }
  place.value=r.id;
  selected=r;
  $('seat').textContent=seatName(r);$('block').textContent=pretty(r);
  $('lateral').textContent=(r.x<0?'向西 ':r.x>0?'向东 ':'')+fixed(Math.abs(r.x))+' m';
  $('depth').textContent=fixed(-r.y)+' m';
  $('height').textContent='+'+fixed(r.z-2.338)+' m';
  const last=svg.querySelector('[data-selection]');if(last)last.remove();
  const m=put(svg,'g',{transform:'translate('+r.x+' '+(-r.y)+')','data-selection':id,'pointer-events':'none'});
  put(m,'circle',{r:.42,stroke:paper,'stroke-width':.085,fill:violet});
  put(m,'circle',{r:.57,stroke:violet,'stroke-width':.052,fill:'none'});
  const top=r.y<-11?-1.39:1.4;
  put(m,'path',{d:'M0 '+.32*Math.sign(top)+'V'+top,stroke:violet,'stroke-width':.064});
  put(m,'rect',{x:-.857,y:top-.336,width:1.714,height:.672,fill:violet,rx:.085});
  put(m,'text',{x:0,y:top+.139,'text-anchor':'middle',fill:paper,'font-weight':660,'font-size':.393},seatName(r));
 }
 family.onchange=()=>choose(a.seats.find(r=>key(r)===family.value).id);
 place.onchange=()=>choose(place.value);
 $('s').onclick=$('go').onclick=()=>choose('S-C8');
 $('c').onclick=()=>choose('C-A8');
 function locateSeat(){
  const dest=locate();
  choose(dest);
  if(a.seats.some(r=>r.id===dest))$('gallery').scrollIntoView();
 }
 locateSeat();
 window.addEventListener('hashchange',locateSeat);
})();
