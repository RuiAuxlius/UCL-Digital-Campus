// Coupling is one way. Wind determines the exterior film coefficient.
// Advance the eight material cells independently along each sampled normal.
class Skin {
 constructor(site,wind,setup={}){
  this.met={ext:17.5,room:21,ground:13,cloud:.27,day:173,hour:14,...setup}
  const {count:n,horizontal,points:P,survey,lut}=site
  Object.assign(this,{n,horizontal,P,survey,lut,wind})
  this.catalog=book()
  this.T=new Float64Array(n*8);this.location=new Int32Array(n)
  this.xy=new Float64Array(n*4);this.bounce=new Int32Array(n*3).fill(-1)
  for(const k of ['speed','sw','back','front','temp','trans','direct','film','storage','residual'])this[k]=new Float64Array(n)
  for(let j=0;j<n;j++){
   const p=j*9,x=P[p],y=P[p+1],z=P[p+2],nz=j<horizontal
   const nx=nz?0:Math.cos(P[p+3]),ny=nz?0:Math.sin(P[p+3])
   const u=x+P[p+4]*nx,v=y+P[p+4]*ny
   this.xy.set([(u+128)*4,(v+104)*4,nx,ny],j*4)
   let cell=-1
   for(let k=0;k<(nz?2:4);k++){
    const d=.56*(k+1)*wind.dx
    const q=wind.index(u+nx*d,v+ny*d,nz?z+1.75+k*wind.dx:z)
    if(q>=0&&wind.flags[q]!==255){cell=q;break}
   }
   this.location[j]=cell
   if(nz)continue
   for(let k=0;k<3;k++){
    const d=Math.max(.3,Math.min(6,z*.48))*(k+1)*.58
    const a=Math.floor(u+d*nx)+60,b=Math.floor(v+d*ny)+96
    if(a<0||a>=120||b<0||b>=144)continue
    const q=b*120+a
    if(P[9*q+2]<z)this.bounce[3*j+k]=q
   }
  }
  this.elapsed=0
 }
 reset(temperatures=null){
  if(temperatures){
   if(temperatures.length!==this.T.length)throw Error('Temperature field size')
   for(let j=0;j<this.T.length;j++)this.T[j]=temperatures[j]*.01
  }else{
   const {ext,room,ground}=this.met
   for(let j=0;j<this.n;j++){
    const back=(j>=this.horizontal||this.P[j*9+2]>2.8)?room:ground
    for(let i=0;i<8;i++)this.T[j*8+i]=ext+(back-ext)*(i+.5)/8
   }
  }
  this.elapsed=0;this.lastSun=null;this.solar();this.air();this.integrate(0)
 }
 air(){
  const f=this.wind.flow,l=this.location
  for(let j=0;j<this.n;j++){
   let i=l[j]*3
   this.speed[j]=i<0?0:Math.sqrt(f[i]*f[i]+f[i+1]*f[i+1]+f[i+2]*f[i+2])
  }
 }
 solar(force=false){
  const {cloud,day,hour}=this.met
  const key=day+','+hour+','+cloud
  if(!force&&key===this.lastSun)return this.sun
  const s=sunAt(day,hour,cloud);this.sun=s;this.lastSun=key
  const {survey,P,xy,sw,bounce,trans,direct,catalog,horizontal}=this
  if(s.z<=0){sw.fill(0);trans.fill(0);direct.fill(0);return s}
  for(let j=0;j<this.n;j++){
   const p=j*4,q=j*9
   const f=j<horizontal?s.z:Math.max(0,s.x*xy[p+2]+s.y*xy[p+3])
   const pass=f>.0001?beam(survey,xy[p],xy[p+1],P[q+2],s):0
   let r=0
   if(j>=horizontal){
    for(let i=0;i<3;i++){
     const a=bounce[j*3+i]
     if(a<0)continue
     const id=P[9*a+5],albedo=id===6?.143:minmax(1-catalog[id].abs,.02,.62)
     r+=albedo*sw[a]/6
    }
   }
   trans[j]=pass
   direct[j]=pass*s.dni*f
   sw[j]=direct[j]+s.dhi*P[q+6]+r
  }
  return s
 }
 integrate(dt,control=false){
  const {T,P,n,temp,speed,sw,back,front,film,storage,residual,catalog,horizontal}=this
  const {ext,room,ground,cloud}=this.met
  const a=new Float64Array(8),b=new Float64Array(8)
  const cooling=12.5*(1-.83*cloud),is=dt>0?1/dt:0
  for(let j=0;j<n;j++){
   const q=j*9,u=j*8,m=catalog[P[q+5]],C=m.C,R=m.R,G=m.G
   const hc=control?10:5.7+3.8*speed[j]
   const sink=ext-cooling*P[q+6]
   const A=sink+273.15,B=T[u]+273.15
   const hr=m.em*5.6703744e-8*(A+B)*(A*A+B*B)
   const source=(hc*ext+hr*sink+m.abs*sw[j])/(hc+hr)
   const inner=(j>=horizontal||P[q+2]>2.8)?room:ground
   const outer=1/(R[0]+1/(hc+hr))
   let heat=0
   if(dt>0){
    for(let i=0;i<8;i++){
     const left=i?G[i]:outer,right=G[i+1]
     let diag=C[i]*is+left+right,rhs=C[i]*is*T[u+i]
     if(i===0)rhs+=left*source
     else{diag-=left*a[i-1];rhs+=left*b[i-1]}
     if(i===7)rhs+=right*inner
     a[i]=right/diag;b[i]=rhs/diag
    }
    for(let i=7;i>=0;i--){
     const next=(i===7?b[i]:b[i]+a[i]*T[u+i+1])
     heat+=(next-T[u+i])*C[i]*is
     T[u+i]=next
    }
   }
   film[j]=hc
   front[j]=outer*(source-T[u]);back[j]=G[8]*(T[u+7]-inner)
   storage[j]=heat;residual[j]=dt>0?front[j]-back[j]-heat:0
   temp[j]=T[u]+R[0]*front[j]
  }
  this.elapsed+=dt
 }
 sample(j){
  const p=j*9,m=this.catalog[this.P[p+5]]
  const l=this.location[j],f=this.wind.flow
  return {j,xyz:[this.P[p],this.P[p+1],this.P[p+2]],material:this.P[p+5],sky:this.P[p+6],id:this.P[p+7],
    speed:this.speed[j],flow:l<0?null:[f[3*l],f[3*l+1],f[3*l+2]],airCell:l,
    sun:this.sw[j],direct:this.direct[j],pass:this.trans[j],temp:this.temp[j],q:this.back[j],front:this.front[j],film:this.film[j],
    storage:this.storage[j],error:this.residual[j],layers:Array.from(this.T.subarray(j*8,j*8+8)),depths:m.H,depth:m.depth}
 }
}
