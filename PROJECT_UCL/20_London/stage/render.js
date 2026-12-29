/* Geometry is uploaded once. The deck translates, the keyboard uses the
   pivots of the individual keys, and the actors are static between cues. */
"use strict";
window.PitRenderer=(()=>{
 const {curve,plan,active,sub,dot,unit,norm,view,multiply,ortho,clipMatrix,clamp}=BT;
 const keys=b=>b.role==="keyWhite"||b.role==="keyBlack";
 const black=[0,0,0];
 function bytes(source){
  const n=source.length/4*3-(source.endsWith("==")?2:source.endsWith("=")?1:0);
  let b=new Uint8Array(n);
  for(let p=0,j=0;p<source.length;p+=65536){
   let s=atob(source.slice(p,p+65536));
   for(let i=0;i<s.length;i++)b[j++]=s.charCodeAt(i)
  }
  return b
 }
 function colorData(palette){
  let q=new Float32Array(palette.length*12);
  palette.forEach((m,j)=>{
   q.set(m.rgb,j*12);q[j*12+3]=m.alpha;q.set([m.rough,m.metal,m.name==="orDeck"?1:0,/^(rigVelour|rigWing|weCarpet)$/.test(m.name)?1:0],j*12+4);
   q.set(m.glow||black,j*12+8)
  });return q
 }
 function compile(gl,a,b){
  let p=gl.createProgram();
  for(let [t,s] of [[gl.VERTEX_SHADER,a],[gl.FRAGMENT_SHADER,b]]){
   let h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);
   if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(h));
   gl.attachShader(p,h);gl.deleteShader(h)
  }
  gl.linkProgram(p);
  if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
  const q={id:p};
  for(let j=0;j<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);j++){
   let k=gl.getActiveUniform(p,j).name;q[k.replace("[0]","")]=gl.getUniformLocation(p,k)
  }
  return q
 }
 function tex(gl,fmt,layout,type,w,h,filter,data=null){
  let t=gl.createTexture(),K=gl.TEXTURE_2D;
  gl.bindTexture(K,t);gl.texImage2D(K,0,fmt,w,h,0,layout,type,data);
  gl.texParameteri(K,gl.TEXTURE_MIN_FILTER,filter);gl.texParameteri(K,gl.TEXTURE_MAG_FILTER,filter);
  gl.texParameteri(K,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(K,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.bindTexture(K,null);return t
 }
 function target(gl,w,h,shadow=false){
  let fb=gl.createFramebuffer(),K=gl.FRAMEBUFFER,G=gl.TEXTURE_2D;
  gl.bindFramebuffer(K,fb);
  let d=tex(gl,gl.DEPTH_COMPONENT24,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,w,h,shadow?gl.LINEAR:gl.NEAREST);
  gl.framebufferTexture2D(K,gl.DEPTH_ATTACHMENT,G,d,0);
  let c=null;
  if(shadow){
   gl.bindTexture(G,d);gl.texParameteri(G,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
   gl.texParameteri(G,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);gl.bindTexture(G,null);
   gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE)
  }else{
   c=tex(gl,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,w,h,gl.LINEAR);
   gl.framebufferTexture2D(K,gl.COLOR_ATTACHMENT0,G,c,0)
  }
  if(gl.checkFramebufferStatus(K)!==gl.FRAMEBUFFER_COMPLETE)throw Error("Incomplete offscreen target");
  gl.bindFramebuffer(K,null);return {fb,d,c,w,h}
 }
 function makeBuffers(g,m,raw){
  let bytesData=bytes(raw);
  const split=m.vertices*20;
  if(bytesData.byteLength!==split+4*m.indices)throw Error("Incorrect size on theatre geometry");
  let V=g.createBuffer(),E=g.createBuffer(),A=g.ARRAY_BUFFER;
  g.bindBuffer(A,V);g.bufferData(A,bytesData.subarray(0,split),g.STATIC_DRAW);
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,E);
  g.bufferData(g.ELEMENT_ARRAY_BUFFER,bytesData.subarray(split),g.STATIC_DRAW);
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,null);
  let draws=[],shared=[],pianos=[];
  for(let b of m.batches){
   let dyn=keys(b),list=dyn?pianos:shared,offset=list.length;
   let q={b,dyn,offset,n:b.instances.length};
   for(let k of b.instances)list.push(...k.m);
   draws.push(q);
  }
  let fixed=g.createBuffer(),moving=g.createBuffer();
  g.bindBuffer(A,fixed);g.bufferData(A,new Float32Array(shared),g.STATIC_DRAW);
  let action=new Float32Array(pianos);g.bindBuffer(A,moving);g.bufferData(A,action,g.DYNAMIC_DRAW);
  for(let q of draws){
   const vao=q.vao=g.createVertexArray();g.bindVertexArray(vao);
   g.bindBuffer(A,V);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,E);
   g.enableVertexAttribArray(0);g.vertexAttribPointer(0,3,g.FLOAT,false,20,0);
   g.enableVertexAttribArray(1);g.vertexAttribPointer(1,3,g.SHORT,true,20,12);
   g.enableVertexAttribArray(2);g.vertexAttribIPointer(2,1,g.UNSIGNED_SHORT,20,18);
   g.bindBuffer(A,q.dyn?moving:fixed);
   for(let j=0;j<4;j++){
    g.enableVertexAttribArray(3+j);g.vertexAttribPointer(3+j,4,g.FLOAT,false,64,4*q.offset+16*j);
    g.vertexAttribDivisor(3+j,1)
   }
  }
  g.bindVertexArray(null);
  return {draws,action,moving}
 }
 function updateKeyboard(g,state,stage){
  let changed=false;
  for(let q of state.draws)if(q.dyn)q.b.instances.forEach((k,i)=>{
   let a=stage.keys[k.midi]||0,M=k.m;
   if(k.angle===a)return;
   k.angle=a;changed=true;
   let c=Math.cos(a),s=Math.sin(a),at=q.offset+i*16;
   for(let j=0;j<3;j++){
    state.action[at+4+j]=M[4+j]*c+M[8+j]*s;
    state.action[at+8+j]=M[8+j]*c-M[4+j]*s
   }
  });
  if(changed){
   g.bindBuffer(g.ARRAY_BUFFER,state.moving);g.bufferSubData(g.ARRAY_BUFFER,0,state.action);g.bindBuffer(g.ARRAY_BUFFER,null)
  }
  return changed
 }
 const lampLayout=(m)=>{
  // Keep a stationary set of sources to prevent popping when the view moves.
  let q=[...m.lights].filter(t=>t.watts>0&&t.position);
  const ranked=q.map(l=>{
   let d=sub(l.target||l.position,[-2.018,73.,2.35]);
   let score=Math.sqrt(l.watts)/(1.+.038*dot(d,d));
   if(l.role==="band")score*=1.55;
   if(l.type==="SPOT")score*=1.43;
   return [score,l]
  }).sort((a,b)=>b[0]-a[0]);
  return ranked.slice(0,20).map(([,l])=>l)
 };
 function mainLights(m){
   let lx=lampLayout(m),a=new Float32Array(80),b=new Float32Array(80),c=new Float32Array(80);
   lx.forEach((l,i)=>{
    let spot=l.type==="SPOT",surface=spot ? .09:Math.max(.064,(l.width||1)*(l.height||1)*.21);
    a.set([...l.position,surface],4*i);
    let v=l.target?unit(sub(l.target,l.position)):[0,0,-1];
    b.set([...v,l.target?(spot?Math.cos(l.spot*.5):0):-1],4*i);
    c.set(l.color,4*i)
   });
   return (gl,p,phase)=>{
    lx.forEach((l,i)=>{
     let x=curve(l.curve,phase.f,l.watts);
     if(l.role==="band"&&phase.phase!==2)x=0;
     c[4*i+3]=x*(l.type==="SPOT" ? .047:.034)
    });
    gl.uniform4fv(p.positionAndSize,a);gl.uniform4fv(p.dirAndAngle,b);
    gl.uniform4fv(p.colAndPower,c);gl.uniform1i(p.lamps,lx.length)
   }
 }
 class Stage{
  constructor(canvas,m,raw){
   let g=canvas.getContext('webgl2',{alpha:false,antialias:false,powerPreference:"high-performance",depth:false,stencil:false});
   if(!g)throw Error("WebGL 2");
   this.gl=g;this.canvas=canvas;this.meta=m;
   let apps=window.StageLights;
   this.stage=compile(g,apps.vertex,apps.stage);
   this.depth=compile(g,apps.vertex,apps.shade);
   this.screen=compile(g,apps.screen,apps.print);
   this.paint=tex(g,g.RGBA32F,g.RGBA,g.FLOAT,3,m.materials.length,g.NEAREST,colorData(m.materials));
   this.lighting=mainLights(m);
   this.state=makeBuffers(g,m,raw);
   this.blank=g.createVertexArray();
   let source=[1.703,67.24,14.01],aim=[-1.97,72.784,2.14];
   this.key=unit(sub(source,aim));
   this.lightMatrix=multiply(ortho(22.42,20.98,.1,38.),view(source,aim));
   let dsize=Math.min(g.getParameter(g.MAX_TEXTURE_SIZE),2048);
   this.shadow=target(g,dsize,dsize,true);
   this.prev=[-1,-1,-1];this.safe();
  }
  safe(){let g=this.gl,t=g.getError();if(t!==g.NO_ERROR)throw Error("OpenGL "+t)}
  size(w,h){
   let g=this.gl,b=this.colour;
   if(b&&b.w===w&&b.h===h)return;
   if(b){g.deleteTexture(b.d);g.deleteTexture(b.c);g.deleteFramebuffer(b.fb)}
   this.canvas.width=w;this.canvas.height=h;
   this.colour=target(g,w,h);this.safe()
  }
  display(view,frame,cut=null,exposure=0,warm=1,mode=0){
   let g=this.gl,q=this.state,m=this.meta;
   const c=this.colour,s=this.shadow,n=.013,f=106.,w=c.w,h=c.h;
   const clip=clipMatrix(view,w/h,n,f),state=plan(m,frame);
   const plane=cut||[0,0,0,1],stamp=plane.join()+mode;
   let changed=updateKeyboard(g,q,state);
   const draw=(program,glass,occluder=false)=>{
    g.useProgram(program.id);
    g.uniformMatrix4fv(program.lens,false,occluder?this.lightMatrix:clip);
    g.uniform4fv(program.plane,plane);
    for(let t of q.draws){
     let b=t.b;
     if(Boolean(b.transparent)!==glass||!active(b.role,state))continue;
     if(mode===1&&['house','circle'].includes(b.role))continue;
     if(mode===2&&['house','circle','stalls'].includes(b.role))continue;
     g.bindVertexArray(t.vao);
     g.uniform1f(program.lift,b.role==="deck"?state.z:0);
     g.drawElementsInstanced(g.TRIANGLES,b.count,g.UNSIGNED_INT,b.first*4,t.n)
    }
   };
   let bind=(texture,index,slot)=>{g.activeTexture(g.TEXTURE0+index);g.bindTexture(g.TEXTURE_2D,texture);g.uniform1i(slot,index)};
   g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);g.depthMask(true);
   g.disable(g.BLEND);g.disable(g.CULL_FACE);
   if(changed||this.prev[0]!==state.z||this.prev[1]!==stamp||this.prev[2]!==state.phase){
    this.prev=[state.z,stamp,state.phase];
    g.bindFramebuffer(g.FRAMEBUFFER,s.fb);g.viewport(0,0,s.w,s.h);g.clear(g.DEPTH_BUFFER_BIT);
    g.enable(g.POLYGON_OFFSET_FILL);g.polygonOffset(.96,1.);
    draw(this.depth,false,true);g.disable(g.POLYGON_OFFSET_FILL)
   }
   g.bindFramebuffer(g.FRAMEBUFFER,c.fb);g.viewport(0,0,w,h);
   g.clearColor(.059,.068,.084,1.);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   let p=this.stage;g.useProgram(p.id);
   g.uniform3fv(p.eye,view.eye);g.uniform3fv(p.key,this.key);
   g.uniform1f(p.gain,Math.pow(2.,exposure));
   g.uniformMatrix4fv(p.shadeVP,false,this.lightMatrix);
   g.uniform2f(p.realTime,1.-.64*(frame-1)/1008,1.142+state.z);
   bind(this.paint,0,p.paints);bind(s.d,1,p.shadowMap);this.lighting(g,p,state);
   draw(p,false);
   g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);
   g.depthMask(false);draw(p,true);g.disable(g.BLEND);
   g.bindVertexArray(this.blank);g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,w,h);g.disable(g.DEPTH_TEST);
   let e=this.screen;g.useProgram(e.id);g.uniform2f(e.texel,1/w,1/h);
   g.uniform3f(e.curveZ,n*f,f,f-n);bind(c.c,0,e.printImage);bind(c.d,1,e.distanceMap);
   g.drawArrays(g.TRIANGLES,0,3);
   g.bindVertexArray(null);g.depthMask(true);this.safe();
   return {clip,state}
  }
 }
 return Stage
})();
