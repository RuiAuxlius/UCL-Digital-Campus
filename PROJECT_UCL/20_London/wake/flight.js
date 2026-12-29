'use strict';
(async()=>{
 const message=$('state');
 try{
  if(!window.AirTraces||!window.AirCells||!window.AirBuildings)throw Error('请将完整的 wake 文件夹保存在同一位置。');
  const scene=makeScene($('air')),flow=await scene.load();
  const count=flow.N,last=flow.T-1,labels=['铺地','台阶','屋面','穹顶'];
  const group=id=>Math.floor(id*4/count);
  const motion=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const s={t:5.6,level:-1,trace:-1,playing:!motion,loop:true,grid:false,tail:true,changed:true,cam:null,rate:1,angle:0};
  let redraw=true,dragging=false,chartBounds=[0,last],clockStart=performance.now(),timeDrawn=0,chartPath=null;
  const tick=()=>Math.min(last,Math.max(0,Math.floor(s.t*24+1.e-5)));
  const go=()=>{redraw=true;};
  function change(){s.changed=true;go();}
  function camera(i){
   s.angle=i;
   const p=poses[i];s.cam={...p,focus:p.focus.slice(),zoom:1};
   set('angle',i);change();
  }
  function set(k,v){
   document.querySelectorAll('[data-set="'+k+'"] button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.i===v?'true':'false'));
  }
  function scrub(t){
   s.t=clamp(t,0,30);clockStart=performance.now();go();
  }
  function play(yes){
   if(yes&&s.t>=30)scrub(0);
   s.playing=yes;
   $('play').setAttribute('aria-label',yes?'暂停':'播放');
   $('play').querySelector('use').setAttribute('href',yes?'#hold':'#start');
   clockStart=performance.now();go();
  }
  function zoom(delta){s.cam.zoom=clamp(s.cam.zoom*delta,.54,5.2);change();}
  function span(i,f){
   let low=f-flow.ages[f*count+i],high=f;
   while(high<last&&flow.ages[(high+1)*count+i])high++;
   return [low,high];
  }
  function choose(rotate=false){
   let cand=[],f=tick();
   for(let j=0;j<count;j++){
    if(j===s.trace&&rotate)continue;
    if(s.level>=0&&group(j)!==s.level)continue;
    const v=flow.at(j,s.t*24),p=scene.project(v),b=$('plot');
    if(p[0]<.11*b.clientWidth||p[0]>.9*b.clientWidth||p[1]<.16*b.clientHeight||p[1]>.84*b.clientHeight)continue;
    let w=Math.min(4,v[3])*.6+Math.min(72,flow.ages[f*count+j])*.038;
    w-=3*Math.hypot(p[0]/b.clientWidth-.495,p[1]/b.clientHeight-.512);
    w+=Math.min(140,span(j,f)[1]-f)*.025;
    if(!rotate)w+=group(j)===1?.66:0;
    else w+=((j*71+s.trace*127)%839)/229;
    cand.push([w,j,p]);
   }
   cand.sort((a,b)=>b[0]-a[0]);
   let best=cand.slice(0,24).find(x=>scene.visible(x[2]))||cand[0];
   s.trace=best?best[1]:((s.trace+65)%(count/4))+Math.max(s.level,0)*count/4;
   go();
  }
  function pick(x,y){
   let candidates=[];
   for(let i=0;i<count;i++){
    if(s.level>=0&&group(i)!==s.level)continue;
    let q=scene.project(flow.at(i,s.t*24));
    let d=Math.hypot(q[0]-x,q[1]-y);
    if(d<31)candidates.push([i,d,q]);
   }
   candidates.sort((a,b)=>a[1]-b[1]);
   let point=candidates.slice(0,16).find(x=>scene.visible(x[2]));
   if(point){s.trace=point[0];play(false);}
  }
  function plot(j,f){
   const [a,b]=span(j,f);
   chartBounds=[a,b];
   const canvas=$('chart'),w=canvas.clientWidth,h=canvas.clientHeight;
   if(!w||!h)return;
   const scale=Math.min(2,window.devicePixelRatio||1);
   if(canvas.width!==Math.round(w*scale)||canvas.height!==Math.round(h*scale)){
    canvas.width=Math.round(w*scale);canvas.height=Math.round(h*scale);chartPath=null;
   }
   const ctx=canvas.getContext('2d');
   ctx.setTransform(scale,0,0,scale,0,0);
   const X=i=>3+(w-6)*(i-a)/Math.max(1,b-a),signature=j+'/'+a;
   if(!chartPath||signature!==chartPath.id){
    let peak=0;
    for(let i=a;i<=b;i++)peak=Math.max(peak,flow.at(j,i)[3]);
    peak=Math.max(.2,Math.ceil(peak*1.075*10)/10);
    const path=new Path2D();
    for(let i=a;i<=b;i++)path[i===a?'moveTo':'lineTo'](X(i),h-5-flow.at(j,i)[3]/peak*(h-12));
    let fill=new Path2D(path);fill.lineTo(X(b),h);fill.lineTo(X(a),h);fill.closePath();
    const g=ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#66d6d053');g.addColorStop(1,'#66d6d000');
    chartPath={id:signature,peak,path,fill,g};
    $('t0').textContent=(a/24).toFixed(2)+' s';
    $('t1').textContent=(b/24).toFixed(2)+' s';
    $('life').textContent='速度 · 0 到 '+peak.toFixed(1);
   }
   ctx.clearRect(0,0,w,h);
   ctx.fillStyle='#84adbf28';for(let i=0;i<3;i++)ctx.fillRect(0,5+(h-10)*i/2,w,.75);
   ctx.fillStyle=chartPath.g;ctx.fill(chartPath.fill);
   ctx.lineWidth=1.58;ctx.strokeStyle='#80dcd0';ctx.stroke(chartPath.path);
   const t=clamp(s.t*24,a,b),x=X(t),y=h-5-flow.at(j,t)[3]/chartPath.peak*(h-12);
   ctx.fillStyle='#f4cf8a';ctx.fillRect(x-.5,0,1,h);
   ctx.beginPath();ctx.arc(x,y,3.42,0,tau);ctx.fill();ctx.strokeStyle='#10272d';ctx.stroke();
  }
  function instruments(){
   let j=s.trace,f=tick(),v=flow.at(j,s.t*24);
   const t=s.t.toFixed(2).padStart(5,'0');
   $('now').textContent=t;$('clock').value=s.t;
   $('clock').style.setProperty('--at',(s.t/30*100)+'%');
   const z=flow.ages[f*count+j];
   $('ref').textContent='№ '+String(j+1).padStart(4,'0')+' · '+labels[group(j)];
   $('birth').textContent='已跟踪 '+(z/24).toFixed(1)+' s';
   $('v').textContent=v[3].toFixed(2);$('z').textContent=v[2].toFixed(2);
   let phi=-s.cam.yaw*360/tau;
   $('compass').setAttribute('transform','rotate('+(phi-55.7)+' 40 40)');
   $('breeze').setAttribute('transform','rotate('+phi+' 40 40)');
   const tt=$('tt'),p=scene.project(v);
   tt.hidden=s.playing||dragging||p[0]<$('air').clientWidth*.09||p[0]>$('air').clientWidth-98||p[1]<60||p[1]>$('air').clientHeight-65||!scene.visible(p);
   if(!tt.hidden){
    tt.textContent=v[3].toFixed(2)+' m/s';tt.style.left=p[0]+10+'px';tt.style.top=p[1]-24+'px';
   }
   plot(j,f);
  }
  function loop(stamp){
   const dt=clamp((stamp-clockStart)/1000,0,.22);clockStart=stamp;
   if(s.playing&&!document.hidden){
    s.t+=dt*s.rate;
    if(s.t>=30){if(s.loop)s.t=s.t%30;else{s.t=30;play(false);}}
    if(stamp-timeDrawn>1000/50)redraw=true;
   }
   if(redraw){
    scene.draw(s);instruments();redraw=false;timeDrawn=stamp;
   }
   requestAnimationFrame(loop);
  }
  let hands=new Map(),pinch=null,pressed=null;
  function distance(){let [a,b]=[...hands.values()];return Math.hypot(a.x-b.x,a.y-b.y);}
  const c=$('air');
  c.addEventListener('pointerdown',e=>{
   c.setPointerCapture(e.pointerId);hands.set(e.pointerId,{x:e.clientX,y:e.clientY});
   pressed=hands.size===1?[e.clientX,e.clientY]:null;
   if(hands.size===2)pinch=distance();
   dragging=true;go();
  });
  c.addEventListener('pointermove',e=>{
   let a=hands.get(e.pointerId);if(!a)return;
   const dx=e.clientX-a.x,dy=e.clientY-a.y;
   hands.set(e.pointerId,{x:e.clientX,y:e.clientY});
   if(hands.size>=2){
    let d=distance();if(pinch>3)zoom(d/pinch);pinch=d;
   }else if(e.shiftKey||e.buttons===2){
    let v=scene.matrix(),r=v.range/c.clientHeight;
    s.cam.focus=s.cam.focus.map((z,i)=>z+r*(-v.axes[0][i]*dx+v.axes[1][i]*dy));change();
   }else{
    s.cam.yaw-=dx*.0064;s.cam.pitch=clamp(s.cam.pitch+dy*.0055,.062,1.565);change();
   }
  });
  function up(e){
   hands.delete(e.pointerId);dragging=hands.size>0;pinch=null;
   if(pressed&&e.type==='pointerup'&&Math.hypot(pressed[0]-e.clientX,pressed[1]-e.clientY)<5){
    let b=c.getBoundingClientRect();pick(e.clientX-b.left,e.clientY-b.top);
   }
   pressed=null;go();
  }
  c.addEventListener('contextmenu',e=>e.preventDefault());c.addEventListener('pointerup',up);c.addEventListener('pointercancel',up);
  c.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-180,180)*.0028));},{passive:false});
  $('clock').oninput=e=>{play(false);scrub(+e.target.value);};
  $('chart').onclick=e=>{
   let b=e.target.getBoundingClientRect(),[a,z]=chartBounds;
   play(false);scrub((a+(z-a)*clamp((e.clientX-b.left-3)/(b.width-6),0,1))/24);
  };
  $('plusZ').onclick=()=>zoom(1.235);$('minusZ').onclick=()=>zoom(1/1.235);
  $('fullView').onclick=()=>{document.body.classList.toggle('wide');change();};
  $('home').onclick=()=>camera(s.angle);
  $('play').onclick=()=>play(!s.playing);
  $('restartBtn').onclick=()=>scrub(0);
  $('pace').onchange=e=>s.rate=+e.target.value;
  $('cycle').onclick=()=>{s.loop=!s.loop;$('cycle').setAttribute('aria-pressed',s.loop?'true':'false');};
  $('next').onclick=()=>choose(true);
  $('grid').onchange=e=>{s.grid=e.target.checked;change();};
  $('tail').onchange=e=>{s.tail=e.target.checked;go();};
  $('save').onclick=e=>{
   play(false);
   const slot=s.trace,[a,b]=span(slot,tick());
   const link=e.currentTarget;
   const rows=['slot,source_group,start_frame,frame,t_s,x_m,y_m,z_m,speed_ms,travel_m'];
   let travel=0,prev=null;
   for(let i=a;i<=b;i++){
    const p=flow.at(slot,i);
    if(prev)travel+=Math.hypot(p[0]-prev[0],p[1]-prev[1],p[2]-prev[2]);
    rows.push([slot+1,group(slot),a+1,i+1,(i/24).toFixed(6),
      p[0].toFixed(5),p[1].toFixed(5),p[2].toFixed(5),p[3].toFixed(3),travel.toFixed(5)].join(','));
    prev=p;
   }
   const url=URL.createObjectURL(new Blob([rows.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}));
   link.href=url;link.download='UCL_trace_'+(slot+1)+'_f'+(a+1)+'-'+(b+1)+'.csv';
   setTimeout(()=>URL.revokeObjectURL(url),20000);
  };
  $('help').onclick=()=>{play(false);$('note').showModal();};
  window.onkeydown=e=>{
   if($('note').open||e.target.matches('input,select,button')||e.metaKey||e.ctrlKey)return;
   if(e.code==='Space'){e.preventDefault();play(!s.playing);}
   if(e.code==='ArrowRight'||e.code==='ArrowLeft'){e.preventDefault();play(false);scrub((tick()+(e.code==='ArrowLeft'?-1:1))/24);}
   if(e.code==='Escape'&&document.body.classList.contains('wide'))$('fullView').click();
  };
  for(let k of document.querySelectorAll('[data-set=angle] button'))k.onclick=()=>{
   camera(+k.dataset.i);scene.draw(s);choose();
  };
  for(let k of document.querySelectorAll('[data-set=level] button'))k.onclick=()=>{
   s.level=+k.dataset.i;set('level',s.level);choose();
  };
  const watch=new ResizeObserver(change);watch.observe(c);
  c.addEventListener('webglcontextlost',()=>{message.hidden=false;message.textContent='图形上下文暂时不可用。关闭其他大型场景后重新载入页面。';});
  // A catalogue link reopens the selected seed and the exact 24 Hz sample.
  const pre=new URLSearchParams(location.search);
  const slot=Number(pre.get('slot')),key=Number(pre.get('frame')),angle=Number(pre.get('view'));
  camera(Number.isInteger(angle)&&angle>=0&&angle<document.querySelectorAll('[data-set=angle] button').length?angle:0);
  if(Number.isInteger(key)&&key>0&&key<=last+1){s.t=(key-1)/24;s.playing=false;}
  scene.draw(s);
  if(Number.isInteger(slot)&&slot>0&&slot<=count){
   s.trace=slot-1;s.level=group(s.trace);set('level',s.level);s.playing=false;
  }else choose();
  scene.draw(s);instruments();
  const err=scene.check();if(err)throw Error('绘图状态 '+err);
  message.hidden=true;$('play').disabled=false;
  play(s.playing);requestAnimationFrame(loop);
 }catch(e){message.textContent='无法打开风场回放。'+e.message;console.error(e);}
})();
