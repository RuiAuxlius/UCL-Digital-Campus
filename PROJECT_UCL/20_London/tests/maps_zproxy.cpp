// Diagnostic triangle rasteriser for framing when Blender is offline.
// Unit length directions, sensor fit AUTO, no lighting, curves or modifiers.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cmath>
#include <vector>
#include <cstdlib>
#include <cassert>
using std::vector;
using std::min;
using std::max;
template<class T> T readitem(){T x;auto count=fread(&x,sizeof(T),1,stdin);assert(count==1);return x;}
template<class T> vector<T> list(int n){vector<T> x(n);auto count=fread(x.data(),sizeof(T),n,stdin);assert(count==n);return x;}
struct P{
    float x,y,z;
    P operator+(P b)const{return {x+b.x,y+b.y,z+b.z};}
    P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
    P operator*(float c)const{return {x*c,y*c,z*c};}
    float dot(P b)const{return x*b.x+y*b.y+z*b.z;}
    P cross(P b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    P unit()const{return (*this)*(1.f/sqrtf(max(1.e-18f,dot(*this))));}
};
struct Cam{
    int id,w,h;
    P pos,target;
    float focal,offset;
};
struct Piece{
    P col;
    vector<P> v;
    vector<int> f,s;
    vector<float> normal;
    P lo,hi;
    void read(int n){
        int I=readitem<int>();
        int N=readitem<int>();
        col=readitem<P>();
        v=list<P>(n);f=list<int>(I);s=list<int>(N);s.push_back(I);
        for(int j=0;j<N;j++){
            int k=s[j];P a=v[f[k]],b=v[f[k+1]],c=v[f[k+2]];
            P q=(b-a).cross(c-a).unit();
            float t=col.x+col.y+col.z>713?1.0f:.907f;
            normal.push_back(t+.149f*q.z-.089f*q.y+.089f*q.x);
        }
        lo=hi=v[0];
        for(P p:v){
            lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};
            hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};
        }
    }
};
struct Screen{
    Cam c;
    P fwd,x,y;
    int w,h;
    float ox,oy,f;
    vector<float> depth;vector<int> owner;int piece=-1;
    vector<P> rgb;
    static constexpr float near=.032f;
    void init(Cam cam){
        c=cam;w=c.w;h=c.h;fwd=(c.target-c.pos).unit();
        x=fwd.cross({0.f,0.f,1.f}).unit();y=fwd.cross(x).unit();
        f=max(w,h)*c.focal/36.f;ox=w*.5f;oy=h*.5f+max(w,h)*c.offset;
        owner.assign(w*h,-1);piece=-1;depth.assign(w*h,0);rgb.assign(w*h,P{191,213,222});
    }
    P project(P p){
        p=p-c.pos;
        return {x.dot(p),y.dot(p),fwd.dot(p)};
    }
    unsigned clip(P p){
        return ((p.z<near)?1u:0u)|((p.x*f<-ox*p.z)?2u:0u)|((p.x*f>(w-ox)*p.z)?4u:0u)|
              ((p.y*f<-oy*p.z)?8u:0u)|((p.y*f>(h-oy)*p.z)?16u:0u);
    }
    P ndc(P p){float t=1.f/p.z;return {p.x*t*f+ox,p.y*t*f+oy,t};}
    void tri(P a,P b,P c,P color){
        int x0=max(0,int(min({a.x,b.x,c.x}))),x1=min(w-1,int(max({a.x,b.x,c.x})));
        int y0=max(0,int(min({a.y,b.y,c.y}))),y1=min(h-1,int(max({a.y,b.y,c.y})));
        if(x1<x0||y1<y0)return;
        P u=b-a,v=c-a;float d=u.x*v.y-u.y*v.x;if(fabs(d)<1.e-7f)return;
        float q=1.f/d;
        for(int j=y0;j<=y1;j++){
            float J=j+.5f-a.y;
            for(int i=x0;i<=x1;i++){
                float I=i+.5f-a.x;
                float rx=(v.y*I-v.x*J)*q,ry=(u.x*J-u.y*I)*q;
                if(rx<0||ry<0||rx+ry>1.f)continue;
                float p=a.z+rx*u.z+ry*v.z;
                auto k=j*w+i;
                if(p>depth[k]){depth[k]=p;rgb[k]=color;owner[k]=piece;}
            }
        }
    }
    void run(const Piece &p){
        piece++;unsigned flags=31;
        for(int i=0;i<8;i++) flags &= clip(project({i&1?p.lo.x:p.hi.x,i&2?p.lo.y:p.hi.y,i&4?p.lo.z:p.hi.z}));
        if(flags)return;
        vector<P> local(p.v.size());vector<unsigned> flag(local.size());
        for(size_t i=0;i<local.size();i++){local[i]=project(p.v[i]);flag[i]=clip(local[i]);}
        for(size_t j=0;j+1<p.s.size();j++){
            int a=p.s[j],b=p.s[j+1];
            unsigned f=31;for(int i=a;i<b;i++)f&=flag[p.f[i]];
            if(f)continue;
            P color=p.col*p.normal[j];
            for(int k=a+1;k+1<b;k++){
                int A=p.f[a],B=p.f[k],C=p.f[k+1];
                if(flag[A]&flag[B]&flag[C])continue;
                P poly[3]={local[A],local[B],local[C]};
                if((flag[A]|flag[B]|flag[C])&1){
                    P o[6];int n=0;
                    for(int r=0;r<3;r++){
                        P u=poly[r],v=poly[(r+1)%3];
                        if(u.z>=near)o[n++]=ndc(u);
                        if((u.z>=near)!=(v.z>=near))o[n++]=ndc(u+(v-u)*((near-u.z)/(v.z-u.z)));
                    }
                    for(int j=1;j+1<n;j++)tri(o[0],o[j],o[j+1],color);
                }else tri(ndc(poly[0]),ndc(poly[1]),ndc(poly[2]),color);
            }
        }
    }
    void save(){
        vector<uint8_t> raw(3*w*h);
        for(int j=0;j<h;j++)for(int i=0;i<w;i++){
            int k=j*w+i; P p=rgb[k];
            if(depth[k]>0&&i>2&&j>2&&i<w-3&&j<h-3){
                int n=0;for(int a:{-1,1,-2,2,-w,w,-w*2,w*2})if(depth[k+a]>1.019f*depth[k])n++;
                p=p*(1.f-.077f*n);
            }
            raw[3*k]=std::clamp(int(p.x),0,255);
            raw[3*k+1]=std::clamp(int(p.y),0,255);
            raw[3*k+2]=std::clamp(int(p.z),0,255);
        }
        fwrite(raw.data(),1,raw.size(),stdout);fflush(stdout);
    }
};
int main(int argc,char**argv){
    static_assert(sizeof(P)==12 && sizeof(Cam)==44);
    int n=readitem<int>();vector<Cam> cameras=list<Cam>(n);
    vector<Piece> parts;
    while((n=readitem<int>())){
        parts.emplace_back();parts.back().read(n);
    }
    for(Cam c:cameras){
        Screen s;s.init(c);
        for(const auto &p:parts)s.run(p);
        if(argc>1)for(int j=1;j+1<argc;j+=2){
            int x=std::clamp((int)(std::atof(argv[j])*s.w),0,s.w-1),y=std::clamp((int)(std::atof(argv[j+1])*s.h),0,s.h-1),k=x+y*s.w;
            fprintf(stderr,"%d %d %d %d %.5f\n",c.id,x,y,s.owner[k],1./s.depth[k]);
        }
        s.save();
    }
}
