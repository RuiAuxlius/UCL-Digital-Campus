const $=id=>document.getElementById(id),all=s=>[...document.querySelectorAll(s)]
const num=(n,k=2)=>Number.isFinite(n)?n.toFixed(k):'—'
const fit=(x,a,b)=>Math.min(Math.max(a,x),b)
const sayNames={north:'北翼',south:'南翼',wilkins:'正立面',street:'高尔街',paving:'主院',dome:'穹顶',west:'门房',portico:'门廊顶'}
const matNames=['铺石','沥青','土与草','砖','板岩','混凝土','玻璃','薄金属','木','水','对照','石材墙']
const directions=['北','东北','东','东南','南','西南','西','西北']
const quantity=['三维风速','近表面风速','入射短波','外表温度','背面热流']
const units=['m/s','m/s','W/m²','°C','W/m²'],keys=['speed','speed','sun','temp','q']
const scales=[[0,3,'6+'],[0,3,'6+'],[0,450,'900+'],['≤10',30,'50+'],['≤−12',0,'12+']]
const rampWind='#2d7bdc,#30e8e0 29%,#f9f5bf 63%,#ff8f25'
const colours=[rampWind,rampWind,'#1f3c58,#be5546 42%,#fba13d 78%,#fff4bf','#4a66c9,#28b5b8 31%,#f2e89d 56%,#f47c39 80%,#bd2037','#1884d1,#e0e6d4 50%,#da4326']
const camera=[
 {focus:[0,-20.2,9.8],yaw:-.32,pitch:.544,size:100,width:148},
 {focus:[0,-59,5],yaw:-.384,pitch:.486,size:49,width:84},
 {focus:[0,.4,12.7],yaw:-.204,pitch:.263,size:34,width:61},
 {focus:[0,9,23],yaw:-.646,pitch:.426,size:41,width:63},
 {focus:[0,-20,7],yaw:.038,pitch:1.255,size:112,width:135}
]
let artist,worker,last,view,index=0,loaded=false,paused=matchMedia('(prefers-reduced-motion: reduce)').matches
let layer=0,band=-1,manualBand=false,side=0,wide=false,customView=false,alive=true,display=0,prevTime=0,clock=0,prevDraw=0
let inbox={},busy=false,autoClock=true,warmMinutes=0,fast=false,single=0,needSky=false,selected=['north','south'].map(k=>SITE.pins[k][0])
let log=[],logged='',lastAir=0,lastHeat=0,lastPath=0,historyReset=false,waitStart=0
const canv=$('view'),plot=$('plot'),mobile=()=>window.innerWidth<700
const blobImage=(blob,file)=>{
 if(!blob)return
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=file;document.body.append(a);a.click();a.remove()
 setTimeout(()=>URL.revokeObjectURL(a.href),6000)
}
const hourTime=m=>String(Math.floor(m/60)%24).padStart(2,'0')+':'+String(Math.floor(m%60)).padStart(2,'0')
const iso=d=>new Date(Date.UTC(2026,0,d)).toISOString().slice(0,10)
const doy=iso=>1+Math.round((Date.parse(iso+'T00:00Z')-Date.UTC(2026,0,1))/86400000)
const pointName=i=>sayNames[Object.keys(SITE.pins).find(k=>SITE.pins[k][0]===i)]||'自选'
let noteTimer=0
function note(text,ms=2600){
 clearTimeout(noteTimer);$('message').textContent=text;$('message').hidden=false
 noteTimer=setTimeout(()=>$('message').hidden=true,ms)
}
function error(e){
 alive=false;$('status').hidden=false;$('status').textContent=String(e?.message||e)
 console.error(e)
 if(worker)worker.terminate()
}
async function inflate(str){
 const buf=atob(str),a=new Uint8Array(buf.length)
 for(let i=0;i<a.length;i++)a[i]=buf.charCodeAt(i)
 const data=new Blob([a]).stream().pipeThrough(new DecompressionStream('deflate'))
 return new Response(data).arrayBuffer()
}
function props(){
 return {cloud:+$('cloud').value/100,day:doy($('date').value),hour:+$('hour').value/60,ext:+$('air').value}
}
function sliders(){
 for(let id of ['from','speed','air','cloud']){
  const n=$(id),out=document.querySelector('output[for="'+id+'"]'),v=+n.value
  n.style.setProperty('--pos',100*(v-n.min)/(n.max-n.min)+'%')
  out.textContent=id==='from'?directions[Math.round(v/45)%8]+' '+v+'°':id==='speed'?v.toFixed(1)+' m/s':id==='air'?v.toFixed(1)+'°C':v+'%'
 }
 $('utc').textContent=hourTime(+$('hour').value)
 $('brief').textContent=$('from').value+'° · '+$('speed').value+' m/s · '+$('cloud').value+'%'
}
function apply(v,forced=false){
 if(!artist)return
 if(v!==undefined)index=v
 const preset=camera[index],w=canv.clientWidth,h=canv.clientHeight
 if(!customView||forced){
  view={...preset,focus:preset.focus.slice(),size:Math.max(preset.size,preset.width*h/w)}
  if(mobile()&&index===0)view.size*=.914
  customView=false
 }
 all('[data-view]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.view===index&&!customView))
 artist.changed=true
}
function resize(){if(artist){artist.resize();apply();if(last)graph()}}
function activeLayer(n){
 layer=n
 all('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.mode===layer))
 $('unit').textContent=units[n];$('quantity').textContent=quantity[n]
 $('gradient').style.background='linear-gradient(90deg,'+colours[n]+')'
 all('#ticks span').forEach((x,i)=>x.textContent=scales[n][i])
 if(!manualBand||(n===0&&band===-2)){$('band').value=n===0?'-1':'-2';changeBand()}
 if(artist)artist.relight=true
 if(last)numbers()
}
function changeBand(){band=+$('band').value;inbox.band=band;lastPath=-1e4;if(artist)artist.relight=true}
function inspect(i){
 side=i
 all('.badge').forEach((b,j)=>b.setAttribute('aria-pressed',side===j))
}
function pick(i,id,go=false){
 if(!Number.isInteger(id)||id<0||id>=SITE.count){note('这一小块没有取样。请点相邻的墙、屋顶或地面。');return}
 inspect(i);selected[i]=id
 const n=$(i?'stationB':'stationA')
 let o=n.querySelector('[data-own]');if(o)o.remove()
 if(![...n.options].some(p=>+p.value===id)){
  const opt=new Option('自选',String(id));opt.dataset.own='1';n.add(opt)
 }
 n.value=id
 inbox.selected=selected.slice();historyReset=true
 if(go&&last)focus(i)
}
function focus(i){
 const r=last.rows[i];if(!r)return
 const [x,y,z]=r.xyz
 view={yaw:x< -25?-.98:x>25?.97:.29,pitch:z>17?.627:.49,focus:[x,y,z],size:Math.max(35,54*canv.clientHeight/canv.clientWidth)}
 customView=true;apply()
}
function numbers(){
 const {sun,rows,met,airTime,thermalTime,initial}=last
 if(!inbox.sky&&!needSky){
  $('hour').value=Math.round(met.hour*60)
  if(document.activeElement!==$('date'))$('date').value=iso(met.day)
  $('utc').textContent=hourTime(Math.round(met.hour*60))
 }
 $('elevation').textContent='太阳高度 '+num(sun.alt,1)+'°'
 $('azimuth').textContent='真方位 '+num(sun.az,1)+'°'
 const names=[]
 for(let j=0;j<2;j++){
  const r=rows[j]
  $('h'+j).textContent=num(r.xyz[2],1);$('u'+j).textContent=r.flow?num(r.speed):'—'
  $('s'+j).textContent=num(r.sun,0);$('t'+j).textContent=num(r.temp,1);$('q'+j).textContent=num(r.q)
  const val=layer<=1&&!r.flow?'—':num(r[keys[layer]],layer===2?0:layer===3?1:2)
  all('.label span')[j].textContent=val+' '+units[layer]
  names.push((j?'B':'A')+' '+matNames[r.material]+' · '+num(r.depth*1000,0)+' mm')
 }
 $('info').textContent=names.join('　　 ')
 $('ground').textContent='气流 '+num(airTime+initial,2)+' s'
 $('clock').textContent='传热 '+Math.round(thermalTime/60)+' min'
 $('ground').title='本次推进 '+num(airTime)+' s，初场 '+num(initial)+' s'
 graph()
}
function pins(){
 if(!artist?.cam||!last)return
 const labels=all('.label'),w=canv.clientWidth,h=canv.clientHeight
 const coords=last.rows.map(q=>stationScreen(artist.cam.P,q.xyz))
 labels.forEach((b,i)=>{
  let [x,y]=coords[i];x*=w;y*=h
  b.hidden=x<12||x>w-8||y<49||y>h-6||!!(i&&last.rows[0].j===last.rows[1].j)
  if(b.hidden)return
  b.style.left=x+'px';b.style.top=y+'px'
  b.classList.toggle('reverse',x>w-b.offsetWidth-12)
  b.title=pointName(last.rows[i].j)+' · 放大'
 })
 const phi=view.yaw+55.7*Math.PI/180
 const angle=Math.atan2(-Math.sin(phi),Math.sin(view.pitch)*Math.cos(phi))
 $('compass').style.transform='rotate('+angle+'rad)'
}
function graph(){
 if(!last||!plot.clientWidth)return
 const w=plot.clientWidth,h=plot.clientHeight,s=Math.min(2,window.devicePixelRatio||1)
 if(plot.width!==Math.round(w*s)||plot.height!==Math.round(h*s)){plot.width=Math.round(w*s);plot.height=Math.round(h*s)}
 const c=plot.getContext('2d');c.setTransform(s,0,0,s,0,0);c.clearRect(0,0,w,h)
 let vals=last.rows.flatMap(r=>[r.temp,...r.layers])
 let lo=Math.floor(Math.min(...vals)-.15),hi=Math.ceil(Math.max(...vals)+.15)
 if(hi-lo<3)hi=lo+3
 c.font='10px DM, sans-serif';c.lineWidth=1
 const X=x=>30+(w-36)*x,Y=y=>7+(h-26)*(1-(y-lo)/(hi-lo))
 for(let i=0;i<=2;i++){
  const a=lo+(hi-lo)*i*.5,y=Y(a)
  c.strokeStyle='#c8d1c8';c.beginPath();c.moveTo(X(0),y);c.lineTo(X(1),y);c.stroke()
  c.fillStyle='#526964';c.textAlign='right';c.fillText(String(a),24,y+3)
 }
 c.textAlign='left';c.fillText('外侧',X(0),h-2);c.textAlign='right';c.fillText('背面',X(1),h-2)
 last.rows.forEach((r,i)=>{
  const color=i?'#047a78':'#bc651a'
  c.strokeStyle=color;c.fillStyle=color;c.lineWidth=1.75;c.beginPath()
  const data=[[0,r.temp],...r.layers.map((t,j)=>[r.depths[j]/r.depth,t])]
  data.forEach(([x,t],j)=>j?c.lineTo(X(x),Y(t)):c.moveTo(X(x),Y(t)))
  c.stroke()
  data.forEach(([x,t])=>{c.beginPath();c.arc(X(x),Y(t),1.9,0,Math.PI*2);c.fill()})
 })
}
function pause(p){
 paused=p;document.body.classList.toggle('paused',paused)
 $('toggle').setAttribute('aria-pressed',!paused)
 $('toggle').querySelector('use').setAttribute('href',paused?'#play':'#pause')
 $('toggle').querySelector('span').textContent=paused?'继续':'暂停'
}
function reset(){
 warmMinutes=single=0;inbox={reset:true,band:-1,quality:mobile()?.37:.665};lastPath=-1e4
 for(const [k,v]of Object.entries({speed:'3.7',from:230,air:'17.5',cloud:27,date:'2026-06-22',hour:840,band:-1}))$(k).value=v
 manualBand=false;band=-1;$('follow').checked=true
 pick(0,SITE.pins.north[0]);pick(1,SITE.pins.south[0]);inspect(0);sliders()
 activeLayer(0);apply(0,true);pause(true);note('恢复预热初场，按继续开始')
}
function zoom(f){customView=true;view.size=fit(view.size*f,6,330);apply()}
function tracking(){
 const fingers=new Map()
 let start=null,dragged=false,pinch=0
 canv.addEventListener('pointerdown',e=>{
  if(!loaded)return
  start=[e.clientX,e.clientY];canv.setPointerCapture(e.pointerId)
  fingers.set(e.pointerId,start);dragged=fingers.size>1
  if(fingers.size===2){let [a,b]=fingers.values();pinch=Math.hypot(b[0]-a[0],b[1]-a[1])}
 })
 canv.addEventListener('pointermove',e=>{
  const a=fingers.get(e.pointerId);if(!a)return
  const x=e.clientX,y=e.clientY,dx=x-a[0],dy=y-a[1]
  if(!dragged&&Math.hypot(x-start[0],y-start[1])<4)return
  dragged=true;fingers.set(e.pointerId,[x,y])
  if(fingers.size===2){
   let [a,b]=fingers.values();let d=Math.hypot(b[0]-a[0],b[1]-a[1])
   if(d>4&&pinch>4)zoom(pinch/d)
   pinch=d;return
  }
  customView=true
  if(e.shiftKey||e.buttons===2){
   const B=artist.cam.basis
   view.focus=view.focus.map((q,i)=>fit(q+(dy*B[1][i]-dx*B[0][i])*view.size/canv.clientHeight,-115,95))
  }else{
   view.pitch=fit(view.pitch+.006*dy,.117,1.5707)
   view.yaw+=.006*dx
  }
  apply()
 })
 function release(e){
  if(!fingers.has(e.pointerId))return
  fingers.delete(e.pointerId)
  if(!dragged&&e.type==='pointerup'){
   const r=canv.getBoundingClientRect()
   const id=artist.hit((e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height)
   pick(e.shiftKey?1:side,id)
  }
 }
 canv.addEventListener('pointerup',release);canv.addEventListener('pointercancel',release)
 canv.addEventListener('contextmenu',e=>e.preventDefault())
 canv.addEventListener('wheel',e=>{e.preventDefault();if(loaded)zoom(Math.exp(fit(e.deltaY*.0014,-.48,.48)))},{passive:false})
}

function controls(){
 all('[data-mode]').forEach(b=>b.onclick=()=>activeLayer(+b.dataset.mode))
 all('[data-view]').forEach(b=>b.onclick=()=>apply(+b.dataset.view,true))
 all('[data-probe]').forEach(b=>b.onclick=()=>{const i=+b.dataset.probe;inspect(i);if(last&&b.classList.contains('label'))focus(i)})
 for(let i=0;i<2;i++){
  const el=$(i?'stationB':'stationA')
  for(let [k,n] of Object.entries(sayNames))el.add(new Option(n,SITE.pins[k][0]))
  el.value=selected[i];el.onchange=()=>pick(i,+el.value)
 }
 $('band').onchange=()=>{manualBand=true;changeBand()}
 for(let id of ['from','speed','cloud','hour','air','date']){
  const el=$(id)
  el.addEventListener('input',()=>{
   if(!loaded)return
   if(id==='date'&&(!el.validity.valid||!el.value))return
   sliders();warmMinutes=0
   if(id==='from'||id==='speed'){
    inbox.air={speed:+$('speed').value,from:+$('from').value};lastPath=-1e4
   }else{inbox.sky=props();needSky=true}
  })
  el.addEventListener('change',()=>{
   if(id==='date'&&(!el.validity.valid||!el.value))el.value=iso(last.met.day)
   if(id==='speed'||id==='from')note('已换来流，重新计算尾流。墙体保留原温度。')
  })
 }
 const actions={
  resetLab:reset,toggle:()=>{pause(!paused);warmMinutes=0},
  next:()=>{pause(true);single++},
  soak:()=>{pause(true);warmMinutes=60},
  closer:()=>zoom(.78),farther:()=>zoom(1.23),home:()=>apply(0,true),
  north:()=>{view.yaw=-55.7*Math.PI/180;view.pitch=1.569;customView=true;apply()},
  save:download,model:exportModel,
  saveImage:()=>canv.toBlob(b=>blobImage(b,'UCL-Main-Quad-'+keys[layer]+'-'+$('utc').textContent.replace(':','')+'Z.png')),
  help:()=>{if($('guide').open)$('guide').close();else $('guide').showModal()},
  fullscreen:()=>{document.body.classList.toggle('wide');setTimeout(resize,30)}
 }
 all('[data-act]').forEach(b=>b.onclick=()=>{if(loaded||b.dataset.act==='help')actions[b.dataset.act]()})
 window.onkeydown=e=>{
  if(e.key==='Escape'&&!$('guide').open&&document.body.classList.contains('wide'))actions.fullscreen()
  if(!loaded||e.target.closest('input,button,select')||$('guide').open)return
  if(e.code==='Space'){e.preventDefault();actions.toggle()}
  if('12345'.includes(e.key)&&e.key.length===1)activeLayer(+e.key-1)
  if(e.key==='r')actions.home()
 }
 $('guide').addEventListener('click',e=>{if(e.target===$('guide')){
  const b=e.target.getBoundingClientRect()
  if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)e.target.close()
 }})
 const a=SITE.stationRMS.all
 $('density').textContent='从 Blender 工程投影地面和外墙，按 0.25 米遮挡网格求光照。浏览器用 '+SITE.dx+' 米的 D3Q19 格子法实时推进 '+SITE.air_cells.toLocaleString('en-US')+' 个流体格点，'+SITE.count.toLocaleString('en-US')+' 个代表面各有八层热单元。以同一组六月条件与 Mac 原版的 8 个位置、49 个时刻对照，风速和表温的均方根差分别是 '+num(a[0])+' m/s 和 '+num(a[2])+' °C。屋顶、转角和树下的结果更受网格影响。超过 3.7 m/s 时，计算时间步按风速反比缩短，有效涡黏度随风速增加。'
 tracking();sliders();pause(paused)
}
function record(r){
 const meta=[r.d,Math.round(r.m*60),r.heat,r.wind,last.wind.from,last.wind.speed,last.met.cloud,last.met.ext]
 let h=JSON.stringify([meta,r.values.map(v=>v.j)])
 if(h===logged)return
 for(let i=0;i<2;i++){
  const v=r.values[i]
  log.push([...meta,i?'B':'A',v.j,...v.xyz,v.material,v.sky,v.airCell,v.flow?v.speed:'',...v.flow||['','',''],v.sun,v.direct,v.film,v.temp,v.q,v.front,...v.layers])
 }
 logged=h
 if(log.length>10000)log.splice(0,2)
}
function download(){
 if(!last)return
 let head='day_2026,minute_utc,thermal_s,wind_s_since_init,from_deg,v10_ms,cloud_fraction,air_C,probe,index,x,y,z,material,sky,air_cell,wind_ms,vx,vy,vz,SW_Wm2,direct_Wm2,hc_Wm2K,temp_C,rear_Wm2,front_Wm2,T1_C,T2_C,T3_C,T4_C,T5_C,T6_C,T7_C,T8_C'
 let data=[head,...log.map(r=>r.map(x=>typeof x==='number'?+x.toFixed(6):x).join(','))]
 blobImage(new Blob(['\ufeff'+data.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}),'Main-Quad-'+$('date').value+'-UTC.csv')
}
let solidFile=null,modelState=0
function exportModel(){
 if(!last||modelState)return
 pause(true);warmMinutes=0;modelState=1
 $('export3d').disabled=true;$('export3d').querySelector('span').textContent='打包中…'
 note('已暂停，正在整理三维网格和测点',22000)
}
function finishModel(r){
 modelState=0;$('export3d').disabled=false;$('export3d').querySelector('span').textContent='三维场景'
 if(r.fileError){note('导出失败，'+r.fileError,6000);return}
 const {file,stats,signature:m}=r.snapshot
 const stamp=iso(m.day)+'-'+hourTime(Math.round(m.hourUTC*60)).replace(':','')+'Z'
 blobImage(new Blob([file],{type:'model/gltf-binary'}),'Main-Quad-'+stamp+'-'+m.layer.replaceAll(' ','-')+'.glb')
 note('已导出 '+stats.points.toLocaleString()+' 个测点和三维模型 · '+(stats.bytes/1048576).toFixed(1)+' MB',5300)
}
function step(now){
 if(!loaded||!alive||busy||document.hidden||$('guide').open)return
 const edited=Object.keys(inbox).length>0
 if(!edited&&modelState===1&&!single){
  modelState=2;busy=true
  const mesh=solidFile.slice(0),camera={...view,ratio:canv.width/canv.height}
  worker.postMessage({export:{layer,band,mesh,groups:AirBuildings.groups,camera}},[mesh])
  return
 }
 const moving=!paused&&!edited&&now-lastAir>=95
 if(!edited&&!moving&&!warmMinutes&&!single)return
 let air=0,m=0
 if(!edited){
  if(single){single--;air=1;m=1}
  else if(warmMinutes){m=Math.min(warmMinutes,3);warmMinutes-=m;air=1}
  else{air=1;if(now-lastHeat>=335)m=1}
 }
 if(air)lastAir=now
 if(m)lastHeat=now
 const lines=band!==-2&&(now-lastPath>220||edited||paused)
 if(lines)lastPath=now
 busy=true
 const set=edited?inbox:null;inbox={}
 worker.postMessage({opts:{airSteps:air,minutes:m,follow:$('follow').checked,lines,set}})
}
function respond(e){
 const r=e.data;busy=false
 if(r.fileError||r.snapshot){finishModel(r);return}
 if(r.error){error(r.error);return}
 if(!alive)return
 if(!loaded){
  loaded=true
  $('status').hidden=true
  document.body.classList.add('loaded')
  lastPath=lastAir=lastHeat=performance.now()
 }
 last=r
 if(r.rows[0].j===selected[0]&&r.rows[1].j===selected[1]){
  if(historyReset){log=[];logged='';historyReset=false}
  if(r.history.length)r.history.forEach(record)
  else if(!log.length||paused||r.thermalTime===0)record({d:r.met.day,m:r.met.hour,heat:r.thermalTime,wind:r.airTime,values:r.rows})
 }
 if(!inbox.sky)needSky=false
 artist.update(last)
 $('status').hidden=true
 const soak=document.querySelector('[data-act=soak]')
 soak.textContent=warmMinutes?'余 '+warmMinutes+' 分':'+1 小时'
 soak.disabled=warmMinutes>0
 numbers()
}
function tick(now){
 if(!alive)return
 step(now)
 const dt=prevTime?Math.min(.15,(now-prevTime)*.001):0
 prevTime=now
 if(last&&!document.hidden){
  const running=!paused&&!$('guide').open&&band!==-2
  if(running)display+=dt
  if(artist.changed||artist.relight||(running&&now-prevDraw>1000/30)){
   artist.render(view,layer,band!==-2,display)
   pins();prevDraw=now
   if(!document.body.dataset.tested){
    artist.poll('主庭院')
    document.body.dataset.tested='ready'
   }
  }
 }
 requestAnimationFrame(tick)
}
async function start(){
 if(!window.DecompressionStream)throw Error('请在近期 Safari、Chrome 或 Firefox 中打开')
 let url=URL.createObjectURL(new Blob([$('core').textContent],{type:'text/javascript'}))
 worker=new Worker(url);worker.onerror=e=>error(e.message||'后台计算无法启动');worker.onmessage=respond
 const [data,restart,temp,mesh,flags]=await Promise.all([inflate(PAYLOAD.site),inflate(PAYLOAD.restart),inflate(PAYLOAD.temp),inflate(AirBuildings.data),PAYLOAD.flags?inflate(PAYLOAD.flags):null])
 for(const k of Object.keys(PAYLOAD))delete PAYLOAD[k];delete AirBuildings.data
 solidFile=mesh
 artist=new Pavilion(canv,SITE,mesh,AirBuildings,data)
 let buffers=[data,restart,temp];if(flags)buffers.push(flags)
 busy=true
 worker.postMessage({init:SITE,site:data,restart,temp,flags,opts:{set:{quality:mobile()?.37:.665},airSteps:0,minutes:0,lines:true}},buffers)
 controls();resize()
 const observer=new ResizeObserver(resize);observer.observe(canv);observer.observe(plot)
 window.addEventListener('pagehide',e=>{if(!e.persisted){worker.terminate();URL.revokeObjectURL(url)}})
 canv.addEventListener('webglcontextlost',e=>{e.preventDefault();error('系统暂停了 GPU，请在关闭其他重负载程序后重新打开。')})
 requestAnimationFrame(tick)
}
start().catch(error)
