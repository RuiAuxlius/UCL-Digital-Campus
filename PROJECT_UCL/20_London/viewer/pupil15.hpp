// Offline finite aperture. The paired quadrature points lie in a disc of
// diameter focal_length / f_number. Translate the camera AND shear its frustum
// so all world points on the chosen focal plane retain their original NDC.
#pragma once
namespace pupil15 {
using namespace simd;
static inline Shot integrate(Shot a,float3 point,float stop,int count,int tap,bool portrait){
   if(count<=1||stop<=0.f)return a;
   auto b=transpose(a.vp);
   auto forward=b.columns[3].xyz;
   float d=dot(point-a.eye.xyz,forward);
   float rx=length(b.columns[0].xyz),ry=length(b.columns[1].xyz);
   float radius=(portrait?ry:rx)*.009f/stop;
   if(d<.3f||!std::isfinite(d)||radius>.024f)fail("Invalid gate or aperture");
   int pair=tap/2;
   float r=radius*sqrtf((pair+.5f)*2.f/count)*(tap%2?1.f:-1.f);
   float phi=.41046f+pair*1.94161104f;
   float x=r*cosf(phi),y=r*sinf(phi);
   a.eye.xyz+=b.columns[0].xyz*(x/rx)+b.columns[1].xyz*(y/ry);
   b.columns[0]+=b.columns[3]*(rx*x/d);
   b.columns[1]+=b.columns[3]*(ry*y/d);
   b.columns[0].w-=rx*x;
   b.columns[1].w-=ry*y;
   a.vp=transpose(b);a.inv=inverse(a.vp);
   return a;
}
}
