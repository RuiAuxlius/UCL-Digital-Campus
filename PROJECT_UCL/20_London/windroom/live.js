// Single Worker. The main thread asks for one response at a time.
// The UTC dial positions the lamp. It never overwrites stored temperatures.
class Laboratory {
 constructor(meta,data,flags,moments,heat){
  const types={'<f4':Float32Array,'<u2':Uint16Array,'|u1':Uint8Array}
  const G=this.g={...meta}
  for(const [k,[at,n,kind]]of Object.entries(meta.archive.shape))G[k]=new types[kind](data,at,n)
  if(flags)G.flags=new Uint8Array(flags)
  this.v=new Flow(G);this.v.relax=G.tau
  this.h=new Skin(G,this.v)
  this.restart=new Int16Array(moments);this.warm=new Int16Array(heat)
  this.streak=new Streaks(G,this.v)
  this.band=-1;this.quality=1;this.chart=false
  this.selected=[G.pins.north[0],G.pins.south[0]]
  this.reset()
 }
 reset(){
  this.v.reset(3.7,230,this.restart)
  Object.assign(this.h.met,{day:173,hour:14,cloud:.27,ext:17.5})
  this.h.reset(this.warm)
  this.selected=[this.g.pins.north[0],this.g.pins.south[0]]
  this.base=this.g.base_s;this.windChange=false
 }
 change(set){
  const {v,h,g}=this
  if(set.reset)this.reset()
  if(set.band!=null)this.band=set.band
  if(set.quality!=null)this.quality=set.quality
  if(set.selected){
   if(set.selected.length!==2||set.selected.some(j=>!Number.isInteger(j)||j<0||j>=g.count))throw Error('Invalid station')
   this.selected=set.selected
  }
  if(set.air){
   const {speed,from}=set.air
   if(speed!==v.speed||from!==v.from){
    // A fresh inflow is a new experiment, not a hidden transformation of old vectors.
    v.reset(speed,from);this.base=0;this.windChange=true
   }
  }
  if(set.sky){
   const {cloud,hour,day,ext}=set.sky
   if(!(cloud>=0&&cloud<=1&&hour>=0&&hour<24&&day>=1&&day<=365&&ext>=-10&&ext<=45))throw Error('Outside weather bounds')
   Object.assign(h.met,{cloud,hour,day,ext})
  }
  h.air();h.solar();h.integrate(0)
 }
 compute({airSteps=1,minutes=0,follow=true}){
  const {v,h}=this
  if(airSteps>0){v.step(airSteps);h.air()}
  let history=[]
  for(let i=0;i<minutes;i++){
   if(follow){
    let mm=Math.round(h.met.hour*60)+1
    h.met.hour=(mm%1440)/60
    if(mm>=1440)h.met.day=h.met.day%365+1
   }
   h.solar();h.integrate(60)
   let s=this.record()
   history.push({m:h.met.hour,d:h.met.day,heat:h.elapsed,wind:v.frame*v.dt,values:s})
  }
  if(!minutes)h.integrate(0)
  return history
 }
 record(){return this.selected.map(i=>this.h.sample(i))}
 frame(opts){
  const {v,h}=this
  if(opts.set)this.change(opts.set)
  const history=this.compute(opts)
  const tex=new Float32Array(4*256*Math.ceil(h.n/256))
  for(let i=0;i<h.n;i++){
   tex[i*4]=h.location[i]<0?-1:h.speed[i];tex[i*4+1]=h.sw[i]
   tex[i*4+2]=h.temp[i];tex[i*4+3]=h.back[i]
  }
  const rows=this.record()
  const flow=opts.lines?this.streak.draw(this.band,this.quality,!!opts.test):null
  return {tex,rows,history,flow,sun:h.sun,airTime:v.frame*v.dt,initial:this.base,met:{...h.met},
    laminar:v.stats,airFrame:v.frame,thermalTime:h.elapsed,wind:{speed:v.speed,from:v.from}}
 }
}
function boot(){
 let lab
 self.onmessage=e=>{
  const d=e.data,t=performance.now()
  if(d.export){
   try{
    const file=campusMoment(lab,d.export)
    self.postMessage({snapshot:file},[file.file])
   }catch(error){self.postMessage({fileError:String(error.message)})}
   return
  }
  try{
   if(d.init)lab=new Laboratory(d.init,d.site,d.flags,d.restart,d.temp)
   const r=lab.frame(d.opts)
   r.elapsed=performance.now()-t
   const buffers=[r.tex.buffer]
   if(r.flow)buffers.push(r.flow.data.buffer)
   self.postMessage(r,buffers)
  }catch(e){self.postMessage({error:e.message+' '+e.stack})}
 }
}
