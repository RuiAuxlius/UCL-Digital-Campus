"use strict";
(()=>{
const $=q=>document.querySelector(q),all=q=>[...document.querySelectorAll(q)];
const {framePose,curve,concert,locate,Orbit,clamp,norm,sub}=BT;
const board=$(".canvas"),canvas=$("#stage"),scoreTrack=$("#music"),film=$("#film"),lift=$("#lift"),menu=$("#camera"),automatic=$("#follow"),meta=window.PIT_META;
const cinema=$("#cinema"),switchFilm=$("#switchFilm"),hints=$("#gestures");
const originalHint=hints.innerHTML;
let music=scoreTrack,screen=false;
const set=(q,s)=>{if($(q).textContent!==s)$(q).textContent=s};
function failure(e){
 console.error(e);
 $(".loading").hidden=false;$("#fallback").hidden=false;
 set("#loading",String(e).includes("WebGL 2")?"当前浏览器没有启动 WebGL 2。可以先看影片或打开工程。":"无法装入乐池。请确认 stage 文件夹完整。");
 music.pause();
}
if(!meta||!window.PIT_DATA){failure(Error("Missing theatre or motion file"));return}
const viewLabels={2051:"钢琴旁",2053:"黄铜与乌木",2055:"舞台的琴键",2056:"从观众席右侧看钢琴",
 2080:"舞台与乐池",2081:"坐进乐队席",2082:"指挥台",2083:"乐池开口",2084:"乐池的电子键盘",2085:"乐队席",2086:"铜管与木管",
 2087:"台唇之下",2088:"从观众席看",2089:"两页乐谱",2090:"弦乐",2091:"右侧楼梯",2092:"面向观众",2093:"吉他",
 2094:"换场平台",2095:"鼓组的铜镲"};
const scenes=["前排就座","空池换场","乐队入位"];
const notes=[
 "台口前方的 A、B 两排共有 48 个可拆位置。此时第二平台与观众席处于同一高度。",
 "前两排撤去，空平台下降到乐池标高。选「剖面」查看高度，拖动下降量可以停在两端之间。",
 "升降台已到下止点。打开「乐池内」看看台唇下的鼓组和谱架，或换到 2084 坐在电子键盘旁。"];
const editor=["开场","换场","升降台","空池","乐队入位","松香","气息","备用琴","弧形铜镲","琴边","两页谱","琴键的支点","半明半暗"];
const views=new Map(meta.views.map(v=>[String(v.cam),v]));
const S=meta.stage;
views.set("cut",framePose([-12.64,70.27,5.39],[S.axisX,72.51,2.52],34));
views.set("plan",framePose([S.axisX,72.,20.82],[S.axisX,72.01,1.89],33.4,[0,1,0]));
const max=meta.motion.frames,fps=meta.motion.fps;
let engine,viewId="2080",orbit=null,pose=views.get(viewId),frame=420,last=0,lastMotion=0,raf=0,manual=false,fired=false,following=false,msgTimer=0,settle=0,report=false,quality=1,ema=42,hover=false;
const pointers=new Map();
const t0=()=>performance.now();
const icon=n=>'<svg><use href="#'+n+'"/></svg>';
function message(t,duration=1900){clearTimeout(msgTimer);set("#message",t);if(duration>0)msgTimer=setTimeout(()=>set("#message",""),duration)}
function time(t){return String(Math.floor(t/60)).padStart(2,"0")+":"+String(Math.floor(t%60)).padStart(2,"0")}
function movement(f){
 frame=clamp(f,1,max);
 if(following){
  let c=concert(meta,frame);pose=c.view;lastMotion=c.i;
  if(menu.value!=="score")menu.value="score"
 }
}
// One active clock. The inactive player is paused, the 3D view stops
// drawing while watching Cycles, and the film is fetched only on request.
function syncTime(){
 const at=Math.max(0,Math.min((max-.5)/fps,(frame-1+(screen ? .21 : 0))/fps));
 if(music.readyState)music.currentTime=at;
 else music.addEventListener("loadedmetadata",function ready(){
   if(this===music&&this.paused)syncTime()
 },{once:true});
}
function setScreen(on,autoplay=true){
 if(on===screen||(on&&switchFilm.hidden))return;
 const outgoing=music,run=!music.paused&&!music.ended;
 if(run)movement(1+music.currentTime*fps);
 outgoing.pause();
 const wasMuted=outgoing.muted;
 screen=on;music=on?cinema:scoreTrack;
 if(on&&!cinema.getAttribute("src")){
  cinema.src="../video/Before%20the%20Call.mp4";cinema.preload="auto";cinema.load()
 }
 music.muted=wasMuted;cinema.hidden=!on;
 automatic.disabled=on;
 board.classList.toggle("show-reel",on);
 switchFilm.setAttribute("aria-pressed",String(on));
 switchFilm.textContent=on?"回到三维":"看成片";
 hints.innerHTML=on?"<span>C</span> 切回三维　 <span>←　→</span> 逐帧　 <span>点击画面</span> 播放或暂停":originalHint;
 // Until the first Play or explicit seek, retain the opening view's
 // position. The first press of Play still begins at the head of the film.
 if(!on&&following)movement(frame);
 syncTime();live();invalidate();markView();
 if(run&&autoplay){
  if(!music.readyState)music.currentTime=(frame-1)/fps;
  music.play().catch(()=>message("按播放键从当前位置继续。"))
 }
}
function cue(f){
 music.pause();fired=true;movement(f);
 syncTime();
 invalidate()
}
function take(){
 following=false;automatic.checked=false;manual=true;
 if(!orbit){orbit=new Orbit(pose);menu.value="free";markView()}
}
function choose(id,stay=false){
 if(screen)setScreen(false);
 if(id==="score"){automatic.checked=true;following=true;orbit=null;movement(frame);markView();invalidate();return}
 if(id==="free"){take();invalidate();return}
 if(!views.has(id))return;
 viewId=id;orbit=null;following=false;
 pose=views.get(id);
 if(!stay){automatic.checked=false;manual=true}
 menu.value=id;markView();invalidate()
}
function markView(){
 all(".quick button").forEach(b=>b.setAttribute("aria-pressed",!screen&&!orbit&&!following&&b.dataset.view===viewId));
}
function phaseButton(f){
 if(screen){cue(f);return}
 let prev=following||orbit===null&&!["plan","cut"].includes(viewId);
 if(prev)choose("2080",true);
 following=false;
 if(f<361&&["2084","2085","2086","2090","2093"].includes(viewId))choose("2080",true);
 cue(f)
}
function live(){
 $("#go").innerHTML=icon(music.paused?"play":"pause");
 $("#go").setAttribute("aria-label",music.paused?(fired?"继续播放":"从头播放配乐"):"暂停");
}
function toggle(){
 if(!music.paused){music.pause();return}
 if(!fired||frame>=max)movement(1);
 fired=true;
 if(automatic.checked){orbit=null;following=true;markView()}
 music.currentTime=(frame-1)/fps;
 music.play().catch(()=>message("无法播放，请确认配乐与页面的相对位置。",4700))
}
function updateInfo(q){
 const {phase,z,f}=q;
 let dip=clamp(S.stroke-z,0,S.stroke);
 set("#cueTitle",following?String(lastMotion+1).padStart(2,"0")+" / "+editor[lastMotion]:scenes[phase]);
 set("#about",notes[phase]);
 set("#seats",String(meta.states[phase].audience));set("#band",String(meta.states[phase].players));
 $("#depth").innerHTML=dip.toFixed(3)+' <span>m</span>';
 lift.value=Math.round(dip*1000);lift.style.setProperty("--frac",dip/S.stroke*100+"%");
 all(".chapters button").forEach((b,k)=>b.setAttribute("aria-pressed",k===phase));
 film.value=Math.round(f);
 const value=(f-1)/(max-1);
 $("#cursor").style.left=100*value+"%";
 $("#played").setAttribute("width",value*1008);
 set("#now",time(f>=max?42:(f-1)/fps));
}
function ruler(m,q,cut){
 let g=$("#gauges");g.replaceChildren();
 let w=board.clientWidth,h=board.clientHeight;
 if(!cut||orbit)return;
 g.setAttribute("viewBox","0 0 "+w+" "+h);
 const mark=(a,b,word,off)=>{
  let p=locate(m,a,w,h),r=locate(m,b,w,h);
  if(!p.every(Number.isFinite)||!r.every(Number.isFinite)||p[3]<=0||r[3]<=0)return;
  const fmt=v=>v.toFixed(1),x=(p[0]+r[0])/2,y=(p[1]+r[1])/2;
  const tx=clamp(x+off,51,w-51),ty=clamp(y,40,h-21);
  let d="M"+fmt(p[0]-6)+" "+fmt(p[1])+"h12m-6 0L"+fmt(r[0])+" "+fmt(r[1])+"m-6 0h12M"+fmt(x)+" "+fmt(y)+"H"+fmt(tx);
  g.insertAdjacentHTML("beforeend",'<path d="'+d+'"/><rect x="'+fmt(tx-42)+'" y="'+fmt(ty-12)+'" width="84" height="24" rx="3"/><text x="'+fmt(tx)+'" y="'+fmt(ty+4)+'" text-anchor="middle">'+word+'</text>')
 };
 let drop=clamp(S.stroke-q.z,0,S.stroke);
 let y=70.204;
 if(drop>.07)mark([S.axisX,y,S.audienceZ],[S.axisX,y,S.pitZ+q.z],drop.toFixed(3)+" m",-70);
 mark([S.axisX,73.06,S.stageZ],[S.axisX,73.06,S.pitZ+q.z],(S.stageZ-S.pitZ-q.z).toFixed(3)+" m",70)
}
function show(now){
 try{
  raf=0;
  if(!engine&&!screen)return;
  const run=!music.paused&&!music.ended;
  const motion=run||pointers.size||hover;
  if(run)movement(1+music.currentTime*fps);
  if(screen){
   updateInfo(BT.plan(meta,Math.floor(frame+1e-6)));
   if(run)invalidate();
   return
  }
  if(!following&&orbit)pose=orbit.pose();
  if(run&&last){
   let ms=now-last;
   if(ms<400){ema=.85*ema+.15*ms;if(ema>74)quality=Math.max(.48,quality*.946);else if(ema<35)quality=Math.min(1,quality*1.014)}
  }
  last=run?now:0;
  let points=motion?1390000*quality*quality:2960000;
  let dpr=Math.min(window.devicePixelRatio||1.0,2.18),w=board.clientWidth,h=board.clientHeight;
  if(!w||!h)return;
  const scale=Math.min(dpr,Math.sqrt(points/(w*h)));
  const px=Math.max(16,Math.round(w*scale)),py=Math.max(16,Math.round(h*scale));
  engine.size(px,py);
  const cut=!following&&viewId==="cut",plan=!following&&viewId==="plan";
  const {clip,state}=engine.display(pose,frame,cut?[1,0,0,-S.axisX]:plan?[0,0,-1,8.2]:null,cut ? .62 : plan ? .34 : .31,1,cut?2:plan?1:0);
  updateInfo(state);ruler(clip,state,cut);
  if(!report){$(".loading").hidden=true;report=true;document.body.dataset.ready="1"}
  if(run)invalidate()
 }catch(e){failure(e)}
}
function invalidate(){if(!raf)raf=requestAnimationFrame(show)}
function init(){
 menu.replaceChildren();
 [['score','影片镜头'],['free','自由观察'],['cut','乐池剖面'],['plan','俯视图']].forEach(([v,s])=>menu.add(new Option(s,v)));
 [...views.values()].filter(q=>q.cam).sort((a,b)=>a.cam-b.cam).forEach(v=>menu.add(new Option(v.cam+"　"+(viewLabels[v.cam]||v.name),v.cam)));
 let score='<defs><g id="hits">';
 for(let k=0;k<14;k++)score+='<rect x="'+(k*72)+'" y="0" width="1" height="62" opacity=".34"/>';
 let ends=meta.motion.attacks;
 let lo=Math.min(...ends.map(k=>k.midi)),hi=Math.max(...ends.map(k=>k.midi));
 for(let k of ends){
  let y=6+39*(hi-k.midi)/Math.max(1,hi-lo);
  let x=k.frame-1;
  score+='<rect x="'+x+'" y="'+y+'" width="2.7" height="10" rx="1.2"/>';
  score+='<rect x="'+(x+2)+'" y="'+(y+3)+'" height="3" width="11" opacity=".38"/>'
 }
 score+='</g><clipPath id="limit"><rect id="played" width="0" height="62"/></clipPath></defs>';
 $("#events").innerHTML=score+'<use href="#hits" fill="#839397"/><use href="#hits" fill="#e1b27a" clip-path="url(#limit)"/>';
 all("[data-view]").forEach(b=>b.onclick=()=>choose(b.dataset.view));
 all("[data-cue]").forEach(b=>b.onclick=()=>phaseButton(+b.dataset.cue));
 menu.onchange=()=>choose(menu.value);
 $("#reset").onclick=()=>{if(following)choose("2080");else choose(viewId)};
 $("#full").onclick=()=>{let expanded=$("#console").classList.toggle("wide");$("#full").setAttribute("aria-label",expanded?"收起视图":"放大视图");invalidate()};
 $("#volume").onclick=()=>{music.muted=!music.muted;$("#volume").innerHTML=icon(music.muted?"silent":"sound");$("#volume").setAttribute("aria-label",music.muted?"开启声音":"静音")};
 $("#go").onclick=toggle;
 $("#rewind").onclick=()=>{if(automatic.checked){following=true;orbit=null;markView()}cue(1)};
 film.oninput=()=>{if(automatic.checked){following=true;orbit=null;markView()}cue(+film.value)};
 lift.oninput=()=>{
   if(screen)setScreen(false,false);
  if(following){choose("2080")}
   automatic.checked=false;following=false;
   let x=S.stroke-(+lift.value)/1000;
   let a=121,b=312;
   for(let k=0;k<20;k++){let mid=(a+b)*.5;if(curve(meta.motion.lift,mid)>x)a=mid;else b=mid}
   cue((a+b)/2)
 };
 automatic.onchange=()=>{
  if(automatic.checked){following=true;orbit=null;movement(frame)}
  else{following=false;take()}
  markView();invalidate()
 };
 for(const media of [scoreTrack,cinema]){
  media.addEventListener("play",()=>{if(media!==music){media.pause();return}live();invalidate()});
  media.addEventListener("pause",()=>{live();invalidate()});
  media.onended=()=>{if(media===music){movement(max);invalidate()}}
 }
 cinema.onerror=()=>{if(screen){setScreen(false,false);message("无法解码影片，已回到三维。可用本机播放器打开 MP4。",4800)}};
 cinema.onclick=toggle;
 switchFilm.onclick=()=>{setScreen(!screen);board.focus({preventScroll:true})};
 $("#help").onclick=()=>{music.pause();$("#info").showModal()};$("#close").onclick=()=>$("#info").close();
 board.addEventListener("pointerdown",e=>{
  if(screen||e.target.closest("button"))return;
  board.focus({preventScroll:true});board.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,[e.clientX,e.clientY])
 });
 board.addEventListener("contextmenu",e=>e.preventDefault());
 board.addEventListener("pointermove",e=>{
  if(!pointers.has(e.pointerId))return;
  const old=pointers.get(e.pointerId),w=board.clientWidth,newP=[e.clientX,e.clientY];
  if(Math.abs(old[0]-newP[0])+Math.abs(old[1]-newP[1])<.4)return;
  take();
  if(pointers.size===1)orbit.move((newP[0]-old[0])/w,(newP[1]-old[1])/w,e.shiftKey||e.buttons===2);
  else{
   let other=[...pointers.keys()].find(id=>id!==e.pointerId),p=pointers.get(other);
   const d=a=>Math.max(2,Math.hypot(p[0]-a[0],p[1]-a[1]));
   orbit.zoom(Math.log(d(old)/d(newP)))
  }
  pointers.set(e.pointerId,newP);invalidate()
 });
 board.addEventListener("lostpointercapture",e=>{pointers.delete(e.pointerId);invalidate()});
 board.addEventListener("wheel",e=>{
   if(screen)return;
   e.preventDefault();take();orbit.zoom(clamp(e.deltaY*(e.deltaMode===1 ? .032:.0017),-.21,.21));
   hover=true;clearTimeout(settle);settle=setTimeout(()=>{hover=false;invalidate()},210);invalidate()
 },{passive:false});
 window.addEventListener("keydown",e=>{
  if($("#info").open)return;
  if(e.key==="Escape"){$("#console").classList.remove("wide");invalidate();return}
  if(e.target.matches("button,input,select,a"))return;
  if(e.code==="KeyC"&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.repeat){e.preventDefault();setScreen(!screen);return}
  if(e.code==="Space"){e.preventDefault();toggle()}
  if(e.key.toUpperCase()==="R")choose(viewId);
  if(e.key==="ArrowRight"||e.key==="ArrowLeft"){e.preventDefault();cue(Math.floor(frame+1e-6)+(e.key==="ArrowLeft"?-1:1))}
 });
 document.addEventListener("visibilitychange",()=>{if(document.hidden)music.pause()});
 new ResizeObserver(invalidate).observe(board);
 canvas.addEventListener("webglcontextlost",e=>{e.preventDefault();music.pause();engine=null;message("图形设备暂停，正在重新载入。",0)});
 canvas.addEventListener("webglcontextrestored",()=>{try{engine=new PitRenderer(canvas,meta,window.PIT_DATA);message("视图已恢复");invalidate()}catch(e){failure(e)}});
 engine=new PitRenderer(canvas,meta,window.PIT_DATA);
 choose("2080",true);live();
 let h=location.hash.slice(1);
 if(h==="lift"){choose("cut");cue(214)}
 if(h==="plan")choose("plan");
 if(views.has(h))choose(h)
 if((h==="film"||h==="screen")&&!switchFilm.hidden)requestAnimationFrame(()=>{setScreen(true,false);message("点击画面从头播放　·　C 键切回三维",3100)});
}
try{init()}catch(e){failure(e)}
})();
