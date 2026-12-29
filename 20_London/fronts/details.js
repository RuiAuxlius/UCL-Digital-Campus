'use strict';
(()=>{
 const $=k=>document.getElementById(k), put=(k,s)=>{$(k).textContent=s};
 const app=HALLS, chapters=app.sets, byId=new Map(), entries=[];
 for(const [index,c]of chapters.entries())for(const [number,d]of c.plates.entries()){
   const v={index,number,c,d};entries.push(v);byId.set(d.id,v);
 }
 const board=$('board'),frame=$('film'),present=$('now'),prior=$('before'),divider=$('compareMark'),cut=$('cut'),modal=$('journal');
 const rail=$('frames'),n2=x=>String(x).padStart(2,'0'),clamp=(a,b,c)=>Math.min(Math.max(a,b),c);
 const px=n=>n+'px',size=(el,x,y,w,h)=>{
   Object.assign(el.style,{left:px(x),top:px(y),width:px(w),height:px(h)});
 };
 const el=(tag,t)=>{const node=document.createElement(tag);if(t!=null)node.textContent=t;return node};
 const btn=(label,action)=>{const node=el('button');node.type='button';node.setAttribute('aria-label',label);node.onclick=action;return node};
 const press=(node,val)=>node.setAttribute('aria-pressed',String(val));
 let item=null,version=0,comparison=false,mode='fit',box=null,cx=.5,cy=.5,s=1,drag=null,tap=null,pinch=null;
 const touches=new Map();
 const draft=app.mode!=='print';
 const fit=()=>Math.min(board.clientWidth/item.d.w,board.clientHeight/item.d.h);
 const activate=(id,pair=false)=>{
   if(!byId.has(id))return;
   const hash='#'+id+(pair?'-compare':'');
   if(location.hash===hash){openCurrent();return}
   location.hash=hash;
 };
 const step=delta=>{
   const idx=entries.indexOf(item);
   activate(entries[(idx+delta+entries.length)%entries.length].d.id);
 };
 function layout(){
  if(!item||!board.clientWidth||!board.clientHeight)return;
  const {w,h}=item.d, W=board.clientWidth,H=board.clientHeight;
  if(mode!=='custom')s=mode==='fit'?fit():(mode==='one'?1:2)/devicePixelRatio;
  const dw=w*s,dh=h*s;
  const left=dw>W+.001?clamp(W*.5-cx*dw,W-dw,0):(W-dw)*.5;
  const top=dh>H+.001?clamp(H*.5-cy*dh,H-dh,0):(H-dh)*.5;
  cx=(W*.5-left)/dw;cy=(H*.5-top)/dh;
  const big=dw>W+.1||dh>H+.1;
  size(frame,left,top,dw,dh);
  board.classList.toggle('big',big);
  box={dw,dh,left,top,W,H,big,x1:Math.max(0,left),y1:Math.max(0,top),vw:Math.min(W,dw),vh:Math.min(H,dh)};
  press($('fit'),mode==='fit');press($('one'),mode==='one');press($('two'),mode==='two');
  board.dataset.scale=(s*devicePixelRatio).toFixed(4);
  const map=$('map');map.hidden=!big||comparison;
  if(!map.hidden){
   const a=Math.min(1,138/w,95/h,(W*.24)/w),wi=Math.round(w*a),he=Math.round(h*a);
   map.style.width=px(wi);map.style.height=px(he);
   size(map.querySelector('span'),Math.max(-left,0)*wi/dw,Math.max(0,-top)*he/dh,wi*Math.min(1,W/dw),he*Math.min(1,H/dh));
  }
  if(comparison)split();
 }
 function split(){
  if(!box||!comparison)return;
  const {vw,vh,x1,y1,left,dw}=box,k=clamp(Number(cut.value)/100,0,1);
  size(divider,x1,y1,vw,vh);size(cut,x1,y1,vw,vh);
  $('edge').style.left=(100*k)+'%';
  prior.style.setProperty('--clip',100*(x1+vw*k-left)/dw+'%');
  $('old').hidden=vw*k<141;$('new').hidden=vw*(1-k)<68;
 }
 function zoom(k,anchor){
  if(!item||!box)return;
  const x=anchor?.x??box.W/2,y=anchor?.y??box.H/2;
  const fx=(x-box.left)/box.dw,fy=(y-box.top)/box.dh;
  mode=typeof k==='number'?'custom':k;
  s=mode==='custom'?clamp(k,Math.min(fit(),1/devicePixelRatio),Math.max(fit()*3,4/devicePixelRatio)):mode==='fit'?fit():(mode==='one'?1:2)/devicePixelRatio;
  if(Math.abs(s-fit())<.0001&&mode==='custom')mode='fit';
  cx=mode==='fit'?.5:fx+(.5*box.W-x)/s/item.d.w;
  cy=mode==='fit'?.5:fy+(.5*box.H-y)/s/item.d.h;
  layout();
 }
 function enlarge(point){
   if(mode!=='fit'){zoom('fit');return}
   zoom(fit()*devicePixelRatio<.77?'one':Math.max(fit()*1.99,1.6/devicePixelRatio),point);
 }
 function slide(dx,dy){
  if(!box)return;
  cx-=dx/box.dw;cy-=dy/box.dh;
  layout();
 }
 function focusMode(on){
  document.body.classList.toggle('focus',on);$('restore').hidden=!on;
  press($('stage'),on);
  for(const el of document.querySelectorAll('header,.place,.caption,.strip,footer'))el.inert=on;
  if(on){board.focus({preventScroll:true})}else $('stage').focus({preventScroll:true});
  requestAnimationFrame(layout);
 }
 const focused=()=>document.body.classList.contains('focus');
 function ensureInStrip(index){
  const a=rail.children[index];if(!a)return;
  const x=a.offsetLeft+a.offsetWidth*.5-rail.clientWidth*.5;rail.scrollLeft=x;
 }
 function chapter(q){
   const {c}=q;
   put('work',c.name);put('chapter',c.en);
   put('kind',draft?'试渲':'Cycles · 16 bit');
   put('size',Math.round(c.bytes/1e6)+' MB');
   $('blend').href=c.blend;$('record').href=c.report;
   $('sites').querySelectorAll('button').forEach((b,i)=>press(b,q.index===i));
   rail.replaceChildren();
   for(const [j,d]of c.plates.entries()){
     const b=btn(d.id+' '+d.title,()=>activate(d.id));
     b.title=d.title;b.dataset.id=d.id;
     const img=el('img');img.alt='';img.src=d.small;img.draggable=false;
     b.append(img,el('span',n2(j+1)+'　'+d.id));rail.append(b);
   }
   put('code',n2(q.index+1));put('jtitle',c.name);
   for(const [k,v]of Object.entries({lead:c.lead,detail:c.detail,basis:c.basis,move:c.movement}))put(k,v);
   put('routes','在 UCL London 中可查找附近路线 '+c.routes.join('、')+'。路线号和上面的场景号分别使用。');
   put('help','打开 '+c.en+'.blend，从顶栏的场景菜单选择下列机位。部分机位只在工程内保留。长边为 3840 像素，初始试拍比例为 50%。');
   $('links').replaceChildren();
   for(const [text,url]of c.ref){
     const link=el('a',text+' ↗');link.href=url;link.target='_blank';link.rel='noopener';$('links').append(link)
   }
   const list=$('scenes');list.replaceChildren();
   for(const d of [...c.views].sort((a,b)=>a.id-b.id)){
    const a=d.shown?btn('查看 '+d.title,()=>{modal.close();activate(d.id)}):el('div');
    a.append(el('small',d.id),el('span',d.title),el('em',d.shown?'查看 →':'工程内'));
    list.append(a);
   }
 }
 async function decoded(img,src){
   img.src=src;await img.decode();if(!img.naturalWidth)throw new Error(src);
 }
 async function openCurrent(){
  const [n,cmp]=location.hash.slice(1).split('-'),next=byId.get(Number(n))||entries[0];
  const {c,d}=next,fresh=next!==item;
  const request=++version;
  const change=next.c!==item?.c;
  item=next;
  if(change)chapter(item);
  document.title=d.title+' · '+c.name+' · UCL';
  comparison=cmp==='compare'&&!!d.prior;
  if(fresh){mode='fit';cx=cy=.5;cut.value='50';tap=drag=pinch=null;touches.clear()}
  board.parentElement.dataset.orientation=d.w<d.h?'portrait':d.w/d.h>1.75?'wide':'landscape';
  for(const [i,b]of Array.from(rail.children).entries())press(b,i===item.number);
  put('title',d.title);put('caption',d.text);
  put('position',n2(item.number+1)+' / '+n2(c.plates.length));
  put('dimension',d.w+' × '+d.h);put('optics',d.lens.toFixed(1)+' mm');
  put('info',(draft?'低采样试渲 · 画面和机位可能与工程略有差异':'原尺寸 PNG · '+d.samples+' 次采样上限')+'　/　'+app.total+' 张图　·　31 个机位　·　4 份工程');
  $('original').href=d.image;$('original').textContent=draft?'打开试渲 ↗':'打开原图 ↗';
  $('loading').hidden=false;put('loading','正在读图');board.setAttribute('aria-busy','true');
  present.alt=d.title+'。'+d.text;
  $('mini').src=d.image;
  $('compare').hidden=!d.prior;$('compareJump').hidden=!!d.prior||!item.c.compare;
  press($('compare'),comparison);
  $('compare').querySelector('span').textContent=comparison?'结束对照':d.prior?.alternate?'乐池对照':'前后对照';
  $('comparison').hidden=!comparison;
  prior.hidden=divider.hidden=cut.hidden=true;
  if(comparison){
   put('new',d.prior.alternate?'常规 · 545 席':'本次');
   put('comparison',(d.prior.alternate?'左侧是音乐会，右侧是访谈。':'左侧为 '+d.prior.label+'，右侧为本次画面。')+d.prior.note+'。');
   put('old',d.prior.label);prior.alt=d.prior.label+' 对照画面';
  }else prior.removeAttribute('src');
  layout();requestAnimationFrame(()=>ensureInStrip(next.number));
  try{
   const work=decoded(present,d.image);
   await Promise.all(comparison?[work,decoded(prior,d.prior.image)]:[work]);
   if(request!==version)return;
   prior.hidden=divider.hidden=cut.hidden=!comparison;
   board.dataset.id=d.id;
   layout();$('loading').hidden=true;
  }catch(error){
   if(request!==version)return;
   put('loading','没有读到图片，请确认本地 proofs 与 tests 目录是否完整。');
   console.error(error);
  }finally{
   if(request===version)board.setAttribute('aria-busy','false');
  }
 }
 function local(e){
   const rect=board.getBoundingClientRect();
   return {x:e.clientX-rect.left,y:e.clientY-rect.top};
 }
 function moveCut(point){
   cut.value=String(Math.round(100*clamp((point.x-box.x1)/box.vw,0,1)));split();
 }
 const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
 function begin(e){
   if(e.target.closest('button')||e.button!==0||!box)return;
   const p=local(e);touches.set(e.pointerId,p);
   if(touches.size===2){
     const [a,b]=touches.values();drag=null;tap=null;pinch=dist(a,b);return;
   }
   if(touches.size!==1)return;
   const line=box.x1+Number(cut.value)*box.vw/100;
   const splitDrag=comparison&&(!box.big||Math.abs(p.x-line)<24);
   drag={id:e.pointerId,first:p,last:p,moved:false,split:splitDrag};
   if(splitDrag){
     board.setPointerCapture(e.pointerId);
     moveCut(p);
   }else if(box.big){board.setPointerCapture(e.pointerId);board.classList.add('moving')}
 }
 function move(e){
  if(!touches.has(e.pointerId))return;
  const p=local(e);touches.set(e.pointerId,p);
  if(pinch&&touches.size===2){
   const [a,b]=touches.values(),gap=dist(a,b);
   zoom(s*gap/pinch,{x:(a.x+b.x)*.5,y:(a.y+b.y)*.5});pinch=gap;return
  }
  if(!drag||drag.id!==e.pointerId)return;
  if(dist(drag.first,p)>5)drag.moved=true;
  if(drag.split)moveCut(p);
  else if(box.big)slide(p.x-drag.last.x,p.y-drag.last.y);
  drag.last=p;
 }
 function release(e){
  board.classList.remove('moving');
  touches.delete(e.pointerId);
  if(touches.size<2)pinch=null;
  if(!drag||drag.id!==e.pointerId)return;
  const old=drag;drag=null;
  if(e.type!=='pointerup')return;
  const p=local(e),dt=performance.now();
  if(!old.moved&&!old.split){
   if(tap&&dt-tap.t<358&&dist(tap,p)<27){enlarge(p);tap=null}
   else tap={t:dt,...p};
  }else{
   tap=null;
   if(!old.split&&!box.big&&e.pointerType==='touch'&&Math.abs(p.x-old.first.x)>48&&Math.abs(p.y-old.first.y)<45)step(p.x<old.first.x?1:-1);
  }
 }
 board.addEventListener('pointerdown',begin);
 board.addEventListener('pointermove',move);
 board.addEventListener('pointerup',release);
 board.addEventListener('pointercancel',release);
 board.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&!board.hasPointerCapture(e.pointerId))release(e)});
 board.addEventListener('wheel',e=>{
  if(!e.ctrlKey&&!e.metaKey&&!box?.big&&!focused())return;
  if(!box)return;
  e.preventDefault();zoom(s*Math.exp(-clamp(e.deltaY*.003,-.65,.65)),local(e));
 },{passive:false});
 cut.oninput=split;
 for(const k of ['fit','one','two'])$(k).onclick=()=>zoom(k);
 $('stage').onclick=()=>focusMode(!focused());$('restore').onclick=()=>focusMode(false);
 $('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
 $('compare').onclick=()=>activate(item.d.id,!comparison);
 $('compareJump').onclick=()=>activate(item.c.compare,true);
 $('notes').onclick=()=>{modal.showModal();modal.scrollTop=0};
 $('dismiss').onclick=()=>modal.close();
 modal.addEventListener('click',e=>{if(e.target===modal)modal.close()});
 document.addEventListener('keydown',e=>{
   if(modal.open||e.ctrlKey||e.metaKey||e.altKey||e.target===cut&&['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;
   const k=e.key.toLowerCase();
   if(k==='escape'){
    if(focused())focusMode(false);else if(mode!=='fit')zoom('fit');else if(comparison)activate(item.d.id);
   }else if(k==='f')focusMode(!focused());
   else if(k==='c')activate(item.c.compare,!comparison);
   else if(k==='0'||k==='1'||k==='2')zoom(['fit','one','two'][Number(k)]);
   else if(k==='+'||k==='=')zoom(s*1.32);
   else if(k==='-')zoom(s/1.32);
   else if(k==='arrowleft'||k==='arrowright'){
     const j=k==='arrowleft'?-1:1;
     if(!e.shiftKey&&box?.big)slide(-j*92,0);else step(j);
   }else if(box?.big&&(k==='arrowup'||k==='arrowdown'))slide(0,k==='arrowup'?92:-92);
   else return;
   e.preventDefault();
 });
 for(const [i,c]of chapters.entries()){
   const b=btn(c.cn,()=>activate(c.plate));b.append(el('small',n2(i+1)),el('span',c.cn));$('sites').append(b);
 }
 const resize=new ResizeObserver(layout);resize.observe(board);
 addEventListener('resize',()=>{layout();if(item)ensureInStrip(item.number)});
 addEventListener('hashchange',openCurrent);
 if(!byId.has(parseInt(location.hash.slice(1),10)))location.replace('#'+entries[0].d.id);
 openCurrent();
})();
