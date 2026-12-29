// Probe proposed street paths against an existing walk3.ucl surface.
// Input and output are little-endian IEEE-754 floats on the Apple player host.
#include "../viewer/walk3.hpp"
#include <cstdio>
using namespace ucl_walk3;
int main(int argc,char **argv){
 Map streets;
 if(argc!=2||!streets.openFile(argv[1]))return 2;
 float v[4];
 while(std::fread(v,sizeof(float),4,stdin)==4){
   float x=v[0],y=v[1];
   float z=streets.level(x,y,v[2],.5f,.28f);
   float pair[2]={z,z> -500.f&&streets.clear(x,y,z,v[3])?1.f:0.f};
   if(std::fwrite(pair,sizeof(float),2,stdout)!=2)return 3;
 }
 return std::ferror(stdin)?4:0;
}
