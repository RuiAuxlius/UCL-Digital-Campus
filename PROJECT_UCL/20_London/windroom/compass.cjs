// Deliberately run the interactive solver at the maximum speed, from the full compass.
// Keep the minima and maxima across ALL transient steps. Avoid hard per-step velocity caps.
const {fabric,load}=require('./node.cjs'),fs=require('fs'),path=require('path'),assert=require('node:assert/strict')
const {Flow}=load(['kernel','wind'],'Flow'),g=fabric(true),v=new Flow(g)
v.relax=JSON.parse(fs.readFileSync(path.join(__dirname,'flow.json'))).tau
const result=[]
for(const [b,s,n]of [[315,7,1250],[135,7,1250],[230,.1,150],...[0,45,90,180,225,270].map(b=>[b,7,360])]) {
 v.reset(s,b)
 let minR=1,maxR=1,maxMach=0,minMach=1,peak=0
 for(let i=1;i<=n;i++){
   v.step()
   let a=v.stats,ma=a.peak*Math.sqrt(3)/v.units
   minR=Math.min(minR,a.minR);maxR=Math.max(maxR,a.maxR);peak=Math.max(peak,a.peak)
   maxMach=Math.max(maxMach,ma);minMach=Math.min(minMach,ma)
 }
 assert(v.flow.every(Number.isFinite)&&minR>.68&&maxR<1.32&&maxMach<.32)
 result.push({b,s,n,dt:v.dt,peak,minR,maxR,maxMach,minMach})
 console.log('from',b,'v10',s,'steps',n,'peak',peak,'Ma',maxMach,'rho',minR,maxR)
}
const out=JSON.stringify(result,null,1)+'\n',save=path.join(__dirname,'compass.json')
if(process.argv.includes('--check'))assert.equal(out,fs.readFileSync(save,'utf8'))
else fs.writeFileSync(save,out)

