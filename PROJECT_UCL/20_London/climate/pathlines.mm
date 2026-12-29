// Air over the Portico. Passive pathlines from successive transient 3-D
// velocity fields in the same Metal solver as UCL Field Lab. No random
// walk or noise is added to advection. Sources sample air for visibility.
#include "engine.hpp"
#include <array>
#include <iomanip>
#include <limits>
#include <random>
#include <algorithm>
using namespace UCL;
using namespace std;
namespace {
struct Sampler {
 const float4* flow;
 const unsigned char* mask;
 int nx,ny,nz;
 float3 base;
 float dx;
 int index(simd_int3 a)const{return a.x+nx*(a.y+ny*a.z);}
 simd_int3 xyz(float3 p)const{
  float3 a=(p-base)/dx;
  return {(int)floorf(a.x),(int)floorf(a.y),(int)floorf(a.z)};
 }
 bool wet(simd_int3 a)const{
  return a.x>=0&&a.y>=0&&a.z>=0&&a.x<nx&&a.y<ny&&a.z<nz&&mask[index(a)]!=255;
 }
 bool valid(float3 p)const{return wet(xyz(p));}
 // Traverse every intervening voxel. This also catches a segment clipping
 // only a very short corner of a stone cell between the two air samples.
 bool clear(float3 a,float3 b)const{
  simd_int3 i=xyz(a),goal=xyz(b);if(!wet(i)||!wet(goal))return false;
  float3 f=(a-base)/dx,v=(b-a)/dx;
  int reach=1;
  for(int k=0;k<3;k++)reach+=abs(goal[k]-i[k]);
  for(int j=0;j<reach;j++){
   int m=-1;float t=2.f;
   for(int k=0;k<3;k++)if(i[k]!=goal[k]){
    if(v[k]==0.f)return false;
    float hit=(float(i[k]+(v[k]>0.f))-f[k])/v[k];
    if(hit<t){m=k;t=hit;}
   }
   if(m==-1)return i.x==goal.x&&i.y==goal.y&&i.z==goal.z;
   i[m]+=(v[m]>0.f?1:-1);
   if(!wet(i))return false;
  }
  return false;
 }
 // Cell-centred tri-linear interpolation. Solid nodes carry zero velocity
 // and retain their weights, so a wall progressively brakes a tracer.
 float3 operator()(float3 p)const{
  float3 q=(p-base)/dx-.5f;
  simd_int3 i={(int)floorf(q.x),(int)floorf(q.y),(int)floorf(q.z)};
  float3 f=q-float3{float(i.x),float(i.y),float(i.z)};
  float3 v={0,0,0};
  for(int k=0;k<=1;k++)for(int j=0;j<=1;j++)for(int h=0;h<=1;h++){
   auto b=i+simd_int3{h,j,k};
   if(wet(b))v+=flow[index(b)].xyz*((h?f.x:1-f.x)*(j?f.y:1-f.y)*(k?f.z:1-f.z));
  }
  return v;
 }
};
struct Point{
 float3 p={},half={},before={};
 uint32_t age=0;
 uint32_t starts=0;
 bool open=false;
};
struct Item{float x,y,z,vx,vy,vz;uint32_t age;};
static_assert(sizeof(Item)==28);
static float3 correct(float3 p,float3 before,float3 after,float dt){
 return p+(before+after)*(.5f*dt);
}
void tests(){
 array<float4,1000> field{};
 array<unsigned char,1000> mask{};
 Sampler grid{field.data(),mask.data(),10,10,10,{-2,-3,0},1.f};
 for(int z=0;z<10;z++)for(int y=0;y<10;y++)for(int x=0;x<10;x++){
  field[grid.index({x,y,z})]={2.f*(x-1.5f),3.f*(y-2.5f),.75f*(z+.5f),1};
 }
 float3 p={1.13f,.072f,2.86f},want={p.x*2,p.y*3,p.z*.75f};
 require(simd_length(grid(p)-want)<2e-6,"Interpolating a linear vector field");
 float3 a={2.91f,1.75f,2.44f},b={3.11f,2.14f,2.45f};
 require(grid.clear(a,b)&&grid.clear(b,a),"Air rejected");
 mask[grid.index({5,4,2})]=255;
 require(grid.valid(a)&&grid.valid(b)&&!grid.clear(a,b)&&!grid.clear(b,a),"Short crossing");
 float3 c={3.5f,1.5f,2.5f};
 require(simd_length(grid(c))==0.f&&!grid.valid(c),"No slip");
 auto converge=[](int n){
  float dt=1.f/n;
  float3 x={1,0,0};
  auto rot=[](float3 x,float t){return float3{-x.y,x.x,t};};
  for(int i=0;i<n;i++){
   auto m=x+rot(x,i*dt)*(.5f*dt);
   x=correct(x,rot(m,i*dt),rot(m,(i+1)*dt),dt);
  }
  return simd_length(x-float3{cosf(1.f),sinf(1.f),.5f});
 };
 auto lo=converge(12),hi=converge(24);
 require(lo/hi>3.95f&&lo/hi<4.05f,"Temporal order");
 cout<<"CPU · linear, no-slip, forward and reverse crossings, convergence "<<lo/hi<<endl;
}
struct Box {float x0,x1,y0,y1,z0,z1;};
constexpr Box seed[4]={
 {-27.f,27.f,-79.f,-8.5f,.93f,4.5f},
 {-22.f,22.f,-36.f,3.2f,5.3f,15.4f},
 {-34.f,34.f,-69.f,11.f,15.9f,24.5f},
 {-24.f,24.f,-52.f,18.f,24.6f,37.5f}
};
inline bool plot(float3 p){return fabsf(p.x)<46&&p.y> -89.f&&p.y<38.f&&p.z>=.52f&&p.z<44.f;}
struct Source{
 std::mt19937 rng{2357};
 float r(){return (rng()>>8)*(1.f/16777216.f);}
 float uniform(float a,float b){return a+(b-a)*r();}
 void place(Point& a,int layer,const Sampler& g){
  auto& box=seed[layer];
  for(int k=0;k<512;k++){
   float ymax=a.starts&&r()<.77f?box.y0+.24f*(box.y1-box.y0):box.y1;
   float3 pos={uniform(box.x0,box.x1),uniform(box.y0,ymax),uniform(box.z0,box.z1)};
   if(layer==0&&r()<.21f)pos={uniform(-2.2f,2.2f),uniform(-77,-56),uniform(1.04f,3.9f)};
   if(!g.valid(pos)||!plot(pos))continue;
   float mag=simd_length(g(pos));
   if(!std::isfinite(mag)||mag<.21f||mag>22.f)continue;
   a.p=pos;a.age=0;++a.starts;return;
  }
  throw runtime_error("No release site");
 }
};
void experiment(fs path,fs dest,bool preview){
 std::filesystem::create_directories(dest);
 require(!std::filesystem::exists(dest/"info.json"),"Use a new directory for another run");
 Engine e(path);
 Inputs a;a.wind=3.78f;a.from=235.7f;a.day=173;a.utc=12.0f;
 e.load("quad",a);
 auto n=e.uniform.n;auto h=e.head;
 require(h.dx==1.f&&h.nz==52&&h.x==-128&&h.y==-104,"Requires Quad 1 m grid");
 constexpr int steps=5;
 const int N=preview?256:1536,spin=preview?16:8192,frames=preview?13:721;
 const float dt=(steps*h.dx)/e.uniform.air.z;
 require(fabsf(24.f*dt-1.f)<1.e-6f,"One video frame per five solver ticks");
 vector<Point> points(N);
 vector<Item> data(N);
 ofstream output(dest/"paths.f32u",ios::binary);
 ofstream monitor(dest/"probes.csv");
 require(output.good()&&monitor.good(),"Cannot write pathlines");
 monitor<<"frame,t_s,tick,fluid_s,source,mean_ms,peak_ms,new_seeds,mean_height_m,rho_deviation,alarms\n";
 double gpu=e.advance(0,0,0,true,true);
 while(e.ticks<spin){
  gpu+=e.advance(min(32,spin-e.ticks));
  if(e.alarms())throw runtime_error("Solver reported an unstable warmup");
  if(e.ticks%1024==0)cout<<"Warm "<<e.ticks<<" • "<<gpu<<" GPU s"<<endl;
 }
 Sampler grid{static_cast<const float4*>(e.flow.contents),static_cast<const unsigned char*>(e.mask.contents),
              int(n.x),int(n.y),int(n.z),{h.x,h.y,0.f},h.dx};
 Source source;
 ofstream metal(dest/"solids.u8",ios::binary);
 metal.write((const char*)grid.mask,e.cells);require(metal.good(),"Cannot write mask");metal.close();
 int obstacle=0,edge=0,stopped=0;double maxRho=0;float maxSpeed=0;
 uint64_t continuity=0;
 for(int f=0;f<frames;f++){
  if(f){
   // The predictor and first term use V(t). Advance only after all
   // particles have read the *same* old buffer.
   for(auto& p:points){
    float3 v=grid(p.p);p.half=p.p+v*(.5f*dt);
    p.open=grid.clear(p.p,p.half);
    if(p.open)p.before=grid(p.half);
   }
   gpu+=e.advance(steps);
   require(!e.alarms(),"Solver alarm");
  }
  array<int,4> nseed{};
  array<double,4> vsum{},hsum{},peak{},rho{};
  for(int i=0;i<N;i++){
   auto& pt=points[i];
   int layer=i*4/N;
   bool renew=f==0;
   if(!renew){
    float3 p1=pt.open?correct(pt.p,pt.before,grid(pt.half),dt):pt.p;
    if(!pt.open||!grid.clear(pt.p,p1)){renew=true;obstacle++;}
    else if(!plot(p1)){renew=true;edge++;}
    else if(pt.age>120&&simd_length(grid(p1))<.025f){renew=true;stopped++;}
    else{pt.p=p1;++pt.age;continuity++;}
   }
   if(renew){source.place(pt,layer,grid);nseed[layer]++;}
   auto p=pt.p;
   require(grid.valid(p)&&plot(p),"Tracer outside air");
   auto v=grid(p);
   double speed=simd_length(v);
   double dr=fabs(grid.flow[grid.index(grid.xyz(p))].w-1.f);
   require(std::isfinite(speed)&&speed<23.&&std::isfinite(dr)&&dr<.15,"Sample out of range");
   hsum[layer]+=p.z;vsum[layer]+=speed;peak[layer]=max(peak[layer],speed);rho[layer]=max(rho[layer],dr);
   maxSpeed=max(maxSpeed,float(speed));maxRho=max(maxRho,dr);
   data[i]={p.x,p.y,p.z,v.x,v.y,v.z,pt.age};
  }
  output.write((const char*)data.data(),data.size()*sizeof(Item));require(output.good(),"Recording paths");
  for(int j=0;j<4;j++)monitor<<f+1<<","<<f*dt<<","<<e.ticks<<","<<e.fluidTime<<","<<j<<","<<vsum[j]*4/N<<","<<peak[j]<<","<<nseed[j]<<","<<hsum[j]*4/N<<","<<rho[j]<<","<<e.alarms()<<"\n";
  if(f%72==0)cout<<"Frame "<<f+1<<" motion "<<f*dt<<" s • "<<gpu<<" GPU s • max "<<maxSpeed<<" m/s"<<endl;
 }
 output.close();monitor.close();
 require(continuity+obstacle+edge+stopped==uint64_t(frames-1)*N,"Path continuity");
 ofstream json(dest/"info.json");
 json<<setprecision(12)<<"{\n \"schema\":1,\"region\":\"quad\",\"warmup\":"<<spin<<",\"air_ms\":"<<a.wind<<",\"from\":"<<a.from<<",\n"
  <<" \"dt\":"<<dt<<",\"ticks_per_sample\":"<<steps<<",\"solver_ticks\":"<<e.ticks<<",\"fluid_s\":"<<e.fluidTime<<",\"gpu_s\":"<<gpu<<",\n"
  <<" \"n\":["<<n.x<<","<<n.y<<","<<n.z<<"],\"spacing\":"<<h.dx<<",\"origin\":["<<h.x<<","<<h.y<<",0],\n"
  <<" \"tracers\":"<<N<<",\"frames\":"<<frames<<",\"max_speed\":"<<maxSpeed<<",\"max_sampled_density_deviation\":"<<maxRho<<",\n"
  <<" \"continuous\":"<<continuity<<",\"reseed\":{\"solid\":"<<obstacle<<",\"edge\":"<<edge<<",\"slow\":"<<stopped<<"},\"alarms\":"<<e.alarms()<<"\n}\n";
 require(json.good(),"Writing record");
 cout<<"Done "<<e.ticks<<" flow steps, "<<continuity<<" segments, "<<gpu<<" GPU s"<<endl;
}
}
int main(int argc, char** argv){
 @autoreleasepool{
  try{
   tests();
   if(argc<3)return 0;
   experiment(argv[1],argv[2],argc>3);
   return 0;
  }catch(const exception& e){cerr<<e.what()<<endl;return 2;}
 }
}
