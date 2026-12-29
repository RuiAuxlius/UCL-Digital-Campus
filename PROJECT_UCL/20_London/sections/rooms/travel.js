'use strict';
// Full-frame gate: Blender uses the sensor width as the shift reference
// for both axes, even with a vertical render format.
function photograph(camera,w,h){
 const n=.022,f=280,l=camera.focal*2/camera.sensor;
 return {...camera,lens:[l,l*w/h,(f+n)/(f-n),2*f*n/(f-n)],shift:[2*camera.shift[0],2*camera.shift[1]*w/h]};
}
function eyeFrame(eye,yaw,pitch,vert,w,h){
 const x=Math.cos(yaw),y=Math.sin(yaw),u=Math.cos(pitch),v=Math.sin(pitch);
 const k=1/Math.tan(vert*.5),n=.032,f=250;
 return {pos:eye,right:[y,-x,0],up:[-x*v,-y*v,u],forward:[x*u,y*u,v],shift:[0,0],lens:[k*h/w,k,(f+n)/(f-n),2*f*n/(f-n)]};
}
function toAngles(v){return [Math.atan2(v[1],v[0]),Math.atan2(v[2],Math.hypot(v[0],v[1]))];}

class Footpath{
 constructor({field,walk,views,frame}){
  this.field=field;this.views=views;this.frame=frame;
  this.s=field.pitch;this.w=field.w;this.h=field.h;
  this.x=field.bounds[0];this.y=field.bounds[1];
  const cells=this.cells=new Int16Array(walk.buffer);
  const start=this.start=new Uint32Array(this.w*this.h+1);
  for(let i=4;i<cells.length;i++)cells[i]+=cells[i-4];
  for(let i=0;i<cells.length;i+=4)start[cells[i+1]*this.w+cells[i]+1]++;
  for(let j=1;j<start.length;j++)start[j]+=start[j-1];
  this.routes=field.routes.map(t=>{
   const steps=t.trace.map(v=>this.world(v));
   const d=[0];for(let i=1;i<steps.length;i++)d.push(d[i-1]+Math.hypot(...minus(steps[i],steps[i-1])));
   return {...t,pos:steps,dist:d};
  });
  this.live=null;this.landing(0);
 }
 world(v){return [this.x+(v[0]+.5)*this.s,this.y+(v[1]+.5)*this.s,v[2]*.001];}
 floorAt(x,y,z,level=this.level){
  const i=Math.floor((x-this.x)/this.s),j=Math.floor((y-this.y)/this.s);
  if(i<0||i>=this.w||j<0||j>=this.h)return null;
  const c=i+j*this.w,a=this.cells;let best=.19451,dest=null;
  for(let p=4*this.start[c],end=4*this.start[c+1];p<end;p+=4){
   if(a[p+3]!==level)continue;
   const surface=.001*a[p+2],rise=Math.abs(surface-z);
   if(rise<best){best=rise;dest=surface;}
  }
  return dest;
 }
 closest(eye,span=3.6,head=1.575){
  const a=this.cells,x=eye[0],y=eye[1],z=eye[2]-head;
  const col=Math.floor((x-this.x)/this.s),row=Math.floor((y-this.y)/this.s),r=Math.ceil(span/this.s);
  let best=span*span,found=null;
  for(let j=Math.max(0,row-r);j<=Math.min(this.h-1,row+r);j++){
   let first=j*this.w+Math.max(0,col-r),last=j*this.w+Math.min(this.w,col+r+1);
   if(last<=first)continue;
   for(let i=this.start[first]*4,n=this.start[last]*4;i<n;i+=4){
    const u=this.x+(a[i]+.5)*this.s,v=this.y+(j+.5)*this.s,h=a[i+2]*.001;
    const d=(x-u)**2+(y-v)**2+1.63*(h-z)**2;
    if(d<best){best=d;found={pos:[u,v,h],level:a[i+3],offset:Math.sqrt(d)};}
   }
  }
  return found;
 }
 landing(k,via=0){
  this.route=k;this.level=this.routes[k].floor;this.distance=0;
  this.auto=false;this.kind='walk';this.id=this.routes[k].camera;
  this.position(via);
 }
 position(d){
  const route=this.routes[this.route],dist=route.dist;
  this.distance=clamp(d,0,dist.at(-1));
  let a=0,b=dist.length-1;
  while(b>a+1){const c=(a+b)>>1;if(dist[c]<this.distance)a=c;else b=c;}
  const f=clamp((this.distance-dist[a])/(dist[b]-dist[a]),0,1);
  const v=mix(route.pos[a],route.pos[b],f);
  const ground=this.floorAt(v[0],v[1],f<.5?route.pos[a][2]:route.pos[b][2]);
  this.foot=[v[0],v[1],ground??route.pos[f<.5?a:b][2]];
  // Smooth the eye along the sequence without moving the contact point
  // outside its measured clearance or cutting across a stair landing.
  function average(idx){
   let w=0,q=[0,0,0];
   for(let j=-5;j<=5;j++){
    let k=clamp(idx+j,0,dist.length-1),g=(6-Math.abs(j));
    q=plus(q,scale(route.pos[k],g));w+=g;
   }
   return scale(q,1/w);
  }
  const eye=mix(average(a),average(b),f);
  const ease=Math.min(1,this.distance/.24,(dist.at(-1)-this.distance)/.24);
  let damp=.77*ease;let at=mix(this.foot,eye,damp);
  // Don't let a smoothed camera cut a corner at a chair or at the
  // platform edge. Use only the lateral share with valid headroom.
  while(damp>.024&&this.floorAt(at[0],at[1],this.foot[2])===null){
   damp*=.5;at=mix(this.foot,eye,damp);
  }
  if(this.floorAt(at[0],at[1],this.foot[2])===null)at=this.foot.slice();
  this.pos=[at[0],at[1],lerp(this.foot[2],eye[2],.77*ease)+1.575];
  const targets=route.look,t=this.distance/dist.at(-1)*(targets.length-1);
  const j=Math.min(targets.length-2,Math.floor(t)),u=t-j;
  const aim=mix(targets[j],targets[j+1],u*u*(3-2*u));
  [this.yaw,this.pitch]=toAngles(minus(aim,this.pos));
 }
 gate(id){
  const v=this.views[id];this.id=Number(id);this.auto=false;this.kind='camera';
  this.pos=[...v.pos];[this.yaw,this.pitch]=toAngles(v.forward);
 }
 stepIn(){
  const pt=this.closest(this.pos,3.);
  if(!pt)return false;
  this.auto=false;this.kind='walk';this.foot=pt.pos;this.pos=plus(pt.pos,[0,0,1.575]);this.level=pt.level;
  this.pitch=clamp(this.pitch,-1.3,1.3);return true;
 }
 view(w,h,fov){
  if(this.kind==='camera')return photograph(this.views[this.id],w,h);
  return eyeFrame(this.pos,this.yaw,this.pitch,fov,w,h);
 }
 track(dx,dy){
  if(Math.abs(dx)+Math.abs(dy)<.000001)return false;
  const x=this.foot[0],y=this.foot[1],z=this.foot[2];
  const h=this.floorAt(x+dx,y+dy,z);
  if(h==null)return false;
  if(dx&&dy){
   const a=this.floorAt(x+dx,y,z),b=this.floorAt(x,y+dy,z);
   if(a===null||b===null||Math.abs(a-h)>.1941||Math.abs(b-h)>.1941)return false;
  }
  this.foot=[x+dx,y+dy,h];return true;
 }
 advance(horizontal,vertical,rise){
  const x=Math.cos(this.yaw),y=Math.sin(this.yaw);
  if(this.kind==='fly'){
   this.pos=plus(this.pos,[horizontal*y+vertical*x*Math.cos(this.pitch),-horizontal*x+vertical*y*Math.cos(this.pitch),rise+vertical*Math.sin(this.pitch)]);
   const b=this.field.lightbox;
   this.pos=this.pos.map((v,i)=>clamp(v,b[i]+.05,b[i+3]-.05));return true;
  }
  if(this.kind!=='walk')return false;
  const n=Math.max(1,Math.ceil(Math.hypot(horizontal,vertical)/(.44*this.s)));
  const dx=(horizontal*y+vertical*x)/n,dy=(-horizontal*x+vertical*y)/n;
  let moved=false;
  for(let j=0;j<n;j++){
   // Ignore tiny trigonometric components of a cardinal keyboard direction.
   const vx=Math.abs(dx)<1e-10?0:dx,vy=Math.abs(dy)<1e-10?0:dy;
   moved=(this.track(vx,vy)||this.track(vx,0)||this.track(0,vy))||moved;
  }
  return moved;
 }
 follow(dt){
  const delta=this.foot[2]+1.575-this.pos[2];
  this.pos=[this.foot[0],this.foot[1],Math.abs(delta)<.0006?this.foot[2]+1.575:this.pos[2]+delta*(1-Math.exp(-dt*18.8))];
  return Math.abs(delta)>.0006;
 }
}
