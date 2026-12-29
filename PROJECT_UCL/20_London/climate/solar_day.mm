// A repeating solar day in the real Quad mesh. The Metal kernels are the
// same ones that drive the interactive lab. The wind has its own clock.
// Build with Foundation and Metal, see climate/README.md.
#include "engine.hpp"
#include <iomanip>
#include <iostream>
#include <vector>
#include <numeric>
#include <array>
using namespace UCL;
using namespace std;
namespace {
struct Face {float4 p,extra;};
struct Pick {uint32_t source; bool vertical;};
struct Place {
 int16_t x,y; uint16_t z,yaw;
 uint8_t fabric,sky; int16_t vx,vy,vz;
};
struct Hour {int16_t centikelvinOffset,centiwatts;uint16_t deciwatts;};
static_assert(sizeof(Face)==32 && sizeof(Place)==16 && sizeof(Hour)==6);
template<class A> auto ptr(Buffer b){return static_cast<const A*>(b.contents);}
template<class A> void fileout(const fs& p, const vector<A>& v){
 ofstream out(p,ios::binary);
 require(out.good(),"Cannot open "+p.string());
 out.write((const char*)v.data(),v.size()*sizeof(A));
 require(out.good(),"Short write "+p.string());
}
int16_t signedWord(double x,double factor){
 long n=lround(x*factor);
 require(isfinite(x)&&n>=-32768&&n<=32767,"Signed field out of range");
 return (int16_t)n;
}
uint16_t positiveWord(double x,double factor){
 long n=lround(x*factor);
 require(isfinite(x)&&n>=0&&n<=65535,"Unsigned field out of range");
 return (uint16_t)n;
}
struct YearDay {
 Engine &e;
 fs dir;
 Header h;
 vector<Pick> picks;
 vector<Place> points;
 vector<Hour> all;
 vector<float3> totals;
 vector<float2> energy;
 vector<float4> windMean;
 vector<float> midnight;
 double totalGpu=0,peak=0,drift=0,finalMean=0,maxMean=0,velocityChange=0,dailyDrift=0,dailyRms=0;
 int days=0,nx,ny,stepMins,substeps,windSteps,snapMinutes=30,nAverage=0;
 double minSpeed=1.e9,maximumT=-1.e9,minimumT=1.e9,peakFlux=0,maxSun=0,maxBalance=0,rmsBalance=0;
 int absoluteStep=0;
 YearDay(Engine& e,fs where,int n,int blockMinutes,int sub):e(e),dir(where),h(e.head),stepMins(blockMinutes),substeps(sub),windSteps(n){
  require(h.ds==.25f && h.extra==4 && e.wallCount>0,"Use the central court with façade data");
  require((snapMinutes%stepMins)==0&&stepMins>=1&&substeps>0,"Time blocks must exactly divide half an hour");
  require(windSteps>0 && windSteps%16==0,"Use complete blocks of 16 lattice steps");
  nx=h.w/2;ny=h.h/2;
  filesystem::create_directories(dir);
 }
 void accumulate(){
  const auto *v=ptr<float4>(e.flow);
  const auto *mask=ptr<uint8_t>(e.mask);
  if(!nAverage)windMean.resize(e.cells);
  double d=0.;size_t count=0;
  for(unsigned i=0;i<e.cells;i++)if(mask[i]!=255){
   float q=simd_length(v[i].xyz);
   require(isfinite(q)&&isfinite(v[i].w),"Nonfinite velocity");
   peak=max(peak,double(q));drift=max(drift,double(abs(v[i].w-1.f)));
   if(!nAverage)windMean[i]=v[i];
   else {
    auto delta=v[i]-windMean[i];
    windMean[i]+=delta/float(nAverage+1);
    d+=simd_length_squared(delta.xyz);
   }
   count++;
  }else windMean[i]={0,0,0,0};
  if(nAverage>0)velocityChange=sqrt(d/count);
  nAverage++;
 }
 void flow(){
  totalGpu+=e.advance(0,0,0,true,true);
  const int stride=max(1,min(8,windSteps/(16*24)));
  ofstream report(dir/"flow.csv");
  report<<"tick,fluid_s,peak_sampled_ms,max_density_departure,rms_distance_to_running_mean_ms,alarms\n";
  // Keep the last 24 samples at most 128 ticks apart. There is no implicit
  // claim of steady convergence. Save the difference to the temporal mean.
  int blocks=windSteps/16;
  for(int b=1;b<=blocks;b++){
   totalGpu+=e.advance(16);
   if((blocks-b)%stride==0 && (blocks-b)<24*stride){
    accumulate();
    report<<e.ticks<<","<<e.fluidTime<<","<<peak<<","<<drift<<","<<velocityChange<<","<<e.alarms()<<endl;
   }
   if(b%48==0||b==blocks)cout<<"Wind "<<e.ticks<<"   "<<e.fluidTime<<" s   "<<totalGpu<<" GPU s   alarms "<<e.alarms()<<endl;
   require(e.alarms()==0,"Velocity alarm");
  }
  require(nAverage>0,"No velocity history");
  size_t n=0;
  for(auto v:windMean)if(v.w>.1f){
   double q=simd_length(v.xyz);
   maxMean=max(maxMean,q);minSpeed=min(minSpeed,q);finalMean+=q;n++;
  }
  finalMean/=max(size_t(1),n);
  memcpy(e.flow.contents,windMean.data(),e.flow.length);
  windMean.clear();windMean.shrink_to_fit();
  cout<<nAverage<<" samples   max speed "<<peak<<" max density departure "<<drift<<" rms residual "<<velocityChange<<endl;
 }
 void sites(){
  const auto *g=ptr<Column>(e.terrain);
  const auto *rows=ptr<Face>(e.wallRows);
  const auto *vel=ptr<float4>(e.flow);
  const auto *sky=ptr<float>(e.svf);
  const auto *ws=ptr<float>(e.wallSVF);
  auto add=[&](Pick p,float x,float y,float z,float a,int m,float k,float4 uvw){
   require(isfinite(k)&&k>=-1.e-6f&&k<=1.00001f&&m>=0&&m<12,"Geometry code out of range");
   uint16_t yaw=p.vertical?uint16_t(lround(fmod(atan2(sin(a),cos(a))+2*UCL::pi,2*UCL::pi)*65533/(2*UCL::pi))):uint16_t(65535);
   points.push_back({signedWord(x,100.),signedWord(y,100.),positiveWord(z,100.),yaw,(uint8_t)m,
     (uint8_t)lround(255*k),signedWord(uvw.x,256),signedWord(uvw.y,256),signedWord(uvw.z,256)});
   picks.push_back(p);
  };
  // Every other cell for the horizontal field. Keep all sampled walls
  // including the slender stone openings and both column faces.
  for(int y=1;y<h.h;y+=2)for(int x=1;x<h.w;x+=2){
   unsigned j=y*h.w+x;
   float z=.01f*g[j].roof;
   float4 v=vel[e.index(j,z+1.75f)];
   if(v.w==0.f)v=vel[e.index(j,z+1.75f+h.dx)];
   add({j,false},h.x+(x+.5f)*h.ds,h.y+(y+.5f)*h.ds,z,0.f,g[j].mat,sky[j],v);
  }
  for(unsigned i=0;i<e.wallCount;i++){
   auto p=rows[i].p;auto a=rows[i].extra;
   float4 v={0,0,0,0};
   for(int k=0;k<4;k++){
    float r=a.x+(.56f+.56f*k)*h.dx;
    float x=p.x+r*cosf(p.w),y=p.y+r*sinf(p.w);
    if(x<h.x||x>=h.x+h.w*h.ds||y<h.y||y>=h.y+h.h*h.ds)continue;
    v=vel[e.index(e.pixel(x,y),p.z)];
    if(v.w>.1f)break;
   }
   add({i,true},p.x,p.y,p.z,p.w,int(a.y),ws[i],v);
  }
  fileout(dir/"points.bin",points);
  all.resize(points.size());totals.resize(points.size());energy.resize(points.size());
  cout<<"Sky plan "<<nx<<" x "<<ny<<" and "<<e.wallCount<<" façade samples"<<endl;
 }
 void doTime(int minutes,bool track=false){
  e.inputs.utc=float(minutes%1440)/60.f;
  float dt=60.f*stepMins/substeps;
  if(track){
   for(int i=0;i<substeps;i++){
    totalGpu+=e.advance(0,1,dt,i==0,false);
    const auto *a=ptr<Panel>(e.cal),*b=ptr<Panel>(e.wallCal);
    for(unsigned k=0;k<picks.size();k++){
     auto p=picks[k];
     auto f=(p.vertical?b:a)[p.source];
     totals[k]+=float3{f.rad.z,f.state.y,f.state.z}*(dt/3.6e6f);
    }
   }
  }else totalGpu+=e.advance(0,substeps,dt,true,false);
  absoluteStep+=substeps;
 }
 vector<float> state(){
  vector<float> res;
  res.reserve(picks.size());
  const auto *a=ptr<Panel>(e.cal),*b=ptr<Panel>(e.wallCal);
  for(auto p:picks)res.push_back((p.vertical?b:a)[p.source].state.x);
  return res;
 }
 void prime(int maxDays){
  require(maxDays>0,"Specify at least one day for thermal initialisation");
  // Spin the multilayer fabric up using identical boundary conditions.
  // Only the final simulated day goes into the playback.
  ofstream report(dir/"days.csv");
  report<<"day,rms_end_to_end_K,maximum_end_to_end_K\n";
  for(int day=1;day<=maxDays;day++){
   for(int m=stepMins;m<=1440;m+=stepMins)doTime(m);
   auto now=state();days=day;
   if(day>1){
    dailyRms=dailyDrift=0.;
    for(unsigned i=0;i<now.size();i++){
     double t=abs(now[i]-midnight[i]);dailyDrift=max(dailyDrift,t);dailyRms+=t*t;
    }
    dailyRms=sqrt(dailyRms/now.size());
    cout<<"Spin "<<day<<" days   closure RMS "<<dailyRms<<" K   maximum "<<dailyDrift<<" K   "<<totalGpu<<" GPU s"<<endl;
    report<<day<<","<<dailyRms<<","<<dailyDrift<<endl;
   }
   midnight=std::move(now);
   if(day>2&&dailyDrift<.045)break;
  }
 }
 void snapshot(int minute,ofstream& raw){
  const auto *a=ptr<Panel>(e.cal),*b=ptr<Panel>(e.wallCal);
  const auto *A=ptr<Heat>(e.heat),*B=ptr<Heat>(e.wallHeat);
  auto mat=catalog(e.inputs.insulation);
  bool save=(minute%snapMinutes)==0;

  double drift2=0.,worst=0.;
  for(unsigned k=0;k<picks.size();k++){
   const auto p=picks[k];
   const auto &v=(p.vertical?b:a)[p.source];
   const auto &heat=(p.vertical?B:A)[p.source];
   auto s=v.state;
   auto r=v.rad;
   require(isfinite(s.x+s.y+s.z+s.w+r.x+r.y+r.z)&&r.x>=-.01f&&r.y>=-.01f&&abs(r.z-r.x-r.y)<.002f,"Flux error");
   if(save){
    const auto &pt=points[k];
    float3 wind={float(pt.vx),float(pt.vy),float(pt.vz)};
    require(abs(s.w-5.7f-3.8f*simd_length(wind)/256.f)<.025f,"Wall and air sampling disagree");
    maximumT=max(maximumT,double(s.x));minimumT=min(minimumT,double(s.x));
    peakFlux=max(peakFlux,abs(double(s.y)));maxSun=max(maxSun,double(r.z));
    all[k]={signedWord(s.x,100.),signedWord(s.y,100.),positiveWord(max(0.f,r.z),10.)};
   }
   if(minute==0||minute==1440){
    const auto &m=mat[points[k].fabric];
    float stored=simd_reduce_add(heat.outer*(m.cap0*m.dim0))+simd_reduce_add(heat.inner*(m.cap1*m.dim1));
    if(minute==0){energy[k]={stored,0.f};totals[k]={0,0,0};}
    else{
     energy[k].y=stored;
     double delta=abs(midnight[k]-s.x);drift2+=delta*delta;worst=max(worst,delta);
    }
   }

  }
  if(save)raw.write((char*)all.data(),sizeof(Hour)*all.size());
  if(minute==1440){
   dailyDrift=worst;dailyRms=sqrt(drift2/picks.size());double d2=0;
   for(unsigned i=0;i<picks.size();i++){
    // Check sensible heat stored across both faces of the eight cells.
    double delta=abs((energy[i].y-energy[i].x)/3.6e6-(totals[i].z-totals[i].y));
    maxBalance=max(maxBalance,delta);d2+=delta*delta;
   }
   rmsBalance=sqrt(d2/picks.size());
  }
 }
 void exportDay(){
  ofstream raw(dir/"series.bin",ios::binary);
  ofstream sky(dir/"sky.csv");
  sky<<"minutes_UTC,altitude_deg,bearing_deg,grid_x,grid_y,grid_z,DNI_W_m2,DHI_W_m2\n";
  for(int m=0;m<=1440;m+=stepMins){
   if(m)doTime(m,true);
   snapshot(m,raw);
   Sun sun=solar(e.inputs);
   sky<<m<<","<<sun.elev<<","<<sun.bearing<<","<<sun.beam.x<<","<<sun.beam.y<<","<<sun.beam.z<<","<<sun.DNI<<","<<sun.DHI<<"\n";
   if(!(m%180))cout<<"UTC "<<m/60<<"   "<<totalGpu<<" GPU s "<<e.alarms()<<" alarms"<<endl;
  }
  require(e.alarms()==0&&raw.good()&&sky.good(),"Incomplete day export");
  fileout(dir/"dose.bin",totals);
  // Time-integrated incident SW, net flux at rear surface and at outer surface, kWh/m².
  ofstream file(dir/"run.json");
  file<<setprecision(10)<<"{\n";
  auto print=[&](const char* key,double v){file<<" \""<<key<<"\": "<<v<<",\n";};
  print("year",e.inputs.year);print("doy",e.inputs.day);print("wind_10m",e.inputs.wind);print("wind_from",e.inputs.from);
  print("cloud",e.inputs.cloud);print("air",e.inputs.ext);print("room",e.inputs.room);print("ground",e.inputs.ground);
  print("cover",e.inputs.canopy);print("latitude",latitude);print("longitude",longitude);
  print("samples",picks.size());print("facets",e.wallCount);print("width",nx);print("height",ny);
  print("snap_min",snapMinutes);print("solar_block_min",stepMins);print("thermal_dt_s",60.*stepMins/substeps);
  print("thermal_spin_days",days);print("rms_midnight_K",dailyRms);print("max_midnight_K",dailyDrift);
  print("range_min_C",minimumT);print("range_max_C",maximumT);print("peak_sw",maxSun);print("max_abs_rear",peakFlux);
  print("rms_energy_balance_kWh_m2",rmsBalance);print("max_energy_balance_kWh_m2",maxBalance);
  print("wind_samples",nAverage);print("wind_steps",e.ticks);print("wind_s",e.fluidTime);
  print("flow_peak",peak);print("max_density_departure",drift);print("rms_velocity_change",velocityChange);
  print("peak_mean_speed",maxMean);print("spatial_mean_speed",finalMean);
  print("temperature_steps",absoluteStep);print("heat_s",e.thermalTime);print("alarms",e.alarms());
  file<<" \"gpu_s\": "<<totalGpu<<"\n}\n";
  cout<<"Domain "<<minimumT<<" to "<<maximumT<<" °C   "<<maxSun<<" W/m²   "<<peakFlux<<" W/m² max rear flux"<<endl;
  require(file.good(),"Missing report");
 }
};
}
int main(int argc,char** argv){
 @autoreleasepool{
  try{
   if(argc<3)throw runtime_error("solar_day climate output_folder [windTicks maxSpinDays solarMinutes substeps]");
   fs base=argv[1],target=argv[2];
   int ticks=argc>3?stoi(argv[3]):11264;
   int days=argc>4?stoi(argv[4]):7;
   int block=argc>5?stoi(argv[5]):10;
   int sub=argc>6?stoi(argv[6]):5;
   Engine e(base);
   Inputs a;a.wind=3.7f;a.from=230.f;a.day=173;a.utc=0;
   e.load("quad",a);e.walls();
   YearDay job(e,target,ticks,block,sub);
   job.flow();job.sites();job.prime(days);job.exportDay();
  }catch(const exception& x){cerr<<"Solar study: "<<x.what()<<endl;return 2;}
 }
}

