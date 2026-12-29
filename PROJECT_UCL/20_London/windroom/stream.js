// Geometric display for a frozen instant. Each ribbon is an instantaneous
// streamline. Distance in the fourth component = travel seconds times its sign.
// A phase travels along each line without advancing either physical clock.
class Streaks{
 constructor(g,v){
  this.g=g;this.v=v;this.tmp=new Float64Array(4)
  this.probe=new Float64Array(4)
  this.seeds=[]
  let seed=17347291
  function u(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
  for(let h=0;h<3;h++){
   let n=0
   for(let k=0;k<14000&&n<850;k++){
    const x=(u()-.5)*(k%4===1?76:114),y=(u()-.5)*(k%4===1?73:134)-(k%4===1?26:25)
    const z=h===0?1.55+u()*3.2:h===1?6.5+u()*11.4:18.3+u()*15.7
    if(!this.valid(x,y,z))continue
    this.seeds.push([x,y,z,h,u(),u()]);n++
   }
  }
 }
 valid(x,y,z){
  if(Math.abs(x)>58.6||y< -79.25||y>44.6||z<.21||z>40.)return false
  const flags=this.v.flags,i=this.v.index(x,y,z)
  if(i<0||flags[i]===255)return false
  return this.open(Math.floor((x+128)*4),Math.floor((y+104)*4),z,z)
 }
 open(x,y,low,high){
  const g=this.g.survey,k=x+y*1024,n=1024*768
  const a=low*100-.5,b=high*100+.5
  return a>g[k]||(a>g[3*n+k]&&b<g[4*n+k])
 }
 clear(x,y,z,X,Y,Z){
  // Walk every crossed 25 cm vertical column, including grazing corners.
  // The fluid grid boundaries align with this grid in both configurations.
  const dx=(X-x)*4,dy=(Y-y)*4,dz=Z-z
  let u=(x+128)*4,v=(y+104)*4,i=Math.floor(u),j=Math.floor(v)
  const sx=dx>0?1:-1,sy=dy>0?1:-1
  const ax=dx?1/Math.abs(dx):1e22,ay=dy?1/Math.abs(dy):1e22
  let tx=(dx>0?1-u+i:u-i)*ax,ty=(dy>0?1-v+j:v-j)*ay
  if(!dx)tx=2;if(!dy)ty=2
  let t=0
  const air=this.v
  for(let k=0;k<64;k++){
   const b=Math.min(1,tx,ty),l=z+dz*t,h=z+dz*b
   if(!this.open(i,j,Math.min(l,h),Math.max(l,h)))return false
   const xi=(i+.5)*.25-128,yi=(j+.5)*.25-104
   if(air.flags[air.index(xi,yi,l)]===255||air.flags[air.index(xi,yi,h)]===255)return false
   if(b>=1)return true
   if(tx<=b){i+=sx;tx+=ax}
   if(ty<=b){j+=sy;ty+=ay}
   t=b
  }
  return false
 }
 interpolate(x,y,z,a){
  const {nx,ny,nz,x0,y0,flow,flags,dx}=this.v
  let u=(x-x0)/dx-.5,v=(y-y0)/dx-.5,w=Math.max(0,z/dx-.5)
  let i=Math.floor(u),j=Math.floor(v),k=Math.floor(w)
  let p=nx*(ny*k+j)+i
  u-=i;v-=j;w-=k
  let X=0,Y=0,Z=0,D=0
  for(let c=0;c<8;c++){
   let q=p+(c&1)+(c&2?nx:0)+(c&4?nx*ny:0)
   let f=(c&1?u:1-u)*(c&2?v:1-v)*(c&4?w:1-w)
   if(flags[q]===255||q<0||q>=flags.length)continue
   D+=f;X+=f*flow[3*q];Y+=f*flow[3*q+1];Z+=f*flow[3*q+2]
  }
  if(D<.05)return false
  a[0]=X/D;a[1]=Y/D;a[2]=Z/D;a[3]=Math.sqrt(X*X+Y*Y+Z*Z)/D
  return a[3]>.046
 }
 draw(band=-1,quality=1,proof=false){
  const m=this.tmp,n=this.probe
  // Each GPU instance is two [position, time] endpoints and [speed, seed].
  const max=this.seeds.length*12
  const out=new Float32Array(max*10)
  let count=0,valid=0,length=0,miss=0
  for(let i=0;i<this.seeds.length;i++){
   const row=this.seeds[i],h=row[3]
   if((band>=0&&h!==band)||row[5]>(band<0?.58:.99)*quality)continue
   let touched=false
   for(let side=-1;side<=1;side+=2){
    let x=row[0],y=row[1],z=row[2],elapsed=0
    for(let k=0;k<6;k++){
     if(!this.interpolate(x,y,z,m))break
     let dt=Math.min(.46,.815/m[3])*side
     if(!this.interpolate(x+.5*m[0]*dt,y+.5*m[1]*dt,z+.5*m[2]*dt,n))break
     if(n[3]*Math.abs(dt)>1.13)dt=side*1.13/n[3]
     const X=x+dt*n[0],Y=y+dt*n[1],Z=z+dt*n[2]
     if(!this.valid(X,Y,Z)||!this.clear(x,y,z,X,Y,Z))break
     let j=count*10
     out[j]=x;out[j+1]=y;out[j+2]=z;out[j+3]=elapsed
     out[j+4]=X;out[j+5]=Y;out[j+6]=Z;out[j+7]=elapsed+dt
     out[j+8]=n[3];out[j+9]=row[4]
     if(proof){
      for(let s=1;s<32;s++)if(!this.valid(x+(X-x)*s/32,y+(Y-y)*s/32,z+(Z-z)*s/32))miss++
     }
     elapsed+=dt;x=X;y=Y;z=Z;length+=Math.abs(dt)*n[3];touched=true;count++
    }
   }
   if(touched)valid++
  }
  return {data:out.slice(0,count*10),segments:count,valid,length,miss}
 }
}
