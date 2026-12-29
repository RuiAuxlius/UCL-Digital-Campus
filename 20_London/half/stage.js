/* The open section of lift 1, in metres. Lighting fields are integrated
   over mesh triangles. The depth and physical key pivot remain live. */
"use strict";
window.HalfStage=(()=>{
 const vert=`#version 300 es
 precision highp float;
 precision highp int;
 layout(location=0) in vec3 p;
 layout(location=1) in vec3 n;
 layout(location=2) in uint code;
 layout(location=3) in vec4 dye;
 layout(location=4) in vec4 field;
 uniform mat4 vp;
 uniform vec2 pivot;
 uniform vec2 cue[150];
 out vec3 pos;
 out vec3 shade;
 out vec3 normal;
 out vec4 lit;
 flat out uint tag;
 flat out float roughness;
 flat out float pulse;
 void main(){
  vec3 x=p;vec3 N=n;
  tag=code;pulse=0.;
  if(code>0u && code<110u){
    vec2 z=cue[int(code)];float c=cos(z.x),s=sin(z.x);
    mat2 M=mat2(c,s,-s,c);x.yz=pivot+M*(x.yz-pivot);
    N.yz=M*N.yz;pulse=z.y;
  }
  gl_Position=vp*vec4(x,1.);
  if(code>120u && code<150u && cue[int(code)].x<.5) gl_Position=vec4(2.,2.,2.,1.);
  shade=dye.rgb;pos=x;
  lit=field;roughness=round(dye.a*255.);
  normal=N;
 }`;
 const frag=`#version 300 es
 precision highp float;
 precision highp int;
 in vec3 pos;
 in vec3 shade;
 in vec3 normal;
 in vec4 lit;
 flat in uint tag;
 flat in float roughness;
 flat in float pulse;
 uniform vec3 eye;
 uniform vec4 lights[17];
 uniform sampler2D floorMap;
 uniform bool pick;
 out vec4 color;
 float saturate(float x){return clamp(x,0.,1.);}
 float random(vec2 p){vec3 x=fract(vec3(p.xyx)*.1031);x+=dot(x,x.yzx+33.33);return fract((x.x+x.y)*x.z);}
 vec3 light(vec3 n,vec3 v,vec3 l,vec3 rgb,float gloss,vec3 ink,float metal){
    float u=saturate(dot(n,l)), h=saturate(dot(n,normalize(l+v)));
    float spec=(.015+.91*metal)*pow(h,gloss)*(gloss*.021+.2);
    return (ink*u+mix(vec3(1.),ink+.11,metal*.43)*spec*saturate(u*8.))*rgb;
 }
 vec3 display(vec3 x){
   x=max(x-.00065,vec3(0.));
   return pow((x*(1.26*x+.157))/(x*(1.13*x+.39)+.150),vec3(.45455));
 }
 void main(){
   if(pick){color=vec4(float(tag)/255.,0.,0.,1.);return;}
   vec3 N=normalize(cross(dFdx(pos),dFdy(pos)));
   vec3 V=normalize(eye-pos);
   if(roughness>=128. && length(normal)>.2)N=normalize(normal);
   if(dot(N,V)<0.)N=-N;
   vec4 f=lit;
   if(tag==250u && N.z>.7)f=texture(floorMap,(pos.xy+vec2(6.5,1.6))/vec2(13.,3.));
   float k=mod(roughness,128.);
   vec3 c=pow(shade,vec3(2.2));
   if(abs(k-39.)<.1){
      float s=pos.x+pos.y*.096+pos.z*.04;
      c*=.958+.052*sin(500.*s+.61*sin(pos.z*10.+s*199.))+.04*sin(s*830.+2.1);
   }
   float gloss=22.+150.*smoothstep(34.,87.,k);
   float metal=.032+.423*step(82.,k)+.051*step(70.,k);
   float ao=clamp(.144+.951*f.x,0.,1.);
   vec3 C=c*(.142+.072*N.z)*vec3(.971,1.017,1.167)*ao;
   vec3 K=normalize(vec3(pos.x*-.2-.58,-1.73-pos.y,3.39-pos.z));
   vec3 E=normalize(vec3(pos.x*-.13+.47,1.66-pos.y,2.76-pos.z));
   vec3 Q=vec3(1.,.803,.593);
   C+=light(N,V,K,Q*(.138+.859*f.y),gloss,c,metal)*ao;
   C+=light(N,V,E,vec3(.701,.8,1.)*(.085+.761*f.z),gloss,c,metal)*ao;
   float best=1.e4;
   vec3 P=vec3(0.);
   for(int i=0;i<17;i++){
     vec3 q=lights[i].xyz-pos;float d=dot(q,q);
     if(d<best){best=d;P=q;}
   }
   C+=light(N,V,normalize(P),vec3(1.,.72,.44),gloss*.68,c,metal)*(.179/(best+.034))*(.045+.818*f.a)*ao*saturate(P.z*5.);
   float rim=pow(1.-saturate(dot(N,V)),4.)*(.05+metal*.514);
   C+=vec3(.644,.722,.78)*rim*ao;
   if(k>110.)C=1.55*c+.006;
   if(pulse>.0)C=mix(C,pulse>1.01?vec3(.144,.87,.64):vec3(1.27,.618,.154),.654*min(1.,pulse));
   vec3 outRGB=display(C);
   color=vec4(outRGB+.005*(random(gl_FragCoord.xy)-.5),1.);
 }`;
 const {view,multiply,ortho,perspective,clamp,mix,sub,unit,norm,dot,cross,lerp,scale,add,locate}=BT;
 async function bytes(s) {
  let compressed=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  let pipe=new Blob([compressed]).stream().pipeThrough(new DecompressionStream("gzip"));
  return await new Response(pipe).arrayBuffer();
 }
 function attach(g,v,f){
  let p=g.createProgram();
  for (let [type,src] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){
    let s=g.createShader(type);g.shaderSource(s,src);g.compileShader(s);
    if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));
    g.attachShader(p,s);
  }
  g.linkProgram(p);
  if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
  g.useProgram(p);
  return k=>g.getUniformLocation(p,k)
 }
 function web(glCanvas,m,raw){
  let g=glCanvas.getContext("webgl2",{alpha:true,antialias:true,stencil:false,preserveDrawingBuffer:false,powerPreference:"low-power"});
  if(!g)throw Error("需要启用 WebGL 2 才能查看剖面。琴键仍可使用。");
  const at=attach(g,vert,frag);
  if(raw.byteLength!==m.bytes)throw Error("三维数据长度错误");
  let vertex=g.createBuffer(),index=g.createBuffer(),raster=g.createTexture();
  g.bindBuffer(g.ARRAY_BUFFER,vertex);
  const size=m.vertices*24,ind=m.triangles*12;
  g.bufferData(g.ARRAY_BUFFER,new Uint8Array(raw,0,size),g.STATIC_DRAW);
  for(let [n,k,t,z]of [[0,3,g.FLOAT,0],[1,3,g.BYTE,12],[2,1,g.UNSIGNED_BYTE,15],[3,4,g.UNSIGNED_BYTE,16],[4,4,g.UNSIGNED_BYTE,20]]){
    g.enableVertexAttribArray(n);
    if(n===2)g.vertexAttribIPointer(n,k,t,24,z);
    else g.vertexAttribPointer(n,k,t,t!==g.FLOAT,24,z);
  }
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,index);
  g.bufferData(g.ELEMENT_ARRAY_BUFFER,new Uint32Array(raw,size,m.triangles*3),g.STATIC_DRAW);
  g.activeTexture(g.TEXTURE0);
  const glTex=g.TEXTURE_2D;
  g.bindTexture(glTex,raster);
  g.texImage2D(glTex,0,g.RGBA8,...m.map,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(raw,size+ind));
  g.generateMipmap(glTex);
  g.texParameteri(glTex,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(glTex,g.TEXTURE_MAG_FILTER,g.LINEAR);
  g.texParameteri(glTex,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(glTex,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
  g.uniform1i(at("floorMap"),0);
  g.uniform2fv(at("pivot"),m.balance);
  g.uniform4fv(at("lights[0]"),m.lamps.flat());
  const uEye=at("eye"),uVP=at("vp"),uQ=at("cue[0]"),uPick=at("pick");
  g.clearColor(0,0,0,0);
  g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);
  function draw(pose,cues,x,y){
    let w=g.drawingBufferWidth,h=g.drawingBufferHeight;
    g.viewport(0,0,w,h);
    if(x!==undefined){g.enable(g.SCISSOR_TEST);g.scissor(x,y,1,1);g.disable(g.DITHER)}
    g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
    g.uniform3fv(uEye,pose.eye);g.uniformMatrix4fv(uVP,false,pose.M);
    g.uniform2fv(uQ,cues);g.uniform1i(uPick,x!==undefined);
    g.drawElements(g.TRIANGLES,m.triangles*3,g.UNSIGNED_INT,0);
    if(x!==undefined){
      let a=new Uint8Array(4);
      g.readPixels(x,y,1,1,g.RGBA,g.UNSIGNED_BYTE,a);
      g.disable(g.SCISSOR_TEST);g.enable(g.DITHER);
      return a[0]>=21&&a[0]<=108?a[0]:null;
    }
  }
  return draw;
 }
 // Independent target, bearing, elevation, width and projection. Interpolate
 // target, eye distance and angles so a preset change never crosses a wall.
 function poses(m) {
   let x=m.caseX;
   return [
     [x,-.002,.764,.157,.616,1.933,41,0],
     [0,-.008,.79,.211,.583,13.91,43,0],
     [0,.03,.752,0,1.569,13.65,55,1],
     [-4.241,.058,.631,-.316,.534,3.841,36,0],
     [2.711,.032,.624,.325,.589,3.82,39,0],
     [-1.478,.889,1.43,-.347,.142,.748,42,0]
   ];
 }
 async function create(canvas,m,onChange) {
  const bytesIn=await bytes(window.BLOB);window.BLOB=null;
  const draw=web(canvas,m,bytesIn);
  const banks=poses(m);let walk=null,cam=banks[0].slice(),prev,now=0,viewNo=0;
  let spans=0,needsResize=true;const reduce=matchMedia("(prefers-reduced-motion: reduce)");
  let last=0,holders=new Map();
  function resize(){
   const w=canvas.clientWidth,h=canvas.clientHeight;
   let dp=Math.min(window.devicePixelRatio||1,2,Math.sqrt(2780000/(w*h))||1);
   if(w&&h&&(canvas.width!==Math.round(w*dp)||canvas.height!==Math.round(h*dp))){
    canvas.width=Math.round(w*dp);canvas.height=Math.round(h*dp);
   }
   needsResize=false;
  }
  function frame(){
   if(needsResize)resize();
   let [x,y,z,a,e,span,mm,plan]=cam;
   let r=canvas.width/canvas.height,mobile=matchMedia("(max-width: 740px)").matches;
   let wide=Math.max(1,r/2.78);
   if(viewNo===0&&mobile&&r<1.)wide=.78+.22*r;
   span*=wide;
   let d=span*mm/36,near=Math.max(.0015,d*.005),aim=[x,y,z];
   let eye=add(aim,scale([Math.sin(a)*Math.cos(e),-Math.cos(a)*Math.cos(e),Math.sin(e)],d));
   let P=plan>.999?ortho(span,span/r,near,72):perspective(mm,r,near,72,0);
   let M=multiply(P,view(eye,aim));
   if(mobile)M[13]-=.012;
   return {eye,M};
  }
  function select(i,animate=true){
   let target=banks[i].slice(),t=performance.now();
   let a=cam[3];target[3]+=Math.round((a-target[3])/(Math.PI*2))*Math.PI*2;
   if(reduce.matches||!animate){walk=null;cam=target}
   else walk={a:cam.slice(),b:target,t,d:clamp(455+143*Math.abs(Math.log(cam[5]/target[5])),460,930)};
   viewNo=i;onChange();
  }
  function update(q,t=performance.now()){
    if(walk){
     let dt=clamp((t-walk.t)/walk.d,0,1),b=dt*dt*dt*(10+dt*(6*dt-15));
     cam=lerp(walk.a,walk.b,b);
     cam[5]=Math.exp(mix(Math.log(walk.a[5]),Math.log(walk.b[5]),b));
     if(dt>=1)walk=null;
    }
    prev=frame();draw(prev,q);
    return !!walk;
  }
  function pick(q,x,y){
    const r=canvas.getBoundingClientRect();
    if(x<r.left||x>r.right||y<r.top||y>r.bottom)return null;
    let ans=draw(frame(),q,Math.floor((x-r.left)/r.width*canvas.width),Math.floor((r.bottom-y)/r.height*canvas.height));
    onChange();return ans;
  }
  function zoom(d){walk=null;cam[5]=clamp(cam[5]*Math.exp(d),.177,24.1);onChange()}
  function drag(x,y,pan){
    walk=null;
    if(pan){
      const a=cam[3],e=cam[4],z=cam[5]/canvas.clientWidth;
      cam[0]+=(-x*Math.cos(a)-y*Math.sin(a)*Math.sin(e))*z;
      cam[1]+=(-x*Math.sin(a)+y*Math.cos(a)*Math.sin(e))*z;
      cam[2]+=y*Math.cos(e)*z;
    }else{
      cam[3]-=x*.008;cam[4]=clamp(cam[4]+y*.007,.017,1.569);cam[7]=0;
    }
    onChange()
  }
  new ResizeObserver(()=>{needsResize=true;onChange()}).observe(canvas);
  return {update,select,zoom,drag,pick,position(p){return prev?locate(prev.M,p,canvas.clientWidth,canvas.clientHeight):null},get moving(){return !!walk}};
 }
 return {create};
})();
