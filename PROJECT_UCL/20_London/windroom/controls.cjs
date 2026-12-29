// Numerical controls independent of the UCL reference. All checks run on one core.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {load}=require('./node.cjs')
const {Flow,Skin,CI,equi,sunAt,vgrid}=load(['kernel','wind','sun','heat'],'Flow,Skin,CI,equi,sunAt,vgrid')
const nx=24,ny=20,nz=10,N=nx*ny*nz,flags=new Uint8Array(N)
const a=new Flow({nx,ny,nz,dx:2,x0:-10,y0:-10,flags,test:true})
const result={};let maxV=0,maxR=0,maxF=0
for(const q of [0,3.7,6.9])for(const b of [0,81,230,343]){
 a.reset(q,b);a.step(67)
 const [x,y]=vgrid(b),f=new Float64Array(19)
 equi(f,0,-x*q/a.units,-y*q/a.units)
 for(let j=0;j<N;j++){
  const err=Math.hypot(a.flow[3*j]+x*q,a.flow[3*j+1]+y*q,a.flow[3*j+2])
  maxV=Math.max(maxV,err)
  for(let k=0;k<19;k++)maxF=Math.max(maxF,Math.abs(f[k]-a.A[j*19+k]))
 }
 maxR=Math.max(maxR,1-a.stats.minR,a.stats.maxR-1)
}
result.free={cases:12,nodes:N,steps:67,maxV,maxR,maxF}
assert(maxV<1.e-4&&maxR<1.e-5&&maxF<1.e-6)
const q=20+nx*(8+ny*3);flags[q]=255
const b=new Flow({nx,ny,nz,dx:2,x0:-10,y0:-10,flags,test:true})
for(let k=1;k<19;k++){
 const [i,j,l]=CI[k],p=q+i+j*nx+l*nx*ny
 const op=k%2?k+1:k-1
 assert.equal(b.lookup[19*p+k],p*19+op)
}
b.reset(4,83);b.step(107)
assert.equal(Math.max(...b.flow.slice(q*3,q*3+3).map(Math.abs)),0)
result.solid={reflections:18,position:q,zero:true}
const grid=new Uint16Array(1024*768*5)
const t=new Skin({count:1,horizontal:1,points:[0,0,3,0,0,10,1,0,0],survey:grid,lut:[]},b,{room:10,ext:30})
t.T.fill(18);t.sw.fill(0);let diff=0
for(let i=0;i<5000;i++){
 t.integrate(300,true);diff=Math.max(diff,Math.abs(t.residual[0]))
}
result.conduction={elapsed:t.elapsed,temperature:t.temp[0],qin:t.back[0],qout:t.front[0],maxResidual:diff}
console.log(result.conduction)
assert(Math.abs(t.back[0]-50)<1.e-5&&Math.abs(t.temp[0]-25)<1.e-5&&diff<1.e-6)
for(const h of [0,1,2,23]){const s=sunAt(173,h,.27);assert(s.z<0&&!s.dni&&!s.dhi)}
const noon=sunAt(173,12,.27),winter=sunAt(356,12,.27)
result.solar={noon,winter}
assert(noon.alt>61&&noon.alt<63&&winter.alt>14&&winter.alt<16)
assert(Math.abs(Math.hypot(noon.x,noon.y,noon.z)-1)<1.e-11)
const data=JSON.stringify(result,null,1)
const file=path.join(__dirname,'controls.json')
if(process.argv.includes('--check'))assert.deepEqual(JSON.parse(fs.readFileSync(file)),result)
else fs.writeFileSync(file,data+'\n')
console.log(result.free,result.solid,result.conduction)
