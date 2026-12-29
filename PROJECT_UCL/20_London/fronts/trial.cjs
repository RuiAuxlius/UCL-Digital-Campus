/* Repeatable CLI tests for the offline interactive. Run from 20_London. */
'use strict'
const fs=require('fs'),path=require('path'),crypto=require('crypto'),assert=require('assert/strict')
global.window=global
for(let k of ['../stage/vectors.js','./74.b64.js','./optics.js','./thermal.js'])require(k)
const cfg=Bricks.climate,site=Lane.street(STREET),{ray,boxes}=Lane.rays(site)
assert.equal(crypto.createHash('sha256').update(Buffer.from(site.glb)).digest('hex'),STREET.sha256)
const yaw=STREET.yaw,stations=[
 [18.267,11.87,'between dining room sashes'],[3.793,8.988,'by the sitting room bow'],[8.677,2.094,'entrance, left pier'],[11.213,6.91,'entrance frieze'],[2.73,18.567,'upper glass'],[11.217,2.01,'oak leaves'],[.948,4.336,'University St return'],[11.17,4.463,'barrel']
]
const stats={sha256:STREET.sha256,boxes,counts:[site.street0,site.lamp0,site.city0,site.all],stations:[],controls:{}}
for(let [x,z,where]of stations){
 const p=ray([x,-9,z],[0,1,0],'pick')
 assert(p,where);assert(Math.abs(p.pt[0]-x)<.00001&&Math.abs(p.pt[2]-z)<.00001)
 const s=Bricks.visibility(p,ray,false)
 const C=Bricks.solve(s,cfg,yaw),row=k=>C.rows[k*12]
 const field={where,point:p.pt,kind:p.kind,component:p.info.group,material:p.info.m,sky:s.sv,street:s.gv,hours:C.hours,kWh_m2:C.energy,cycle:C.cycles,periodic_K:C.drift,residual_Wm2:C.maxError,t_peak_C:C.peak('skin').skin,q_peak_Wm2:C.peak('q').q,peak_hours:['sw','skin','q'].map(k=>C.peak(k).hour)}
 console.log(where,p.kind,p.info.name,p.info.m,p.pt[1].toFixed(3),s.sv.toFixed(3),C.energy.toFixed(3),field.peak_hours.map(x=>x.toFixed(2)))
 assert(C.maxError<1.e-7 && C.drift<=2.e-6)
 assert(C.rows.length===288)
 assert(!row(0).sw&&row(13).sky>=0)
 for(const m of C.rows)assert(Math.abs(m.direct+m.sky+m.bounced-m.sw)<1.e-5)
 if((p.kind===1||p.kind===2)&&stats.stations.length<4){
  const fine=Bricks.solve(s,cfg,yaw,1,4),rms=(k)=>Math.sqrt(C.rows.reduce((a,b,j)=>a+(b[k]-fine.rows[5*j][k])**2,0)/288)
  field.refinement={fine_kWh_m2:fine.energy,skin_RMS_K:rms('skin'),inner_flux_RMS_Wm2:rms('q')}
 }
 stats.stations.push(field)
}
const law=Bricks.assembly(1,.078,2)
function steady(u=17,w=28,S=0){
 let options={...cfg,air:u,inside:w},a=Bricks.model(law,300,options,0)
 const exact=(u+S*law.alpha/a.hz-w)/(law.R.reduce((p,q)=>p+q,0)+1/a.hz+1/law.hi)
 let T=new Float64Array(16).fill(u),r
 for(let j=0;j<8192;j++)r=a.advance(T,S)
 assert(Math.abs(r.q-exact)<1e-8&&Math.abs(r.incoming-r.q)<1e-8)
 return {exact,inside:r.q,incoming:r.incoming,skin:r.skin}
}
stats.controls={equal:steady(21,21),gain:steady(25,19,760),loss:steady(3,21)}
let u=Bricks.solar(cfg,12,yaw),v=Bricks.solar({...cfg,date:'2026-12-21'},12,yaw)
assert(Math.abs(u.alt-61.93)<.2&&Math.abs(v.alt-15.04)<.2)
stats.controls.summer=u;stats.controls.winter=v
// Independent triangle loop cross-checks BVH ray hits and instancing.
function reference(o,d,count){
 let best=1e5
 const arr=site.coords
 for(let i=0;i<count*9;i+=9){
  const a=arr.subarray(i,i+3),b=arr.subarray(i+3,i+6),c=arr.subarray(i+6,i+9)
  const e1=BT.sub(b,a),e2=BT.sub(c,a),n=BT.cross(e1,e2),co=BT.dot(d,n)
  if(Math.abs(co)<1e-10)continue
  const t=BT.dot(BT.sub(a,o),n)/co
  if(t<.00012||t>=best)continue
  const p=BT.add(o,BT.scale(d,t)),q=BT.sub(p,a)
  let u=BT.dot(BT.cross(q,e2),n)/BT.dot(n,n),v=BT.dot(BT.cross(e1,q),n)/BT.dot(n,n)
  if(u>=-1e-7&&v>=-1e-7&&u+v<=1.0000001)best=t
 }
 return best
}
let rays=0
for(let i=1;i<=14;i++){
 const o=[i*1.315+.82,-8.31,(i*11.191)%17+.11],d=BT.unit([Math.sin(i*.128)*.17,1,.28*Math.cos(i)])
 const a=reference(o,d,site.street0),b=ray(o,d,'pick')?.distance??1e5
 assert(Math.abs(a-b)<.00001);rays++
}
stats.reference_rays=rays
const dest=path.join(__dirname,'measurements.json')
if(process.argv.includes('--check'))assert.deepEqual(JSON.parse(fs.readFileSync(dest)),stats)
else fs.writeFileSync(dest,JSON.stringify(stats,null,1)+'\n')
console.log('Validated',stats.counts,stats.boxes,'solar ray boxes',rays,'direct triangle rays',stats.controls.gain.inside)
