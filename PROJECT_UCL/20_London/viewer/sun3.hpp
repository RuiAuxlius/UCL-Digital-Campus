// Astronomical, local-site forcing. Dusk and night keep a cool sky fill.
#pragma once
#include "../climate/physics.hpp"
struct Air3 {
 static void daylight(U& u,int mode,float skyTime,bool east){
  struct Condition {int day;float hour,sun,clear,blue,sky,exposure;};
  const Condition keys[]={
   {251,15.931,.788,.18,.016,.941,1.061},  // late shower
   {204,16.78,1.481,.91,.05,1.04,.94},
   {280,16.017,1.377,.43,.521,.817,1.174},
   {286,17.46,.014,.0,.93,.353,1.238},
   {286,21.2,.0,.0,1.,.059,1.106},
   {154,13.6,.176,.0,.0,.964,1.048},
   {291,15.46,.082,.0,.021,.677,1.03},
   {18,9.5,.744,.152,.19,.773,1.11},
   {17,11.43,.143,.0,.0,.866,.979},
   {98,10.68,1.26,.59,.04,.966,1.028}};
  mode=std::clamp(mode,0,9);
  auto c=keys[mode];
  if(skyTime>=0.f){c.day=250;c.hour=fmodf(skyTime,24.f);}
  UCL::Inputs in;in.day=c.day;in.utc=c.hour;
  auto s=UCL::solar(in);
  float3 sun=s.beam;
  if(east){float x=sun.x,y=sun.y;sun.x=x*UCL::c55+y*UCL::s55;sun.y=-x*UCL::s55+y*UCL::c55;}
  if(skyTime>=0.f){
   float bright=smooth(-6.3,9.1,s.elev),disk=smooth(-.2f,11.3f,s.elev);
   c.sky=.053f+.951f*bright;c.sun=(.59f+.966f*sqrtf(std::max(0.f,sun.z)))*disk;
   c.blue=1.f-smooth(1.,27.,s.elev);c.clear=.905f*smooth(3.,26.,s.elev);
   c.exposure=1.097f+.194f*4.f*bright*(1.f-bright)-.105f*bright;
  }
  if(s.elev<0.)c.sun=0.;
  sun.z=std::max(.042f,sun.z);sun=normalize(sun);
  u.cam.eye.w=-float(mode);u.sun={sun.x,sun.y,sun.z,c.sun};u.mood={c.clear,c.blue,c.sky,c.exposure};
 }
};
static float4x4 sunCamera3(float3 L,float3 anchor,float span){
 auto right=normalize(cross(float3{0,0,1},L)),up=cross(L,right);
 float depth=std::max(440.f,3.6f*span);
 float4 row1={right.x/span,right.y/span,right.z/span,-dot(anchor,right)/span};
 float4 row2={up.x/span,up.y/span,up.z/span,-dot(anchor,up)/span};
 float4 row3={-L.x/depth,-L.y/depth,-L.z/depth,.5f+dot(anchor,L)/depth};
 return transpose(float4x4(row1,row2,row3,float4{0,0,0,1}));
}
static Pass shadowOverlay(Cmd cmd,T map,D depth){
 auto r=[MTLRenderPassDescriptor renderPassDescriptor];
 r.depthAttachment.texture=map;r.depthAttachment.loadAction=MTLLoadActionLoad;r.depthAttachment.storeAction=MTLStoreActionStore;
 auto encoder=[cmd renderCommandEncoderWithDescriptor:r];[encoder setDepthStencilState:depth];
 [encoder setDepthBias:.000009f slopeScale:1.18f clamp:.0017f];
 return encoder;
}

