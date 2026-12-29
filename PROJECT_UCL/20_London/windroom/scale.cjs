// Match the effective kinematic viscosity and integration period of the native solver.
// Record each trial, without changing, blending or subtracting native velocities.
const {fabric,W,load}=require('./node.cjs'),assert=require('node:assert'),fs=require('node:fs'),path=require('node:path')
const {Flow,Skin}=load(['kernel','wind','sun','heat'],'Flow,Skin')
const run=process.argv[2]||'matched',g=fabric(run==='detail'),a=new Flow(g)
const ref=JSON.parse(fs.readFileSync(path.join(__dirname,'../observatory/audit.json'))).domain
const cs=ref.wind_10m/.0315,nu=(.517-.5)*cs/3
a.relax=+process.argv[3]||.5+3*nu/(a.dx*a.units)
a.reset(ref.wind_10m,ref.wind_from)
const t=performance.now(),spin=Math.round(ref.wind_s/a.dt),stride=Math.round(128/cs/a.dt)
const therm=new Skin(g,a),stats=[],mean=new Float64Array(a.flow.length)
let count=0,minR=1,maxR=1,peak=0,squared=0
console.log('relaxation',a.relax,'inferred nu',a.units*a.dx*(a.relax-.5)/3,'target',nu,'steps',spin,stride)
for(let i=1;i<=spin;i++){
 a.step();const d=a.stats
 minR=Math.min(minR,d.minR);maxR=Math.max(maxR,d.maxR);peak=Math.max(peak,d.peak)
 if((spin-i)%stride===0&&(spin-i)<24*stride){
  count++;squared=0
  for(let k=0;k<mean.length;k++){
   const delta=a.flow[k]-mean[k]
   mean[k]+=delta/count;squared+=delta*delta
  }
 }
 if(i%420===0||i===spin){
  therm.air()
  const row={i,t:i*a.dt,elapsed:(performance.now()-t)*.001,...a.stats,probes:Object.values(g.pins).map(([j])=>therm.speed[j])}
  stats.push(row)
  console.log(i,row.elapsed.toFixed(1),row.peak.toFixed(2),row.minR.toFixed(3),row.maxR.toFixed(3),row.probes.map(v=>v.toFixed(2)).join(' '))
 }
}
const save=a.measures()
fs.writeFileSync(path.join(W,run+'.bin'),Buffer.from(save.buffer))
fs.writeFileSync(path.join(W,run+'.mean'),Buffer.from(Float32Array.from(mean).buffer))
a.flow.set(mean);therm.air()
const probes=Object.entries(g.pins).map(([k,[j]])=>[k,therm.speed[j]])
const info={run,cs,a_dx:a.dx,units:a.units,refNu:nu,nu:a.units*a.dx*(a.relax-.5)/3,tau:a.relax,
 dt:a.dt,inlet:a.speed,az:a.from,spin,stride,count,minR,maxR,peak,probes,stats,velocityRms:Math.sqrt(squared/g.air_cells)}
console.log('DONE',probes)
assert.equal(count,24)
fs.writeFileSync(path.join(W,run+'.flow.json'),JSON.stringify(info,null,1))
