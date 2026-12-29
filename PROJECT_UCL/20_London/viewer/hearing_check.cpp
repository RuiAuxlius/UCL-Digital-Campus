// CPU checks for the output-only audio engine. No device is opened.
#include "sound3.hpp"
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
using namespace ucl_sound3;
static void need(bool v,const char* s){if(!v)throw std::runtime_error(s);}
static float db(float x){return 20.f*log10f(std::max(x,1.e-9f));}
int main(int argc,char**argv){
 if(argc!=3&&argc!=4)return 2;
 const Vec quad={11.862f,-38.618f,2.65f},north={0,1,0},south={0,-1,0};
 bool save=argc==4;
 std::ofstream file;
 if(save)file.open(argv[3],std::ios::binary|std::ios::trunc);
 Location a;
 auto base=a.at(false,quad,north,0,1,false,false);
 auto left=base,right=base,night=base,calm=base,other=base;
 thermalWeather(left,north,Vec{3.5,0,0},45.);
 thermalWeather(right,north,Vec{-3.5,0,0},45.);
 thermalWeather(other,south,Vec{3.5,0,0},45.);
 thermalWeather(calm,north,Vec{0,0,0},45.);
 thermalWeather(night,north,Vec{3.5,0,0},-20.);
 need(left.value[WindPan]<-.3f&&right.value[WindPan]==-left.value[WindPan]&&other.value[WindPan]==right.value[WindPan],"Orientation");
 need(calm.value[Air]*20<left.value[Air]&&calm.value[Leaves]*10<left.value[Leaves],"Calm");
 need(left.value[Birds]>.01f&&night.value[Birds]<.05f*left.value[Birds],"Sun altitude");
 auto covered=a.at(false,quad,north,0,1,true,false);
 auto stored=covered;
 thermalWeather(covered,north,Vec{44,22,0},-4.);
 need(covered.value==stored.value,"Covered position received external wind");
 // Compare two ears with identical recordings, random seeds and absolute
 // time. Only the sign of the fluid velocity changes between takes.
 auto bearing=[&](Control c){
   auto e=std::make_unique<Engine>();
   need(e->loadSoundwalk(argv[1],11),"Missing pack");e->auditorium();
   e->box.audible.store(true);e->box.post(c);
   double q[2]={};
   for(int j=0;j<300;j++){
    float lr[960];e->render(lr,lr+1,480,2);
    if(j>40)for(int k=0;k<960;k++)q[k&1]+=double(lr[k])*lr[k];
   }
   return db(sqrt(q[1]/q[0]));
 };
 float bl=bearing(left),br=bearing(right);
 printf("Paired R/L %.3f to %.3f dB (swing %.3f dB)\n",bl,br,br-bl);
 need(br-bl>2.f,"Orientation not audible");
 auto engine=std::make_unique<Engine>();
 need(!engine->loadSoundwalk(argv[2]),"Corrupt header accepted");
 need(engine->loadSoundwalk(argv[1],11),"Missing pack");
 engine->auditorium();
 engine->box.post(base);
 float lr[960];
 need(engine->render(lr,lr+1,480,2),"Audio was enabled on launch");
 for(float x:lr)need(x==0.f,"Default state has residue");
 double peak=0,energy=0;
 uint64_t total=0;
 int totalSteps=0;
 struct Test {
  const char* id;
  Vec p,wind;
  bool east,cover,move,fly,muted;
  int weather;
  float alt;
 };
 Test all[]={
  {"dawn",quad,{0,0,0},false,false,false,false,false,1,-12},
  {"west",quad,{3.5,0,0},false,false,false,false,false,1,54},
  {"east",quad,{-3.5,0,0},false,false,false,false,false,1,54},
  {"paving",{0,-39,1.64},{2.5,.7,0},false,false,true,false,false,0,31},
  {"risers",{0,-14,1.64},{2.5,.7,0},false,false,true,false,false,0,31},
  {"pit",{-2,69,3.68},{3.5,0,0},false,true,true,false,false,1,31},
  {"bridge",{-4,45,1.8},{0,0,0},true,false,true,false,false,2,38},
  {"flight",{11,-36,12},{4.3,0,0},false,false,true,true,false,1,33},
  {"road",{3,-82,1.64},{6,1,0},false,false,false,false,false,6,8},
  {"inside",{3,-82,1.64},{6,1,0},false,true,false,false,false,6,8},
  {"muted",quad,{9,0,0},false,false,false,false,true,6,23}};
 double levels[11]={};
 int which=0;
 for(const auto &t:all){
  engine->box.audible.store(!t.muted);
  auto init=engine->steps();
  int ticks=400;
  a.reset();auto loc=t.p;
  double e=0,r=0,l=0;
  for(int k=0;k<ticks;k++){
   float d=t.move?.0152f:0.f;
   loc.y+=d;
   if(which==4)loc.z+=d*.447f;
   auto c=a.at(t.east,loc,north,d,t.weather,t.cover,t.fly);
   if(!t.east)thermalWeather(c,north,t.wind,t.alt);
   engine->box.post(c);
   engine->render(lr,lr+1,480,2);
   if(save)file.write((char*)lr,sizeof(lr));
   for(int j=0;j<960;j++){
    double x=lr[j];
    need(std::isfinite(x)&&fabs(x)<.6,"Invalid sample");
    peak=std::max(peak,fabs(x));
    energy+=x*x;++total;
    if(k>=80){e+=x*x;if(j&1)r+=x*x;else l+=x*x;}
   }
  }
  int steps=engine->steps()-init;
  if(t.move&&!t.fly)need(steps>=8&&steps<=13,"Footstep count");
  else need(!steps,"Unwanted step");
  totalSteps+=steps;
  double val=sqrt(e/(960*(ticks-80)));
  if(t.muted)need(val==0.,"Mute tail");
  if(!t.muted)need(val>1.e-5,"Expected an ambience layer");
  levels[which++]=val;
  printf("%s rms %.3f dBFS, R/L %.2f dB, %d steps\n",t.id,db(val),db(sqrt((1.e-20+r)/(1.e-20+l))),steps);
 }
 need(levels[0]<levels[1]&&levels[9]<.5*levels[8],"Distance / cover");
 printf("PASS %llu stereo frames, %d steps, %.3f dBFS RMS, %.3f dBFS peak\n",total/2,totalSteps,db(sqrt(energy/total)),db(peak));
 return 0;
}
