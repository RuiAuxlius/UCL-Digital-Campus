// Shared rendering context. The inspector and the reproducible, windowless
// bench run the same Metal functions. A frame sees just one complete state.
#pragma once
#include "engine.hpp"
#include "coordinates.hpp"
#include <iomanip>
#include <array>
#include <vector>
#include <memory>
namespace UCL {
using Render=id<MTLRenderPipelineState>;
using Tex=id<MTLTexture>;
struct Probe {
 bool valid=false,solid=false,voidBelow=false;
 int facade=-1;float outward=0.f;
 unsigned mat=0,cell=0,node=0;
 float2 xy; float height=0,slice=0,crown=0,svf=0;
 float4 velocity,day;
 Heat distribution;Panel panel;
 float speed()const{return simd_length(velocity.xyz);}
};
struct ClockRate {
 int windSteps=2,heatSteps=1,skySteps=2;
 float heatSeconds=15.f;
 bool sunMoves=false;
};
struct Field{
 Engine e;
 ForcingClock timeOfDay;
 Plan plan;
 Work trace,pass,accumulate;
 Buffer reflected,dayPanels,wallEnergy;
 Render base,wind,arrows;
 Buffer paths,tail,energy;
 Sheet mode=Speed;
 int arrowsMode=1;
 int canopy=1;
 int seeds=6400;
 unsigned skyIntervals=48,completedSky=0;
 float plane=1.5f;
 bool needsSky=true,needsSun=true,needsWind=true,needsHeat=true,needsPaths=true,needsDay=true;
 double particleTime=0;
 float lastGPU=0;
 int frames=0;
 double heatDelta=0;
 Cartography uniforms{};
 explicit Field(fs where,id<MTLDevice> gpu=nil):e(where,gpu,loadText(where/"atlas.metal")){
  trace=e.kernel(@"tracePlan");pass=e.kernel(@"sunInterval");accumulate=e.kernel(@"facadeInterval");
  base=make(@"wholeMap",@"sitePlan",false);
  wind=make(@"lineWind",@"traceInk",true);
  arrows=make(@"arrowWind",@"traceInk",true);
 }
 Render make(NSString* v,NSString* f,bool blend){
  auto p=[MTLRenderPipelineDescriptor new];
  p.vertexFunction=[e.lib newFunctionWithName:v];
  p.fragmentFunction=[e.lib newFunctionWithName:f];
  auto col=p.colorAttachments[0];
  col.pixelFormat=MTLPixelFormatBGRA8Unorm;
  if(blend){
   col.blendingEnabled=YES;
   col.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;col.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
   col.sourceAlphaBlendFactor=MTLBlendFactorOne;col.destinationAlphaBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
  }
  NSError *err=nil;
  auto pipe=[e.gpu newRenderPipelineStateWithDescriptor:p error:&err];
  if(!pipe)throw runtime_error(err.localizedDescription.UTF8String);
  return pipe;
 }
 void reset(){
  needsSky=needsSun=needsWind=needsHeat=needsPaths=needsDay=true;
  particleTime=heatDelta=0;completedSky=0;
 }
 void region(string key,Inputs a){
  paths=nil;tail=nil;energy=nil;
  reflected=dayPanels=wallEnergy=nil;
  e.load(key,a);e.walls();timeOfDay.sync(a);
  if(e.wallCount){
   reflected=e.block(e.mapsize*sizeof(Panel),false,@"Daily reflection from ground");
   dayPanels=e.block(e.wallCount*sizeof(Panel),false,@"Hourly wall plane");
   wallEnergy=e.block(e.wallCount*sizeof(float4),true,@"Daily façade exposure");
  }
  energy=e.block(e.mapsize*sizeof(float4),true,@"Daily radiation");
  paths=e.block(24576*sizeof(Trace),false,@"Flow tracers");
  tail=e.block(24576*12*sizeof(float4),false,@"Path histories");
  plan.fit(e.head);
  plane=max(1.5f,e.head.dx*.5f);
  reset();
 }
 void set(const Inputs& a,bool fromClock=false){
  auto& p=e.inputs;
  if(!fromClock&&(p.year!=a.year||p.day!=a.day||p.utc!=a.utc))timeOfDay.sync(a);
  bool trees=p.canopy!=a.canopy;
  bool atmosphere=p.cloud!=a.cloud||p.day!=a.day||p.year!=a.year;
  if(trees)needsSky=true;
  if(atmosphere||trees){needsDay=true;completedSky=0;}
  if(atmosphere||trees||p.utc!=a.utc||p.meteoDNI!=a.meteoDNI||p.meteoDHI!=a.meteoDHI)needsSun=true;
  if(trees||p.wind!=a.wind||p.from!=a.from||p.tau!=a.tau)needsWind=needsPaths=true;
  if(p.insulation!=a.insulation){
   memcpy(e.materials.contents,catalog(a.insulation).data(),e.materials.length);needsHeat=true;
  }
  p=a;
 }
 bool daily()const{return mode==Exposure||mode==SunHours;}
 void height(float h){plane=std::clamp((floorf(h/e.head.dx)+.5f)*e.head.dx,e.head.dx*.5f,(e.head.nz-.5f)*e.head.dx);needsPaths=true;}
 float2 range()const{
  auto x=e.inputs;
  switch(mode){
   case Speed:return {0.f,max(2.f,roundf(1.65f*x.wind))};
   case Vertical:{float h=max(1.f,.42f*x.wind);return {-h,h};}
   case AllSky:return {0.f,1000.f};
   case Exposure:return {0.f,8.f};
   case SunHours:return {0.f,18.f};
   case Temperature:return {x.ext-8.f,x.ext+22.f};
   case Flux:return {-60.f,60.f};
   case Convection:return {5.7f,45.7f};
   case SkyView:return {0.f,1.f};
   case Tissue:return {0.f,10.f};
  }
  return {0,1};
 }
 void clear(Cmd c,initializer_list<Buffer> buffers){
  auto b=[c blitCommandEncoder];
  for(Buffer x:buffers)[b fillBuffer:x range:NSMakeRange(0,x.length) value:0];
  [b endEncoding];
 }
 // Half-hour midpoints. Global meteo observations are deliberately ignored
 // for a day integral. Use one fixed cloud fraction for the whole scenario.
 void advanceDay(Cmd c,unsigned count){
  if(needsDay){completedSky=0;clear(c,{energy});if(e.wallCount)clear(c,{wallEnergy});needsDay=false;}
  auto a=e.inputs;
  float dt=24.f/float(skyIntervals);
  Uniform keep=e.uniform;
  while(completedSky<skyIntervals&&count>0){
   a.utc=(completedSky+.5f)*dt;completedSky++;
   a.meteoDNI=a.meteoDHI=-1.f;
   if(solar(a).elev<=0)continue;
   e.uniform=pack(a,e.head,0);
   e.uniform.control.y=dt;e.uniform.control.w=e.wallCount;
   e.run(c,pass,{e.terrain,e.svf,energy,e.wallCount?reflected:e.cal});
   if(e.wallCount){
    e.wallRun(c,e.frontSun,{e.terrain,e.wallRows,e.wallSVF,reflected,dayPanels,e.materials});
    e.wallRun(c,accumulate,{dayPanels,wallEnergy});
   }
   --count;
  }
  e.uniform=keep;
 }
 // Thermal time and airflow time are independent. Optional moving-sun mode
 // advances the UTC forcing with heat time. A fixed sun tests a steady input.
 void advance(Cmd c,ClockRate rate){
  const bool resetFlow=needsWind;
  if(rate.sunMoves&&rate.heatSteps){
   Inputs a=e.inputs;
   timeOfDay.advance(a,double(rate.heatSeconds)*rate.heatSteps);
   set(a,true);
  }
  if(needsPaths||resetFlow){clear(c,{paths,tail});particleTime=0.;}
  int thermal=rate.heatSteps;
  if(needsHeat&&!thermal)thermal=1;
  if(needsHeat)heatDelta=0.;
  e.encode(c,rate.windSteps,thermal,rate.heatSeconds,needsSun||needsSky,needsWind,needsHeat,needsSky);
  heatDelta+=thermal*rate.heatSeconds;
  advanceDay(c,rate.skySteps);
  needsSky=needsSun=needsWind=needsHeat=needsPaths=false;
 }
 void prepare(int w,int h,float scale,float dt){
  auto r=range();
  uniforms.centre={plan.centre.x,plan.centre.y,plan.width,plan.angle};
  uniforms.viewport={float(w),float(h),scale,float(particleTime)};
  uniforms.range={r.x,r.y,plane,1.f};
  uniforms.flags={unsigned(mode),unsigned(canopy),unsigned(arrowsMode),unsigned(seeds)};
  uniforms.tracer={dt,0.f,float(e.fluidTime),0.f};
 }
 void streaks(Cmd c){
  auto q=[c computeCommandEncoder];
  [q setComputePipelineState:trace];
  [q setBytes:&e.uniform length:sizeof(Uniform) atIndex:0];
  [q setBytes:&uniforms length:sizeof(Cartography) atIndex:1];
  [q setBuffer:e.flow offset:0 atIndex:2];[q setBuffer:paths offset:0 atIndex:3];
  [q setBuffer:tail offset:0 atIndex:4];
  [q dispatchThreads:MTLSizeMake(seeds,1,1) threadsPerThreadgroup:MTLSizeMake(128,1,1)];
  [q endEncoding];
 }
 void draw(Cmd c,MTLRenderPassDescriptor* desc){
  auto q=[c renderCommandEncoderWithDescriptor:desc];
  [q setRenderPipelineState:base];
  [q setFragmentBytes:&e.uniform length:sizeof(Uniform) atIndex:0];
  [q setFragmentBytes:&uniforms length:sizeof(Cartography) atIndex:1];
  unsigned i=2;
  for(Buffer b:{e.terrain,e.flow,e.cal,e.svf,energy})[q setFragmentBuffer:b offset:0 atIndex:i++];
  [q drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
  if(mode<=Vertical&&arrowsMode){
   [q setVertexBytes:&uniforms length:sizeof(Cartography) atIndex:0];
   if(arrowsMode==1||arrowsMode==3){
    [q setRenderPipelineState:wind];[q setVertexBuffer:paths offset:0 atIndex:1];
    [q setVertexBuffer:tail offset:0 atIndex:2];
    [q drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:24 instanceCount:seeds];
   }
   if(arrowsMode>=2){
    [q setRenderPipelineState:arrows];
    [q setVertexBuffer:e.flow offset:0 atIndex:1];[q setVertexBytes:&e.uniform length:sizeof(Uniform) atIndex:2];
    int n=int(ceilf(uniforms.viewport.x/(42.f*uniforms.viewport.z))*ceilf(uniforms.viewport.y/(37.f*uniforms.viewport.z)));
    [q drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:18 instanceCount:n];
   }
  }
  [q endEncoding];
 }
 float finish(Cmd c){
  [c commit];[c waitUntilCompleted];
  if(c.error)throw runtime_error(c.error.localizedDescription.UTF8String);
  frames++;
  lastGPU=1000.f*(c.GPUEndTime-c.GPUStartTime);
  return lastGPU;
 }
 #include "facade_probe.hpp"
 Probe probe(float2 xy)const{
  Probe g{};g.xy=xy;
  if(!plan.inside(xy,e.head))return g;
  unsigned p=e.pixel(xy.x,xy.y),j=e.index(p,plane);
  Column terrain=((Column*)e.terrain.contents)[p];
  g.cell=p;g.node=j;
  g.height=.01f*terrain.roof;g.crown=.01f*terrain.crown;g.mat=terrain.mat;
  g.slice=plane;g.velocity=((float4*)e.flow.contents)[j];
  g.voidBelow=terrain.level*.01f<plane&&terrain.soffit*.01f>plane;
  g.solid=((uint8_t*)e.mask.contents)[j]==255||g.velocity.w<=0||(!g.voidBelow&&g.height>plane);
  g.svf=((float*)e.svf.contents)[p];g.panel=((Panel*)e.cal.contents)[p];
  g.day=((float4*)energy.contents)[p];g.distribution=((Heat*)e.heat.contents)[p];
  g.valid=true;
  return g;
 }
};
}
