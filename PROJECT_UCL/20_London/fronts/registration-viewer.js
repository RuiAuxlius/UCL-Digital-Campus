'use strict';
(()=>{
 const $=id=>document.getElementById(id),group=[...document.querySelectorAll('[data-mode]')];
 const table=PLATE_BOOK,buttons=[],count=table.length,NS='http://www.w3.org/2000/svg';
 const temp=new URLSearchParams(location.search).has('dailies');
 const pad=t=>String(t).padStart(2,'0');
 let active=0,kind='split',own='',ref=true,ok=true,show=false;
 function pic(){return table[active]}
 function say(msg){$('warning').textContent=msg}
 function mode(t){
  if(!ref)t='model';
  if(!ok&&ref)t='photo';
  kind=t;const slide=t==='split',blend=t==='veil',val=t==='photo'?100:t==='model'?0:Number($('bar').value);
  $('bar').disabled=!slide;
  $('glass').style.setProperty('--cut',val+'%');$('ruler').hidden=!slide||val===0||val===100;
  $('paper').style.clipPath=blend?'none':'';
  $('paper').style.opacity=blend?Number($('fade').value)/100:1;
  $('paper').hidden=!ref;$('base').hidden=!ok;
  $('legend').hidden=blend;
  const lim=100*75/Math.max(1,$('glass').clientWidth);
  $('before').style.visibility=val>lim?'visible':'hidden';
  $('after').style.visibility=val<100-lim?'visible':'hidden';
  $('slider').hidden=!blend;
  $('bar').setAttribute('aria-valuetext','照片占 '+Math.round(val)+'%');
  for(const b of group)b.setAttribute('aria-pressed',String(b.dataset.mode===t));
  $('readout').hidden=!show||!!own;
  $('pins').style.display=show&&!own?'block':'none';
  $('targets').setAttribute('aria-pressed',String(show&&!own));
  $('targets').disabled=!!own;
 }
 function mark(tag,props){
  const elem=document.createElementNS(NS,tag);
  Object.entries(props).forEach(([k,v])=>elem.setAttribute(k,v));$('pins').append(elem);
 }
 function plot(){
  const d=pic();$('pins').replaceChildren();$('pins').setAttribute('viewBox','0 0 '+d.width+' '+d.height);
  const k=d.width/Math.max(1,$('glass').clientWidth),r=5.7*k;
  for(const [x,y,u,v,extra]of d.marks){
   const a={cx:x,cy:y,r};if(extra)a['stroke-dasharray']=(4*k)+' '+(2.1*k);
   const path='M'+(u-r*.74)+' '+v+'h'+(r*1.48)+'M'+u+' '+(v-r*.74)+'v'+(r*1.48);
   mark('circle',{...a,class:'aura'});mark('path',{d:path,class:'aura'});
   mark('circle',{...a,class:'spot'});mark('path',{d:path,class:'target'});
  }
 }
 function discard(){if(own){URL.revokeObjectURL(own);own=''}$('local').value=''}
 function loadPhoto(){
  const d=pic();ref=true;
  const [x,y,w,h]=own?[0,0,1,1]:d.crop,el=$('photo');
  Object.assign(el.style,{left:(-x/w*100)+'%',top:(-y/h*100)+'%',width:(100/w)+'%',height:(100/h)+'%',objectFit:own?'cover':'fill'});
  el.onerror=()=>{ref=false;say(own?'浏览器无法读这张照片，请换一张。':'本机没有这张参考图。可从来源页查看，或选择自己的照片。');mode('model')};
  el.src=own||d.ref;$('before').textContent=own?'自选照片':'现场';$('reset').hidden=!own;
  for(const id of ['web','note','metric','marks'])$(id).hidden=!!own;
  $('licence').hidden=!!own||!d.open;
  document.querySelector('.numbers').hidden=!!own;
 }
 function choose(i,push=true){
  discard();active=(i+count)%count;say('');ref=true;ok=true;
  const d=pic();$('cam').textContent='CAM '+d.id;$('count').textContent=pad(active+1)+'　/　'+pad(count);
  $('name').textContent=d.title;$('note').textContent=d.note;
  $('dimensions').textContent=d.width+' × '+d.height+' px';
  $('metric').textContent=d.rms!==null?'拟合偏差 '+d.rms.toFixed(1)+' px':'轮廓反投影';
  const reserved=d.marks.length-d.count;
  $('marks').textContent=(d.rms!==null?d.count+' 点拟合':'7 个定位点')+(reserved?' · '+reserved+' 点复核':'');
  $('glass').style.setProperty('--aspect',d.width/d.height);
  $('web').href=d.photo;$('web').textContent='参考图 · '+d.author+' ↗';
  const real='../proofs/South/Cycles/Between Two Gates '+d.id+'.png';
  const preview='../tests/LensesI/015-'+d.id+'.png';
  const im=$('render');
  function plate(proof){
   im.onerror=()=>{if(!proof){plate(true);return}ok=false;say('本机没有这张渲染，请按复建记录生成。');mode('photo')};
   im.style.objectFit=proof?'cover':'fill';im.src=proof?preview:real;
   $('after').textContent=proof?'试渲':'Cycles';
   $('original').href=im.src;$('original').textContent=proof?'查看宽幅试渲 ↗':'打开 Cycles 大图 ↗';
  }
  plate(temp);
  if(d.open)$('licence').textContent='照片 · CC BY-SA 4.0'+(i===1?' · 局部':'')+' ↗';
  loadPhoto();
  buttons.forEach((b,k)=>b.setAttribute('aria-pressed',String(k===active)));
  const b=buttons[active],p=$('row');
  if(b.offsetLeft-p.offsetLeft<p.scrollLeft||b.offsetLeft-p.offsetLeft+b.offsetWidth>p.scrollLeft+p.clientWidth)p.scrollLeft=b.offsetLeft-p.offsetLeft+(b.offsetWidth-p.clientWidth)*.5;
  plot();mode(kind);
  if(push)try{history.replaceState(null,'','#'+d.id)}catch{}
 }
 function initial(){const i=table.findIndex(d=>d.id===Number(location.hash.slice(1)));return i<0?6:i}
 table.forEach((d,i)=>{
  const el=document.createElement('button');el.type='button';el.textContent=d.title;el.onclick=()=>choose(i);
  $('row').append(el);buttons.push(el);
 });
 $('bar').oninput=()=>mode('split');$('fade').oninput=()=>mode('veil');
 $('prev').onclick=()=>choose(active-1);$('next').onclick=()=>choose(active+1);
 group.forEach(b=>b.onclick=()=>{if(b.dataset.mode==='split')$('bar').value='50';mode(b.dataset.mode)});
 $('targets').onclick=()=>{show=!show;plot();mode(kind)};
 $('local').onchange=e=>{
  const f=e.target.files[0];if(!f)return;
  if(!['image/jpeg','image/png','image/webp','image/avif'].includes(f.type)){say('请选择 JPEG、PNG、WebP 或 AVIF 照片。');return}
  discard();say('');own=URL.createObjectURL(f);loadPhoto();mode('split');
 };
 $('reset').onclick=()=>{discard();say('');loadPhoto();mode('split')};
 document.addEventListener('keydown',e=>{
  if(e.metaKey||e.altKey||e.ctrlKey||e.target.tagName==='INPUT')return;
  if(e.key==='ArrowRight')choose(active+1);
  if(e.key==='ArrowLeft')choose(active-1);
  if(['1','2','3','4'].includes(e.key))group[Number(e.key)-1].click();
 });
 addEventListener('resize',()=>{plot();mode(kind)});
 addEventListener('hashchange',()=>choose(initial(),false));
 addEventListener('pagehide',discard);
 choose(initial(),false);
})();
