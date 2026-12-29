#include "engine.hpp"
#include <iomanip>
using namespace UCL;
void controls(Engine& e){
 Inputs a;a.wind=5;a.from=325.7; // toward local +X
 cout<<setprecision(7);
 for(int k:{79,172,355}){a.day=k;a.utc=12;auto s=solar(a);cout<<"UTC12 "<<k<<" elevation "<<s.elev<<" bearing "<<s.bearing<<" local "<<s.beam.x<<" "<<s.beam.y<<" "<<s.beam.z<<endl;}
 a.test=1;e.load("free",a);e.advance(0,0,0,true,true);
 double t=seconds();
 for(int i=0;i<4;i++)e.advance(30);
 auto v=(float4*)e.flow.contents;float deviation=0,error=0;
 for(unsigned i=0;i<e.cells;i++){
  deviation=max(deviation,abs(v[i].w-1));float3 q={v[i].x-5,v[i].y,v[i].z};
  error=max(error,simd_length(q));
 }
 cout<<"Uniform flow max speed-vector error "<<error<<" m/s density departure "<<deviation<<" reset cells "<<e.alarms()<<" runtime "<<seconds()-t<<endl;
 a.test=2;a.wind=0.f;a.ext=5.f;a.room=25.f;e.load("slab",a);e.advance(0,0,0,true,true);
 for(int i=0;i<24;i++)e.advance(0,16,1800);
 auto p=((Panel*)e.cal.contents)[0];
 cout<<"Steady homogeneous slab 0.20 m, k=1, h=10, 5/25 C. Exact = -50 W/m2, got "<<p.state.y<<" W/m2, outer "<<p.state.x<<" C, residual "<<p.state.z-p.state.y<<endl;
 a.test=3;a.wind=5;e.load("block",a);e.advance(0,0,0,true,true);
 for(int i=0;i<25;i++)e.advance(24);
 v=(float4*)e.flow.contents;int solid=0;float nonzero=0,disturbance=0,ux0=0,ux1=0;
 for(unsigned i=0;i<e.cells;i++){
  if(((uint8_t*)e.mask.contents)[i]==255){
   solid++;nonzero=max(nonzero,simd_length(v[i].xyz));
  }else disturbance=max(disturbance,abs(v[i].y));
 }
 ux0=v[e.index(e.pixel(12,28),4)].x;
 ux1=v[e.index(e.pixel(54,28),4)].x;
 cout<<"Bluff body test free-slip floor. Solid cells "<<solid<<" max speed "<<nonzero<<", peak lateral "<<disturbance<<" approach "<<ux0<<" wake "<<ux1<<" alarms "<<e.alarms()<<endl;
 require(error<.03f&&deviation<.001f&&abs(p.state.y+50.f)<.12f&&abs(p.state.x-10.f)<.025f&&solid>1&&nonzero<.00001f&&disturbance>.12f&&ux0>ux1&&e.alarms()==0,"One or more verification controls failed");
}
void district(Engine& e,string key,int count){
 Inputs a;
 e.load(key,a);
 double start=seconds(),total=0;
 cout<<key<<" <"<<e.uniform.n.x<<","<<e.uniform.n.y<<","<<e.uniform.n.z<<"> "<<e.allocMB<<" MB"<<endl;
 double prime=e.advance(0,0,0,true,true);
 double warm=seconds()-start;
 for(int i=0;i<count;i+=8){
  total+=e.advance(min(8,count-i));
  if(i%96==88){cout<<"progress "<<i+8<<" steps in "<<total<<"s. alarms "<<e.alarms()<<endl;require(e.alarms()==0,"Check velocity stability");}
 }
 double flowTime=seconds()-start-warm;
 double initHeat=e.advance(0,8,60.f,true,false);
 auto v=(float4*)e.flow.contents;auto z=(Panel*)e.cal.contents;auto m=(unsigned char*)e.mask.contents;
 int air=0;double mean=0;float lowest=999,highest=-1,drift=0,hottest=-1,coldest=999,solarMax=0;
 for(unsigned i=0;i<e.cells;i++)if(m[i]!=255){
  float mag=simd_length(v[i].xyz);mean+=mag;air++;highest=max(mag,highest);lowest=min(mag,lowest);drift=max(drift,abs(v[i].w-1));require(isfinite(mag),"invalid flow");
 }
 for(unsigned i=0;i<e.mapsize;i++){
  hottest=max(hottest,z[i].state.x);coldest=min(coldest,z[i].state.x);solarMax=max(solarMax,z[i].rad.z);require(isfinite(z[i].state.x),"invalid temperature");
 }
 cout<<"Init "<<prime<<" GPU s, "<<warm<<"s wall; "<<count<<" steps, "<<fixed<<setprecision(3)<<count/flowTime<<" updates/s, "<<count*1.e-6*e.cells/flowTime<<" MLUPS, sun & 8 heat updates "<<initHeat<<" s"<<endl;
 cout<<"Fluid cells "<<air<<" speed min/mean/max "<<lowest<<" "<<mean/air<<" "<<highest<<" m/s. max |rho - 1| "<<drift<<", alarms "<<e.alarms()<<endl;
 cout<<"Surface "<<coldest<<" – "<<hottest<<" C. Max horizontal SW "<<solarMax<<" W/m²."<<endl;
 fs root=e.folder/"checks";
 vector<float4> xy(e.mapsize);
 for(unsigned i=0;i<xy.size();i++){
  auto b=e.index(i,1.65);xy[i]=v[b];
  if(m[b]==255)xy[i]=0;
 }
 ofstream f(root/(key+"_plate.bin"),ios::binary);
 f.write((char*)&e.head,sizeof(e.head));f.write((char*)xy.data(),xy.size()*16);
 f.write((char*)z,e.cal.length);f.write((char*)e.svf.contents,e.svf.length);
 require(e.alarms()==0&&solarMax>0,"Numerical safeguards triggered");
}
int main(int argc,char**argv){
 @autoreleasepool{
  try{
   Engine e(argc>1?argv[1]:"climate");
   cout<<"Metal device "<<e.gpu.name.UTF8String<<endl;
   if(argc<3||string(argv[2])=="controls")controls(e);
   else district(e,argv[2],argc>=4?stoi(argv[3]):96);
  }catch(const std::exception& x){cerr<<"Bench: "<<x.what()<<endl;return 2;}
 }
}

