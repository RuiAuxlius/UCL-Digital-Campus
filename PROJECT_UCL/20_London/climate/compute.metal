#include <metal_stdlib>
using namespace metal;
// UCL Campus Field Lab. Distances m, velocities m/s, temperatures °C except radiative terms in K.
struct Column {ushort roof,crown,mat,level,soffit;};
struct U {uint4 n,grid;float4 xy,air,sun,T,step,control;};
struct Fabric {float4 k0,k1,cap0,cap1,dim0,dim1,surface;};
struct Heat {float4 outer,inner;};
struct Panel {float4 rad;float4 state;}; // DNI_h, DHI_h, total, transmittance; surface, qin, qfront, h
constant int3 ci[19]={int3(0),int3(1,0,0),int3(-1,0,0),int3(0,1,0),int3(0,-1,0),int3(0,0,1),int3(0,0,-1),
 int3(1,1,0),int3(-1,-1,0),int3(1,-1,0),int3(-1,1,0),int3(1,0,1),int3(-1,0,-1),
 int3(1,0,-1),int3(-1,0,1),int3(0,1,1),int3(0,-1,-1),int3(0,1,-1),int3(0,-1,1)};
constant int reflected[19]={0,1,2,3,4,6,5,7,8,9,10,13,14,11,12,17,18,15,16};
inline int opposite(int i){return i==0?0:(1+((i-1)^1));}
inline float wt(int i){return i==0?(1.f/3.f):(i<7?(1.f/18.f):(1.f/36.f));}
inline int offset3(int3 p,constant U& u){return p.x+p.y*int(u.n.x)+p.z*int(u.n.w);}
inline float3 incident(float z,constant U& u){
 float fac=(int(u.control.x)==1||int(u.control.x)==3)?1.f:pow(max(.02f,z*.1f),u.air.w);
 return float3(u.air.xy*fac,0.f);
}
inline float eq(int k,float rho,float3 v) {
 float cu=dot(v,float3(ci[k]));
 return wt(k)*((rho-1.f)+rho*(3.f*cu+4.5f*cu*cu-1.5f*dot(v,v)));
}
// 0 is open air, 255 is solid. Values 1..250 encode attenuation in a porous crown.
kernel void initialise(constant U& u [[buffer(0)]],device const Column* ground [[buffer(1)]],
  device uchar* flags [[buffer(2)]],device half *A [[buffer(3)]],device float4 *flow [[buffer(4)]],uint3 id[[thread_position_in_grid]]){
 if(any(id>=u.n.xyz))return;
 int p=offset3(int3(id),u);int mode=int(u.control.x);
 float z=(float(id.z)+.5f)*u.xy.z;
 int block=0,canopy=0;
 if(!mode){
  for(int j=0;j<int(u.grid.z);j++)for(int i=0;i<int(u.grid.z);i++){
   int q=(id.y*u.grid.z+j)*u.grid.x+(id.x*u.grid.z+i);
   Column c=ground[q];
   bool gap=c.soffit>0&&z>float(c.level)*.01f&&z<float(c.soffit)*.01f;
   block+=int(!gap&&float(c.roof)*.01f>=z);
   canopy+=int(z>.269f*float(c.crown)*.01f&&float(c.crown)*.01f>=z);
  }
 }else if(mode==3){
  block=int(id.x>=u.n.x*3/8&&id.x<u.n.x/2&&id.y>=u.n.y*3/8&&id.y<u.n.y*5/8&&id.z<u.n.z/2)*int(u.grid.z*u.grid.z);
 }
 float parts=float(u.grid.z*u.grid.z);
 bool solid=(float(block)>.335f*parts);
 flags[p]=solid?uchar(255):uchar(min(250.f,round(float(canopy)*250.f/parts)));
 float3 v=solid?float3(0):incident(z,u);
 for(int i=0;i<19;i++)A[i*u.grid.w+p]=half(eq(i,1.f,v));
 // A solid has zero macroscopic density in the *display* buffer only.
 // The collision populations retain unit lattice density at rest.
 flow[p]=float4(v*u.air.z,solid?0.f:1.f);
}
// D3Q19 pull streaming. Store the small departure from the unit-density rest population in half,
// accumulate moments and collide in float. Two relaxation rates with magic parameter 3/16.
// The 19 populations are the only input to the next wind update. A private
// intermediate step need not publish a velocity field that nobody reads.
// Both instantiations share the same collision and alarm arithmetic.
template<bool publish>
inline void advanceSite(constant U& u,device const uchar *flags,device const half *A,
 device half *B,device float4 *vel,device atomic_uint *fail,uint3 id){
 if(any(id>=u.n.xyz))return;
 int3 pos=int3(id);int p=offset3(pos,u),N=int(u.grid.w);
 uchar flag=flags[p];if(flag==255)return;
 int3 end=int3(u.n.xyz)-1;
 float z=(float(pos.z)+.5f)*u.xy.z;
 int mode=int(u.control.x);
 bool side=(pos.x==0||pos.y==0||pos.x==end.x||pos.y==end.y);
 if(side||pos.z==end.z) {
  // Open fringe. Incoming populations use the incident profile. On outgoing boundaries
  // take the nearest inner state, relaxed towards ambient pressure. No wrap across London.
  int sx=pos.x==0?1:pos.x==end.x?-1:0;
  int sy=pos.y==0?1:pos.y==end.y?-1:0;
  float3 v=incident(z,u);
  int q=offset3(pos+int3(sx,sy,0),u);
  bool out=(sx*v.x+sy*v.y<0)&&pos.z!=end.z&&flags[q]!=255;
  float3 m=0;float d=0;
  for(int i=0;i<19;i++){
   float g=eq(i,1.f,v);
   float a=out?mix(float(A[i*N+q]),g,.147f):g;
   B[i*N+p]=half(a);m+=float3(ci[i])*a;d+=a;
  }
  if(publish)vel[p]=float4(m*u.air.z/(1+d),1+d);return;
 }
 float g[19],rho=1.f;float3 m=0;
 g[0]=float(A[p]);rho+=g[0];
 for(int i=1;i<19;i++){
  int3 q=pos-ci[i];
  int j=offset3(q,u);
  float a;
  if(q.z<0)a=float(A[(mode==1||mode==3||mode==0?reflected[i]:opposite(i))*N+p]);
  else if(flags[j]==255)a=float(A[opposite(i)*N+p]);
  else a=float(A[i*N+j]);
  g[i]=a;
  rho+=a;m+=float3(ci[i])*a;
 }
 float3 v=m/rho;
 if(!isfinite(rho)||rho<.68f||rho>1.32f||!all(isfinite(v))||dot(v,v)>.097f){
  atomic_fetch_add_explicit(fail,1u,memory_order_relaxed);
  v=0;rho=1;
  for(int i=0;i<19;i++)g[i]=0;
 }
 // Isotropic quadratic canopy drag integrated over one cell, solved semi-implicitly.
 float3 vnew=v/(1.f+float(flag)*(.0004f*u.step.z)*u.xy.z*length(v));
 // A tangential drag instead of imposing zero velocity at the centre of a
 // metre-scale ground cell. For the prescribed neutral roughness length 0.045 m,
 // use a logarithmic wall law at half-cell height. Roof links remain no-slip.
 if(mode==0){
  if(pos.z==0){
   float cf=pow(0.4f/log(1.f+z/.045f),2.f);
   vnew.xy/=1.f+cf*length(vnew.xy);
  }
  // Large-scale horizontal pressure gradient, equivalent to u*²/H.
  vnew.xy+=u.air.xy*(length(u.air.xy)*.017f*u.xy.z/(float(u.n.z)*u.xy.z));
 }
 float3 impulse=rho*(vnew-v);
 float tau=u.step.w;
 float even=1.f/tau,odd=1.f/(.5f+.1875f/(tau-.5f));
 float base=rho-1.f-1.5f*rho*dot(v,v);
 // Pressure and velocity sponge at the artificial fringe, including the free atmosphere.
 int dist=min(min(pos.x,end.x-pos.x),min(pos.y,end.y-pos.y));
 float fringe=max(0.f,1.f-float(dist)/6.f),top=max(0.f,1.f-float(end.z-pos.z)/5.f);
 float mixin=.119f*max(top*top,fringe*fringe);
 float3 target=mixin>0.f?incident(z,u):float3(0.f);
 B[p]=half(mix(g[0]+even*(base/3.f-g[0]),eq(0,1.f,target),mixin));
 for(int i=1;i<19;i+=2){
  float a=g[i],b=g[i+1];float3 d=float3(ci[i]);float w=wt(i);
  float cu=dot(d,v);
  float e=even*(w*(base+4.5f*rho*cu*cu)-.5f*(a+b));
  float o=odd*(w*3.f*rho*cu-.5f*(a-b))+3.f*w*dot(impulse,d);
  B[i*N+p]=half(mix(a+e+o,eq(i,1.f,target),mixin));
  B[(i+1)*N+p]=half(mix(b+e-o,eq(i+1,1.f,target),mixin));
 }
 if(publish)vel[p]=float4(mix(vnew,target,mixin)*u.air.z,mix(rho,1.f,mixin));
}
kernel void collide(constant U& u [[buffer(0)]],device const uchar *flags[[buffer(1)]],
 device const half *A[[buffer(2)]],device half *B[[buffer(3)]],device float4 *vel[[buffer(4)]],
 device atomic_uint *fail[[buffer(5)]],uint3 id[[thread_position_in_grid]]){
 advanceSite<true>(u,flags,A,B,vel,fail,id);
}
kernel void propagate(constant U& u [[buffer(0)]],device const uchar *flags[[buffer(1)]],
 device const half *A[[buffer(2)]],device half *B[[buffer(3)]],device float4 *vel[[buffer(4)]],
 device atomic_uint *fail[[buffer(5)]],uint3 id[[thread_position_in_grid]]){
 advanceSite<false>(u,flags,A,B,vel,fail,id);
}

inline int2 nearest(float2 p,constant U& u){return clamp(int2(p),int2(0),int2(u.grid.xy)-1);}
inline int index2(int2 p,constant U& u){return p.x+int(u.grid.x)*p.y;}
inline float transparency(float2 pu,float h,device const Column *g,constant U& u){
 if(u.sun.z<=.0001f)return 0.f;
 float f=length(u.sun.xy);
 if(f<.0001f)return 1.f;
 // March on the actual 4× surface raster. Beer attenuation in crowns along the ray.
 float2 t=u.sun.xy/f*.829f;
 float dh=u.xy.w*.829f*u.sun.z/f;
 float dz=.829f*u.xy.w/f;
 float ext=0.f;
 float halo=max(.041f,u.xy.w*.139f);
 float2 p=pu;
 float z=h+halo;
 for(int i=0;i<1600;i++){
  p+=t;z+=dh;
  if(any(p<0.f)||any(p>=float2(u.grid.xy))||z>179.f)break;
  Column c=g[index2(int2(p),u)];
  if(float(c.roof)*.01f>z&&!(z>.01f*c.level&&z<.01f*c.soffit))return 0.f;
  if(z<.01f*c.crown&&z>.00269f*c.crown){
   ext+=u.step.z*.171f*dz;
   if(ext>7.f)return 0.f;
  }
 }
 return exp(-ext);
}
kernel void horizon(constant U& u[[buffer(0)]],device const Column *g[[buffer(1)]],
 device float* skyView[[buffer(2)]],uint2 id[[thread_position_in_grid]]){
 if(any(id>=u.grid.xy))return;
 int j=index2(int2(id),u);
 float angle=0.f,origin=float(g[j].roof)*.01f+.112f;
 for(int k=0;k<16;k++){
  float phi=6.2831853f*(float(k)+.375f)/16.f;
  float2 v=float2(cos(phi),sin(phi));
  float a=0.f,b=0.f;
  float n=1.f;
  for(int m=0;m<29;m++){
   float2 p=float2(id)+.5f+n*v;
   if(any(p<0)||any(p>=float2(u.grid.xy)))break;
   Column q=g[index2(int2(p),u)];
   a=max(a,(float(q.roof)*.01f-origin)/(n*u.xy.w));
   b=max(b,(float(q.crown)*.01f-origin)/(n*u.xy.w));
   n+=max(1.f,n*.162f);
  }
  angle+=mix(1.f/(1.f+a*a),1.f/(1.f+max(a,b)*max(a,b)),.48f*u.step.z);
 }
 skyView[j]=angle/16.f;
}
kernel void solarFlux(constant U& u[[buffer(0)]],device const Column *g[[buffer(1)]],
 device Panel *panels[[buffer(2)]],device const float* svf[[buffer(3)]],uint2 id[[thread_position_in_grid]]){
 if(any(id>=u.grid.xy))return;
 int j=index2(int2(id),u);
 float height=.01f*float(g[j].roof);
 float pass=transparency(float2(id)+.5f,height,g,u);
 float direct=u.sun.w*max(0.f,u.sun.z)*pass;
 float diffuse=u.T.w*svf[j];
 panels[j].rad=float4(direct,diffuse,direct+diffuse,pass);
}
kernel void resetHeat(constant U& u[[buffer(0)]],device const Column *g[[buffer(1)]],
 device Heat *T[[buffer(2)]],device Panel *panels[[buffer(3)]],uint2 id[[thread_position_in_grid]]){
 if(any(id>=u.grid.xy))return;
 int i=index2(int2(id),u);
 float x=g[i].roof>280u?u.T.y:u.T.z;
 T[i].outer=mix(float4(u.T.x),float4(x),float4(.0625,.1875,.3125,.4375));
 T[i].inner=mix(float4(u.T.x),float4(x),float4(.5625,.6875,.8125,.9375));
 panels[i].state=float4(u.T.x,0.f,0.f,0.f);
}
inline float4 velAt(uint2 id,float metres,device const float4 *v,constant U& u){
 int3 k=int3(int2(id/u.grid.z),int(clamp(metres/u.xy.z,0.f,float(u.n.z-1))));
 return v[offset3(k,u)];
}
// 8-cell finite volume energy balance using harmonic interface conductance.
// The two boundary films are series resistances with the adjoining half cell.
// Thomas elimination on the implicit tridiagonal matrix; no explicit time-step limit.
inline void throughSolid(int j,constant U& u,device Heat *T,device Panel* panel,Fabric a,
                         bool test,float sky,float speed,float back){
 float d[8],R[8],C[8],y[8],gA[8],gB[8];
 for(int i=0;i<8;i++){
  d[i]=i<4?a.dim0[i]:a.dim1[i-4];
  C[i]=d[i]*(i<4?a.cap0[i]:a.cap1[i-4])/max(.0001f,u.step.x);
  R[i]=.5f*d[i]/(i<4?a.k0[i]:a.k1[i-4]);
  y[i]=i<4?T[j].outer[i]:T[j].inner[i-4];
 }
 float hc=test?10.f:5.7f+3.8f*speed;
 float sink=u.T.x-u.step.y*sky;
 float A=sink+273.15f,B=y[0]+273.15f;
 float hr=a.surface.y*5.6703744e-8f*(A+B)*(A*A+B*B);
 float hfilm=hc+hr;
 float source=(hc*u.T.x+hr*sink+a.surface.x*panel[j].rad.z)/hfilm;
 float outer=1.f/(R[0]+1.f/hfilm),inner=1.f/(R[7]+1.f/a.surface.z);
 for(int i=0;i<8;i++){
  float L=(i==0)?outer:1.f/(R[i-1]+R[i]);
  float M=(i==7)?inner:1.f/(R[i]+R[i+1]);
  float diag=C[i]+L+M;
  float b=C[i]*y[i];
  if(i==0)b+=L*source;else{diag-=L*gA[i-1];b+=L*gB[i-1];}
  if(i==7)b+=M*back;
  gA[i]=M/diag;gB[i]=b/diag;
 }
 y[7]=gB[7];
 for(int i=6;i>=0;i--)y[i]=gB[i]+gA[i]*y[i+1];
 T[j].outer=float4(y[0],y[1],y[2],y[3]);
 T[j].inner=float4(y[4],y[5],y[6],y[7]);
 float frontFlux=outer*(source-y[0]);
 panel[j].state=float4(y[0]+frontFlux*R[0],inner*(y[7]-back),frontFlux,hc);
}


kernel void conduction(constant U& u[[buffer(0)]],device const Column *g[[buffer(1)]],
 device Heat *T[[buffer(2)]],device Panel* panel[[buffer(3)]],device const Fabric* book[[buffer(4)]],
 device const float4 *v[[buffer(5)]],device const float *svf[[buffer(6)]],uint2 id[[thread_position_in_grid]]){
 if(any(id>=u.grid.xy))return;
 int j=index2(int2(id),u);
 Column q=g[j];
 float h=.01f*float(q.roof);
 bool test=int(u.control.x)==2;
 Fabric a=book[test?10:int(q.mat)];
 float4 vec=velAt(id,h+max(1.75f,.75f*u.xy.z),v,u);
 if(vec.w==0.f)vec=velAt(id,h+1.75f+u.xy.z,v,u);
 throughSolid(j,u,T,panel,a,test,svf[j],length(vec.xyz),test||h>2.8f?u.T.y:u.T.z);
}
// Facade samples use the horizontal normal of an actual mesh triangle.
// The kernel is dispatched only in the 3D application, with an optional wall stream.
struct WallNode {float4 point;float4 info;}; // xyz,azimuth in local radians ; n-offset, assembly, finish, object
inline float2 wallNormal(WallNode w) {
 return float2(cos(w.point.w),sin(w.point.w));
}
inline float2 wallProbe(WallNode w,constant U& u){
 return (w.point.xy-u.xy.xy+wallNormal(w)*w.info.x)/u.xy.w;
}
// For a vertical face and an isotropic sky integrate cos(elevation)^2
// above the local horizon. The unobstructed result is exactly one half.
inline float wallView(float tangent){
 float a=clamp(tangent,0.f,4096.f);
 return clamp(1.f-(atan(a)+a/(1.f+a*a))*.63661977237f,0.f,1.f);
}
// The ordinary horizon starts at the top of the survey. Inside the
// portico that would make the eave an opaque, full-height building.
// Only probes in a measured opening need the more expensive traversal.
inline bool wallUnderCover(float2 p,float z,device const Column* g,constant U& u){
 if(any(p<0.f)||any(p>=float2(u.grid.xy)))return false;
 Column c=g[index2(int2(p),u)];
 return c.roof>c.soffit&&z>.01f*float(c.level)&&z<.01f*float(c.soffit);
}
// Exact horizontal entry and exit distances in metres for each crossed
// column. A diagonal through a grid corner advances on both axes.
struct WallRay {int2 cell,dir;float2 stride,edge;};
inline WallRay wallRay(float2 p,float2 v,float ds){
 WallRay r;
 r.cell=int2(floor(p));
 r.dir=int2(v.x<0.f?-1:1,v.y<0.f?-1:1);
 r.stride=ds/max(abs(v),float2(.0000001f));
 float2 t=fract(p);
 r.edge=r.stride*float2(v.x<0.f?t.x:1.f-t.x,v.y<0.f?t.y:1.f-t.y);
 return r;
}
inline void wallNext(thread WallRay& r){
 bool x=r.edge.x<=r.edge.y,y=r.edge.y<=r.edge.x;
 if(x){r.cell.x+=r.dir.x;r.edge.x+=r.stride.x;}
 if(y){r.cell.y+=r.dir.y;r.edge.y+=r.stride.y;}
}
inline float wallVisibleBand(float lo,float hi,float2 screen){
 if(lo>=hi)return 0.f;
 float value=wallView(lo)-wallView(hi);
 float a=max(lo,screen.x),b=min(hi,screen.y);
 if(a<b)value-=wallView(a)-wallView(b);
 return max(0.f,value);
}
inline float wallOpening(float2 p,float z,float2 v,device const Column* g,constant U& u){
 WallRay r=wallRay(p,v,u.xy.w);
 float lo=0.f,hi=4096.f,trees=0.f,first=0.f;
 float2 screen=float2(4096.f,0.f);
 for(uint j=0;j<u.grid.x+u.grid.y;++j){
  if(any(r.cell<0)||any(r.cell>=int2(u.grid.xy)))break;
  float last=min(r.edge.x,r.edge.y);
  if(last>first){
   Column c=g[index2(r.cell,u)];
   float inv=1.f/max(.000001f,first);
   float roof=.01f*float(c.roof)-z;
   float lintel=.01f*float(c.soffit)-z;
   if(lintel<=0.f){
    lo=max(lo,roof*inv);
   }else{
    lo=max(lo,(.01f*float(min(c.level,c.roof))-z)*inv);
    if(c.roof>c.soffit){
     // The near edge of a slab blocks up to the roof, the far edge
     // sets its lowest obstructed elevation. A second detached bridge
     // can leave visible sky above it. Merge further detached screens.
     float low=lintel/last,high=roof*inv;
     if(high>=hi)hi=min(hi,low);
     else if(high>lo&&low<hi)screen=float2(min(screen.x,low),max(screen.y,high));
    }
   }
   if(lo>=hi)return 0.f;
   trees=max(trees,(.01f*float(c.crown)-z)*inv);
  }
  first=last;wallNext(r);
 }
 float clear=wallVisibleBand(lo,hi,screen);
 return trees<=lo?clear:mix(clear,wallVisibleBand(trees,hi,screen),.48f*u.step.z);
}
// A thin pier or the first soffit cell can be missed by fixed increments.
// Intersect the rising beam with the complete occupied height interval in
// each traversed column. Beer attenuation uses path length, in metres.
inline float wallBeam(float2 p,float z,device const Column* g,constant U& u){
 if(!wallUnderCover(p,z,g,u))return transparency(p,z,g,u);
 float horizontal=length(u.sun.xy);
 if(horizontal<.0001f||u.sun.z<=.0001f)return 0.f;
 WallRay r=wallRay(p,u.sun.xy/horizontal,u.xy.w);
 float slope=u.sun.z/horizontal,ext=0.f,first=0.f;
 for(uint j=0;j<u.grid.x+u.grid.y;++j){
  if(any(r.cell<0)||any(r.cell>=int2(u.grid.xy)))break;
  float last=min(r.edge.x,r.edge.y);
  if(last>first){
   Column c=g[index2(r.cell,u)];
   float bottom=z+slope*first,top=z+slope*last;
   if(bottom<.01f*float(c.roof)&&
      (bottom<.01f*float(c.level)||(c.roof>c.soffit&&top>.01f*float(c.soffit))))return 0.f;
   if(c.crown>0u){
    float path=min(top,.01f*float(c.crown))-max(bottom,.00269f*float(c.crown));
    ext+=u.step.z*.171f*max(0.f,path)/u.sun.z;
    if(ext>7.f)return 0.f;
   }
  }
  first=last;wallNext(r);
 }
 return exp(-ext);
}
kernel void wallHorizon(constant U& u[[buffer(0)]],device const Column *g[[buffer(1)]],
 device const WallNode *w[[buffer(2)]],device float *f[[buffer(3)]],uint id[[thread_position_in_grid]]){
 WallNode s=w[id];float2 p=wallProbe(s,u);
 float sum=0.f,total=0.f;
 if(wallUnderCover(p,s.point.z,g,u)){
  for(int k=0;k<64;k++){
   float beta=3.14159265359f*((float(k)+.5f)/64.f-.5f);
   float2 v=float2(cos(s.point.w+beta),sin(s.point.w+beta));
   float weight=cos(beta);
   sum+=weight*wallOpening(p,s.point.z,v,g,u);
   total+=weight;
  }
  f[id]=clamp(.5f*sum/total,0.f,.5f);
  return;
 }
 for(int k=0;k<16;k++){
  float beta=3.14159265359f*((float(k)+.5f)/16.f-.5f);
  float2 v=float2(cos(s.point.w+beta),sin(s.point.w+beta));
  float h=0.f,b=0.f,t=.753f;
  for(int j=0;j<32;j++){
   float2 a=p+v*t;
   if(any(a<0.f)||any(a>=float2(u.grid.xy)))break;
   Column c=g[index2(int2(a),u)];
   h=max(h,(.01f*c.roof-s.point.z)/(t*u.xy.w));
   b=max(b,(.01f*c.crown-s.point.z)/(t*u.xy.w));
   t+=max(1.f,.161f*t);
  }
  float weight=cos(beta);
  sum+=weight*mix(wallView(h),wallView(max(h,b)),.48f*u.step.z);
  total+=weight;
 }
 f[id]=.5f*sum/total;
}
kernel void wallRadiation(constant U& u[[buffer(0)]],device const Column *g[[buffer(1)]],
 device const WallNode *w[[buffer(2)]],device const float* sky[[buffer(3)]],
 device const Panel* horizontal[[buffer(4)]],device Panel* exposed[[buffer(5)]],
 device const Fabric* book[[buffer(6)]],uint id[[thread_position_in_grid]]){
 WallNode s=w[id];float2 origin=wallProbe(s,u);
 float dotn=saturate(dot(wallNormal(s),u.sun.xy));
 float pass=dotn>.0001f&&u.sun.z>.0001f?wallBeam(origin,s.point.z,g,u):0.f;
 float direct=u.sun.w*dotn*pass;
 float isotropic=u.T.w*sky[id];
 // Approximate the first bounce from open surfaces in front of the face.
 // Sample three local patches, excluding patches higher than the wall point.
 float reflected=0.f;
 for(int k=0;k<3;k++){
  float2 xy=origin+wallNormal(s)*(max(.3f,min(6.f,s.point.z*.48f))/u.xy.w)*float(k+1)*.58f;
  if(any(xy<0.f)||any(xy>=float2(u.grid.xy)))continue;
  int j=index2(int2(xy),u);Column c=g[j];
  if(float(c.roof)*.01f>=s.point.z)continue;
  float albedo=c.mat==6u?.143f:clamp(1.f-book[min(9,int(c.mat))].surface.x,.02f,.62f);
  reflected+=albedo*horizontal[j].rad.z/6.f;
 }
 exposed[id].rad=float4(direct,isotropic+reflected,direct+isotropic+reflected,pass);
}
kernel void wallInitial(constant U& u[[buffer(0)]],device Heat* temp[[buffer(1)]],
 device Panel* out[[buffer(2)]],uint id[[thread_position_in_grid]]){
 temp[id].outer=mix(float4(u.T.x),float4(u.T.y),float4(.0625,.1875,.3125,.4375));
 temp[id].inner=mix(float4(u.T.x),float4(u.T.y),float4(.5625,.6875,.8125,.9375));
 out[id].state=float4(u.T.x,0.f,0.f,0.f);
}
kernel void wallConduction(constant U& u[[buffer(0)]],device const WallNode *w[[buffer(1)]],
 device Heat* T[[buffer(2)]],device Panel* out[[buffer(3)]],device const Fabric* book[[buffer(4)]],
 device const float4* v[[buffer(5)]],device const float* sky[[buffer(6)]],uint id[[thread_position_in_grid]]){
 WallNode s=w[id];float2 n=wallNormal(s);float4 flow=0;
 float2 start=wallProbe(s,u);
 for(int k=0;k<4;k++){
  float2 xy=start+n*(.56f+.56f*float(k))*u.grid.z;
  if(any(xy<0.f)||any(xy>=float2(u.grid.xy)))continue;
  flow=velAt(uint2(xy),s.point.z,v,u);
  if(flow.w>.1f)break;
 }
 throughSolid(id,u,T,out,book[min(11,int(s.info.y))],false,sky[id],length(flow.xyz),u.T.y);
}
