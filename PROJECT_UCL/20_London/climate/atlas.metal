// Appended to compute.metal. Positions stay in metres in the same local frame
// as the Blender scene. No velocity artwork, tile server or offline flow cache.
struct Atlas {
 float4 centre,viewport,range;
 uint4 flags;
 float4 tracer;
};
struct PathPoint {float2 position,prior;float age,life,noise,alive;};
inline float2 compass(constant Atlas& a){
 return float2(cos(a.centre.w),sin(a.centre.w));
}
inline float2 world_at(float2 uv,constant Atlas& a) {
 float2 r=compass(a),n=float2(-r.y,r.x);
 return a.centre.xy+(r*(uv.x-.5f)+n*(.5f-uv.y)*(a.viewport.y/a.viewport.x))*a.centre.z;
}
inline float2 in_view(float2 p,constant Atlas& a) {
 float2 r=compass(a),n=float2(-r.y,r.x),d=(p-a.centre.xy)*2.f/a.centre.z;
 return float2(dot(d,r),dot(d,n)*a.viewport.x/a.viewport.y);
}
// Midpoint quadrature at half-hour intervals. The first moment is bright
// time with direct line of sight, the second includes crown transmission,
// the third is incident shortwave energy over one full day in kWh/m².
kernel void sunInterval(constant U& u[[buffer(0)]],device const Column* geo[[buffer(1)]],
 device const float* svf[[buffer(2)]],device float4* day[[buffer(3)]],device Panel* reuse[[buffer(4)]],uint2 p[[thread_position_in_grid]]){
 if(any(p>=u.grid.xy))return;
 int j=index2(int2(p),u);
 float h=geo[j].roof*.01f;
 float pass=transparency(float2(p)+.5f,h,geo,u);
 float d=u.sun.w*max(0.f,u.sun.z)*pass;
 float diffuse=u.T.w*svf[j];
 float dt=u.control.y;
 day[j]+=dt*float4(pass>.001f?1.f:0.f,pass,(d+diffuse)*.001f,d*.001f);
 if(u.control.w>0.f)reuse[j].rad=float4(d,diffuse,d+diffuse,pass);
}
// Use the same wall kernel, with a distinct scratch buffer, so albedo from
// the ground is evaluated at each interval rather than at the cursor time.
kernel void facadeInterval(constant U& u[[buffer(0)]],device const Panel* exposure[[buffer(1)]],
 device float4* day[[buffer(2)]],uint i[[thread_position_in_grid]]){
 float4 a=exposure[i].rad;
 day[i]+=u.control.y*float4(a.w>.001f?1.f:0.f,a.w,a.z*.001f,a.x*.001f);
}
inline float noise_at(uint x) {
 x ^= x >> 16; x *= 0x7feb352du;
 x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16;
 return float(x&0x00ffffffu)*(1.f/16777216.f);
}
inline bool inside_plan(float2 p,constant U& u) {
 return all(p>=u.xy.xy)&&all(p<u.xy.xy+float2(u.grid.xy)*u.xy.w);
}
inline float4 planeFlow(float2 pos,float h,constant U& u,device const float4* flow){
 if(!inside_plan(pos,u))return float4(0.f);
 float2 f=(pos-u.xy.xy)/u.xy.z-.5f;
 int2 q=int2(floor(f));
 float2 a=fract(f);
 int z=clamp(int(h/u.xy.z),0,int(u.n.z)-1);
 int2 m=int2(u.n.xy)-1;
 int2 g0=clamp(q,int2(0),m),g1=clamp(q+1,int2(0),m);
 float4 v0=flow[offset3(int3(g0,z),u)],v1=flow[offset3(int3(g1.x,g0.y,z),u)],
        v2=flow[offset3(int3(g0.x,g1.y,z),u)],v3=flow[offset3(int3(g1,z),u)];
 float4 v=mix(mix(v0,v1,a.x),mix(v2,v3,a.x),a.y);
 // A solid coarse cell must never acquire an artificial velocity through filtering.
 int2 nn=clamp(int2(floor(f+.5f)),int2(0),m);
 if(flow[offset3(int3(nn,z),u)].w<=0.f)return float4(0.);
 return v;
}

// Locked-height tracers with RK2 advection. Terminate as soon as either the
// midpoint or the endpoint leaves the open-air lattice.
kernel void tracePlan(constant U& u[[buffer(0)]],constant Atlas& a[[buffer(1)]],
 device const float4* flow[[buffer(2)]],device PathPoint* track[[buffer(3)]],device float4* wake[[buffer(4)]],uint k[[thread_position_in_grid]]){
 if(k>=a.flags.w)return;
 PathPoint t=track[k];
 float dt=a.tracer.x;float height=a.range.z;
 if(t.alive<.5f||t.age>t.life||any(abs(in_view(t.position,a))>1.041f)){
  uint key=k*27071u+uint(a.viewport.w*517.f)*13u;
  t.position=world_at(float2(noise_at(key),noise_at(key+2211u)),a);
  t.prior=t.position;t.age=0;t.life=1.65f+2.091f*noise_at(key+7u);
  t.noise=noise_at(key+997u);
  t.alive=inside_plan(t.position,u)?1.f:0.f;
 }
 float4 v=planeFlow(t.position,height,u,flow);
 float4 m=planeFlow(t.position+dt*.5f*v.xy,height,u,flow);
 float2 p=t.position+dt*m.xy;
 if(v.w<.15f||m.w<.15f||length(m.xy)<.046f||planeFlow(p,height,u,flow).w<.15f)t.alive=0.f;
 else{
  t.prior=t.position;t.position=p;t.age+=dt;
 }
 track[k]=t;
 uint base=k*12;
 if(t.age<=dt||t.alive<.5f){
  for(uint j=0;j<12;j++)wake[base+j]=float4(t.position,0,0);
 }else{
  for(uint j=11;j>0;j--)wake[base+j]=wake[base+j-1];
 }
 float fade=smoothstep(0.f,.23f,t.age)*smoothstep(0.f,.49f,t.life-t.age)*t.alive;
 wake[base]=float4(t.position,fade,1.f);
}
// Cartographic colour ramps. The frame buffer is plain BGRA8Unorm. Ramps are
// specified in display RGB so native Cocoa labels and Metal share one legend.
inline float3 rgb8(uint c){
 return float3(float(c>>16&255u),float(c>>8&255u),float(c&255u))/255.f;
}
constant uint sea[8]={0x102a40u,0x194967u,0x13777eu,0x33a49bu,0x95c589u,0xe9d278u,0xf89b57u,0xe35033u};
constant uint dayRamp[8]={0x263047u,0x484365u,0x84516du,0xba6265u,0xe98253u,0xf7ae54u,0xf9d87du,0xfff4c3u};
constant uint wall[8]={0x1e3960u,0x227e9au,0x6eb8beu,0xc1d5ccu,0xf0d495u,0xe89657u,0xc8573cu,0x9a2442u};
constant uint symm[8]={0x135b97u,0x559ac2u,0x99c7d3u,0xd6e0ddu,0xeae2cau,0xf0b970u,0xdd7645u,0xaa3030u};
constant uint plans[11]={0xb6aa92u,0x535c61u,0x5b8460u,0x9e5d52u,0x424a5du,0xd3ccbeu,0x86c1c5u,0x8598a8u,0x9e7456u,0x317ba1u,0xbe3b56u};
inline float3 spectrum(float t,constant uint* colors){
 float a=clamp(t,0.f,1.f)*6.9999f;int i=int(a);
 return mix(rgb8(colors[i]),rgb8(colors[i+1]),fract(a));
}
inline float3 colour(float t,uint mode){
 if(mode==1||mode==6)return spectrum(t,symm);
 if(mode==0||mode==7||mode==8)return spectrum(t,sea);
 if(mode==5)return spectrum(t,wall);
 if(mode==9)return rgb8(plans[clamp(int(t),0,10)]);
 return spectrum(t,dayRamp);
}
struct QuadPoint {float4 position [[position]];float2 uv;};
vertex QuadPoint wholeMap(uint j[[vertex_id]]){
 float2 uv=float2(float((j<<1)&2u),float(j&2u));
 return {float4(uv*float2(2.f,-2.f)+float2(-1.f,1.f),0,1),uv};
}
inline float level_at(int2 ij,device const Column* g,constant U& u){
 return .01f*float(g[index2(clamp(ij,int2(0),int2(u.grid.xy)-1),u)].roof);
}
inline float ring_distance(float x){
 return abs(.5f-fract(.5f+x));
}
fragment float4 sitePlan(QuadPoint in[[stage_in]],constant U& u[[buffer(0)]],constant Atlas& a[[buffer(1)]],
 device const Column* terrain[[buffer(2)]],device const float4* flow[[buffer(3)]],
 device const Panel* solarData[[buffer(4)]],device const float* skyOpen[[buffer(5)]],
 device const float4* day[[buffer(6)]]){
 float2 coord=world_at(in.uv,a),xy=(coord-u.xy.xy)/u.xy.w;
 float du=a.centre.z/a.viewport.x;
 float h=a.range.z;
 uint mode=a.flags.x;
 if(!inside_plan(coord,u)){
  float hatch=step(.961f,fract((in.position.x+in.position.y)/16.f));
  return float4(rgb8(0x101920u)+.029f*hatch,1.f);
 }
 int2 p=int2(xy);int i=index2(p,u);
 Column c=terrain[i];float z=.01f*c.roof;
 int b=clamp(int(.607f+du/u.xy.w),1,7);
 float west=level_at(p-int2(b,0),terrain,u),east=level_at(p+int2(b,0),terrain,u);
 float south=level_at(p-int2(0,b),terrain,u),north=level_at(p+int2(0,b),terrain,u);
 float3 normal=normalize(float3((west-east),(south-north),2.41f*float(b)*u.xy.w));
 float lambert=dot(normal,float3(-.497f,.543f,.677f));
 float edge=clamp(max(max(west,east),max(south,north))-z,0.f,3.f);
 float dyke=clamp(z-min(min(west,east),min(south,north)),0.f,1.5f);
 float4 v=planeFlow(coord,h,u,flow);
 Panel panel=solarData[i];
 float physical=0;
 switch(mode){
  case 0:physical=length(v.xyz);break;
  case 1:physical=v.z;break;
  case 2:physical=panel.rad.z;break;
  case 3:physical=day[i].z;break;
  case 4:physical=day[i].y;break;
  case 5:physical=panel.state.x;break;
  case 6:physical=panel.state.y;break;
  case 7:physical=panel.state.w;break;
  case 8:physical=skyOpen[i];break;
  default:physical=float(c.mat);break;
 }
 float norm=mode==9?float(c.mat):(physical-a.range.x)/max(1.e-6f,a.range.y-a.range.x);
 float3 col=colour(norm,mode);
 float2 rel=in.position.xy/max(a.viewport.z,1.f);
 bool hasVoid=h>float(c.level)*.01f&&h<float(c.soffit)*.01f;
 if(mode<2){
  // Solid LBM samples are visibly separated from truly calm air.
  if((z>h&&!hasVoid)||v.w<=0.f){
   if(z>h&&!hasVoid){
    float k=.55f+.45f*clamp(z*.028f,0.f,1.f);
    col=mix(rgb8(0x384048u),rgb8(0x778187u),k);
   }else{
    col=mix(rgb8(0x283745u),rgb8(0x405568u),smoothstep(.78f,.83f,fract(.14f*(rel.x-rel.y))));
   }
  }else{
   if(mode==0&&a.flags.z>1){
    float d=ring_distance(physical/max(.125f,(a.range.y-a.range.x)*.1f));
    col*=1.f-.131f*(1.f-smoothstep(.01f,.051f,d));
   }
   if(hasVoid)col=mix(col,rgb8(0x4e7083u),.104f);
  }
 }
 // Low contrast relief from the four nearest intersections. No solar
 // inference is made from this shading. Numeric read-out is unmodified.
 float f=clamp(.89f+.163f*lambert-.093f*edge+.057f*dyke,.57f,1.148f);
 col*=mix(1.f,f,mode==9?1.f:.81f);
 if(a.flags.y>0&&c.crown>0&&c.crown*.01f>z+.3f&&u.step.z>.01f){
  float tex=noise_at(uint(i));
  float outline=0;
  for(int k=0;k<4;k++){
   int2 v0[4]={int2(-b,0),int2(b,0),int2(0,-b),int2(0,b)};
   if(terrain[index2(clamp(p+v0[k],int2(0),int2(u.grid.xy)-1),u)].crown==0)outline+=.231f;
  }
  col=mix(col,mode==9?rgb8(0x43745du):rgb8(0xadc7aeu),(.036f+.108f*tex+outline)*u.step.z);
 }
 if(a.flags.y>1){
  float grid=pow(10.f,floor(log10(113.f*du*a.viewport.z)));
  if(grid<42.f*du*a.viewport.z)grid*=5.f;
  float e=min(ring_distance(coord.x/grid),ring_distance(coord.y/grid));
  col=mix(col,float3(1.),.081f*(1.f-smoothstep(.13f,1.02f,e*grid/du)));
 }
 return float4(saturate(col),1.f);
}
struct Streak {
 float4 position [[position]];
 float4 ink;
 float side;
};
inline Streak strokes(float2 q,float2 d,float strength,float radius,float3 color,float side,constant Atlas& a){
 float2 off=float2(-d.y,d.x)*rsqrt(max(.000001f,dot(d,d)));
 float2 p=q+(off*side*radius*2.f*a.viewport.z)/a.viewport.xy;
 return {float4(p,0.f,1.f),float4(color,strength),side};
}
vertex Streak lineWind(uint id[[vertex_id]],uint k[[instance_id]],constant Atlas& a[[buffer(0)]],
 device const PathPoint* track[[buffer(1)]],device const float4* wake[[buffer(2)]]){
 uint j=id>>1;float s=(id&1u)?1.f:-1.f;
 float4 w=wake[k*12u+j];
 float2 p=in_view(w.xy,a);
 float2 before=in_view(wake[k*12u+uint(max(int(j)-1,0))].xy,a);
 float2 after=in_view(wake[k*12u+min(j+1u,11u)].xy,a);
 float2 delta=(after-before)*a.viewport.xy;
 float weight=(1.f-float(j)/11.f)*w.z*w.w;
 if(track[k].alive==0)weight=0;
 float radius=.32f+.74f*(1.f-float(j)/11.f);
 return strokes(p,delta,min(.94f,1.27f*weight),radius,float3(.964f,.992f,.937f),s,a);
}
fragment float4 traceInk(Streak p[[stage_in]]){
 return float4(p.ink.xyz,p.ink.w*(1.f-smoothstep(.33f,1.f,abs(p.side))));
}
// Sparse instantaneous vectors are useful in a paused field and at small scale.
vertex Streak arrowWind(uint id[[vertex_id]],uint k[[instance_id]],constant Atlas& a[[buffer(0)]],
 device const float4* flow[[buffer(1)]],constant U& u[[buffer(2)]]){
 float2 spacing=float2(42.f,37.f)*a.viewport.z;
 uint nx=uint(ceil(a.viewport.x/spacing.x));
 float2 point=float2(float(k%nx)+.5f+.465f*float((k/nx)%2u),float(k/nx)+.5f)*spacing;
 float2 p=point/a.viewport.xy;
 float2 world=world_at(p,a);
 float4 v=planeFlow(world,a.range.z,u,flow);
 float2 r=compass(a),up=float2(-r.y,r.x);
 float2 d=float2(dot(v.xy,r),dot(v.xy,up));
 float h=length(d);
 d*=1.f/max(h,.0001f);
 float2 n=float2(-d.y,d.x);
 float l=3.5f+19.84f*clamp(h/max(1.f,u.air.z*length(u.air.xy)),0.f,1.f);
 uint seg=id/6u;uint bit=id%6u;
 bool top=bit==1||bit==2||bit==4;
 float side=(bit==1||bit==4||bit==5)?1.f:-1.f;
 float2 a0=-d*l*.5f,a1=-a0;
 if(seg==1)a0=a1-(.311f*d+.206f*n)*l;
 if(seg==2)a0=a1-(.311f*d-.206f*n)*l;
 float2 e=top?a1:a0;
 float2 at=in_view(world,a)+2.f*a.viewport.z*e/a.viewport.xy;
 return strokes(at,a1-a0,v.w>.1f&&h>.058f?.834f:0.f,.937f,float3(.993f,.972f,.845f),side,a);
}
