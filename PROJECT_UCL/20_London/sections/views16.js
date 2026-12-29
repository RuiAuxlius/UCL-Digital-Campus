'use strict';
/* A small offline renderer. No requests outside the section book.
   All geometry is Z-up, in the same metres as UCL_011. */
const q=id=>document.getElementById(id),pi=Math.PI,rad=pi/180;
const clamp=(a,l,h)=>Math.min(h,Math.max(l,a));
const mul=(a,s)=>a.map(x=>x*s);
const add=(a,b)=>a.map((x,i)=>x+b[i]);
const dot=(a,b)=>a.reduce((sum,x,i)=>sum+x*b[i],0);
const unit=v=>mul(v,1/(Math.hypot(...v)||1));
const rel=(a,b)=>add(a,mul(b,-1));
function crossing(a,b){return a.every((v,i)=>i<3?v<=b[i+3]:v>=b[i-3]);}
function frame(yaw,pitch){
 const c=Math.cos(yaw),s=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
 return {r:[c,s,0],u:[-s*sp,c*sp,cp],d:[-s*cp,c*cp,-sp]};
}
const pre='#version 300 es\nprecision highp float;precision highp int;\n';
const matVertex=pre+`
layout(location=0)in ivec4 a;
layout(location=1)in vec4 mx;
layout(location=2)in vec4 my;
layout(location=3)in vec4 mz;
uniform vec3 origin,right,up,forward;
uniform vec4 cam;
out vec3 loc,pigment;
void main(){
 vec4 v=vec4(vec3(a.xyz),1.);
 loc=vec3(dot(mx,v),dot(my,v),dot(mz,v));
 vec3 p=loc-origin;
 float t=dot(forward,p);
 vec2 pos=vec2(dot(right,p),dot(up,p))*cam.xy;
 if(cam.w>0.)gl_Position=vec4(pos,cam.z*t+cam.w*(-1.),t);
 else gl_Position=vec4(pos,t*cam.z,1.);
 uint c=uint(a.w)&65535u;
 pigment=vec3((c>>11)&31u,(c>>5)&63u,c&31u)/vec3(31.,63.,31.);
}
`;
const matFrag=pre+`
in vec3 loc,pigment;
uniform vec3 lo,hi,right,up,forward;
uniform float glaze;
uniform int trim,china;
layout(location=0) out vec4 texel;
layout(location=1) out vec4 norm;
void main(){
 vec3 n=normalize(cross(dFdx(loc),dFdy(loc)));
 vec3 e=max(vec3(.0005),fwidth(loc));
 if(any(lessThan(loc,lo))||any(greaterThan(loc,hi)))discard;
 float light=dot(n,normalize(vec3(-.51,-.36,.78)));
 float fill=dot(n,normalize(vec3(.8,.18,.65)));
 float factor=.73+.145*n.z+.19*max(0.,light)+.065*max(fill,0.);
 vec3 c=mix(pigment,vec3(.55,.48,.42),.08);
 c=mix(c,vec3(.83,.82,.78),.10);
 if(china==1)c=vec3(.91,.89,.84);
 c*=factor;
 c+=vec3(-.015,.01,.021)*max(0.,1.-light);
 c=mix(c,vec3(.45,.67,.68)*factor,glaze*.72);
 float edge=(1.-abs(n.z))*(1.-smoothstep(0.,1.45,(hi.z-loc.z)/e.z));
 if(trim==1)edge=max(edge,(1.-abs(n.y))*(1.-smoothstep(0.,1.45,(loc.y-lo.y)/e.y)));
 if(trim==2)edge=max(edge,(1.-abs(n.x))*(1.-smoothstep(0.,1.45,(hi.x-loc.x)/e.x)));
 c=mix(c,vec3(.33,.145,.098),edge*.96);
 texel=vec4(c,1.);
 norm=vec4(.5+.5*vec3(dot(n,right),dot(n,up),-dot(n,forward)),1.);
}
`;
const fullVert=pre+`
out vec2 uv;
void main(){
 uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);
 gl_Position=vec4(uv*2.-1.,0.,1.);
}`;
const fullFrag=pre+`
precision highp sampler2D;
in vec2 uv;
out vec4 done;
uniform sampler2D albedo,zbuf,normals;
uniform vec4 cam;
uniform vec2 inv;
uniform int quick;
float depth(float z){
 return cam.w>0.?cam.w/(cam.z+1.-2.*z):(z*2.-1.)/cam.z;
}
vec3 back(vec2 uv,float d){
 return vec3((uv*2.-1.)/cam.xy*(cam.w>0.?d:1.),-d);
}
float hash(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
 vec2 p=uv;
 float z=texture(zbuf,p).r;
 float jitter=hash(gl_FragCoord.xy);
 float grain=.009*(jitter-.5);
 vec3 paper=vec3(.960,.954,.932)-.047*dot(p-.5,p-.5)+grain;
 if(z>=1.){
  float sh=0.;
  for(int i=0;i<8;++i){
   vec2 dr=vec2(cos(2.4*float(i)),sin(2.4*float(i)));
   sh+=step(texture(zbuf,p+(vec2(-3.,6.)+dr*(3.+.95*float(i)))*inv).r,.999999);
  }
  done=vec4(paper-vec3(.011,.011,.010)*sh,1.);
  return;
 }
 vec3 color=texture(albedo,p).rgb;
 vec3 normal=normalize(texture(normals,p).xyz*2.-1.);
 float d=depth(z);
 float pixel=2.*inv.x/cam.x*(cam.w>0.?d:1.);
 vec3 center=back(p,d);
 float occlusion=0.,line=0.;
 float taps=quick==1?8.:24.;
 float radius=clamp(.64/pixel,6.,36.);
 for(int i=0;i<24;i++){
  if(float(i)>=taps)break;
  float k=(float(i)+.45)/taps;
  float theta=float(i)*2.399963+(.35+.62*k)*jitter;
  float r=(1.+radius*k*k);
  vec2 coord=clamp(p+vec2(cos(theta),sin(theta))*r*inv,inv*.5,1.-inv*.5);
  float z1=texture(zbuf,coord).r;
  vec3 v=back(coord,depth(z1))-center;
  float h=length(v)+.00001;
  float n=dot(v,normal);
  float w=max(0.,n/h-.17-.23*pixel/h);
  occlusion+=w*(1.-smoothstep(.08,max(.36,pixel*radius*3.),h));
  if(i<4)line+=smoothstep(pixel*2.,pixel*5.,-n);
 }
 float ao=clamp(occlusion*1.9/taps,0.,.35);
 color=color*(1.-ao-.028*line)+.016+grain;
 if(cam.w>0.)color=mix(color,paper,smoothstep(15.,85.,d)*.35);
 done=vec4(color,1.);
}`;
async function bytes(packet) {
 const str=atob(packet.z),arr=new Uint8Array(str.length);
 for(let i=0;i<arr.length;i++)arr[i]=str.charCodeAt(i);
 delete packet.z;
 if(typeof DecompressionStream==='undefined')throw Error('请用新版 Chrome 或 Safari 打开离线文件。');
 const stream=new Blob([arr]).stream().pipeThrough(new DecompressionStream('deflate'));
 const raw=await new Response(stream).arrayBuffer();
 if(raw.byteLength!==packet.size)throw Error('压缩分区数据不全。');
 if(globalThis.crypto&&crypto.subtle){
  const d=new Uint8Array(await crypto.subtle.digest('SHA-256',raw));
  const s=Array.from(d,n=>n.toString(16).padStart(2,'0')).join('');
  if(s!==packet.sha256)throw Error('数据校验失败，请重新生成分区。');
 }
 return new Uint8Array(raw);
}
function packet(key){
 return new Promise((ok,no)=>{
  const s=document.createElement('script');
  s.src='parts/'+key+'.js';s.async=false;
  s.onload=()=>{
   const a=window.CampusBlock;window.CampusBlock=null;s.remove();
   if(!a||a.part!==key||a.sha256!==SectionBook.parts[key])no(Error('文件版本不符 '+key));
   else ok(a);
  };
  s.onerror=()=>{s.remove();no(Error('未找到分区 parts/'+key+'.js'));};
  document.head.appendChild(s);
 });
}
/* Keep the six architectural cuts exact as the theatre, atrium or Wilkins
   model turns. Assemble only the visible instance rows. Retain vertex and
   index streams, source order, material seams and the original clipping
   shader. bounds are calculated from the packed vertex range, enclosing the
   actual corner coordinates even after quantisation. */
function surveyRows(packets){
 const count=packets.reduce((n,p)=>n+p[3],0);
 return {data:new Float32Array(count*12),front:new Float32Array(count*12),boxes:new Float64Array(count*6),offset:0}
}
function addRows(set,raw,off,count){
 const first=set.offset,matrix=new Float32Array(raw.buffer,raw.byteOffset+off,12*count);
 set.data.set(matrix,first*12);
 for(let k=0;k<count;k++)for(let j=0;j<3;j++){
  const n=k*12+j*4,mid=matrix[n+3],rad=32764*(Math.abs(matrix[n])+Math.abs(matrix[n+1])+Math.abs(matrix[n+2]))+.002;
  const p=(first+k)*6+j;
  set.boxes[p]=mid-rad;set.boxes[p+3]=mid+rad;
 }
 set.offset+=count;
 return first
}
function cameraPlanes(v){
 const rays=[];
 function constraint(a,b){
  // Inside if dot(a,P)+b>=0. Use the support corner of each world box.
  const [x,y,z]=a;
  rays.push([x,y,z,b-dot(a,v.origin)+.0005*(1+Math.hypot(x,y,z)),x<0?0:3,y<0?1:4,z<0?2:5])
 }
 const [sx,sy,depth,near]=v.cam,perspective=near>0;
 for(const sign of [-1,1]){
  const direction=perspective?v.d:[0,0,0];
  constraint(add(direction,mul(v.r,sign*sx)),perspective?0:1);
  constraint(add(direction,mul(v.u,sign*sy)),perspective?0:1);
 }
 if(perspective){
  constraint(v.d,-near/(depth+1));constraint(mul(v.d,-1),near/(depth-1))
 }else{
  constraint(v.d,1/depth);constraint(mul(v.d,-1),1/depth)
 }
 return rays
}
function gatherInstances(v,b,uncut){
 const a=b.rows,box=a.boxes,src=a.data,dst=a.front,N=v.box,rays=cameraPlanes(v);
 if(uncut)dst.set(src);
 for(const m of b.items){
  m.count=0;
  if((m.glass&&!v.glass)||!crossing(m.bounds,N))continue;
  if(uncut){m.count=m.k;continue}
  let ptr=m.first*12;
  instance:for(let j=m.first,stop=m.first+m.k;j<stop;++j){
   const h=j*6;
   if(box[h]>N[3]||box[h+1]>N[4]||box[h+2]>N[5]||box[h+3]<N[0]||box[h+4]<N[1]||box[h+5]<N[2])continue;
   for(let p=0;p<rays.length;++p){
    const v=rays[p];
    if(box[h+v[4]]*v[0]+box[h+v[5]]*v[1]+box[h+v[6]]*v[2]+v[3]<0)continue instance;
   }
   for(let p=12*j,k=p+12;p<k;++p)dst[ptr++]=src[p];
   ++m.count;
  }
 }
}

class Renderer {
 constructor(elem){
  this.canvas=elem;
  const g=this.g=elem.getContext('webgl2',{alpha:false,depth:false,antialias:false,preserveDrawingBuffer:true});
  if(!g)throw Error('请用支持 WebGL 2 的浏览器打开。');
  this.banks=new Map();this.latest=0;
  function link(v,f){
   const p=g.createProgram();
   for(const [kind,txt] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){
    const a=g.createShader(kind);g.shaderSource(a,txt);g.compileShader(a);
    if(!g.getShaderParameter(a,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(a));
    g.attachShader(p,a);g.deleteShader(a);
   }
   g.linkProgram(p);
   if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
   const loc={};
   for(let i=0;i<g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i++){
    const name=g.getActiveUniform(p,i).name;loc[name]=g.getUniformLocation(p,name);
   }
   return {p,u:loc};
  }
  this.build=link(matVertex,matFrag);
  this.paint=link(fullVert,fullFrag);
  this.full=g.createVertexArray();
  this.fbo=g.createFramebuffer();this.textures=[];
 }
 async load(list){
  const g=this.g;
  const t=++this.latest;
  for(const [name,bank] of this.banks)if(!list.includes(name)){
   for(const m of bank.items)g.deleteVertexArray(m.vao);
   for(const b of bank.buffers)g.deleteBuffer(b);
   this.banks.delete(name);
  }
  for(const name of list){
   if(this.banks.has(name))continue;
   const block=await packet(name),raw=await bytes(block);
   if(this.latest!==t)return false;
   const vbo=g.createBuffer(),ibo=g.createBuffer(),dynamic=g.createBuffer();
   const rows=surveyRows(block.packets);
   let blen=0,vlen=0;
   for(const [,n,nx,k] of block.packets){vlen+=8*n+48*k;blen=(blen+nx*(n<65536?2:4)+3)&~3;}
   if(blen+vlen!==raw.length)throw Error('字节长度不符 '+name);
   g.bindVertexArray(null);g.bindBuffer(g.ARRAY_BUFFER,vbo);g.bufferData(g.ARRAY_BUFFER,vlen-rows.data.byteLength,g.STATIC_DRAW);
   g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,ibo);g.bufferData(g.ELEMENT_ARRAY_BUFFER,blen,g.STATIC_DRAW);
   let items=[],off=0,iv=0,ii=0;
   for(const [label,n,nx,k,glass,bounds] of block.packets){
    const vao=g.createVertexArray();g.bindVertexArray(vao);
    g.bindBuffer(g.ARRAY_BUFFER,vbo);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,ibo);
    g.bufferSubData(g.ARRAY_BUFFER,iv,raw,off,8*n);
    g.enableVertexAttribArray(0);g.vertexAttribIPointer(0,4,g.SHORT,8,iv);
    iv+=8*n;off+=8*n;
    const len=nx*(n<65536?2:4);
    g.bufferSubData(g.ELEMENT_ARRAY_BUFFER,ii,raw,off,len);off=(off+len+3)&~3;
    const first=addRows(rows,raw,off,k);
    g.bindBuffer(g.ARRAY_BUFFER,dynamic);
    for(let j=0;j<3;++j){
     g.enableVertexAttribArray(j+1);
     g.vertexAttribPointer(j+1,4,g.FLOAT,false,48,48*first+16*j);
     g.vertexAttribDivisor(j+1,1);
    }
    off+=48*k;
    items.push({label,nx,k,first,vao,glass,bounds,ii,type:n<65536?g.UNSIGNED_SHORT:g.UNSIGNED_INT});ii=(ii+len+3)&~3;
   }
   g.bindVertexArray(null);
   if(g.getError()!==g.NO_ERROR)throw Error('显存不足，请只打开一个剖面。');
   this.banks.set(name,{items,rows,dynamic,buffers:[vbo,ibo,dynamic]});
  }
  return this.latest===t;
 }
 resize(w,h){
  const g=this.g;
  if(w===this.width&&h===this.height)return;
  this.width=this.canvas.width=w;this.height=this.canvas.height=h;
  for(let t of this.textures)g.deleteTexture(t);
  this.textures=[];
  g.bindFramebuffer(g.FRAMEBUFFER,this.fbo);
  for(let i=0;i<3;++i){
   const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);
   g.texStorage2D(g.TEXTURE_2D,1,i===1?g.DEPTH_COMPONENT24:g.RGBA8,w,h);
   for(const a of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,a,g.NEAREST);
   for(const a of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,a,g.CLAMP_TO_EDGE);
   g.framebufferTexture2D(g.FRAMEBUFFER,[g.COLOR_ATTACHMENT0,g.DEPTH_ATTACHMENT,g.COLOR_ATTACHMENT1][i],g.TEXTURE_2D,t,0);
   this.textures.push(t);
  }
  g.drawBuffers([g.COLOR_ATTACHMENT0,g.COLOR_ATTACHMENT1]);
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('未能创建剖面深度图。');
  g.bindFramebuffer(g.FRAMEBUFFER,null);
 }
 draw(v,w,h,fast){
  this.resize(w,h);
  const g=this.g;
  g.bindFramebuffer(g.FRAMEBUFFER,this.fbo);g.viewport(0,0,w,h);g.enable(g.DEPTH_TEST);g.depthMask(true);
  g.clearDepth(1);g.clearColor(.98,.974,.97,1);
  g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
  g.useProgram(this.build.p);
  const u=this.build.u;
  g.uniform3fv(u.origin,v.origin);g.uniform3fv(u.right,v.r);g.uniform3fv(u.up,v.u);
  g.uniform3fv(u.forward,v.d);g.uniform4fv(u.cam,v.cam);
  g.uniform1i(u.china,v.white?1:0);
  g.uniform3fv(u.lo,v.box.slice(0,3));g.uniform3fv(u.hi,v.box.slice(3));g.uniform1i(u.trim,v.trim);
  let drawn=0,calls=0;
  for(const b of this.banks.values()){
   gatherInstances(v,b,!!this.uncut);
   g.bindBuffer(g.ARRAY_BUFFER,b.dynamic);g.bufferData(g.ARRAY_BUFFER,b.rows.front,g.DYNAMIC_DRAW)
  }
  for(const b of this.banks.values())for(const m of b.items){
   if(!m.count)continue;
   g.bindVertexArray(m.vao);g.uniform1f(u.glaze,m.glass);
   g.drawElementsInstanced(g.TRIANGLES,m.nx,m.type,m.ii,m.count);
   calls++;drawn+=m.count*m.nx/3;
  }
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.disable(g.DEPTH_TEST);
  g.bindVertexArray(this.full);g.useProgram(this.paint.p);
  const e=this.paint.u;
  ['albedo','zbuf','normals'].forEach((key,i)=>{
   g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,this.textures[i]);g.uniform1i(e[key],i);
  });
  g.uniform4fv(e.cam,v.cam);g.uniform2f(e.inv,1/w,1/h);g.uniform1i(e.quick,fast?1:0);
  g.drawArrays(g.TRIANGLES,0,3);g.bindVertexArray(null);
  this.total=drawn;this.calls=calls;
 }
}

