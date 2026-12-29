// Camera-dependent resolution and stationary spatial sampling. Every
// texture set uses the selected sensor shape (9:16 only for portrait jobs).
#pragma once
#include "travel3.hpp"
struct Optics3{
 Travel3 motion;
 // Only the main and planar-camera z buffers are cleared and discarded
 // within one render pass. Shadow, occupancy and sampled distance stay stored.
 // https://developer.apple.com/documentation/metal/mtlstoragemode/memoryless
 #if defined(LONDON_BENCH_TILE)
 inline static bool tileDepth=false;
 static T localZ(int width,int height){
  if(tileDepth&&[gpu supportsFamily:MTLGPUFamilyApple1]){
   auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:DEP width:width height:height mipmapped:NO];
   d.usage=MTLTextureUsageRenderTarget;
   d.storageMode=MTLStorageModeMemoryless;
   if(auto attachment=[gpu newTextureWithDescriptor:d])return attachment;
  }
  return surface(width,height,DEP);
 }
 #else
 static T localZ(int w,int h){return surface(w,h,DEP);}
 #endif
 struct Plates{
  T normals=nil,col=nil,depth=nil,reflection=nil,reflectDepth=nil,post=nil;
  T samples[2]={nil,nil};
  int width=0,height=0;
  void size(int w,int h){
   if(width==w&&height==h&&normals)return;
   *this=Plates{};
   width=w;height=h;
   normals=surface(w,h,RGB);col=surface(w,h,RGB);depth=localZ(w,h);
   reflection=surface(w/2,h/2,RGB);reflectDepth=localZ(w/2,h/2);
   post=surface(w,h,OUT);
  }
 };
 Plates cruise,study,print;
 P gather=nil,sharpen=nil;
 int serial=0,lastMode=-1;
 int preset=0;
 bool still=false,snapshot=false;
 Shot previous{};
 float lastHour=-10;
 double changed=0;
 void load(MTLPixelFormat format){
  motion.load(format);
  gather=pipeline(@"screenQuad",@"stillGather3",OUT);
  sharpen=pipeline(@"screenQuad",@"stillPrint3",format);
 }
 int choose(const Shot& camera,double now,bool moving,bool field){
  bool same=memcmp(&previous.vp,&camera.vp,sizeof(camera.vp))==0;
  if(!same||moving||field)changed=now;
  previous=camera;
  bool pause=now-changed>.36&&!field;
  if(still!=pause){still=pause;serial=0;}
  const int travel[]={1440,1248,1920},rest[]={2304,1664,2560};
  return still?rest[preset]:travel[preset];
 }
 void invalidate(){motion.reset();serial=0;lastMode=-1;changed=CACurrentMediaTime();}
 void sample(U& u,int mode,float hour){
  if(mode!=lastMode||fabsf(hour-lastHour)>.012f)serial=0;
  lastMode=mode;lastHour=hour;
  // Rotated 4-sample grid followed by a complementary quarter rotation.
  const float2 offsets[]={{-.375f,-.125f},{.375f,.125f},{.125f,-.375f},{-.125f,.375f},
                           {.125f,.375f},{-.125f,-.375f},{.375f,-.125f},{-.375f,.125f}};
  float2 off=offsets[serial&7]*float2{2.f/W,-2.f/H};
  for(auto& col:u.cam.vp.columns){col.x+=off.x*col.w;col.y+=off.y*col.w;}
  u.cam.inv=inverse(u.cam.vp);
 }
 Plates& active(){return snapshot?print:still?study:cruise;}
 T process(Cmd cb,T post,T col){
  auto& a=active();
  if(!a.samples[0])for(auto& t:a.samples)t=surface(W,H,OUT);
  float n=float(std::min(serial,snapshot?7:5));
  float2 mix={n/(1.f+n),float(snapshot)};
  auto dst=a.samples[serial&1],src=a.samples[1-(serial&1)];
  auto pass=begin(cb,gather,dst,nil,nil,nil);
  [pass setFragmentTexture:post atIndex:0];[pass setFragmentTexture:src atIndex:1];
  [pass setFragmentTexture:col atIndex:2];[pass setFragmentBytes:&mix length:sizeof(mix) atIndex:1];
  [pass drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[pass endEncoding];
  serial=(serial==65535?8:serial+1);return dst;
 }
};
