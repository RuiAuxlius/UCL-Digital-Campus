/* Projection and timeline for the theatre. Right-handed metric coordinates,
   Z up, columns stored exactly as sent to the vertex processor. */
"use strict";
window.BT=(()=>{
 const TAU=Math.PI*2,clamp=(t,lo,hi)=>Math.min(hi,Math.max(lo,t));
 const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
 const scale=(a,b)=>[a[0]*b,a[1]*b,a[2]*b],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 const norm=v=>Math.sqrt(dot(v,v)),unit=v=>scale(v,1/Math.max(norm(v),1e-10));
 const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 const mix=(a,b,k)=>a*(1-k)+b*k,lerp=(a,b,k)=>a.map((x,i)=>mix(x,b[i],k));
 const m=v=>new Float32Array(v);
 function multiply(a,b){
  const out=new Float32Array(16);
  for(let i=0;i<4;i++)for(let j=0;j<4;j++){
   let v=0;
   for(let k=0;k<4;k++)v+=a[k*4+j]*b[4*i+k];
   out[4*i+j]=v;
  }
  return out;
 }
 function view(eye,aim,up=[0,0,1]){
  const n=unit(sub(eye,aim));
  let r=cross(up,n);
  if(dot(r,r)<1e-8)r=cross([0,1,0],n);
  r=unit(r);const v=unit(cross(n,r));
  return m([r[0],v[0],n[0],0,r[1],v[1],n[1],0,r[2],v[2],n[2],0,-dot(r,eye),-dot(v,eye),-dot(n,eye),1])
 }
 function perspective(mm,ratio,near,far,shift=0){
  const x=2*mm/36,y=x*ratio,a=(far+near)/(near-far),b=2*far*near/(near-far);
  return m([x,0,0,0,0,y,0,0,0,2*shift*ratio,a,-1,0,0,b,0])
 }
 function ortho(w,h,near,far){
  return m([2/w,0,0,0,0,2/h,0,0,0,0,2/(near-far),0,0,0,(far+near)/(near-far),1])
 }
 const up=[0,0,1];
 function framePose(eye,aim,mm,vertical=up,shift=0){
  return {eye,aim,up:vertical,mm,shiftY:shift}
 }
 function clipMatrix(p,aspect,n,f){
  let P=perspective(p.mm,aspect,n,f,p.shiftY||0);
  return multiply(P,view(p.eye,p.aim,p.up||up))
 }
 function apply(M,v){
  const x=v[0],y=v[1],z=v[2],w=v.length>3?v[3]:1;
  return [0,1,2,3].map(i=>M[i]*x+M[4+i]*y+M[8+i]*z+M[12+i]*w)
 }
 function locate(M,p,w,h){
  let [x,y,z,a]=apply(M,p);
  return [(x/a+1)*w*.5,(1-y/a)*h*.5,z/a,a]
 }
 function curve(lines,t,otherwise=0){
  if(!lines?.length)return otherwise;
  let i=0,j=lines.length-1;
  if(t<=lines[0][0])return lines[0][1];
  if(t>=lines[j][0])return lines[j][1];
  while(j-i>1){let k=(i+j)>>1;if(lines[k][0]>t)j=k;else i=k}
  let [a,x]=lines[i],[b,y]=lines[j];return mix(x,y,(t-a)/(b-a))
 }
 function concert(meta,f){
  f=clamp(f,1,meta.motion.frames);
  let i=meta.shots.findIndex(s=>Math.floor(f)>=s.frames[0]&&Math.floor(f)<=s.frames[1]);
  if(i<0)i=meta.shots.length-1;
  let shot=meta.shots[i],z=clamp(f-shot.frames[0],0,shot.poses.length-1);
  let pose=lerp(shot.poses[Math.floor(z)],shot.poses[Math.ceil(z)],z%1);
  return {i,view:framePose(pose.slice(0,3),pose.slice(3,6),pose[9],unit(pose.slice(6,9)),shot.shiftY||0)}
 }
 function plan(meta,f){
  const d=meta.motion,frame=clamp(f,1,d.frames),travel=curve(d.lift,frame);
  return {f:frame,z:travel,phase:frame<73?0:frame<361?1:2,
   keys:Object.fromEntries(Object.entries(d.keys).map(([k,v])=>[k,curve(v,frame)]))}
 }
 function active(role,p){
  if(role==="rows")return p.phase===0;
  if(role==="stairs")return p.phase>0;
  if(role==="rail"||role==="band")return p.phase===2;
  return true
 }
 class Orbit{
  constructor(p){this.set(p)}
  set(p){
   this.aim=p.aim.slice();this.mm=p.mm;this.shift=p.shiftY||0;
   let d=sub(p.eye,p.aim);
   this.r=norm(d);this.alt=Math.atan2(d[2],Math.hypot(d[0],d[1]));this.az=Math.atan2(d[0],-d[1])
  }
  move(x,y,pan=false){
   if(pan){
    let v=this.pose(),z=unit(sub(v.eye,v.aim)),r=unit(cross(up,z)),d=unit(cross(z,r));
    this.aim=add(this.aim,scale(sub(scale(r,-x),scale(d,-y)),this.r*36/this.mm));
   }else{
    this.az=(this.az-x*4.8)%TAU;this.alt=clamp(this.alt+y*4.8,-.41,1.557)
   }
  }
  zoom(d){this.r=clamp(this.r*Math.exp(clamp(d,-1,1)),.08,48)}
  pose(){
   const h=Math.cos(this.alt),v=[Math.sin(this.az)*h,-Math.cos(this.az)*h,Math.sin(this.alt)];
   return framePose(add(this.aim,scale(v,this.r)),[...this.aim],this.mm,up,this.shift)
  }
 }
 return {TAU,clamp,add,sub,scale,dot,norm,unit,cross,mix,lerp,multiply,view,perspective,ortho,framePose,clipMatrix,apply,locate,curve,concert,plan,active,Orbit}
})();

