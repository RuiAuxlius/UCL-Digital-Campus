// Prepare thermal initial conditions at 14:00 UTC. Climatic day repeated six times,
// then run a seventh day and compare each half-hour with the eight native probes.
const {fabric,W,load}=require('./node.cjs'),assert=require('node:assert'),fs=require('node:fs'),path=require('node:path')
const {Skin,Flow}=load(['kernel','wind','sun','heat'],'Skin,Flow')
const run=process.argv[2]||'unmatched'
const g=fabric(run==='detail'),a=new Flow(g),base=run==='unmatched'
const mc=fs.readFileSync(path.join(W,(base?'west':run)+'.bin'))
a.reset(3.7,230,new Int16Array(mc.buffer,mc.byteOffset,mc.byteLength/2))
if(!base){
 const v=fs.readFileSync(path.join(W,run+'.mean'))
 a.flow.set(new Float32Array(v.buffer,v.byteOffset,v.byteLength/4))
}
const met={hour:0},therm=new Skin(g,a,met)
therm.reset()
const lines=['key,sample,minute_UTC,wind,sw,temperature,rear,front,storage,imbalance,sky,air_index,direct,pass']
const days=[],start=performance.now()
let prev=null,worst=0,raw=0,quantisation=0
function reading(t){
 for(const [key,[i]]of Object.entries(g.pins)){
  const s=therm.sample(i)
  lines.push([key,i,t,s.speed,s.sun,s.temp,s.q,s.front,s.storage,s.error,s.sky,s.airCell,s.direct,s.pass].join(','))
 }
}
function checkpoint(){
 const arr=new Int16Array(therm.T.length)
 for(let k=0;k<arr.length;k++){
  const q=Math.round(therm.T[k]*100)
  assert(q>-32767&&q<32767)
  arr[k]=q;quantisation=Math.max(quantisation,Math.abs(therm.T[k]-q*.01))
 }
 fs.writeFileSync(path.join(W,run+'.solar.bin'),Buffer.from(arr.buffer))
}
for(let day=1;day<=7;day++){
 if(day===7)reading(0)
 for(let m=10;m<=1440;m+=10){
  therm.met.hour=(m%1440)/60
  therm.solar()
  for(let i=0;i<5;i++){
   therm.integrate(120)
   if(day===7)for(let k=0;k<therm.n;k++){
    const e=therm.residual[k]
    worst=Math.max(worst,Math.abs(e))
    raw+=e*e
   }
  }
  if(day===7){
   if(!(m%30))reading(m)
   if(m===840)checkpoint()
  }
 }
 const t=therm.temp
 let max=0,rms=0
 if(prev){
  for(let i=0;i<t.length;i++){let d=Math.abs(t[i]-prev[i]);max=Math.max(max,d);rms+=d*d}
  days.push({day,max,rms:Math.sqrt(rms/t.length)})
 }
 prev=t.slice()
 console.log(day,((performance.now()-start)*.001).toFixed(2)+'s',days.at(-1))
}
assert(Number.isFinite(raw)&&worst<1e-6)
fs.writeFileSync(path.join(W,run+'.csv'),lines.join('\n')+'\n')
const info={days,temperatureSteps:7*144*5,dt_s:120,varianceCells:therm.n*720,
 worst,rms:Math.sqrt(raw/(therm.n*720)),quantisation,unknownAir:therm.location.reduce((n,j)=>n+(j<0),0)}
console.log('Final',info.worst,info.rms,info.quantisation,info.unknownAir)
fs.writeFileSync(path.join(W,run+'.spin.json'),JSON.stringify(info,null,1))
