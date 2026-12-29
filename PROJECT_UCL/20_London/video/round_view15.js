'use strict';
(() => {
 const $=key=>document.querySelector(key), data=$('#store');
 const archive=JSON.parse(data.textContent);data.remove();
 const rooms=archive.rooms, total=rooms.length, canvas=$('#sphere'), help=$('.explore');
 const deg=Math.PI/180, limit=(v,a,b)=>Math.max(a,Math.min(b,v)), num=k=>('0'+k).slice(-2);
 const link=i=>i>=0&&i<total?i:0, byCode=k=>rooms.findIndex(i=>i.shot===Number(k));
 const clock=r=>num(Math.floor((r.clock-1)/1440))+':'+num(Math.floor((r.clock-1)/24)%60);
 const touch=new Map(),direct=$('.direction'),contents=$('#contents'), nav=$('#locations'), input=$('input');
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 let ix=link(byCode(location.hash.slice(1))),yaw=0,pitch=0,fov=78,velocity=[0,0],delay,ticket=0,drag=0,at=0,point,was=0;
 let scene=null,requested=0,autoscroll=0;
 const gl=canvas.getContext('webgl',{alpha:false,depth:false,antialias:false,preserveDrawingBuffer:true,powerPreference:'low-power'});
 const show=(msg,ms)=>{
  clearTimeout(delay);help.textContent=msg;help.classList.toggle('on',Boolean(msg));
  if(ms)delay=setTimeout(()=>help.classList.remove('on'),ms);
 };
 function setup(){
  if(!gl)return null;
  const program=gl.createProgram();
  function add(stage,code){
   const s=gl.createShader(stage);gl.shaderSource(s,code);gl.compileShader(s);
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
   gl.attachShader(program,s);gl.deleteShader(s);
  }
  add(gl.VERTEX_SHADER,'attribute vec2 q; varying vec2 ndc; void main(){ndc=q;gl_Position=vec4(q,0.,1.);}');
  const src=[
   'precision highp float; varying vec2 ndc;',
   'uniform mat3 frame; uniform vec2 scale; uniform float h;',
   'uniform sampler2D front,rightSide,back,leftSide,zenith,nadir;',
   'vec3 weight(vec3 d){return smoothstep(vec3(1./h),vec3(1.),abs(d)/max(abs(d.x),max(abs(d.y),abs(d.z))));}',
   'vec2 map(vec2 v,float z){return .5+.5*v/(z*h);}',
   'void main(){',
   'vec3 d=frame*vec3(ndc*scale,1.); vec3 w=weight(d);vec3 c=vec3(0.);',
   'if(w.x>0.){',
   'if(d.x>0.)c+=w.x*texture2D(rightSide,map(vec2(-d.y,-d.z),d.x)).rgb;',
   'else c+=w.x*texture2D(leftSide,map(vec2(d.y,-d.z),-d.x)).rgb;}',
   'if(w.y>0.){',
   'if(d.y>0.)c+=w.y*texture2D(front,map(vec2(d.x,-d.z),d.y)).rgb;',
   'else c+=w.y*texture2D(back,map(vec2(-d.x,-d.z),-d.y)).rgb;}',
   'if(w.z>0.){',
   'if(d.z>0.)c+=w.z*texture2D(zenith,map(d.xy,d.z)).rgb;',
   'else c+=w.z*texture2D(nadir,map(vec2(d.x,-d.y),-d.z)).rgb;}',
   'gl_FragColor=vec4(c/max(.0001,w.x+w.y+w.z),1.);}'
  ].join('\n');
  add(gl.FRAGMENT_SHADER,src);gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  const v=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,v);
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const s=gl.getAttribLocation(program,'q');gl.enableVertexAttribArray(s);gl.vertexAttribPointer(s,2,gl.FLOAT,false,0,0);
  const slot=k=>gl.getUniformLocation(program,k);
  gl.uniform1f(slot('h'),archive.tan);
  const mats=['front','rightSide','back','leftSide','zenith','nadir'].map((key,j)=>{
   const tex=gl.createTexture();gl.activeTexture(gl.TEXTURE0+j);gl.bindTexture(gl.TEXTURE_2D,tex);
   for(const param of [gl.TEXTURE_WRAP_T,gl.TEXTURE_WRAP_S])gl.texParameteri(gl.TEXTURE_2D,param,gl.CLAMP_TO_EDGE);
   for(const param of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,param,gl.LINEAR);
   gl.uniform1i(slot(key),j);return tex;
  });
  return {frame:slot('frame'),scale:slot('scale'),mats,hasImage:false};
 }
 function draw(){
  requested=0;
  if(!scene||!scene.hasImage||gl.isContextLost())return;
  const a=yaw*deg,b=pitch*deg,cy=Math.cos(a),sy=Math.sin(a),cp=Math.cos(b),sp=Math.sin(b);
  const w=innerWidth,h=innerHeight,dpr=Math.min(devicePixelRatio||1,2,Math.sqrt(7500000/(w*h)));
  const x=Math.round(w*dpr),y=Math.round(h*dpr);
  if(canvas.width!==x||canvas.height!==y){canvas.width=x;canvas.height=y}
  gl.viewport(0,0,x,y);
  gl.uniformMatrix3fv(scene.frame,false,new Float32Array([cy,-sy,0,-sy*sp,-cy*sp,cp,sy*cp,cy*cp,sp]));
  const rad=Math.tan(.5*fov*deg),factor=rad/Math.min(y,x*1.37);
  gl.uniform2f(scene.scale,x*factor,y*factor);gl.drawArrays(gl.TRIANGLES,0,3);
  const delta=Math.round(((yaw%360)+540)%360-180);
  $('.direction i').style.transform='rotate('+-delta+'deg)';
  $('.direction span').textContent=(delta>0?'+':'')+delta+'°';
 }
 function paint(){if(!requested)requested=requestAnimationFrame(draw)}
 function halt(){velocity=[0,0];cancelAnimationFrame(autoscroll);autoscroll=0}
 function reset(){
  halt();yaw=0;const q=rooms[ix],wide=innerWidth>innerHeight;
  pitch=limit(q.focus[1],-56,62);fov=wide?70:82;
  // The first view is composed above the title band, which can cover
  // most of the stair treads in an upwards-pointing cine view.
  if(q.shot===6093){pitch=wide?7:13;fov=wide?59:66}
  if(q.shot===6051){pitch-=3.4;fov=wide?68:78}
  paint()
 }
 function reveal(){document.body.classList.remove('minimal')}
 function details(){
  const r=rooms[ix];
  $('h1').textContent=r.en;$('.line strong').textContent=r.title;$('.tip').textContent=r.hint;
  $('#count').textContent=num(ix+1)+' / '+total;
  $('#district').textContent=r.site==='East'?'UCL EAST':'BLOOMSBURY';
  $('#stamp').textContent=clock(r);
  Array.from(nav.children).forEach((el,j)=>el.setAttribute('aria-current',String(ix===j)));
  Array.from($('#marks').children).forEach((el,j)=>el.classList.toggle('now',j===ix));
  $('main').dataset.shot=r.shot;document.title=r.en+' · UCL in the Round';
 }
 function download(src){
  return new Promise((resolve,reject)=>{
   const img=new Image();img.onload=()=>resolve(img);img.onerror=()=>reject(Error('image'));
   img.src='data:image/webp;base64,'+src
  });
 }
 async function go(n,write=true){
  const j=(n+total)%total,r=rooms[j],serial=++ticket;
  halt();reveal();if(contents.open)contents.close();
  if(!scene){
   ix=j;$('#plain').src='data:image/webp;base64,'+r.faces[0];$('#plain').hidden=false;details();
   show('已载入正面照片。全景需要启用 WebGL。',3200);return
  }
  if(!scene.hasImage)show('正在读取全景');
  try{
   const files=await Promise.all(r.faces.map(download));if(serial!==ticket||gl.isContextLost())return;
   files.forEach((photo,i)=>{
    gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,scene.mats[i]);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,photo);
    photo.onload=null;photo.onerror=null;photo.removeAttribute('src')
   });
   if(gl.getError()!==gl.NO_ERROR)throw Error('WebGL');
   const initial=!scene.hasImage;scene.hasImage=true;ix=j;details();reset();paint();
   if(write&&location.hash!=='#'+r.shot){
    try{history.replaceState(null,'','#'+r.shot)}catch{}
   }
   if(initial)show(matchMedia('(pointer:coarse)').matches?'拖动环顾 · 双指缩放':'拖动环顾 · 滚轮缩放',2700);else show('');
  }catch(e){
   console.error(e);if(serial===ticket)show('全景加载失败，请切换到另一处。')
  }
 }
 const searchIndex=[];
 rooms.forEach((r,j)=>{
  const el=document.createElement('button');el.type='button';
  for(const [tag,text]of [['b',num(j+1)],['strong',r.title],['span',r.en],['em',clock(r)]]){
   const c=document.createElement(tag);c.textContent=text;el.append(c)
  }
  el.onclick=()=>go(j);nav.append(el);$('#marks').append(document.createElement('i'));
  searchIndex.push([r.title,r.en,r.shot,r.source,r.site,r.hint,r.shot===6086?'Institute of Education':''].join(' ').toLowerCase())
 });
 $('#choose b').textContent=total;
 input.oninput=()=>Array.from(nav.children).forEach((el,j)=>el.hidden=!searchIndex[j].includes(input.value.trim().toLowerCase()));
 $('#choose').onclick=()=>{
  input.value='';input.oninput();halt();show('');contents.showModal();$('#back').focus();
  nav.children[ix].scrollIntoView({block:'center'})
 };
 contents.onclose=()=>{canvas.focus({preventScroll:true})};
 contents.onclick=e=>{if(e.target===contents&&e.clientX<contents.getBoundingClientRect().left)contents.close()};
 $('#back').onclick=()=>contents.close();
 $('#home').onclick=reset;$('#prev').onclick=()=>go(ix-1);$('#next').onclick=()=>go(ix+1);
 if(!document.fullscreenEnabled)$('#full').hidden=true;
 $('#full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{}};
 function step(a,b){
  yaw+=a;pitch=limit(pitch+b,-89.96,89.96);paint();
 }
 function magnify(ratio){
  const r=2*Math.atan(Math.tan(.5*fov*deg)*ratio)/deg;fov=limit(r,24,98);paint()
 }
 function sample(){
  const [[x1,y1],[x2,y2]=[x1,y1]]=Array.from(touch.values());
  return [(x1+x2)*.5,(y1+y2)*.5,Math.hypot(x2-x1,y2-y1)]
 }
 canvas.onpointerdown=e=>{
  halt();show('');canvas.setPointerCapture(e.pointerId);touch.set(e.pointerId,[e.clientX,e.clientY]);
  point=sample();drag=touch.size>1?88:0;at=was=performance.now()
 };
 canvas.onpointermove=e=>{
  if(!touch.has(e.pointerId))return;
  touch.set(e.pointerId,[e.clientX,e.clientY]);const q=sample(),dx=q[0]-point[0],dy=q[1]-point[1];
  if(q[2]>10&&point[2]>10)magnify(point[2]/q[2]);
  const k=fov/Math.min(innerHeight,innerWidth*1.37),x=-dx*k,y=dy*k,t=performance.now(),d=limit(t-at,9,55);
  drag+=Math.hypot(dx,dy);step(x,y);
  velocity=[x,y].map((v,n)=>.6*velocity[n]+.4*limit(v/d,-.22,.22));at=t;point=q
 };
 const settle=t=>{
  const dt=limit(t-at,0,48);at=t;const power=Math.exp(-dt/112);
  step(velocity[0]*dt,velocity[1]*dt);velocity=velocity.map(x=>x*power);
  if(Math.hypot(...velocity)>.003)autoscroll=requestAnimationFrame(settle)
 };
 canvas.onpointerup=e=>{
  if(!touch.delete(e.pointerId))return;
  if(touch.size){point=sample();return}
  if(drag<5&&performance.now()-was<380)document.body.classList.toggle('minimal');
  else if(!reduce.matches&&performance.now()-at<70)autoscroll=requestAnimationFrame(settle)
 };
 canvas.onpointercancel=canvas.onlostpointercapture=e=>{if(touch.delete(e.pointerId)&&touch.size)point=sample()};
 canvas.addEventListener('wheel',e=>{e.preventDefault();halt();show('');magnify(Math.exp(limit(e.deltaY*(e.deltaMode?16:1)*.0013,-.4,.4)))},{passive:false});
 addEventListener('keydown',e=>{
  if(contents.open||e.metaKey||e.ctrlKey||e.altKey)return;
  const v=e.shiftKey?27:8;
  const fn={ArrowLeft:()=>step(-v,0),ArrowRight:()=>step(v,0),ArrowUp:()=>step(0,v),ArrowDown:()=>step(0,-v),
   '[':()=>go(ix-1),']':()=>go(ix+1),'0':reset,'+':()=>magnify(.8),'=':()=>magnify(.8),'-':()=>magnify(1.25),Escape:reveal,
   'm':()=>{reveal();$('#choose').click()},'h':()=>document.body.classList.toggle('minimal')}[e.key];
  if(fn){e.preventDefault();halt();show('');fn()}
 });
 addEventListener('resize',paint);
 addEventListener('hashchange',()=>go(link(byCode(location.hash.slice(1))),false));
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();show('正在重新读取全景')});
 canvas.addEventListener('webglcontextrestored',()=>{scene=setup();go(ix,false)});
 scene=setup();go(ix,false);
})();
