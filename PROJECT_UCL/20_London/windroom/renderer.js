// Local orthographic cameras and their exact inverses. The field atlas is
// addressed in metres, independent of orbit, zoom or pixel ratio.
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
function rig(yaw,pitch,centre,span,ratio,depth=320){
 const c=Math.cos(yaw),s=Math.sin(yaw),h=Math.sin(pitch),d=Math.cos(pitch)
 const basis=[[c,-s,0],[s*h,c*h,d],[s*d,c*d,-h]],S=[2/(ratio*span),2/span,2/depth]
 const P=new Float32Array(16),B=new Float32Array(16)
 for(let j=0;j<3;j++){
  for(let i=0;i<3;i++){
   P[i*4+j]=basis[j][i]*S[j];B[j*4+i]=basis[j][i]/S[j]
  }
  P[12+j]=-dot(centre,basis[j])*S[j];B[12+j]=centre[j]
 }
 B[15]=P[15]=1
 return {P,B,basis,eye:basis[2].map(q=>-q)}
}
function stationScreen(P,xyz){
 let a=[]
 for(let i=0;i<3;i++)a.push(P[i]*xyz[0]+P[i+4]*xyz[1]+P[i+8]*xyz[2]+P[12+i])
 return [a[0]*.5+.5,.5-a[1]*.5,a[2]*.5+.5]
}
class Pavilion{
 constructor(canvas,meta,mesh,geo,site){
  const gl=canvas.getContext('webgl2',{alpha:false,depth:false,antialias:false,preserveDrawingBuffer:true,powerPreference:'low-power'})
  if(!gl)throw Error('请用支持 WebGL 2 的浏览器打开')
  this.g=gl;this.canvas=canvas;this.sunDirty=true
  function shader(kind,text){
   const obj=gl.createShader(kind)
   gl.shaderSource(obj,text);gl.compileShader(obj)
   if(!gl.getShaderParameter(obj,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(obj))
   return obj
  }
  function link(V,F){
   const p=gl.createProgram()
   gl.attachShader(p,shader(gl.VERTEX_SHADER,V));gl.attachShader(p,shader(gl.FRAGMENT_SHADER,F));gl.linkProgram(p)
   if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p))
   let u={}
   for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){
    const n=gl.getActiveUniform(p,i).name;u[n]=gl.getUniformLocation(p,n)
   }
   return {p,...u}
  }
  this.cast=link(modelVertex,depthFragment);this.surface=link(modelVertex,modelFragment)
  this.shade=link(screenVertex,composite);this.ribbons=link(lineVertex,lineFragment)
  function send(type,a){const p=gl.createBuffer();gl.bindBuffer(type,p);gl.bufferData(type,a,gl.STATIC_DRAW)}
  function model(a,b,finish=0){
   const vao=gl.createVertexArray();gl.bindVertexArray(vao)
   send(gl.ARRAY_BUFFER,a);send(gl.ELEMENT_ARRAY_BUFFER,b)
   gl.enableVertexAttribArray(0);gl.vertexAttribIPointer(0,4,gl.SHORT,8,0)
   gl.bindVertexArray(null)
   return {vao,n:b.length,finish}
  }
  this.models=[model(Int16Array.from([-59,-96,-.144,.18,59,-96,-.144,.18,59,45,-.144,.18,-59,45,-.144,.18],(x,i)=>i%4===3?8452:Math.round(x*256)),Uint16Array.of(0,1,2,0,2,3))]
  let p=0
  for(let [name,n,k]of geo.groups){
   const a=new Int16Array(mesh,p,n*4);p+=n*8
   const b=new Uint16Array(mesh,p,k*3);p+=k*6
   this.models.push(model(a,b,name.endsWith('Leaves')?1:name.endsWith('Hanging')?2:name.endsWith('Trunk')?3:0))
  }
  if(p!==mesh.byteLength)throw Error('几何数据长度不符')
  this.stroke=gl.createVertexArray();gl.bindVertexArray(this.stroke)
  this.b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.b)
  this.n=0
  for(let j=0;j<3;j++){
   gl.enableVertexAttribArray(j)
   gl.vertexAttribPointer(j,j===2?2:4,gl.FLOAT,false,40,16*j)
   gl.vertexAttribDivisor(j,1)
  }
  gl.bindVertexArray(null)
  const mask=meta.archive.shape.lut,nodes=meta.archive.shape.points
  this.walls=this.tex(gl.R16UI,80,96,24)
  gl.texSubImage3D(gl.TEXTURE_3D,0,0,0,0,80,96,24,gl.RED_INTEGER,gl.UNSIGNED_SHORT,new Uint16Array(site,mask[0],mask[1]))
  let points=new Float32Array(site,nodes[0],nodes[1]),elevation=new Float32Array(256*68)
  for(let j=0;j<17280;j++)elevation[j]=points[j*9+2]
  this.survey=this.tex(gl.R32F,256,68)
  gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,256,68,gl.RED,gl.FLOAT,elevation)
  this.row=Math.ceil(meta.count/256)
  this.tiles=this.tex(gl.RGBA32F,256,this.row)
  this.sunRes=screen.width<900?1024:2048
  this.shadeMap=this.attach(this.sunRes,this.sunRes,0)
  gl.bindFramebuffer(gl.FRAMEBUFFER,null)
  this.poll('模型缓冲')
 }
 poll(label){
  const error=this.g.getError()
  if(error!==this.g.NO_ERROR)throw Error(label+' · WebGL '+error)
 }
 tex(format,w,h,layers=0){
  const gl=this.g,target=layers?gl.TEXTURE_3D:gl.TEXTURE_2D
  const t=gl.createTexture();gl.bindTexture(target,t)
  gl.texParameteri(target,gl.TEXTURE_MIN_FILTER,gl.NEAREST)
  gl.texParameteri(target,gl.TEXTURE_MAG_FILTER,gl.NEAREST)
  gl.texParameteri(target,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE)
  gl.texParameteri(target,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
  if(layers){
   gl.texParameteri(target,gl.TEXTURE_WRAP_R,gl.CLAMP_TO_EDGE)
   gl.texStorage3D(target,1,format,w,h,layers)
  }else gl.texStorage2D(target,1,format,w,h)
  return t
 }
 attach(w,h,count){
  const gl=this.g,f=gl.createFramebuffer(),d=this.tex(gl.DEPTH_COMPONENT24,w,h)
  gl.bindFramebuffer(gl.FRAMEBUFFER,f)
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,d,0)
  const colors=[],bind=[]
  for(let i=0;i<count;i++){
   const t=this.tex(gl.RGBA8,w,h);colors.push(t);bind.push(gl.COLOR_ATTACHMENT0+i)
   gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0+i,gl.TEXTURE_2D,t,0)
  }
  gl.drawBuffers(count?bind:[gl.NONE]);if(!count)gl.readBuffer(gl.NONE)
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('深度缓冲不可用')
  return {w,h,f,d,colors}
 }
 use(at,t,loc,is3=false){
  const gl=this.g
  gl.activeTexture(gl.TEXTURE0+at);gl.bindTexture(is3?gl.TEXTURE_3D:gl.TEXTURE_2D,t)
  gl.uniform1i(loc,at)
 }
 resize(){
  const c=this.canvas,g=this.g
  const r=c.getBoundingClientRect()
  let s=Math.min(window.devicePixelRatio||1,1.8,Math.sqrt(2500000/Math.max(1,r.width*r.height)))
  const w=Math.max(8,Math.round(r.width*s)),h=Math.max(8,Math.round(r.height*s))
  if(this.buffer&&w===c.width&&h===c.height)return
  if(this.buffer){
   let b=this.buffer
   for(let t of [b.d,...b.colors])g.deleteTexture(t)
   g.deleteFramebuffer(b.f)
  }
  c.width=w;c.height=h;this.s=s
  this.buffer=this.attach(w,h,2);this.changed=true;this.relight=true
 }
 setSky(sun){
  const a=this.source
  if(!a||Math.abs(a.x-sun.x)+Math.abs(a.z-sun.z)+Math.abs(a.y-sun.y)>.0105){
   const p=rig(Math.atan2(-sun.x,-sun.y),Math.asin(Math.max(.005,Math.min(.999,sun.z))),[0,-25,8],205,1)
   if(!a||sun.z>0){this.source=sun;this.lamp=p;this.sunDirty=true}
  }
 }
 update(data){
  const g=this.g
  if(data.flow){
   const f=data.flow
   g.bindBuffer(g.ARRAY_BUFFER,this.b);g.bufferData(g.ARRAY_BUFFER,f.data,g.DYNAMIC_DRAW)
   this.n=f.segments
  }
  g.activeTexture(g.TEXTURE0)
  g.bindTexture(g.TEXTURE_2D,this.tiles);g.texSubImage2D(g.TEXTURE_2D,0,0,0,256,this.row,g.RGBA,g.FLOAT,data.tex)
  this.setSky(data.sun);this.sun=data.sun;this.cloud=data.met.cloud;this.relight=true
 }
 scene(target,lightOnly){
  const g=this.g,q=lightOnly?this.cast:this.surface,u=lightOnly?this.lamp:this.cam
  g.bindFramebuffer(g.FRAMEBUFFER,target.f)
  g.viewport(0,0,target.w,target.h);g.enable(g.DEPTH_TEST);g.disable(g.BLEND)
  g.clearColor(0,0,0,0);g.clearDepth(1);g.clear(g.DEPTH_BUFFER_BIT|(lightOnly?0:g.COLOR_BUFFER_BIT))
  g.useProgram(q.p);g.uniformMatrix4fv(q.P,false,u.P)
  if(!lightOnly){g.uniform3fv(q.eye,u.eye);this.use(0,this.walls,q.facade,true);this.use(1,this.survey,q.survey)}
  for(let m of this.models){if(!lightOnly)g.uniform1i(q.finish,m.finish);g.bindVertexArray(m.vao);g.drawElements(g.TRIANGLES,m.n,g.UNSIGNED_SHORT,0)}
  g.bindVertexArray(null);g.bindFramebuffer(g.FRAMEBUFFER,null)
 }
 render(view,mode,lines,t){
  const g=this.g,b=this.buffer,s=this.sun
  if(!s||!b)return
  const {w,h,d,colors}=b
  if(this.changed){
   this.cam=rig(view.yaw,view.pitch,view.focus,view.size,w/h)
   this.scene(b,false);this.changed=false
  }
  if(this.sunDirty){this.scene(this.shadeMap,true);this.sunDirty=false}
  g.disable(g.DEPTH_TEST);g.disable(g.BLEND);g.viewport(0,0,w,h)
  const q=this.shade
  g.useProgram(q.p)
  this.use(0,colors[0],q.paint);this.use(1,colors[1],q.plate)
  this.use(2,d,q.depth);this.use(3,this.shadeMap.d,q.cascade);this.use(4,this.tiles,q.field)
  g.uniform3f(q.sunlight,s.x,s.y,s.z);g.uniform1f(q.beam,s.dni/950);g.uniform1f(q.cloud,this.cloud)
  g.uniformMatrix4fv(q.back,false,this.cam.B);g.uniformMatrix4fv(q.lamp,false,this.lamp.P)
  g.uniform1i(q.mode,mode)
  g.drawArrays(g.TRIANGLES,0,3)
  if(lines&&this.n){
   const l=this.ribbons
   g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA)
   g.useProgram(l.p);g.uniformMatrix4fv(l.P,false,this.cam.P)
   g.uniform1f(l.pixels,this.s*(mode===0?1.29:1.07));g.uniform2f(l.screen,w,h)
   g.uniform1f(l.time,t);g.uniform1i(l.mode,mode)
   this.use(2,d,l.depth)
   g.bindVertexArray(this.stroke);g.drawArraysInstanced(g.TRIANGLES,0,6,this.n)
   g.bindVertexArray(null);g.disable(g.BLEND)
  }
  this.relight=false
 }
 hit(u,v){
  const g=this.g,b=this.buffer,p=new Uint8Array(4)
  let x=Math.floor(u*b.w),y=b.h-1-Math.floor(v*b.h)
  if(x<0||x>=b.w||y<0||y>=b.h)return -1
  g.bindFramebuffer(g.FRAMEBUFFER,b.f);g.readBuffer(g.COLOR_ATTACHMENT1)
  g.readPixels(x,y,1,1,g.RGBA,g.UNSIGNED_BYTE,p)
  g.readBuffer(g.COLOR_ATTACHMENT0);g.bindFramebuffer(g.FRAMEBUFFER,null)
  const id=p[0]+256*p[1]-1
  return id>65000?-1:id
 }
}
