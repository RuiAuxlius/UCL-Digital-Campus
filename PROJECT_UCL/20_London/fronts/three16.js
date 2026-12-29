'use strict';
(()=>{
 const $=s=>document.querySelector(s), sets=window.ROOMS.sections, rail=$('.rail'),menu=$('.sections');
 const slice=$('#cut'), photos=$('#duet'),wide=$('#one'),uv=$('#wipe');
 let where=0,j=0,mode='compare',dusk=false,trace=false,z=1;
 const singleFrame=$('#one img'),btn=$('#trace');
 function magnify(x=.5,y=.5){
    singleFrame.style.setProperty('transform-origin',(100*x)+'% '+(100*y)+'%');
    singleFrame.style.transform='scale('+z+')';
    singleFrame.classList.toggle('closeup',z>1);
 }
 function pin(e,swap){
    const a=wide.getBoundingClientRect();
    if(swap)z=z===1?Math.max(1.85,Math.min(6,singleFrame.naturalWidth/a.width)):1;
    magnify(Math.max(.01,Math.min(.99,(e.clientX-a.x)/a.width)),Math.max(.01,Math.min(.99,(e.clientY-a.y)/a.height)));
 }
 singleFrame.onclick=e=>pin(e,true);
 singleFrame.onpointermove=e=>{if(z>1)pin(e,false)};
 singleFrame.onpointerleave=()=>{if(z>1){z=1;magnify()}};
 btn.onclick=()=>{trace=!trace;dusk=false;page()};
 const firstClick=Number(location.hash.slice(1)),thumbs=[];
 const byId=(id)=>sets.findIndex(v=>v.views.some(x=>x.id===id));
 const slide=()=>uv.style.setProperty('--split',slice.value/10+'%');
 const pad=n=>String(n).padStart(2,'0');
 slice.oninput=slide;slide();
 function page(){
  const pack=sets[where],item=pack.views[j],ref=item.source;
  if(mode==='real'&&!ref)mode='compare';
  z=1;magnify();if(!item.trace)trace=false;
  const real=mode==='real',single=mode==='single';
  for(const id of ['compare','real','single'])$('#'+id).setAttribute('aria-pressed',String(id===mode));
  $('#addr').textContent=pack.street+'   /   '+pad(j+1)+' of '+pad(pack.views.length);
  $('h2').textContent=item.name;document.title=pack.en+' · Three Halls';
  $('#number').textContent='CAM  '+item.id;$('#optics').textContent=item.lens+' mm';
  $('#remark').textContent=item.caption||(real?'对照现场的比例与主要构件。':pack.intro);
  $('#limits').textContent=real?ref.limit:single?'点击画面放大，移动查看细节。原尺寸可单独打开。':'左右拖动分界线，对比同一视角的两个版本。';
  $('#limits').hidden=!$('#limits').textContent;
  uv.hidden=mode!=='compare';photos.hidden=!real;wide.hidden=!single;
  if(real){
   const shots=photos.querySelectorAll('img');shots[0].src=ref.path;shots[1].src=item.day||item.now;
   shots[0].alt='现场参考 · '+item.name;shots[1].alt='渲染 · '+item.name;
   $('#source').textContent=ref.credit+' ↗';$('#source').href=ref.url
  }else if(single){
   const f=(trace&&item.trace.path)||(dusk&&item.eve)||item.day||item.now;
   btn.hidden=!item.trace;btn.setAttribute('aria-pressed',String(trace));btn.textContent=trace?'切换至 Metal':'查看 Cycles';
   if(trace)$('#limits').textContent='Blender Cycles · '+item.trace.samples+' 采样上限。镜头取自同一工程，光源、活动人物与色彩配置各自独立。';
   $('#one img').src=f;$('#one a').href=f;$('#one a').textContent=(f!==item.now?'4K ':'')+'原尺寸 ↗';
   $('#time').hidden=!item.eve;$('#time').textContent=dusk?'切换至白天':'切换至夜景'
  }else{
   $('#old').src=item.old;$('#new').src=item.now;
  }
  const fid=({2601:2701,2014:2702,2005:2702,2631:2702,2643:2703,2646:2704,2645:2705,2698:2706,2696:2707})[item.id]||({ 'Student Centre':2702,'Jeremy Bentham Room':2704,'Bloomsbury Theatre':2706 })[pack.en];
  $('#finder').href='Viewfinder.html#'+fid;
  for(const [tag,url] of [['solid',pack.solid],['exhibit',pack.exhibit],['localstudy',pack.case]]){
   $('#'+tag).hidden=!url;if(url)$('#'+tag).href=url;
  }
  $('#module').href=pack.work;$('#module span').textContent='新增构件';$('#info').href=pack.info;
  for(const [ix,el]of thumbs.entries()){
   el.setAttribute('aria-pressed',String(ix===j));el.hidden=real&&!pack.views[ix].source;
  }
  for(const [ix,el]of Array.from(menu.children).entries())el.setAttribute('aria-pressed',String(ix===where));
  rail.scrollLeft=thumbs[j].offsetLeft-rail.offsetLeft+thumbs[j].clientWidth/2-rail.clientWidth/2;
  try{history.replaceState(null,'','#'+item.id)}catch{}
 }
 function show(i,id){
  const panel=sets[i];where=i;dusk=false;trace=false;
  j=Math.max(0,panel.views.findIndex(x=>x.id===(id||panel.cover)));
  if(mode==='real'&&!panel.views[j].source)j=panel.views.findIndex(x=>x.source);
  rail.replaceChildren();thumbs.length=0;
  for(const [n,x]of panel.views.entries()){
   const el=document.createElement('button'),img=new Image(),tag=document.createElement('span');
   el.type='button';img.alt=x.name;img.loading='lazy';img.decoding='async';img.src=x.now;
   tag.textContent=x.id;el.title=x.name;el.append(img,tag);
   if(x.source){const m=document.createElement('em');m.textContent='有现场图';el.append(m)}
   el.onclick=()=>{j=n;page()};rail.append(el);thumbs.push(el)
  }
  page()
 }
 sets.forEach((item,i)=>{
  const el=document.createElement('button');el.type='button';
  const number=document.createElement('b'),title=document.createElement('span'),zh=document.createElement('em');
  number.textContent=pad(i+1);title.textContent=item.en;zh.textContent=item.zh;
  el.append(number,title,zh);el.onclick=()=>show(i);menu.append(el)
 });
 function move(d){
  const items=sets[where].views;
  for(let t=0;t<items.length;t++){
   j=(j+d+items.length)%items.length;
   if(mode!=='real'||items[j].source)break;
  }
  page()
 }
 $('#prev').onclick=()=>move(-1);$('#next').onclick=()=>move(1);
 $('#time').onclick=()=>{dusk=!dusk;trace=false;page()};
 $('#compare').onclick=()=>{mode='compare';page()};
 $('#single').onclick=()=>{mode='single';page()};
 $('#real').onclick=()=>{
  mode='real';const a=sets[where].views;
  if(!a[j].source)j=a.findIndex(x=>x.source);
  page()
 };
 addEventListener('keydown',e=>{
  if(e.target.closest("#screening")||e.target===slice||e.metaKey||e.altKey||e.ctrlKey||e.repeat)return;
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
   e.preventDefault();move(e.key==='ArrowLeft'?-1:1)
  }
 });
 addEventListener('hashchange',()=>{
  const k=Number(location.hash.slice(1)),i=byId(k);if(i!==-1)show(i,k);
 });
 const anchor=location.hash.slice(1);
 const performance=window.ROOMS.show,screen=$('#screening');
 if(performance){
  const film=$('#ribbon'),sound=$('#sound'),tray=$('#places'),message=$('#listening');
  screen.hidden=false;$('#openFilm').hidden=false;
  film.poster='../video/Campus/Overtones.jpg';
  film.src='../video/Campus/Before the Curtain.mp4';
  const cues=[...screen.querySelectorAll('[data-shot]')];
  function tab(){
   const pos=film.currentTime;
   const n=cues.filter(el=>performance.starts[el.dataset.shot]<=pos+.0001).length-1;
   cues.forEach((el,i)=>el.setAttribute('aria-current',String(n===i)))
  }
  for(const el of cues){
   el.onclick=()=>{
    sound.pause();
    const seconds=performance.starts[el.dataset.shot];
    film.currentTime=seconds;
    film.play().catch(()=>{});tab()
   }
  }
  for(const event of ['timeupdate','seeked','loadedmetadata'])film.addEventListener(event,tab);
  film.onplay=()=>sound.pause();
  tab();
  const rows=performance.takes;
  for(let n=0;n<3;n++){
   const box=document.createElement('div'),item=document.createElement('strong');
   item.textContent=sets[n].en;box.append(item);
   for(const sample of rows.slice(1+n*2,3+n*2)){
    const btn=document.createElement('button');btn.type='button';
    btn.textContent=sample.name;btn.dataset.listen=sample.shot;
    btn.setAttribute('aria-pressed','false');box.append(btn)
   }
   tray.append(box)
  }
  const keys=[...screen.querySelectorAll('[data-listen]')];
  function select(n,play){
    const sample=rows[n];
    keys.forEach((el,i)=>el.setAttribute('aria-pressed',String(i===n)));
    sound.src='../acoustics/Halls/'+sample.file;
    message.textContent=n?sample.name+'　/　距声源约 '+sample.metres.toFixed(1)+' m　/　首段反射约 '+sample.delay+' ms':'近录钢琴　/　未加入模型的反射声';
    if(play){film.pause();sound.play().catch(()=>{})}
  }
  keys.forEach((el,n)=>el.onclick=()=>select(n,true));
  sound.onplay=()=>film.pause();
  $('#listen').ontoggle=()=>{if(!$('#listen').open)sound.pause()};
  select(0,false);
 }
 const showAnchor=(anchor==='screening'&&performance)||anchor==='files'||(anchor==='listen'&&performance);
 if(byId(firstClick)!==-1)show(byId(firstClick),firstClick);
 else show(0);
 if(showAnchor){
  if(anchor==='listen')$('#listen').open=true;
  history.replaceState(null,'','#'+anchor);
  requestAnimationFrame(()=>document.getElementById(anchor).scrollIntoView({block:'start'}))
 }
})();
