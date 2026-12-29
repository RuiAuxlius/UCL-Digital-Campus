// Coarse visibility for the walk. Only actual, large opaque triangles
// can act as occluders. No dependence on an old frame, a street address,
// a particular floor, or an artist's idea of where a window should be.
// The offline, shadow and ground-contact passes retain the original archive.
#pragma once
struct Cover3 {
 struct Facet{float3 a,b,c;};
 static constexpr unsigned bins=48;
 vector<Facet> cells[bins][bins],huge,nearby;
 unsigned total=0;
 static int slot(float fx){return std::clamp(int(floorf(fx*(1.f/48.f)))+int(bins/2),0,int(bins)-1);}
 float3 last={1e7f,0,0};
 void collect(const uint8_t* archive,const Batch& q,uint32_t flags,const float4x4& A,float3 ext){
  auto m=int(q.col.w+.5f);
  if((flags&(Foliage|Blossom|Tiny|Minor|Thin|Bay|Pool))||m==14||m==4||m==8||
    (m>=24&&m<=33)||m==35||q.ni>60000)return;
  // A long pipe, glazing bar or a tread cannot fill a building opening.
  if(ext.x*ext.y+ext.x*ext.z+ext.y*ext.z<.8f)return;
  auto vi=(const float*)(archive+q.points);
  auto ii=(const uint32_t*)(archive+q.indices);
  auto point=[&](uint32_t i){return (A*float4{vi[4*i],vi[4*i+1],vi[4*i+2],1}).xyz;};
  for(unsigned i=0;i<q.ni;i+=3){
   auto a=point(ii[i]),b=point(ii[i+1]),c=point(ii[i+2]);
   auto u=b-a,v=c-a;float area=length_squared(cross(u,v));
   if((flags&Town)&&area<95.f)continue;
   if(area<10.f||area<.34f*std::max({length_squared(u),length_squared(v),length_squared(b-c)}))continue;
   const auto centre=(a+b+c)*(1.f/3.f);
   if(std::max({length_squared(u),length_squared(v),length_squared(b-c)})>48*48)
    huge.push_back({a,b,c});
   else cells[slot(centre.x)][slot(centre.y)].push_back({a,b,c});
   ++total;
  }
 }
 struct Layer {
  static constexpr int X=160,Y=96,M=5;
  // Layout uses the same row stride at every level for cheap CPU access.
  alignas(64) float z[M][Y][X];
  float4x4 vp,absT;
  int count=0;
  static inline float2 uv(float4 a){return (a.xy/a.w+1.f)*float2{X*.5f,Y*.5f}-.5f;}
  void raster(float4 A,float4 B,float4 C){
   // The near plane must not be crossed by an occluder. Let neighbouring
   // facets do the work instead of projecting through the back of the eye.
   if(A.w<.16f||B.w<.16f||C.w<.16f)return;
   float2 a=uv(A),b=uv(B),c=uv(C),u=b-a,v=c-a;
   float2 lo=simd::max(simd::min(a,simd::min(b,c)),float2{0,0});
   float2 hi=simd::min(simd::max(a,simd::max(b,c)),float2{X-1,Y-1});
   if(hi.x<lo.x||hi.y<lo.y)return;
   float area=u.x*v.y-u.y*v.x;
   if(fabsf(area)<2.f)return;
   ++count;
   float ia=1.f/area,za=1.f/A.w,zb=1.f/B.w-za,zc=1.f/C.w-za;
   float2 dx={v.y*ia,-u.y*ia},dy={-v.x*ia,u.x*ia},dz={zb,zc};
   // Bias toward the farther edge. The query also includes a guard band.
   za-=(fabsf(dot(dx,dz))+fabsf(dot(dy,dz)))*.68f;
   int x0=ceilf(lo.x),x1=(int)hi.x;
   for(int y=ceilf(lo.y);y<=int(hi.y);++y){
    float2 offset=(float(x0)-a.x)*dx+(float(y)-a.y)*dy;
    for(int x=x0;x<=x1;++x,offset+=dx){
     if(offset.x<-.00001f||offset.y<-.00001f||offset.x+offset.y>1.00001f)continue;
     z[0][y][x]=std::max(z[0][y][x],za+dot(offset,dz));
    }
   }
  }
  void begin(float4x4 projection){
   vp=projection;
   absT=transpose(vp);for(auto& c:absT.columns)c=simd::abs(c);
   count=0;
   memset(z[0],0,sizeof(z[0]));
  }
  void finish(){
   for(int j=1;j<M;++j){
    auto& src=z[j-1];auto& dst=z[j];
    for(int y=0;y<(Y>>j);++y)for(int x=0;x<(X>>j);++x)
      dst[y][x]=std::min(std::min(src[y*2][x*2],src[y*2][x*2+1]),std::min(src[y*2+1][x*2],src[y*2+1][x*2+1]));
   }
  }
  bool hides(float3 c,float3 e)const{
   if(!count)return false;
   float4 t=vp*float4{c.x,c.y,c.z,1};
   float dw=dot(absT.columns[3].xyz,e),w0=t.w-dw;
   if(w0<1.2f)return false;
   float2 r={dot(absT.columns[0].xyz,e),dot(absT.columns[1].xyz,e)};
   float2 a=t.xy-r,b=t.xy+r;
   float2 k=float2{X*.5f,Y*.5f};
   float2 mn=simd::min(a/w0,a/(t.w+dw))*k+k-1.65f;
   float2 mx=simd::max(b/w0,b/(t.w+dw))*k+k+.65f;
   int x0=std::max(0,(int)mn.x),x1=std::min(X-1,(int)mx.x);
   int y0=std::max(0,(int)mn.y),y1=std::min(Y-1,(int)mx.y);
   if(x0>x1||y0>y1)return false;
   int level=0;
   while(level+1<M&&std::max(x1-x0,y1-y0)>6){x0>>=1;x1>>=1;y0>>=1;y1>>=1;++level;}
   float amax=1.01f/(w0-.14f);
   for(int y=y0;y<=y1;++y)for(int x=x0;x<=x1;++x)
    if(z[level][y][x]<=amax)return false;
   return true;
  }
 } main,water;
#include "receiver3.hpp"
 void prepare(const Shot& s,bool reflected,bool useReceiver=true){
  auto eye=s.eye.xyz;
  if(length_squared(eye-last)>196.f){
   last=eye;nearby.clear();
   auto select=[&](const vector<Facet>& facets){
    for(const auto& f:facets){
     auto lo=simd::min(f.a,simd::min(f.b,f.c)),hi=simd::max(f.a,simd::max(f.b,f.c));
     if(length_squared(eye-simd::clamp(eye,lo,hi))<96.f*96.f)nearby.push_back(f);
    }
   };
   select(huge);
   for(int x=slot(eye.x-144);x<=slot(eye.x+144);x++)
    for(int y=slot(eye.y-144);y<=slot(eye.y+144);y++)select(cells[x][y]);
  }
  main.begin(s.vp);if(reflected)water.begin(s.vp);
  auto clip=[&](float3 a){return s.vp*float4{a.x,a.y,a.z,1};};
  float4 dz=s.vp.columns[2];
  for(auto& t:nearby){
   auto a=clip(t.a),b=clip(t.b),c=clip(t.c);
   if(std::max({a.w,b.w,c.w})<.16f)continue;
   main.raster(a,b,c);
   if(reflected&&std::min({t.a.z,t.b.z,t.c.z})>.075f)
    water.raster(a+dz*(.015f-2*t.a.z),b+dz*(.015f-2*t.b.z),c+dz*(.015f-2*t.c.z));
  }
  if(reflected&&receiverEnabled&&useReceiver)restrictWater(s);
  main.finish();if(reflected)water.finish();
 }
};
