// Deterministic export and independent round-trip diagnostics, without DOM or WebGL.
const {W,fabric,load}=require('./node.cjs')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto'),zlib=require('node:zlib')
const {Laboratory,campusMoment}=load(['kernel','wind','sun','heat','stream','live','transfer'],'Laboratory,campusMoment')
const read=f=>fs.readFileSync(path.join(W,f))
function bytes(b){return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
const g=fabric(true)
const air=JSON.parse(read('detail.flow.json'))
g.tau=air.tau;g.base_s=air.spin*air.dt
const lab=new Laboratory(g,bytes(read('grid.bin')),bytes(read('detail.flags')),bytes(read('detail.bin')),bytes(read('detail.solar.bin')))
const geo=JSON.parse(read('chamber.js').toString().split(/=(.*)/s)[1].trim().replace(/;$/,''))
const mesh=bytes(zlib.inflateSync(Buffer.from(geo.data,'base64')))
const camera={focus:[0,-20.2,9.8],yaw:-.32,pitch:.544,size:100,ratio:1.64}
const layer=+process.argv[2],band=Number(process.argv[3]??-1)
assert(0<=layer&&layer<=4)
const options={mesh,groups:geo.groups,camera,layer,band}
if(process.argv.includes('--change')){
 lab.frame({airSteps:8,minutes:3,set:{sky:{day:205,hour:11.2,cloud:.12,ext:22.4},air:{speed:5.4,from:172}}})
}
const start=performance.now(),dump=campusMoment(lab,options),file=Buffer.from(dump.file)
const dest=path.join(W,'moment'+layer+'.glb')
console.log('built',dump.stats,'s',(performance.now()-start)*.001,'rss',process.memoryUsage().rss/1048576)
fs.writeFileSync(dest,file)
assert.equal(file.readUInt32LE(8),file.byteLength);assert.equal(file.readUInt32LE(4),2)
const n=file.readUInt32LE(12),doc=JSON.parse(file.toString('utf8',20,20+n)),base=28+n
const sha=crypto.createHash('sha256').update(file).digest('hex')
function access(i){
 const a=doc.accessors[i],idx=doc.bufferViews[a.bufferView],ctor={5126:Float32Array,5123:Uint16Array,5121:Uint8Array}[a.componentType]
 return new ctor(file.buffer,file.byteOffset+base+idx.byteOffset,idx.byteLength/ctor.BYTES_PER_ELEMENT)
}
const sc=doc.nodes.find(x=>x.name.startsWith('03    Samples')),fields=doc.meshes[sc.mesh].primitives[0]
const ptr=Object.fromEntries(Object.entries(fields.attributes).map(([k,v])=>[k,access(v)]))
let err=0,missing=0
for(let i=0;i<g.count;i++){
 assert.equal(ptr._STATION[i],i)
 const s=lab.h.sample(i)
 const check=(a,b)=>{const e=Math.abs(a-b);assert(e<.00011);err=Math.max(err,e)}
 check(s.xyz[0],ptr.POSITION[i*3]);check(s.xyz[1],-ptr.POSITION[i*3+2]);check(s.xyz[2],ptr.POSITION[i*3+1])
 check(s.temp,ptr._OUT_C[i]);check(s.sun,ptr._SW[i]);check(s.q,ptr._REAR[i]);check(s.front,ptr._FRONT[i])
 if(!s.flow){missing++;assert.equal(ptr._SPEED[i],-1)}
 else{
  check(s.speed,ptr._SPEED[i]);check(s.flow[0],ptr._UX[i]);check(s.flow[1],ptr._UY[i]);check(s.flow[2],ptr._UZ[i])
 }
 for(let j=0;j<8;j++)check(s.layers[j],ptr['_T'+(j+1)][i])
}
let seen=0,cross=0,wrong=0,wrongArea=0,totalArea=0,repeated=0,zero=0,labels=new Set()
const lower=[1000,1000,1000],upper=lower.map(x=>-x)
for(const m of doc.meshes)for(const p of m.primitives){
 if(p.mode===0)continue
 const triangles=access(p.indices),vertices=access(p.attributes.POSITION),b=vertices.length/3
 const id=p.attributes._STATION!=null?access(p.attributes._STATION):null
 const colors=access(p.attributes.COLOR_0)
 assert.equal(colors.length,4*b)
 for(let k=0;k<b;k++)for(let j=0;j<3;j++){
  const d=vertices[k*3+j];assert(Number.isFinite(d))
  if(d<lower[j])lower[j]=d
  if(d>upper[j])upper[j]=d
 }
 for(let k=0;k<triangles.length;k+=3){
  const i=triangles[k],j=triangles[k+1],h=triangles[k+2]
  assert(i<b&&j<b&&h<b)
  if(i===j||j===h||h===i)repeated++
  const x=vertices[3*j]-vertices[3*i],y=vertices[3*j+1]-vertices[3*i+1],z=vertices[3*j+2]-vertices[3*i+2]
  const X=vertices[3*h]-vertices[3*i],Y=vertices[3*h+1]-vertices[3*i+1],Z=vertices[3*h+2]-vertices[3*i+2]
  if((y*Z-z*Y)**2+(z*X-x*Z)**2+(x*Y-y*X)**2<1.e-20)zero++
  seen++
  if(id&&!/(Leaves|Hanging|Trunk)$/.test(m.name)){
   // Compute the mapping again using the final coordinates in the file.
   const cx=vertices[i*3]+(x+X)/3,cy=-vertices[i*3+2]-(z+Z)/3,cz=vertices[i*3+1]+(y+Y)/3
   const normalSq=(z*X-x*Z)**2,total=normalSq+(y*Z-z*Y)**2+(x*Y-y*X)**2
   const w=Math.floor(cx+60)+120*Math.floor(cy+96),l=Math.floor(cz/1.5)
   let address=(normalSq>.58*.58*total&&Math.abs(cz-g.points[9*w+2])<1.5)?w:(l>=0&&l<24?g.lut[Math.floor((cx+60)/1.5)+80*(Math.floor((cy+96)/1.5)+l*96)]-1:-1)
   if(address!==id[i]){wrong++;wrongArea+=.5*Math.sqrt(total)}
   totalArea+=.5*Math.sqrt(total)
  }
  if(id&&id[i]!==-1){
   labels.add(id[i])
   assert(id[i]>=0&&id[i]<g.count)
   if(!(id[j]===id[i]&&id[h]===id[i]))cross++
   if(layer){
    const c=id[i]*4
    for(let l=0;l<3;l++)
     assert(Math.abs(colors[i*4+l]-ptr.COLOR_0[c+l])<1)
   }
  }
 }
}
assert.equal(seen,dump.stats.triangles)
assert.equal(cross+repeated,0)
assert.equal(dump.stats.source,geo.triangles)
assert(labels.size>10000)
const report={...dump.stats,sha256:sha,signature:dump.signature,bounds:[lower,upper],linked_samples:labels.size,missing,err,cross,repeated,zero,wrong,wrongArea,totalArea}
console.log('reproject',wrong,'wrong by area',wrongArea,totalArea)
assert(wrongArea/totalArea<.000001)
console.log('unique surface references',report.linked_samples,'zero area',zero,'max raw round-trip error',err,'bounds',lower,upper)
fs.writeFileSync(path.join(W,'moment'+layer+'.json'),JSON.stringify(report,null,1)+'\n')

