/* Render the actual .grid and .walls samples. Geometry is rasterised to IDs
   only when the camera moves. The colour pass and picker read the exact
   same ID. No aerial image or pre-rendered colour plate is involved. */
'use strict';
const DEG=Math.PI/180, bound=(x,a,b)=>Math.max(a,Math.min(b,x)), mix=(a,b,x)=>a+(b-a)*x;
const MODES=[
 {name:'表面温度',unit:'°C',lo:12,hi:52,d:1,col:['213d72','24698d','2b9b9b','86ccaf','efe5a1','ffbc6b','ed6d42','ad3235','630e2e']},
 {name:'短波辐照度',unit:'W/m²',lo:0,hi:1000,d:0,col:['182942','34436f','624783','9a537a','c86a59','ec9553','ffce73','ffed9b','fff9e1']},
 {name:'背面热流密度',unit:'W/m²',lo:-8,hi:8,d:1,col:['244273','21698e','629ec2','91c7d9','d6ddca','f0c89c','ed9162','c9573d','7e2831']},
 {name:'局部风速',unit:'m/s',lo:0,hi:8,d:1,col:['172839','1d4460','17618b','157f99','229e9b','47b995','8bce9b','d6e39f','fff1c7']},
 {name:'全天入射能量',unit:'kWh/m²',lo:0,hi:8,d:2,col:['172639','264b68','356477','628782','a7b888','ebd27d','f4b958','f38746','df4837']}
];
for(const m of MODES){
 const anchors=m.col.map(s=>[0,2,4].map(j=>parseInt(s.slice(j,j+2),16)));
 m.lut=new Uint8Array(256*4);
 for(let i=0;i<256;i++){
  const x=i/255*(anchors.length-1),a=Math.min(anchors.length-2,Math.floor(x));
  for(let j=0;j<3;j++)m.lut[4*i+j]=Math.round(mix(anchors[a][j],anchors[a+1][j],x-a));
  m.lut[4*i+3]=255;
 }
}
function readValue(word,mode){
 if(mode===0)return ((word&1023)-200)/10;
 if(mode===1)return word>>>21;
 return (((word>>>10)&2047)-1024)/10;
}
class Survey{
 constructor(buf,energy){
  this.f=new Int16Array(buf.buffer);this.u=new Uint16Array(buf.buffer);
  this.g=buf;this.e=new Uint16Array(energy.buffer);this.n=this.e.length;
  this.v=new Float32Array(this.n*2);this.dark=new Uint8Array(this.n);
  this.W=OBS.width;this.H=OBS.height;
  const x=this.f;
  for(let i=0;i<this.n;i++){
   let q=8*i;this.v[2*i]=Math.hypot(x[q+5],x[q+6],x[q+7])/256;
   this.v[2*i+1]=this.e[i]*.01;
   let edge=0;
   if(i<OBS.horiz&&i>this.W&&i<OBS.horiz-this.W&&i%this.W&&i%this.W!==this.W-1){
    let z=x[q+2];
    edge=(Math.abs(z-x[q-6])>62)+(Math.abs(z-x[q+10])>62)+(Math.abs(z-x[q+2-this.W*8])>62)+(Math.abs(z-x[q+2+this.W*8])>62);
   }
   this.dark[i]=Math.max(146,250-edge*31-Math.round((255-buf[16*i+9])*.073));
  }
 }
 slopes(){
  // Measure each corner from the cells sharing it. Average geometry only
  // within a single run of roof, never the temperature or sample address.
  const tilt=new Int16Array(this.n*4),w=this.W,h=this.H,f=this.f;
  for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){
   let i=y*w+x,c=f[8*i+2];
   for(let j=0;j<4;j++){
    let dx=j&1?1:-1,dy=j&2?w:-w;
    let a=f[8*(i+dx)+2]-c,b=f[8*(i+dy)+2]-c,d=f[8*(i+dy+dx)+2]-c;
    if(a===0&&b===0&&d===0)continue;
    let t=0,n=1;
    if(Math.abs(a)<=53){t+=a;n++}
    if(Math.abs(b)<=53){t+=b;n++}
    if(n===3&&Math.abs(d)<=78){t+=d;n++}
    tilt[4*i+j]=Math.round(t/n);
   }
  }
  return tilt
 }
 point(id){let i=8*id;return [this.f[i]*.01,this.f[i+1]*.01,this.f[i+2]*.01]}
 station(id){return {coord:this.point(id),i:id,material:this.g[16*id+8],sky:this.g[16*id+9]/255,speed:this.v[2*id],dose:this.v[2*id+1],wall:id>=OBS.horiz}}
}
class Pivot{
 constructor(){this.reset()}
 reset(){this.yaw=.342;this.alt=38.5*DEG;this.x=-1.9;this.y=-11.9;this.z=5.;this.zoom=1;this.fit()}
 fit(){
  this.fx=-Math.sin(this.yaw);this.fy=Math.cos(this.yaw);this.s=Math.sin(this.alt);this.c=Math.cos(this.alt);
  this.m=Math.min((this.sw||860)/163,(this.sh||720)/118)*this.zoom;
 }
 size(w,h){this.sw=w;this.sh=h;this.fit()}
 screen(p){
  let dx=p[0]-this.x,dy=p[1]-this.y,dz=p[2]-this.z;
  return [this.sw*.5+this.m*(dx*this.fy-dy*this.fx),this.sh*.5-this.m*((dx*this.fx+dy*this.fy)*this.s+dz*this.c)];
 }
 shift(dx,dy){
  let a=-dx/this.m,b=dy/this.m/this.s;
  this.x=bound(this.x+this.fy*a+this.fx*b,-122,166);this.y=bound(this.y-this.fx*a+this.fy*b,-115,111);
 }
 rotate(ax,ay){this.yaw+=ax;this.alt=bound(this.alt+ay,.19,Math.PI/2);this.fit()}
 scale(t,x=this.sw/2,y=this.sh/2){
  const old=this.zoom;
  this.zoom=bound(this.zoom*t,.393,7.3);this.fit();
  this.shift((x-this.sw*.5)*(1-this.zoom/old),(y-this.sh*.5)*(1-this.zoom/old));
 }
}
const projection=`#version 300 es
precision highp float;
precision highp int;
layout(location=0) in vec3 pos;
layout(location=1) in float yaw;
layout(location=2) in float dark;
layout(location=3) in vec4 tilt;
uniform vec3 origin;
uniform vec4 axes;
uniform vec3 sheet;
flat out vec4 tag;
void main(){
 vec3 p=pos*.01-origin;
 float x=float(gl_VertexID&1)*2.-1.;
 float y=float((gl_VertexID>>1)&1)*2.-1.;
 float brightness=dark;
 float footprint=max(.264,.55/sheet.z);
 if(yaw>65534.){
  p.xy+=vec2(x,y)*footprint;
  p.z+=tilt[gl_VertexID]*.01;
 }else{
  float angle=yaw*(6.283185307/65533.);
  vec2 n=vec2(cos(angle),sin(angle));
  p.xy+=x*vec2(-n.y,n.x)*max(.329,footprint);
  p.z+=y*footprint;
  brightness*=.902+.099*dot(n,vec2(-.675,-.737));
 }
 float a=dot(p.xy,vec2(axes.y,-axes.x)),b=dot(p.xy,axes.xy);
 gl_Position=vec4(a*sheet.x,(b*axes.z+p.z*axes.w)*sheet.y,(b*axes.w-p.z*axes.z)/512.,1.);
 int id=gl_InstanceID+1;
 tag=vec4(float(id&255)/255.,float((id>>8)&255)/255.,float(id>>16)/255.,brightness);
}`;
const ids=`#version 300 es
precision highp float;
flat in vec4 tag;
out vec4 fragColor;
void main(){fragColor=tag;}`;
const flat=`#version 300 es
void main(){
 vec2 corners[3]=vec2[3](vec2(-1.,-1.),vec2(3.,-1.),vec2(-1.,3.));
 gl_Position=vec4(corners[gl_VertexID],0.,1.);
}`;
const colour=`#version 300 es
precision highp float;
precision highp int;
precision highp usampler2D;
precision highp sampler2D;
uniform sampler2D sites;
uniform sampler2D palette;
uniform sampler2D fixedData;
uniform usampler2D frameA;
uniform usampler2D frameB;
uniform vec2 span;
uniform int mode;
uniform float alpha;
out vec4 outColor;
float getValue(uint q){
 if(mode==0)return float(int(q&1023u)-200)*.1;
 if(mode==1)return float(q>>21u);
 return float(int((q>>10u)&2047u)-1024)*.1;
}
void main(){
 ivec2 p=ivec2(gl_FragCoord.xy);
 vec4 code=texelFetch(sites,p,0);
 ivec3 b=ivec3(code.rgb*255.+.5);
 int key=b.x+256*b.y+65536*b.z-1;
 if(key<0){outColor=vec4(0.);return;}
 ivec2 k=ivec2(key%1024,key/1024);
 float val;
 if(mode>2){
  vec2 v=texelFetch(fixedData,k,0).xy;
  val=mode==3?v.x:v.y;
 }else{val=mix(getValue(texelFetch(frameA,k,0).r),getValue(texelFetch(frameB,k,0).r),alpha);}
 float t=clamp((val-span.x)/(span.y-span.x),0.,1.);
 vec3 rgb=texture(palette,vec2(t,.5)).rgb;
 outColor=vec4(rgb*(.27+.73*code.a),1.);
}`;
class MapGPU{
 constructor(canvas,site,camera,gl){
  this.el=canvas;this.s=site;this.p=camera;this.g=gl;
  const G=gl;
  function shader(src,type){
   let s=G.createShader(type);G.shaderSource(s,src);G.compileShader(s);
   if(!G.getShaderParameter(s,G.COMPILE_STATUS))throw Error(G.getShaderInfoLog(s));return s
  }
  function program(v,f){
   let p=G.createProgram();G.attachShader(p,shader(v,G.VERTEX_SHADER));G.attachShader(p,shader(f,G.FRAGMENT_SHADER));G.linkProgram(p);
   if(!G.getProgramParameter(p,G.LINK_STATUS))throw Error(G.getProgramInfoLog(p));return p
  }
  function tex(filter){
   let texture=G.createTexture();G.bindTexture(G.TEXTURE_2D,texture);
   for(let p of [G.TEXTURE_MIN_FILTER,G.TEXTURE_MAG_FILTER])G.texParameteri(G.TEXTURE_2D,p,filter||G.NEAREST);
   for(let p of [G.TEXTURE_WRAP_S,G.TEXTURE_WRAP_T])G.texParameteri(G.TEXTURE_2D,p,G.CLAMP_TO_EDGE);
   return texture
  }
  function array(data){let b=G.createBuffer();G.bindBuffer(G.ARRAY_BUFFER,b);G.bufferData(G.ARRAY_BUFFER,data,G.STATIC_DRAW)}
  function attr(i,n,t,stride,offset,norm=false){G.vertexAttribPointer(i,n,t,norm,stride,offset);G.enableVertexAttribArray(i);G.vertexAttribDivisor(i,1)}
  this.geo=program(projection,ids);this.look=program(flat,colour);
  this.mesh=G.createVertexArray();G.bindVertexArray(this.mesh);
  array(site.g);attr(0,3,G.SHORT,16,0);attr(1,1,G.UNSIGNED_SHORT,16,6);array(site.dark);attr(2,1,G.UNSIGNED_BYTE,1,0,true);
  array(site.slopes());attr(3,4,G.SHORT,8,0);
  G.bindVertexArray(null);G.disable(G.DITHER);
  this.box=G.createFramebuffer();this.z=G.createRenderbuffer();
  this.textures=[tex(),tex(G.LINEAR),tex(),tex(),tex()];
  this.nrow=Math.ceil(site.n/1024);
  const length=1024*this.nrow;
  let fixed=new Float32Array(length*2);fixed.set(site.v);
  G.bindTexture(G.TEXTURE_2D,this.textures[2]);
  G.texImage2D(G.TEXTURE_2D,0,G.RG32F,1024,this.nrow,0,G.RG,G.FLOAT,fixed);
  this.padded=new Uint32Array(length);
  this.clock=[-1,-1];this.m=-1;
  G.useProgram(this.look);
  ['sites','palette','fixedData','frameA','frameB'].forEach((k,i)=>G.uniform1i(G.getUniformLocation(this.look,k),i));
  for(let i of [3,4]){
   G.bindTexture(G.TEXTURE_2D,this.textures[i]);
   G.texImage2D(G.TEXTURE_2D,0,G.R32UI,1024,this.nrow,0,G.RED_INTEGER,G.UNSIGNED_INT,null);
  }
  this.id=new Uint8Array(4);
 }
 layout(){
  let G=this.g,p=this.p,w=this.el.width,h=this.el.height;
  G.activeTexture(G.TEXTURE0);
  G.bindFramebuffer(G.FRAMEBUFFER,this.box);
  if(this.w!==w||this.h!==h){
   this.w=w;this.h=h;
   G.bindTexture(G.TEXTURE_2D,this.textures[0]);
   G.texImage2D(G.TEXTURE_2D,0,G.RGBA8,w,h,0,G.RGBA,G.UNSIGNED_BYTE,null);
   G.framebufferTexture2D(G.FRAMEBUFFER,G.COLOR_ATTACHMENT0,G.TEXTURE_2D,this.textures[0],0);
   G.bindRenderbuffer(G.RENDERBUFFER,this.z);G.renderbufferStorage(G.RENDERBUFFER,G.DEPTH_COMPONENT24,w,h);
   G.framebufferRenderbuffer(G.FRAMEBUFFER,G.DEPTH_ATTACHMENT,G.RENDERBUFFER,this.z);
   if(G.checkFramebufferStatus(G.FRAMEBUFFER)!==G.FRAMEBUFFER_COMPLETE)throw Error('WebGL depth target');
  }
  G.viewport(0,0,w,h);
  G.clearColor(0,0,0,0);G.clear(G.COLOR_BUFFER_BIT|G.DEPTH_BUFFER_BIT);G.enable(G.DEPTH_TEST);
  G.useProgram(this.geo);G.bindVertexArray(this.mesh);
  G.uniform3f(G.getUniformLocation(this.geo,'origin'),p.x,p.y,p.z);G.uniform4f(G.getUniformLocation(this.geo,'axes'),p.fx,p.fy,p.s,p.c);
  G.uniform3f(G.getUniformLocation(this.geo,'sheet'),2*p.m/p.sw,2*p.m/p.sh,p.m*w/p.sw);
  G.drawArraysInstanced(G.TRIANGLE_STRIP,0,4,this.s.n);
  G.bindVertexArray(null);G.bindFramebuffer(G.FRAMEBUFFER,null);G.disable(G.DEPTH_TEST);
 }
 paint(m,A,B,k,clock){
  let G=this.g,conf=MODES[m];
  G.useProgram(this.look);
  for(let i=0;i<this.textures.length;i++){G.activeTexture(G.TEXTURE0+i);G.bindTexture(G.TEXTURE_2D,this.textures[i]);}
  if(this.m!==m){
   this.m=m;
   G.activeTexture(G.TEXTURE1);G.texImage2D(G.TEXTURE_2D,0,G.RGBA,256,1,0,G.RGBA,G.UNSIGNED_BYTE,conf.lut);
   G.uniform1i(G.getUniformLocation(this.look,'mode'),m);G.uniform2f(G.getUniformLocation(this.look,'span'),conf.lo,conf.hi)
  }
  if(m<3){
   for(let i=0;i<2;i++)if(this.clock[i]!==clock+i){
    this.clock[i]=clock+i;
    this.padded.set(i===0?A:B);
    G.activeTexture(G.TEXTURE0+3+i);
    G.texSubImage2D(G.TEXTURE_2D,0,0,0,1024,this.nrow,G.RED_INTEGER,G.UNSIGNED_INT,this.padded);
   }
  }
  G.uniform1f(G.getUniformLocation(this.look,'alpha'),k);
  G.drawArrays(G.TRIANGLES,0,3);
 }
 pick(x,y){
  let g=this.g,d=this.id;
  g.bindFramebuffer(g.FRAMEBUFFER,this.box);
  g.readPixels(Math.floor(x*this.w/this.p.sw),this.h-1-Math.floor(y*this.h/this.p.sh),1,1,g.RGBA,g.UNSIGNED_BYTE,d);
  g.bindFramebuffer(g.FRAMEBUFFER,null);return d[0]+d[1]*256+d[2]*65536-1;
 }
}

// Fallback for web views without accelerated WebGL 2. The ID buffer is
// small and independent of the half-hour index, just like the GPU path.
class MapCPU{
 constructor(el,s,p){
  this.el=el;this.s=s;this.p=p;this.g=el.getContext('2d',{alpha:true});
  this.lowPower=true
 }
 layout(){
  let w=this.w=this.el.width,h=this.h=this.el.height,n=w*h,p=this.p;
  if(!this.ids||this.ids.length!==n||this.image.width!==w){
   this.ids=new Int32Array(n);this.depth=new Float32Array(n);this.image=this.g.createImageData(w,h)
  }
  let id=this.ids,d=this.depth;
  d.fill(Infinity);id.fill(-1);
  const f=this.s.f,ratio=w/p.sw*p.m;
  const r=bound(Math.ceil(.291*ratio),1,11);
  for(let j=0;j<this.s.n;j++){
   let k=j*8,x=f[k]*.01-p.x,y=f[k+1]*.01-p.y,z=f[k+2]*.01-p.z;
   let forward=x*p.fx+y*p.fy;
   let a=Math.round(w*.5+(x*p.fy-y*p.fx)*ratio),b=Math.round(h*.5-(forward*p.s+z*p.c)*ratio);
   if(a<0||a>=w||b<0||b>=h)continue;
   let q=forward*p.c-z*p.s;
   for(let v=Math.max(0,b-r);v<=Math.min(h-1,b+r);v++){
    for(let l=Math.max(0,a-r)+v*w,high=Math.min(w-1,a+r)+v*w;l<=high;l++){
     if(q<d[l]){d[l]=q;id[l]=j}
    }
   }
  }
 }
 paint(m,A,B,s){
  const img=this.image,out=img.data,g=this.s,id=this.ids,cfg=MODES[m],lut=cfg.lut;
  for(let i=0,j=0;i<id.length;i++,j+=4){
   let k=id[i];if(k<0){out[j+3]=0;continue}
   let val=m<3?mix(readValue(A[k],m),readValue(B[k],m),s):g.v[2*k+m-3];
   let l=4*Math.round(255*bound((val-cfg.lo)/(cfg.hi-cfg.lo),0,1)),v=(.27+.73*g.dark[k]/255)*(k<OBS.horiz?1:.905);
   out[j]=v*lut[l];out[j+1]=v*lut[l+1];out[j+2]=v*lut[l+2];out[j+3]=255;
  }
  this.g.putImageData(img,0,0)
 }
 pick(x,y){return this.ids[Math.floor(x*this.w/this.p.sw)+this.w*Math.floor(y*this.h/this.p.sh)]??-1}
}
function createMap(el,field,camera){
 let gl;
 try{
  if(!location.search.includes('cpu=1'))gl=el.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false,powerPreference:'low-power',alpha:true});
  if(gl)return new MapGPU(el,field,camera,gl)
 }catch(e){
  console.warn('WebGL2',String(e));
  const replacement=el.cloneNode(false);el.replaceWith(replacement);el=replacement;
 }
 return new MapCPU(el,field,camera)
}
// Sample a near-ground or near-roof field. Break the streamline instead
// of putting a trace through a discontinuous surface. Height above the
// matched roof is schematic. Particle lifespan never sets the wind speed.
class Traces{
 constructor(el,s,p){
  this.el=el;this.g=el.getContext('2d');this.p=p;this.s=s;this.dots=[];
  this.x0=s.f[0]*.01;this.y0=s.f[1]*.01;this.active=false;this.last=0;
  this.visible=[]
 }
 size(){
  const w=this.el.width,h=this.el.height,p=this.p,s=this.s;
  this.g.setTransform(w/p.sw,0,0,h/p.sh,0,0);this.clear();
  this.dots.length=0;this.visible.length=0;
  if(!this.active)return;
  for(let k=0;k<OBS.horiz;k+=4){
   let j=k*8,x=s.f[j]*.01,y=s.f[j+1]*.01,z=s.f[j+2]*.01;
   if(s.v[2*k]<.15)continue;
   let a=p.screen([x,y,z+1.75]);if(a[0]>-18&&a[0]<p.sw+18&&a[1]>-18&&a[1]<p.sh+18)this.visible.push(k)
  }
 }
 clear(){this.g.clearRect(0,0,this.p.sw,this.p.sh);this.last=0}
 particle(old){
  let f=this.s.f;
  for(let it=0;it<6;it++){
   let k=this.visible[Math.floor(Math.random()*this.visible.length)]*8;
   if(!isFinite(k))break;
   const pt={x:.01*f[k],y:.01*f[k+1],z:.01*f[k+2],age:0,end:.66+Math.random()*2.73};
   if(!old)return pt;
   Object.assign(old,pt);return old
  }
  return null
 }
 draw(now){
  if(!this.active||this.last&&now-this.last<32)return;
  const dt=this.last?bound((now-this.last)*.001,.008,.12):.04;
  this.last=now;
  const g=this.g,p=this.p,s=this.s,f=s.f;
  if(!this.visible.length)return;
  g.globalCompositeOperation='destination-out';g.fillStyle='rgba(0,0,0,.095)';g.fillRect(0,0,p.sw,p.sh);
  g.globalCompositeOperation='source-over';
  let n=Math.min(3200,Math.round(p.sw*p.sh/548));
  while(this.dots.length<n){
   let q=this.particle(null);if(!q)break;
   q.age=Math.random()*q.end;this.dots.push(q)
  }
  g.beginPath();
  for(let q of this.dots){
   const ix=Math.round((q.x-this.x0)*2),iy=Math.round((q.y-this.y0)*2);
   const k=(ix+iy*s.W)*8;
   if(ix<0||iy<0||ix>=s.W||iy>=s.H||q.age>=q.end||Math.abs(.01*f[k+2]-q.z)>.85){this.particle(q);continue}
   let x=q.x,y=q.y,z=.01*f[k+2];
   const x1=x+f[k+5]/256*dt,y1=y+f[k+6]/256*dt;
   let i=Math.round((x1-this.x0)*2),j=Math.round((y1-this.y0)*2),l=8*(i+j*s.W);
   if(i<0||j<0||i>=s.W||j>=s.H||Math.abs(z-f[l+2]*.01)>.85){this.particle(q);continue}
   const v=p.screen([x,y,z+1.75]),u=p.screen([x1,y1,z+1.75]);
   g.moveTo(v[0],v[1]);g.lineTo(u[0]+.18*(u[0]-v[0]),u[1]+.18*(u[1]-v[1]));
   q.age+=dt;q.x=x1;q.y=y1;q.z=z
  }
  g.lineWidth=1.24;g.lineCap='round';g.strokeStyle='rgba(234,250,255,.7)';g.stroke()
 }
}

