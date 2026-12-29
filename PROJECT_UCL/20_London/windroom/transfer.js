// Transfer a live state to metres in Blender or any glTF 2.0 reader.
// Keep scalar samples separate from the colour preview. Geometry is clipped
// to the same enclosing planes, elevation test and 3D station atlas as WebGL.
function campusMoment(lab,cut){
 const {g,v,h}=lab,{mesh,groups,layer,band,camera}=cut
 const met=h.met,count=g.count
 const calc=lab.frame({airSteps:0,minutes:0,lines:band!==-2,test:false})
 const field=calc.tex,flow=calc.flow
 const round=x=>Math.round(x*1e6)/1e6
 const layers=['Daylight','Wind speed','Short wave','Surface temperature','Rear heat flux']
 const signature={scene:g.source,master_sha256:g.master,day:met.day,hourUTC:met.hour,year:2026,
  wind_from_deg:v.from,wind_ms_10m:v.speed,cloud_fraction:met.cloud,ambient_C:met.ext,
  room_C:met.room,soil_C:met.ground,flow_start_s:lab.base,flow_elapsed_s:v.frame*v.dt,
  heat_elapsed_s:h.elapsed,cell_m:v.dx,dt_s:v.dt,dt_heat_s:60,
  source_points:g.count,layer:layers[layer],stream_band:band,
  probe_A:lab.selected[0],probe_B:lab.selected[1]}
 const json={asset:{version:'2.0',generator:'PROJECT UCL / Weather Room',
    copyright:'© OpenStreetMap contributors (ODbL 1.0) · Contains public sector information licensed under the Open Government Licence v3.0 · Environment Agency'},
    scene:0,scenes:[{name:'University College London · '+layers[layer],nodes:[],extras:signature}],
    extras:{units:'metres, °C, m/s, W/m², seconds',axes:'Blender (x,y,z) to glTF (x,z,-y). _UX _UY _UZ use the original Blender axes.',
      key:'_STATION matches the 0-based index in the CSV and the Samples object. -1 means no measurement.',
      legend:'_T1 to _T8 run outside to inside. _REAR is positive toward room / soil. Missing wind is _SPEED = -1.',
      method:'D3Q19 TRT, 1.5 m grid, eight implicit control volumes. Coupling is one way. Synthetic weather, no site calibration.'},
    nodes:[],meshes:[],materials:[],cameras:[],accessors:[],bufferViews:[],buffers:[]}
 const parts=[],stats={source:0,clipped:0,triangles:0,flow:0,vertices:0,sampled:0,points:count}
 let size=0
 const push=(arr,v)=>arr.push(v)-1
 function block(arr,attr,ncols,bounds=false,norm=false){
  let view={buffer:0,byteOffset:size,byteLength:arr.byteLength,target:attr?34962:34963}
  const def={bufferView:push(json.bufferViews,view),type:['','SCALAR','VEC2','VEC3','VEC4'][ncols],
    componentType:arr instanceof Uint8Array?5121:arr instanceof Uint16Array?5123:5126,count:arr.length/ncols}
  if(norm)def.normalized=true
  if(bounds){
   const min=[1e10,1e10,1e10],max=[-1e10,-1e10,-1e10]
   for(let i=0;i<arr.length;i+=3)for(let j=0;j<3;j++){
    const a=arr[i+j]
    if(a<min[j])min[j]=a
    if(a>max[j])max[j]=a
   }
   def.min=min;def.max=max
  }
  parts.push(new Uint8Array(arr.buffer,arr.byteOffset,arr.byteLength))
  size+=arr.byteLength
  if(size%4){const pad=4-size%4;parts.push(new Uint8Array(pad));size+=pad}
  return push(json.accessors,def)
 }
 function node(value,parent){
  const index=push(json.nodes,value)
  if(parent==null)json.scenes[0].nodes.push(index)
  else json.nodes[parent].children.push(index)
  return index
 }
 function object(name,primitives,parent,extras){
  return node({name,mesh:push(json.meshes,{name,primitives}),extras},parent)
 }
 function material(name,emit=false){
  let a={name,doubleSided:true,pbrMetallicRoughness:{metallicFactor:0,roughnessFactor:.83}}
  if(emit){a.extensions={KHR_materials_unlit:{}};json.extensionsUsed=['KHR_materials_unlit']}
  return push(json.materials,a)
 }
 const main=material(layers[layer],layer>0),natural=material('Context · Bloomsbury'),air=flow&&flow.segments?material('Speed · 0 to 6 m/s',true):-1
 const sceneRoot=node({name:'01    Main Quadrangle   /   '+layers[layer],children:[],extras:signature})
 const vector=a=>[a[0],a[2],-a[1]]
 function basis(u,w,r,p){return [...vector(u),0,...vector(w),0,...vector(r),0,...vector(p),1]}
 if(camera){
  const {ratio,size,focus,yaw,pitch}=camera,sa=Math.sin(yaw),ca=Math.cos(yaw),sb=Math.sin(pitch),cb=Math.cos(pitch)
  const up=[sa*sb,ca*sb,cb],right=[ca,-sa,0],eye=[-sa*cb,-ca*cb,sb]
  const name='View · live orthographic'
  const cam=push(json.cameras,{name,type:'orthographic',orthographic:{xmag:ratio*size*.5,ymag:size*.5,znear:.05,zfar:512}})
  node({camera:cam,name,matrix:basis(right,up,eye,focus.map((x,i)=>x+180*eye[i]))})
 }
 function light(){
  const src=calc.sun,angle=Math.atan2(-src.x,-src.y),alt=Math.asin(Math.max(.03,Math.min(1,src.z)))
  const sa=Math.sin(angle),ca=Math.cos(angle),sb=Math.sin(alt),cb=Math.cos(alt)
  const direction=[-sa*cb,-ca*cb,sb]
  const power=src.z>0?2.8*Math.min(1,src.dni/720):0
  const lights=[{type:'directional',name:'Sun · direction at UTC',color:[1,.91,.78],intensity:power}]
  if(!json.extensionsUsed)json.extensionsUsed=[]
  json.extensionsUsed.push('KHR_lights_punctual')
  json.extensions={KHR_lights_punctual:{lights}}
  node({name:'Sun · illustrative intensity',extensions:{KHR_lights_punctual:{light:0}},
    matrix:basis([ca,-sa,0],[sa*sb,ca*sb,cb],direction,direction.map(x=>100*x))})
 }
 light()
 const stops=[null,[[0,45,123,220],[.29,48,232,224],[.63,249,245,191],[1,255,143,37]],
 [[0,31,60,88],[.42,190,85,70],[.78,251,161,61],[1,255,244,191]],
 [[0,74,102,201],[.31,40,181,184],[.56,242,232,157],[.8,244,124,57],[1,189,32,55]],
 [[0,24,132,209],[.5,224,230,212],[1,218,67,38]]]
 function tint(which,d){
  const t=minmax(which===1?d/6:which===2?d/900:which===3?(d-10)/40:.5+d/24,0,1)
  let a=stops[which],k=1
  while(t>a[k][0]&&k<a.length-1)k++
  const lo=a[k-1],hi=a[k],w=(t-lo[0])/(hi[0]-lo[0])
  const f=w*w*(3-2*w)
  return [1,2,3].map(i=>Math.round(255*(((lo[i]+(hi[i]-lo[i])*f)/255+.055)/1.055)**2.4))
 }
 const shades=new Array(count)
 for(let j=0;j<count;j++){
  const k=layer||3,val=field[j*4+k-1]
  shades[j]=(k===1&&val<0)?[58,73,79]:tint(k,val)
 }
 const pos=new Float32Array(65532*3),rgb=new Uint8Array(65532*4),zones=new Float32Array(65532)
 const faces=new Uint16Array(360000)
 let n=0,f=0,primitives=[],ids=new Map(),mat=main,decor=false
 const flush=()=>{
  if(!f)return
  const attributes={POSITION:block(pos.slice(0,n*3),true,3,true),COLOR_0:block(rgb.slice(0,n*4),true,4,false,true)}
  attributes[mat===air?'_SPEED':'_STATION']=block(zones.slice(0,n),true,1)
  primitives.push({attributes,material:mat,indices:block(faces.slice(0,f),false,1)})
  stats.vertices+=n;stats.triangles+=f/3
  if(mat===air)stats.flow+=f/3
  f=n=0;ids.clear()
 }
 function vertex(x,y,z,r,g,b,id){
  const i=n++
  pos[i*3]=x;pos[i*3+1]=z;pos[i*3+2]=-y
  zones[i]=id
  rgb[i*4]=r;rgb[i*4+1]=g;rgb[i*4+2]=b;rgb[i*4+3]=255
  return i
 }
 function entry(p,id){
  const key=p[6]>=0?p[6]*32768+id+1:[p[0],p[1],p[2]].map(x=>Math.round(x*1e7)).join('/')+'/'+id
  if(ids.has(key))return ids.get(key)
  let k
  if(layer&&id>=0)k=vertex(p[0],p[1],p[2],...shades[id],id)
  else if(layer&&!decor)k=vertex(p[0],p[1],p[2],54,65,69,id)
  else k=vertex(p[0],p[1],p[2],Math.round(p[3]),Math.round(p[4]),Math.round(p[5]),id)
  ids.set(key,k)
  return k
 }
 function send(poly,id){
  if(poly.length<3)return
  if(n+poly.length>65532||f+(poly.length-2)*3>faces.length)flush()
  const a=poly[0]
  for(let j=1;j<poly.length-1;j++){
   const b=poly[j],c=poly[j+1],x=b[0]-a[0],y=b[1]-a[1],z=b[2]-a[2]
   const u=c[0]-a[0],v=c[1]-a[1],w=c[2]-a[2]
   if((y*w-z*v)**2+(z*u-x*w)**2+(x*v-y*u)**2<1e-18)continue
   const i0=entry(a,id),i1=entry(b,id),i2=entry(c,id)
   if(i0===i1||i0===i2||i1===i2)continue
   faces[f++]=i0;faces[f++]=i1;faces[f++]=i2
   if(id>=0)stats.sampled++
  }
 }

 // Split by a plane, preserving the winding and vertex colour.
 function cutAt(a,axis,q){
  const lower=[],upper=[]
  let x=a[a.length-1],l=x[axis]-q
  for(let y of a){
   let d=y[axis]-q
   if(l*d<0){
    const p=new Array(7),f=l/(l-d)
    for(let j=0;j<6;j++)p[j]=x[j]+(y[j]-x[j])*f
    p[axis]=q;p[6]=-1
    lower.push(p);upper.push(p)
   }
   if(d<=0)lower.push(y)
   if(d>=0)upper.push(y)
   l=d;x=y
  }
  return [lower,upper]
 }
 function surface(poly,top,dim=0){
  if(poly.length<3)return
  // Divide the polygon into homogeneous texels, also for oblique walls.
  const L=top?2:3,dx=top?1:1.5
  // Large roofs can cover hundreds of inactive voxels. A negative search
  // avoids cutting the same uninstrumented face into hundreds of polygons.
  let left=Infinity,bottom=Infinity,z0=Infinity,right=-Infinity,upper=-Infinity,z1=-Infinity
  for(const a of poly){
   if(a[0]<left)left=a[0];if(a[0]>right)right=a[0]
   if(a[1]<bottom)bottom=a[1];if(a[1]>upper)upper=a[1]
   if(a[2]<z0)z0=a[2];if(a[2]>z1)z1=a[2]
  }
  if(top&&(right-left>.48||upper-bottom>.48)){
   let possible=false
   const x0=Math.floor(left)+60,x1=Math.floor(right)+60,y0=Math.floor(bottom)+96,y1=Math.floor(upper)+96
   for(let y=y0;y<=y1&&!possible;y++)for(let x=x0;x<=x1;x++){
    const z=g.points[(y*120+x)*9+2]
    if(z1>z-1.5&&z0<z+1.5){possible=true;break}
   }
   if(!possible){surface(poly,false);return}
  }else if(!top&&(right-left>.61||upper-bottom>.61||z1-z0>.61)){
   let possible=false
   const x0=Math.floor(left/1.5)+40,x1=Math.floor(right/1.5)+40,y0=Math.floor(bottom/1.5)+64,y1=Math.floor(upper/1.5)+64
   const a=Math.max(0,Math.floor(z0/1.5)),b=Math.min(23,Math.floor(z1/1.5))
   for(let l=a;l<=b&&!possible;l++)for(let y=y0;y<=y1&&!possible;y++)for(let x=x0;x<=x1;x++){
    if(g.lut[x+80*(y+96*l)]){possible=true;break}
   }
   if(!possible){send(poly,-1);return}
  }
  let middle=[0,0,0]
  for(let i=0;i<L;i++){
   let a=1e9,b=-1e9
   for(const p of poly){if(p[i]<a)a=p[i];if(p[i]>b)b=p[i]}
   middle[i]=(a+b)*.5
   if(i<dim)continue
   let m=(Math.floor(a/dx)+1),n=Math.ceil(b/dx)-1
   if(m<=n){
    const [u,w]=cutAt(poly,i,Math.floor((m+n)/2)*dx)
    surface(u,top,i);surface(w,top,i);return
   }
  }
  if(top){
   const j=60+Math.floor(middle[0])+120*(96+Math.floor(middle[1]))
   const z=g.points[j*9+2],lo=z-1.5,hi=z+1.5
   let a=1e9,b=-1e9
   for(let p of poly){if(p[2]<a)a=p[2];if(p[2]>b)b=p[2]}
   if(a>=hi||b<=lo){surface(poly,false);return}
   if(a<lo){const [u,w]=cutAt(poly,2,lo);surface(u,false);poly=w}
   if(b>hi){const [u,w]=cutAt(poly,2,hi);surface(w,false);poly=u}
   send(poly,j)
  }else{
   const x=Math.floor((middle[0]+60)/dx),y=Math.floor((middle[1]+96)/dx),z=Math.floor(middle[2]/dx)
   const id=z<0||z>=24?-1:g.lut[x+80*(y+96*z)]-1
   send(poly,id)
  }
 }
 const limits=[[0,-58.95,1],[0,58.95,0],[1,-79.45,1],[1,44.9,0],[2,-.30,1]]
 const groupsByName=new Map()
 const clipMask=p=>(p[0]< -58.95)|((p[0]>58.95)<<1)|((p[1]< -79.45)<<2)|((p[1]>44.9)<<3)|((p[2]<-.30)<<4)
 function triangle(a,b,c){
  stats.source++
  if(a[7]&b[7]&c[7])return
  let poly=[a,b,c]
  const bits=a[7]|b[7]|c[7]
  if(bits){
   stats.clipped++
   for(let i=0;i<limits.length;i++)if(bits&(1<<i)){
    const [axis,dist,index]=limits[i]
    poly=cutAt(poly,axis,dist)[index]
    if(poly.length<3)return
   }
  }
  if(decor){send(poly,-1);return}
  const x=b[0]-a[0],y=b[1]-a[1],z=b[2]-a[2],u=c[0]-a[0],v=c[1]-a[1],w=c[2]-a[2]
  const d=(x*v-y*u)**2,e=(y*w-z*v)**2+(z*u-x*w)**2
  if(d+e<1e-18)return
  surface(poly,d>.58*.58*(d+e))
 }
 let at=0
 for(const [key,n,k]of groups){
  const input=new Int16Array(mesh,at,n*4);at+=n*8
  const index=new Uint16Array(mesh,at,3*k);at+=k*6
  const pts=new Array(n)
  for(let i=0;i<n;i++){
   const j=i*4,c=input[j+3]&65535
   const a=pts[i]=[input[j]/256,input[j+1]/256,input[j+2]/256,
    ((c>>>11)&31)*255/31,((c>>>5)&63)*255/63,(c&31)*255/31,i,0]
   a[7]=clipMask(a)
  }
  decor=/(Leaves|Trunk|Hanging)$/.test(key)
  mat=decor?natural:main
  if(!groupsByName.has(key))groupsByName.set(key,[])
  primitives=groupsByName.get(key)
  for(let j=0;j<index.length;j+=3)triangle(pts[index[j]],pts[index[j+1]],pts[index[j+2]])
  flush()
 }
 if(at!==mesh.byteLength)throw Error('Truncated model')
 for(let [key,a]of groupsByName)if(a.length)object(key,a,sceneRoot)
 if(flow&&flow.segments){
  // Give each centre line a small triangular cross section so that curves
  // can be edited in software without a line renderer. A pointed tip faces
  // downstream on both halves of the integration.
  primitives=[];mat=air
  const d=flow.data
  for(let j=0;j<d.length;j+=10){
   if(n>65520||f>faces.length-32)flush()
   let a=j+(d[j+7]<d[j+3]?4:0),b=j+(a===j?4:0)
   let x=d[b]-d[a],y=d[b+1]-d[a+1],z=d[b+2]-d[a+2]
   const length=Math.hypot(x,y,z),l=Math.hypot(x,y)
   if(length<.001)continue
   x/=length;y/=length;z/=length
   const u=l<1.e-8?1:-y*length/l,v=l<1.e-8?0:x*length/l
   const U=-z*v,V=z*u,W=x*v-y*u
   const vel=d[j+8],shade=tint(1,vel),r=Math.min(length*.077,.018+vel*.0025),start=n
   for(let h=0;h<2;h++)for(let k=0;k<3;k++){
    const q=k*2*Math.PI/3,cs=Math.cos(q),sn=Math.sin(q)
    const s=h?.77*length:0,R=h?r:r*.61
    vertex(d[a]+s*x+R*(u*cs+U*sn),d[a+1]+s*y+R*(v*cs+V*sn),d[a+2]+s*z+R*W*sn,...shade,vel)
   }
   const tip=vertex(d[b],d[b+1],d[b+2],...shade,vel)
   for(let k=0;k<3;k++){
    const m=start+k,o=start+(k+1)%3
    faces.set([m,o,o+3,m,o+3,m+3,m+3,o+3,tip],f);f+=9
   }
   faces.set([start,start+2,start+1],f);f+=3
  }
  flush()
  if(primitives.length)object('02    Air   /   streamlines',primitives,null,{lines:flow.valid,midpoints:flow.segments,metres:round(flow.length)})
 }
 // Vertices are independent stations in physical coordinates. Custom glTF
 // attributes remain floats (not colours or values recovered from a palette).
 const points=new Float32Array(count*3),colours=new Uint8Array(count*4),table={}
 for(let key of ['STATION','MATERIAL','SKY','AIRCELL','SPEED','UX','UY','UZ','SW','DIRECT','HC','OUT_C','REAR','FRONT','T1','T2','T3','T4','T5','T6','T7','T8'])
   table['_'+key]=new Float32Array(count)
 const arrays=Object.values(table)
 for(let i=0;i<count;i++){
  const s=h.sample(i)
  const data=[i,s.material,s.sky,s.airCell,s.flow?s.speed:-1,...(s.flow||[0,0,0]),s.sun,s.direct,s.film,s.temp,s.q,s.front,...s.layers]
  if(data.length!==arrays.length||!data.every(Number.isFinite))throw Error('Non-finite measurement')
  for(let j=0;j<data.length;j++)arrays[j][i]=data[j]
  points.set(vector(s.xyz),i*3);colours.set(shades[i],i*4);colours[i*4+3]=255
 }
 const attrs={POSITION:block(points,true,3,true),COLOR_0:block(colours,true,4,false,true)}
 for(const [key,array]of Object.entries(table))attrs[key]=block(array,true,1)
 object('03    Samples   /   '+count+' sites',[{mode:0,attributes:attrs,material:main}],null,
  {count,top:g.horizontal,facades:count-g.horizontal,missing_speed:-1})
 for(let i=0;i<2;i++)node({name:'04    Probe '+(i?'B':'A')+'    /    '+calc.rows[i].j,
  translation:vector(calc.rows[i].xyz),extras:{index:calc.rows[i].j,temp_C:round(calc.rows[i].temp),rear_Wm2:round(calc.rows[i].q)}})
 json.buffers.push({byteLength:size})
 const header=new TextEncoder().encode(JSON.stringify(json)),jlen=(header.length+3)&~3
 const arr=new Uint8Array(28+jlen+size)
 const le=new DataView(arr.buffer),word=(offset,x)=>le.setUint32(offset,x,true)
 word(0,0x46546c67);word(4,2);word(8,arr.byteLength);word(12,jlen);word(16,0x4e4f534a)
 arr.fill(32,20,20+jlen);arr.set(header,20)
 word(20+jlen,size);word(24+jlen,0x004e4942)
 let ptr=28+jlen
 for(let part of parts){arr.set(part,ptr);ptr+=part.byteLength}
 if(ptr!==arr.byteLength)throw Error('File assembly')
 stats.bytes=ptr
 return {file:arr.buffer,stats,signature}
}
