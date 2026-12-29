// UCL Digital Campus. glTF axes in metres. There is no external map or rendering library.
(() => {
  'use strict'
  const unit = v => {
    const d = Math.hypot(...v) || 1
    return v.map(q => q/d)
  }
  const sub = (a,b) => a.map((x,i) => x-b[i])
  const dot = (a,b) => a.reduce((s,x,i) => s+x*b[i],0)
  const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
  const basis = (f, right = unit([-f[2],0,f[0]])) => {
    const up = cross(right,f)
    return [right[0],up[0],f[0],right[1],up[1],f[1],right[2],up[2],f[2]]
  }
  const sun = [[.73,.6,-.42],[.48,.85,.84],[-.45,.32,1],[.4,1,.3]].map(unit)
  const vertex = `#version 300 es
    precision highp float;
    layout(location=0) in vec3 point;
    layout(location=1) in vec4 tint;
    layout(location=2) in vec4 anchor;
    layout(location=3) in vec4 span;
    uniform vec3 origin, stepSize, eye;
    uniform mat3 view;
    uniform vec2 lens;
    uniform int pass;
    out vec3 world;
    out vec4 colour;
    void main() {
      world=point*stepSize+origin;
      colour=tint;
      if(span.x>0.) {
        vec2 q=world.xz*span.x;
        world=anchor.xyz+vec3(q.x*span.z-q.y*span.w,world.y*span.y,q.y*span.z+q.x*span.w);
        colour.rgb*=anchor.w;
      }
      vec3 q=view*(world-eye);
      // Perspective depth spans 0.18 to 1750 m. Light and plan views are orthographic.
      if (pass==0) gl_Position=vec4(q.xy*lens,1.000205735*q.z-.360037,q.z);
      else gl_Position=vec4(q.xy*lens,q.z/640.,1.);
    }`
  const depth = `#version 300 es
    precision highp float;
    void main(){}`
  const plan = `#version 300 es
    precision highp float;
    in vec3 world;
    in vec4 colour;
    out vec4 frag;
    void main(){
      vec3 paper=mix(vec3(.80,.83,.84),vec3(.94,.938,.92),clamp(colour.r*1.6,0.,1.));
      if(colour.g>colour.r*1.15) paper=vec3(.69,.77,.68);
      if(colour.b>1.13*colour.g) paper=vec3(.57,.78,.89);
      float h=clamp((world.y-2.0)/17.,0.,1.);
      frag=vec4(mix(paper,vec3(.32,.36,.47),h*.79),1.);
    }`
  const atmosphere = `
    uniform vec3 sun;
    uniform float dusk, cloud;
    float rnd(vec2 p) {
      vec3 b=fract(p.xyx*vec3(.1031,.1030,.0973));
      b+=dot(b,b.yzx+33.33);
      return fract((b.x+b.y)*b.z);
    }
    float noise(vec2 p){
      vec2 i=floor(p),f=fract(p);
      f=f*f*(3.-2.*f);
      return mix(mix(rnd(i),rnd(i+vec2(1,0)),f.x),mix(rnd(i+vec2(0,1)),rnd(i+1.),f.x),f.y);
    }
    vec3 horizon(){
      return mix(mix(vec3(.77,.83,.9),vec3(.87,.6,.42),dusk),vec3(.78,.82,.86),cloud);
    }
    vec3 sky(vec3 d){
      float a=smoothstep(-.02,.82,d.y);
      vec3 azure=mix(vec3(.17,.36,.63),vec3(.11,.18,.32),dusk);
      azure=mix(azure,vec3(.52,.60,.68),cloud);
      vec3 c=mix(horizon(),azure,pow(a,.54));
      float sd=max(dot(d,sun),0.);
      c+=(vec3(1.,.88,.69)*pow(sd,12.)*.28+vec3(1.,.94,.82)*pow(sd,170.)*1.65)*(1.-cloud);
      return c;
    }
    vec3 display(vec3 c) {
      c=max(c,vec3(0.));
      c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
      return pow(clamp(c,0.,1.),vec3(1./2.2));
    }
  `
  const foreground = `#version 300 es
    precision highp float;
    precision highp sampler2DShadow;
    in vec3 world;
    in vec4 colour;
    uniform vec3 eye, lightCentre;
    uniform mat3 lightFrame;
    uniform vec2 radii;
    uniform sampler2DShadow nearSun,farSun;
    uniform float shadowPixel, study;
    uniform int glass;
    out vec4 frag;
  ` + atmosphere + `
    float testMap(sampler2DShadow depthMap,vec3 pos,float rad,float slope){
      vec2 uv=.5+.5*pos.xy/rad;
      float z=.5+pos.z/1280.-(.018+rad*shadowPixel*(.32+1.4*slope))/1280.;
      vec2 u=vec2(.38,.67)*shadowPixel;
      return .25*(texture(depthMap,vec3(uv+u,z))+texture(depthMap,vec3(uv-u,z))+
          texture(depthMap,vec3(uv+vec2(u.y,-u.x),z))+texture(depthMap,vec3(uv+vec2(-u.y,u.x),z)));
    }
    void main(){
      vec3 v=world-eye;
      float dist=length(v);
      vec3 dir=v/max(.001,dist);
      vec3 raw=cross(dFdx(world),dFdy(world));
      vec3 n=raw*inversesqrt(max(1.e-20,dot(raw,raw)));
      if(dot(n,dir)>0.)n=-n;
      float mu=max(0.,dot(n,sun));
      vec3 q=lightFrame*(world-lightCentre+n*.029);
      float r=max(abs(q.x),abs(q.y));
      float shadow=1.;
      if(mu>0. && r<radii.y && cloud<.98){
        float s=1.-mu;
        if(r<radii.x*.95) shadow=testMap(nearSun,q,radii.x,s);
        else shadow=mix(testMap(farSun,q,radii.y,s),1.,smoothstep(.87,1.,r/radii.y));
      }
      vec3 ambient=mix(vec3(.26,.32,.42),vec3(.235,.233,.29),dusk);
      ambient=mix(ambient,vec3(.43,.49,.57),cloud);
      vec3 beam=mix(vec3(.89,.79,.65),vec3(1.07,.50,.22),dusk);
      // Approximate a warm diffuse return inside the isolated cutaways.
      ambient+=study*mix(vec3(.164,.136,.10),vec3(.092,.086,.072),cloud);
      float hemi=mix(.83+.39*n.y,.95+.20*n.y,study);
      vec3 base=max(vec3(.009),colour.rgb);
      vec3 reflected=sky(reflect(dir,n));
      if(glass!=0) {
        float fresnel=pow(clamp(1.+dot(n,dir),0.,1.),3.);
        float station=clamp(.26+.45*fresnel+.18*abs(n.y),.22,.8);
        vec3 pane=mix(base*.5,reflected*vec3(.43,.63,.78),station);
        pane+=beam*pow(max(0.,dot(reflect(dir,n),sun)),95.)*shadow;
        float alpha=clamp(colour.a*.57+.3+fresnel*.36,.45,.94);
        frag=vec4(display(mix(pane,horizon(),1.-exp(-dist*.0009))),alpha);
        return;
      }
      vec3 light=ambient*hemi+beam*mu*mix(shadow,.13,cloud);
      light+=vec3(.058,.049,.04)*max(0.,dot(n,normalize(vec3(-sun.x,.22,-sun.z))));
      // A world-anchored material grain, band limited in the distance.
      vec2 mat=world.xz + world.y * vec2(.834,-.53);
      float mottling=.939+.082*noise(mat*.89)+.04*noise(mat*5.);
      float ground=1.-smoothstep(.7,1.2,abs(world.y));
      float paving=ground*smoothstep(.87,.98,n.y)*step(length(world.xz-vec2(0.,26.)),34.);
      vec2 pat=abs(fract(mat/vec2(1.2,.68))-.5);
      float joint=smoothstep(.463,.50,max(pat.x,pat.y))*(1.-smoothstep(8.,27.,dist));
      vec3 c=base*light*mottling*(1.-paving*.19*joint);
      c+=.026*paving*reflected*pow(max(0.,1.+dot(n,dir)),2.);
      c+=.017*reflected*pow(max(0.,1.+dot(n,dir)),4.);
      float fog=1.-exp(-dist*(.00083+.00068*cloud+.00028*dusk));
      c=mix(c,horizon(),min(.99,fog*smoothstep(1.,24.,dist)));
      frag=vec4(display(c),1.);
    }`
  const fullscreen = `#version 300 es
    precision highp float;
    out vec2 uv;
    void main(){
      uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
      gl_Position=vec4(uv*2.-1.,0.,1.);
    }`
  const background = `#version 300 es
    precision highp float;
    in vec2 uv;
    uniform mat3 view;
    uniform vec2 lens;
    out vec4 frag;
  ` + atmosphere + `
    void main(){
      vec3 d=normalize(transpose(view)*vec3((2.*uv-1.)/lens,1.));
      vec3 c=sky(d);
      vec2 q=d.xz/(max(d.y,0.)+.075)*1.9;
      float w=noise(q)*.53+noise(q*2.3+.31)*.26+noise(q*5.2+.8)*.14+noise(q*13.1)*.07;
      float a=smoothstep(.425-.12*cloud,.742,w)*smoothstep(.01,.18,d.y);
      c=mix(c,mix(vec3(.69,.695,.71),vec3(1.16,1.12,1.04),w)*mix(vec3(1.),vec3(.84,.59,.53),dusk),a*.76);
      if (d.y<0.) c=mix(horizon(),vec3(.29,.31,.33),smoothstep(0.,.15,-d.y));
      frag=vec4(display(c),1.);
    }`
  const finish = `#version 300 es
    precision highp float;
    in vec2 uv;
    uniform sampler2D plate, zbuffer;
    uniform vec2 invSize;
    uniform float scale;
    out vec4 frag;
    float depth(vec2 q){return .1800185/max(.000103,1.00010287-texture(zbuffer,q).r);}
    float luma(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
    void main(){
      vec2 h=vec2(invSize.x,0.),v=vec2(0.,invSize.y);
      vec3 c=texture(plate,uv).rgb;
      vec3 l=texture(plate,uv-h).rgb,r=texture(plate,uv+h).rgb;
      vec3 t=texture(plate,uv+v).rgb,b=texture(plate,uv-v).rgb;
      float diff=abs(luma(l-r))+abs(luma(t-b));
      c=mix(c,(l+r+t+b)*.25,.28*smoothstep(.055,.39,diff));
      float z=depth(uv);
      if(z<410.){
        vec2 rad=invSize*clamp(scale*2.3/max(z,2.),2.3,23.);
        float oc=0.;
        for(int i=0;i<5;i++){
          float a=float(i)*2.39996;
          vec2 off=vec2(cos(a),sin(a))*rad*(.28+.16*float(i));
          float x=z-depth(uv+off),y=z-depth(uv-off);
          float outer=min(7.,.9+.037*z);
          float b0=.005+.00055*z;
          vec2 q=vec2(x,y);
          vec2 shade=smoothstep(vec2(b0),vec2(b0*11.),q)*(1.-smoothstep(vec2(outer*.4),vec2(outer),q));
          oc+=dot(shade,vec2(.1))*smoothstep(.001,3.*b0,x+y);
        }
        c*=1.-.49*oc;
      }
      vec2 pos=uv-.5;
      c*=1.014-.119*dot(pos,pos);
      frag=vec4(c,1.);
    }`

  function Renderer(canvas, map) {
    const gl = canvas.getContext('webgl2',{alpha:false,antialias:false,depth:true,powerPreference:'high-performance'})
    if (!gl) throw Error('WebGL 2')
    const touch = matchMedia('(pointer:coarse)').matches
    const size = Math.min(touch ? 1024 : 2048,gl.getParameter(gl.MAX_TEXTURE_SIZE))
    const tex = gl.TEXTURE_2D, u16 = gl.UNSIGNED_SHORT
    function shader(type,source) {
      const s=gl.createShader(type)
      gl.shaderSource(s,source)
      gl.compileShader(s)
      if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s))
      return s
    }
    function program(v,f) {
      const p=gl.createProgram()
      for(const [type,src] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]) {
        const s=shader(type,src)
        gl.attachShader(p,s)
        gl.deleteShader(s)
      }
      gl.linkProgram(p)
      if(!gl.getProgramParameter(p,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p))
      const obj={p}
      for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){
        const key=gl.getActiveUniform(p,i).name
        obj[key]=gl.getUniformLocation(p,key)
      }
      return obj
    }
    const landscape=program(vertex,foreground), sky=program(fullscreen,background)
    const caster=program(vertex,depth), atlas=program(vertex,plan), post=program(fullscreen,finish)
    function buffer(w,h,shadow=false){
      const fb=gl.createFramebuffer()
      gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
      function makeTexture(format,attachment,linear){
        const t=gl.createTexture()
        gl.bindTexture(tex,t)
        gl.texStorage2D(tex,1,format,w,h)
        for (const k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T]) gl.texParameteri(tex,k,gl.CLAMP_TO_EDGE)
        for (const k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER]) gl.texParameteri(tex,k,linear?gl.LINEAR:gl.NEAREST)
        if(shadow){
          gl.texParameteri(tex,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE)
          gl.texParameteri(tex,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL)
        }
        gl.framebufferTexture2D(gl.FRAMEBUFFER,attachment,tex,t,0)
        return t
      }
      const z=makeTexture(gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT,shadow)
      const c=shadow ? null : makeTexture(gl.RGBA8,gl.COLOR_ATTACHMENT0,true)
      if(shadow){gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE)}
      if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw Error('Framebuffer')
      gl.bindFramebuffer(gl.FRAMEBUFFER,null)
      return {fb,z,c,w,h,free(){
        gl.deleteFramebuffer(fb)
        gl.deleteTexture(z)
        if(c)gl.deleteTexture(c)
      }}
    }
    const nearSun=buffer(size,size,true),farSun=buffer(size,size,true)
    let plate=null, parts=[], shadowAt=null, radius=0, lastTime=-1
    let chart, mapHalf, mapCentre, changed=true
    const cameraMatrix = (p,eye,frame,lens,pass) => {
      gl.useProgram(p.p)
      gl.uniformMatrix3fv(p.view,false,frame)
      gl.uniform3fv(p.eye,eye)
      gl.uniform2fv(p.lens,lens)
      gl.uniform1i(p.pass,pass)
    }
    let grove=[],forest=[]
    function upload(buf,meta,group,trees=[]){
      for(const [x,y,z,h,r] of trees){
        const a=x*7.09+z*13.427
        forest.push({centre:[x,y+h*.55,z],radius:Math.hypot(h*.56,r),h,
          variant:Math.abs(Math.floor(a))%2,
          data:new Float32Array([x,y,z,.94+.11*Math.cos(a*4),r/5,h/10,Math.cos(a),Math.sin(a)])})
      }
      let pos=0
      const vao=gl.createVertexArray()
      gl.bindVertexArray(vao)
      // WebGL keeps index and vertex storage separate.
      const vertices=gl.createBuffer(),indices=gl.createBuffer()
      const points=new Uint8Array(10*meta.reduce((s,a)=>s+a[0],0))
      const faces=new Uint8Array(2*meta.reduce((s,a)=>s+a[1],0))
      let p=0,f=0
      for(const [v,n,glass,x,y,z,a,b,c,hx,hy,hz] of meta){
        const origin=[x,y,z],step=[a,b,c],centre=[(x+hx)*.5,(y+hy)*.5,(z+hz)*.5]
        const radius=.501*Math.hypot(hx-x,hy-y,hz-z)+.01
        const tile={vao,vertices,indices,p,f,n,glass,origin,step,centre,radius,group}
        points.set(new Uint8Array(buf,pos,10*v),p);p+=10*v;pos+=10*v
        faces.set(new Uint8Array(buf,pos,2*n),f);f+=2*n;pos+=2*n
        if(group==='grove')grove.push(tile)
        else parts.push(tile)
      }
      if (pos!==buf.byteLength) throw Error('Geometry length mismatch')
      gl.bindBuffer(gl.ARRAY_BUFFER,vertices)
      gl.bufferData(gl.ARRAY_BUFFER,points,gl.STATIC_DRAW)
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,indices)
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,faces,gl.STATIC_DRAW)
      gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1)
      gl.bindVertexArray(null)
      changed=true
    }
    function clear(){
      parts.push(...grove)
      grove=[];forest=[];chart=null
      for(const p of new Set(parts.map(t=>t.vao)))gl.deleteVertexArray(p)
      for(const p of new Set(parts.flatMap(t=>[t.vertices,t.indices])))gl.deleteBuffer(p)
      parts=[]
      changed=true
    }
    function draw(p,tiles){
      let vao
      for(const tile of tiles){
        if(tile.vao!==vao){
          vao=tile.vao
          gl.bindVertexArray(vao)
          gl.bindBuffer(gl.ARRAY_BUFFER,tile.vertices)
        }
        gl.vertexAttribPointer(0,3,u16,false,10,tile.p)
        gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,true,10,tile.p+6)
        gl.uniform3fv(p.origin,tile.origin)
        gl.uniform3fv(p.stepSize,tile.step)
        gl.drawElements(gl.TRIANGLES,tile.n,u16,tile.f)
      }
      gl.bindVertexArray(null)
    }
    // One stream of transforms per detail level. The five mesh templates and
    // their vertex buffers are shared by all plane trees in the district.
    const transforms=gl.createBuffer()
    let streams=[]
    function drawTrees(p,eye,visible,style){
      if(!forest.length || grove.length!==5)return
      const counts=[0,0,0,0,0]
      if(!streams.length || streams[0].length<forest.length*8){
        streams=counts.map(()=>new Float32Array(forest.length*8))
      }
      const close=touch?2.25:3.3, medium=touch?6.3:9
      for(const tree of forest){
        const {centre,radius,data,variant}=tree
        const dx=centre[0]-eye[0],dy=centre[1]-eye[1],dz=centre[2]-eye[2]
        if(!visible(dx,dy,dz,radius))continue
        const d2=(dx*dx+dy*dy+dz*dz)/(tree.h*tree.h)
        const lod=style===2 ? 4 : d2<close*close && style===0 ? variant :
          d2<medium*medium ? variant+2 : 4
        streams[lod].set(data,8*counts[lod]++)
      }
      gl.bindVertexArray(grove[0].vao)
      gl.enableVertexAttribArray(2);gl.enableVertexAttribArray(3)
      gl.vertexAttribDivisor(2,1);gl.vertexAttribDivisor(3,1)
      gl.bindBuffer(gl.ARRAY_BUFFER,transforms)
      gl.vertexAttribPointer(2,4,gl.FLOAT,false,32,0)
      gl.vertexAttribPointer(3,4,gl.FLOAT,false,32,16)
      for(let i=0;i<5;i++){
        const count=counts[i]
        if(!count)continue
        const tile=grove[i]
        gl.bindBuffer(gl.ARRAY_BUFFER,transforms)
        gl.bufferData(gl.ARRAY_BUFFER,streams[i].subarray(0,count*8),gl.STREAM_DRAW)
        gl.bindBuffer(gl.ARRAY_BUFFER,tile.vertices)
        gl.vertexAttribPointer(0,3,u16,false,10,tile.p)
        gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,true,10,tile.p+6)
        gl.uniform3fv(p.origin,tile.origin)
        gl.uniform3fv(p.stepSize,tile.step)
        gl.drawElementsInstanced(gl.TRIANGLES,tile.n,u16,tile.f,count)
      }
      gl.bindVertexArray(null)
    }
    function target(b){
      gl.bindFramebuffer(gl.FRAMEBUFFER,b.fb)
      gl.viewport(0,0,b.w,b.h)
      gl.enable(gl.DEPTH_TEST)
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)
    }
    function shadows(centre,frame,rad,b){
      gl.colorMask(false,false,false,false)
      target(b)
      cameraMatrix(caster,centre,frame,[1/rad,1/rad],1)
      const tiles=parts.filter(t=>{
        if(t.glass)return false
        const d=sub(t.centre,centre)
        const a=frame[0]*d[0]+frame[3]*d[1]+frame[6]*d[2]
        const b=frame[1]*d[0]+frame[4]*d[1]+frame[7]*d[2]
        return Math.max(Math.abs(a),Math.abs(b)) < rad+t.radius
      })
      draw(caster,tiles)
      drawTrees(caster,centre,(x,y,z,r)=>{
        const a=frame[0]*x+frame[3]*y+frame[6]*z
        const b=frame[1]*x+frame[4]*y+frame[7]*z
        return Math.max(Math.abs(a),Math.abs(b))<rad+r
      },b===nearSun?1:2)
      gl.colorMask(true,true,true,true)
    }
    function bakeMap(east){
      if(!map.offsetWidth)return
      const n=1024
      mapCentre=east?[0,0,0]:[275,0,-80]
      mapHalf=east?466:810
      const b=buffer(n,n)
      gl.clearColor(.83,.86,.87,1)
      target(b)
      cameraMatrix(atlas,mapCentre,[1,0,0,0,0,-1,0,1,0],[1/mapHalf,1/mapHalf],1)
      draw(atlas,parts.filter(p=>!p.glass))
      drawTrees(atlas,mapCentre,()=>true,2)
      const raw=new Uint8Array(n*n*4)
      gl.readPixels(0,0,n,n,gl.RGBA,gl.UNSIGNED_BYTE,raw)
      chart=document.createElement('canvas')
      chart.width=chart.height=n
      chart.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(raw.buffer),n,n),0,0)
      b.free()
    }
    function showMap(cam){
      if(!map.offsetWidth || !chart)return
      const g=map.getContext('2d'), w=map.width,h=map.height
      const factor=chart.width/(mapHalf*2)
      const span=Math.min(590,Math.max(220,cam.eye[1]*4))
      const x=chart.width/2+(cam.eye[0]-mapCentre[0])*factor
      const y=chart.height/2+(cam.eye[2]-mapCentre[2])*factor
      const side=span*factor
      g.fillStyle='#ccd5db';g.fillRect(0,0,w,h)
      g.drawImage(chart,x-side/2,y-side/3,side,side*2/3,0,0,w,h)
      g.save()
      g.translate(w/2,h/2);g.rotate(cam.yaw)
      g.beginPath();g.moveTo(0,0);g.arc(0,0,76,-2.19,-.95);g.closePath()
      g.fillStyle='rgba(72,44,160,.29)';g.fill()
      g.beginPath();g.moveTo(0,-19);g.lineTo(12,12);g.lineTo(0,6);g.lineTo(-12,12);g.closePath()
      g.lineWidth=4;g.strokeStyle='white';g.stroke()
      g.fillStyle='#432d89';g.fill()
      g.restore()
    }
    function bind(p,i,t){
      gl.activeTexture(gl.TEXTURE0+i)
      gl.bindTexture(tex,t);gl.uniform1i(p,i)
    }
    function daylight(p,index){
      gl.uniform3fv(p.sun,sun[index])
      gl.uniform1f(p.dusk,index===2?1:0)
      gl.uniform1f(p.cloud,index===3?1:0)
    }
    function render(cam,quality=1){
      const {eye,yaw,pitch,light,east,fov}=cam
      const cw=Math.max(canvas.clientWidth,2),ch=Math.max(canvas.clientHeight,2)
      const ratio=Math.min(devicePixelRatio||1,2.2,Math.sqrt((touch?1970000:3810000)/(cw*ch)))*quality
      const w=Math.round(cw*ratio),h=Math.round(ch*ratio)
      if(!plate||w!==canvas.width||h!==canvas.height){
        canvas.width=w;canvas.height=h
        plate?.free();plate=buffer(w,h)
      }
      const cp=Math.cos(pitch),forward=[Math.sin(yaw)*cp,Math.sin(pitch),-Math.cos(yaw)*cp]
      const frame=basis(forward),aspect=w/h
      const factor=1/Math.tan(Math.min(1.65,fov*(1+(cam.study ? .59 : .36)*Math.max(0,1-aspect)))/2)
      const lens=[factor/aspect,factor]
      const sunframe=basis(sun[light].map(q=>-q))
      if(map.offsetWidth&&(changed||!chart))bakeMap(east)
      const height=Math.max(eye[1],0), span=cam.study?27:Math.max(51,height*1.38)
      const desired=[eye[0],cam.study?eye[1]:Math.min(12,eye[1]),eye[2]]
      if(changed || lastTime!==light || !shadowAt || Math.hypot(...sub(desired,shadowAt))>.51*radius ||
        span<radius*.64 || span>radius*1.42){
        shadowAt=desired;radius=span;lastTime=light
        if(light!==3){
          shadows(shadowAt,sunframe,radius,nearSun)
          shadows(shadowAt,sunframe,Math.max(297,radius*3.25),farSun)
        }
      }
      changed=false
      target(plate)
      gl.disable(gl.DEPTH_TEST)
      gl.useProgram(sky.p)
      gl.uniformMatrix3fv(sky.view,false,frame)
      gl.uniform2fv(sky.lens,lens)
      daylight(sky,light)
      gl.drawArrays(gl.TRIANGLES,0,3)
      gl.enable(gl.DEPTH_TEST)
      cameraMatrix(landscape,eye,frame,lens,0)
      daylight(landscape,light)
      gl.uniform3fv(landscape.lightCentre,shadowAt)
      gl.uniformMatrix3fv(landscape.lightFrame,false,sunframe)
      gl.uniform2f(landscape.radii,radius,Math.max(297,radius*3.25))
      gl.uniform1f(landscape.shadowPixel,1/size)
      gl.uniform1f(landscape.study,cam.study?1:0)
      bind(landscape.nearSun,0,nearSun.z);bind(landscape.farSun,1,farSun.z)
      const visible=[[],[]]
      const reach=Math.max(touch?304:448,eye[1]*6.5)
      for(const tile of parts){
        const d=sub(tile.centre,eye),r=tile.radius
        const z=dot(forward,d)
        if(z < -r || z>reach+r)continue
        const x=frame[0]*d[0]+frame[3]*d[1]+frame[6]*d[2]
        const y=frame[1]*d[0]+frame[4]*d[1]+frame[7]*d[2]
        if(Math.abs(x)*lens[0]>z+r*Math.hypot(lens[0],1))continue
        if(Math.abs(y)*lens[1]>z+r*Math.hypot(lens[1],1))continue
        tile.distance=z;visible[tile.glass].push(tile)
      }
      gl.uniform1i(landscape.glass,0)
      draw(landscape,visible[0].sort((a,b)=>a.distance-b.distance))
      const mx=Math.hypot(lens[0],1), my=Math.hypot(lens[1],1)
      drawTrees(landscape,eye,(x,y,z,r)=>{
        const d=forward[0]*x+forward[1]*y+forward[2]*z
        return d>=-r && d<reach+r &&
          Math.abs(frame[0]*x+frame[3]*y+frame[6]*z)*lens[0] < d+r*mx &&
          Math.abs(frame[1]*x+frame[4]*y+frame[7]*z)*lens[1] < d+r*my
      },0)
      gl.enable(gl.BLEND)
      gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
      gl.depthMask(false)
      gl.uniform1i(landscape.glass,1)
      draw(landscape,visible[1].sort((a,b)=>b.distance-a.distance))
      gl.depthMask(true);gl.disable(gl.BLEND)
      gl.bindFramebuffer(gl.FRAMEBUFFER,null)
      gl.disable(gl.DEPTH_TEST)
      gl.useProgram(post.p)
      bind(post.plate,0,plate.c);bind(post.zbuffer,1,plate.z)
      gl.uniform2f(post.invSize,1/w,1/h)
      gl.uniform1f(post.scale,h*factor*.5)
      gl.drawArrays(gl.TRIANGLES,0,3)
      showMap(cam)
    }
    return {render,clear,upload}
  }
  window.CampusRenderer=Renderer
})()
