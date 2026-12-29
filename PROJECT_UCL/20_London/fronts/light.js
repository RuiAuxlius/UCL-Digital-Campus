'use strict';
(()=>{
 const $=id=>document.getElementById(id),data=DAYLIGHT.plates,board=$('board'),cut=$('cut'),picture=$('picture');
 const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
 const pad=n=>String(n).padStart(2,'0');
 let k=0,scale=0,pos=[.5,.5],rect,split=false,controls=[],drag=null,seq=0,lastTouch=null;
 function draw(){
  const frame=data[k].original;
  const W=board.clientWidth,H=board.clientHeight,ratio=window.devicePixelRatio||1;
  const s=scale?scale/ratio:Math.min(W/frame.w,H/frame.h);
  const w=frame.w*s,h=frame.h*s;
  const offset=(len,max,f)=>Math.round(ratio*(len<=max?(max-len)*.5:clamp(max/2-f*len,max-len,0)))/ratio;
  const x=offset(w,W,pos[0]),y=offset(h,H,pos[1]);
  pos=[(W/2-x)/w,(H/2-y)/h];
  const l=Math.max(0,x),t=Math.max(0,y),ww=Math.min(w,W),hh=Math.min(h,H);
  rect={w,h,x,y,l,t,ww,hh,s};
  Object.assign(picture.style,{width:w+'px',height:h+'px',left:x+'px',top:y+'px'});
  board.classList.toggle('zoom',scale!==0);
  board.dataset.pitch=(s*ratio).toFixed(6);
  for(const [i,id]of ['fit','one','two'].entries())$(id).setAttribute('aria-pressed',String(i===scale));
  const mask=$('mask');
  const q=Number(cut.value);
  Object.assign(mask.style,{width:ww+'px',height:hh+'px',left:l+'px',top:t+'px'});
  mask.style.setProperty('--split',q+'%');
  picture.style.setProperty('--edge',(100-100*(l-x+q*ww/100)/w)+'%');
  $('oldLabel').style.visibility=q*ww/100>($('oldLabel').offsetWidth+21)?'visible':'hidden';
  $('newLabel').style.visibility=(100-q)*ww/100>65?'visible':'hidden';
  cut.setAttribute('aria-valuetext','左侧参照图占 '+q+'%');
 }
 function zoom(n,focus){
  if(focus)pos=focus;else if(!scale&&n)pos=data[k].focus.slice();
  scale=n;draw();
 }
 function warn(s){$('status').hidden=!s;$('status').textContent=s}
 function compare(on){
  const old=data[k].compare;
  split=!!(old&&on);$('mask').hidden=$('before').hidden=cut.hidden=!split;
  $('compare').setAttribute('aria-pressed',String(split));
  if(split){
   const key=seq;
   $('before').onerror=()=>{if(seq!==key)return;compare(false);warn('参照图缺失，仍可查看原图')};
   $('before').src=old.src;$('before').alt=$('oldLabel').textContent=old.label;
   cut.value=50;
  }else{$('before').onerror=null;$('before').removeAttribute('src')}
  draw();
 }
 function show(i,remember=true){
  k=(i+data.length)%data.length;
  const item=data[k],frame=item.original,key=++seq;
  scale=0;pos=[.5,.5];drag=null;
  board.classList.remove('drag');
  $('title').textContent=item.title;document.title=item.title+' · UCL Bloomsbury';
  $('site').textContent=item.site;
  $('count').textContent=pad(k+1)+'  /  '+pad(data.length);
  $('dimensions').textContent=frame.w+' × '+frame.h;
  $('copy').textContent=item.lead;
  $('note').textContent=item.note;
  $('lens').textContent=(DAYLIGHT.proof?'试片':'Cycles')+'  '+item.id+'  ·  '+(frame.spp?frame.spp+' spp':frame.w+' px');
  $('download').href=frame.src;$('model').href=item.blend;$('source').href=item.context;
  $('ext').hidden=item.id!==2905;$('ext').href=DAYLIGHT.estates;
  $('pair').hidden=!item.compare;
  $('current').alt=item.site+' · '+item.title;
  board.classList.toggle('up',frame.h>frame.w);
  warn('正在读图');
  $('current').onload=()=>{if(key===seq){warn('');draw()}};
  $('current').onerror=()=>{if(key===seq)warn('无法载入这张照片，请检查工程文件')};
  $('current').src=frame.src;
  controls.forEach((b,n)=>b.setAttribute('aria-current',String(n===k)));
  compare(false);
  if(remember)try{history.replaceState(null,'','#'+item.id)}catch{}
 }
 function initial(){
  const i=data.findIndex(d=>String(d.id)===location.hash.slice(1));show(i<0?0:i,false);
 }
 $('edition').textContent=DAYLIGHT.proof?'CYCLES　/　试片':'CYCLES　/　16 BIT';
 data.forEach((item,i)=>{
  const b=document.createElement('button'),n=document.createElement('b');
  n.textContent=pad(i+1);b.append(n,item.title);b.onclick=()=>show(i);b.title=item.site;
  $('index').appendChild(b);controls.push(b);
 });
 $('prev').onclick=()=>show(k-1);$('next').onclick=()=>show(k+1);
 for(const [i,id]of ['fit','one','two'].entries())$(id).onclick=()=>zoom(i);
 $('compare').onclick=()=>compare(!split);cut.oninput=draw;
 function locationOf(e){
  const box=board.getBoundingClientRect();
  return {x:e.clientX-box.left,y:e.clientY-box.top};
 }
 function from(e){
  const p=locationOf(e);
  return [clamp((p.x-rect.x)/rect.w,0,1),clamp((p.y-rect.y)/rect.h,0,1)];
 }
 function closer(e){zoom(scale?0:1,from(e))}
 board.addEventListener('dblclick',e=>{if(e.pointerType!=='touch'&&Date.now()-(lastTouch?.t||0)>440)closer(e)});
 board.addEventListener('pointerdown',e=>{
  if(!e.isPrimary||e.button!==0)return;
  const p=locationOf(e);
  const moving=split&&(!scale||Math.abs(p.x-rect.l-rect.ww*cut.value/100)<24);
  if(!moving&&!scale&&e.pointerType==='mouse')return;
  board.setPointerCapture(e.pointerId);drag={...p,id:e.pointerId,moving,anchor:pos.slice(),time:Date.now()};
  board.classList.add('drag');
 });
 board.addEventListener('pointermove',e=>{
  if(!drag||drag.id!==e.pointerId)return;
  const p=locationOf(e);
  if(drag.moving)cut.value=clamp(Math.round((p.x-rect.l)/rect.ww*100),0,100);
  else if(scale)pos=[drag.anchor[0]-(p.x-drag.x)/rect.w,drag.anchor[1]-(p.y-drag.y)/rect.h];
  draw();
 });
 function release(e){
  if(!drag||e.pointerId!==drag.id)return;
  const p=locationOf(e),d=Math.hypot(drag.x-p.x,drag.y-p.y),t=Date.now();
  if(e.type==='pointerup'&&e.pointerType==='touch'&&d<9&&t-drag.time<300){
   const touch=lastTouch;lastTouch={t,...p};
   if(touch&&t-touch.t<370&&Math.hypot(touch.x-p.x,touch.y-p.y)<39){closer(e);lastTouch={t,x:-300,y:-300}}
  }
  if(e.type==='pointerup'&&!scale&&!split&&Math.abs(drag.x-p.x)>60&&Math.abs(drag.y-p.y)<54)show(k+(drag.x>p.x?1:-1));
  drag=null;board.classList.remove('drag');
 }
 for(const event of ['pointercancel','pointerup','lostpointercapture'])board.addEventListener(event,release);
 document.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey||e.target.tagName==='INPUT')return;
  const keys=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'];
  if(keys.includes(e.key)){
   if(scale){
    e.preventDefault();const j=keys.indexOf(e.key),i=Math.floor(j/2);
    pos[i]+=((j%2)?1:-1)*(e.shiftKey?150:46)/(i?rect.h:rect.w);draw();
   }else if(keys.indexOf(e.key)<2){e.preventDefault();show(k+(e.key==='ArrowLeft'?-1:1))}
  }
  if(['0','1','2','Escape'].includes(e.key))zoom(e.key==='Escape'?0:+e.key);
  if(e.key.toLowerCase()==='c'&&data[k].compare)compare(!split);
 });
 addEventListener('hashchange',initial);addEventListener('resize',draw);
 initial();new ResizeObserver(draw).observe(board);
})();
