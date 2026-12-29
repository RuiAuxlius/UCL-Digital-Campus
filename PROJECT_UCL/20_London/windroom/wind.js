// Metres, W·m⁻², seconds, °C. World axes match UCL_011, z above Quad paving.
// The paired relaxation collision, inlet, ground drag and canopy model
// follow climate/compute.metal. Browser storage is Float32 throughout.
const sin55=.8260982944957639,cos55=.5635260489375714,deg=Math.PI/180
const minmax=(x,a,b)=>x<a?a:x>b?b:x
const vgrid=b=>[cos55*Math.sin(deg*b)-sin55*Math.cos(deg*b),sin55*Math.sin(deg*b)+cos55*Math.cos(deg*b)]
function equi(g,q,x,y,z=0,r=1){
 const a=r-1-1.5*r*(x*x+y*y+z*z)
 for(let i=0;i<19;i++){
  const d=x*CI[i][0]+y*CI[i][1]+z*CI[i][2]
  g[q+i]=(a+r*(3*d+4.5*d*d))/(i===0?3:i<7?18:36)
 }
}
class Flow {
 constructor({nx,ny,nz,dx,x0,y0,flags,test=false,units=150}){
  Object.assign(this,{nx,ny,nz,dx,x0,y0,flags,test,units})
  const N=nx*ny*nz,Q=nx*ny
  if(flags.length!==N)throw Error('Wrong number of voxels')
  this.referenceUnits=units;this.N=N;this.frame=0;this.relax=.532;this.dt=dx/units
  this.A=new Float32Array(N*19);this.B=new Float32Array(N*19)
  this.flow=new Float32Array(N*3);this.eq=new Float32Array(nz*19)
  this.mean=new Float32Array(nz*2);this.force=new Float32Array(2)
  const offsets=CI.map(([x,y,z])=>x+y*nx+z*Q)
  const reflected=[0,1,2,3,4,6,5,7,8,9,10,13,14,11,12,17,18,15,16]
  const mirror=CI.map(([x,y,z],i)=>CI.findIndex(([a,b,c])=>a===x&&b===y&&c===-z))
  if(mirror.some((j,k)=>reflected[k]!==j))throw Error('Floor reflection map')
  const lookup=this.lookup=new Int32Array(19*N),inner=new Int32Array(N),halo=[]
  this.fringe=new Float32Array(N);this.drag=new Float32Array(N)
  this.zones=new Uint8Array(N);this.cf=test?0:(.4/Math.log(1+dx*.5/.045))**2
  let j=0
  for(let z=0;z<nz;z++)for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){
   let p=x+y*nx+z*Q
   if(flags[p]===255)continue
   this.zones[p]=z;this.drag[p]=flags[p]*.0004*.87*dx
   if(z===nz-1||x===0||y===0||x===nx-1||y===ny-1){
    let a=(x===0?1:x===nx-1?-1:0),b=(y===0?1:y===ny-1?-1:0),q=p+a+b*nx
    if(z===nz-1||flags[q]===255)a=b=0
    halo.push(p,q,a,b)
   }else{
    inner[j++]=p
    this.fringe[p]=.119*Math.max(0,1-Math.min(x,nx-1-x,y,ny-1-y)/6,1-(nz-1-z)/5)**2
    for(let i=1;i<19;i++){
     const q=p-offsets[i],opposite=i%2===1?i+1:i-1
     lookup[19*p+i]=q<0?p*19+reflected[i]:flags[q]===255?p*19+opposite:q*19+i
    }
   }
  }
  this.inner=inner.subarray(0,j);this.halo=Int32Array.from(halo)
 }
 boundary(speed,from){
  if(speed<0||speed>7||!Number.isFinite(speed+from))throw Error('Wind bounds')
  // Keep the imposed lattice Mach number no higher than in the validation run.
  // Hold the TRT parameters, hence the eddy viscosity in lattice units, fixed.
  // Above the reference speed nu_eff scales with U, while dt scales as 1/U.
  const factor=this.test?1:Math.max(1,speed/3.700001)
  this.units=this.referenceUnits*factor;this.dt=this.dx/this.units
  this.speed=speed;this.from=from
  const [east,north]=vgrid(from),u=-east*speed/this.units,v=-north*speed/this.units
  const base=this.test?0:(speed/this.units)*.017/this.nz
  this.force[0]=u*base;this.force[1]=v*base
  for(let k=0;k<this.nz;k++){
   const a=this.test?1:Math.pow((k+.5)*this.dx*.1,.201)
   this.mean[k*2]=a*u;this.mean[k*2+1]=a*v
   equi(this.eq,k*19,u*a,v*a)
  }
 }
 reset(speed,from,moments=null){
  this.boundary(speed,from);this.frame=0;this.A.fill(0);this.B.fill(0)
  if(moments&&moments.length!==this.N*4)throw Error('Restart field size')
  for(let p=0;p<this.N;p++){
   if(this.flags[p]===255)continue
   let k=this.zones[p],x=this.mean[2*k],y=this.mean[2*k+1],z=0.,rho=1
   if(moments){
    x=moments[p*4]/240000;y=moments[p*4+1]/240000
    z=moments[p*4+2]/240000;rho+=moments[p*4+3]/240000
   }
   equi(this.A,p*19,x,y,z,rho)
   this.flow[3*p]=x*this.units;this.flow[3*p+1]=y*this.units;this.flow[3*p+2]=z*this.units
  }
  this.stats={peak:0,minR:1,maxR:1}
 }
 step(n=1){for(let i=0;i<n;i++)collide(this)}
 measures(){
  const out=new Int16Array(4*this.N)
  for(let k=0;k<this.N;k++){
   if(this.flags[k]===255)continue
   let d=0
   for(let i=0;i<19;i++)d+=this.A[19*k+i]
   for(let i=0;i<4;i++){
    let v=Math.round((i===3?d:this.flow[3*k+i]/this.units)*240000)
    if(Math.abs(v)>32767)throw Error('Restart exceeds signed quantiser')
    out[k*4+i]=v
   }
  }
  return out
 }
 index(x,y,z){
  const a=Math.floor((x-this.x0)/this.dx),b=Math.floor((y-this.y0)/this.dx),c=Math.floor(z/this.dx)
  return a<0||a>=this.nx||b<0||b>=this.ny||c<0||c>=this.nz?-1:a+b*this.nx+c*this.nx*this.ny
 }
}
