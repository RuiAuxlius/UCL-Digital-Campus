// Objective-C++ core shared by the macOS instrument and the reproducible acceptance bench.
#pragma once
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include "physics.hpp"
#include <filesystem>
#include <fstream>
#include <vector>
#include <chrono>
#include <exception>
#include <iostream>
#include <cstring>
#include <sstream>
namespace UCL {
using namespace std;
using fs=std::filesystem::path;
using Buffer=id<MTLBuffer>;using Work=id<MTLComputePipelineState>;using Cmd=id<MTLCommandBuffer>;
struct Panel{float4 rad,state;};
struct Heat{float4 outer,inner;};
inline void require(bool test,const string& message){if(!test)throw runtime_error(message);}
static string loadText(fs p){ifstream f(p);require(f.good(),"Read failed for "+p.string());ostringstream s;s<<f.rdbuf();return s.str();}
static double seconds(){return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();}
// Both horizon kernels read fixed geometry, the column grid and canopy
// strength. A new clock, wind direction or thermal start does not change
// the sky opening. The buffers live on the same ordered command queue.
struct HorizonCache{
 Header domain{};
 float canopy=0.f;
 unsigned walls=0;
 bool valid=false;
 bool changed(const Header& d,float trees,unsigned count)const {
  return !valid||trees!=canopy||count!=walls||memcmp(&d,&domain,sizeof(Header))!=0;
 }
 void record(const Header& d,float trees,unsigned count){
  domain=d;canopy=trees;walls=count;valid=true;
 }
};
struct Engine{
 fs folder;
 Header head{};
 Inputs inputs;
 Uniform uniform{};
 int ticks=0,swap=0;
 double fluidTime=0.,thermalTime=0.;
 id<MTLDevice> gpu;
 id<MTLCommandQueue> queue;
 id<MTLLibrary> lib;
 Work initial,step,sky,solarF,startT,thermal;
 Work intermediate=nil;
 Buffer buf[2],terrain,mask,flow,heat,cal,materials,svf,errors;
 string region;
 HorizonCache skyCache;
 unsigned cells=0,mapsize=0;
 double allocMB=0;
 Engine(fs base,id<MTLDevice> dev=nil,string extras=""):folder(base){
  gpu=dev?dev:MTLCreateSystemDefaultDevice();
  require(gpu!=nil,"This application requires Metal.");
  queue=[gpu newCommandQueue];
  string source=loadText(folder/"compute.metal")+"\n"+extras;
  NSError *err=nil;
  MTLCompileOptions *options=[MTLCompileOptions new];
  if (@available(macOS 15.0,*))options.mathMode=MTLMathModeSafe;
  lib=[gpu newLibraryWithSource:[NSString stringWithUTF8String:source.c_str()] options:options error:&err];
  if(!lib)throw runtime_error(err.localizedDescription.UTF8String);
  initial=kernel(@"initialise");step=kernel(@"collide");sky=kernel(@"horizon");solarF=kernel(@"solarFlux");startT=kernel(@"resetHeat");thermal=kernel(@"conduction");
 }
 Work kernel(NSString* name){
  NSError *err=nil;
  id<MTLFunction> fn=[lib newFunctionWithName:name];
  require(fn!=nil,string("Missing kernel ")+name.UTF8String);
  Work p=[gpu newComputePipelineStateWithFunction:fn error:&err];
  if(!p)throw runtime_error(err.localizedDescription.UTF8String);
  return p;
 }
 Buffer block(size_t len,bool shared=true,NSString *s=@"Field"){
  Buffer b=[gpu newBufferWithLength:len options:shared?MTLResourceStorageModeShared:MTLResourceStorageModePrivate];
  require(b!=nil,"Metal allocation failed");
  b.label=s;allocMB+=len*.000001;return b;
 }
 #include "wall_buffer.hpp"
 void clear(){
  skyCache.valid=false;
  clearWalls();
  buf[0]=nil;buf[1]=nil;terrain=nil;mask=nil;flow=nil;heat=nil;cal=nil;materials=nil;svf=nil;errors=nil;allocMB=0.;
 }
 void load(const string& key,Inputs p){
  clear();region=key;inputs=p;
  ifstream input;
  if(!p.test){
   input.open(folder/"assets"/(key+".grid"),ios::binary);
   require(input.good(),"Cannot load "+key+".grid");
   input.read((char*)&head,sizeof(head));
   require(input.good()&&head.magic==0x55434c33&&head.nfield==5,"Invalid field format");
   require(head.w>0&&head.h>0&&head.w<=2048&&head.h<=2048&&head.extra>=2&&head.extra<=8&&head.nz>0&&head.nz<=86,"Invalid grid dimensions");
  }else if(p.test==2) head={0x55434c33,16,12,6,2,5,0,0,1,.5};
  else head={0x55434c33,200,112,24,2,5,0,0,1,.5};
  mapsize=head.w*head.h;cells=mapsize*head.nz/(head.extra*head.extra);
  require(cells<=4600000,"Field resolution is too high for the 8 GB build");
  terrain=block(mapsize*sizeof(Column),true,@"Blender surface");
  if(!p.test){input.read((char*)terrain.contents,mapsize*sizeof(Column));require(input.good(),"Incomplete geometry");}
  else memset(terrain.contents,0,terrain.length);
  mask=block(cells,true,@"Solid and crown fraction");
  flow=block(cells*sizeof(float4),true,@"Velocity / density");
  heat=block(mapsize*sizeof(Heat),true,@"Through thickness");
  cal=block(mapsize*sizeof(Panel),true,@"Surface balance");
  svf=block(mapsize*sizeof(float),true,@"Hemispherical opening");
  errors=block(32,true,@"Stability alarm");
  materials=block(sizeof(catalog(p.insulation)));memcpy(materials.contents,catalog(p.insulation).data(),materials.length);
  for(int i=0;i<2;i++)buf[i]=block(cells*19*2,false,@"D3Q19 deviation");
  uniform=pack(inputs,head,0);
 }
 void run(Cmd c,Work k,initializer_list<Buffer> bs,bool is3=false){
  id<MTLComputeCommandEncoder> e=[c computeCommandEncoder];
  [e setComputePipelineState:k];[e setBytes:&uniform length:sizeof(Uniform) atIndex:0];
  unsigned i=1;
  for(Buffer b:bs){[e setBuffer:b offset:0 atIndex:i];i++;}
  MTLSize area=is3?MTLSizeMake(uniform.n.x,uniform.n.y,uniform.n.z):MTLSizeMake(head.w,head.h,1);
  MTLSize group=is3?MTLSizeMake(32,4,1):MTLSizeMake(16,8,1);
  [e dispatchThreads:area threadsPerThreadgroup:group];[e endEncoding];
 }
 void encode(Cmd c,int steps,int thermSteps,float dt,bool refresh,bool resetWind,bool resetT,bool horizon){
  uniform=pack(inputs,head,dt);
  uniform.control.w=float(wallCount);
  if(resetWind){
   ticks=swap=0;fluidTime=0;
   id<MTLBlitCommandEncoder> bl=[c blitCommandEncoder];[bl fillBuffer:errors range:NSMakeRange(0,errors.length) value:0];[bl endEncoding];
   run(c,initial,{terrain,mask,buf[0],flow},true);
  }
  for(int i=0;i<steps;i++){
   Work work=(intermediate&&i+1<steps)?intermediate:step;
   run(c,work,{mask,buf[swap],buf[1-swap],flow,errors},true);
   swap=1-swap;ticks++;fluidTime+=head.dx/uniform.air.z;
  }
  // load() invalidates the cache even for replacement geometry of the
  // same dimensions. Synthetic callers editing columns in place can set
  // skyCache.valid=false. An added sidecar also changes the cache key.
  if(skyCache.changed(head,inputs.canopy,wallCount)){
   if(wallCount)wallRun(c,frontSky,{terrain,wallRows,wallSVF});
   run(c,sky,{terrain,svf});
   skyCache.record(head,inputs.canopy,wallCount);
   refresh=true;
  }
  refresh=refresh||horizon;
  if(refresh)run(c,solarF,{terrain,cal,svf});
  if(refresh&&wallCount)wallRun(c,frontSun,{terrain,wallRows,wallSVF,cal,wallCal,materials});
  if(resetT&&wallCount)wallRun(c,frontStart,{wallHeat,wallCal});
  if(resetT){thermalTime=0.;run(c,startT,{terrain,heat,cal});}
  for(int i=0;i<thermSteps;i++){run(c,thermal,{terrain,heat,cal,materials,flow,svf});
   if(wallCount)wallRun(c,frontHeat,{wallRows,wallHeat,wallCal,materials,flow,wallSVF});
   thermalTime+=dt;
  }
 }
 double advance(int ticks,int thermSteps=0,float dt=0,bool refresh=false,bool reset=false){
  @autoreleasepool{
   Cmd c=[queue commandBuffer];encode(c,ticks,thermSteps,dt,refresh||reset,reset,reset,reset);[c commit];[c waitUntilCompleted];
   if(c.error)throw runtime_error(c.error.localizedDescription.UTF8String);
   return c.GPUEndTime-c.GPUStartTime;
  }
 }
 int alarms()const{return *static_cast<int*>(errors.contents);}
 unsigned pixel(float x,float y)const{
  int i=clamp(int(floorf((x-head.x)/head.ds)),0,head.w-1),j=clamp(int(floorf((y-head.y)/head.ds)),0,head.h-1);
  return i+head.w*j;
 }
 unsigned index(unsigned p,float z)const{
  return p%head.w/head.extra+p/head.w/head.extra*uniform.n.x+clamp(int(floorf(z/head.dx)),0,head.nz-1)*uniform.n.w;
 }
};
}

