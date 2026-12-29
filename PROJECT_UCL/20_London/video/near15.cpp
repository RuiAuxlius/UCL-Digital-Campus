// Query the actual walk collision archive, independent of the camera matrix.
// Stream positions only. Every returned metric is in campus metres.
#include "../viewer/walk3.hpp"
#include <iostream>
#include <iomanip>
using namespace ucl_walk3;
static float edge(V a,V b){
    V d=b-a;
    float u=std::clamp(-dot(a,d)/std::max(1e-28f,dot(d,d)),0.f,1.f);
    V p=a+d*u;return dot(p,p);
}
static float near2(V eye,Triangle v){
    V a=v.a-eye,b=v.b-eye,c=v.c-eye;
    V n=cross(b-a,c-a);
    float k=dot(n,n);
    if(k>1e-21f&&dot(cross(a,b),n)>=0&&dot(cross(b,c),n)>=0&&dot(cross(c,a),n)>=0){
        float d=dot(a,n);return d*d/k;
    }
    return std::min({edge(a,b),edge(b,c),edge(c,a)});
}
int main(int argc,char**argv){
    Map data;if(argc!=2||!data.load(argv[1]))return 2;
    float x,y,z;
    std::cout<<std::setprecision(8);
    while(std::cin>>x>>y>>z){
        V eye{x,y,z};float r=.52f,d2=r*r;
        Box box{{x-r,y-r,z-r},{x+r,y+r,z+r}};
        data.query(Solid|Support,box,[&](Triangle t){
            d2=std::min(d2,near2(eye,t));
            return false;
        });
        float ground=data.level(x,y,z-1.59f,.72f,.72f);
        std::cout<<std::sqrt(d2)<<' '<<ground<<' '<<int(data.clear(x,y,ground,.323f))<<'\n';
    }
    return std::cin.eof()?0:3;
}
