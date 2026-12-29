/* Project UCL • 74 Huntley Street. A small, auditable single point experiment.
   geometry in metres, heat capacity in J/(m³ K), radiation in W/m².
   Time in UTC, positive wall flow towards the assumed heated interior.
   The plan and the solar approximation are shared with climate/physics.hpp. */
'use strict';
window.Bricks=(()=>{
 const {scale,unit,add,cross,dot}=BT,{sin,cos,PI,pow,exp}=Math
 const rad=PI/180,c55=.5635260489375714,s55=.8260982944957639
 const lat=51.52466016234983*rad,lon=-.13369609291339069
 const dayOfYear=date=>(Date.parse(date+'T00:00:00Z')-Date.parse(date.slice(0,4)+'-01-01T00:00:00Z'))/86400000+1
 const climate={date:'2026-06-22',cloud:.27,wind:3.7,air:17.5,inside:21,insulation:.078}
 function solar(opts,hour,yaw){
  const day=dayOfYear(opts.date),cloud=opts.cloud
  const days=dayOfYear(opts.date.slice(0,4)+'-12-31')
  const g=2*PI/days*(day-1+(hour-12)/24)
  const e=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
  const dec=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(g*2)+.000907*sin(g*2)-.002697*cos(g*3)+.00148*sin(g*3)
  const ha=((hour*60+4*lon+e)/4-180)*rad,z=cos(lat)*cos(dec)*cos(ha)+sin(lat)*sin(dec)
  const east=-cos(dec)*sin(ha),north=cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(ha),alt=Math.asin(z)/rad
  let dni=0,dhi=0
  if(z>0){
   const am=1/(z+.50572*pow(6.07995+alt,-1.6364)),I0=1361*(1+.033*cos(2*PI*day/365))
   dni=I0*pow(.7,pow(am,.678))*(1-.978*pow(cloud,1.547))
   dhi=I0*z*(.103+.208*cloud*(1-.33*cloud))
  }
  const x=c55*east-s55*north,y=s55*east+c55*north
  return {hour,dni,dhi,az:(360+Math.atan2(east,north)/rad)%360,alt,v:[cos(yaw)*x+sin(yaw)*y,-sin(yaw)*x+cos(yaw)*y,z]}
 }
 function visibility(p,ray,lamp,ns=360){
  const {n,pt}=p,origin=add(pt,scale(n,.0013)),a=unit(cross(n,Math.abs(n[2])>.92?[0,1,0]:[0,0,1])),b=cross(n,a)
  let sv=0,gv=0
  for(let i=0;i<ns;i++){
   let t=i*2.3999632297,r2=(i+.5)/ns
   let d=add(scale(n,Math.sqrt(1-r2)),scale(add(scale(a,cos(t)),scale(b,sin(t))),Math.sqrt(r2)))
   if(d[2]>0&&!ray(origin,d,'sun',lamp))sv++
   else if(d[2]<0&&!ray(origin,d,'ground',lamp))gv++
  }
  return {p,origin,ray,lamp,sv:sv/ns,gv:gv/ns}
 }
 function flux(obs,sun){
  const inc=Math.max(0,dot(obs.p.n,sun.v)),above=sun.alt>0
  const beam=above&&inc>0&&!obs.ray(obs.origin,sun.v,'sun',obs.lamp)
  const direct=beam?inc*sun.dni:0,sky=obs.sv*sun.dhi
  const bounced=.12*obs.gv*(sun.dhi+sun.dni*Math.max(0,sun.v[2]))
  return {hour:sun.hour,alt:sun.alt,az:sun.az,inc,beam,sw:direct+sky+bounced,direct,sky,bounced}
 }
 function assembly(kind,insulation,N=1){
  let brick=kind===1
  // Compare two specified experimental wall builds even on small details.
  const layers=[brick?[.104,.74,1.619e6]:[.112,1.46,2.11e6],[insulation,.041,4.9e4],[.105,1.33,1.96e6]]
  const cap=[],R=[],depth=[]
  for(let l=0;l<3;l++){
   const [L,k,c]=layers[l],n=(l===2?4:2)*N
   for(let i=0;i<n;i++){cap.push(c*L/n);R.push(L/k/n);depth.push(L/n)}
  }
  return {cap,R,depth,alpha:brick?.695:.564,eps:brick?.916:.919,hi:7.7}
 }
 function model(mat,step,opts,sv){
  const {cap,R,eps,hi,alpha}=mat,hc=5.7+3.8*opts.wind,hr=eps*5.32
  const hz=hc+hr,skyDelta=9*(1-opts.cloud)*sv
  const G=[1/(1/hz+.5*R[0])]
  for(let i=1;i<R.length;i++)G.push(2/(R[i]+R[i-1]))
  G.push(1/(1/hi+.5*R.at(-1)))
  const C=Float64Array.from(cap,k=>k/step),n=C.length
  const diag=new Float64Array(n),beta=new Float64Array(n)
  const next=new Float64Array(n)
  for(let i=0;i<n;i++){
   const D=C[i]+G[i]+G[i+1]+(i>0?G[i]*beta[i-1]:0)
   diag[i]=1/D;beta[i]=-G[i+1]/D
  }
  function advance(T,sw){
   let eq=opts.air+(alpha*sw-hr*skyDelta)/hz
   // Fully implicit control volumes, Thomas elimination.
   for(let i=0;i<n;i++){
    let rhs=T[i]*C[i]+(i>0?G[i]*next[i-1]:G[i]*eq)+(i===n-1?G[n]*opts.inside:0)
    next[i]=rhs*diag[i]
   }
   for(let i=n-2;i>=0;i--)next[i]-=beta[i]*next[i+1]
   const incoming=(eq-next[0])*G[0],q=(next[n-1]-opts.inside)*G[n]
   const skin=eq-incoming/hz,lining=opts.inside+q/hi
   let storage=0
   for(let i=0;i<n;i++){storage+=C[i]*(next[i]-T[i]);T[i]=next[i]}
   return {skin,lining,q,incoming,storage,residual:incoming-q-storage}
  }
  return {G,hz,hr,advance,skyDelta}
 }
 function solve(obs,opts,yaw,interval=5,N=2){
  const n=1440/interval,dt=interval*60,mat=assembly(obs.p.kind,opts.insulation,N)
  const weather=Array.from({length:n},(_,i)=>flux(obs,solar(opts,i*interval/60,yaw)))
  const m=model(mat,dt,opts,obs.sv)
  const T=new Float64Array(mat.cap.length).fill(.5*(opts.air+opts.inside))
  let cycles=0,drift=0,maxError=0
  do{
   const previous=T.slice()
   for(const k of weather)m.advance(T,k.sw)
   drift=Math.max(...T.map((a,i)=>Math.abs(a-previous[i])));cycles++
  }while(drift>2e-6&&cycles<60)
  const rows=weather.map(k=>{
   let f=m.advance(T,k.sw);maxError=Math.max(maxError,Math.abs(f.residual))
   return {...k,...f,temp:[...T]}
  })
  const sum=(what)=>rows.reduce((a,r)=>a+r[what],0)*interval/60
  const peak=k=>rows.reduce((a,b)=>b[k]>a[k]?b:a)
  return {mat,rows,cycles,interval,drift,maxError,peak,energy:sum('sw')/1000,direct:sum('direct')/1000,hours:sum('beam'),interior:sum('q')/1000}
 }
 return {climate,dayOfYear,solar,visibility,flux,assembly,model,solve}
})();
