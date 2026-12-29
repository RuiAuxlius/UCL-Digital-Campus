/* West window, WebGL 2, physical world geometry, one directional depth atlas
   rebuilt on change of date, time or scope. Surface shading is illustrative.
   Number readouts are BVH tests and a wall solve, never taken from the framebuffer. */
'use strict';
window.FacadeGL=(canvas,scene)=>{
 const {add,scale,multiply,view,ortho,clipMatrix}=BT
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:false,depth:true})
 if(!gl)throw Error('需要 WebGL 2 才能旋转模型。可在下方查看静态图。')
 const compile=(kind,text)=>{
  const s=gl.createShader(kind)
  gl.shaderSource(s,'#version 300 es\nprecision highp float;\n'+text);gl.compileShader(s)
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
  return s
 }
 const program=(v,f)=>{
  const p=gl.createProgram()
  gl.attachShader(p,compile(gl.VERTEX_SHADER,v));gl.attachShader(p,compile(gl.FRAGMENT_SHADER,f));gl.linkProgram(p)
  if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p))
  return p
 }
 const simple=program(`layout(location=0) in vec3 pos;
 uniform mat4 VP;
 void main(){gl_Position=VP*vec4(pos,1.);}`,`void main(){}`)
 const wall=program(`
 layout(location=0)in vec3 pos;
 layout(location=1)in vec4 base;
 uniform mat4 VP;
 out vec3 P;
 flat out vec4 M;
 void main(){P=pos;M=base;gl_Position=VP*vec4(pos,1.);}`,`
 in vec3 P;
 flat in vec4 M;
 uniform highp sampler2DShadow sunMap;
 uniform mat4 sunView;
 uniform vec3 V,D,K;
 uniform float scaleShadow;
 uniform int clay;
 out vec4 colour;
 float hash(vec3 p){
  p=fract(p*.1031);p+=dot(p,p.zyx+31.32);
  return fract((p.x+p.y)*p.z);
 }
 float noise(vec3 p){
  vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);
 }
 float sun(vec3 N){
  vec3 r=(sunView*vec4(P+.016*N+.006*D,1.)).xyz*.5+.5;
  if(min(min(r.x,r.y),min(1.-r.x,1.-r.y))<0.)return 1.;
  vec2 v=vec2(scaleShadow,0.);
  return (.38*texture(sunMap,r)+.155*(texture(sunMap,r+v.xyy)+texture(sunMap,r-v.xyy)+texture(sunMap,r+v.yxy)+texture(sunMap,r-v.yxy)));
 }
 void main(){
  vec3 dX=dFdx(P),dY=dFdy(P);
  vec3 N=normalize(cross(dX,dY)),E=normalize(V-P);
  float slant=max(dot(N,D),0.),b=0.;
  if(slant>.0001&&K.x>0.)b=sun(N);
  vec3 albedo=pow(M.rgb,vec3(2.2));
  int k=int(round(M.a*255.));bool windowPane=k==4&&clay==0;
  vec3 R=reflect(-E,N);
  float depth=max(.0,-P.y);
  float sky=.55+.44*N.z;
  float ambient=clamp(.53+P.z*.022+depth*.097,.48,1.);
  float p=hash(floor(P*197.));
  float fleck=noise(P*vec3(3.74,2.,1.68));
  float streak=noise(P*vec3(13.83,8.7,1.2));
  float fine=noise(P*31.);
  float evening=1.-smoothstep(.032,.48,D.z);
  float variation=(fleck-.5)*.13+(streak-.5)*.095+(fine-.5)*.091+(p-.5)*.045;
  if(k==2||k==1||k==0)albedo*=max(.6,1.+variation-.17*exp(-.86*max(0.,P.z)));
  if(clay==1)albedo=vec3(.73,.67,.6);
  if(clay==2)albedo=vec3(.52,.5,.467);
  vec3 skylight=vec3(.78,.87,1.02)*(K.y*(.54+.67*sky)*ambient);
  vec3 sunlight=mix(vec3(1.12,.978,.844),vec3(1.27,.755,.45),evening);
  vec3 light=skylight+sunlight*(slant*K.x*b);
  vec3 outgoing=albedo*light;
  if(clay==0){
   float F=.05+.95*pow(1.-max(0.,dot(N,E)),5.);
   float sunEdge=pow(max(.0,dot(D,R)),k==3?24.:57.);
   if(k==3||k==5||k==4)outgoing+=sunlight*b*sunEdge*K.x*(.3+.68*F);
   if(windowPane){
    // Procedural overcast sky and a reflected dark skyline. No reference photographs.
    float edge=-.035+.122*sin(8.*R.x+P.x*.26)+.025*cos(119.*R.x+P.x);
    float open=smoothstep(edge-.027,edge+.027,R.z+P.z*.017);
    vec3 skyLit=mix(vec3(.07,.091,.122),vec3(.48,.59,.687),open);
    vec3 tinted=skyLit*(.093+.49*F)*K.y;
    outgoing=outgoing*.65+tinted;
    outgoing+=vec3(1.,.486,.171)*(.13+.066*fleck)*(1.-smoothstep(.03,.57,K.y))*step(.44,hash(floor(vec3(P.x*.4,3.,P.z/2.58))));
   }
   if(k==7)outgoing=vec3(1.94,1.23,.53);
  }
  if(clay==2){
   float rate=slant*b*K.z;
   vec3 heat=mix(vec3(.07,.185,.232),vec3(.84,.613,.228),smoothstep(.0,.6,rate));
   outgoing=mix(heat,vec3(.94,.26,.098),smoothstep(.55,1.,rate))*(.63+.21*N.z+.16*ambient);
  }
  outgoing=outgoing*1.26/(.92+outgoing*.77);
  colour=vec4(pow(max(vec3(0.),outgoing),vec3(1./2.2)),1.);
 }`)
 const grade=program(`out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}`,`
 in vec2 uv;
 uniform highp sampler2D rgb;
 uniform highp sampler2D depths;
 uniform vec2 pixel;
 uniform vec2 nf;
 uniform vec3 sky;
 out vec4 col;
 float metres(vec2 xy){float k=texture(depths,xy).r;return (nf.x*nf.y)/(nf.y-k*(nf.y-nf.x));}
 float f(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
 void main(){
   float a=texture(depths,uv).r;
   vec3 paper=sky*mix(.866,1.035,uv.y);
   if(a>=.999999){col=vec4(paper,1.);return;}
   vec3 x=texture(rgb,uv).rgb;
   float h=metres(uv),shade=0.,contrast=0.;
   vec3 box=vec3(0.);
   for(int i=0;i<12;i++){
    float t=float(i)*2.39996323;
    vec2 axis=vec2(cos(t),sin(t));
    float dist=(i<4?1.38:i<8?4.:9.);
    vec2 q=uv+axis*(dist*pixel);
    float diff=h-metres(q);
    shade+=smoothstep(.004+.00042*h*dist,.025+.0011*dist*h,diff)*(1.-smoothstep(.41,1.64,diff));
    if(i<4){box+=texture(rgb,q).rgb;contrast+=step(.32,abs(diff));}
   }
   vec3 blur=box*.25;
   x=mix(x,blur,contrast>.55?.277:-.078);
   float vignette=dot(uv-.5,uv-.5);
   x*=1.037-.39*shade/12.-vignette*.135;
   col=vec4(x+vec3((f(gl_FragCoord.xy)-.5)*.009),1.);
 }`)
 const vao=gl.createVertexArray();gl.bindVertexArray(vao)
 function attribute(i,array,a,b,typed){
  const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf)
  gl.bufferData(gl.ARRAY_BUFFER,array,gl.STATIC_DRAW)
  gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,a,b,typed,0,0)
 }
 attribute(0,scene.coords,3,gl.FLOAT,false)
 const colors=new Uint32Array(scene.all*3),src=new Uint32Array(scene.ink.buffer)
 for(let i=0;i<src.length;i++)colors[3*i]=colors[3*i+1]=colors[3*i+2]=src[i]
 attribute(1,new Uint8Array(colors.buffer),4,gl.UNSIGNED_BYTE,true)
 const none=gl.createVertexArray()
 const depth=(w,h,shadow=false)=>{
  function tex(f,d,k,filter,where){
   const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t)
   gl.texImage2D(gl.TEXTURE_2D,0,f,w,h,0,d,k,null)
   for(const dim of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,dim,gl.CLAMP_TO_EDGE)
   for(const attr of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,attr,filter)
   if(shadow){
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE)
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL)
   }
   gl.framebufferTexture2D(gl.FRAMEBUFFER,where,gl.TEXTURE_2D,t,0)
   return t
  }
  const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
  const z=tex(gl.DEPTH_COMPONENT24,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,shadow?gl.LINEAR:gl.NEAREST,gl.DEPTH_ATTACHMENT)
  let c=null
  if(shadow){gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE)}
  else c=tex(gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,gl.LINEAR,gl.COLOR_ATTACHMENT0)
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('深度纹理不可用')
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);return{fb,z,c,w,h}
 }
 const maxShadow=Math.min(2048,gl.getParameter(gl.MAX_TEXTURE_SIZE)),map=depth(maxShadow,maxShadow,true)
 let screen=null,shadowTag='',sunMatrix=null
 function update(w,h){
  if(screen&&screen.w===w&&screen.h===h)return
  if(screen){gl.deleteTexture(screen.z);gl.deleteTexture(screen.c);gl.deleteFramebuffer(screen.fb)}
  canvas.width=w;canvas.height=h;screen=depth(w,h)
 }
 function send(p,k){return gl.getUniformLocation(p,k)}
 function matrix(p,k,M){gl.uniformMatrix4fv(send(p,k),false,M)}
 function use(p,k,i,t){
  gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(send(p,k),i)
 }
 function render(p,sun,flags){
  const {old,street,lamp,mode,quick}=flags
  const s=canvas.getBoundingClientRect()
  const scalePx=Math.min(quick?.79:1.85,Math.max(1.36,devicePixelRatio||1),Math.sqrt((quick?400000:1820000)/Math.max(1,s.width*s.height)))
  update(Math.max(1,Math.round(s.width*scalePx)),Math.max(1,Math.round(s.height*scalePx)))
  const {w,h}=screen,{all,street0,lamp0,city0}=scene
  gl.enable(gl.DEPTH_TEST);gl.bindVertexArray(vao)
  const draw=(a,b)=>gl.drawArrays(gl.TRIANGLES,a*3,(b-a)*3)
  const vt=(depthPass)=>{
   if(!old)draw(0,street0)
   if(street||depthPass||old)draw(street0,lamp?city0:lamp0)
   if(depthPass)draw(city0,all)
  }
  const id=sun.v.join(',')+old+lamp
  if(id!==shadowTag){
   shadowTag=id;gl.useProgram(simple)
   const focus=[10.926,0,10.38]
   sunMatrix=multiply(ortho(34,34,.1,288),view(add(focus,scale(sun.v,231)),focus))
   gl.bindFramebuffer(gl.FRAMEBUFFER,map.fb);gl.viewport(0,0,maxShadow,maxShadow);gl.clear(gl.DEPTH_BUFFER_BIT)
   matrix(simple,'VP',sunMatrix);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.85,1)
   if(sun.alt>0)vt(true)
   gl.disable(gl.POLYGON_OFFSET_FILL)
  }
  const near=.094,far=215,VP=clipMatrix(p,w/h,near,far)
  gl.useProgram(wall);gl.bindFramebuffer(gl.FRAMEBUFFER,screen.fb);gl.viewport(0,0,w,h)
  let haze=Math.min(1,Math.max(.06,.14+sun.alt/23)),sky=[.777,.816,.847].map(v=>v*(.25+.75*haze))
  gl.clearColor(...sky,1);gl.clear(gl.DEPTH_BUFFER_BIT|gl.COLOR_BUFFER_BIT)
  matrix(wall,'VP',VP);matrix(wall,'sunView',sunMatrix);use(wall,'sunMap',0,map.z)
  gl.uniform3fv(send(wall,'V'),p.eye);gl.uniform3fv(send(wall,'D'),sun.v)
  gl.uniform3f(send(wall,'K'),sun.dni/693,Math.min(.96,.109+.5*haze+sun.dhi*.0018),Math.min(1,sun.dni/760))
  gl.uniform1i(send(wall,'clay'),mode);gl.uniform1f(send(wall,'scaleShadow'),1.33/maxShadow)
  vt(false)
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindVertexArray(none);gl.disable(gl.DEPTH_TEST);gl.useProgram(grade)
  use(grade,'rgb',0,screen.c);use(grade,'depths',1,screen.z)
  gl.uniform2f(send(grade,'pixel'),1/w,1/h);gl.uniform2f(send(grade,'nf'),near,far);gl.uniform3fv(send(grade,'sky'),sky)
  gl.drawArrays(gl.TRIANGLES,0,3)
  return {VP,w,h}
 }
 return {render,gl}
}
