// Field recording of a virtual walk. 24 fps, ten acoustic keyframes per frame.
// No audio device is opened. The only output is tightly packed stereo float32.
#include "../viewer/walk3.hpp"
#include "../viewer/sound3.hpp"
#include <cstdlib>
#include <vector>
#include <fstream>
#include <iostream>
using namespace std;
using namespace ucl_sound3;
struct Frame {
 float data[36];
 Vec eye()const{return {data[32],data[33],data[34]};}
 Vec look()const{
  Vec f={data[3],data[7],data[11]};
  if(simd_length(f)<.00001f)f={data[2],data[6],data[10]};
  return simd_normalize(f);
 }
};
static_assert(sizeof(Frame)==144);
static_assert(int(rate)==48000);
int main(int argc,char** argv){
 if(argc!=9&&argc!=11&&argc!=12&&argc!=13){cerr<<"stroll MAP TRACK FIRST LAST WEATHER EAST WALK OUT.f32\n";return 2;}
 ucl_walk3::Map map;
 if(!map.load(argv[1]))return 3;
 int first=atoi(argv[3]),last=atoi(argv[4]),sky=atoi(argv[5]);
 if(first<1||last<first||last>=200000||sky<0||sky>9)return 4;
 bool east=atoi(argv[6]),walk=atoi(argv[7]);
 ifstream in(argv[2],ios::binary);in.seekg(144ull*(first-1));
 vector<Frame> data(last-first+1);
 if(!in.read(reinterpret_cast<char*>(data.data()),144ull*data.size()))return 5;
 ofstream out(argv[8],ios::binary|ios::trunc);
 auto dsp=std::make_unique<Engine>();
 if(argc>=11){
   if(!dsp->loadSoundwalk(argv[9],atoi(argv[10]))){cerr<<"Invalid foley bank";return 9;}
   cerr<<"Acoustic bank • location "<<argv[10]<<". ";
 }
 const int iPad=argc==13?atoi(argv[12]):0;
 if(iPad<0||iPad>=24)return 11;
 dsp->featureMix=iPad>0;
 Location location;
 float pair[400],peak=0;
 dsp->box.audible.store(true);
 double distance=0,rms=0;
 unsigned long long n=0;int closed=0;
 for(int i=-48;i<int(data.size())+iPad;i++){
  const Frame &a=data[max(0,min(i,int(data.size())-1))],&b=data[max(0,min(i+1,int(data.size())-1))];
  bool cover=map.covered(a.eye());
  if(i>=0&&i<int(data.size()))closed+=int(cover);
  auto delta=b.eye()-a.eye();
  if(simd_length(delta)>.35f)delta={0,0,0};
  float d=walk?hypotf(delta.x,delta.y)*.1f:0;
  distance+=d*10;
  for(int j=0;j<10;j++){
   float t=.1f*j;
   auto p=a.eye()+t*delta;
   auto f=a.look()+(b.look()-a.look())*t;
   if(argc>=12&&atof(argv[11])>=0.){
    double seconds=atof(argv[11])+(double(i)+t)/24.;
    if(atof(argv[11])>60.)dsp->bars.locate(sat(float(1.-(seconds-92.32)/2.16)),p,f);
    else dsp->gate.locate(sat(float((seconds-6.014)*.56818)),p,f);
   }
   dsp->box.post(location.at(east,p,f,d,sky,cover,!walk));
   dsp->render(pair,pair+1,200,2);
   if(i< -iPad)continue;
   for(auto sample:pair){
    if(!std::isfinite(sample))return 6;
    peak=max(peak,fabsf(sample));rms+=sample*sample;n++;
   }
   if(!out.write(reinterpret_cast<char*>(pair),sizeof(pair)))return 7;
  }
 }
 cerr<<"Endpoint distance "<<distance<<"m. Covered "<<closed<<"/"<<data.size()
     <<". "<<n/2<<" stereo samples. Peak "<<20.*log10(peak)<<", RMS "<<10.*log10(rms/n)<<" dBFS\n";
 if(n!=4000ull*(data.size()+iPad*2)||peak>.999f||peak<.00001f)return 8;
 return 0;
}

