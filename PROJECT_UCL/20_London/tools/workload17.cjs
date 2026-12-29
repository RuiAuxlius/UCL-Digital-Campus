'use strict';
// Reuse the renderer's frustum, pixel-size threshold and indexed LOD rules.
// This computes submitted work, not GPU time or the number of visible pixels.
const fs=require('node:fs'), crypto=require('node:crypto'), z=require('node:zlib'), path=require('node:path'), assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..');
const site=path.join(base,'sections','rooms');
const test=process.argv.includes('--trial'),check=process.argv.includes('--check');
const at=path.join(base,'tmp','Rooms17');
const lib=test?path.join(at,'beam.js'):path.join(site,'echo.js');
const script=fs.readFileSync(lib,'utf8')+'\n'+fs.readFileSync(path.join(site,'travel.js'),'utf8');
const {photograph,testCorners,cull}=new Function(script+'\n return {photograph,testCorners,cull};')();
const digest=a=>crypto.createHash('sha256').update(a).digest('hex');
const sha=p=>digest(fs.readFileSync(p));
function summarize(file){
 let packet;
 {const str=fs.readFileSync(file,'utf8');packet=JSON.parse(str.slice(str.indexOf('=')+1,str.lastIndexOf(';')));}
 const data=z.inflateSync(Buffer.from(packet.z,'base64'));packet.z=null;
 assert.equal(digest(data),packet.sha256);
 let i=packet.colours*48;const parts=[];
 for(let [n,nh,nf,k,glass,limits,,uv] of packet.parts){
  let stride=12+uv*4,b=n<65535?2:4;
  i+=stride*n+((nh*b+3)&~3)+((nf*b+3)&~3);
  const m=new Float32Array(data.buffer,data.byteOffset+i,k*12),box=new Float32Array(6*k);
  for(let h=0;h<k;h++)testCorners(m,limits,h*12,box,h*6);
  i+=k*48;
  parts.push({nh,nf,k,glass,box,base:m,offset:0,target:new Float32Array(12*k),garden:packet.room==='Mezzanine'});
 }
 assert.equal(i,data.length);
 const result={};
 for(const [id,camera]of Object.entries(packet.views)){
  const [x,y]=camera.size,optic=photograph(camera,x,y);const records=[];
  for(const [fast,screen,density]of [[false,1440,true],[true,864,true],[true,864,false],[true,480,true]]){
   for(const p of parts)p.garden=density&&packet.room==='Mezzanine';
   const rows=cull(optic,parts,fast,Math.round(screen*y/Math.max(x,y)));
   let triangles=0,calls=0;
   for(const t of parts){
    if(t.close)calls++;if(t.far)calls++;
    triangles+=(t.close*t.nh+t.far*t.nf)/3;
   }
   records.push({rows,calls,triangles:Math.round(triangles)});
  }
  assert(records[0].triangles>=records[1].triangles&&records[2].triangles>=records[1].triangles);
  result[id]=records;
 }
 return {file:sha(file),source:packet.source,raw:data.length,bytes:fs.statSync(file).size,bounds:packet.box,readings:result};
}
const key=process.argv.find(t=>['Mezzanine','Windows','Circle','Panel'].includes(t))||'Mezzanine';
const file=path.join(site,'banks',key+'.js');
const input=test&&key==='Mezzanine'?path.join(at,'StreetExtension','banks',key+'.js'):file;
const outcome=summarize(input);
console.log(key,Math.round(outcome.bytes/1e5)/10,'MB. Columns still / walk / all distant plants during walk / compact.');
for(let [id,s]of Object.entries(outcome.readings))console.log(id,...s.map(a=>a.triangles));
const out=path.join(base,'tests','Rooms17','Submitted-'+key+(test?'-trial':'')+'.json');
const summary={program:sha(lib),optics:sha(path.join(site,'travel.js')),script:sha(__filename),...outcome};
if(check)assert.deepEqual(summary,JSON.parse(fs.readFileSync(out)));
else fs.writeFileSync(out,JSON.stringify(summary,null,1)+'\n');
