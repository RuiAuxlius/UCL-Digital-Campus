/* A deliberately narrow reader for the untextured GLBs made by publish.py.
 * Never fetches a file URL. Only evaluates the requested local plate pack.
 * World = Blender ENU-style right handed X/Y and Z up, metres. */
(() => {
  'use strict';
  const pending = new Map();
  function unpack(s) {
    const byte = atob(s), o = new Uint8Array(byte.length);
    for (let i=0; i<byte.length; i++) o[i]=byte.charCodeAt(i);
    const stream = new Blob([o]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Response(stream).arrayBuffer();
  }
  window.estatePlate = (name,data) => pending.get(name)?.resolve(data);
  function request(name) {
    if (pending.has(name)) return pending.get(name).result;
    const script = document.createElement('script');
    const task = {};
    task.result = new Promise((ok,no) => {
      task.resolve=ok;
      script.src='plates/'+name+'.js';
      script.onerror=()=>no(new Error('找不到本地模型包'));
      script.onload=()=>no(new Error('图版编号不一致')); // ignored after estatePlate
    }).then(unpack).then(bytes=>parse(bytes,name)).finally(()=>{
      script.remove();
      pending.delete(name);
    });
    pending.set(name,task);
    document.head.append(script);
    return task.result;
  }
  function parse(bytes,name) {
    const dv=new DataView(bytes), n=dv.getUint32(12,true);
    if (dv.getUint32(0,true)!==0x46546c67 || dv.getUint32(4,true)!==2 ||
        dv.getUint32(8,true)!==bytes.byteLength || dv.getUint32(20+n,true)!==bytes.byteLength-28-n)
      throw new Error('图版格式异常');
    const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,n)));
    if (g.extras.site!==name) throw new Error('图版场址不一致');
    const bin=new Uint8Array(bytes,28+n), entries={};
    for (const root of g.scenes[0].nodes) {
      const card=g.nodes[root];
      const draws=entries[card.extras.entry]=[];
      for (const k of card.children) {
        const body=g.nodes[k], [x,z,y]=body.translation;
        for (const sub of body.children) {
          for (const pr of g.meshes[g.nodes[sub].mesh].primitives) {
            const mat=g.materials[pr.material].pbrMetallicRoughness;
            const v=g.accessors[pr.attributes.POSITION], i=g.accessors[pr.indices];
            const offset=g.bufferViews[v.bufferView].byteOffset;
            const pos=new Float32Array(bytes,28+n+offset,v.count*3);
            draws.push({offset,pos,shift:[x,-y,z],colour:mat.baseColorFactor.slice(0,3),
              gloss:(1-mat.roughnessFactor)*(.4+.6*mat.metallicFactor),
              index:g.bufferViews[i.bufferView].byteOffset,count:i.count,type:i.componentType});
          }
        }
      }
    }
    return {entries,bin};
  }
  const VERT=`#version 300 es
    precision highp float;
    precision highp int;
    layout(location=0) in vec3 local;
    uniform vec3 shift, rightEye, upEye, viewer, sunray, centre;
    uniform vec2 scaleView, offsetView;
    uniform float radius, ground;
    uniform int shadow;
    out vec3 P;
    void main(){
      vec3 p=vec3(local.x,-local.z,local.y)+shift;
      P=p;
      if(shadow==1)p-=sunray*((p.z-ground)/sunray.z);
      p-=centre;
      vec2 u=vec2(dot(p,rightEye),dot(p,upEye));
      gl_Position=vec4(u*scaleView+offsetView,-dot(p,viewer)/radius,1.0);
    }`;
  const FRAG=`#version 300 es
    precision highp float;
    precision highp int;
    in vec3 P;
    uniform vec3 colour, viewer, sunray;
    uniform float gloss, muted;
    uniform int shadow;
    out vec4 result;
    void main(){
      if(shadow==1){ result=vec4(.826,.826,.791,1.0);return; }
      vec3 n=normalize(cross(dFdx(P),dFdy(P)));
      float sky=.56+.31*n.z;
      float direct=clamp(dot(n,sunray),0.,1.);
      float gleam=pow(max(0.0,dot(n,normalize(sunray+viewer))),22.);
      vec3 lit=colour*(sky*vec3(.92,.997,1.09)+direct*vec3(.62,.55,.43))+gloss*gleam*.4;
      vec3 rgb=pow(max(vec3(.00001),lit),vec3(.454545));
      result=vec4(mix(rgb,vec3(.82,.83,.79),muted),1.0);
    }`;
  function pipeline(gl) {
    const prog=gl.createProgram(), inputs={};
    for (const [type,text] of [[gl.VERTEX_SHADER,VERT],[gl.FRAGMENT_SHADER,FRAG]]) {
      const shader=gl.createShader(type);
      gl.shaderSource(shader,text);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
      gl.attachShader(prog,shader);
      gl.deleteShader(shader);
    }
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
    for (const name of 'shift rightEye upEye viewer sunray centre radius ground shadow colour gloss muted scaleView offsetView'.split(' '))
      inputs[name]=gl.getUniformLocation(prog,name);
    gl.useProgram(prog);
    gl.clearColor(242/255,239/255,231/255,1);
    gl.enableVertexAttribArray(0);
    return inputs;
  }
  const rad=Math.PI/180;
  function axes(a,e) {
    const c=Math.cos(a*rad),s=Math.sin(a*rad),C=Math.cos(e*rad),S=Math.sin(e*rad);
    return {right:[-c,s,0],up:[-s*S,-c*S,C],viewer:[s*C,c*C,S]};
  }
  const clamp=(n,lo,hi)=>Math.min(hi,Math.max(lo,n));
  function fit(groups,a,e) {
    const {right:r,up:u,viewer:v}=axes(a,e);
    let l=Infinity,b=l,z=l,g=l,h=-l,t=h,w=h;
    for (const {list} of groups) for (const {pos:p,shift:[dx,dy,dz]} of list) {
      for(let i=0;i<p.length;i+=3) {
        const x=p[i]+dx,y=-p[i+2]+dy,k=p[i+1]+dz;
        const X=x*r[0]+y*r[1],Y=x*u[0]+y*u[1]+k*u[2],Z=x*v[0]+y*v[1]+k*v[2];
        l=Math.min(l,X);h=Math.max(h,X);b=Math.min(b,Y);t=Math.max(t,Y);
        z=Math.min(z,Z);w=Math.max(w,Z);g=Math.min(g,k);
      }
    }
    const ctr=r.map((_,i)=>(r[i]*(h+l)+u[i]*(t+b)+v[i]*(w+z))*.5);
    return {centre:ctr,width:h-l,height:t-b,radius:Math.hypot(h-l,t-b,w-z)*2,ground:g};
  }

  class Turntable {
    constructor(canvas,failure) {
      this.el=canvas;this.live=false;this.uid=0;
      const fingers=new Map();
      this.fingers=fingers;
      const xy=ev=>[ev.clientX,ev.clientY];
      canvas.addEventListener('webglcontextlost',ev=>{
        ev.preventDefault();
        this.ctx=null;this.asset=null;
        if(this.live) failure('图形设备已中断，可切回三维重试。');
      });
      canvas.addEventListener('pointerdown',e=>{
        if (!this.live) return;
        canvas.setPointerCapture(e.pointerId);
        fingers.set(e.pointerId,xy(e));
      });
      const drop=e=>fingers.delete(e.pointerId);
      for(const t of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(t,drop);
      canvas.addEventListener('pointermove',e=>{
        const old=fingers.get(e.pointerId);
        if (!old || !this.live) return;
        fingers.set(e.pointerId,xy(e));
        const [x,y]=xy(e),dx=x-old[0],dy=y-old[1];
        if(fingers.size>1){
          for(const [k,[a,b]] of fingers)if(k!==e.pointerId){
            const prev=Math.hypot(old[0]-a,old[1]-b),now=Math.hypot(x-a,y-b);
            if(prev>3&&now>3)this.zoom(now/prev,(old[0]+a)/2,(old[1]+b)/2);
            this.pan(dx/2,dy/2);break;
          }
        }else if(e.shiftKey||e.buttons===2||e.buttons===4)this.pan(dx,dy);
        else this.orbit(-.35*dx,.31*dy);
      });
      canvas.addEventListener('contextmenu',e=>e.preventDefault());
      canvas.addEventListener('wheel',e=>{
        if(!this.live)return;
        e.preventDefault();
        this.zoom(Math.exp(-clamp(e.deltaY*(e.deltaMode ? .035 : .0015),-.48,.48)),e.clientX,e.clientY);
      },{passive:false});
      canvas.addEventListener('keydown',e=>{
        const keys={ArrowLeft:[5,0],ArrowRight:[-5,0],ArrowUp:[0,4],ArrowDown:[0,-4]};
        if(keys[e.key])this.orbit(...keys[e.key]);
        else if(e.key==='Home')this.reset();
        else if(e.key==='+'||e.key==='=')this.zoom(1.25);
        else if(e.key==='-'||e.key==='_')this.zoom(.8);
        else return;
        e.preventDefault();
      });
      if(typeof ResizeObserver==='function')new ResizeObserver(()=>this.schedule()).observe(canvas);
      else window.addEventListener('resize',()=>this.schedule());
    }
    stop() {
      this.live=false;this.uid++;this.fingers.clear();
    }
    async show(item,site,wide) {
      this.stop();
      const ticket=this.uid;
      if(typeof DecompressionStream!=='function') throw new Error('此浏览器不支持离线解压，请打开下载的 GLB。');
      if(!this.ctx) {
        const gl=this.el.getContext('webgl2',{alpha:false,antialias:true,powerPreference:'low-power'});
        if(!gl || gl.isContextLost()) throw new Error('WebGL 2 不可用，可下载 GLB。');
        this.uniforms=pipeline(gl);this.ctx=gl;
      }
      if(this.asset!==site) {
        const pack=await request(site);
        if(ticket!==this.uid)return false;
        const g=this.ctx;
        if(!g||g.isContextLost())throw new Error('图形资源不足，请重试。');
        if(this.buffers)for (const b of this.buffers)if(g.isBuffer(b))g.deleteBuffer(b);
        this.buffers=[];
        for(const target of [g.ARRAY_BUFFER,g.ELEMENT_ARRAY_BUFFER]){
          const v=g.createBuffer();g.bindBuffer(target,v);g.bufferData(target,pack.bin,g.STATIC_DRAW);
          this.buffers.push(v);
        }
        this.asset=site;this.entries=pack.entries;
      }
      this.groups=Object.keys(this.entries).filter(k=>wide||item===k).map(k=>({list:this.entries[k],muted:item===k?0:.48}));
      if(!this.groups.length)throw new Error('缺少所选楼体');
      const [a,e]=window.ESTATES.entries[item].pose;
      this.az=wide?12:a;this.elv=wide?61:e;
      this.bounds=fit(this.groups,this.az,this.elv);
      this.sun=axes(a+(item==='pearl'?-57:58),42).viewer;
      this.live=true;this.reset();
      return true;
    }
    orbit(az,el) {
      this.a+=az;this.e=clamp(this.e+el,2,89.9);this.schedule();
    }
    pan(dx,dy){
      this.off[0]+=dx;this.off[1]+=dy;this.schedule();
    }
    zoom(f,x,y) {
      if(!this.live)return;
      const old=this.mag;
      this.mag=clamp(old*f,.15,80);f=this.mag/old;
      const r=this.el.getBoundingClientRect();
      const d=[x===undefined?0:x-r.left-r.width/2,y===undefined?0:y-r.top-r.height/2];
      this.off=this.off.map((k,i)=>d[i]+(k-d[i])*f);
      this.schedule();
    }
    reset() {
      this.a=this.az;this.e=this.elv;this.mag=1;this.off=[0,0];
      this.schedule();
    }
    schedule() {
      if(!this.live||this.scheduled)return;
      this.scheduled=true;
      requestAnimationFrame(()=>{
        this.scheduled=false;
        if(this.live)this.draw();
      });
    }
    draw() {
      const g=this.ctx, c=this.el, u=this.uniforms;
      if(!g||g.isContextLost()||!c.clientWidth||!c.clientHeight)return;
      const w=c.clientWidth,h=c.clientHeight,b=this.bounds;
      const dpr=Math.min(2,window.devicePixelRatio||1,Math.sqrt(3500000/(w*h)));
      const W=Math.round(w*dpr),H=Math.round(h*dpr);
      if(c.width!==W||c.height!==H){c.width=W;c.height=H;}
      g.viewport(0,0,W,H);
      g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
      const {right,up,viewer}=axes(this.a,this.e);
      const p=Math.min(.86*w/b.width,Math.max(h-116,.63*h)/b.height)*this.mag;
      g.uniform3fv(u.rightEye,right);g.uniform3fv(u.upEye,up);
      g.uniform3fv(u.viewer,viewer);g.uniform3fv(u.sunray,this.sun);
      g.uniform3fv(u.centre,b.centre);
      g.uniform1f(u.radius,b.radius);g.uniform1f(u.ground,b.ground);
      g.uniform2f(u.scaleView,2*p/w,2*p/h);
      g.uniform2f(u.offsetView,2*this.off[0]/w,-2*this.off[1]/h);
      for(let shadow=1;shadow>=0;shadow--){
        if(shadow)g.disable(g.DEPTH_TEST);else g.enable(g.DEPTH_TEST);
        g.uniform1i(u.shadow,shadow);
        for(const group of this.groups){
          g.uniform1f(u.muted,group.muted);
          for(const s of group.list) {
            g.vertexAttribPointer(0,3,g.FLOAT,false,0,s.offset);
            g.uniform3fv(u.shift,s.shift);
            if(!shadow){
              g.uniform3fv(u.colour,s.colour);
              g.uniform1f(u.gloss,s.gloss);
            }
            g.drawElements(g.TRIANGLES,s.count,s.type,s.index);
          }
        }
      }
    }
  }
  window.Turntable=Turntable;
})();
