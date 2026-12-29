'use strict';
const stage=el('stage'),canvas=el('room'),gate=el('gate'),film=el('print');
const buttons=Array.from(document.querySelectorAll('[data-site]'));
const freeFull=()=>document.fullscreenElement||document.webkitFullscreenElement;
const sites=Object.keys(STOPS);
const motionReduced=matchMedia('(prefers-reduced-motion: reduce)');
let renderer,path,site='',ticket=0,loaded=false,started=false,comparing=false,timer=0;
let playing=false,guided=false,examining=false,expanded=false;
let refresh=0,refine=0,jitter=0,waiting=false,moving=false,stamp=0,mark=0,lastTime=0;
let reach=1,tilt=0,zoom=1,drawHint=1,frameCost=[],priorQuality=0,samples=0;
let flat=null,baked=null,roomDetails=null,options=null,bookmark='';
const keys=new Set(),touch=new Map();
let stickX=0,stickY=0,lift=0;
const icon=(node,name)=>node.querySelector('use').setAttribute('href','#s-'+name);
const press=(node,state)=>node.setAttribute('aria-pressed',String(state));
function show(msg){
 clearTimeout(timer);const note=el('cue');note.textContent=msg;
 note.classList.add('active');timer=setTimeout(()=>note.classList.remove('active'),2450);
}
function closeControls(){
 keys.clear();touch.clear();stickX=0;stickY=0;lift=0;el('stick').style.left='';el('stick').style.top='';stick();
}
function fail(e){
 loaded=false;closeControls();halt();el('loading').hidden=false;
 el('status').textContent=String(e.message||e);el('recovery').hidden=false;
 document.body.dataset.ready='error';console.error(e);
}
function recover(){if(loaded)canvas.focus({preventScroll:true});}
function focusMode(state){
 document.body.classList.toggle('clean',state);if(!state)el('ui').blur();flag(false);
}
function entries(select,items){
 select.replaceChildren(...items.map(([id,name])=>{
  const option=document.createElement('option');option.value=id;option.textContent=name;return option;
 }));
}
function readyState(){
 if(!path)return;
 const id=path.id,kind=path.kind,tab=kind==='camera',route=path.routes[path.route];
 const item=STOPS[site],house=sites.indexOf(site);
 // Several early proofs predate the final Blender lenses. Wait for
 // a matching pilot or finished plate to enable the split view there.
 options=HALLS.mode==='draft'&&[3002,3004,3006,3108,3204].includes(id)?null:roomDetails.plates.find(p=>p.id===id);
 const which=tab?item.order.indexOf(id):path.route;
 document.body.dataset.site=site;document.body.dataset.mode=kind;
 document.body.dataset.walk=tab?'no':'yes';
 for(let b of buttons)press(b,b.dataset.site===site||site==='Panel'&&b.dataset.site==='Circle');
 for(const [id,v]of [['walk','walk'],['fly','fly'],['photo','camera']])press(el(id),v===kind);
 el('trip').hidden=tab;el('camera').hidden=!tab;el('run').hidden=tab;
 el('run').setAttribute('aria-label',playing?'暂停漫游':'自动漫游');
 icon(el('run'),playing?'pause':'play');
 el('trip').value=path.route;el('camera').value=id;
 el('label').textContent=(tab?'摄影机 '+id:'路线 '+String(which+1).padStart(2,'0')+' / 04');
 el('title').textContent=item.name;
 el('chapter').textContent='UCL    /    '+item.cn+'      ·      '+(tab?item.views[id][0]:kind==='fly'?'自由飞行':guided?'沿线漫游':'自由步行');
 el('album').href='../../fronts/Details.html#'+(roomDetails.plates.some(p=>p.id===id)?id:item.camera);
 el('model').href='../../../index.html';
 el('studio').href='https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/download/v1.1.0/UCL-Studios.zip';
 el('about').textContent=item.name;
 el('scope').textContent=item.basis;
 el('explain').textContent=tab?item.views[id][1]:item.detail;
 el('note').textContent=item.label+'.blend　·　第 '+item.frame+' 帧。校园导览 '+roomDetails.routes.join('、')+' 对应这里的较早版本。';
 el('relight').hidden=house<2;
 el('swapText').textContent=site==='Panel'?'展开乐池':'换成座席';
 el('see').hidden=!tab||!options;
 el('format').textContent=tab?path.views[id].focal.toFixed(1)+' mm　 /　 '+(options?'可看同机位渲染':'仅三维机位'):'';
 el('format').hidden=!tab;
 el('manual').hidden=guided||tab;el('moving').hidden=tab||!guided;
 el('manual').innerHTML=kind==='fly'?'<strong>W A S D</strong> 移动　  <strong>Q E</strong> 升降　  拖动转头':'<strong>W A S D</strong> 移动　 拖动转头　 <strong>Shift</strong> 加速';
 document.querySelector('footer').dataset.playing=guided&&!tab?'yes':'no';
 el('plane').hidden=tab||kind==='fly';
 progress();
}
function progress(){
 if(!guided)return;
 const d=path.routes[path.route].dist.at(-1);
 el('metres').value=path.distance.toFixed(1)+' m';
 el('progress').value=String(1000*path.distance/d);
}
function markURL(){
 const anchor=path.kind==='camera'?String(path.id):site+'-'+(path.route+1);
 try{history.replaceState(null,'','#'+anchor);}catch{}
 bookmark=anchor;
}
function wipe(percent){
 el('screen').style.setProperty('--line',percent+'%');
}
function comparison(state){
 comparing=state&&!!options&&path.kind==='camera';
 el('screen').hidden=!comparing;el('printnote').hidden=!comparing;el('viewnote').hidden=!comparing;
 press(el('see'),comparing);
 if(comparing){
  const n=options;film.src=new URL('../../fronts/'+n.image,location.href).href;
  el('wipe').value='50';wipe(50);
  el('printnote').textContent='Cycles '+(Math.max(n.w,n.h)<2500?'试样':'原图')+'　'+n.w+' × '+n.h;
 }else film.removeAttribute('src');
}
function halt(){
 playing=false;if(path)path.auto=false;
}
function beginRoute(id){
 comparison(false);halt();guided=false;path.landing(Number(id));zoom=1;flat=null;expanded=false;
 el('plane').setAttribute('aria-expanded','false');
 readyState();markURL();flag(false);
}
function beginGate(id,keep=false){
 const sticky=keep&&comparing;
 comparison(false);halt();guided=false;
 path.gate(Number(id));zoom=1;readyState();markURL();flag(false);
 if(sticky&&options)comparison(true);
}
function availableRoom(room,k){
 const state=STOPS[room];
 if(!state||!state.order.includes(k))return state?.camera;
 return k;
}
function home(){
 if(!loaded)return;
 if(path.kind==='camera')beginGate(path.id);
 else beginRoute(path.route);
}
function movingCamera(){
 if(path.kind==='fly')return;
 const was=path.kind==='camera';
 path.kind='fly';comparison(false);halt();guided=false;readyState();markURL();
 if(was)show('已离开固定机位。Q 和 E 可以改变高度。');
 flag(false);
}
function walking(){
 if(path.kind==='walk')return;
 const point=path.stepIn();comparison(false);halt();guided=false;
 if(!point){beginRoute(path.route);show('这个机位悬在空中，已回到步行起点。');return;}
 flat=null;readyState();markURL();flag(false);
}
function startPause(){
 if(!loaded)return;
 if(path.kind==='camera'){if(options)comparison(!comparing);return;}
 if(playing){halt();readyState();flag(false);return;}
 if(!guided||path.distance>=path.routes[path.route].dist.at(-1)-.001)path.landing(path.route);
 guided=true;playing=true;path.auto=true;lastTime=performance.now();markURL();readyState();flag(true);
}
function takeControl(){
 if(path.kind==='camera')movingCamera();
 if(playing||guided){halt();guided=false;readyState();}
}
function advanceBy(n){
 const s=STOPS[site];
 if(path.kind==='camera')beginGate(s.order[(s.order.indexOf(path.id)+s.order.length+n)%s.order.length],true);
 else beginRoute((path.route+n+path.routes.length)%path.routes.length);
}
function anchor(){
 let label=location.hash.slice(1);try{label=decodeURIComponent(label);}catch{}let key=sites.find(s=>STOPS[s].order.includes(Number(label)));
 if(key)return {key,photo:Number(label)};
 const travel=here17(label);if(travel)return travel;
 const p=label.split('-');key=sites.includes(p[0])?p[0]:sites[0];
 return {key,index:clamp(Number.parseInt(p[1],10)||1,1,4)-1};
}
async function openArea({key,index=0,photo=null,transfer=null},keep=null){
 const sign=++ticket;
 if(!Object.hasOwn(STOPS,key))return;
 closeControls();comparison(false);halt();clearTimeout(refine);flat=null;
 loaded=false;started=false;document.body.dataset.ready='loading';document.body.dataset.walk='no';
 el('loading').hidden=false;el('recovery').hidden=true;
 const message=txt=>{if(sign===ticket)el('status').textContent=txt;};
 const chosen=STOPS[key];
 document.title=chosen.name+' · Open House';
 for(let b of buttons)press(b,b.dataset.site===key||key==='Panel'&&b.dataset.site==='Circle');
 try{
  if(!renderer)renderer=new WindowLight(canvas);
  path=null;
  const data=await renderer.open(key,message);
  if(sign!==ticket||!data)return;
  site=key;roomDetails=HALLS.sets.find(q=>q.code===key);
  if(!roomDetails)throw Error('机位图册未找到。');
  path=new Footpath(data);message('正在打开 '+chosen.cn+'…');
  entries(el('trip'),chosen.trips.map((t,k)=>[k,t]));
  entries(el('camera'),chosen.order.map(k=>[k,chosen.views[k][0]]));
  loaded=true;frameCost=[];drawHint=1;
  beginRoute(index);
  if(transfer)enter17(transfer);
  else if(photo)beginGate(availableRoom(site,photo));
  else if(keep){
   const {origin,yaw,pitch,kind,oldZoom}=keep;
   path.pos=origin;path.yaw=yaw;path.pitch=pitch;zoom=oldZoom;
   path.kind='fly';
   if(kind==='walk'){
    const closest=path.closest(origin,.062);
    if(closest){
     path.kind='walk';path.foot=closest.pos;path.level=closest.level;
     path.pos=[origin[0],origin[1],closest.pos[2]+1.575];
     if(path.floorAt(origin[0],origin[1],path.foot[2])===null)path.pos=plus(path.foot,[0,0,1.575]);
     else path.foot=[origin[0],origin[1],closest.pos[2]];
    }else show('原处的地面高度变了。暂时保留飞行视角，选步行即可落地。');
   }
   readyState();flag(false);
  }
  recover();
 }catch(e){if(sign===ticket)fail(e);}
}
function swap(){
 if(!loaded||!['Panel','Circle'].includes(site))return;
 const key=site==='Panel'?'Circle':'Panel',index=path.route;
 if(path.kind==='camera'){
  const pair={3209:3303,3303:3209,3202:3302,3302:3202};
  if(pair[path.id]){openArea({key,index,photo:pair[path.id]});return;}
 }
 openArea({key,index},{origin:path.pos.slice(),yaw:path.yaw,pitch:path.pitch,kind:path.kind,oldZoom:zoom});
}

// Rebuild the tiny plan on changing galleries. The route and cursor are
// in the same grid; stacked galleries are distinguished by local height.
function plotPlan(){
 if(!path||path.kind!=='walk'||document.body.classList.contains('clean'))return;
 const view=el('plan'),ctx=view.getContext('2d'),r=path;
 const [x,y,z]=path.foot;
 const center=[(x-r.x)/r.s,(y-r.y)/r.s];
 const low=Math.round((z+.12)/2);
 if(!flat||flat.level!==r.level||flat.low!==low){
  const pane=document.createElement('canvas');pane.width=r.w;pane.height=r.h;
  const p=pane.getContext('2d'),img=p.createImageData(r.w,r.h),a=r.cells;
  const uu=img.data;
  for(let j=0;j<a.length;j+=4){
   if(a[j+3]!==r.level)continue;
   let w=Math.abs(a[j+2]*.001-low*2);
   const i=(a[j+1]*r.w+a[j])*4;
   const light=w<1.5?145:w<2.4?103:37;
   if(uu[i+3]>light)continue;
   uu[i]=205;uu[i+1]=221;uu[i+2]=208;uu[i+3]=light;
  }
  p.putImageData(img,0,0);flat={level:r.level,low,pane};
 }
 const m=384/((expanded?34:15.75)/r.s);
 ctx.clearRect(0,0,384,384);ctx.save();ctx.translate(192,192);ctx.scale(m,-m);
 ctx.translate(-center[0],-center[1]);ctx.drawImage(flat.pane,0,0);
 const route=r.routes[r.route];ctx.lineCap='round';
 if(route.floor===r.level){
  ctx.beginPath();
  for(const p of route.trace)ctx.lineTo(p[0]+.5,p[1]+.5);
  ctx.lineWidth=5.3/m;ctx.strokeStyle='#ebca83';ctx.stroke();
  const end=route.trace.at(-1);
  ctx.beginPath();ctx.arc(end[0]+.5,end[1]+.5,8/m,0,tau);ctx.fillStyle='#ebca83';ctx.fill();
 }
 ctx.restore();ctx.save();ctx.translate(192,192);ctx.rotate(-r.yaw);
 const grd=ctx.createRadialGradient(0,0,20,0,0,126);grd.addColorStop(0,'#f6ecc577');grd.addColorStop(1,'#f3edce00');
 ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,126,-.63,.63);ctx.closePath();ctx.fillStyle=grd;ctx.fill();
 ctx.beginPath();ctx.moveTo(28,0);ctx.lineTo(-17,-16);ctx.lineTo(-10,0);ctx.lineTo(-17,16);ctx.closePath();
 ctx.fillStyle='#fff';ctx.strokeStyle='#184437';ctx.lineWidth=3;ctx.fill();ctx.stroke();
 ctx.restore();
}
function dimensions(){
 const w=stage.clientWidth,h=stage.clientHeight;
 if(path.kind==='camera'){
  const [iw,ih]=path.views[path.id].size;
  const ratio=Math.min(w/iw,h/ih),a=Math.round(iw*ratio),b=Math.round(ih*ratio);
  gate.style.width=a+'px';gate.style.height=b+'px';return [a,b];
 }
 gate.style.width='100%';gate.style.height='100%';
 return [w,h];
}
function flag(active){
 if(!loaded||document.hidden)return;
 if(active){mark=performance.now();moving=true;}
 else if(!playing&&!keys.size&&!stickX&&!stickY){moving=false;mark=-1;}
 jitter=0;waiting=true;clearTimeout(refine);
 if(!refresh)refresh=requestAnimationFrame(paint);
}
// A native WebKit snapshot of an occluded window has no animation clock.
// An explicit still uses the same camera, floor, mesh and WebGL draw calls.
function paint(t,still=false){
 if(still){
  cancelAnimationFrame(refresh);clearTimeout(refine);
  jitter=0;waiting=true;
 }
 refresh=0;
 if(!loaded||(document.hidden&&!still))return;
 const now=performance.now();
 const dt=clamp((now-(lastTime||now-16.7))*.001,.0001,.112);
 lastTime=now;
 const id=path.id,quality=el('quality').value,low=quality==='low',fine=quality==='fine';
 const interval=Math.max(0,now-stamp);stamp=now;
 if(moving&&interval>=3&&interval<217){
  frameCost.push(interval);if(frameCost.length>30)frameCost.shift();
  if(frameCost.length>=13){
   const sum=frameCost.reduce((a,b)=>a+b,0)/frameCost.length;
   if(sum>34&&drawHint>.63){drawHint=Math.max(.63,drawHint-.17);frameCost=[];}
   else if(sum<18&&drawHint<.99){drawHint=Math.min(1,drawHint+.12);frameCost=[];}
  }
 }
 const held=n=>keys.has(n)?1:0;
 const arrows=held('ArrowRight')-held('ArrowLeft');
 if(arrows)path.yaw-=1.52*arrows*dt;
 let changed=false;
 if(playing){
  const vx=held('ShiftLeft')||held('ShiftRight')?3.8:1.43;
  path.position(path.distance+dt*vx);
  if(path.distance>=path.routes[path.route].dist.at(-1)-.0001){
   halt();readyState();
  }else{changed=true;progress();}
 }else if(path.kind!=='camera'){
  const speed=(held('ShiftLeft')||held('ShiftRight')?5.72:2.35)*(path.kind==='fly'?1.18:1);
  const vertical=held('KeyW')+held('ArrowUp')-held('KeyS')-held('ArrowDown')+stickY;
  const horizontal=held('KeyD')-held('KeyA')+stickX;
  const up=held('KeyE')-held('KeyQ')+lift;
  if(vertical||horizontal||up){
   const amount=dt*speed/Math.max(Math.hypot(vertical,horizontal),1);
   path.advance(horizontal*amount,vertical*amount,up*dt*speed);changed=true;
  }
  if(path.kind==='walk'&&path.follow(dt))changed=true;
 }
 if(changed||arrows){
  moving=true;mark=now;jitter=0;waiting=true;clearTimeout(refine);
 }
 if(moving&&now-mark>148){moving=false;jitter=0;waiting=true;}
 const active=playing||moving;
 const [a,b]=dimensions();if(a<=1||b<=1)return;
 // Settle to the full image independently of the walking resolution.
 // Refine static edges using distinct projection samples on the mesh.
 const dpr=Math.min(devicePixelRatio||1,2.4);
 const desired=active?(fine?1610:low?900:1330)*drawHint:(fine?3072:low?1440:2260);
 const cap=active?(fine?1380000:low?445000:932000)*drawHint*drawHint:(fine?4900000:low?1020000:2840000);
 const ratio=Math.min(dpr*(active?1:1.175),desired/Math.max(a,b),Math.sqrt(cap/a/b));
 const w=Math.max(2,Math.round(a*ratio)),h=Math.max(2,Math.round(b*ratio));
 const lens=clamp(60+(1-Math.min(a/b,1))*29,54,79)*rad/zoom;
 const v=path.view(w,h,lens);
 const end=low?1:fine?7:5;
 try{
  if(waiting||active||jitter<end){
   if(active||waiting||renderer.w!==w||renderer.h!==h)jitter=0;
   renderer.motion=!low&&(fine||drawHint>.65);
   renderer.render(v,w,h,active,jitter);
   waiting=false;jitter++;samples++;
   if(!started){
    document.body.dataset.ready='yes';el('loading').hidden=true;started=true;
   }
   plotPlan();
  }
 }catch(e){fail(e);return;}
 if(still)return;
 if(active){
  if(playing||changed||arrows)refresh=requestAnimationFrame(paint);
  else refine=setTimeout(()=>{refresh=requestAnimationFrame(paint);},165);
 }else if(jitter<end){
  // Give inputs priority over the five still samples.
  refine=setTimeout(()=>{refresh=requestAnimationFrame(paint);},jitter===1?66:15);
 }
}

function bind(id,fn){
 el(id).addEventListener('click',()=>{if(loaded){fn();recover();}});
}
for(const b of buttons)b.addEventListener('click',()=>{
 let key=b.dataset.site;
 if(key===site&&loaded){beginRoute(0);recover();}else openArea({key});
});
function toggleFlight(){
 if(path.kind==='fly')walking();else movingCamera();
}
function selectPhoto(){
 if(path.kind==='camera')walking();
 else{
  let id=path.routes[path.route].camera;
  beginGate(availableRoom(site,id));
 }
}
bind('photo',selectPhoto);bind('walk',walking);bind('fly',movingCamera);
bind('see',()=>comparison(!comparing));bind('relight',swap);
bind('run',startPause);bind('return',home);
bind('before',()=>advanceBy(-1));bind('next',()=>advanceBy(1));
bind('plane',()=>{expanded=!expanded;el('plane').setAttribute('aria-expanded',String(expanded));plotPlan();});
bind('clean',()=>focusMode(true));bind('ui',()=>focusMode(false));
bind('wide',async()=>{
 try{
  if(freeFull())await (document.exitFullscreen?document.exitFullscreen():document.webkitExitFullscreen());
  else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen();
  else if(document.documentElement.webkitRequestFullscreen)document.documentElement.webkitRequestFullscreen();
  else focusMode(true);
 }catch{focusMode(true);}
});
el('help').onclick=()=>{
 if(!loaded)return;
 closeControls();halt();readyState();el('guide').showModal();
};
el('guide').onclose=()=>{recover();flag(false);};
el('guide').onclick=e=>{if(e.target===el('guide'))el('guide').close();};
el('trip').onchange=e=>{if(loaded){beginRoute(Number(e.target.value));recover();}};
el('camera').onchange=e=>{if(loaded){beginGate(Number(e.target.value),true);recover();}};
el('quality').onchange=()=>{drawHint=1;frameCost=[];flag(false);recover();};
film.onerror=()=>{if(comparing){comparison(false);show('缺少这个角度的图，将继续显示三维场景。');}};
el('wipe').oninput=e=>wipe(Number(e.target.value));
el('progress').oninput=e=>{
 if(!loaded)return;halt();guided=true;
 path.position(path.routes[path.route].dist.at(-1)*Number(e.target.value)*.001);readyState();flag(true);
};
function turn(dx,dy){
 path.yaw-=dx*.0036/zoom;
 path.pitch=clamp(path.pitch+dy*.0036/zoom,-Math.PI*.494,Math.PI*.494);
}
function stick(){
 const s=el('stick');s.firstElementChild.style.transform='translate('+stickX*33+'px,'+(-stickY*33)+'px)';
 if(!stickX&&!stickY)s.style.display='';
}
function readStick(e,t){
 const dx=e.clientX-t.x,dy=t.y-e.clientY;
 const length=Math.hypot(dx,dy),turn=Math.min(1.35,Math.max(0,length-6)/43)/Math.max(1,length);
 stickX=dx*turn;stickY=dy*turn;stick();
}
function pinch(){
 const values=[...touch.values()].filter(x=>!x.stick);
 if(values.length<2)return null;
 return Math.hypot(values[0].x-values[1].x,values[0].y-values[1].y);
}
canvas.addEventListener('pointerdown',e=>{
 if(!loaded||e.button!==0)return;
 if(path.kind==='camera'&&comparing)return;
 const b=canvas.getBoundingClientRect();
 const start=e.pointerType!=='mouse'&&path.kind!=='camera'&&e.clientX-b.left<.38*b.width&&e.clientY-b.top>.5*b.height&&![...touch.values()].some(v=>v.stick);
 canvas.setPointerCapture(e.pointerId);
 const pt={x:e.clientX,y:e.clientY,stick:start};touch.set(e.pointerId,pt);
 if(start){
  takeControl();
  let pad=el('stick');pad.style.display='block';pad.style.left=(pt.x-b.left-53)+'px';pad.style.top=(pt.y-b.top-53)+'px';
 }
});
canvas.addEventListener('pointermove',e=>{
 const point=touch.get(e.pointerId);if(!point||!loaded)return;
 if(point.stick){readStick(e,point);flag(true);return;}
 const old=pinch(),dx=e.clientX-point.x,dy=e.clientY-point.y;
 if(!dx&&!dy)return;
 if(path.kind==='camera'&&Math.abs(dx)+Math.abs(dy)<3)return;
 takeControl();point.x=e.clientX;point.y=e.clientY;
 const span=pinch();
 if(span&&old){zoom=clamp(zoom*span/old,.84,2.3);}
 else turn(dx,dy);
 flag(true);
});
function endPointer(e){
 const p=touch.get(e.pointerId);touch.delete(e.pointerId);
 if(p?.stick){
  stickX=0;stickY=0;el('stick').style.left='';el('stick').style.top='';stick();flag(true);
 }
}
for(const name of ['pointerup','lostpointercapture','pointercancel'])canvas.addEventListener(name,endPointer);
canvas.addEventListener('wheel',e=>{
 if(!loaded||path.kind==='camera')return;
 e.preventDefault();zoom=clamp(zoom*Math.exp(-e.deltaY*(e.deltaMode?.033:.0013)),.84,2.3);flag(true);
},{passive:false});
canvas.addEventListener('dblclick',()=>{if(loaded&&path.kind!=='camera'){zoom=1;flag(false);}});
window.addEventListener('keydown',e=>{
 if(!loaded||e.metaKey||e.ctrlKey||e.altKey||el('guide').open)return;
 if(e.code==='Escape'){
  closeControls();halt();readyState();
  if(comparing)comparison(false);if(document.body.classList.contains('clean'))focusMode(false);return;
 }
 if(e.target.matches('select,input,button,a'))return;
 if(['KeyW','KeyS','KeyA','KeyD','KeyQ','KeyE','ArrowUp','ArrowLeft','ArrowRight','ArrowDown','ShiftLeft','ShiftRight'].includes(e.code)){
  e.preventDefault();
  if(!/^Shift/.test(e.code))takeControl();
  if(!keys.has(e.code)){keys.add(e.code);if(keys.size===1)lastTime=performance.now();flag(true);}
  return;
 }
 if(e.repeat)return;
 const commands={
  Space:startPause,KeyR:home,KeyT:swap,KeyH:()=>focusMode(!document.body.classList.contains('clean')),
  KeyF:toggleFlight,KeyC:selectPhoto,KeyM:()=>el('plane').click(),KeyG:()=>el('help').click(),
  BracketLeft:()=>advanceBy(-1),BracketRight:()=>advanceBy(1)
 };
 if(commands[e.code]){e.preventDefault();commands[e.code]();}
 else if(/^Digit[1-4]$/.test(e.code)){e.preventDefault();openArea({key:sites[Number(e.code.at(-1))-1]});}
});
window.addEventListener('keyup',e=>{if(keys.delete(e.code))flag(true);});
window.addEventListener('blur',()=>{closeControls();if(loaded){halt();readyState();flag(false);}});
document.addEventListener('visibilitychange',()=>{
 closeControls();cancelAnimationFrame(refresh);refresh=0;clearTimeout(refine);
 if(loaded){halt();readyState();if(!document.hidden)flag(false);}
});
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail(Error('图形上下文已断开。恢复后将重开当前位置。'));});
canvas.addEventListener('webglcontextrestored',()=>{renderer=null;openArea(anchor());});
window.addEventListener('hashchange',()=>{
 if(bookmark===location.hash.slice(1))return;
 const next=anchor();
 if(next.key===site&&loaded){if(next.transfer)enter17(next.transfer);else if(next.photo)beginGate(next.photo);else beginRoute(next.index);}
 else openArea(next);
});
new ResizeObserver(()=>flag(false)).observe(stage);
openArea(anchor());
