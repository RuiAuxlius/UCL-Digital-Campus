'use strict';
const doc=window.RecitalHall,$=name=>document.getElementById(name),tau=Math.PI*2;
const choose=Array.from(document.querySelectorAll('[data-seat]'));
const names={pit:'乐池',stalls:'池座',circle:'楼座',original:'原混音'};
const tags=Object.keys(names),cues=doc.strikes;
const labels=['楼座','池座','乐池','舞台'];
const cfg={pit:0,stalls:1,circle:2};
const play=$('play'),clock=$('time'),plan=$('plan'),status=$('status');
const positions=Object.fromEntries(doc.listeners.map(a=>[a.location,a.receiver.eye]));
let key='stalls',desk='grand',t=0,offset=0,tick=0,context=null,pending=null,bus=null;
let fallback=false,stream=null,streamEpoch=0,silent=false,urls={};
let running=false,loading=false,buffers={},nodes=[],gain={},cache=null,revision=0;
const clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
function use(id,shape){$(id).querySelector('use').setAttribute('href','#'+shape);}
function detail(){
 return doc.listeners[cfg[key]||0].desks.find(s=>s.source===desk);
}
function watch(){
 const original=key==='original',point=detail();
 $('instrument').disabled=original;$('look').hidden=original;$('studio').hidden=!original;
 $('length').textContent=point.length.toFixed(2)+' m';$('first').textContent=point.first_energy_bin_ms+' ms';
 $('path').textContent=point.direct_blocked?'直达路径被遮挡，虚线表示声源和耳朵之间的连线。':
 '直达声约 '+point.free_ms.toFixed(1)+' ms 后到达。';
 $('part').textContent='开演之前　·　'+names[key];
 $('save').href=original?'../score/Before%20the%20Call.m4a':doc.prints[key];
 $('save').download=original?'Before the Call.m4a':doc.prints[key];
 choose.forEach(n=>n.setAttribute('aria-pressed',String(n.dataset.seat===key)));
 draw(true);
}
function showTime(){
 clock.value=t;
 const s='0:'+String(Math.floor(t)).padStart(2,'0');
 if($('stamp').textContent!==s)$('stamp').textContent=s;
 clock.setAttribute('aria-valuetext',t.toFixed(1)+' 秒');
}
function change(next){
 if(!tags.includes(next)||next===key)return;
 if(fallback){
  const resume=running;
  if(resume)halt();
  key=next;watch();
  if(resume)streamPlay();
  return;
 }
 key=next;
 if(running){
  const when=context.currentTime;
  for(const id of tags){
   const g=gain[id].gain;
   g.cancelScheduledValues(when);
   g.setValueAtTime(g.value,when);
   g.linearRampToValueAtTime(id===key?1:0,when+.095);
  }
 }
 watch();
}
function contextOf(canvas){
 const r=Math.min(2,Math.max(1.5,window.devicePixelRatio)),w=canvas.clientWidth,h=canvas.clientHeight;
 const W=Math.ceil(w*r),H=Math.ceil(h*r);
 if(W!==canvas.width||H!==canvas.height){canvas.width=W;canvas.height=H;}
 const g=canvas.getContext('2d');if(w*h){g.setTransform(W/w,0,0,H/h,0,0);g.clearRect(0,0,w,h);}
 return {g,w,h,r};
}
function drawHall(force){
 const {g,w,h,r}=contextOf(plan);if(w*h<1)return;
 const s=Math.min((w-12)/30.2,(h-10)/14.7);
 const X=y=>w*.5+(y-70.15)*s,Y=z=>h*.5-(z-7.5)*s;
 const ice='#a4d5ce',rust='#f4866e',gold='#edc492';
 function dot(a,p,c,r1,alpha=1){
  const [x,y]=p;
  a.globalAlpha=alpha;a.fillStyle=c;a.beginPath();a.arc(x,y,r1,0,tau);a.fill();a.globalAlpha=1;
 }
 function ring(a,p,c,r1,alpha=1){
  const [x,y]=p;
  a.globalAlpha=alpha;a.strokeStyle=c;a.lineWidth=1;a.beginPath();a.arc(x,y,r1,0,tau);a.stroke();a.globalAlpha=1;
 }
 function pos(p){return [X(p[1]),Y(p[2])];}
 function line(a,x,y,x1,y1,color,width){
  a.strokeStyle=color;a.lineWidth=width;a.beginPath();a.moveTo(x,y);a.lineTo(x1,y1);a.stroke();
 }
 if(force||!cache||cache.width!==plan.width||cache.height!==plan.height){
  cache=document.createElement('canvas');cache.width=plan.width;cache.height=plan.height;
  const a=cache.getContext('2d');a.setTransform(cache.width/w,0,0,cache.height/h,0,0);
  a.save();a.beginPath();a.rect(X(55.7),Y(14.52),29.1*s,14.47*s);a.clip();
  for(let z=0;z<=15;z+=1)line(a,X(55),Y(z),X(86),Y(z),'#f7dab90b',.7);
  for(let y=55;y<=86;y++)line(a,X(y),Y(0),X(y),Y(15),'#f7dab90b',.7);
  const fade=a.createLinearGradient(0,Y(14),0,Y(1));
  fade.addColorStop(0,'#99817864');fade.addColorStop(.57,'#efd5abcb');fade.addColorStop(1,'#cfad919e');
  a.lineWidth=clamp(s*.045,.5,1.05);a.strokeStyle=fade;a.beginPath();
  for(const [u,v,i,j] of doc.plates){a.moveTo(X(u*.01),Y(v*.01));a.lineTo(X(i*.01),Y(j*.01));}
  a.stroke();a.restore();
  // The seats are shown in projection. Rear rows and side boxes overlap.
  for(const [x,y,z] of doc.seats){
   const xx=X(y),yy=Y(z),k=z<6.7?.65:.72;
   if(Math.abs(x+2.018)>1.55){dot(a,[xx,yy],'#c89180',clamp(s*.062,1,1.7),.18);continue;}
   a.strokeStyle='#d58472';a.globalAlpha=k;a.lineWidth=Math.max(1,s*.065);
   a.beginPath();a.moveTo(xx-.125*s,yy-.26*s);a.lineTo(xx-.115*s,yy+.103*s);
   a.lineTo(xx+.19*s,yy+.103*s);a.stroke();a.globalAlpha=1;
  }
  for(const p of doc.instruments['concert chair']){
   dot(a,pos(p),'#c39468',Math.max(1.25,.051*s),.35);
  }
  const font=clamp(s*.53,10,13);
  a.font='500 '+font+'px DM,system-ui';a.textBaseline='middle';a.textAlign='center';
  for(const [i,y,z] of [[0,60.5,10.62],[1,64.82,5.99],[2,71.57,.54],[3,79.4,5.86]]){
   const d=labels[i];a.lineJoin='round';a.strokeStyle='#1a181e';a.lineWidth=3;
   a.strokeText(d,X(y),Y(z));a.fillStyle='#e4cec0';a.fillText(d,X(y),Y(z));
  }
  const meter=X(56.15),base=Y(1.1);
  line(a,meter,base,meter+2*s,base,'#a29a92',1.1);
  line(a,meter,base-4,meter,base,'#a29a92',1.1);
  line(a,meter+2*s,base-4,meter+2*s,base,'#a29a92',1.1);
  a.textAlign='left';a.font='500 10px DM,system-ui';a.fillStyle='#b2ada4';a.fillText('2 m',meter,base-10);
 }
 g.drawImage(cache,0,0,w,h);
 const levels={};
 if(running||t>0&&t<42)for(const [part,at,len,v,n] of cues){
  const sec=t*1000-at;if(sec<0||sec>len+590)continue;
  const f=doc.stations[part];
  const env=Math.min(sec/85,1)*Math.exp(-sec/Math.max(370,len))*(1-clamp((sec-len)/590,0,1));
  levels[f]=Math.max(levels[f]||0,env*v/55);
 }
 const study=doc.listeners[0].desks;
 for(const spot of study){
  if(!doc.stations.includes(spot.source))continue;
  const p=pos(spot.at),amp=levels[spot.source]||0;
  if(amp>.03){
   dot(g,p,gold,4+amp*17,.12*amp);
   ring(g,p,gold,7+amp*12,.44*amp);
  }
  dot(g,p,gold,1.7+amp*2,.55+amp*.4);
 }
 if(key==='original')return;
 const point=detail(),p=pos(point.at),location=pos(positions[key]);
 if(point.direct_blocked)g.setLineDash([4,5]);
 line(g,...p,...location,'#f7d6a5db',1.5);g.setLineDash([]);
 for(const id of ['pit','stalls','circle']){
  const here=pos(positions[id]);
  if(id!==key){dot(g,here,ice,3,.61);continue;}
  dot(g,here,ice,14,.13);ring(g,here,ice,9,.95);dot(g,here,ice,4.5);
 }
 ring(g,p,rust,9);dot(g,p,rust,4.5);
}
function bars(){
 const {g,w,h}=contextOf($('envelope'));if(!w)return;
 const n=Math.min(doc.curve.length,Math.round(w/3.45)),bw=w/n;
 for(let k=0;k<n;k++){
  const peak=doc.curve[Math.floor(k/n*doc.curve.length)]/100;
  const size=2+(h-4)*peak**.8;
  const here=k*bw;
  g.fillStyle=here<w*t/42?'#f2c080':'#766669';g.fillRect(here,h*.5-size*.5,Math.max(1,bw*.6),size);
 }
 g.fillStyle='#ffe9bf';g.fillRect(Math.round(t*w/42),0,1.65,h);
}
function echoes(){
 if(key==='original')return;
 const {g,w,h}=contextOf($('trace'));const bins=doc.profiles[key][desk];
 for(let i=0;i<bins.length;i++){
  const l=bins[i]/100*(h-2),b=w/bins.length;
  g.fillStyle=i<25?'#f3a184':'#d7b48e';g.fillRect(i*b,h-l,.69*b,l);
 }
 g.fillStyle='#726062';g.fillRect(0,h-1,w,1);
}
function draw(force=false){
 showTime();drawHall(force);bars();if(force)echoes();
}
async function warm(){
 if(pending)return pending;
 context=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'playback',sampleRate:48000});
 bus=context.createGain();bus.gain.value=.92;bus.connect(context.destination);
 const resumed=context.resume();
 pending=(async()=>{
  await resumed;
  for(const id of tags){
   const txt=atob(window.SeatingAudio[id]);const b=new Uint8Array(txt.length);
   for(let k=0;k<b.length;k++)b[k]=txt.charCodeAt(k);
   urls[id]=URL.createObjectURL(new Blob([b],{type:'audio/mp4'}));
   const buffer=await context.decodeAudioData(b.buffer);
   if(buffer.duration<41.95||buffer.numberOfChannels!==2)throw Error('无效音轨');
   buffers[id]=buffer;const amp=context.createGain();amp.connect(bus);gain[id]=amp;
  }
  window.SeatingAudio=null;
 })();return pending;
}
// Browsers can report a running WebAudio clock that never advances
// when the output device is unavailable. A native player can still run.
// Switch without reallocating the visualiser or simulating elapsed time.
function streamPlay(){
 if(t>=41.996)t=0;
 const rev=++streamEpoch;
 const source=urls[key]||$('save').href;
 if(!stream||stream.src!==source){
  if(stream)stream.pause();
  stream=new Audio(source);stream.preload='auto';stream.volume=.92;
 }
 const a=stream;a.muted=silent;a.currentTime=t;
 let known=t,waitFrom=performance.now();
 running=true;play.setAttribute('aria-label','暂停');use('play','hold');
 const watchFrame=()=>{
  if(rev!==streamEpoch||!running)return;
  if(a.readyState>=2)t=clamp(a.currentTime,0,42);
  if(Math.abs(known-t)>.0001){known=t;waitFrom=performance.now();}
  if(!silent&&!a.paused&&a.readyState>=2&&performance.now()-waitFrom>2250){
   halt();status.textContent='浏览器已解码音乐，音频设备没有开始播放。可下载音轨另听，或先静音查看动画。';
   $('quiet').hidden=$('retry').hidden=false;
   return;
  }
  if(a.ended||t>=41.997){halt();return;}
  draw();requestAnimationFrame(watchFrame);
 };
 a.play().then(()=>{
  if(rev!==streamEpoch)return;
  $('quiet').hidden=true;$('retry').hidden=!silent;
  status.textContent=silent?'静音预览中。听音乐请点「重试声音」或下载音轨。':'正在用浏览器音频播放。切换位置时从当前时间续播。';watchFrame();
 }).catch(()=>{
  if(rev!==streamEpoch)return;
  halt();status.textContent='请再按一次播放，或点右侧下载按钮在本地播放器中打开。';
 });
}
function nativeMode(){
 if(running)halt();
 fallback=true;
 if(context)context.close().catch(()=>{});
 buffers={};pending=null;window.SeatingAudio=null;
 streamPlay();
}
function start(){
 if(fallback){streamPlay();return;}
 if(t>=41.996)t=0;
 const rev=++revision;
 tick=context.currentTime+.048;offset=t;
 for(const id of tags){
  const node=context.createBufferSource();node.buffer=buffers[id];node.connect(gain[id]);
  gain[id].gain.cancelScheduledValues(context.currentTime);gain[id].gain.setValueAtTime(id===key?1:0,context.currentTime);
  node.start(tick,t);nodes.push(node);
 }
 running=true;play.setAttribute('aria-label','暂停');use('play','hold');
 let lastClock=context.currentTime,lastAdvance=performance.now();
 const loop=()=>{if(!running||revision!==rev)return;
  const now=performance.now();
  if(context.currentTime>lastClock){lastClock=context.currentTime;lastAdvance=now;}
  else if(now-lastAdvance>1550&&context.state==='running'){nativeMode();return;}
  t=clamp(offset+Math.max(0,context.currentTime-tick),0,42);
  if(t>=42){halt();return;}
  draw();requestAnimationFrame(loop);
 };
 loop();
}
function halt(){
 if(!running)return;
 if(fallback){
  streamEpoch++;
  t=clamp(stream.currentTime,0,42);stream.pause();running=false;
  play.setAttribute('aria-label','开始播放');use('play','go');draw();return;
 }
 t=clamp(offset+Math.max(0,context.currentTime-tick),0,42);
 running=false;revision++;
 for(const n of nodes){try{n.stop();}catch(_){}n.disconnect();}
 nodes=[];play.setAttribute('aria-label','开始播放');use('play','go');draw();
}
async function toggle(){
 if(loading)return;
 if(running){halt();return;}
 if(fallback){streamPlay();return;}
 loading=true;
 if(!pending)status.textContent='正在准备四条音轨…';
 try{
  await Promise.race([warm(),new Promise((_,no)=>setTimeout(()=>no(Error('decoder timeout')),8000))]);
  await context.resume();status.textContent='';start();
 }catch(err){
  nativeMode();
 }finally{loading=false;}
}
$('quiet').onclick=()=>{halt();silent=true;streamPlay();};
$('retry').onclick=()=>{halt();silent=false;streamPlay();};
let scrub=false;
clock.addEventListener('input',()=>{
 const value=Number(clock.value);
 if(running){scrub=true;halt();}
 t=value;draw();
});
clock.addEventListener('change',()=>{if(scrub){scrub=false;start();}});
play.onclick=toggle;
for(const n of choose)n.onclick=()=>change(n.dataset.seat);
$('instrument').onchange=()=>{desk=$('instrument').value;watch();};
$('open').onclick=()=>$('explain').showModal();
$('dismiss').onclick=()=>$('explain').close();
$('method').textContent='在乐池开放的布局下，计算包含 '+doc.facets.toLocaleString()+' 个三角形边界的声场。每个听音点发出 '+doc.casts.toLocaleString()+' 条射线，跟踪最多 56 次反射。图表按 2 ms 合并三个频段的反射能量，再按此路径的峰值归一化，取 0.4 次方显示。首个反射显示 1 ms 分箱的起点。';
window.addEventListener('keydown',e=>{
 if(e.altKey||e.metaKey||e.ctrlKey||$('explain').open||e.target.matches('input,select'))return;
 if(e.code==='Space'){
  e.preventDefault();toggle();
 }
 if(['1','2','3','4'].includes(e.key))change(tags[Number(e.key)-1]);
});
new ResizeObserver(()=>draw(true)).observe(plan);
window.addEventListener('resize',()=>draw(true));
if(document.fonts)document.fonts.ready.then(()=>draw(true));
watch();
