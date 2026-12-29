// Quantitative controls for the vertical solar and transient conduction layers.
// Build with Metal and Foundation, use climate/envelope.py for the small fixture.
#include "engine.hpp"
#include <algorithm>
#include <iomanip>
using namespace UCL;
using namespace std;
struct Node{float4 pos,params;};
static const char *inspectKernel=R"MSL(
kernel void addressWall(constant U& u[[buffer(0)]],device const uint2* lines[[buffer(1)]],
 device const uint* cells[[buffer(2)]],device const WallNode* walls[[buffer(3)]],
 device const Panel* balance[[buffer(4)]],device float4 *difference[[buffer(5)]],
 uint id[[thread_position_in_grid]]){
 float3 p=walls[id].point.xyz,n=float3(wallNormal(walls[id]),0.f);
 float a=onWall3(p,n,5.f,true,u,FACET_SEND);
 float b=onWall3(p,n,5.f,false,u,FACET_SEND);
 float c=onWall3(p,-n,5.f,false,u,FACET_SEND);
 float d=onWall3(p,float3(.0f,.0f,1.f),5.f,false,u,FACET_SEND);
 difference[id]=float4(a-balance[id].state.x,b-balance[id].rad.z,c,d);
}
)MSL";
static void addresses(Engine& e,bool analytic){
 auto fn=e.kernel(@"addressWall");
 auto out=e.block(e.wallCount*sizeof(float4));
 auto cb=[e.queue commandBuffer];
 e.wallRun(cb,fn,{e.wallTable,e.wallList,e.wallRows,e.wallCal,out});
 [cb commit];[cb waitUntilCompleted];
 if(cb.error)throw runtime_error(cb.error.localizedDescription.UTF8String);
 auto g=(const float4*)out.contents;
 int high=0,skip=0,back=0,above=0;
 for(unsigned i=0;i<e.wallCount;i++){
  if(abs(g[i].x)>.01f||abs(g[i].y)>.01f)high++;
  if(g[i].x< -900000)skip++;
  if(g[i].z> -900000)back++;
  if(g[i].w> -900000)above++;
 }
 cout<<"Address test "<<e.wallCount<<" interpolated "<<high<<" omitted "<<skip<<" reverse "<<back<<" horizontal "<<above<<endl;
 if(analytic)require(high==0&&back==0&&above==0,"Lookups on fixture");
}
static void verify(Engine& e){
 Inputs a;a.wind=0.f;a.day=96;a.cloud=.10f;
 double v=10.0;
 for(int i=7500;i<11600;i++){
  a.utc=i/600.f;auto s=solar(a);
  if(s.elev<8||s.beam.y>=0||abs(s.beam.x)>=v)continue;
  v=abs(s.beam.x);e.inputs=a;
 }
 a=e.inputs;
 e.load("test",a);e.walls();
 require(e.wallCount==5256,"Exterior area changed");
 auto src=(const Node*)e.wallRows.contents;
 auto panels=(const Panel*)e.wallCal.contents;
 auto hv=(const Heat*)e.wallHeat.contents;
 auto sky=(const float*)e.wallSVF.contents;
 auto idx=[&](float x,float y,float z){
  for(unsigned i=0;i<e.wallCount;i++){
   if(simd_distance(src[i].pos.xyz,float3{x,y,z})<.001f)return i;
  }
  throw runtime_error("Missing sample");
 };
 int f=idx(19.25,14,2.25),b=idx(19.25,20,2.25),r=idx(40.25,17,2.25);
 Sun s=solar(a);
 cout<<"UTC "<<a.utc<<" sun "<<s.bearing<<" alt "<<s.elev<<" DNI "<<s.DNI<<endl;
 cout<<"Normal "<<s.beam.x<<" "<<s.beam.y<<" "<<s.beam.z<<endl;
 e.advance(0,0,0,true,true);
 for(auto i:{f,b,r}){
  auto &p=panels[i];
  cout<<"Sample "<<i<<" α "<<src[i].pos.w<<" sky "<<sky[i]<<" direct "<<p.rad.x<<" diffuse+return "<<p.rad.y<<" total "<<p.rad.z<<endl;
 }
 float exact=s.DNI*-s.beam.y;
 require(exact>100&&abs(panels[f].rad.x-exact)<.005f,"Incidence on southward test wall");
 require(panels[b].rad.x<.001f,"Backlighting failed");
 require(panels[r].rad.x<.001f,"Missing occluder");
 int west=idx(17,16.25,2.25);
 cout<<"Unobstructed analogue sky "<<sky[west]<<" of 0.5"<<endl;
 require(abs(sky[west]-.5f)<.00001f,"Isotropic half sky");
 require(sky[r]<.39f,"Obstructed sky");
 for(int j=0;j<10;j++)e.advance(0,12,15.f);
 addresses(e,true);
 float diff=panels[f].state.x-panels[b].state.x;
 cout<<"After 30 min, front and rear "<<panels[f].state.x<<", "<<panels[b].state.x<<" C. Difference "<<diff<<" K."<<endl;
 require(diff>.25f,"Thermal polarity");
 auto t0=hv[f];e.advance(0,1,60.f);
 auto t1=hv[f];auto material=catalog()[11];
 double power=simd_dot(material.cap0*material.dim0,t1.outer-t0.outer)+simd_dot(material.cap1*material.dim1,t1.inner-t0.inner);
 double io=panels[f].state.z-panels[f].state.y;
 double residual=power/60.-io;
 cout<<"Storage "<<power/60.<<" boundary "<<io<<" residual "<<residual<<" W/m²."<<endl;
 require(abs(residual)<.21,"Energy conservation");
 e.inputs.utc=0.0;e.advance(0,0,0,true,false);
 unsigned count=0;
 for(unsigned i=0;i<e.wallCount;i++){
  if(abs(panels[i].rad.z)>.00001f)count++;
  require(isfinite(panels[i].state.x),"Invalid wall temperature");
 }
 cout<<"Night exceptions "<<count<<" / "<<e.wallCount<<endl;
 require(count==0,"Light after dark");
 // The face transfer should agree with the analytic steady 1-D resistance.
 e.inputs=a;e.inputs.utc=0;e.inputs.ext=5.f;e.inputs.room=25.f;e.inputs.cloud=1.f;
 e.advance(0,0,0,true,true);
 auto &m=((Material*)e.materials.contents)[11];
 m.surface.y=0;
 for(int j=0;j<24;j++)e.advance(0,24,3600.);
 double resistance=1./5.7+1./m.surface.z+simd_reduce_add(m.dim0/m.k0)+simd_reduce_add(m.dim1/m.k1);
 double ans=-20./resistance;
 cout<<"Steady through-flux "<<panels[f].state.y<<" analytical "<<ans<<" W/m². h="<<panels[f].state.w<<endl;
 require(abs(ans-panels[f].state.y)<.01,"Multilayer steady conduction");
 require(e.alarms()==0,"Solver guard activated");
}
static void actual(Engine& e,const string &name,int steps,const string &op){
 Inputs a;a.day=173;a.utc=13.f;a.wind=3.7;a.from=230.;
 e.load(name,a);e.walls();require(e.wallCount>0,"Missing façade samples");
 cout<<"Wall grid "<<name<<" samples "<<e.wallCount<<" MB "<<e.allocMB<<" init "<<e.advance(0,0,0,true,true)<<" s"<<endl;
 double elapsed=0;
 for(int i=0;i<steps;i+=4)elapsed+=e.advance(min(4,steps-i),2,15.f);
 cout<<"Updates/s "<<steps/elapsed<<" heat "<<e.thermalTime<<" wind "<<e.fluidTime<<endl;
 auto src=(const Node*)e.wallRows.contents;
 auto panel=(const Panel*)e.wallCal.contents;
 auto sky=(const float*)e.wallSVF.contents;
 double lo=1.e9,hi=-1.e9,peak=0;unsigned n=0;
 addresses(e,false);
 ofstream output(op);
 output<<setprecision(7)<<"x_m,y_m,z_m,normal_x,normal_y,sky_factor,assembly,mesh,dir_W_m2,indirect_W_m2,sw_W_m2,t_surf_C,q_in_W_m2,q_outer_W_m2,h_W_m2K\n";
 for(unsigned i=0;i<e.wallCount;i++){
  auto q=panel[i].state,g=panel[i].rad,p=src[i].pos,extra=src[i].params;
  if(!isfinite(g.z)||g.z<-.1f||!isfinite(q.x)||sky[i]>.5002f||sky[i]<-.0001f||abs(g.x+g.y-g.z)>.001f)throw runtime_error("Bad value");
  if(q.x<lo)lo=q.x;if(q.x>hi)hi=q.x;if(g.z>peak)peak=g.z;if(g.x>1.f)n++;
  output<<p.x<<','<<p.y<<','<<p.z<<','<<cosf(p.w)<<','<<sinf(p.w)<<','<<sky[i]<<','<<int(extra.y)<<','<<int(extra.w)<<','
   <<g.x<<','<<g.y<<','<<g.z<<','<<q.x<<','<<q.y<<','<<q.z<<','<<q.w<<'\n';
 }
 cout<<"C "<<lo<<" .. "<<hi<<" peak W/m² "<<peak<<" directly lit "<<n<<" alarms "<<e.alarms()<<endl;
 require(e.alarms()==0 && peak>100 && lo<hi && lo>-45&&hi<90,"Unstable façade trial");
}
// A read-only test of the two actual wall kernels. Supply air probes
// directly, without starting the flow solver, loading the full wall table,
// or writing any grid. Diffuse sky carries 100 W/m², all bounce and tree
// attenuation are disabled. Angles are imposed in local coordinates.
static void aperture(Engine& e,const string& name){
 const bool synthetic=name=="synthetic";
 Header h{};
 vector<Column> cols;
 array<float3,4> probes{};
 const int count=synthetic?4:3;
 if(synthetic){
  h={0x55434c33,512,96,24,4,5,0,0,1,.25f};
  cols.resize(h.w*h.h);
  for(int j=0;j<h.h;j++)for(int i=0;i<h.w;i++){
   auto& c=cols[j*h.w+i];
   if(j>=40)c={1000,0,0,100,800};
   if(j>=16&&j<21)c.roof=375;
   if(j==44&&i==280)c={1000,0,0,0,0};
  }
  // Last probe is only 5 cm under the roof, 12.5 cm from its edge.
  // A first fixed step of .829 cells would jump over this obstruction.
  probes={float3{64.125f,18.125f,2.25f},float3{64.125f,18.125f,4.25f},
          float3{70.125f,18.125f,2.25f},float3{58.125f,10.125f,7.95f}};
 }else{
  require(name=="quad"||name=="campus","Expected synthetic, quad or campus");
  ifstream file(e.folder/"assets"/(name+".grid"),ios::binary);
  require(bool(file.read((char*)&h,sizeof h))&&h.magic==0x55434c33&&h.w==1024&&h.h==768&&
          h.extra==4&&h.nfield==5&&h.ds==(name=="quad"?.25f:.75f),"Check aperture domain");
  cols.resize(h.w*h.h);
  require(bool(file.read((char*)cols.data(),cols.size()*sizeof(Column))),"Incomplete aperture geometry");
  probes={float3{.25f,7.8575f,7.25f},float3{.25f,7.8575f,10.25f},float3{1.27f,7.8575f,7.25f}};
 }
 array<Node,4> rows{};
 for(int i=0;i<count;i++){
  auto p=probes[i];
  int x=int(floorf((p.x-h.x)/h.ds)),y=int(floorf((p.y-h.y)/h.ds));
  require(x>=0&&y>=0&&x<h.w&&y<h.h,"Probe outside grid");
  auto c=cols[x+y*h.w];
  require(c.roof>c.soffit&&100*p.z>c.level&&100*p.z<c.soffit,"Aperture probe outside passage");
  rows[i]={{p.x,p.y,p.z,-float(UCL::pi/2.)},{0,11,0,float(i)}};
 }
 auto data=[&](const void* src,size_t size){
  Buffer b=e.block(size);
  if(src)memcpy(b.contents,src,size);else memset(b.contents,0,size);
  return b;
 };
 Inputs a;a.canopy=0;
 e.uniform=pack(a,h,15.f);
 e.uniform.T.w=100.f;
 e.wallCount=unsigned(count);
 e.uniform.control.w=float(e.wallCount);
 auto m=catalog(a.insulation);
 auto grid=data(cols.data(),cols.size()*sizeof(Column)),wall=data(rows.data(),sizeof(rows));
 auto panel=data(nullptr,sizeof(Panel)*rows.size()),factors=data(nullptr,sizeof(float)*rows.size());
 auto ground=data(nullptr,sizeof(Panel)*cols.size()),book=data(m.data(),sizeof m);
 auto horizon=e.kernel(@"wallHorizon"),sun=e.kernel(@"wallRadiation");
 const float angles[]={4,17,27,48};
 const auto sky=(const float*)factors.contents;
 const auto result=(const Panel*)panel.contents;
 int transmission[4][4]={};
 for(int j=0;j<4;j++){
  float angle=angles[j]*float(UCL::rad);
  e.uniform.sun={0,-cosf(angle),sinf(angle),800.f};
  auto cb=[e.queue commandBuffer];require(cb!=nil,"Missing aperture command buffer");
  if(j==0)e.wallRun(cb,horizon,{grid,wall,factors});
  e.wallRun(cb,sun,{grid,wall,factors,ground,panel,book});
  [cb commit];[cb waitUntilCompleted];
  if(cb.error)throw runtime_error(cb.error.localizedDescription.UTF8String);
  for(int i=0;i<count;i++){
   auto r=result[i].rad;
   int pass=r.w>.5f?1:0;
   require(isfinite(sky[i])&&sky[i]>0.f&&sky[i]<.5f,"Unexpected covered sky fraction");
   require(fabsf(r.w-pass)<.0001f&&fabsf(r.x-800.f*cosf(angle)*pass)<.012f&&
           fabsf(r.y-100.f*sky[i])<.002f&&fabsf(r.z-r.x-r.y)<.002f,"Aperture energy terms");
   transmission[i][j]=pass;
  }
 }
 for(int i=0;i<count;i++){
  cout<<"Aperture "<<name<<" "<<i<<" "<<setprecision(9)<<sky[i];
  for(int q:transmission[i])cout<<" "<<q;
  cout<<endl;
 }
 require(sky[0]>sky[1],"Upper probe should see less sky");
 for(int i=0;i<count;i++){
  require(transmission[i][1]==(i!=2)&&transmission[i][2]==(i==0)&&!transmission[i][3],
          "A pier, eave or opening is incorrectly classified");
  if(synthetic)require(transmission[i][0]==(i==1||i==3),"Parapet or first-cell beam test failed");
 }
}
int main(int argc,char**argv) {
 @autoreleasepool{
  try{
   fs base=argc<2?"climate":argv[1];
   Engine sim(base,nil,loadText(base/"../viewer/climate3.metal")+"\n"+inspectKernel);
   if(argc<3){sim.folder/="checks/facade";verify(sim);}
   else if((argc==3||argc==4)&&string(argv[2])=="aperture")aperture(sim,argc==4?argv[3]:"synthetic");
   else if(argc==5)actual(sim,argv[2],atoi(argv[3]),argv[4]);
   else throw runtime_error("wall_check climate [quad 320 output.csv | aperture [synthetic|quad|campus]]");
  }catch(const std::exception& e){cerr<<e.what()<<endl;return 1;}
  return 0;
 }
}
