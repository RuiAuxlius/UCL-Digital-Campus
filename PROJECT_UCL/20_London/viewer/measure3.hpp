// Optional probes from the solver used for an offline movie. Called only
// after the image command buffer has completed, never from a display link.
#pragma once
namespace climate3 {
struct FieldTrace {
 struct Point {const char* name;unsigned id;bool wall;};
 std::vector<Point> points;
 struct Facet {float4 pos,parameters;};
 static_assert(sizeof(Facet)==32,"packed surface element");
 void log(const Overlay& layer,int frame){
  require(layer.active()&&layer.movie,"observations require the Bloomsbury climate layer");
  const auto& e=layer.scene->e;
  const auto h=e.head;
  const auto* fixed=static_cast<const UCL::Column*>(e.terrain.contents);
  const auto* nodes=static_cast<const Facet*>(e.wallRows.contents);
  const auto* vel=static_cast<const float4*>(e.flow.contents);
  const auto* site=static_cast<const UCL::Panel*>(e.cal.contents);
  const auto* front=static_cast<const UCL::Panel*>(e.wallCal.contents);
  if(points.empty()){
   struct Sample{const char *name;float x,y;};
   for(auto p:std::initializer_list<Sample>{
    {"quad",0.f,-29.f},{"north_bed",-23.f,-25.f},{"gower",-2.f,-73.f},
    {"portico",0.f,3.f},{"dome",0.f,15.5f}}){
    points.push_back({p.name,e.pixel(p.x,p.y),false});
   }
   auto find=[&](const char* name,simd::float3 centre,simd::float2 normal){
    float best=225.f;int chosen=-1;
    for(unsigned i=0;i<e.wallCount;++i){
     auto w=nodes[i];
     if(cosf(w.pos.w)*normal.x+sinf(w.pos.w)*normal.y<.885f)continue;
     // Favour a continuous wall over an infill window in a nearby opening.
     float value=simd_length_squared(w.pos.xyz-centre)+(int(w.parameters.y)==UCL::Glass?6.f:0.f);
     if(value<best){best=value;chosen=int(i);}
    }
    require(chosen>=0,"no near facade for film probe");
    points.push_back({name,(unsigned)chosen,true});
   };
   if(e.wallCount){
    find("wilkins",simd::float3{-19.3f,6.53f,9.5f},simd::float2{0.f,-1.f});
    find("north_wing",simd::float3{-45.257f,-19.25f,9.25f},simd::float2{1.f,0.f});
    find("south_wing",simd::float3{46.30f,-19.25f,9.25f},simd::float2{-1.f,0.f});
   }
  }
  auto& now=e.inputs;
  for(auto p:points){
   float x,y,z,azimuth=-1.f;
   int material=0;
   float4 wind={0,0,0,0};
   UCL::Panel field{};
   if(!p.wall){
    auto g=fixed[p.id];
    x=h.x+(p.id%h.w+.5f)*h.ds; y=h.y+(p.id/h.w+.5f)*h.ds;
    z=.01f*g.roof;material=g.mat;
    wind=vel[e.index(p.id,z+std::max(1.75f,.75f*h.dx))];
    if(wind.w==0.f)wind=vel[e.index(p.id,z+1.75f+h.dx)];
    field=site[p.id];
   }else{
    auto w=nodes[p.id];azimuth=w.pos.w;
    x=w.pos.x;y=w.pos.y;z=w.pos.z;material=int(w.parameters.y);
    for(int k=0;k<4;++k){
     float r=w.parameters.x+(.56f+.56f*k)*h.dx;
     auto u=x+r*cosf(azimuth),v=y+r*sinf(azimuth);
     if(u<h.x||u>=h.x+h.w*h.ds||v<h.y||v>=h.y+h.h*h.ds)continue;
     wind=vel[e.index(e.pixel(u,v),z)];
     if(wind.w>.1f)break;
    }
    field=front[p.id];
   }
   auto a=field.rad,b=field.state;
   // Local axes, surface height, shortwave direct / indirect / total,
   // outside face temperature, inward rear flux and exterior net flux.
   fprintf(stderr,"UCL_FIELD,%d,%s,%d,%u,%.3f,%.3f,%.3f,%.6f,%d,%d,%d,%.6f,%d,%.6f,%.2f,"
     "%.5f,%.5f,%.5f,%.6f,%.4f,%.4f,%.4f,%.5f,%.5f,%.5f,%.5f,%.5f\n",
     frame,p.name,int(p.wall),p.id,x,y,z,azimuth,material,now.year,now.day,now.utc,e.ticks,e.fluidTime,e.thermalTime,
     wind.x,wind.y,wind.z,wind.w,a.x,a.y,a.z,a.w,b.x,b.y,b.z,b.w);
  }
 }
};
}

