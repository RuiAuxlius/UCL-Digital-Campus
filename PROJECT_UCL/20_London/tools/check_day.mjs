// Round-trip frame deltas through the browser reader and compare each data
// point to the full-precision Metal export. Requires local Node 22 or newer.
import {createHash} from 'node:crypto'
import {runInContext,createContext} from 'node:vm'
import {fileURLToPath} from 'node:url'
import {resolve,dirname} from 'node:path'
import {readFileSync,writeFileSync,openSync,readSync,closeSync} from 'node:fs'
import assert from 'node:assert/strict'
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..')
const here=resolve(root,'observatory')
const source=resolve(root,'climate/checks/day')
const hash=p=>createHash('sha256').update(p).digest('hex')
const load=(key,base=here)=>readFileSync(resolve(base,key))
const read=key=>load(key).toString('utf8')
const audit=JSON.parse(read('audit.json'))
const n=audit.domain.samples, canvas={}
let calls=0
let ctx
const doc={
 createElement:name=>({name}),
 body:{append:s=>{
  assert.equal(s.name,'script')
  const groups=s.src.match(/^snapshots\/(vertices|energy|t\d\d)\.js$/)
  assert(groups)
  const bin=load(s.src)
  assert.equal(hash(bin),audit.files[groups[1]].sha256)
  assert.equal(bin.length,audit.files[groups[1]].bytes)
  calls++
  runInContext(bin.toString(),ctx,{filename:s.src})
 }}
}
ctx=createContext({atob,Blob,Response,DecompressionStream,document:doc,console,
 matchMedia:()=>({matches:true}),globalThis:canvas},{codeGeneration:{strings:false,wasm:false}})
const sources=['day.js','render.js','study.js']
for(const key of sources){
 let src=read(key)
 if(key==='study.js'){
  assert(src.includes('launch().catch(reportError)'))
  src=src.split('launch().catch(reportError)')[0]
 }
 runInContext(src,ctx,{filename:key})
}
const result=await runInContext('(async()=>{'+
 'const [v,d]=await Promise.all([pull("vertices"),pull("energy"),hour(31),hour(30)]);'+
 'site=new Survey(v,d);let jobs=[];for(let j=48;j>=0;j--)jobs.push(hour(j));await Promise.all(jobs);'+
 'return {site,hours,sample,readValue,clockText,OBS}})()',ctx)
const {site,hours,sample,readValue,clockText,OBS}=result
assert.equal(calls,51)
assert.equal(site.n,n)
assert.deepEqual(JSON.parse(JSON.stringify(OBS)),audit.domain)
assert.equal(hash(load('stations.csv')),audit.station_data)
assert.equal(hash(site.g),OBS.sources['points.bin'])
assert.equal(clockText(48),'24:00')
assert.equal(clockText(31.5),'15:45')
const totals=load('dose.bin',source)
assert.equal(hash(totals),OBS.sources['dose.bin'])
let maxDose=0
for(let i=0;i<n;i++)maxDose=Math.max(maxDose,Math.abs(totals.readFloatLE(16*i)-site.v[2*i+1]))
assert(maxDose<.00501,maxDose)
const fd=openSync(resolve(source,'series.bin'),'r')
const sha=createHash('sha256')
const row=Buffer.allocUnsafe(n*6)
const peak=[0,0,0]
let traces=0
for(let t=0;t<49;t++){
 assert.equal(readSync(fd,row,0,row.length,null),row.length)
 sha.update(row)
 const a=hours[t]
 assert.equal(a.length,n)
 for(let i=0;i<n;i++){
  const k=6*i
  peak[0]=Math.max(peak[0],Math.abs(row.readInt16LE(k)*.01-readValue(a[i],0)))
  peak[1]=Math.max(peak[1],Math.abs(row.readUInt16LE(k+4)*.1-readValue(a[i],1)))
  peak[2]=Math.max(peak[2],Math.abs(row.readInt16LE(k+2)*.01-readValue(a[i],2)))
 }
 for(const r of Object.values(OBS.stations)){
  const g=site.station(r.i)
  assert.equal(g.material,r.material)
  assert(Math.abs(g.speed-r.speed_ms)<.00008)
  assert(Math.abs(sample(t,r.i,4)-r.dose[0])<.0051)
  if(t<48)for(let m=0;m<3;m++){
   const expected=(sample(t,r.i,m)+sample(t+1,r.i,m))*.5
   assert(Math.abs(expected-sample(t+.5,r.i,m))<.00001);traces++
  }
 }
}
closeSync(fd)
assert.equal(sha.digest('hex'),OBS.sources['series.bin'])
assert(peak[0]<=.050001&&peak[1]<=.50001&&peak[2]<=.050001,peak)
const report={id:OBS.source,samples:n,values:n*49*3,files:calls,interpolated:traces,
 maxAbsError:{C:peak[0],W_m2:peak[1],rear_W_m2:peak[2],dose_kWh_m2:maxDose},
 browser:Object.fromEntries(sources.map(key=>[key,hash(load(key))]))}
writeFileSync(resolve(root,'logs/solar_browser.json'),JSON.stringify(report,null,2)+'\n')
console.log(n,'positions and',report.values,'values verified',report.maxAbsError)
