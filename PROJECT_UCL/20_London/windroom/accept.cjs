// Run the solver that is actually embedded in the HTML, using local payloads.
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm'),zlib=require('node:zlib'),crypto=require('node:crypto'),path=require('node:path')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8')
const sha=s=>crypto.createHash('sha256').update(s).digest('hex')
const html=read('index.html'),ledger=JSON.parse(read('sources.json'))
assert.equal(sha(html),ledger.sha)
const ids=[...html.matchAll(/[\s]id="([^"]+)"/g)].map(a=>a[1])
assert.equal(new Set(ids).size,ids.length)
const blocks=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(a=>a[1])
const data=blocks[1],raw=blocks[0]
assert.equal(sha(raw),ledger.worker)
const ctx={window:{}}
vm.runInNewContext(data+'\n;window.data={SITE,PAYLOAD}',ctx)
const {SITE,PAYLOAD}=ctx.window.data
assert(!/https?:\/\//.test(data))
const C=vm.runInThisContext('(()=>{'+raw.slice(0,raw.lastIndexOf('boot();'))+'\nreturn Laboratory})()')
const unzip=s=>zlib.inflateSync(Buffer.from(s,'base64'))
const asBuffer=key=>{
 const bytes=unzip(PAYLOAD[key])
 assert.equal(sha(bytes),ledger.raw[key].sha256)
 return bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength)
}
const geo=ctx.window.AirBuildings,mesh=unzip(geo.data)
assert.equal(sha(mesh),ledger.mesh.sha256)
let pos=0,tri=0
for(const [id,n,k]of geo.groups){
 pos+=n*8
 for(let i=0;i<k*3;i++)assert(mesh.readUInt16LE(pos+i*2)<n)
 pos+=k*6;tri+=k
}
assert.equal(mesh.length,pos);assert.equal(tri,geo.triangles)
const s=new C(SITE,asBuffer('site'),PAYLOAD.flags?asBuffer('flags'):null,asBuffer('restart'),asBuffer('temp'))
const results={html:sha(html),triangles:tri,air:[],streams:[],heat:null}
function air(r,label){
 const {peak,minR,maxR}=r.laminar
 assert(peak<39&&minR>.68&&maxR<1.32)
 assert.equal(r.tex.length,4*256*Math.ceil(SITE.count/256))
 assert(r.tex.every(Number.isFinite))
 const dt=s.v.dt,nu=s.v.units*s.v.dx*(s.v.relax-.5)/3
 assert(Math.abs(dt*s.v.frame-r.airTime)<1e-8)
 results.air.push({label,seconds:r.airTime,dt,nu,peak,minR,maxR})
}
function lines(r,view){
 let {valid,segments,miss,data,length}=r.flow
 assert.equal(miss,0);assert(segments>50&&valid>20);assert(data.every(Number.isFinite))
 assert.equal(segments*10,data.length)
 results.streams.push({view,valid,segments,checkLocations:31*segments,miss,length})
}
let r=s.frame({airSteps:0,minutes:0,lines:true,test:true})
const start=r.rows.map(x=>x.temp)
assert(start[0]-start[1]>8)
lines(r,'all')
for(const band of [0,1,2]){
 r=s.frame({set:{band},airSteps:4,minutes:1,lines:true,test:true})
 lines(r,band)
}
air(r,'baseline')
const preset=s.frame({set:{reset:true},airSteps:0,minutes:0})
assert.deepEqual(preset.rows.map(x=>x.temp),start)
const hot=s.frame({airSteps:1,minutes:60,follow:false})
assert.equal(hot.met.hour,14)
assert.equal(hot.thermalTime,3600)
assert(hot.history.length===60)
const err=Math.max(...hot.history.flatMap(t=>t.values.map(v=>Math.abs(v.error))))
assert(err<1e-6)
const diff=hot.rows.map((x,i)=>x.temp-start[i])
results.heat={start,diff,err}
r=s.frame({set:{sky:{day:173,hour:23+59/60,cloud:.8,ext:13.5}},airSteps:0,minutes:1})
assert.equal(r.met.day,174);assert.equal(r.met.hour,0);assert.equal(r.rows[0].sun,0)
r=s.frame({set:{air:{speed:0,from:0}},airSteps:4,minutes:1})
assert.equal(r.laminar.peak,0)
for(const from of [5,45,90,135,181,225,270,315]){
 r=s.frame({set:{air:{speed:7,from}},airSteps:52,minutes:0})
 air(r,'from '+from)
}
const text=JSON.stringify(results,null,1)+'\n'
if(process.argv.includes('--check'))assert.equal(read('validation.json'),text)
else fs.writeFileSync(path.join(__dirname,'validation.json'),text)
console.log(results.streams,results.heat,results.air.length)
