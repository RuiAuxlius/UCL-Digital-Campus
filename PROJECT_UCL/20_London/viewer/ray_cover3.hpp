// A directional shadow caster is needed if a point on its extrusion toward
// -sun can lie inside the camera frustum. Intersect the possible ray parameter
// intervals against all six planes. Use the absolute AABB support and add the
// complete PCF footprint, receiver offset, displacement pad and numerical slack.
#pragma once
struct ShadowReach3 {
 Frustum3 screen;
 float shift[6];
 float margin;
 ShadowReach3(float4x4 view,float4x4 light,int size):screen(view){
   auto rows=transpose(light);
   float3 up=-normalize(rows.columns[2].xyz);
   float span=1.f/std::max(1.e-8f,length(rows.columns[0].xyz));
   margin=.29f+4.f*(2.f*span/std::max(1,size));
   for(int j=0;j<6;++j)shift[j]=dot(up,screen.p[j].xyz);
 }
 bool needed(float3 c,float3 extent)const{
   float a=0,b=1.e13f;
   for(int i=0;i<6;++i){
     // exists t>=0 with dist(n,c-t*up)+support >= 0
     float s=dot(c,screen.p[i].xyz)+screen.p[i].w+dot(extent,screen.ap[i].xyz)+margin;
     float k=shift[i];
     if(k>1.e-6f)b=std::min(b,s/k);
     else if(k< -1.e-6f)a=std::max(a,s/k);
     else if(s<-.05f&&k>=0.f)return false;
     if(a>b)return false;
   }
   return true;
 }
};
