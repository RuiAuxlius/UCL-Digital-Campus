// Bloomsbury Field Lab • SI boundary conditions and astronomical forcing.
// No internet connection is needed. The experiment can be reproduced from a date and controls.
#pragma once
#include <cmath>
#include <array>
#include <algorithm>
#include <string>
#include <cstdint>
#include <ctime>
#include <simd/simd.h>
namespace UCL {
using simd::float4;
using simd::float3;
using simd::float2;
using simd::uint4;
constexpr double pi=M_PI, rad=M_PI/180.;
constexpr double latitude=51.52466016234983, longitude=-.13369609291339069;
constexpr double s55=.8260982944957639,c55=.5635260489375714;
struct Column {uint16_t roof,crown,mat,level,soffit;};
struct Header {int magic,w,h,nz,extra,nfield;float x,y,dx,ds;};
struct Uniform {
 uint4 n;   // nx, ny, nz, xy
 uint4 grid;// fine w,h,scale,total cell count
 float4 xy; // origin x,y, lattice cell size, solar cell size
 float4 air;// incident velocity at 10m in lattice units x,y, dx/dt in m/s, power law exponent
 float4 sun;// toward sun x,y,z, direct normal in W/m²
 float4 T;  // dry bulb C, indoor C, ground C, horizontal diffuse W/m²
 float4 step; // heat seconds, sky temp depression K, canopy strength, tau+
 float4 control; // mode 0 district, 1 uniform test, 2 heated wall, 3 isolated obstacle, no. flow steps, cloud index, canopy LAI scale
};
struct Material {
 float4 k0,k1;       // conductivity W/mK
 float4 cap0,cap1;   // volumetric heat capacity J/m³K
 float4 dim0,dim1;   // thickness m
 float4 surface;     // SW absorptivity, LW emissivity, back-side U film, unused
};
static_assert(sizeof(Column)==10 && sizeof(Header)==40 && sizeof(Uniform)==128 && sizeof(Material)==112);
enum { Stone,Asphalt,Soil,Brick,Slate,Conc,Glass,Metal,Timber,Water,Test,Facade };
static const char* matnames[]={"Stone paving","Asphalt","Soil & grass","Brick","Slate","Concrete","Glass","Sheet metal","Timber","Water","Control slab","Masonry wall"};
static const char* matnamesCN[]={"石材铺面","沥青","草地与土壤","砖","板岩","混凝土","玻璃","金属板","木材","水面","检验平板","石砌外墙"};
struct Layer {float depth,k,cap;}; // J/(m³K)
inline Material multi(Layer a,Layer b,Layer c,float alpha,float em,float inside) {
 return {{a.k,a.k,b.k,b.k},{c.k,c.k,c.k,c.k},
         {a.cap,a.cap,b.cap,b.cap},{c.cap,c.cap,c.cap,c.cap},
         {a.depth*.5f,a.depth*.5f,b.depth*.5f,b.depth*.5f},{c.depth*.25f,c.depth*.25f,c.depth*.25f,c.depth*.25f},
         {alpha,em,inside,0}};
}
// Representative dry assemblies. No monitoring instruments on campus are assumed.
inline std::array<Material,12> catalog(float insulation=.078f) {
 Layer ground={.46,1.24,1.8e6},substrate={.12,1.21,1.62e6};
 Layer lining={.105,1.33,1.96e6},ins={insulation,.041,4.9e4};
 return {{
 multi({.07,1.46,2.11e6},substrate,ground,.59,.934,8.f),
 multi({.063,.83,1.98e6},substrate,ground,.887,.951,8.f),
 multi({.04,.46,1.39e6},{.14,.86,1.71e6},ground,.747,.971,8.f),
 multi({.104,.74,1.619e6},ins,lining,.695,.916,7.7f),
 multi({.017,2.01,2.097e6},ins,lining,.798,.911,7.7f),
 multi({.074,1.712,2.05e6},ins,lining,.655,.907,7.7f),
 multi({.006,1.,1.913e6},{.016,.092,1260.},{.008,1.,1.91e6},.237,.839,7.7f),
 multi({.004,44.,3.644e6},ins,lining,.457,.684,7.7f),
 multi({.033,.146,1.19e6},ins,{.039,.155,1.108e6},.652,.935,7.7f),
 multi({.04,.6,4.18e6},{.14,.6,4.18e6},ground,.892,.953,8.f),
 multi({.05,1.,2e6},{.05,1.,2e6},{.1,1.,2e6},0,0,10.f),
 multi({.112,1.46,2.11e6},ins,lining,.564,.919,7.7f)
 }};
}
struct Inputs {
 int year=2026,day=165;
 float utc=13.5f; // decimal UTC, independent of system time zone
 float wind=4.5f,from=237.f,cloud=.27f,ext=17.5f,room=21.f,ground=13.f,insulation=.078f,canopy=.87f;
 float meteoDNI=-1,meteoDHI=-1;
 float tau=.517f;
 int test=0;
};
struct Sun {double elev,bearing,declination,minutes,DNI,DHI;float3 beam;};
inline bool leap(int y){return y%4==0 && (y%100 || y%400==0);}
// Keep the fractional UTC accumulator in double precision. Deriving an hour
// by repeatedly adding 15/3600 to a float drifts across a day on the CPU.
struct ForcingClock {
 double seconds=0.;
 void sync(const Inputs& now){seconds=3600.*now.utc;}
 void advance(Inputs& a,double delta){
  seconds+=delta;
  while(seconds>=86400.-1.e-7){
   seconds=std::max(0.,seconds-86400.);
   if(++a.day>365+leap(a.year)){a.day=1;++a.year;}
  }
  a.utc=std::min(float(seconds/3600.),23.999998f);
  a.meteoDNI=a.meteoDHI=-1; // a snapshot cannot travel to the next hour
 }
};
inline float2 gridVector(double compass){
 const double e=sin(compass*rad),n=cos(compass*rad);
 return {(float)(e*c55-n*s55),(float)(e*s55+n*c55)};
}
inline double bearingOf(float2 v){
 return fmod(360.+atan2(c55*v.x+s55*v.y,-s55*v.x+c55*v.y)/rad,360.);
}
inline Sun solar(const Inputs& a){
 // NOAA fractional-year approximation. True geometric altitude, no refraction.
 double g=2*pi/(365.+leap(a.year))*(a.day-1+(a.utc-12.)/24.);
 double e=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(g*2)-.040849*sin(g*2));
 double dec=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(g*2)+.000907*sin(g*2)-.002697*cos(g*3)+.00148*sin(g*3);
 double t=a.utc*60+4*longitude+e,ha=(t/4.-180.)*rad,lat=latitude*rad;
 double z=cos(lat)*cos(dec)*cos(ha)+sin(lat)*sin(dec);
 double east=-cos(dec)*sin(ha),north=cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(ha);
 double az=fmod(360.+atan2(east,north)/rad,360.),elev=asin(std::clamp(z,-1.,1.))/rad;
 float3 v={(float)(c55*east-s55*north),(float)(s55*east+c55*north),(float)z};
 double dni=0.,dhi=0.;
 if(z>0){
  double m=1./(z+.50572*pow(6.07995+elev,-1.6364));
  double I0=1361.*(1.+.033*cos(2*pi*a.day/365.));
  // Broadband sky scenario. DHI and cloud factors are input assumptions.
  dni=I0*pow(.7,pow(m,.678))*(1.-.978*pow(a.cloud,1.547));
  dhi=I0*z*(.103+.208*a.cloud*(1.-.33*a.cloud));
  if(a.meteoDNI>=0)dni=a.meteoDNI;
  if(a.meteoDHI>=0)dhi=a.meteoDHI;
 }
 return {elev,az,dec/rad,e,dni,dhi,v};
}
inline Uniform pack(const Inputs& a,Header h,float heatStep) {
 unsigned x=h.w/h.extra,y=h.h/h.extra,z=h.nz;
 float scale=std::max(3.5f,a.wind)/.0315f;
 float2 u=gridVector(a.from)*(-a.wind/scale);
 Sun sun=solar(a);
 return {{x,y,z,x*y},{(unsigned)h.w,(unsigned)h.h,(unsigned)h.extra,x*y*z},{h.x,h.y,h.dx,h.ds},
    {u.x,u.y,scale,.201f},{sun.beam.x,sun.beam.y,sun.beam.z,(float)sun.DNI},
    {a.ext,a.room,a.ground,(float)sun.DHI},
    {heatStep,12.5f*(1.f-.83f*a.cloud),a.canopy,a.tau},
    {(float)a.test,0.f,a.cloud,0.f}};
}
}

