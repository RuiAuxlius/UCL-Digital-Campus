'use strict';
/* Derive an index subset for the portable reader from seam-split GLBs.
   No changes to Blender, the reference GLBs or scene topology elsewhere.
   The two levels reuse source vertex positions and loop normals. */
const fs=require('node:fs'),assert=require('node:assert/strict');
const {MeshoptSimplifier:reducer}=require('../../tools/transcode/node_modules/meshoptimizer');
const [source,out]=process.argv.slice(2);
async function main(){
 await reducer.ready;
 const data=fs.readFileSync(source),size=data.readUInt32LE(12);
 const doc=JSON.parse(data.subarray(20,20+size).toString('utf8'));
 const offset=data.byteOffset+size+28;
 function attr(i){
  const q=doc.accessors[i],v=doc.bufferViews[q.bufferView];
  assert(!v.byteStride&&!q.sparse);
  const A=({5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[q.componentType];
  return new A(data.buffer,offset+(q.byteOffset||0)+(v.byteOffset||0),q.count*(q.type==='VEC3'?3:1))
 }
 const norms=new Float64Array(doc.meshes.length),number=new Int32Array(doc.meshes.length);
 // Upper bound for the largest singular value over all model instances.
 function visit(i,k){
  const p=doc.nodes[i];if(p.matrix){
   const m=p.matrix;
   k*=Math.max(...[0,4,8].map(j=>Math.hypot(m[j],m[j+1],m[j+2])));
  }
  if('mesh'in p){number[p.mesh]++;norms[p.mesh]=Math.max(norms[p.mesh],k)}
  for(const c of p.children||[])visit(c,k);
 }
 for(const i of doc.scenes[0].nodes)visit(i,1);
 const dest=fs.openSync(out,'w'),report=[0,0,0,0,0,0];
 let count=0;
 try{
 for(const [index,mesh] of doc.meshes.entries()){
  const copies=number[index],linear=norms[index];
  for(const p of mesh.primitives){
   const xyz=attr(p.attributes.POSITION),e=attr(p.indices);
   const large=copies>=10&&e.length>600;
   function selected(t,eps){
    if(e.length<96)return [e,0];
    const best=3*Math.max(12,Math.floor(e.length*t/3));
    if(best>=e.length)return [e,0];
    const [r,d]=reducer.simplify(e,xyz,3,best,eps/linear,['ErrorAbsolute']);
    return r.length>0 && r.length<e.length?[r,d*linear]:[e,0];
   }
   const [hi,u]=selected(large?.046:.237,large?.0022:.00185);
   let [low,v]=selected(large?.008:.056,large?.016:.017);
   if(low.length>hi.length){low=hi;v=u}
   assert(u<.002201&&v<.01701);
   const info=Buffer.allocUnsafe(16);
   info.writeUInt32LE(hi.length,0);info.writeUInt32LE(low.length,4);
   info.writeFloatLE(u,8);info.writeFloatLE(v,12);
   fs.writeSync(dest,info);
   for(const a of [hi,low])fs.writeSync(dest,new Uint32Array(a));
   let i=0;
   for(const a of [e,hi,low]){report[i]+=a.length/3;report[i+3]+=copies*a.length/3;i++}
   count++;
  }
 }
 }finally{fs.closeSync(dest)}
 console.log('Index alternatives',count,report);
}
main().catch(e=>{console.error(e);process.exitCode=1});
