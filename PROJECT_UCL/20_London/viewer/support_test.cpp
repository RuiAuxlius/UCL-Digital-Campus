// Tests visual contact support on the exact native camera track.
// Build on Apple Silicon with "xcrun clang++ -std=c++17 -O2 viewer/support_test.cpp".
#include "walk3.hpp"
#include "support3.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <vector>
using namespace std;
int main(int argc,char** argv) {
 if(argc<3)return 2;
 ucl_walk3::Map map;if(!map.load(argv[1]))return 3;
 for(int a=2;a<argc;a++){
  ifstream f(argv[a],ios::binary);
  float px=0,py=0,pz=-100;
  int frame=0,rebuild=0,n=0,joint=0,gaps=0,safe=0;
  float zmin=99.f,zmax=-99.f;
  bool unsupported=false;
  float r[36];
  while(f.read((char*)r,144)){
   ++frame;
   float x=r[32],y=r[33],h=r[34];
   float z=ucl_shade3::floor(map,x,y,h-1.63f,map.covered({x,y,h}));
   if(z< -500.f){
    if(!unsupported)++gaps;
    unsupported=true;
    continue;
   }
   unsupported=false;
   n++;
   if(!ucl_shade3::current(pz,z,hypotf(x-px,y-py))){
    px=roundf(x/8)*8;py=roundf(y/8)*8;pz=z;
    rebuild++;
   }
   if(frame>=1672&&frame<=1830){
    float level=map.level(x,y,h-1.63f,.75f,.39f);
    if(level+0.055f<pz)joint++;
    zmin=min(zmin,pz);zmax=max(zmax,pz);++safe;
   }
  }
  if(!frame)return 4;
  cout<<argv[a]<<" support "<<n<<"/"<<frame<<" fills "<<rebuild<<" unsupported sections "<<gaps<<", frames 1672-1830: "<<safe<<" on "<<zmin<<" ... "<<zmax<<" (raised over base "<<joint<<")\n";
  if(string(argv[a]).find("/route_116.ucl")!=string::npos&&
    (safe!=159||zmin<5.435f||zmax>5.464f||joint<124))return 5;
 }
}
