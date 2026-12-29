/* Local coordinates in metres. Read the same glTF that is handed to modellers.
   The first transform is the real survey anchor and is stored in the file. */
'use strict';
window.Lane=(()=>{
 const {add,sub,dot,unit,cross,scale}=BT
 const bin=(a)=>{const b=atob(a),r=new Uint8Array(b.length);for(let i=0;i<r.length;i++)r[i]=b.charCodeAt(i);return r.buffer}
 const srgb=x=>Math.round(255*(x<.0031308?12.92*x:1.055*x**(1/2.4)-.055))
 function street(meta){
  const glb=bin(meta.GLB),view=new DataView(glb)
  if(view.getUint32(0,true)!==0x46546c67||view.getUint32(4,true)!==2||view.getUint32(8,true)!==glb.byteLength)throw Error('失效的模型文件')
  const n=view.getUint32(12,true),doc=JSON.parse(new TextDecoder().decode(new Uint8Array(glb,20,n)))
  const all=meta.meshTriangles+meta.adjacent+meta.lamp+meta.district,street0=meta.meshTriangles,lamp0=street0+meta.adjacent,city0=lamp0+meta.lamp
  const coords=new Float32Array(all*9),ink=new Uint8Array(all*4),ids=new Uint16Array(all)
  const groups=[],mats=doc.materials.map(a=>a.name.split(' • ').pop())
  const names=doc.meshes.map(a=>({group:a.extras.group,m:a.extras.finish,name:a.name.split(' • ')[0]}))
  function accessor(i){
   const a=doc.accessors[i],k=doc.bufferViews[a.bufferView]
   const type=({5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType]
   if(!type||k.byteStride||a.sparse)throw Error('不支持的网格布局')
   return new type(glb,28+n+k.byteOffset+(a.byteOffset||0),a.count*(a.type==='VEC3'?3:1))
  }
  function style(m){
   if(m==='lamp')return 7
   if(/^gl[0-9]/.test(m))return 4
   if(['brick','brk2','brk3','brk4','clay','pink','blue','glazed'].includes(m))return 1
   if(['iron','graphite','bronze','gilt','lead'].includes(m))return 3
   if(['mahogany','mahogany2','paint','cedar','cut'].includes(m))return 5
   return 2
  }
  let offset=0
  function expand(id,x=0,y=0,z=0,yaw=0,sx=1,sy=1,sz=1){
   const node=doc.nodes[id]
   if(node.translation&&id!==0){
    const [a,c,b]=node.translation,m=Math.cos(yaw),s=Math.sin(yaw)
    x+=a*sx*m+b*sy*s;y+=a*sx*s-b*sy*m;z+=sz*c
    yaw+=2*Math.atan2(node.rotation[1],node.rotation[3]);sx*=node.scale[0];sy*=node.scale[2];sz*=node.scale[1]
   }
   if(node.mesh!==undefined){
    const p=doc.meshes[node.mesh].primitives[0],f=accessor(p.indices),a=accessor(p.attributes.POSITION),mat=doc.materials[p.material]
    const c=mat.pbrMetallicRoughness.baseColorFactor.slice(0,3).map(srgb),k=style(mats[p.material])
    const h=Math.cos(yaw),s=Math.sin(yaw)
    for(let i=0;i<f.length;i+=3,offset++){
     for(let j=0;j<3;j++){
      let v=f[i+j]*3,l=offset*9+j*3
      coords[l]=x+sx*h*a[v]+sy*s*a[v+2]
      coords[l+1]=y+sx*s*a[v]-sy*h*a[v+2]
      coords[l+2]=z+sz*a[v+1]
     }
     ink[4*offset]=c[0];ink[4*offset+1]=c[1];ink[4*offset+2]=c[2];ink[4*offset+3]=k
     ids[offset]=node.mesh
    }
   }
   for(const i of node.children||[])expand(i,x,y,z,yaw,sx,sy,sz)
  }
  expand(0)
  if(offset!==meta.meshTriangles)throw Error('三角面数不一致')
  const copy=(src,start,size)=>{let raw=new Int16Array(bin(src));for(let j=0;j<raw.length;j++)coords[9*start+j]=raw[j]/size}
  copy(meta.LANE,street0,512);copy(meta.MASS,city0,128)
  const C=new Uint8Array(bin(meta.COLOR))
  for(let j=0;j<city0-street0;j++){
   let k=(j+street0)*4
   ink[k]=C[j*3];ink[k+1]=C[j*3+1];ink[k+2]=C[j*3+2];ink[k+3]=0
  }
  return {coords,ink,ids,names,glb,street0,lamp0,city0,all,meta}
 }
 // Bounding volume hierarchy on the exact same triangles as the GPU draw.
 // District boxes enter shadow rays only. Local picks hit the foreground by default.
 function rays(scene){
  const {coords:P,street0,lamp0,city0,all}=scene
  const A=new Float32Array(all*3),order=new Uint32Array(all)
  for(let i=0;i<all;i++){
   order[i]=i
   for(let j=0;j<3;j++){let f=i*9+j;A[3*i+j]=(P[f]+P[f+3]+P[f+6])/3}
  }
  const nodes=[]
  function tree(a,b,depth=0){
   let minX=1e5,minY=1e5,minZ=1e5,maxX=-1e5,maxY=-1e5,maxZ=-1e5
   for(let i=a;i<b;i++){
    const id=order[i]*9
    for(let j=id;j<id+9;j+=3){
     minX=Math.min(minX,P[j]);minY=Math.min(minY,P[j+1]);minZ=Math.min(minZ,P[j+2])
     maxX=Math.max(maxX,P[j]);maxY=Math.max(maxY,P[j+1]);maxZ=Math.max(maxZ,P[j+2])
    }
   }
   const nr=nodes.length,part={minX,minY,minZ,maxX,maxY,maxZ,a,b,after:0}
   nodes.push(part)
   if(b-a>10&&depth<31){
    let x=maxX-minX,y=maxY-minY,z=maxZ-minZ
    const axis=(x>=y&&x>=z)?0:y>z?1:2
    const arg=(axis===0?minX+maxX:axis===1?minY+maxY:minZ+maxZ)*.5
    let i=a,j=b-1
    while(i<=j){
     if(A[order[i]*3+axis]<arg)i++
     else{let k=order[i];order[i]=order[j];order[j]=k;j--}
    }
    if(i-a<.055*(b-a)||b-i<.055*(b-a))i=(a+b)>>1
    tree(a,i,depth+1);tree(i,b,depth+1);part.b=-1
   }
   part.after=nodes.length;return nr
  }
  tree(0,street0);const startContext=nodes.length;tree(street0,lamp0);const lampStart=nodes.length;tree(lamp0,city0);const cityStart=nodes.length;tree(city0,all)
  function ray(o,d,mode='sun',showLamp=false){
   const X=o[0],Y=o[1],Z=o[2],u=d[0],v=d[1],w=d[2],U=1/(u||1e-15),V=1/(v||1e-15),W=1/(w||1e-15)
   const test=mode==='sun'||mode==='ground'
   let distance=mode==='ground'?Math.max(0,Math.min(320,(.065-Z)/w)):320,face=-1,stop=test?nodes.length:mode==='pick'?startContext:cityStart
   for(let n=0;n<stop;){
    if(n===lampStart&&!showLamp){n=cityStart;continue}
    const a=nodes[n]
    let l=(a.minX-X)*U,r=(a.maxX-X)*U,b=(a.minY-Y)*V,t=(a.maxY-Y)*V,c=(a.minZ-Z)*W,f=(a.maxZ-Z)*W
    if(Math.max(0,Math.min(l,r),Math.min(b,t),Math.min(c,f))>Math.min(distance,Math.max(l,r),Math.max(b,t),Math.max(c,f))+1e-8){n=a.after;continue}
    n++
    for(let j=a.a;j<a.b;j++){
     const id=order[j],i=id*9,ax=P[i],ay=P[i+1],az=P[i+2]
     const dx=P[i+3]-ax,dy=P[i+4]-ay,dz=P[i+5]-az,ex=P[i+6]-ax,ey=P[i+7]-ay,ez=P[i+8]-az
     const hx=v*ez-w*ey,hy=w*ex-u*ez,hz=u*ey-v*ex,det=dx*hx+dy*hy+dz*hz
     if(Math.abs(det)<1e-10)continue
     const ix=X-ax,iy=Y-ay,iz=Z-az,mu=(ix*hx+iy*hy+iz*hz)/det
     if(mu<-1e-7||mu>1.0000001)continue
     const qx=iy*dz-iz*dy,qy=iz*dx-ix*dz,qz=ix*dy-iy*dx,nu=(u*qx+v*qy+w*qz)/det
     if(nu<-1e-7||mu+nu>1.0000001)continue
     const travel=(ex*qx+ey*qy+ez*qz)/det
     if(travel>0.00012&&travel<distance){
      if(test)return true
      distance=travel;face=id
     }
    }
   }
   if(face<0)return null
   const pt=add(o,scale(d,distance)),k=face*9
   let n=unit(cross(sub(P.subarray(k+3,k+6),P.subarray(k,k+3)),sub(P.subarray(k+6,k+9),P.subarray(k,k+3))))
   if(dot(n,d)>0)n=scale(n,-1)
   return {face,distance,pt,n,kind:scene.ink[face*4+3],info:face<street0?scene.names[scene.ids[face]]:null}
  }
  return {ray,boxes:nodes.length}
 }
 return {street,rays}
})();
