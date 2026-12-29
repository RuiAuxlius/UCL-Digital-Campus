// Same astronomical convention and meteorological assumptions as climate/physics.hpp.
// 2026, day number includes January 1. Hours are UTC, no daylight-saving offset.
function sunAt(day,hour,cloud){
 const g=2*Math.PI/365*(day-1+(hour-12)/24)
 const e=229.18*(.000075+.001868*Math.cos(g)-.032077*Math.sin(g)-.014615*Math.cos(2*g)-.040849*Math.sin(2*g))
 const d=.006918-.399912*Math.cos(g)+.070257*Math.sin(g)-.006758*Math.cos(2*g)+.000907*Math.sin(2*g)-.002697*Math.cos(3*g)+.00148*Math.sin(3*g)
 const ha=((hour*60-4*.13369609291339069+e)/4-180)*deg,l=51.52466016234983*deg
 const z=Math.cos(l)*Math.cos(d)*Math.cos(ha)+Math.sin(l)*Math.sin(d)
 const east=-Math.cos(d)*Math.sin(ha),north=Math.cos(l)*Math.sin(d)-Math.sin(l)*Math.cos(d)*Math.cos(ha)
 const az=(Math.atan2(east,north)/deg+360)%360,alt=Math.asin(minmax(z,-1,1))/deg
 let dni=0,dhi=0
 if(z>0){
  const m=1/(z+.50572*Math.pow(6.07995+alt,-1.6364))
  const e0=1361*(1+.033*Math.cos(2*Math.PI*day/365))
  dni=e0*Math.pow(.7,Math.pow(m,.678))*(1-.978*Math.pow(cloud,1.547))
  dhi=e0*z*(.103+.208*cloud*(1-.33*cloud))
 }
 return {az,alt,dni,dhi,z,x:cos55*east-sin55*north,y:sin55*east+cos55*north}
}
function beam(survey,ox,oy,oz,sun){
 const Q=1024*768
 if(sun.z<=.0001)return 0
 const p=Math.sqrt(sun.x*sun.x+sun.y*sun.y)
 if(p<.0001)return 1
 const dx=.829*sun.x/p,dy=.829*sun.y/p,dz=.829*.25*100*sun.z/p,path=.829*.25/p
 let d=0,x=ox,y=oy,z=oz*100+4.1
 for(let n=0;n<1600;n++){
  x+=dx;y+=dy;z+=dz
  if(x<0||x>=1024||y<0||y>=768||z>8000)break
  const j=(x|0)+1024*(y|0)
  if(survey[j]>z&&!(z>survey[3*Q+j]&&z<survey[4*Q+j]))return 0
  const c=survey[Q+j]
  if(z<c&&z>.269*c)d+=.87*.171*path
  if(d>7)return 0
 }
 return Math.exp(-d)
}
const assemble=(r,s,t,abs,em,inside)=>{
 const R=[],C=[],G=[],H=[]
 let depth=0
 for(const [layer,n] of [[r,2],[s,2],[t,4]])for(let j=0;j<n;j++){
  const delta=layer[0]/n
  R.push(.5*delta/layer[1]);C.push(delta*layer[2]);H.push(depth+.5*delta)
  depth+=delta
 }
 G[0]=0
 for(let j=1;j<8;j++)G[j]=1/(R[j-1]+R[j])
 G[8]=1/(R[7]+1/inside)
 return {R,C,G,H,abs,em,inside,depth,r,s,t}
}
function book(insulation=.078){
 const ground=[.46,1.24,1.8e6],base=[.12,1.21,1.62e6],ins=[insulation,.041,49000],lining=[.105,1.33,1.96e6]
 return [
 assemble([.07,1.46,2.11e6],base,ground,.59,.934,8),
 assemble([.063,.83,1.98e6],base,ground,.887,.951,8),
 assemble([.04,.46,1.39e6],[.14,.86,1.71e6],ground,.747,.971,8),
 assemble([.104,.74,1.619e6],ins,lining,.695,.916,7.7),
 assemble([.017,2.01,2.097e6],ins,lining,.798,.911,7.7),
 assemble([.074,1.712,2.05e6],ins,lining,.655,.907,7.7),
 assemble([.006,1,1.913e6],[.016,.092,1260],[.008,1,1.91e6],.237,.839,7.7),
 assemble([.004,44,3.644e6],ins,lining,.457,.684,7.7),
 assemble([.033,.146,1.19e6],ins,[.039,.155,1.108e6],.652,.935,7.7),
 assemble([.04,.6,4.18e6],[.14,.6,4.18e6],ground,.892,.953,8),
 assemble([.05,1,2e6],[.05,1,2e6],[.1,1,2e6],0,0,10),
 assemble([.112,1.46,2.11e6],ins,lining,.564,.919,7.7)]
}
