// CPU-only inspection of the original walk collision tests.
// c++ -std=c++17 -O2 viewer/walk_diag.cpp -o /tmp/walk_diag
// /tmp/walk_diag DATA_DIR DATA_DIR/route_*.ucl
// Optional SAMPLES=180:240 shows every nearby support. Set SECTION=1
// as well to inspect a small 5 cm transverse grid at the first sample.
// Raw point test only. Use walk3.py for the complete controller replay.
#include "walk3.hpp"
#include <fstream>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <set>
using namespace ucl_walk3;
struct Shot {float matrix[32];V eye;float w;};
static_assert(sizeof(Shot)==144);
static void print(V a){printf(" %.6f %.6f %.6f",a.x,a.y,a.z);}
static void detail(const Map &m,V eye,float last,float h) {
    V p={eye.x,eye.y,eye.z-1.63f};
    float best=m.level(p.x,p.y,p.z,.55f,.39f);
    printf("  foot");print(p);printf(" last %.6f level %.6f recover %.6f",last,h,best);
    if(h>=-500){
        float lo=0,hi=.142f;
        for(int j=0;j<20;++j){
            float r=.5f*(lo+hi);
            if(m.clear(p.x,p.y,h,r))lo=r;else hi=r;
        }
        printf(" margin %.6f",lo);
    }
    printf("\n");
    Box region{p-V{.26f,.26f,.9f},p+V{.26f,.26f,1.99f}};
    auto draw=[&](const Triangle& t,const char* name){
        printf("   %s",name);print(t.a);print(t.b);print(t.c);printf("\n");
    };
    m.query(Support,region,[&](const Triangle&t){
        float z;
        if(under(t,p.x,p.y,z)&&z>=region.lo.z&&z<region.hi.z)draw(t,"top");
        return false;
    });
    m.query(Solid,region,[&](const Triangle&t){
        if(h>-500&&touches(t,{p.x,p.y,h},.142f))draw(t,"hit");
        return false;
    });
}
int main(int argc,char**argv){
    if(argc<3)return 2;
    Map map;if(!map.load(argv[1]))return 3;
    const char* focus=std::getenv("SAMPLES");
    for(int i=2;i<argc;++i){
        std::ifstream file(argv[i],std::ios::binary);Shot s;std::vector<V> pts;
        while(file.read((char*)&s,sizeof(s)))pts.push_back(s.eye);
        if(pts.empty())return 4;
        for(int d:{1,-1}){
            float last=-999;
            for(unsigned j=0;j<pts.size();++j){
                unsigned k=d>0?j:unsigned(pts.size())-j-1;
                auto p=pts[k];
                if(!j)last=map.level(p.x,p.y,p.z-1.63f,.55f,.39f);
                float h=map.level(p.x,p.y,last);
                unsigned lo,hi;
                if(focus&&d==1&&sscanf(focus,"%u:%u",&lo,&hi)==2&&k>=lo&&k<=hi){
                    V base={p.x,p.y,p.z-1.63f};
                    printf("span %u",k);print(base);printf(" actual %.4f",h);
                    if(std::getenv("SECTION")){
                        if(k==lo&&k+1<pts.size()){
                            V f=pts[k+1]-p;
                            float span=std::hypot(f.x,f.y);
                            f=span>1.e-6f?f*(1.f/span):V{1,0,0};
                            V side={-f.y,f.x,0};
                            for(int j=-6;j<4;++j){
                                printf("\n%+.2f",.05*j);
                                for(int i=-10;i<=10;++i){
                                    V q=p+side*(.05f*i)+f*(.05f*j);
                                    printf(" %.3f",map.level(q.x,q.y,last,1,.55f));
                                }
                            }
                            printf("\n");
                        }
                    }
                    std::set<float> heights;
                    map.query(Support,Box{base-V{.01f,.01f,.6f},base+V{.01f,.01f,.6f}},[&](const Triangle& t){
                        float z;if(under(t,p.x,p.y,z)&&std::abs(z-base.z)<.6f)heights.insert(roundf(z*1000.f)/1000.f);
                        return false;
                    });
                    for(float z:heights)printf(" %.3f",z);
                    printf("\n");
                }
                bool blocked=h>=-500&&!map.clear(p.x,p.y,h);
                if(blocked||h< -500||std::abs(h+1.63f-p.z)>.52f){
                    printf("%s %d %u %s\n",argv[i],d,k,blocked?"block":h< -500?"gap":"drift");
                    detail(map,p,last,h);
                    if(!blocked)h=map.level(p.x,p.y,p.z-1.63f,.55f,.39f);
                }
                last=h;
            }
        }
    }
}
