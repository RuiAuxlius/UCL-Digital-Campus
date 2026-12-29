// Draw-time rejection of repeat placements, distant object details and the
// reflected volume. Source packets and placement matrices remain unmodified.
#pragma once
#include "gate15.hpp"
#include "malet15.hpp"
enum GeometryBits:uint32_t {Thin=1,Town=2,Blossom=4,Bay=8,Minor=16,Pavement=32,Room=64,Tiny=128,Pool=256,Foliage=512,Hinge15=1u<<21};
struct Box3 {float3 c;float r;};
struct Cluster {
 float3 center;float radius;uint32_t flags,lod;float stretch;
 Batch part;
 float3 ext;
};
struct Frustum3 {
 float4 p[6],ap[6];
 Frustum3(float4x4 M){
  auto r=transpose(M);auto a=r.columns[3],x=r.columns[0],y=r.columns[1],z=r.columns[2];
  p[0]=a+x;p[1]=a-x;p[2]=a+y;p[3]=a-y;p[4]=a-z;p[5]=z;
  for(int i=0;i<6;i++){p[i]/=std::max(1.e-9f,length(p[i].xyz));ap[i]=simd::abs(p[i]);}
 }
 bool box(float3 c,float3 size)const{
  for(int i=0;i<6;++i)if(dot(c,p[i].xyz)+p[i].w < -dot(size,ap[i].xyz))return false;
  return true;
 }
 bool seen(float3 c,float radius)const{
  for(auto v:p)if(dot(c,v.xyz)+v.w < -radius)return false;
  return true;
 }
};
#include "cover3.hpp"
#include "visibility_ranges.hpp"
#include "cells3.hpp"
#include "detail3.hpp"
struct Visibility {
 // An optional offline path can use conservative occlusion and bounded
 // material runs without applying any of the walking LOD or distance cuts.
#ifdef UCL_FILM_VISIBILITY
 static constexpr bool filmBounds=true;
#else
 static constexpr bool filmBounds=false;
#endif
 bool useGrid()const{return filmBounds||fidelity<2;}
 Cover3 cover;
 VisibilityRanges portions;
 Detail3 relief;
 float tolerance=.8f;
 Coarse3 grid;
 struct Work{vector<Batch> glass,faces,reflection;uint64_t n,m;};
 static constexpr int slices=12;
 Work parts[slices];
 Shot lastView{};
 int oldMode=-1,oldFid=-1,oldWidth=-1;
 bool oldMirror=false,oldField=false;
 bool coveredTest=true;
 bool reportCost=false;
 bool cruising=true,lean=false;
 vector<Cluster> list;
 struct Chunk{uint32_t a,b;float3 centre;float radius;};
 vector<Chunk> sectors;
 vector<Batch> casters,articulated,visible,glazing,mirrors,staticLand;
 uint64_t drawFaces=0,mirrorFaces=0;
 int fidelity=1;bool detailed=true;
 bool heldRanges=false;
 void build(const uint8_t* data,const vector<Batch>& batches){
  gate15::gate.reset();gate15::iron.reset();
  for(const Batch& b:batches){
   auto meta=(const Mesh*)(data+b.points-32);
   auto v=(const float*)(data+b.points);auto mat=(const float4x4*)(data+b.xf);
   float3 lo=1.e8f,hi=-1.e8f;
   for(size_t i=0;i<meta->nv;i++){
    float3 x={v[i*4],v[i*4+1],v[i*4+2]};
    lo=simd::min(lo,x);hi=simd::max(hi,x);
   }
   float3 local=(hi+lo)*.5f,size=(hi-lo)*.5f;
   unsigned lod=fidelity>=2?0:relief.prepare(data,b,meta,lo,size);
   for(uint32_t j=0;j<b.number;j++){
    auto a=mat[j];auto c=(a*float4{local.x,local.y,local.z,1}).xyz;
    auto e=simd::abs(a.columns[0].xyz)*size.x+simd::abs(a.columns[1].xyz)*size.y+simd::abs(a.columns[2].xyz)*size.z;
    // Swept extent of the two oak leaves. Exclude them from the opaque
    // blockers and range table, both of which assume immutable transforms.
    Batch q=b;q.xf+=size_t(j)*64;q.number=1;
    const bool metal=gate15::iron.detect(q,a);
    const bool hinge=metal||gate15::gate.capture(b,a);
    if(hinge){float sweep=metal?2.18f:.846f;e.x+=sweep;e.y+=sweep;lod=0;}
    float r=length(e)+(b.col.w==24?.45f:.043f);
    float pad=b.col.w==24?.48f:(b.col.w>=25&&b.col.w<=33)?.068f:(b.col.w==4?.094f:.043f);
    float stretch=lod?std::max({length(a.columns[0].xyz),length(a.columns[1].xyz),length(a.columns[2].xyz)}):1.f;
    list.push_back({c,r,meta->pad|(hinge?uint32_t(Hinge15):0u),lod,stretch,q,e+pad});
    if(!hinge&&useGrid())cover.collect(data,q,meta->pad,a,e);
    if(!hinge&&useGrid()&&b.number==1)portions.prepare(data,b,meta,a,e,lod);
    if(!(meta->pad&(Town|Blossom|Foliage|Pool))&&b.col.w!=14&&
       fabs(c.x-80)<171+e.x&&fabs(c.y+30)<71+e.y&&fabs(c.z-1.51)<1.46+e.z)
        push(staticLand,q);
   }
  }
  if(portions.n)fprintf(stderr,"Visibility / %zu draw ranges in %zu long packets\n",portions.n,portions.table.size());
  // Collect short spatial runs without sacrificing instanced draw calls.
  for(unsigned a=0;a<list.size();){
   float3 lo=1.e8f,hi=-1.e8f;unsigned b=a;
   for(;b<list.size()&&b<a+96;b++){
    auto& j=list[b];float3 m=simd::min(lo,j.center-j.radius),n=simd::max(hi,j.center+j.radius);
    if(b>a&&length_squared(n-m)>215.f*215.f)break;
    lo=m;hi=n;
   }
   sectors.push_back({a,b,(hi+lo)*.5f,length(hi-lo)*.5f});a=b;
  }
  if(useGrid()){if(fidelity<2)relief.finish();grid.build(list);fprintf(stderr,"Shelter / %u large facets\n",cover.total);}
  fprintf(stderr,"World / %zu placements • %zu visibility groups • %zu ground packets\n",list.size(),sectors.size(),staticLand.size());
 }
 static void push(vector<Batch>& v,const Batch& b){
  if(!v.empty()&&v.back().points==b.points&&v.back().indices==b.indices&&v.back().xf+64*v.back().number==b.xf&&v.back().ni==b.ni)v.back().number+=b.number;
  else v.push_back(b);
 }
 static bool season(const Cluster& q,int mode){
  if(q.flags&Blossom)return mode==9;
  if(q.flags&Foliage)return !(mode==7||mode==8);
  return true;
 }
 // A moving shadow may be taken by a separate pass. Test each placement
 // before coalescing consecutive transforms into an instanced draw.
 template<class Take> void shadows(float4x4 projection,int mode,Take take){
  casters.clear();articulated.clear();
  Frustum3 mask(projection);
  for(auto& s:sectors){
   if(!mask.seen(s.centre,s.radius))continue;
   for(unsigned j=s.a;j<s.b;j++){
    auto& q=list[j];
    if((q.flags&Thin)||!season(q,mode)||!mask.seen(q.center,q.radius))continue;
    if(q.radius<.087f||(fidelity==0&&q.radius<.183f))continue;
    if(q.flags&Hinge15)push(articulated,q.part);
    else if(!take(q))push(casters,q.part);
   }
  }
 }
 void shadows(float4x4 projection,int mode){
  shadows(projection,mode,[](const Cluster&){return false;});
 }
 bool find(const Shot& camera,int mode,bool mirror,bool field=false){
  // A field partitions lists in place. Reuse both halves only together
  // on a matching pass. Actual local wind values stay live on the GPU.
  if(field==oldField&&fidelity<2&&oldMode==mode&&oldFid==fidelity&&oldMirror==mirror&&oldWidth==W&&
     !memcmp(&lastView,&camera,sizeof(Shot)))return false;
  oldMode=mode;oldFid=fidelity;oldMirror=mirror;oldField=field;oldWidth=W;lastView=camera;
  visible.clear();mirrors.clear();glazing.clear();drawFaces=mirrorFaces=0;
  Frustum3 mask(camera.vp);
  bool test=coveredTest&&useGrid()&&camera.eye.z<75.f;
  auto a0=reportCost?CACurrentMediaTime():0.;
  bool useRanges=(cruising||heldRanges)&&!field&&useGrid();
  if(test)cover.prepare(camera,mirror,useRanges);
  auto a1=reportCost?CACurrentMediaTime():0.;
  const auto eye=camera.eye.xyz;
  float exact=W>=3000?.61f:(fidelity>1?.77f:(fidelity==1?1.f:1.365f));
  float scale=length(transpose(camera.vp).columns[0].xyz)*float(W)*.5f;
  auto submit=[&](unsigned j,bool a,bool r,Work* work=nullptr){
    const auto& q=list[j];
    if(!season(q,mode))return;
    float d=std::max(.03f,distance(q.center,eye)-q.radius),sr=q.radius*scale/d;
    if(sr<.52f*exact)return;
    if((q.flags&Minor)&&d>97.f/exact&&sr<38*exact)return;
    if((q.flags&Tiny)&&d>32.f/exact)return;
    if((q.flags&Bay)&&d>(fidelity>1?950.f:551.f)/exact)return;
    // Keep the London envelope, including all major roof forms.
    if(!(q.flags&Town)&&d>360.f/exact&&sr<8.2f*exact)return;
    if(d>245.f/exact&&q.part.ni>17000&&sr<25.f*exact)return;
    auto c=q.center;
    bool rt=fidelity<2;
    if(rt&&cruising&&camera.eye.z<60.f){
     float ease=lean?1.24f:1.f;
     if(((q.flags&Minor)&&q.part.col.w!=35&&d>36/ease&&sr<22*ease)||
        ((q.flags&Bay)&&d>242/ease)||
        (!(q.flags&Town)&&d>86/ease&&sr<11*ease&&q.part.ni>420))return;
    }
    bool grouped=work&&useRanges&&!q.lod&&q.part.ni>=VisibilityRanges::threshold;
    float margin=(d+2*q.radius)*1.28f/scale;
    if(a&&(useGrid()?mask.box(c,q.ext):mask.seen(c,q.radius))&&(!test||!cover.main.hides(c,q.ext))){
     const Batch actual=rt?relief.choose(q,tolerance*d/scale,cruising):q.part;
     if(work){
      if(!(grouped&&portions.submit(actual,mask,cover.main,test,false,margin,work->faces,work->n))){
       push(q.part.col.w==14?work->glass:work->faces,actual);work->n+=actual.ni/3u;
      }
     }else{
      push(q.part.col.w==14?glazing:visible,actual);drawFaces+=actual.ni/3u;
     }
    }
    if(!r||q.part.col.w==14||c.z+q.radius<.011f||q.flags&(Pool|Pavement|Tiny|Bay))return;
    if(d>155.f/exact&&sr<72.f*exact)return;
    if(rt&&cruising&&camera.eye.z<60.f&&q.part.col.w!=35){
     float ease=lean?1.18f:1.f;
     if(((q.flags&Minor)&&q.part.col.w!=35&&d>18/ease&&sr<38*ease)||
        (lean&&!(q.flags&Town)&&d>64/ease&&sr<21*ease&&q.part.ni>840)||
        (d>82/ease&&sr<130*ease&&(q.part.col.w==4||q.part.col.w==8))||
        (lean&&d>133/ease&&sr<78*ease))return;
    }
    if(rt&&((d>46&&sr<23&&(q.flags&Minor))||(d>70&&sr<12&&!(q.flags&Town))||(d>105&&sr<110&&(q.part.col.w==4||q.part.col.w==8))))return;
    c.z=.015f-c.z;
    if((useGrid()?mask.box(c,q.ext):mask.seen(c,q.radius))&&(!test||!cover.water.hides(c,q.ext))){
     const Batch actual=rt?relief.choose(q,2.6f*tolerance*d/scale,cruising):q.part;
     if(work){
      if(!(grouped&&portions.submit(actual,mask,cover.water,test,true,margin,work->reflection,work->m))){
       push(work->reflection,actual);work->m+=actual.ni/3u;
      }
     }
     else{push(mirrors,actual);mirrorFaces+=actual.ni/3u;}
    }
  };
  if(useGrid()){
   grid.gather(mask,cover,mirror,test);
   auto a2=reportCost?CACurrentMediaTime():0.;
   dispatch_apply(slices,DISPATCH_APPLY_AUTO,^(size_t lane){
    auto& work=parts[lane];work.glass.clear();work.faces.clear();work.reflection.clear();
    work.n=work.m=0;
    grid.resolve([&](unsigned i,bool a,bool r){submit(i,a,r,&work);},unsigned(lane),slices);
   });
   auto append=[](vector<Batch>& dst,const vector<Batch>& src){
    if(src.empty())return;
    Visibility::push(dst,src.front());
    dst.insert(dst.end(),src.begin()+1,src.end());
   };
   for(auto& work:parts){
    drawFaces+=work.n;mirrorFaces+=work.m;
    append(glazing,work.glass);append(visible,work.faces);append(mirrors,work.reflection);
   }
   if(reportCost)fprintf(stderr,"ms cover %.2f coarse %.2f narrow %.2f • %zu walls • %d main %d mirror\n",
     (a1-a0)*1000,(a2-a1)*1000,(CACurrentMediaTime()-a2)*1000,cover.nearby.size(),cover.main.count,cover.water.count);
  }else{
   for(auto& s:sectors){
    auto c=s.centre;bool a=mask.seen(c,s.radius);
    c.z=.015f-c.z;bool r=mirror&&mask.seen(c,s.radius);
    if(!a&&!r)continue;
    for(unsigned j=s.a;j<s.b;j++)submit(j,a,r);
   }
  }
  return true;
 }
};
static void draw3(Pass p,const U& u,B buf,const vector<Batch>& batches,T sh,T env,T atlas,const float4& flow,bool depth=false){
 [p setVertexBytes:&u length:sizeof(U) atIndex:2];
 if(!depth){
  [p setVertexBytes:&flow length:16 atIndex:5];
  [p setFragmentBytes:&u length:sizeof(U) atIndex:2];
  [p setFragmentTexture:sh atIndex:0];[p setFragmentTexture:env atIndex:1];[p setFragmentTexture:atlas atIndex:2];
 }
 [p setVertexBuffer:buf offset:0 atIndex:0];[p setVertexBuffer:buf offset:0 atIndex:1];
 static_assert(sizeof(Mesh)==32&&offsetof(Mesh,col)==16,"material offset");
 if(!depth)[p setVertexBuffer:buf offset:0 atIndex:3];
 size_t previous=0;
 for(auto const& m:batches){
  if(previous!=m.points){
   previous=m.points;
   [p setVertexBufferOffset:m.points atIndex:0];
   if(!depth)[p setVertexBufferOffset:m.points-16 atIndex:3];
  }
  bool swing=gate15::gate.install(p,m)||gate15::iron.install(p,m);
  if(!swing)[p setVertexBufferOffset:m.xf atIndex:1];
  [p drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:m.ni indexType:MTLIndexTypeUInt32 indexBuffer:((m.indices&Detail3::bit)?reliefIndex3:buf) indexBufferOffset:(m.indices&~Detail3::bit) instanceCount:m.number];
  if(swing)[p setVertexBuffer:buf offset:0 atIndex:1];
 }
}

