#include "export.hpp"
#include <cmath>
using namespace UCL;
static void test(Field& f,const string& region,int limit,bool quick,const fs& dump){
 auto& e=f.e;Inputs a;
 f.region(region,a);
 f.plan.size={1024,768};f.plan.fit(e.head);
 f.plan.width=float(e.head.w)*e.head.ds;
 Canvas canvas(e.gpu,1024,768);
 int frames=0;
 auto start=seconds();
 auto run=[&](int wind,int heat,int sky,float dt,bool streaks,bool image){
  @autoreleasepool{
   Cmd c=[e.queue commandBuffer];
   f.advance(c,{wind,heat,sky,dt});
   f.prepare(canvas.w,canvas.h,1.f,.068f);
   if(streaks){f.streaks(c);f.particleTime+=.068f;}
   if(image)f.draw(c,canvas.pass());
   f.finish(c);frames++;
  }
 };
 run(0,1,0,.5f,true,true);
 while(e.ticks<limit||f.completedSky<f.skyIntervals){
  run(max(0,min(31,limit-e.ticks)),0,3,1.f,true,false);
 }
 cout<<region<<" flow "<<e.ticks<<" iterations, "<<e.fluidTime<<" fluid seconds and "<<f.completedSky<<" sky intervals after "<<seconds()-start<<" s."<<endl;
 for(int j=0;j<(quick?2:12);j++)run(0,4,0,60,true,false);
 string path="checks/"+region+"_atlas_";
 for(unsigned k=0;k<10;k++){
  f.mode=Sheet(k);f.arrowsMode=3;
  run(0,0,0,0,false,true);
  cout<<"Layer "<<k<<" "<<f.lastGPU<<" ms"<<endl;
  canvas.save(e.folder/(path+to_string(k)+".png"));
 }
 float maxEnergy=0,daylight=0,maxHours=0;int bad=0,air=0;double mean=0,sk=0;
 for(unsigned k=0;k<f.skyIntervals;k++){
  a.utc=(k+.5f)*24.f/f.skyIntervals;
  if(solar(a).elev>0)daylight+=24.f/f.skyIntervals;
 }
 for(unsigned i=0;i<e.mapsize;i++){
  auto day=((float4*)f.energy.contents)[i];auto panel=((Panel*)e.cal.contents)[i];
  if(!isfinite(day.x)||!isfinite(day.z)||!isfinite(panel.state.x)||day.x>daylight+.02f||day.y>day.x+.001f||day.w>day.z+.001f||day.z<-.001f||day.y<0.f)bad++;
  maxHours=max(maxHours,day.y);maxEnergy=max(maxEnergy,day.z);mean+=day.z;
  sk+=((float*)e.svf.contents)[i];
 }
 cout<<"Map "<<e.mapsize<<" solar samples. "<<daylight<<" h of daylight. Peak effective hours "<<maxHours<<". SW energy max "<<maxEnergy<<" mean "<<mean/e.mapsize<<" kWh/m². Mean sky fraction "<<sk/e.mapsize<<". Invalid "<<bad<<endl;
 require(bad==0&&maxHours>3.f&&maxEnergy>1.f,"Radiation range check failed");
 for(float2 p:{float2{0,-28},float2{-7,-18},float2{0,-69},float2{0,15.5},float2{23.5,43.7}}){
  auto v=f.probe(p);
  cout<<"sample ["<<p.x<<","<<p.y<<"] "<<(v.solid?"solid":"fluid")<<" "<<matnames[v.mat]<<" "<<v.height<<" m, wind "<<v.speed()<<" m/s, SW "<<v.panel.rad.z<<" W/m², T "<<v.panel.state.x<<" °C, q "<<v.panel.state.y<<" W/m², direct "<<v.day.y<<" h, SW "<<v.day.z<<" kWh/m²"<<endl;
 }
 double clock=seconds();double gpu=0;
 for(int i=0;i<20;i++){
  f.mode=Speed;f.arrowsMode=1;
  run(2,1,1,10,true,true);gpu+=f.lastGPU;
 }
 float hz=20./(seconds()-clock);
 cout<<hz<<" full passes per second, mean GPU "<<gpu/20.f<<" ms at "<<canvas.w<<" x "<<canvas.h<<". Estimated working allocation "<<e.allocMB<<" MB. State resets "<<e.alarms()<<endl;
 require(e.alarms()==0,"LBM state out of range");
 if(!dump.empty())snapshot(f,dump,"scenario");
 auto b=e.inputs;b.utc=0.;f.set(b);
 run(0,1,0,2,false,true);
 float flux=0;
 for(unsigned i=0;i<e.mapsize;i++)flux=max(flux,((Panel*)e.cal.contents)[i].rad.z);
 cout<<"UTC midnight instantaneous shortwave max "<<flux<<endl;
 require(flux<.001f,"Artificial sunlight at midnight");
}
int main(int argc,char** argv){
 @autoreleasepool{
  try{
   Field f(argc>1?argv[1]:"climate");
   if(argc==2)return 0;
   string key=argc>2?argv[2]:"quad";
   int limit=argc>3?stoi(argv[3]):500;
   test(f,key,limit,limit<100,argc>4?argv[4]:"");
  }catch(const exception&e){cerr<<"Field check failed. "<<e.what()<<endl;return 2;}
 }
 return 0;
}
