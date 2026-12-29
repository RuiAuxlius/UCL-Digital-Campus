'use strict';
const $=id=>document.getElementById(id),all=q=>document.querySelectorAll(q);
const hours=[],wanted=new Map(),camera=new Pivot(),pointer=new Map();
let site=null,mapView=null,plume=null,metric=0,time=30,selected=0,place='wilkins',running=false,drag=null,dirty=true,queue=0,playhead=0,modelReady=false;
const pad=i=>Math.floor(i).toString().padStart(2,'0');
const clockText=i=>pad(Math.round(i*30)/60)+':'+pad(Math.round(i*30)%60);
const format=(x,d)=>x.toFixed(d).replace(/^-/,'−');
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function fail(message){
 $('loading').hidden=false;
 $('loading').textContent=message;
 $('loading').style.background='#0b141ce8';$('loading').style.padding='20px'
}
function pull(label){
 if(wanted.has(label))return wanted.get(label).promise;
 let go,stop;
 const promise=new Promise((ok,no)=>{go=ok;stop=no});
 wanted.set(label,{promise,go,stop});
 const s=document.createElement('script');
 s.src='snapshots/'+label+'.js';
 s.onerror=()=>stop(Error('无法读取 '+s.src));
 s.onload=()=>s.remove();document.body.append(s);
 return promise
}
async function quadRead(label,expected,b64){
 const pending=wanted.get(label);
 try{
  const raw=atob(b64),b=new Uint8Array(raw.length);
  for(let j=0;j<b.length;j++)b[j]=raw.charCodeAt(j);
  const stream=new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'));
  const planes=new Uint8Array(await new Response(stream).arrayBuffer());
  if(planes.length!==expected||expected%OBS.samples!==0)throw Error('invalid bytes '+label);
  const n=OBS.samples,stride=expected/n,target=new Uint8Array(expected);
  for(let ch=0;ch<stride;ch++){
   let off=ch;for(let i=n*ch;i<n*(ch+1);i++,off+=stride)target[off]=planes[i];
  }
  if(label[0]==='t'){
   const i=Number(label.slice(1)),words=new Uint32Array(target.buffer);
   if(i%6){
    const before=await hour(i-1);
    for(let j=0;j<n;j++)words[j]=(words[j]+before[j])>>>0;
   }
   hours[i]=words;pending.go(words)
  }else pending.go(target)
 }catch(error){pending.stop(error)}
}
function hour(i){return hours[i]||pull('t'+pad(i))}
function sample(i,id=selected,mode=metric){
 if(mode>2)return site.v[2*id+mode-3];
 let a=Math.floor(i),b=Math.min(48,a+1);
 if(!hours[a])return NaN;
 let A=readValue(hours[a][id],mode);
 return hours[b]?mix(A,readValue(hours[b][id],mode),i-a):A
}
function palette(key){
 metric=key;
 const m=MODES[key];
 for(let b of all('[data-m]'))b.setAttribute('aria-pressed',String(Number(b.dataset.m)===key));
 $('keyName').textContent=$('metricName').textContent=m.name;
 $('keyUnit').textContent=$('unit').textContent=m.unit;
 $('bar').style.background='linear-gradient(90deg,'+m.col.map(h=>'#'+h).join(',')+')';
 $('ticks').replaceChildren();
 for(let j=0;j<=4;j++){
  let p=document.createElement('span');p.textContent=format(mix(m.lo,m.hi,j*.25),0);$('ticks').append(p);
 }
 if(key===3&&!reduce)$('stream').checked=true;
 if(key!==3)$('stream').checked=false;
 resetTrails();drawPanel();update();
}
function resetTrails(){
 if(!plume)return;
 plume.active=$('stream').checked;
 plume.size();
 if(plume.active)requestFrame()
}
function drawPanel(){
 if(!site)return;
 const here=site.station(selected),r=place?OBS.stations[place]:null;
 $('site').value=place||'custom';
 $('location').textContent=OBS.material[here.material]+'  ·  标高 '+here.coord[2].toFixed(2)+' m';
 $('floater').replaceChildren();
 const n=document.createElement('span');n.textContent=r?r.z:here.wall?'立面':'水平面';
 const b=document.createElement('b');b.id='floatText';
 $('floater').append(n,b);
 $('readings').replaceChildren();
 for(let j=0;j<MODES.length;j++){
  if(j===metric)continue;
  const v=MODES[j],item=document.createElement('button');
  item.type='button';item.dataset.k=j;
  item.innerHTML='<span class="name">'+v.name+'</span><span><span class="num" id="r'+j+'"></span> <span class="unit">'+v.unit+'</span></span>';
  item.addEventListener('click',()=>palette(j));$('readings').append(item);
 }
 const back=here.wall||here.coord[2]>2.80?'室内':'深层土壤';
 $('note').textContent=[
  '气温固定在 17.5 °C。选取相对两翼，对比日照峰值和表面升温之间的时间差。',
  '短波辐照度包括直射和天空散射。立面还计入邻近水平面的部分反射。',
  '正值表示热量穿过构件背面进入'+back+'，负值代表热量从'+back+'流向外侧。',
  '读数取 24 次风场快照的平均向量长度。风迹沿水平分量前进，风场在本次全天实验中固定。',
  '今天 24 小时入射短波辐射的总量。按 10 分钟的太阳位置和每个热时间步累加。'
 ][metric];
 $('plot').style.cursor=metric<3?'crosshair':'default';
 drawReadings()
}
function drawReadings(){
 if(!site)return;
 for(let k=0;k<5;k++){
  let t=sample(time,selected,k);
  const str=Number.isFinite(t)?format(t,MODES[k].d):'…';
  if(k===metric){
   $('value').textContent=str;
   $('floatText').textContent=str+' '+MODES[k].unit;
  }else $('r'+k).textContent=str
 }
 const theta=time,s=Math.floor(theta),u=Math.min(48,s+1);
 $('time').textContent=clockText(theta);
 $('hour').value=Math.round(theta);
 $('hour').setAttribute('aria-valuetext',clockText(theta)+' UTC');
 $('elevation').textContent=format(mix(OBS.sky[s].altitude_deg,OBS.sky[u].altitude_deg,theta-s),1)+'°';
 chart();solar();
}
function ctx(id){
 const el=$(id),r=el.getBoundingClientRect(),d=Math.min(window.devicePixelRatio||1,2);
 const w=Math.max(1,r.width),h=Math.max(1,r.height),ww=Math.ceil(w*d),hh=Math.ceil(h*d);
 if(el.width!==ww||el.height!==hh){el.width=ww;el.height=hh}
 const g=el.getContext('2d');
 g.setTransform(ww/w,0,0,hh/h,0,0);g.clearRect(0,0,w,h);
 g.font='10px SFMono-Regular,Consolas,monospace';g.textBaseline='middle';
 return [g,w,h]
}
function path(g,points,colour,weight=1.2){
 if(!points.length)return;
 g.beginPath();g.strokeStyle=colour;g.lineWidth=weight;
 g.moveTo(...points[0]);for(let j=1;j<points.length;j++)g.lineTo(...points[j]);
 g.stroke()
}
function dot(g,x,y,col,r=3.2){
 g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=col;g.fill()
}
function chart(){
 const [g,w,h]=ctx('chart'),m=MODES[metric],note=$('occurrence');
 const l=4,r=w-8,b=h-19,t=14;
 const X=i=>mix(l,r,i/48);
 if(metric>=3){
  const a=sample(0),mean=metric===3?OBS.wind_10m:8;
  let high=Math.max(Math.ceil(a),Math.ceil(mean),metric===3?6:8);
  const pct=x=>mix(l,r,x/high);
  let rows=metric===3?[[a,'所选位置'],[OBS.wind_10m,'10 米来流']]:[[a,'所选位置'],[site.v[2*OBS.stations.paving.i+1],'庭院中轴']];
  if(metric===4)high=Math.max(high,Math.ceil(rows[1][0]));
  rows.forEach(([v,text],j)=>{
   let y=17+j*(h-27)/1.92;
   g.font='11px system-ui';g.fillStyle='#bccbd0';g.textAlign='left';g.fillText(text,l,y);
   g.textAlign='right';g.fillStyle='#e4e9e5';g.fillText(format(v,m.d)+' '+m.unit,r,y);
   g.fillStyle='#263741';g.fillRect(l,y+17,r-l,8);
   const fill=g.createLinearGradient(l,0,r,0);m.col.forEach((c,i)=>fill.addColorStop(i/(m.col.length-1),'#'+c));
   g.fillStyle=fill;g.fillRect(l,y+17,pct(v)-l,8)
  });
  note.textContent=metric===3?'来流方向为西南偏西 230°。':'全天累计值不随播放时刻改变。';return
 }
 let values=Array.from({length:49},(_,j)=>sample(j));
 const raw=values.filter(Number.isFinite);
 if(!raw.length)return;
 let hi=Math.max(...raw),lo=Math.min(...raw),k=values.indexOf(hi);
 let floor=metric===0?Math.floor(lo-1):Math.min(0,Math.floor(lo*1.1));
 let ceil=metric===0?Math.ceil(hi+1):Math.max(1,Math.ceil(hi*1.125));
 const Y=v=>mix(b,t,(v-floor)/(ceil-floor));
 g.fillStyle='rgba(254,191,117,.065)';g.fillRect(X(OBS.day_bounds[0]/30),t,X(OBS.day_bounds[1]/30)-X(OBS.day_bounds[0]/30),b-t);
 for(let j=0;j<4;j++){
  let y=mix(t,b,j/3);path(g,[[l,y],[r,y]],'#32414a',.75)
 }
 if(floor<0)path(g,[[l,Y(0)],[r,Y(0)]],'#75858d',1);
 const c=['#ffb36d','#ffdb82','#90cee2'][metric];
 const points=values.map((v,i)=>[X(i),Y(v)]);
 const grad=g.createLinearGradient(0,t,0,b);
 grad.addColorStop(0,c+'44');grad.addColorStop(1,c+'00');
 if(raw.length===49){
  g.beginPath();g.moveTo(l,b);
  for(let p of points)g.lineTo(...p);
  g.lineTo(r,b);g.fillStyle=grad;g.fill();
  let txt=hi===lo?'全天数值相同':'最高 <b>'+format(hi,m.d)+' '+m.unit+'</b> · '+clockText(k)+' UTC';
  if(metric===2&&lo<0&&hi<0)txt='全天热流向外，最小值 <b>'+format(lo,1)+' '+m.unit+'</b>';
  if(note.innerHTML!==txt)note.innerHTML=txt;
 }else note.textContent='载入时间序列 · '+raw.length+' / 49';
 path(g,points,c,1.65);
 g.fillStyle='#94a6ae';
 for(let i of [0,12,24,36,48]){
  g.textAlign=i===0?'left':i===48?'right':'center';g.fillText(pad(i/2),X(i),h-5)
 }
 const xx=X(time),yy=Y(sample(time));
 path(g,[[xx,t-6],[xx,b+1]],'#c3cccf8c',1);
 if(isFinite(yy)){dot(g,xx,yy,'#121f28',5);dot(g,xx,yy,c,3.35)}
}
function solar(){
 const [g,w,h]=ctx('solar');
 let b=h-8;
 let X=i=>i*w/48,Y=v=>b-(h-15)*Math.max(0,v)/66;
 const pts=OBS.sky.map((v,i)=>[X(i),Y(v.altitude_deg)]);
 const col=g.createLinearGradient(0,0,0,b);
 col.addColorStop(0,'#ffc47751');col.addColorStop(1,'#ffd59008');
 g.beginPath();g.moveTo(0,b);for(let q of pts)g.lineTo(...q);g.fillStyle=col;g.fill();
 path(g,pts,'#ba9967',1);
 path(g,[[0,b],[w,b]],'#69757b');
 for(let j=0;j<=48;j+=2){path(g,[[X(j),b+2],[X(j),b+(j%6===0?7:4)]],'#61747b',1)}
 const xx=X(time),i=Math.floor(time),a=mix(pts[i][1],pts[Math.min(48,i+1)][1],time-i);
 path(g,[[xx,2],[xx,b+6]],'#ffd698');
 dot(g,xx,a,'#efb56245',7);dot(g,xx,a,'#ffce87',4)
}

function marker(){
 const v=site.point(selected),xy=camera.screen(v),x=xy[0],y=xy[1],w=camera.sw,h=camera.sh;
 const show=x>=8&&x<=w-8&&y>=63&&y<h-9;
 $('marker').style.visibility=show?'visible':'hidden';$('floater').hidden=!show;
 if(!show)return;
 let lift=y>128;
 $('marker').style.transform='translate('+(x-68)+'px,'+(lift?y-72:y-14)+'px)'+(lift?'':' scaleY(-1)');
 let width=$('floater').offsetWidth;
 $('floater').style.transform='translate('+bound(x-width/2,5,w-width-5)+'px,'+(lift?y-72:y+41)+'px)'
}
function update(){
 if(!mapView)return;
 const i=Math.floor(time),j=Math.min(i+1,48);
 if(!hours[i])return;
 if(dirty){
  mapView.layout();plume.size();dirty=false;
  const deg=Math.atan2(-.826098*camera.fy-.563526*camera.fx,(-.826098*camera.fx+.563526*camera.fy)*camera.s)/DEG;
  $('compass').firstElementChild.style.transform='rotate('+deg+'deg)';
  let length=[.5,1,2,5,10,20,50,100].filter(v=>v*camera.m<(camera.sw>530?115:69)).pop()||.5;
  $('distance').firstElementChild.style.width=length*camera.m+'px';
  $('distance').lastElementChild.textContent=length+' m';
 }
 mapView.paint(metric,hours[i],hours[j]||hours[i],time-i,i);
 drawReadings();marker()
}
function requestFrame(){if(!queue)queue=requestAnimationFrame(tick)}
let needView=false,lastPaint=0;
function tick(now){
 queue=0;
 if(needView||dirty){needView=false;update()}
 if(running&&!document.hidden&&modelReady){
  let dt=playhead?bound((now-playhead)/1000,0,.18):0;playhead=now;
  time+=dt*.514;
  if(time>48)time-=48;
  if(now-lastPaint>(mapView.lowPower?114:46)){lastPaint=now;update()}
 }
 if(plume&&plume.active&&!document.hidden)plume.draw(now);
 if((running||plume?.active)&&!document.hidden)requestFrame()
}
function changeCamera(){
 dirty=true;requestFrame()
}
function play(flag){
 running=flag;playhead=0;
 const lab=flag?'暂停':'播放全天';$('start').setAttribute('aria-label',lab);$('start').title=lab;
 $('start').querySelector('use').setAttribute('href',flag?'#ico-pause':'#ico-play');
 if(flag)requestFrame()
}
let sequence=0;
function seek(f){
 if(!site)return;
 let token=++sequence;play(false);time=bound(Math.round(f),0,48);
 function fresh(){if(token!==sequence)return;needView=true;requestFrame()}
 if(hours[time])fresh();else hour(time).then(fresh,reportError);
}
function loadControls(){
 let v=$('site');v.replaceChildren();
 for(let k in OBS.stations){
  let s=OBS.stations[k];v.add(new Option(s.z,k))
 }
 const opt=new Option('自选采样点','custom');opt.disabled=true;v.add(opt);v.value='wilkins';
 for(let b of all('[data-m]'))b.onclick=()=>palette(+b.dataset.m);
 v.onchange=()=>{
  place=v.value;selected=OBS.stations[place].i;
  const a=camera.screen(site.point(selected));
  if(a[0]<69||a[0]>camera.sw-69||a[1]<127||a[1]>camera.sh-99)centre();
  drawPanel();marker()
 };
 $('hour').oninput=e=>seek(Number(e.target.value));
 for(let b of all('[data-step]'))b.onclick=()=>seek(Math.round(time)+Number(b.dataset.step));
 $('stream').onchange=resetTrails;
 $('start').onclick=()=>play(!running);
 for(let b of all('[data-act]'))b.onclick=()=>act(b.dataset.act);
 let chartTime=e=>{
  if(metric>2)return;
  const r=$('chart').getBoundingClientRect();
  seek(bound((e.clientX-r.x-4)/(r.width-12),0,1)*48)
 };
 $('chart').onpointerdown=e=>{$('chart').setPointerCapture(e.pointerId);chartTime(e)};
 $('chart').onpointermove=e=>{if($('chart').hasPointerCapture(e.pointerId))chartTime(e)};
 document.addEventListener('visibilitychange',()=>{playhead=0;if(!document.hidden)requestFrame()});
 $('conditions').textContent='模拟日期为 2026 年 6 月 22 日，时间以 UTC 表示。为了单独观察遮阳、风和材料的影响，气温固定为 17.5 °C，室温为 21 °C，深层土壤为 13 °C，云量为 27%。温度和风向属于设定条件，未接入当日现场气象仪。';
 $('resolution').textContent='计算域为 256 × 192 米。显示 '+OBS.horiz.toLocaleString('en')+' 个水平面采样和 '+OBS.facets.toLocaleString('en')+' 个立面采样。太阳位置每 '+OBS.solar_block_min+' 分钟更新。八单元隐式导热每 '+OBS.thermal_dt_s+' 秒更新，先重复计算 '+OBS.thermal_spin_days+' 个相同天气日。页面读取第 '+(OBS.thermal_spin_days+1)+' 天每半小时的结果，播放时在相邻输出之间平滑插值。';
 $('windTime').textContent='风从 230° 吹来，参考风速为距地 10 米处的 3.7 m/s。三维格子玻尔兹曼模型在 1 米网格上推进 '+OBS.wind_steps.toLocaleString('en')+' 步，对应 '+OBS.wind_s.toFixed(1)+' 秒流动时间。取末段 '+OBS.wind_samples+' 个样本做向量平均。全天保持这组风场。风迹在水平面上投影，近壁风速反映网格尺度的估计。改变边界条件请用桌面版。';
}
function act(type){
 if(type==='reset')camera.reset();
 if(type==='top'){
  if(camera.alt<1.566){camera.previous=camera.alt;camera.alt=Math.PI/2}
  else camera.alt=camera.previous||.69;
  camera.fit()
 }
 if(type==='+'||type==='-')camera.scale(type==='+'?1.26:1/1.26);
 document.querySelector('[data-act=top] use').setAttribute('href',camera.alt>1.567?'#ico-view':'#ico-plan');
 changeCamera();
}
function centre(){
 const [x,y,z]=site.point(selected);
 camera.x=x;camera.y=y;camera.z=z;changeCamera()
}
function canvasEvents(){
 const el=mapView.el;
 function where(e){let r=el.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]}
 function pinch(){
  const [a,b]=Array.from(pointer.values());
  const x=(a[0]+b[0])/2,y=(a[1]+b[1])/2;
  return {x,y,d:Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1]))}
 }
 el.addEventListener('contextmenu',e=>e.preventDefault());
 el.onpointerdown=e=>{
  const [x,y]=where(e);
  el.setPointerCapture(e.pointerId);pointer.set(e.pointerId,[x,y]);
  drag=pointer.size>=2?{pinch:pinch(),multi:true}:{x,y,X:x,Y:y,shift:e.shiftKey||e.button!==0,moved:false}
 };
 el.onpointermove=e=>{
  if(!pointer.has(e.pointerId)||!drag)return;
  const [x,y]=where(e);pointer.set(e.pointerId,[x,y]);
  if(pointer.size>=2){
   let p=pinch(),a=drag.pinch||p;
   camera.scale(p.d/a.d,p.x,p.y);camera.shift(p.x-a.x,p.y-a.y);drag.pinch=p;changeCamera();return
  }
  if(drag.multi)return;
  if(Math.hypot(drag.X-x,drag.Y-y)>3)drag.moved=true;
  let u=x-drag.x,v=y-drag.y;
  if(drag.moved){
   if(drag.shift||e.shiftKey)camera.shift(u,v);else camera.rotate(-u*.0055,v*.0049);
   changeCamera()
  }
  drag.x=x;drag.y=y
 };
 el.onpointerup=e=>{
  if(!pointer.has(e.pointerId))return;
  if(!drag?.multi&&!drag?.moved&&drag&&!drag.shift){
   let [x,y]=where(e),idx=mapView.pick(x,y);
   if(idx>=0&&idx<site.n){
    selected=idx;place=null;$('site').value='custom';
    drawPanel();marker()
   }
  }
  pointer.delete(e.pointerId);if(!pointer.size)drag=null
 };
 el.onpointercancel=e=>{pointer.delete(e.pointerId);if(!pointer.size)drag=null};
 el.ondblclick=()=>{centre();camera.scale(1.49);changeCamera()};
 el.addEventListener('wheel',e=>{
  e.preventDefault();let [x,y]=where(e);
  camera.scale(Math.exp(bound(-(e.deltaMode?e.deltaY*16:e.deltaY)*.0015,-.45,.45)),x,y);changeCamera()
 },{passive:false});
 el.onkeydown=e=>{
  let k=e.key;
  if(k==='Home')act('reset');
  else if(k==='+'||k==='='||k==='-')act(k==='-'?'-':'+');
  else if(k==='ArrowUp'||k==='ArrowDown')camera.rotate(0,k==='ArrowUp'?.082:-.082);
  else if(k==='ArrowLeft'||k==='ArrowRight')camera.rotate(k==='ArrowLeft'?.089:-.089,0);
  else if(k===' ')play(!running);
  else return;
  e.preventDefault();changeCamera()
 };
}
function fit(){
 if(!mapView)return;
 let r=$('spatial').getBoundingClientRect(),ratio=mapView.lowPower?Math.min(1,1380/r.width):Math.min(2,Math.max(1.52,devicePixelRatio||1),2480/r.width,2200/r.height);
 camera.size(r.width,r.height);
 for(let c of [mapView.el,plume.el]){
  c.width=Math.max(1,Math.floor(r.width*ratio));c.height=Math.max(1,Math.floor(r.height*ratio))
 }
 changeCamera()
}
function reportError(e){
 console.error(e);fail('无法加载本地采样。请将网页和 snapshots 文件夹保存在一起，并使用近期版本的浏览器。')
}
function save(){
 if(!site||!mapView)return;
 update();
 const out=document.createElement('canvas'),w=out.width=2080,h=out.height=Math.max(1140,Math.round(w*camera.sh/camera.sw)+224);
 const g=out.getContext('2d');g.fillStyle='#0e1a21';g.fillRect(0,0,w,h);
 let height=w*camera.sh/camera.sw,offset=100+(h-224-height)/2;
 g.drawImage(mapView.el,0,offset,w,height);if(plume.active)g.drawImage(plume.el,0,offset,w,height);
 g.fillStyle='#e7edee';g.font='500 36px system-ui';g.fillText('UCL   /   Main Quad     '+MODES[metric].name+'  ·  '+MODES[metric].unit,48,64);
 g.textAlign='right';g.font='28px monospace';g.fillStyle='#e7dabd';g.fillText(OBS.date+'   '+clockText(time)+' UTC',w-46,62);
 let grad=g.createLinearGradient(48,0,596,0);
 MODES[metric].col.forEach((v,i,a)=>grad.addColorStop(i/(a.length-1),'#'+v));
 g.fillStyle=grad;g.fillRect(48,h-86,548,13);
 g.fillStyle='#d2dcdf';g.textAlign='center';g.font='24px monospace';
 for(let i=0;i<5;i++)g.fillText(format(mix(MODES[metric].lo,MODES[metric].hi,i/4),0),55+135*i,h-36);
 g.textAlign='right';g.font='24px system-ui';g.fillText('模拟值    ·    17.5 °C    /    SW 230°    /    3.7 m/s    /    27% 云量',w-48,h-65);
 g.font='18px system-ui';g.fillText('Project UCL     © OpenStreetMap contributors     Environment Agency     Ordnance Survey',w-48,h-32);
 out.toBlob(b=>{
  if(!b)return;
  const a=document.createElement('a');a.download='MainQuad-'+metric+'-'+clockText(time).replace(':','')+'Z.png';
  a.href=URL.createObjectURL(b);document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
 })
}
async function launch(){
 $('info').onclick=()=>{play(false);$('help').showModal()};
 $('close').onclick=()=>$('help').close();
 $('help').onclick=e=>{if(e.target===$('help'))$('help').close()};
 $('save').onclick=save;
 if(typeof OBS==='undefined')throw Error('Missing day.js');
 const [g,e]=await Promise.all([pull('vertices'),pull('energy'),hour(30),hour(31)]);
 site=new Survey(g,e);
 if(site.n!==OBS.samples)throw Error('Geometry count mismatch');
 selected=OBS.stations.wilkins.i;
 mapView=createMap($('world'),site,camera);plume=new Traces($('trail'),site,camera);
 loadControls();canvasEvents();fit();palette(0);
 $('loading').hidden=true;
 new ResizeObserver(fit).observe($('spatial'));
 // The first image is already available. Fill a six-sample group at a
 // time, without keeping a second base64 copy of a day in the DOM.
 let groups=[30,24,36,18,12,42,6,0,48];
 async function worker(){
  while(groups.length){
   let i=groups.shift();
   for(let k=i;k<Math.min(49,i+6);k++)await hour(k);
   drawReadings()
  }
 }
 await Promise.all([worker(),worker()]);
 modelReady=true;
 $('spatial').dataset.ready='true';update();
 if(running)requestFrame()
}
launch().catch(reportError)

