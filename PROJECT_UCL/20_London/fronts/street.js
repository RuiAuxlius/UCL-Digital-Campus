'use strict';
(()=>{
 const $=s=>document.getElementById(s),qa=s=>Array.from(document.querySelectorAll(s))
 const {scale,add,sub,unit,norm,dot,cross,clipMatrix,locate,framePose,Orbit,clamp}=BT
 const p=(el,v)=>el.setAttribute('aria-pressed',String(Boolean(v)))
 const views=[
  [[-12.81,-25.946,5.653],[8.942,-.11,9.895],26.263,'从 University Street 转入 Huntley Street'],
  [[10.94,-53,10.114],[10.94,0,10.114],25.21,'21.88 米宽的立面，七层窗带'],
  [[9.363,-8.293,2.061],[11.244,-.784,3.688],9.335,'拱门、题字与扇形气窗'],
  [[6.51,-5.877,1.662],[3.732,-.516,2.599],7.12,'原起居室的弧形凸窗与爱奥尼柱头'],
  [[6.317,-5.364,8.121],[4.178,-.103,9.161],5.264,'交替铺砌的红砖与石质拱心石']
 ]
 const initial=[[3.793,8.988],[8.677,2.094],[11.213,6.91],[18.267,11.87],[.948,4.336]]
 const labels={sw:['入射短波','W/m²',0],skin:['外表温度','°C',1],q:['向内热流','W/m²',2]}
 const inputs={cloud:['%',.01],wind:[' m/s',1],air:[' °C',1],inside:[' °C',1],insulation:[' mm',.001]}
 const pin=$('pin'),wall=$('wall'),hour=$('hour'),view=$('frame'),cfg={...Bricks.climate}
 const state={lamp:false,street:true,old:false,mode:0,quick:false}
 let geometry,render=null,ray,orbit,last,path,preset=0,point=null,obs,day,metric='sw',canHeat=false
 let job=false,run=false,tid=null,timer=0,moving=false
 const asTime=h=>String(Math.floor(h)).padStart(2,'0')+':'+String(Math.round((h%1)*60)).padStart(2,'0')
 function note(text,ms=0){clearTimeout(timer);$('note').textContent=text;if(ms)timer=setTimeout(()=>$('note').textContent='',ms)}
 function camera(i){
  preset=i;let [from,to,span,msg]=views[i],width=view.clientWidth,height=view.clientHeight
  // Fit a metric viewport, not a fixed crop of an image.
  let target=span*Math.max(.92,width/height*(i===3?.59:i===4?.70:i===1?.945:.918))
  if(i===0)target=span*Math.max(.923,width/height*.963)
  const distance=norm(sub(from,to))
  orbit=new Orbit(framePose(from,to,36*distance/target))
  $('caption').textContent=msg;qa('#cameras button').forEach((el,j)=>p(el,i===j))
  if(render)draw()
 }
 function draw(quick=false){
  state.quick=quick
  if(!render||job)return
  job=true
  requestAnimationFrame(()=>{
   job=false
   let pose=orbit.pose(),sun=Bricks.solar(cfg,+hour.value/12,STREET.yaw)
   last=render(pose,sun,state)
   let visible=point&&!state.old
   if(visible){
    let [x,y,,d]=locate(last.VP,point.pt,view.clientWidth,view.clientHeight)
    visible=(d>0&&x>3&&y>3&&x<view.clientWidth-3&&y<view.clientHeight-3)
    if(visible){
     const reach=sub(point.pt,pose.eye),hit=ray(pose.eye,unit(reach),'visible',state.lamp)
     visible=!hit||Math.abs(hit.distance-norm(reach))<.012
     pin.style.left=x+'px';pin.style.top=y+'px'
    }
   }
   pin.hidden=!visible
   const ca=STREET.yaw,xx=-.8260982945*Math.cos(ca)+.56352605*Math.sin(ca),yy=.8260982945*Math.sin(ca)+.56352605*Math.cos(ca)
   const beta=Math.atan2(xx,yy)+orbit.az
   document.querySelector('#compass svg').style.transform='rotate('+beta+'rad)'
  })
 }
 function flags(){
  state.lamp=$('lamp').checked;state.street=$('street').checked;state.mode=+$('style').value
  p($('old'),state.old);p($('new'),!state.old);$('street').disabled=state.old
  $('sensors').hidden=state.old;$('download').disabled=state.old
  if(state.old){note('UCL_011 街墙　·　选「复原立面」后可放置测点');$('state').textContent='原墙面'}
  else {note(state.mode===2?'深蓝为阴影　·　橙红为强直射光':'',3100);measure()}
  draw()
 }
 function cameraPick(x,y){
  const k=wall.getBoundingClientRect(),p=orbit.pose()
  const n=unit(sub(p.aim,p.eye)),a=unit(cross(n,[0,0,1])),b=unit(cross(a,n))
  const u=((x-k.left)/k.width-.5)*36/p.mm,v=(k.height*.5-y+k.top)/k.width*36/p.mm
  const q=ray(p.eye,unit(add(n,add(scale(a,u),scale(b,v)))),'visible',state.lamp)
  if(!q?.info||state.old){
   note(state.old?'先切回复原立面':'请点选 74 号墙身或构件',2400);return
  }
  point=q;$('choice').selectedIndex=5;measure()
 }
 function choose(i){
  if(!geometry||i===5)return
  const [x,z]=initial[i]
  point=ray([x,-7,z],[0,1,0],'pick')
  if(!point)throw Error('测点没有对应的三角面')
  $('choice').selectedIndex=i
  if((i===0&&preset!==4||i===3||i===4)&&preset>1)camera(0)
  if((i===1||i===2)&&preset>2)camera(2)
  measure()
 }
 function measure(){
  if(!point||state.old)return
  obs=Bricks.visibility(point,ray,state.lamp)
  const kind=point.kind,m=point.info.m
  canHeat=(kind===1||kind===2)&&!['joint','mortar','slate'].includes(m)&&Math.abs(point.n[2])<.2&&point.n[1]<-.91
  if(!canHeat)metric='sw'
  for(let el of qa('[data-curve]'))el.disabled=(!canHeat&&el.dataset.curve!=='sw')
  $('z').textContent='高 '+point.pt[2].toFixed(2)+' m'
  $('model').textContent=(canHeat?((kind===1?'砖墙':'石墙')+'假设 · '+(obs.sv*100).toFixed(1)+'% 天空视因数。正热流朝向室内。'):'选中构件仅计算短波。请点砖墙或石墙查看热传导。')
  update()
 }
 function update(){
  if(!obs||state.old){readout();return}
  day=Bricks.solve(obs,cfg,STREET.yaw)
  if(day.drift>2e-6||day.maxError>1e-6)note('本情景未达到温度周期阈值，请检查数据。')
  $('energy').textContent=day.energy.toFixed(2);$('hours').textContent=day.hours.toFixed(2)
  plot();readout()
 }
 function plot(){
  const peak=day.peak(metric),precision=labels[metric][2],unit=labels[metric][1]
  $('metric').textContent=labels[metric][0]+'　'+unit
  $('peak').textContent='峰值 '+peak[metric].toFixed(precision)+'　'+asTime(peak.hour)+' ↗'
  qa('[data-curve]').forEach(e=>p(e,e.dataset.curve===metric))
  const vals=day.rows.map(r=>r[metric])
  let low=Math.min(...vals),hi=Math.max(...vals)
  if(metric==='sw')low=0
  if(metric==='q'){hi=Math.max(hi,0);low=Math.min(low,0)}
  if(hi-low<.02){low-=.5;hi+=.5}
  const x=i=>4+298*i/287,y=v=>65-(v-low)*58/(hi-low)
  const curve=vals.map((v,i)=>(i?'L':'M')+x(i).toFixed(2)+' '+y(v).toFixed(2)).join(' ')
  const axis=[0,6,12,18,24].map((h,i)=>{
   const u=4+298*h/24
   return '<path d="M'+u+' 1v69" stroke="#889d9344" stroke-dasharray="2 3"/><text x="'+u+'" y="86" fill="#a9bfb4" font-size="10.4" text-anchor="'+(!i?'start':i===4?'end':'middle')+'">'+String(h).padStart(2,'0')+'</text>'
  }).join('')
  const zero=hi>=0&&low<=0?'<path d="M4 '+y(0)+'h298" stroke="#c0d0bb44"/>':''
  $('plot').innerHTML=axis+zero+'<path d="'+curve+'L302 69H4 Z" fill="#efb16216"/><path d="'+curve+'" stroke="#dfad69" stroke-width="1.5" fill="none"/><path id="hair" stroke="#f1f4d4a3"/><circle id="current" r="3.6" stroke="#0e2422" fill="#ffc77e"/>'
  path={x,y}
 }
 function readout(){
  let j=+hour.value,sun=Bricks.solar(cfg,j/12,STREET.yaw),entry=day?.rows[j]
  $('clock').textContent=asTime(j/12);hour.setAttribute('aria-valuetext',asTime(j/12)+' UTC')
  $('az').textContent=sun.az.toFixed(1)+'°';$('elev').textContent=sun.alt.toFixed(1)+'°'
  if(!state.old&&entry){
   $('state').textContent=sun.alt<=0?'夜间':entry.beam?'直射':'背阴'
   for(let [id,v] of Object.entries(labels))$(id).textContent=id==='sw'||canHeat?entry[id].toFixed(v[2]):'—'
   let u=path.x(j),v=path.y(entry[metric])
   $('hair').setAttribute('d','M'+u+' 2V70');$('current').setAttribute('cx',u);$('current').setAttribute('cy',v)
  }
  draw(run||moving)
 }
 function refreshInputs(){
  if($('date').value&&$('date').checkValidity())cfg.date=$('date').value
  for(const [id,[unit,f]]of Object.entries(inputs)){
   cfg[id]=f*Number($(id).value)
   document.querySelector('output[for='+id+']').value=$(id).value+unit
  }
  update()
 }
 function play(start){
  run=start
  p($('play'),run);$('play').textContent=run?'Ⅱ':'▶';$('play').setAttribute('aria-label',run?'暂停':'播放一天')
  clearInterval(tid)
  if(run)tid=setInterval(()=>{if(!job&&!document.hidden){hour.value=(+hour.value+1)%288;readout()}},119)
  else draw()
 }
 function timeline(e){
  let box=$('plot').getBoundingClientRect()
  hour.value=Math.round(clamp(((e.clientX-box.left)/box.width*306-4)/298,0,1)*287)
  readout()
 }
 function csv(){
  const {pt,n,kind,info}=point
  const header=['date','utc','x_m','y_m','z_m','normal_x','normal_y','normal_z','finish','assembly','wind_ms','outside_C','room_C','cloud','insulation_m','sky_factor','ground_factor','solar_alt_deg','azimuth_deg','direct_Wm2','sky_Wm2','reflected_Wm2','total_Wm2','exterior_C','inside_flux_Wm2','influx_Wm2','storage_Wm2','balance_Wm2',...day.mat.cap.map((_,i)=>'cell_'+(i+1)+'_C')]
  const base=[...pt,...n,info.m,canHeat?(kind===1?'brick':'stone'):'none',cfg.wind,cfg.air,cfg.inside,cfg.cloud,cfg.insulation,obs.sv,obs.gv]
  const text=[header,...day.rows.map(r=>[cfg.date,asTime(r.hour),...base,r.alt,r.az,r.direct,r.sky,r.bounced,r.sw,...(canHeat?[r.skin,r.q,r.incoming,r.storage,r.residual,...r.temp]:Array(5+r.temp.length).fill(''))])].map(row=>row.map(c=>typeof c==='number'?Number(c.toPrecision(11)):c).join(',')).join('\r\n')
  const link=document.createElement('a')
  link.href=URL.createObjectURL(new Blob([text],{type:'text/csv;charset=utf-8'}))
  link.download='74-Huntley-'+cfg.date+'-'+point.face+'.csv';link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),4000)
 }
 function controls(){
  $('lamp').onchange=$('street').onchange=$('style').onchange=flags
  $('old').onclick=()=>{state.old=true;flags()}
  $('new').onclick=()=>{state.old=false;flags()}
  $('choice').onchange=e=>choose(e.target.selectedIndex)
  qa('[data-curve]').forEach(el=>el.onclick=()=>{metric=el.dataset.curve;plot();readout()})
  $('peak').onclick=()=>{play(false);hour.value=Math.round(day.peak(metric).hour*12);readout()}
  $('date').onchange=()=>{$('date').value=$('date').value&&$('date').checkValidity()?$('date').value:cfg.date;refreshInputs()}
  Object.keys(inputs).forEach(id=>$(id).oninput=refreshInputs)
  $('reset').onclick=()=>{
   $('date').value=Bricks.climate.date
   for(const [id,[,factor]]of Object.entries(inputs))$(id).value=Bricks.climate[id]/factor
   play(false);hour.value=185;refreshInputs()
  }
  $('conditions').ontoggle=e=>{if(e.target.open&&innerWidth>820)requestAnimationFrame(()=>$('conditions').scrollIntoView({block:'nearest'}))}
  hour.oninput=()=>{if(run)play(false);readout()}
  $('play').onclick=()=>play(!run);$('download').onclick=csv
  $('plot').onpointerdown=e=>{play(false);$('plot').setPointerCapture(e.pointerId);moving=true;timeline(e)}
  $('plot').onpointermove=e=>{if($('plot').hasPointerCapture(e.pointerId))timeline(e)}
  $('plot').onlostpointercapture=()=>{moving=false;draw()}
  window.addEventListener('keydown',e=>{
   if(e.altKey||e.metaKey||e.ctrlKey||$('methods').open||/INPUT|SELECT|BUTTON|SUMMARY/.test(e.target.tagName))return
   if(e.code==='Space'){e.preventDefault();play(!run)}
   if(/^[1-5]$/.test(e.key))camera(+e.key-1)
   if(e.key==='ArrowRight'||e.key==='ArrowLeft'){play(false);hour.value=(+hour.value+(e.key==='ArrowLeft'?287:1))%288;readout()}
  })
 }
 function nav(){
  const active=new Map();let amount=0,zoomTimer
  function zoom(step){orbit.r=clamp(orbit.r*Math.exp(clamp(step,-.49,.49)),.48,96)}
  function redraw(){
   orbit.az=clamp(orbit.az,-1.32,1.32);orbit.alt=clamp(orbit.alt,-1.127,1.214)
   orbit.aim[0]=clamp(orbit.aim[0],-.4,22.51);orbit.aim[1]=clamp(orbit.aim[1],-2.39,.12);orbit.aim[2]=clamp(orbit.aim[2],.79,20.67)
   draw(true)
  }
  $('home').onclick=()=>camera(preset)
  $('decrease').onclick=()=>{zoom(.31);draw()};$('increase').onclick=()=>{zoom(-.31);draw()}
  qa('#cameras button').forEach((b,i)=>b.onclick=()=>camera(i))
  wall.oncontextmenu=e=>e.preventDefault()
  wall.onpointerdown=e=>{
   wall.setPointerCapture(e.pointerId);active.set(e.pointerId,[e.clientX,e.clientY])
   amount=active.size>1?100:0;moving=true
  }
  wall.onpointermove=e=>{
   if(!active.has(e.pointerId)||!render)return
   let [x,y]=active.get(e.pointerId),dx=e.clientX-x,dy=e.clientY-y,r=wall.clientWidth
   amount+=Math.abs(dx)+Math.abs(dy)
   if(active.size===2){
    const [a,b]=[...active].find(([id])=>id!==e.pointerId)[1]
    const k=Math.max(2,Math.hypot(a-x,b-y))/Math.max(2,Math.hypot(a-e.clientX,b-e.clientY))
    zoom(Math.log(k));orbit.move(dx/(2*r),dy/(2*r),true)
   }else if(amount>4)orbit.move(dx/r,dy/r,e.shiftKey||e.buttons>1)
   active.set(e.pointerId,[e.clientX,e.clientY]);redraw()
  }
  wall.onlostpointercapture=e=>{active.delete(e.pointerId);moving=active.size>0;draw()}
  wall.onpointerup=e=>{
   if(active.size===1&&amount<5)cameraPick(e.clientX,e.clientY)
   active.delete(e.pointerId);moving=active.size>0;draw()
  }
  wall.addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY*(e.deltaMode?.078:.00124));redraw();clearTimeout(zoomTimer);zoomTimer=setTimeout(()=>draw(),135)},{passive:false})
  new ResizeObserver(()=>{if(!moving)draw()}).observe(view)
 }
 $('about').onclick=()=>{play(false);$('methods').showModal()}
 function init(){
  try{
   geometry=Lane.street(STREET)
   ray=Lane.rays(geometry).ray
   camera(0);choose(0);controls()
   const graphics=FacadeGL(wall,geometry)
   render=graphics.render;nav();draw()
   note('拖动转动视角　·　轻点墙面测量',4800)
  }catch(e){
   console.error(e)
   wall.hidden=true;$('flat').hidden=false;$('flat').style.zIndex='0'
   note('三维视图暂不可用。下方保留原始模型与测点数据。')
   document.querySelectorAll('#viewTools button,nav button,#style').forEach(e=>e.disabled=true)
  }
 }
 init()
})();
