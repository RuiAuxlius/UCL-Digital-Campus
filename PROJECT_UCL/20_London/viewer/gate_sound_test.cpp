// Standalone DSP acceptance. No AVAudioEngine or hardware output.
#include "sound3.hpp"
#include <iostream>
#include <cassert>
using namespace ucl_sound3;
int main(int argc,char**argv){
    bool iron=argc==3;GateTone h(iron);
    std::ofstream file;if(argc>=2)file.open(argv[1],std::ios::binary);
    // Three held poses, a slow open and a faster close. Vary device block size.
    float peak=0,edge=0,prev=0;
    uint32_t record=0;double open=0,close=0,idle=0;
    for(int i=0;i<6*48000;){
        int n=std::min((i/128)%3==0?128:384,6*48000-i);
        float t=float(i)/48000.f,q=t<3?sat((t-.36f)/1.76f):1.f-sat((t-3.f)/.974f);
        h.locate(q,iron?Vec{239.f,-7.f,1.58f}:Vec{75.f,-67.f,1.58f},iron?Vec{-1.f,0.f,0.f}:Vec{0.f,1.f,0.f});
        bool active=h.receive();
        for(int k=0;k<n;k++){
            float s=float(i+k)/48000.f;
            Stereo y=active?h.next():Stereo{};
            if(file.is_open())file.write(reinterpret_cast<char*>(&y),sizeof(y));
            float a=std::max(std::abs(y.l),std::abs(y.r));assert(std::isfinite(a));
            if(s<.36||s>5.1)idle+=a;
            else if(s<3)open+=a*a;
            else close+=a*a;
            edge=std::max(edge,std::abs(y.l-prev));prev=y.l;
            if(a>peak){peak=a;record=i+k;}
        }
        i+=n;
    }
    assert(peak>.004f&&peak<.039f&&idle==0&&open>.0001&&close>.0001&&edge<.026f);
    h.locate(0,Vec{35,81,1},Vec{0,1,0});assert(!h.receive());
    std::cout<<"{\"samples\":288000,\"peak\":"<<peak<<",\"edge\":"<<edge
             <<",\"frame\":"<<record<<",\"idle\":"<<idle
             <<",\"energy\":["<<open<<","<<close<<"]}\n";
}
