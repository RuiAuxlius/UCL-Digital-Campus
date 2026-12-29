#include "coordinates.hpp"
#include <cmath>
#include <iostream>
#include <cassert>
int main(){
 using namespace UCL;
 float worst=0;
 for(int n=0;n<4;n++){
  Plan p; p.size={1200,749};
  Header h={0x55434c33,1024,768,52,4,5,-128,-104,1,.25};
  p.north(n%2);if(n==2)p.angle=1.517;
  p.fit(h);
  for(int y=0;y<=18;y++)for(int x=0;x<=25;x++){
   float2 a={h.x+10.f*x,h.y+10.f*y};
   auto b=p.fromWorld(a),r=p.toWorld(b);
   assert(b.x>=0&&b.y>=0&&b.x<p.size.x&&b.y<p.size.y);
   worst=std::max(worst,simd_length(r-a));
  }
  if(n%2){
   auto north=p.heading(gridVector(0.0)),east=p.heading(gridVector(90.0));
   assert(fabsf(north.x)<.0001f&&north.y<-.9999f&&fabsf(east.y)<.0001f&&east.x>.9999f);
  }
  auto a=p.fromWorld({22,-14});p.zoom(a,.421,h);
  auto b=p.toWorld(a);assert(simd_length(b-float2{22,-14})<.0001f);
 }
 assert(worst<.0001f);std::cout<<"1,976 plan round-trips • maximum drift "<<worst<<" m\n";
}
