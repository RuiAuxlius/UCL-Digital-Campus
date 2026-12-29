// The walk archive samples Blender's lens at 24 Hz. Evaluate a rigid camera
// at the display timestamp, never blend colours or the entries of a VP matrix.
// Do not touch the independent film/aircraft clocks or loop across the cut.
#pragma once
#include <algorithm>
namespace stride3 {
using namespace simd;
static bool pedestrian(int key,bool east){
    if(east)return true;
    switch(key){
        case 11:case 21:case 28:case 120:case 1799:
        case 1980:case 1981:case 1982:return false;
    }
    return true;
}
static inline bool itinerary(int k){return (k>=3001&&k<=3025)||(k>=3201&&k<=3208);}
static inline Shot fractional(const Shot& a,const Shot& b,float at,bool zoom=false){
    if(at<=0)return a;
    if(at>=1)return b;
    if(length_squared(b.eye.xyz-a.eye.xyz)>.085f*.085f)return a;
    const auto A=transpose(a.vp),B=transpose(b.vp);
    auto front=A.columns[3].xyz,frontB=B.columns[3].xyz;
    if(fabsf(length_squared(front)-1.f)>.0001f||dot(front,frontB)<.997f)return a;
    auto X=A.columns[0].xyz,Y=A.columns[1].xyz;
    auto U=B.columns[0].xyz,V=B.columns[1].xyz;
    float rx=length(X),ry=length(Y);
    // Joined eastern routes ease between measured focal lengths at their
    // common landing. Ordinary routes require a fixed centred lens.
    float ex=length(U),ey=length(V);
    if(std::min({rx,ry,ex,ey})<.01f||fabsf(rx-ex)>(zoom?.016f*rx:.0001f)||
       fabsf(ry-ey)>(zoom?.016f*ry:.0001f)||
       fabsf(dot(front,X))+fabsf(dot(front,Y))+fabsf(dot(frontB,U))+fabsf(dot(frontB,V))>.0001f)return a;
    X/=rx;Y/=ry;U/=zoom?ex:rx;V/=zoom?ey:ry;
    if(zoom){rx+=at*(ex-rx);ry+=at*(ey-ry);}
    if(dot(X,U)<.997f||dot(Y,V)<.997f)return a;
    auto qa=simd_quaternion(float3x3(X,Y,-front));
    auto qb=simd_quaternion(float3x3(U,V,-frontB));
    auto R=simd_matrix3x3(simd_slerp(qa,qb,at));
    Shot q{};q.eye=a.eye+at*(b.eye-a.eye);
    auto x=R.columns[0],y=R.columns[1],z=R.columns[2],e=q.eye.xyz;
    float depth=-dot(A.columns[2].xyz,front);
    float nearZ=dot(A.columns[2].xyz,a.eye.xyz)+A.columns[2].w;
    if(!(nearZ>.001f&&nearZ<1.f))return a;
    float4x4 view(float4{x.x,y.x,z.x,0},float4{x.y,y.y,z.y,0},float4{x.z,y.z,z.z,0},
                  float4{-dot(x,e),-dot(y,e),-dot(z,e),1});
    float4x4 model(float4{x.x,x.y,x.z,0},float4{y.x,y.y,y.z,0},float4{z.x,z.y,z.z,0},float4{e.x,e.y,e.z,1});
    float4x4 lens(float4{rx,0,0,0},float4{0,ry,0,0},float4{0,0,depth,-1},float4{0,0,nearZ,0});
    q.vp=lens*view;
    q.inv=model*inverse(lens);
    return q;
}
template<class Frames>
static inline Shot position(const Frames& data,int key,bool east,double time){
    size_t i=size_t(time)%data.size();
    if(i+1>=data.size()||!pedestrian(key,east))return data[i];
    return fractional(data[i],data[i+1],float(time-std::floor(time)),itinerary(key));
}
} // namespace stride3
