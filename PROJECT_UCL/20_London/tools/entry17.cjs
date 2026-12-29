'use strict';
// Analytical tests for the transition into the WebGL scenes. Read the
// exact 144-byte Shot structure used by Metal, including tilted views.
const fs=require('node:fs'),zlib=require('node:zlib'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict'),nodePath=require('node:path');
const D=nodePath.resolve(__dirname,'..'),camp=nodePath.join(D,'viewer/build/UCL_016/bloomsbury'),book=nodePath.join(D,'sections/rooms');
const read=f=>fs.readFileSync(f),readJson=f=>JSON.parse(read(f));
const signature=d=>crypto.createHash('sha256').update(d).digest('hex');
const log={},bundle=f=>{const v=read(f);log[nodePath.relative(D,f)]=signature(v);return v;};
const settings=JSON.parse(bundle(nodePath.join(camp,'inside.json')));
const assets=JSON.parse(bundle(nodePath.join(D,'logs/Halls16/RoomModels.json')));
const set={Mezzanine:[99,100,1159],Windows:[95,119,1056,1122,1123],Circle:[114,115,1213,1215]};
const fscript=name=>bundle(nodePath.join(book,name)).toString();
const sandbox={window:{},console,Uint32Array,Uint8Array,Int16Array,ArrayBuffer};
const functions=['echo.js','travel.js','arrival.js'].map(fscript).join('\n')+'\nthis.F=Footpath;this.land=land17;this.here=here17;';
vm.runInNewContext(functions,sandbox);
for(let v of ['','here','here,1,2,3,0,0,1,0','here,0,1,2,x,0,0','here,1,2,3,0,0,0','here,4,5,6,1,0,NaN','here,123456,4,5,1,0,0','here,3,,0,0,0,1']){
 assert.equal(sandbox.here(v),null,v);
}
function get(key){
 const field=fscript('banks/'+key+'Field.js');
 const data=JSON.parse(field.slice(field.indexOf('=')+1,field.lastIndexOf(';')));
 const eyes=JSON.parse(bundle(nodePath.join(D,'../17_Exports/London/Workshop/Rooms',assets[key].file.replace(/\.glb$/,'.json')))).geometry.views;
 const walk=Uint8Array.from(zlib.inflateSync(Buffer.from(data.a,'base64')));
 return new sandbox.F({field:data,walk,views:eyes,frame:1});
}
const rooms=Object.fromEntries(Object.keys(set).map(key=>[key,get(key)]));
const direction=(dx,dy,dz)=>{const a=[dx,dy,dz],n=Math.hypot(...a);return a.map(v=>v/n);};
const eyeError=(x,y)=>x.reduce((s,u,i)=>s+(u-y[i])**2,0)**.5;
function transit(eye,vec){
 const stamp='here,'+eye.concat(vec).map(q=>q.toFixed(7)).join(',');
 const slot=sandbox.here(stamp);assert(slot);
 const path=rooms[slot.key],m=sandbox.land(path,slot.transfer);
 if(m.kind==='walk'){
  const z=path.floorAt(...path.foot);
  assert(z!==null&&Math.abs(z-path.foot[2])<1e-6);
  assert(Math.abs(path.pos[2]-path.foot[2]-1.575)<1e-5);
  assert(m.dx<=.621&&Math.abs(m.dz)<.721);
  const v=path.view(1280,800,.91);
  const aim=eyeError(v.forward,vec);
  if(Math.abs(vec[2])<.994)assert(aim<.000001,aim);
  assert(aim<.1);
 }else assert(path.kind==='camera'&&Object.hasOwn(path.views,m.id));
 return [slot,m,stamp];
}
function track(n,venue){
 const walk=settings.walks.find(q=>q.id===n);
 const buf=bundle(nodePath.join(camp,walk.file)),raw=new Float32Array(Uint8Array.from(buf).buffer);
 assert.equal(raw.length,walk.frames*36);
 const count={id:n,frames:walk.frames,local:0,matched:0,xy:0,showCamera:0,lowered:0,maxShift:0,maxHeight:0};
 let pick=null;
 for(let i=0;i<walk.frames;i++){
  const p=raw.subarray(36*i,36*i+36),e=Array.from(p.slice(32,35));
  const w=p[27]*.016+p[31],axis=[0,1,2].map(j=>(p[24+j]*.016+p[28+j])/w-e[j]);
  const dir=direction(...axis),[slot,m,token]=transit(e,dir);
  if(slot.key!==venue||slot.transfer.range>.37)continue;
  count.local++;
  if(m.kind==='walk'){
   count.matched++;count.xy+=Number(m.dx<.001);count.maxShift=Math.max(count.maxShift,m.dx);
   count.maxHeight=Math.max(count.maxHeight,Math.abs(m.dz));count.lowered+=Number(Math.abs(m.dz)>.2);
   if(!pick||m.dx+Math.abs(m.dz)<pick.error)pick={frame:i+1,error:m.dx+Math.abs(m.dz),token};
  }else count.showCamera++;
 }
 return {...count,pick};
}

const tests={};
for(const [key,ids]of Object.entries(set)){
 const room=rooms[key];let stops=0,eligible=0,walks=0;
 for(const row of room.routes){
  for(const v of row.pos){
   const eye=[v[0],v[1],v[2]+1.575];
   const [slot,m]=transit(eye,[0,1,0]);stops++;
   if(slot.key===key&&slot.transfer.range<.37){eligible++;walks+=Number(m.kind==='walk');}
  }
 }
 const routes=ids.map(n=>track(n,key));
 const sum=k=>routes.reduce((s,q)=>s+q[k],0);
 tests[key]={stops,eligible,walks,routes};
 console.log(key,'reverse',walks,eligible,stops,'16-to-17',sum('matched'),'/',sum('local'),routes.map(r=>r.id+' '+r.matched+'/'+r.local).join(' '));
 assert.equal(eligible,walks);assert.equal(stops,walks);
 assert(sum('matched')>100);
}
const f=nodePath.join(D,'logs/Halls16/Passage17.json');
const result={source:settings.sha256,script:signature(read(__filename)),tests,log};
if(process.argv.includes('--check'))assert.deepEqual(readJson(f),result);
else fs.writeFileSync(f,JSON.stringify(result,null,1)+'\n');
