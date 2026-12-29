// UCL 011. WebGL 2, offline. All views draw the same local x,y,z in metres.
// The mesh is a local crop of the study export. Particles are 3-D solver
// trajectories. The last 1.75 seconds of each particle form its tail.
'use strict';
const $=id=>document.getElementById(id);
const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v));
const tau=2*Math.PI;
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const sub=(a,b)=>a.map((x,i)=>x-b[i]);
const poses=[
 {focus:[0,-25.1,7.7],yaw:.53,pitch:.605,size:111,width:165},
 {focus:[0,-56.6,4.9],yaw:-.377,pitch:.417,size:53,width:85},
 {focus:[0,-3.3,10.7],yaw:.395,pitch:.386,size:49,width:78},
 {focus:[0,8,21.0],yaw:-.63,pitch:.412,size:49,width:77}
];
async function inflate(meta){
 const a=atob(meta.data),b=new Uint8Array(a.length);
 for(let i=0;i<a.length;i++)b[i]=a.charCodeAt(i);
 const s=new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'));
 return await new Response(s).arrayBuffer();
}
async function paths(meta){
 const a=new Uint8Array(await inflate(meta)),N=meta.n,T=meta.frames;
 if(a.length!==8*N*T)throw Error('路径数据长度有误');
 let row=new Uint16Array(N*T*4),ages=new Uint16Array(N*T);
 for(let k=0;k<8;k+=2){
  let head=k*N*T;
  for(let j=0;j<N;j++){
   let sum=0;
   for(let f=0;f<T;f++){
    let addr=head+j*T+f;
    sum=(sum+a[addr]+(a[addr+N*T]<<8))&65535;
    row[4*(f*N+j)+k/2]=sum;
   }
  }
 }
 for(let f=0;f<T;f++)for(let j=0;j<N;j++){
  const p=f*N+j;
  if(!f&&row[4*p+3]<32768)throw Error('首帧标记无效');
  ages[p]=(row[4*p+3]&32768)?0:ages[p-N]+1;
 }
 if(window.crypto?.subtle){
  const hash=await crypto.subtle.digest('SHA-256',row);
  const h=Array.from(new Uint8Array(hash),q=>q.toString(16).padStart(2,'0')).join('');
  if(h!==meta.sha256)throw Error('速度与位置校验失败');
 }
 const at=(j,t)=>{
  t=clamp(t,0,T-1);
  const f=Math.floor(t),i=f*N+j,b=f===T-1||ages[i+N]===0?0:t-f;
  const x=k=>b?row[i*4+k]*(1-b)+row[(i+N)*4+k]*b:row[i*4+k];
  const v=(row[i*4+3]&32767)*(1-b)+(b?(row[(i+N)*4+3]&32767)*b:0);
  return [x(0)/512-64,x(1)/512-89.5,x(2)/1024,v/1000];
 };
 return {N,T,row,ages,at};
}
function view(yaw,pitch,focus,range,ratio,depth=330){
 const c=Math.cos(yaw),s=Math.sin(yaw),d=Math.cos(pitch),h=Math.sin(pitch);
 let axes=[[c,-s,0],[s*h,c*h,d],[s*d,c*d,-h]],scales=[2/(range*ratio),2/range,2/depth];
 const m=new Float32Array(16);
 axes.forEach((a,j)=>{
  for(let k=0;k<3;k++)m[4*k+j]=a[k]*scales[j];
  m[12+j]=-dot(focus,a)*scales[j];
 });
 m[15]=1;
 return {m,axes,range,ratio};
}
const rawHead='#version 300 es\nprecision highp float;precision highp int;\n';
const buildingV=rawHead+`
layout(location=0)in ivec4 vertex;
uniform mat4 P; out vec3 xyz; out vec3 colour;
void main(){
 xyz=vec3(vertex.xyz)/256.;
 uint c=uint(vertex.w)&65535u;
 colour=vec3((c>>11u)&31u,(c>>5u)&63u,c&31u)/vec3(31,63,31);
 gl_Position=P*vec4(xyz,1.);
}`;
const edges=`
in vec3 xyz;
bool outside(){return abs(xyz.x)>58.9||xyz.y>44.9||xyz.y< -95.9||xyz.z<-.32;}
`;
const shadeF=rawHead+edges+`
void main(){if(outside())discard;}`;
const buildingF=rawHead+edges+`
uniform mat4 lightMap;
uniform highp sampler2D sun;
uniform vec3 aim;uniform bool cells;
in vec3 colour; out vec4 paint;
void main(){
 vec3 a=cross(dFdx(xyz),dFdy(xyz));
 vec3 n=a*inversesqrt(max(1e-13,dot(a,a)));
 if(dot(n,aim)>0.)n=-n;
 if(outside())discard;
 vec3 s=(lightMap*vec4(xyz+n*.075,1.)).xyz*.5+.5;
 float shadow=0.;
 float px=1./float(textureSize(sun,0).x);
 for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
  float d=texture(sun,s.xy+vec2(x,y)*px*1.18).r;
  shadow+=smoothstep(-.00052,.00016,d-s.z+.00037);
 }
 shadow/=9.;
 float lit=clamp(dot(n,normalize(-vec3(lightMap[0][2],lightMap[1][2],lightMap[2][2]))),0.,1.);
 float k=dot(colour,vec3(.25,.63,.12));
 float palette=.23+pow(max(0.,k),.46)*.73;
 vec3 base=mix(vec3(.129,.207,.251),vec3(.51,.601,.606),palette);
 base*=.5+.11*n.z+.079*n.y+lit*(.17+.475*shadow);
 base+=vec3(.022,.032,.04)*max(0.,.6-.036*xyz.z);
 if(xyz.z<.125){
  vec2 grid=abs(fract(xyz.xy/5.-.5)-.5)/max(fwidth(xyz.xy/5.),vec2(.001));
  float l=1.-min(1.,min(grid.x,grid.y));
  base=mix(base,vec3(.14,.213,.265)*(.79+.38*shadow),.76)+.026*l;
 }
 if(cells){
  vec3 g=abs(fract(xyz-.5)-.5)/max(fwidth(xyz),vec3(.0002));
  g+=abs(n)*40.;
  float lines=1.-smoothstep(.18,1.1,min(g.x,min(g.y,g.z)));
  base=mix(base,vec3(.44,.66,.72),.25*lines);
 }
 paint=vec4(base,gl_FragCoord.z);
}`;
const planeV=rawHead+`
out vec2 coord;
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);coord=p;gl_Position=vec4(p*2.-1.,0.,1.);}`;
const plateF=rawHead+`
uniform sampler2D plate;
uniform highp sampler2D depth;
in vec2 coord;out vec4 done;
void main(){
 vec2 uv=coord;vec2 size=vec2(textureSize(depth,0));
 float d=texture(depth,uv).r;
 float center=length((uv-.5)*vec2(1.03,.9));
 vec3 bg=mix(vec3(.114,.181,.227),vec3(.035,.073,.103),smoothstep(.04,.74,center));
 vec3 colour=texture(plate,uv).rgb;
 if(d>=.9999)colour=bg;
 else{
  float ao=0.,outline=0.;
  vec2 r=vec2(.776,.631);
  for(int i=0;i<12;i++){
   float z=texture(depth,uv+r*(1.3+float(i)*.698)/size).r;
   float dh=(d-z)*330.;
   ao+=smoothstep(.077,.68,dh)*(1.-smoothstep(1.8,6.,dh));
   if(i<5)outline+=smoothstep(.71,2.1,abs(dh));
   r=mat2(-.737,-.676,.676,-.737)*r;
  }
  colour*=1.-.042*ao;
  colour+=.012*outline;
  colour=mix(colour,bg,.63*smoothstep(.40,.78,center));
 }
 done=vec4(colour,1.);
}`;
const tracerV=rawHead+`
uniform highp usampler2D positions; uniform highp usampler2D ages;
uniform mat4 P;uniform int groupFilter;uniform int picked;uniform int total;
uniform int dots;uniform vec2 canvas;uniform float time;uniform float scale;
out vec4 pigment;flat out int attention;
vec3 ramp(float v){
 return mix(mix(mix(mix(vec3(.314,.51,.807),vec3(.376,.875,.925),clamp(v*.5,0.,1.)),vec3(.706,.929,.694),clamp((v-2.)*.5,0.,1.)),vec3(1.,.82,.451),clamp((v-4.)*.5,0.,1.)),vec3(1.,.506,.329),clamp((v-6.)*.5,0.,1.));
}
vec4 sampleAt(int id,int f){
 uvec4 a=texelFetch(positions,ivec2(id,f),0);a.w=a.w&32767u;
 return vec4(a)/vec4(512,512,1024,1000)-vec4(64.,89.5,0.,0.);
}
vec4 readAt(int id,int f,float w){
 int g=min(textureSize(positions,0).y-1,f+1);
 if(texelFetch(ages,ivec2(id,g),0).r==0u)w=0.;
 return mix(sampleAt(id,f),sampleAt(id,g),w);
}
void main(){
 int id=gl_InstanceID,f=int(time);
 int i=dots==1?0:gl_VertexID/6;
 int layer=id*4/textureSize(positions,0).x;
 attention=int(id==picked);
 int age=int(texelFetch(ages,ivec2(id,f),0).r);
 gl_PointSize=1.;gl_Position=vec4(3.,3.,3.,1.);pigment=vec4(0.);
 if((groupFilter>=0&&layer!=groupFilter)||(dots==0&&i>=age))return;
 float w=fract(time);
 vec4 b=readAt(id,f-i,w);
 vec4 cur=P*vec4(b.xyz,1.);
 float bright=attention==1?1.:groupFilter>=0?.95:.78;
 vec3 c=attention==1?vec3(1.,.95,.67):ramp(b.w);
 if(dots==1){
  gl_Position=cur;gl_PointSize=scale*(attention==1?14.:(groupFilter>=0?4.4:3.35));
  pigment=vec4(c,bright);
  return;
 }
 vec4 a=readAt(id,f-i-1,w);
 vec4 old=P*vec4(a.xyz,1.);
 vec2 line=(cur.xy-old.xy)*canvas;
 vec2 ortho=vec2(-line.y,line.x)/max(.003,length(line));
 int corner=gl_VertexID%6;
 float end=float(corner==1||corner==2||corner==4);
 // Two triangles use [A-,B-,B+] and [A-,B+,A+].
 float side=(corner==0||corner==1||corner==3)?-1.:1.;
 float tail=max(0.,1.-(float(i)+1.-end)/float(total));
 float diameter=(attention==1?2.9:groupFilter<0?1.31:1.75)*scale;
 vec4 cp=mix(old,cur,end);
 cp.xy+=side*ortho*diameter/canvas;
 gl_Position=cp;
 pigment=vec4(c,bright*tail*(.38+.62*tail));
}`;
const tracerF=rawHead+`
in vec4 pigment;flat in int attention;
uniform highp sampler2D depth;uniform int dots;out vec4 done;uniform vec2 canvas;
void main(){
 float d=texture(depth,gl_FragCoord.xy/canvas).r;
 if(d+0.00023<gl_FragCoord.z)discard;
 float a=pigment.a;
 if(dots==1){
  float r=length(gl_PointCoord*2.-1.);
  if(attention==1)a=1.-smoothstep(.17,.41,r)+smoothstep(.57,.74,r)*(1.-smoothstep(.79,1.,r));
  else a*=1.-smoothstep(.31,.99,r);
 }
 done=vec4(pigment.rgb,a);
}`;

function makeScene(canvas){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true,depth:false});
 if(!gl)throw Error('本浏览器需要开启 WebGL 2，也可以用配套 Blender 工程查看。');
 function shader(type,src){
  const s=gl.createShader(type); gl.shaderSource(s,src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
  return s;
 }
 function pipeline(v,f){
  let p=gl.createProgram();
  gl.attachShader(p,shader(gl.VERTEX_SHADER,v));gl.attachShader(p,shader(gl.FRAGMENT_SHADER,f));gl.linkProgram(p);
  if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
  let u={};
  for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){
   const {name}=gl.getActiveUniform(p,i);
   u[name]=gl.getUniformLocation(p,name);
  }
  return {p,u};
 }
 const cast=pipeline(buildingV,shadeF),solid=pipeline(buildingV,buildingF),photo=pipeline(planeV,plateF),line=pipeline(tracerV,tracerF);
 const depth=gl.DEPTH_COMPONENT24,wet=gl.RGBA16UI;
 function texture(format,w,h,samples=null){
  const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);
  gl.texStorage2D(gl.TEXTURE_2D,1,format,w,h);
  if(samples)gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,w,h,format===wet?gl.RGBA_INTEGER:gl.RED_INTEGER,gl.UNSIGNED_SHORT,samples);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  return t;
 }
 const resolution=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),3072);
 const light=view(.895,.728,[0,-25,5],214,1,290);
 function frame(w,h,shade){
  let f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);
  const d=texture(depth,w,h),c=shade?null:texture(gl.RGBA8,w,h);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,d,0);
  if(c)gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,c,0);
  else{gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);}
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('显存不足，缩小窗口重试。');
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  return {w,h,f,c,d};
 }
 const shadow=frame(resolution,resolution,true);
 function mount(xyz,indices){
  const vao=gl.createVertexArray();gl.bindVertexArray(vao);
  function send(type,data){let b=gl.createBuffer();gl.bindBuffer(type,b);gl.bufferData(type,data,gl.STATIC_DRAW);}
  send(gl.ARRAY_BUFFER,xyz);send(gl.ELEMENT_ARRAY_BUFFER,indices);
  gl.enableVertexAttribArray(0);gl.vertexAttribIPointer(0,4,gl.SHORT,8,0);
  gl.bindVertexArray(null);
  return {vao,n:indices.length};
 }
 const slab=mount(new Int16Array([-59,-96,-.14,0, 59,-96,-.14,0, 59,45,-.14,0, -59,45,-.14,0].map(x=>Math.round(x*256))),new Uint16Array([0,1,2,0,2,3]));
 async function model(meta){
  const z=await inflate(meta);
  let a=[slab],offset=0;
  for(let [tag,n,k] of meta.groups){
   const v=new Int16Array(z,offset,n*4);offset+=n*8;
   const faces=new Uint16Array(z,offset,k*3);offset+=k*6;
   a.push(mount(v,faces));
  }
  if(offset!==z.byteLength)throw Error('建筑坐标长度不符');
  return a;
 }
 function place(unit,t,position){
  gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(position,unit);
 }
 let geometry=[],flow,steps,age,cells=false,plate,castDirty=true,dirty=true,pixelScale,P;
 async function load(){
  [geometry[0],geometry[1],flow]=await Promise.all([model(window.AirBuildings),model(window.AirCells),paths(window.AirTraces)]);
  steps=texture(wet,flow.N,flow.T,flow.row);
  age=texture(gl.R16UI,flow.N,flow.T,flow.ages);
  for(const a of [AirBuildings,AirCells,AirTraces])delete a.data;
  return flow;
 }
 function paint(prog,F,projection){
  gl.bindFramebuffer(gl.FRAMEBUFFER,F.f);
  gl.viewport(0,0,F.w,F.h);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LESS);
  gl.depthMask(true);gl.clearDepth(1);gl.clearColor(.039,.08,.11,1);
  gl.clear(gl.DEPTH_BUFFER_BIT|(F.c?gl.COLOR_BUFFER_BIT:0));
  gl.useProgram(prog.p);
  gl.uniformMatrix4fv(prog.u.P,false,projection.m);
  if(prog===solid){
   gl.uniform3fv(prog.u.aim,projection.axes[2]);gl.uniform1i(prog.u.cells,+cells);
   gl.uniformMatrix4fv(prog.u.lightMap,false,light.m);place(1,shadow.d,prog.u.sun);
  }
  for(const {vao,n} of geometry[+cells]){
   gl.bindVertexArray(vao);gl.drawElements(gl.TRIANGLES,n,gl.UNSIGNED_SHORT,0);
  }
  gl.bindVertexArray(null);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 }
 function frameSize(){
  let box=canvas.getBoundingClientRect();
  pixelScale=Math.max(.5,Math.min(window.devicePixelRatio||1,2,2550/box.width,1850/box.height));
  const w=Math.max(1,Math.round(box.width*pixelScale)),h=Math.max(1,Math.round(box.height*pixelScale));
  if(!plate||w!==plate.w||h!==plate.h){
   if(plate){gl.deleteTexture(plate.d);gl.deleteTexture(plate.c);gl.deleteFramebuffer(plate.f);}
   canvas.width=w;canvas.height=h;plate=frame(w,h,false);dirty=true;
  }
 }
 function draw(s){
  frameSize();
  if(cells!==s.grid){cells=s.grid;castDirty=dirty=true;}
  const {w,h}=plate;
  if(castDirty){paint(cast,shadow,light);castDirty=false;}
  if(dirty||s.changed){
   let c=s.cam;
   P=view(c.yaw,c.pitch,c.focus,Math.max(c.size,c.width*h/w)/c.zoom,w/h);
   paint(solid,plate,P);dirty=false;s.changed=false;
  }
  gl.viewport(0,0,w,h);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);
  gl.useProgram(photo.p);place(0,plate.c,photo.u.plate);place(1,plate.d,photo.u.depth);
  gl.drawArrays(gl.TRIANGLES,0,3);
  gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
  const L=s.tail?42:5;
  gl.useProgram(line.p);const u=line.u;
  gl.uniformMatrix4fv(u.P,false,P.m);gl.uniform2f(u.canvas,w,h);gl.uniform1f(u.scale,pixelScale);
  gl.uniform1f(u.time,clamp(s.t*24,0,flow.T-1));gl.uniform1i(u.total,L);
  gl.uniform1i(u.picked,s.trace);gl.uniform1i(u.groupFilter,s.level);
  place(1,plate.d,u.depth);place(2,steps,u.positions);place(3,age,u.ages);
  gl.uniform1i(u.dots,0);gl.drawArraysInstanced(gl.TRIANGLES,0,6*L,flow.N);
  gl.uniform1i(u.dots,1);gl.drawArraysInstanced(gl.POINTS,0,1,flow.N);
  gl.disable(gl.BLEND);
 }
 function project(v){
  const p=P.m;
  let xyz=[0,1,2].map(i=>(p[i]*v[0]+p[i+4]*v[1]+p[i+8]*v[2]+p[12+i])*.5+.5);
  return [xyz[0]*plate.w/pixelScale,(1-xyz[1])*plate.h/pixelScale,xyz[2]];
 }
 function visible(v){
  let x=Math.round(v[0]*pixelScale),y=plate.h-1-Math.round(v[1]*pixelScale);
  if(x<0||x>=plate.w||y<0||y>=plate.h)return false;
  let a=new Uint8Array(4);
  gl.bindFramebuffer(gl.FRAMEBUFFER,plate.f);
  gl.readPixels(x,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,a);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  return v[2]<=a[3]/255+.0022;
 }
 return {load,draw,project,visible,check:()=>gl.getError(),matrix:()=>P};
}
