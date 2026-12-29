'use strict';
(()=>{
 const $=id=>document.getElementById(id),film=window.COUNTERFOIL;
 const player=$('feature'),music=$('score'),ready=film.ready,still=$('still');
 const pad=t=>String(t).padStart(2,'0'),sites=['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre'];
 let active=-1;
 const files='../../../../17_Exports/London/Workshop/C8/';
 const buttons=film.takes.map((take,j)=>{
  const b=document.createElement('button'),img=new Image(),s=document.createElement('span');
  b.type='button';img.src=take.tiny;img.alt='';b.title=take.title+' · '+take.en;s.textContent='00:'+pad(j*3);
  b.setAttribute('aria-label',s.textContent+'　'+take.title);b.append(img,s);b.onclick=()=>go(j);
  $('reel').append(b);return b;
 });
 function show(j,t){
  $('clock').textContent='00:'+pad(Math.floor(t));
  $('elapsed').style.width=(100*t/24)+'%';
  if(active===j)return;
  active=j;
  const take=film.takes[j];
  buttons.forEach((b,k)=>b.setAttribute('aria-pressed',String(k===j)));
  $('take').textContent=pad(j+1);$('title').textContent=take.title;
  $('english').textContent=take.en;$('note').textContent=take.note;
  $('plate').href=take.large;
  $('plate').textContent=ready?'原尺寸底片 ↗':film.pilot?'2K 原尺寸试帧 ↗':'渲染试帧 ↗';
  $('where').href='../../../fronts/'+(take.cam===2807?'Horseshoe.html':take.studyID===2804?'Arcade.html':'Viewfinder.html#'+take.cam);
  $('where').textContent=take.cam===2807?'观众厅对照 ↗':take.studyID===2804?'第二道拱 ↗':'照片与模型 ↗';
  $('blend').href=files+sites[take.site-1]+'.blend';
  if(!ready){still.src=take.large;still.alt=take.title+'，预览画面'}
 }
 function head(t){t=Math.min(24,Math.max(0,t));show(Math.min(7,Math.floor(t/3)),t)}
 function go(id){
  const j=(id+8)%8,t=j*3;
  if(ready){
   $('start').hidden=true;
   player.currentTime=t;
  }else if(!music.paused)music.currentTime=t;
  show(j,t);
  try{history.replaceState(null,'','#p'+(j+1))}catch(e){}
 }
 $('prev').onclick=()=>go(active-1);$('next').onclick=()=>go(active+1);
 $('reel').onkeydown=e=>{
  if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
  go(active+(e.key==='ArrowLeft'?-1:1));buttons[active].focus();e.preventDefault();
 };
 $('proof').hidden=ready;still.hidden=ready;player.hidden=!ready;
 $('post').hidden=!ready;$('edit').hidden=!film.edit;
 $('edition').textContent=ready?'24 S　/　2K SCOPE':film.pilot?'2K 试映手记　/　08 镜':'试映手记　/　08 镜';
 $('note2').textContent=film.edit?'剪辑工程里有八台运动相机和一条独立声轨。进入编号场景，就能调整镜头、灯光、焦点和桌上的票。相邻机位共享建筑模型。':'选中上方一个镜头，打开对应的单栋工程。所有画面来自三维场景，门窗、灯带、木阶与座椅都可编辑。';
 $('colophon').textContent=ready?'BLENDER CYCLES　/　2048 × 858　/　24 FPS　/　576 FRAMES':film.pilot?'BLENDER CYCLES　/　2048 × 858　/　各镜头第 36 帧　/　10 SPP':'BLENDER CYCLES　/　构图试帧　/　可点选上方八格看图或播放配乐';
 if(ready){
  player.poster='C8.jpg';player.src='../../C8.mp4';
  $('start').hidden=false;
  $('start').onclick=()=>{player.play().catch(()=>{$('start').hidden=true})};
  player.onplay=()=>{music.pause();$('start').hidden=true};
  player.ontimeupdate=()=>head(player.currentTime);
  player.onended=()=>head(24);
  player.onseeked=()=>head(player.currentTime);
  music.onplay=()=>player.pause();
 }else{
  music.ontimeupdate=()=>head(music.currentTime);
  music.onended=()=>head(24);
 }
 const seek=()=>{const m=location.hash.match(/^#p([1-8])$/);if(m)go(+m[1]-1)};
 $('proof').textContent=film.pilot?'2K 试帧':'构图试帧';
 // A loupe for native PNG samples. Snap the origin to the display-pixel
 // grid. Fit mode preserves the complete image, including portrait studies.
 const glass=$('glass'),big=$('lenticular'),pan=$('lensPan');
 const zooms=[$('smallLens'),$('trueLens'),$('doubleLens')];
 const filmAt=[[.54,.42],[.49,.36],[.52,.57],[.682,.273],[.477,.54],[.47,.56],[.621,.32],[.51,.584]];
 const modelAt=[[.57,.37],[.51,.43],[.46,.52],[.247,.193],[.48,.54],[.48,.55],[.55,.695],[.56,.69]];
 let lens=1,px=.5,py=.5,drag=null,plate=0,object=false,last=0;
 const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
 function repaint(){
  if(!glass.open||big.hidden||!big.naturalWidth)return;
  const d=window.devicePixelRatio||1,w=Math.floor(pan.getBoundingClientRect().width*d)/d,h=Math.floor((pan.getBoundingClientRect().height-2)*d)/d,u=big.naturalWidth,v=big.naturalHeight;
  const q=lens?lens/d:Math.min(w/u,h/v);
  const ox=Math.round((w/2-u*px*q)*d)/d,oy=Math.round((h/2-v*py*q)*d)/d;
  const x=w>=u*q?Math.round((w-u*q)*d/2)/d:clamp(ox,w-u*q,0);
  const y=h>=v*q?Math.round((h-v*q)*d/2)/d:clamp(oy,h-v*q,0);
  if(lens){if(w<u*q)px=(w/2-x)/q/u;if(h<v*q)py=(h/2-y)/q/v}
  big.style.width=(q*u)+'px';big.style.height=(q*v)+'px';
  big.style.left=x+'px';big.style.top=y+'px';
  big.style.imageRendering=lens?'pixelated':'auto';
  big.dataset.scale=String(lens);
  zooms.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===lens)));
  $('lensHelp').textContent=lens?(w>=u*q&&h>=v*q?'已显示整张原图':'拖动或按方向键查看'):'轻按图片查看原尺寸';
 }
 function enlarge(z){
  lens=z;repaint();
 }
 function plateSource(isRoom){
  const t=film.takes[plate],src=isRoom?t.study:t.large;
  if(!src)return;
  object=isRoom;drag=null;
  [px,py]=(object?modelAt:filmAt)[plate];lens=1;
  $('loupeName').textContent=pad(plate+1)+'　'+t.title;
  $('loupeCaption').textContent='BLENDER CYCLES';
  $('thisFilm').setAttribute('aria-pressed',String(!object));
  $('thatRoom').setAttribute('aria-pressed',String(object));
  $('thatRoom').hidden=!t.study;
  $('compare').hidden=!t.change;
  if(t.change)$('compare').href=t.change;
  $('fullPrint').href=src;
  $('lensWait').hidden=false;$('lensWait').textContent='正在打开 PNG';
  big.hidden=true;big.alt=t.title;
  big.onload=()=>{
   $('lensWait').hidden=true;big.hidden=false;
   $('loupeCaption').textContent=(object?'CAM '+t.studyID:'F '+String(t.frame).padStart(3,'0'))+
     '　/　'+big.naturalWidth+' × '+big.naturalHeight+'　/　16 BIT';
   repaint();
  };
  big.onerror=()=>{$('lensWait').textContent='找不到图片，请检查工程目录'};
  big.src=src;
 }
 $('look').hidden=!(film.pilot||ready);
 $('look').onclick=()=>{
  music.pause();player.pause();plate=active;glass.showModal();plateSource(false);
 };
 $('thisFilm').onclick=()=>plateSource(false);
 $('thatRoom').onclick=()=>plateSource(true);
 $('exitLoupe').onclick=()=>glass.close();
 glass.addEventListener('close',()=>{
  big.onload=big.onerror=null;big.removeAttribute('src');big.hidden=true;
  drag=null;pan.classList.remove('dragging');$('look').focus({preventScroll:true});
 });
 glass.addEventListener('click',e=>{if(e.target===glass){
  const r=glass.getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)glass.close();
 }});
 zooms.forEach((b,i)=>b.onclick=()=>enlarge(i));
 new ResizeObserver(repaint).observe(pan);
 window.addEventListener('resize',repaint);
 const slide=(x,y)=>{
  if(!lens||big.hidden)return;
  px+=x/(big.naturalWidth*lens)*(window.devicePixelRatio||1);
  py+=y/(big.naturalHeight*lens)*(window.devicePixelRatio||1);
  repaint();
 };
 pan.addEventListener('pointerdown',e=>{
  if(!e.isPrimary||big.hidden||e.button!==0)return;
  pan.focus({preventScroll:true});pan.setPointerCapture(e.pointerId);
  drag=[e.clientX,e.clientY,e.pointerId,e.clientX,e.clientY];pan.classList.add('dragging');
 });
 pan.addEventListener('pointermove',e=>{
  if(!drag||drag[2]!==e.pointerId)return;
  slide(drag[0]-e.clientX,drag[1]-e.clientY);drag[0]=e.clientX;drag[1]=e.clientY;
 });
 function drop(e){
  if(!drag||drag[2]!==e.pointerId)return;
  const tap=Math.hypot(drag[3]-e.clientX,drag[4]-e.clientY)<4;
  drag=null;pan.classList.remove('dragging');
  if(!tap||e.type!=='pointerup')return;
  const r=big.getBoundingClientRect();
  const now=performance.now();
  if(!lens||now-last<310){
   px=clamp((e.clientX-r.left)/r.width,0,1);py=clamp((e.clientY-r.top)/r.height,0,1);
   enlarge(lens===1?2:1);
  }
  last=now;
 }
 for(const k of ['pointerup','pointercancel','lostpointercapture'])pan.addEventListener(k,drop);
 glass.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey)return;
  if(['0','1','2'].includes(e.key)){enlarge(+e.key);e.preventDefault();return}
  if(!e.key.startsWith('Arrow'))return;
  const q=e.shiftKey?240:64;slide(({ArrowRight:q,ArrowLeft:-q})[e.key]||0,({ArrowDown:q,ArrowUp:-q})[e.key]||0);
  e.preventDefault();
 });
 head(0);seek();window.addEventListener('hashchange',seek);
})();
