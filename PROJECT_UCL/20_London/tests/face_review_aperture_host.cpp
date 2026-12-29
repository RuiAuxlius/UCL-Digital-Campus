// Float32 CPU check of the exact Metal facade expressions. The Python test
// extracts the source, without Metal buffer and dispatch attributes, into a
// temporary include. No shader compiler, GPU, viewer or Metal framework.
#include <simd/simd.h>
#include <vector>
#include <cassert>
#include <cmath>
#include <algorithm>
#include <cstdio>
using namespace std;
using simd::int2;using simd::float2;using simd::float4;using simd::uint4;
using uint=unsigned;using ushort=unsigned short;
static inline float2 fvec(float a,float b){return {a,b};}
static inline float2 fvec(float a){return {a,a};}
static inline float2 fvec(simd::uint2 a){return __builtin_convertvector(a,float2);}
static inline int2 ivec(int a,int b){return {a,b};}
static inline int2 ivec(float2 a){return __builtin_convertvector(a,int2);}
static inline int2 ivec(simd::uint2 a){return __builtin_convertvector(a,int2);}
static inline float4 fvec4(float a,float b,float c,float d){return {a,b,c,d};}
static inline bool any(int2 a){return a.x||a.y;}
static inline float2 max(float2 a,float2 b){return {max(a.x,b.x),max(a.y,b.y)};}
static inline float2 floor(float2 a){return {floor(a.x),floor(a.y)};}
static inline float2 abs(float2 a){return {abs(a.x),abs(a.y)};}
static inline float2 fract(float2 a){return a-floor(a);}
static inline float dot(float2 a,float2 b){return a.x*b.x+a.y*b.y;}
static inline float length(float2 a){return sqrt(dot(a,a));}
static inline float mix(float a,float b,float f){return a+(b-a)*f;}
static inline float saturate(float a){return clamp(a,0.f,1.f);}
#define int2(...) ivec(__VA_ARGS__)
#define float2(...) fvec(__VA_ARGS__)
#define float4(...) fvec4(__VA_ARGS__)
#define thread
#define device
#define constant const
#define kernel
#include "types.inc"
static_assert(sizeof(Column)==10);
inline int index2(int2 p,const U& u){return p.x+int(u.grid.x)*p.y;}
// All fixtures must exercise the under-cover path.
inline float transparency(float2,float,const Column*,const U&){assert(false);return 0.f;}
#include "facade.inc"

int main(){
 U u{};
 assert(fread(&u.grid,16,1,stdin)==1);
 assert(fread(&u.xy,16,1,stdin)==1);
 const size_t count=u.grid.x*u.grid.y;
 vector<Column> cols(count);
 assert(fread(cols.data(),sizeof(Column),count,stdin)==count);
 WallNode nodes[4]{};
 int n=int(u.grid.w);
 assert(n>=3&&n<=4);
 assert(fread(nodes,sizeof(WallNode),n,stdin)==size_t(n));
 vector<Panel> floorFlux(count);
 Fabric book[12]{};
 Panel flux[4]{};
 float sky[4]{};
 u.T.w=100.f;
 for(int i=0;i<n;i++){
  wallHorizon(u,cols.data(),nodes,sky,i);
  printf("%.10g",sky[i]);
  for(float alt:{4.f,17.f,27.f,48.f}){
   float a=alt*.01745329251994f;
   u.sun={0.f,-cos(a),sin(a),800.f};
   wallRadiation(u,cols.data(),nodes,sky,floorFlux.data(),flux,book,i);
   float4 q=flux[i].rad;
   assert(fabsf(q.x-q.w*800.f*cos(a))<.01f);
   assert(fabsf(q.y-100.f*sky[i])<.002f);
   assert(fabsf(q.z-q.x-q.y)<.002f);
   printf(" %.9g",q.w);
  }
  puts("");
 }
}
