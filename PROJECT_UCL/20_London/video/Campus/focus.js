(() => {
 'use strict';
 const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)], frames=window.focusUCL;
 const slider=$('#slider'),stage=$('#table'),clip=$('#leftbox'),photos=$('#images'),err=$('#error');
 let mode=540,actual=false,index=0,job=0;
 if(!frames?.length){err.hidden=false;return}
 const point=()=>{const num=+location.hash.slice(1);return Math.max(0,frames.findIndex(z=>z.number===num))};
 const source=(h,i=index)=>'focus/'+frames[i].number+'-'+h+'.png';
 function split(){
  let p=+slider.value;
  const ww=stage.clientWidth,sw=photos.getBoundingClientRect().width;
  const edge=sw?Math.max(0,Math.min(100,50+(p-50)*ww/sw)):p;
  stage.style.setProperty('--at',p+'%');
  clip.style.clipPath='inset(0 '+(100-edge)+'% 0 0)';
  $('.tag.l').style.visibility=ww*p<8300?'hidden':'visible';
  $('.tag.r').style.visibility=ww*(100-p)<5900?'hidden':'visible';
  slider.setAttribute('aria-valuetext',Math.round(p)+'% '+mode+'p，'+Math.round(100-p)+'% 4K');
 }
 function layout(){
  const w=stage.clientWidth,h=stage.clientHeight;
  // At 1:1 compensate for the panel density as well as browser zoom.
  photos.style.width=(actual?1152/window.devicePixelRatio:Math.max(w,h*1.5))+'px';
  $('#size').setAttribute('aria-pressed',String(actual));
  $('#size').textContent=actual?'适应窗口':'像素 1∶1';
  $('#pixels').textContent=(mode===540?'288 × 192':'576 × 384')+'  /  1152 × 768'+(actual?'   ·   1∶1':'');
  split()
 }
 function load(){
  const z=frames[index],pid=++job;
  $$('#compare button').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.h===mode)));
  $('#zh').textContent=z.name;$('#en').textContent=z.place;
  $('#folio').textContent='FRAME '+String(z.frame).padStart(4,'0')+' / 6912';
  $('time').textContent=z.time;$('#ident').textContent='CAM '+z.number;
  $('#play').href='../Between Lectures 4K.mp4#t='+z.seconds.toFixed(6);
  $('#save').href=source(2160);$('#save').download='UCL - '+z.place+' - '+z.number+'.png';
  $('#low').textContent=mode+'p';
  $('#box').style.left=(z.x/38.4)+'%';
  $('#box').style.top=(z.y/21.6)+'%';
  $$('#items button').forEach((b,n)=>b.setAttribute('aria-current',String(n===index)));
  stage.setAttribute('aria-busy','true');err.hidden=true;
  const images=[['#small','view'],['#left',mode],['#right',2160]];
  const urls=images.map(p=>source(p[1]));
  Promise.all(urls.map(path=>{
   const image=new Image();image.src=path;return image.decode()
  })).then(()=>{
   if(pid!==job)return;
   images.forEach(([q],i)=>$(q).src=urls[i]);
   stage.setAttribute('aria-busy','false');layout()
  }).catch(()=>{if(pid===job){err.hidden=false;stage.setAttribute('aria-busy','false')}});
  layout()
 }
 function locate(i){
  index=(i+frames.length)%frames.length;
  const hash='#'+frames[index].number;
  if(location.hash!==hash){try{history.replaceState(null,'',hash)}catch{location.hash=hash}}
  load()
 }
 frames.forEach((z,i)=>{
  const b=document.createElement('button'),img=new Image(),code=document.createElement('small');
  img.src=source('view',i);img.loading='lazy';img.alt='';
  code.textContent=String(i+1).padStart(2,'0')+'　/　'+z.number;
  b.type='button';b.append(img,code,document.createTextNode(z.name));b.setAttribute('aria-label',z.place+' '+z.name);
  b.onclick=()=>{locate(i);if(stage.getBoundingClientRect().top<0)document.querySelector('main').scrollIntoView({block:'start'})};
  $('#items').appendChild(b)
 });
 $('#next').onclick=()=>locate(index+1);$('#prev').onclick=()=>locate(index-1);
 $('#size').onclick=()=>{actual=!actual;layout()};
 $$('#compare button').forEach(b=>b.onclick=()=>{mode=+b.dataset.h;load()});
 slider.oninput=split;
 function setPointer(e){
  if(!e.isPrimary)return;
  const b=stage.getBoundingClientRect();slider.value=(e.clientX-b.left)/b.width*100;split()
 }
 slider.addEventListener('pointerdown',e=>{
  if(!e.isPrimary||e.button!==0)return;
  e.preventDefault();slider.focus({preventScroll:true});slider.setPointerCapture(e.pointerId);setPointer(e)
 });
 slider.addEventListener('pointermove',e=>{if(slider.hasPointerCapture(e.pointerId)&&e.buttons)setPointer(e)});
 slider.ondblclick=()=>{slider.value=50;split()};
 window.addEventListener('keydown',e=>{
  if(e.metaKey||e.altKey||e.ctrlKey)return;
  if(e.key.toLowerCase()==='j')locate(index-1);
  if(e.key.toLowerCase()==='k')locate(index+1);
  if(e.key.startsWith('Arrow')&&document.activeElement!==slider&&['ArrowLeft','ArrowRight'].includes(e.key)){
    e.preventDefault();slider.value=+slider.value+(e.key==='ArrowLeft'?-6:6);split()
  }
 });
 window.addEventListener('hashchange',()=>{index=point();load()});
 new ResizeObserver(layout).observe(stage);
 window.addEventListener('resize',layout);
 index=point();load()
})();
