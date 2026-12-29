// CPU projection of the actual control meshes. No Blender dependency.
// A single parallel shadow map helps diagnose profile offsets. The colours
// here are the stored swatches. This does not run a production shader.
#include <algorithm>
#include <cassert>
#include <vector>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <utility>
using namespace std;
template<class T> T scalar(){T q;auto n=fread(&q,sizeof(T),1,stdin);assert(n==1);return q;}
template<class T> vector<T> array_of(int n){vector<T> q(n);auto a=fread(q.data(),sizeof(T),n,stdin);assert(a==n);return q;}
struct Pt{
    float x,y,z;
    Pt operator+(Pt b) const{return{x+b.x,y+b.y,z+b.z};}
    Pt operator-(Pt b) const{return{x-b.x,y-b.y,z-b.z};}
    Pt operator*(float b) const{return{x*b,y*b,z*b};}
    float dot(Pt b) const{return x*b.x+y*b.y+z*b.z;}
    Pt cross(Pt b) const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    Pt unit()const{return(*this)*(1.f/sqrtf(max(1.e-23f,dot(*this))));}
};
struct View{
    int id,w,h;
    Pt eye,U,V,W;
    float u0,v0,F;
    Pt focus;
    float extent,solar;
};
struct Surface{Pt col,normal;int part;};
struct Group{
    int first,glass;
    vector<Pt> pts;
    vector<int> indices,offset;
    Pt lo,hi;
    void read(int n,vector<Surface>& surfaces,int part){
        int m=scalar<int>(),q=scalar<int>();glass=scalar<int>();
        Pt rgb=scalar<Pt>();
        pts=array_of<Pt>(n);indices=array_of<int>(m);offset=array_of<int>(q);offset.push_back(m);
        first=surfaces.size();
        for(int i=0;i<q;i++){
            Pt nrm={0,0,0};Pt v=pts[indices[offset[i]]];
            for(int j=offset[i]+1;j+1<offset[i+1];j++){
                Pt a=pts[indices[j]]-v,b=pts[indices[j+1]]-v;
                nrm=nrm+a.cross(b);
            }
            surfaces.push_back(Surface{rgb,nrm.unit(),part});
        }
        lo=hi=pts.front();
        for(Pt p:pts){
            lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};
            hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};
        }
    }
};
constexpr float NEAR=.031f;
struct Buffer{
    bool light=false;
    View c;
    vector<float> z,glass_depth;
    vector<int> id;
    vector<uint8_t> glass_type;
    explicit Buffer(View v,bool shadow):light(shadow),c(v){
        int n=c.w*c.h;
        z.assign(n,0.f);
        if(!light){id.assign(n,-1);glass_type.assign(n,0);glass_depth.assign(n,0);}
    }
    Pt project(Pt x) const{
        Pt p=x-c.eye;
        return {c.U.dot(p),c.V.dot(p),c.W.dot(p)};
    }
    unsigned flag(Pt p)const{
        float d=light?1.f:p.z;
        return (d<NEAR?1U:0U)|(p.x*c.F < -c.u0*d?2U:0U)|(p.x*c.F > (c.w-c.u0)*d?4U:0U)|
            (p.y*c.F > c.v0*d?8U:0U)|(p.y*c.F < (c.v0-c.h)*d?16U:0U);
    }
    Pt window(Pt p)const{
        float k=light?c.F:c.F/p.z;
        return {c.u0+p.x*k,c.v0-p.y*k,light?p.z:1.f/p.z};
    }
    Pt world(int i,int j,float d)const{
        return c.eye+(c.W+c.U*((i+.5f-c.u0)/c.F)+c.V*((c.v0-j-.5f)/c.F))*(1.f/d);
    }
    void draw(const Group& b){
        if(light&&b.glass)return;
        unsigned box=31;
        for(int i=0;i<8;i++)box&=flag(project({i&1?b.lo.x:b.hi.x,i&2?b.lo.y:b.hi.y,i&4?b.lo.z:b.hi.z}));
        if(box)return;
        vector<Pt> local;vector<unsigned> flags;
        local.reserve(b.pts.size());flags.reserve(b.pts.size());
        for(auto p:b.pts){Pt a=project(p);local.push_back(a);flags.push_back(flag(a));}
        vector<Pt> poly;vector<pair<float,float>> cuts;
        for(size_t i=0;i+1<b.offset.size();i++){
            int begin=b.offset[i],end=b.offset[i+1];
            unsigned f=31;
            for(int j=begin;j<end;j++)f&=flags[b.indices[j]];
            if(f)continue;
            poly.clear();float lo=float(c.h);float hi=0;
            auto emit=[&](Pt a){
                auto r=window(a);poly.push_back(r);lo=min(lo,r.y);hi=max(hi,r.y);
            };
            for(int j=begin;j<end;j++){
                Pt a=local[b.indices[j]],q=local[b.indices[j==end-1?begin:j+1]];
                if(light||a.z>=NEAR)emit(a);
                if(!light&&(a.z<NEAR)!=(q.z<NEAR))emit(a+(q-a)*((NEAR-a.z)/(q.z-a.z)));
            }
            if(poly.size()<3)continue;
            for(int row=max(0,int(ceilf(lo-.5f)));row<min(c.h,int(ceilf(hi-.5f)));row++){
                float scan=row+.5f;cuts.clear();Pt a=poly.back();
                for(Pt q:poly){
                    if((scan>=a.y)!=(scan>=q.y)){
                        auto r=a+(q-a)*((scan-a.y)/(q.y-a.y));
                        cuts.push_back({r.x,r.z});
                    }
                    a=q;
                }
                if(cuts.size()<2)continue;
                sort(cuts.begin(),cuts.end());
                for(size_t l=0;l+1<cuts.size();l+=2){
                    float x0=cuts[l].first,x1=cuts[l+1].first;
                    if(x1-x0<1.e-6)continue;
                    float rate=(cuts[l+1].second-cuts[l].second)/(x1-x0);
                    int a=max(0,int(ceilf(x0-.5f))),u=min(c.w,int(ceilf(x1-.5f)));
                    for(int j=a;j<u;j++){
                        auto k=j+row*c.w;
                        float d=cuts[l].second+(j+.5f-x0)*rate;
                        if(!light&&b.glass){
                            if(d>glass_depth[k]){glass_depth[k]=d;glass_type[k]=b.glass;}
                        }else if(d>z[k]){
                            z[k]=d;
                            if(!light)id[k]=b.first+i;
                        }
                    }
                }
            }
        }
    }
    float sample(Pt world,Pt normal)const{
        Pt u=window(project(world+normal*(.79f/c.F)));
        float bias=1.05f/c.F;
        int a=int(u.x),b=int(u.y);
        if(a<1||b<1||a>=c.w-1||b>=c.h-1)return 1.f;
        return z[b*c.w+a]<=u.z+bias?1.f:0.f;
    }
    void save(const vector<Surface>& faces,const Buffer& shadow)const{
        vector<uint8_t> line(c.w*3);
        int center=(c.h/2)*c.w+c.w/2;
        fprintf(stderr,"%d %d %.4f\n",c.id,id[center]<0?-1:faces[id[center]].part,1.f/z[center]);
        for(int j=0;j<c.h;j++){
            for(int i=0;i<c.w;i++){
                auto k=j*c.w+i;
                Pt colour={172.f,191.f,210.f};
                if(id[k]>=0){
                    const auto& f=faces[id[k]];
                    Pt n=f.normal,p=world(i,j,z[k]);
                    if(n.dot(c.eye-p)<0)n=n*(-1);
                    Pt L=shadow.c.W;
                    float a=max(0.f,n.dot(L));
                    float shadowing=a<.0001f?0.f:shadow.sample(p,n);
                    float sky=max(0.f,n.z);
                    float sun=c.solar;
                    float direct=sun*a*shadowing*2.12f;
                    float occlusion=0,tot=0;
                    for(int r:{1,3,7,15}){
                        for(int o:{-1,1,-c.w,c.w}){
                            if(i<r||i>=c.w-r||j<r||j>=c.h-r)continue;
                            int v=k+r*o;if(!z[v])continue;
                            float delta=(z[v]-z[k])/z[v];
                            if(delta>1.e-4f){
                                float h=delta*c.F/r;
                                occlusion+=clamp((h-.42f)*.83f,0.f,1.f);
                            }
                            tot++;
                        }
                    }
                    float ao=1.f-.81f*occlusion/max(tot,1.f);
                    float ambient=(.079f+.34f*(1.f-sun)+.166f*sky+.034f*abs(n.y)+.036f*max(0.f,n.x))*ao;
                    Pt raw=f.col;
                    auto output=[&](float col,float v){
                        float t=col*sqrtf(max(v,.0f));
                        return t<238.f?t:238.f+16.f*(1.f-expf(-(t-238.f)/19.f));
                    };
                    colour={output(raw.x,ambient*.944f+direct),
                        output(raw.y,ambient+direct*.993f),output(raw.z,ambient*1.085f+direct*.997f)};
                }
                if(glass_type[k]&&glass_depth[k]>=z[k]){
                    int kind=glass_type[k];
                    Pt ray=world(i,j,glass_depth[k])-c.eye;
                    float sky=clamp(.33f+ray.unit().z*1.486f,0.f,1.3f);
                    colour=colour*.763f+Pt{10.f,15.f,19.f}*((kind==3?1.793f:kind==2?1.018f:.933f)*sky);
                }
                line[3*i]=clamp(int(colour.x),0,255);
                line[3*i+1]=clamp(int(colour.y),0,255);
                line[3*i+2]=clamp(int(colour.z),0,255);
            }
            fwrite(line.data(),1,line.size(),stdout);
        }
        fflush(stdout);
    }
};
int main(){
    static_assert(sizeof(View)==92);
    int n=scalar<int>();vector<View> views=array_of<View>(n);
    vector<Surface> faces;
    vector<Group> geo;
    while((n=scalar<int>())){
        geo.emplace_back();
        geo.back().read(n,faces,int(geo.size()-1));
    }
    Pt L={.4599015f,-.4122612f,.7864676f};
    Pt s=Pt{0,0,1}.cross(L).unit(),t=L.cross(s);
    for(auto& v:views){
        int d=2304;
        View a={0,d,d,v.focus-L*100.f,s,t,L,d*.5f,d*.5f,d/v.extent,v.focus,v.extent,v.solar};
        Buffer shadow(a,true);
        for(const auto& p:geo)shadow.draw(p);
        Buffer view(v,false);
        for(const auto& p:geo)view.draw(p);
        view.save(faces,shadow);
    }
}
