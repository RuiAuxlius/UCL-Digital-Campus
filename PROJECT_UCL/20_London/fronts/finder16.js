'use strict';
(()=>{
 const $=k=>document.getElementById(k),data=FINDER.views,buttons=[],modes=[...document.querySelectorAll('[data-mode]')];
 const labels='压顶|铺地|入口底面|下层窗台|上层窗楣|折面檐口|吊灯中心|坐阶内边|坐阶外边|石阶左端|中间扶手脚线|坐阶底脚|扶手中心|左侧回转|上层立杆|外框|凸线|内楣|门套横缝|目录上沿|目录下沿|按钮|栏板转角|门框脚线|门套外缘|门洞|展柜侧壁|玻璃压条|底座|画幅上缘|画幅下缘|近侧展柜|拱顶|起拱点|窗台横杆|内圈|窗框|上部竖棂|下部竖棂|窗棂上端|窗棂下端|灯箱顶角|灯箱底角|灯箱接缝|挂钟|耳机|顶线|柜台|木门套|黄铜推板|出口标志|调音台|调音台中点|高处出口|楼座转角'.split('|');
 const names=new Map([...new Set(data.flatMap(d=>d.markers.map(m=>m.name)))].map((a,i)=>[a,labels[i]||a]));
 const pad=v=>String(v).padStart(2,'0');
 let index=0,mode='split',points=false,previous=false,lost=false;
 const survey=!!FINDER.survey||new URL(location.href).searchParams.has('rays');
 if(survey){points=true;mode='photo'}
 const plate=()=>data[index];
 function set(k,v){$(k).textContent=v}
 function svg(tag,attrs){
  const n=document.createElementNS('http://www.w3.org/2000/svg',tag);
  for(const k in attrs)n.setAttribute(k,attrs[k]);
  $('pins').append(n);
 }
 function draw(){
  const d=plate(),[w,h]=d.size,focus=+$('focus').value;
  const selected=d.markers[focus-1];
  $('pins').replaceChildren();$('pins').setAttribute('viewBox','0 0 '+w+' '+h);
  set('details','');if(!points)return;
  const unit=w/Math.max(1,$('glass').clientWidth),rs=unit*(focus?8:5.1);
  d.markers.forEach((m,i)=>{
   if(focus&&focus!==i+1)return;
   const [x,y]=!survey&&previous&&m.previous?m.previous:m.observed;
   const [u,v]=survey&&previous&&m.previous?m.previous:m.projected;
   const a={cx:x,cy:y,r:rs};
   const path='M'+(u-rs*.73)+' '+v+'h'+(rs*1.46)+'M'+u+' '+(v-rs*.73)+'v'+(rs*1.46);
   if(!m.in_fit)a['stroke-dasharray']=(3.7*unit)+' '+(2.4*unit);
   if(focus||Math.hypot(x-u,y-v)>2*rs)svg('line',{x1:x,y1:y,x2:u,y2:v,class:'vector'});
   for(const b of [0,1]){
    svg('circle',{...a,class:b?'spot':'aura'});
    svg('path',{d:path,class:b?'target':'aura'});
   }
  });
  if(selected){
   const m=selected,a=m.previous,b=m.observed;
   set('details',(m.in_fit?'拟合点':'单独复核')+'　•　照片 '+b.join(', ')+' px　•　偏差 '+
     (a?Math.hypot(a[0]-b[0],a[1]-b[1]).toFixed(1)+' → ':'')+m.delta.toFixed(1)+' px');
  }
 }
 function paint(){
  const d=plate(),compare=previous&&!survey;
  const t=survey?'photo':lost?'model':mode;
  const cut=t==='photo'?100:t==='model'?0:+$('bar').value;
  $('glass').style.setProperty('--cut',cut+'%');
  const title=compare?'修订前':'现场';
  for(const id of ['showA','before','left'])set(id,title);
  set('after',FINDER.test?'试渲':d.control?'修订后':'Cycles');
  set('what',compare&&d.previous_fit?'修订前投影':'照片读数');
  set('phase',survey&&previous?'修订前投影':d.previous_fit?'修订后投影':'模型投影');
  $('key').hidden=!d.separate;
  $('paper').hidden=lost;
  $('base').hidden=survey;
  $('paper').style.opacity=t==='veil'?+$('fade').value/100:1;
  $('paper').style.clipPath=t==='veil'?'none':'';
  $('bar').disabled=t!=='split';$('slider').hidden=t!=='veil';$('ruler').hidden=t!=='split'||cut===0||cut===100;
  $('bar').setAttribute('aria-valuetext',title+'占 '+Math.round(cut)+'%');
  $('legend').hidden=t==='veil'||survey;
  const edge=100*77/Math.max(1,$('glass').clientWidth);
  $('before').style.visibility=cut>edge?'visible':'hidden';
  $('after').style.visibility=cut<100-edge?'visible':'hidden';
  for(const b of modes){
   b.setAttribute('aria-pressed',String(b.dataset.mode===t));
   b.hidden=survey;
  }
  $('readout').hidden=!points;
  $('targets').setAttribute('aria-pressed',String(points));
  $('site').setAttribute('aria-pressed',String(!previous));
  $('repeat').setAttribute('aria-pressed',String(previous));
  $('pair').hidden=survey?!d.previous_fit:!d.control;
  draw();
 }
 function fill(){
  const d=plate(),c=d.control;
  $('paper').replaceChildren();
  const images=previous&&!survey?[{ref:c.path,wh:d.size}]:d.photos;
  for(const [i,p] of images.entries()){
   const image=document.createElement('img');
   image.alt=previous&&!survey?'修订前，同一台相机':'现场，第 '+(i+1)+' 页';
   image.style.width=(p.wh[0]/d.size[0]*100)+'%';
   image.onerror=()=>{if(!image.isConnected)return;lost=true;set('warning','本机缺少参考照片。可从来源页查看。');paint()};
   image.src=p.ref;$('paper').append(image);
  }
 }
 function stats(d){
  $('means').replaceChildren();$('prevCol').hidden=!d.previous_fit;
  for(const [k,term]of [['fit','拟合'],['separate','复核']]){
   if(!d[k])continue;
   const tr=document.createElement('tr'),a=d['previous_'+k];
   for(const v of [term+' '+d[k].n+' 点',a?a.rms.toFixed(1)+' px':null,d[k].rms.toFixed(1)+' px']){
    if(!v)continue;
    const td=document.createElement('td');td.textContent=v;tr.append(td);
   }
   $('means').append(tr);
  }
  set('hint',d.circle_probe?'挑台另取 '+d.circle_probe.n+' 处灯光拟合弧线。到曲线的均方根距离为 '+d.circle_probe.rms.toFixed(1)+' px。未对灯逐盏编号。':d.previous_fit?'两列均用同一台相机。复核点独立于这次拟合。':'数值按原照片像素计算。照片也曾用于建模。');
 }
 function choose(j,save=true){
  index=(j+data.length)%data.length;
  const d=plate();previous=false;lost=false;
  set('warning','');set('count',pad(index+1)+'　/　'+pad(data.length));
  set('cam','VF '+d.id+'　·　'+d.lens.toFixed(1)+' mm');
  set('dimensions',d.size.join(' × ')+' px');
  set('name',d.name);set('venue',d.site_label);set('note',d.caption);stats(d);
  $('glass').style.setProperty('--aspect',d.size[0]/d.size[1]);
  const cut={2701:6091,2702:6093,2703:6051,2704:6051,2705:6051,2706:6117,2707:6124}[d.id];
  const site=d.id<2703?'Student Centre':(d.id<2706?'Jeremy Bentham Room':'Bloomsbury Theatre');
  $('single').href='../../17_Exports/London/Workshop/Viewfinder/'+site+'.blend';
  $('illuminated').href='Light.html#'+[2901,2902,2906,2905,2804,2904,2807][index];
  const later=$('later');later.hidden=!([2702,2703,2704,2705,2707].includes(d.id));
  if(d.id===2707){
   later.href='Horseshoe.html';
   later.textContent='查看新楼座的轮廓和五点偏差 ↗';
  }else if(d.id===2702){
   later.href='../proofs/Halls/C8/Across the Japanese Garden.png';
   later.textContent='看玻璃门外的南回廊 · 1∶1 ↗';
  }else if(d.id>=2703&&d.id<=2705){
   later.href='Arcade.html';
   later.textContent='从讲台看两道拱 · 2804 ↗';
  }else later.removeAttribute('href');
  $('movieLink').href='../video/Campus/index.html#take'+cut+'-25-4k';
  set('web',d.credit+' ↗');$('web').href=d.url;
  $('focus').replaceChildren(new Option('全部 '+d.markers.length+' 处',0));
  d.markers.forEach((m,i)=>$('focus').add(new Option(pad(i+1)+'　'+names.get(m.name),i+1)));
  $('original').hidden=survey;$('alt').hidden=survey||!d.control;
  if(!survey){
   $('render').onerror=()=>{set('warning','本机缺少这一帧。请查看工程文件。');mode='photo';paint()};
   $('render').src=d.video.path;$('original').href=d.video.path;
   set('original','Cycles　'+d.video.long+' px　/　'+d.video.spp+' 采样 ↗');
   if(d.control)$('alt').href=d.control.path;
  }else{
   set('warning','参照研究　·　照片上叠加相机投影');
   set('site','本次');set('repeat','修订前');
   $('pair').querySelector('span').textContent='十字投影';
  }
  buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===index)));
  const row=$('row'),b=buttons[index],base=row.getBoundingClientRect(),rect=b.getBoundingClientRect();
  if(rect.left<base.left||rect.right>base.right)row.scrollLeft+=rect.left-base.left+(rect.width-base.width)*.5;
  fill();paint();
  if(save)try{history.replaceState(null,'','#'+d.id)}catch{}
 }
 function toggle(){
  previous=!previous;lost=false;
  if(!survey){if(mode==='model')mode='split';fill()}
  else points=true;
  paint();
 }
 data.forEach((d,j)=>{
  const el=document.createElement('button'),n=document.createElement('small');
  n.textContent=pad(j+1);el.append(n,d.name);el.onclick=()=>choose(j);
  buttons.push(el);$('row').append(el);
 });
 for(const b of modes)b.onclick=()=>{mode=b.dataset.mode;if(mode==='split')$('bar').value=50;paint()};
 $('prev').onclick=()=>choose(index-1);$('next').onclick=()=>choose(index+1);
 $('site').onclick=()=>{if(previous)toggle()};$('repeat').onclick=()=>{if(!previous)toggle()};
 $('targets').onclick=()=>{points=!points;paint()};
 $('bar').oninput=$('fade').oninput=paint;$('focus').onchange=draw;
 document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey||['INPUT','SELECT'].includes(e.target.tagName))return;
  if(e.key==='ArrowLeft')choose(index-1);
  if(e.key==='ArrowRight')choose(index+1);
  if(!survey&&/^[1234]$/.test(e.key))modes[+e.key-1].click();
  if(e.key.toLowerCase()==='p')$('targets').click();
 });
 function initial(){
  let j=data.findIndex(a=>a.id===+location.hash.slice(1));
  choose(j<0?1:j,false);
 }
 addEventListener('hashchange',initial);addEventListener('resize',paint);
 initial();
})();
