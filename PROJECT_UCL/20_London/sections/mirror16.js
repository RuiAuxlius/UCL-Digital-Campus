'use strict';
const S=window.SectionBook,views=S.plates,total=views.length;
const area=q('screen'),model=q('model'),over=q('overlay'),ink=over.getContext('2d');
let plate,course,steps,index=0,view='axon',state,renderer,pending=0,f=0,active=false;
let playing=false,lastTime=0,follow=false,latest=null,markProfile=true,dirty=false,busy=0,forced=false;
const pad=(n,l=2)=>String(n).padStart(l,'0');
const metre=n=>(n>0?'+':'')+n.toFixed(2)+' m';
function stamp(n){
 const u=Math.floor(n/S.fps);
 return Math.floor(u/60)+':'+pad(u%60);
}
function e(name,content){
 const el=document.createElement(name);
 if(content!==undefined)el.textContent=content;
 return el;
}
function select(id,items){
 q(id).replaceChildren(...items.map(([value,name])=>{const o=e('option',name);o.value=value;return o;}));
}
function press(id,yes){const el=q(id);if(el.getAttribute('aria-pressed')!==String(yes))el.setAttribute('aria-pressed',String(yes));}
function observe(name,msg){const el=q(name);if(el.textContent!==msg)el.textContent=msg;}
function fail(error){
 playing=active=false;button();
 q('loader').hidden=false;
 observe('loader',error.message||String(error));console.error(error);
}
function fill(name){
 const a=q(name);
 a.style.setProperty('--p',100*(Number(a.value)-Number(a.min))/(Number(a.max)-Number(a.min))+'%');
}
function cameraGoal(v){
 return {span:Math.max(10,Math.min(31,plate.span*.57))};
}
function labels(){
 if(!active)return;
 const p=steps[Math.floor(f)];
 observe('distance',p.dist.toFixed(1)+' / '+course.length.toFixed(1)+' m');
 observe('clock',stamp(Math.floor(f))+' / '+stamp(course.frames));
 observe('elevation',metre(p.eye[2]));
 q('frame').value=Math.floor(f)+1;fill('frame');
 const eye=view==='eye',lock=follow||eye;
 const top=eye?plate.box[5]:follow?clamp(p.eye[2]+.42,plate.box[2],plate.box[5]):state.h;
 q('height').value=top;fill('height');
 observe('hText',eye?'全高':metre(top));
 for(const tag of q('stops').children){
  tag.setAttribute('aria-pressed',String(!eye&&Math.abs(Number(tag.dataset.value)-top)<.005));
  tag.disabled=eye;
 }
 for(const k of ['height','axis','lateral','follow','traces'])q(k).disabled=eye;
 q('lateral').hidden=eye||!+q('axis').value;fill('lateral');
 press('follow',lock);
 for(const v of ['axon','plan','eye'])press(v,v===view);
 observe('hint',eye?'拖动环视　空格播放　R 复位':view==='plan'?'拖动平移　滚轮缩放　双击定位':follow?'自动跟随　拖动旋转　滚轮缩放':'拖动旋转　⇧ 拖动平移　滚轮缩放');
}
function button(){
 if(!playing&&!film.paused)film.pause();
 q('status').setAttribute('href',playing?'#stop':'#play');
 q('playFocus').querySelector('use').setAttribute('href',playing?'#stop':'#play');
 q('toggle').setAttribute('aria-label',playing?'暂停':'播放');
}
function profile(){
 const c=q('profile'),ctx=c.getContext('2d'),w=c.clientWidth,h=c.clientHeight,s=2;
 if(w<1||h<1)return;
 c.width=w*s;c.height=h*s;ctx.setTransform(s,0,0,s,0,0);
 let low=Infinity,high=-Infinity;
 for(const v of steps){low=Math.min(low,v.eye[2]);high=Math.max(high,v.eye[2]);}
 const sy=(h-13)/Math.max(high-low,1.25);
 ctx.beginPath();
 steps.forEach((v,i)=>{
  const x=7+(w-14)*i/(steps.length-1),y=h-10-(v.eye[2]-low)*sy;
  if(!i)ctx.moveTo(x,y);else ctx.lineTo(x,y);
 });
 ctx.lineWidth=1.35;ctx.strokeStyle='#9f674a';ctx.stroke();
 ctx.lineTo(w-7,h-4);ctx.lineTo(7,h-4);ctx.closePath();ctx.fillStyle='#c8834a21';ctx.fill();
 markProfile=false;
}
function track(id,selected){
 course=S.tracks[id];steps=[];const vals=course.samples;
 let linear=0,last=null;
 for(let i=0;i<vals.length;i+=7){
  const eye=mul(vals.slice(i,i+3),.001);
  if(last)linear+=Math.hypot(...rel(eye,last));
  const direction=unit(vals.slice(i+3,i+6)),yaw=Math.atan2(-direction[0],direction[1]),pitch=Math.asin(-direction[2]);
  steps.push({eye,yaw,pitch,lens:vals[i+6]*.0001,dist:linear});
  last=eye;
 }
 for(const p of steps)p.dist*=course.length/(linear||1);
 if(steps.length!==course.frames)throw Error('路线数据长度异常');
 playing=false;f=0;markProfile=true;lastTime=0;
 button();q('frame').max=steps.length;
 q('walk').value=id;observe('trackTag',(course.first!=null?'镜头 ':'路线 ')+id+'　·　'+stamp(steps.length));
 q('walk').title=course.title;
 assignPrint();
 state.spin=state.tilt=0;
 if(selected){follow=true;state.pan=[0,0,0];state.span=cameraGoal(steps).span;state.h=steps[0].eye[2]+.42;q('axis').value=0;}
 redraw();
}
function home(restart=true){
 view='axon';follow=false;
 state={yaw:plate.angle[0]*rad,pitch:plate.angle[1]*rad,h:plate.cut,span:plate.span,center:plate.focus.slice(),spin:0,tilt:0,pan:[0,0,0]};
 q('axis').value='0';q('lateral').value='30';
 if(restart){
  playing=false;button();
  track(plate.tours[0][0],false);
 }
 redraw();
}
async function enter(i){
 const serial=++pending;
 active=playing=false;button();
 const requested=Number(location.hash.slice(1));
 index=(i+total)%total;plate=views[index];
 q('loader').hidden=false;observe('loader','正在打开 '+plate.parts.join(' + ')+' …');
 q('plate').value=plate.key;
 if(location.hash!=='#'+plate.key){
  try{history.replaceState(null,'','#'+plate.key);}catch(e){location.hash=plate.key;}
 }
 document.title=plate.title+' · UCL in Section';
 observe('folio','PLATE　'+pad(index+1)+'　/　'+pad(total));
 observe('title',plate.title);observe('note',plate.note);
 observe('source',plate.parts.join(' + ')+'　/　CAM '+pad(plate.camera.id,4));
 const file=S.files[plate.parts[0]];
 q('part').href='../../17_Exports/London/'+file.split('/').map(encodeURIComponent).join('/');q('part').download=file.split('/').pop();
 q('part').title=file;
 const inp=q('height');inp.min=plate.box[2]+.05;inp.max=plate.box[5];
 q('stops').replaceChildren(...plate.stops.map(x=>{
  const el=e('button',String(+x.toFixed(2)));
  el.dataset.value=x;el.title=metre(x);
  el.onclick=()=>{followOff();state.h=x;redraw();};
  return el;
 }));
 select('walk',plate.tours);
 home(true);
 if(plate.tours.some(([id])=>id===requested)){
  track(requested,false);
  const start=Number(new URLSearchParams(location.search).get('frame'));
  if(course.first!=null&&start>0){
   f=clamp(Math.floor(start)-1,0,steps.length-1);pairView(true);
  }
  history.replaceState(null,'','#'+requested);
 }
 for(const name of ['toggle','csv','walk','snap','playFocus'])q(name).disabled=true;
 try{
  const ok=await renderer.load(plate.parts);
  if(!ok||pending!==serial)return;
  active=true;
  for(const name of ['toggle','csv','walk','snap','playFocus'])q(name).disabled=false;
  q('loader').hidden=true;
  redraw();
 }catch(err){if(serial===pending)fail(err);}
}
function followOff(){
 if(!follow)return;
 follow=false;state.center=latest?latest.origin.slice():plate.focus.slice();state.pan=[0,0,0];
 state.h=Number(q('height').value);
}
function toggleFollow(){
 if(view==='eye'||!active)return;
 if(follow)followOff();
 else{follow=true;state.pan=[0,0,0];state.span=cameraGoal(steps).span;q('axis').value=0;}
 redraw();
}
function viewpoint(w,h){
 const p=steps[Math.floor(f)],box=plate.box.slice(),eye=view==='eye';
 const a=frame(eye?p.yaw+state.spin:view==='plan'?0:state.yaw,eye?clamp(p.pitch+state.tilt,-1.54,1.54):view==='plan'?pi/2:state.pitch);
 let origin=state.center.slice(),cam;
 const trim=eye?0:Number(q('axis').value),frac=Number(q('lateral').value)/100;
 if(eye){
  // Clip in perspective. Original horizontal FOV at 16:9, expanded on a portrait screen.
  const near=.034,far=190,lens=p.lens*Math.min(1,h/w*16/9);
  origin=p.eye.slice();cam=[lens,lens*w/h,(far+near)/(far-near),2*near*far/(far-near)];
 }else{
  const span=state.span*Math.max(w/h/1.56,1);
  cam=[2/span,2*w/(span*h),1/250,0];
  box[5]=state.h;
  if(follow){
   origin=add(add(p.eye,[0,0,-.72]),state.pan);
   box[5]=clamp(p.eye[2]+.42,box[2],plate.box[5]);
  }
  if(trim===1)box[1]+=(box[4]-box[1])*frac;
  if(trim===2)box[3]-=(box[3]-box[0])*frac;
 }
 return {...a,origin,cam,box,trim,white:q('china').checked,glass:q('glass').checked};
}
function plot(v,w,h){
 function project(pos){
  const p=rel(pos,v.origin);
  return [(1+dot(v.r,p)*v.cam[0])*w/2,(1-dot(v.u,p)*v.cam[1])*h/2];
 }
 const s=ink;
 s.clearRect(0,0,w,h);
 if(view==='eye')return;
 const text='#34463d',orange='#d14b16',milk='#fffef5';
 s.save();
 if(q('traces').checked){
  const k=Math.floor(f);
  function trace(start,end,future){
   if(end<=start)return;
   s.beginPath();
   for(let i=start;i<=end;i+=2){const p=project(steps[i].eye);s.lineTo(p[0],p[1]);}
   s.lineTo(...project(steps[end].eye));
   s.lineCap='round';s.lineJoin='round';s.globalAlpha=future?.86:.98;
   if(future)s.setLineDash([5,5]);
   s.strokeStyle=milk;s.lineWidth=future?3.9:5;s.stroke();
   s.strokeStyle=orange;s.lineWidth=future?2.1:2.85;s.stroke();
   s.setLineDash([]);s.globalAlpha=1;
  }
  trace(0,k,false);trace(k,steps.length-1,true);
  const pt=steps[k],a=project(pt.eye),b=project(add(pt.eye,frame(pt.yaw,pt.pitch).d));
  if(a[0]>5&&a[0]<w-5&&a[1]>5&&a[1]<h-5){
   s.save();s.translate(...a);s.rotate(Math.atan2(b[1]-a[1],b[0]-a[0]));
   s.beginPath();s.arc(0,0,14,0,2*pi);s.fillStyle='#ee652539';s.fill();
   s.beginPath();s.moveTo(17,0);s.lineTo(7,-4);s.lineTo(7,4);s.closePath();s.fillStyle=orange;s.strokeStyle=milk;s.lineWidth=2;s.stroke();s.fill();
   s.beginPath();s.arc(0,0,6,0,2*pi);s.fill();s.stroke();
   s.restore();
  }else{
   // Keep the current camera findable when the shot begins beyond this crop.
   const dx=a[0]-w/2,dy=a[1]-h/2;
   const factor=Math.min((w/2-23)/Math.max(.0001,Math.abs(dx)),(h/2-76)/Math.max(.0001,Math.abs(dy)));
   const x=w/2+dx*factor,y=h/2+dy*factor;
   s.save();s.translate(x,y);s.rotate(Math.atan2(dy,dx));s.fillStyle=orange;s.strokeStyle=milk;
   s.lineWidth=2.5;s.beginPath();s.moveTo(10,0);s.lineTo(-5,-6);s.lineTo(-2,0);s.lineTo(-5,6);s.closePath();s.stroke();s.fill();s.restore();
  }
 }
 const px=v.cam[0]*w/2,limit=Math.min(112,w*.24);
 const len=[.1,.2,.5,1,2,5,10,20,50,100].filter(a=>a*px<limit).pop()||.05;
 const x=22,y=h-24;
 s.font='550 11px DM,system-ui';s.fillStyle=text;s.textBaseline='alphabetic';
 s.lineWidth=3.6;s.strokeStyle=milk;s.strokeText(len+' m',x,y-9);s.fillText(len+' m',x,y-9);
 s.beginPath();s.moveTo(x,y-4);s.lineTo(x,y);s.lineTo(x+px*len,y);s.lineTo(x+px*len,y-4);s.stroke();s.lineWidth=1.6;s.strokeStyle=text;s.stroke();
 s.restore();
}
function draw(fast=false,scale=null){
 if(!active)return;
 const w=area.clientWidth,h=area.clientHeight;
 if(w<1||h<1)return;
 labels();if(markProfile)profile();
 const v=latest=viewpoint(w,h);
 const res=scale||Math.min(Math.sqrt((fast?860000:3260000)/(w*h)),fast?1:Math.max(1.5,window.devicePixelRatio));
 const W=Math.round(w*res),H=Math.round(h*res);
 if(over.width!==W||over.height!==H){over.width=W;over.height=H;}
 renderer.draw(v,W,H,fast);
 ink.setTransform(W/w,0,0,H/h,0,0);plot(v,w,h);
}
function tick(now){
 dirty=false;
 if(!active)return;
 try{
  if(playing){
   advancePrint(now);
   if(f>=steps.length-1){f=steps.length-1;playing=false;button();}
   lastTime=now;
  }
  alignPrint();draw(playing||forced);
  if(playing)redraw();
 }catch(err){fail(err);}
}
function redraw(rapid=false){
 if(rapid){
  forced=true;clearTimeout(busy);busy=setTimeout(()=>{forced=false;redraw();},140);
 }
 if(!dirty){dirty=true;requestAnimationFrame(tick);}
}
function play(){
 if(!active)return;
 if(f>=steps.length-1)f=0;
 playing=!playing;lastTime=0;button();alignPrint();redraw();
}
function seek(pos){
 playing=false;button();f=clamp(pos,0,steps.length-1);redraw(true);
}
function save(uri,key){
 const a=e('a');a.download=key;a.href=uri;a.click();
}
function csv(){
 let data='frame,t_s,cumulative_m,eye_x_m,eye_y_m,eye_z_m,forward_x,forward_y,forward_z,lens_scale\n';
 for(let i=0;i<steps.length;i++){
  const p=steps[i],dir=frame(p.yaw,p.pitch).d;
  data+=[i+1,(i/S.fps).toFixed(5),p.dist.toFixed(4),...p.eye.map(z=>z.toFixed(3)),...dir.map(z=>z.toFixed(5)),p.lens.toFixed(4)].join(',')+'\n';
 }
 save('data:text/csv;charset=utf-8,'+encodeURIComponent(data),'UCL_016_'+plate.key+'_'+course.id+'.csv');
}
function snap(){
 if(!active)return;
 playing=false;button();
 const s=Math.min(3,3200/Math.max(area.clientWidth,area.clientHeight));
 draw(false,s);const c=e('canvas');c.width=model.width;c.height=model.height;
 const gc=c.getContext('2d');gc.drawImage(model,0,0);gc.drawImage(over,0,0);
 const caption='UCL 016     /     '+plate.title+'     ·     '+(view==='eye'?'eye':metre(latest.box[5]))+'     /     '+course.id+'   f'+(Math.floor(f)+1);
 const font=Math.max(14,Math.round(c.width/78));
 gc.font='500 '+font+'px DM,sans-serif';gc.fillStyle='#fbfcf6ed';
 gc.fillRect(0,0,gc.measureText(caption).width+font*2,font*2.45);
 gc.fillStyle='#203834';gc.fillText(caption,font,font*1.56);
 c.toBlob(b=>{if(b){const url=URL.createObjectURL(b);save(url,'UCL_section_'+plate.key+'_'+course.id+'_'+pad(Math.floor(f)+1,4)+'.png');setTimeout(()=>URL.revokeObjectURL(url),20000);}});
 redraw();
}

function drag(){
 const hold=new Map();let pan=false;
 function locate(ev){
  const r=model.getBoundingClientRect();
  return [ev.clientX-r.left,ev.clientY-r.top];
 }
 function delta(x,y){
  const v=latest,scale=2/(v.cam[0]*model.clientWidth);
  return add(mul(v.r,x*scale),mul(v.u,-y*scale));
 }
 function shift(by){
  if(view==='eye')return;
  if(follow)state.pan=add(state.pan,by);
  else state.center=add(state.center,by);
 }
 const changeScale=(factor,x,y)=>{
  if(!active||!latest||view==='eye')return;
  const size=clamp(state.span*factor,2.3,176);
  const diff=delta(x-model.clientWidth/2,y-model.clientHeight/2);
  shift(mul(diff,1-size/state.span));state.span=size;redraw(true);
 };
 model.addEventListener('contextmenu',e=>e.preventDefault());
 model.addEventListener('pointerdown',e=>{
  if(!active||!latest)return;
  model.setPointerCapture(e.pointerId);hold.set(e.pointerId,locate(e));
  pan=e.shiftKey||e.button!==0;
 });
 model.addEventListener('pointermove',e=>{
  if(!active||!hold.has(e.pointerId)||!latest)return;
  const prev=hold.get(e.pointerId),pt=locate(e);
  hold.set(e.pointerId,pt);
  const dx=pt[0]-prev[0],dy=pt[1]-prev[1];
  if(hold.size===2){
   const b=Array.from(hold).find(([id])=>id!==e.pointerId)[1];
   const before=Math.hypot(...rel(prev,b)),after=Math.hypot(...rel(pt,b));
   if(after>5&&before>5)changeScale(before/after,...mul(add(pt,b),.5));
   shift(delta(-dx*.5,-dy*.5));
  }else if(view==='eye'){
   state.spin+=dx*.005;state.tilt=clamp(state.tilt+dy*.005,-1.4,1.4);
  }else if(pan||e.shiftKey||view==='plan')shift(delta(-dx,-dy));
  else{
   state.yaw+=dx*.007;state.pitch=clamp(state.pitch+dy*.006,.045,pi/2);
  }
  redraw(true);
 });
 for(const name of ['lostpointercapture','pointerup','pointercancel'])model.addEventListener(name,e=>hold.delete(e.pointerId));
 model.addEventListener('dblclick',e=>{
  if(view==='eye'){state.spin=state.tilt=0;redraw();return;}
  const [x,y]=locate(e);
  shift(delta(x-model.clientWidth/2,y-model.clientHeight/2));
  state.span=clamp(state.span*.68,2.3,176);redraw();
 });
 model.addEventListener('wheel',e=>{
  if(view==='eye')return;
  e.preventDefault();
  changeScale(Math.exp(clamp(e.deltaY,-90,90)*(e.ctrlKey?.015:.002)),...locate(e));
 },{passive:false});
}
function expand(){
 const filled=document.body.classList.toggle('fill');
 q('zoom').title=filled?'恢复视窗':'放大视窗';
 q('zoom').setAttribute('aria-label',q('zoom').title);
 q('zoom').querySelector('use').setAttribute('href',filled?'#close':'#open');redraw();
}
/* Shared clock. The camera is sampled from the movie's actual time while it
   plays. A paused scrub requests a point inside the selected 24 fps frame. */
const film=q('print');
let showing=false,enabled=false,ready=false,awaiting=false,rollID=0;
const seconds=(step=0)=>(course.first+Math.floor(step)+.17)/S.fps;
function timecode(t){
 return pad(Math.floor(t/1440))+'′'+pad(Math.floor(t/24)%60)+'″ '+pad(t%24);
}
function pairView(value){
 enabled=value;
 if(!value&&showing&&course?.first!=null&&ready)f=movieFrame();
 assignPrint();
 redraw();
}
function assignPrint(){
 ++rollID;awaiting=false;
 if(!film.paused)film.pause();
 showing=enabled&&course.first!=null;
 q('pair').hidden=course.first==null;
 q('picture').hidden=!showing;
 q('twins').classList.toggle('double',showing);
 q('pair').textContent=showing?'收起影片':'对照片段';
 press('pair',showing);
 if(!showing)return;
 if(!film.hasAttribute('src')){
  film.src='../video/Campus/UCL%20Between%20Lectures.mp4';
  film.preload='auto';
 }
 const end=(course.first+course.frames)/S.fps;
 q('uhd').href='../video/Between%20Lectures%204K.mp4#t='+(course.first/S.fps).toFixed(6)+','+end.toFixed(6);
 observe('take','《课间》　/　'+course.id);
 observe('reel',ready?timecode(course.first+Math.floor(f)):'正在载入影片');
 if(ready){
  film.currentTime=seconds(f);
  film.playbackRate=Number(q('rate').value);
 }
}
function startPicture(){
 if(!showing||!ready||!playing||awaiting||!film.paused)return;
 const token=rollID;awaiting=true;
 film.playbackRate=Number(q('rate').value);
 if(Math.abs(film.currentTime-seconds(f))>.6/S.fps)film.currentTime=seconds(f);
 const go=film.play();
 if(!go){awaiting=false;return;}
 go.catch(err=>{
  if(token!==rollID||!showing||!playing)return;
  playing=false;button();
  observe('reel',err.name==='NotAllowedError'?'请按播放键继续':'无法播放这个片段');
 }).finally(()=>{if(token===rollID)awaiting=false;});
}
function movieFrame(){
 return clamp(Math.floor(film.currentTime*S.fps+.0001)-course.first,0,steps.length-1);
}
function advancePrint(now){
 if(!showing){
  if(lastTime)f+=Math.min(.5,(now-lastTime)/1000)*S.fps*Number(q('rate').value);
  return;
 }
 if(!ready||film.seeking)return;
 if(film.paused)startPicture();
 else f=movieFrame();
}
function alignPrint(){
 if(!showing||!ready)return;
 if(!playing){
  if(!film.paused)film.pause();
  if(Math.floor(film.currentTime*S.fps+.0001)!==course.first+Math.floor(f))
   film.currentTime=seconds(f);
 }else startPicture();
 observe('reel',timecode(course.first+Math.floor(f)));
}
function endAtCut(){
 if(!showing||!playing||film.seeking||!ready||film.paused)return;
 if(film.currentTime>=(course.first+steps.length-1)/S.fps){
  f=steps.length-1;playing=false;button();alignPrint();redraw();
 }
}
function connect(){
 q('pair').onclick=()=>pairView(!showing);
 q('unpair').onclick=()=>pairView(false);
 q('rate').onchange=()=>{if(showing&&ready)film.playbackRate=Number(q('rate').value);};
 q('sound').onclick=()=>{
  film.muted=!film.muted;press('sound',!film.muted);
  observe('sound',film.muted?'开启声音':'静音');
 };
 film.addEventListener('loadedmetadata',()=>{
  if(Math.abs(film.duration-288)>.12||film.videoWidth!==1920||film.videoHeight!==1080){
   observe('reel','影片版本不匹配');return;
  }
  ready=true;
  if(showing){film.currentTime=seconds(f);alignPrint();redraw();}
 });
 film.addEventListener('timeupdate',endAtCut);
 film.addEventListener('error',()=>{
  ready=false;playing=false;button();
  observe('reel','请检查影片路径');
 });
 film.addEventListener('click',play);
 if(film.requestVideoFrameCallback){
  const step=()=>{endAtCut();film.requestVideoFrameCallback(step);};
  film.requestVideoFrameCallback(step);
 }
}

function setup(){
 connect();
 const find=()=>{const hash=location.hash.slice(1);const named=({6094:'sky',6121:'pit',6122:'pit',6123:'pit'})[hash];return Math.max(0,views.findIndex(v=>named?v.key===named:v.key===hash||v.tours.some(t=>t[0]===Number(hash))));};
 renderer=new Renderer(model);drag();
 observe('credit',S.credit);
 select('plate',views.map(v=>[v.key,v.zh]));
 q('plate').onchange=()=>enter(q('plate').selectedIndex);
 q('back').onclick=()=>enter(index-1);q('nextSite').onclick=()=>enter(index+1);
 q('walk').onchange=()=>{track(Number(q('walk').value),true);if(course.first!=null)history.replaceState(null,'','#'+course.id);};
 q('toggle').onclick=q('playFocus').onclick=play;
 q('follow').onclick=toggleFollow;
 q('frame').oninput=()=>seek(q('frame').value-1);
 q('height').oninput=()=>{followOff();state.h=Number(q('height').value);redraw(true);};
 q('axis').onchange=()=>redraw();
 q('lateral').oninput=()=>redraw(true);
 for(const id of ['china','glass','traces'])q(id).onchange=()=>redraw();
 q('zoom').onclick=expand;
 for(const id of ['axon','plan','eye'])q(id).onclick=()=>{
  if(view==='eye')state.spin=state.tilt=0;
  view=id;redraw();
 };
 q('home').onclick=()=>home(true);
 q('csv').onclick=csv;q('snap').onclick=snap;
 const help=q('explainer');
 q('help').onclick=()=>{if(playing)play();help.showModal();};
 help.querySelector('.close').onclick=()=>help.close();
 window.addEventListener('hashchange',()=>{if(find()!==index||Number(location.hash.slice(1))&&Number(location.hash.slice(1))!==course?.id)enter(find());});
 window.addEventListener('keydown',ev=>{
  if(!active||help.open||ev.metaKey||ev.ctrlKey||ev.altKey)return;
  if(ev.code==='Escape'&&document.body.classList.contains('fill')){expand();return;}
  if(ev.target.matches('select,input'))return;
  if(ev.code==='Space'){
   if(ev.target.matches('button,a')&&ev.target!==q('toggle')&&ev.target!==q('playFocus'))return;
   ev.preventDefault();play();
  }
  if(ev.code==='KeyR')home(true);
  if(ev.code==='ArrowLeft'||ev.code==='ArrowRight'){
   ev.preventDefault();seek(Math.floor(f)+(ev.shiftKey?24:1)*(ev.code==='ArrowLeft'?-1:1));
  }
 });
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)play();});
 model.addEventListener('webglcontextlost',e=>{e.preventDefault();fail(Error('显存已释放。请重新打开页面。'));});
 model.addEventListener('webglcontextrestored',()=>location.reload());
 new ResizeObserver(()=>{markProfile=true;redraw(true);}).observe(area);
 enter(find());
}
try{setup();}catch(err){fail(err);}

