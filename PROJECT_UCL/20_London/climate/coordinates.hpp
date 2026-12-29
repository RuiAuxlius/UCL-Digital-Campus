// Mac and Metal share a plan with its visual origin at the top left.
// The plan can turn from the college axis to grid/true north without changing the solver.
#pragma once
#include "physics.hpp"
#include <vector>
namespace UCL {
struct Plan {
 float2 centre={0,-8};
 float width=256;              // metric width of the visible map
 float angle=0;
 float2 size={1024,768};      // viewport pixels or logical points
 float2 right()const{return {cosf(angle),sinf(angle)};}
 float2 up()const{return {-sinf(angle),cosf(angle)};}
 float2 heading(float2 a)const{return {simd_dot(a,right()),-simd_dot(a,up())};}
 float2 fromWorld(float2 v)const{return .5f*size+heading(v-centre)*(size.x/width);}
 float2 toWorld(float2 p)const{
  float2 r=(p-.5f*size)*(width/size.x);
  return centre+right()*r.x-up()*r.y;
 }
 void pan(float2 start,float2 end){centre+=toWorld(start)-toWorld(end);}
 void zoom(float2 where,float factor,const Header& h){
  float2 old=toWorld(where);
  width=std::clamp(width*factor,h.ds*38.f,h.ds*h.w*2.45f);
  centre+=old-toWorld(where);
  keep(h);
 }
 void north(bool on){angle=on?atan2f(s55,c55):0;}
 float2 domain(const Header& h)const{return {h.ds*h.w,h.ds*h.h};}
 float2 origin(const Header& h)const{return {h.x,h.y};}
 void keep(const Header& h){centre=simd_clamp(centre,origin(h),origin(h)+domain(h));}
 bool inside(float2 p,const Header& h)const{
  auto a=p-origin(h),b=domain(h);
  return a.x>=0&&a.y>=0&&a.x<b.x&&a.y<b.y;
 }
 void fit(const Header& h){
  float2 q=domain(h);
  centre=origin(h)+q*.5f;
  width=1.015f*std::max(fabsf(right().x)*q.x+fabsf(right().y)*q.y,
    (fabsf(up().x)*q.x+fabsf(up().y)*q.y)*size.x/size.y);
 }
 float scaleBar(float minPixels)const{
  float m=width/size.x*minPixels;
  float t=powf(10,floorf(log10f(m)));
  return (m<=t?1.f:m<=2*t?2.f:m<=5*t?5.f:10.f)*t;
 }
};
struct Cartography {
 float4 centre; // local east, north, width, angle
 float4 viewport; // physical width/height, backing scale, elapsed trail time
 float4 range; // floor, ceiling, plane height, exposure
 uint4 flags; // field, show canopy, show vectors, number of seeds
 float4 tracer; // delta seconds, width, wind simulation time, upper profile
};
static_assert(sizeof(Cartography)==80);
struct Trace {float2 position,prior;float age,life,noise,alive;};
static_assert(sizeof(Trace)==32);
enum Sheet {Speed,Vertical,AllSky,Exposure,SunHours,Temperature,Flux,Convection,SkyView,Tissue};
}

