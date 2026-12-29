#pragma once
// A compact CPU-only collision mesh. Geometry is evaluated once at export.
// The application memory-maps its read-only tree and allocates no query buffers.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <fcntl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#ifdef __APPLE__
#include <simd/simd.h>
#endif

namespace ucl_walk3 {
struct V {
    float x,y,z;
    float operator[](int i)const {return i==0?x:(i==1?y:z);}
};
#ifdef __APPLE__
using World=simd_float3;
#else
using World=V;
#endif
inline V cv(World p){return {p.x,p.y,p.z};}
inline V operator-(V a,V b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
inline V operator+(V a,V b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
inline V operator*(V a,float s){return {a.x*s,a.y*s,a.z*s};}
inline V operator*(V a,V s){return {a.x*s.x,a.y*s.y,a.z*s.z};}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V low(V a,V b){return {std::min(a.x,b.x),std::min(a.y,b.y),std::min(a.z,b.z)};}
inline V high(V a,V b){return {std::max(a.x,b.x),std::max(a.y,b.y),std::max(a.z,b.z)};}
enum Flag:uint8_t { Support=1, Solid=2, Cover=4, Opaque=8 };
struct Box {
    V lo={1e8f,1e8f,1e8f},hi={-1e8f,-1e8f,-1e8f};
    void extend(V v){lo=low(lo,v);hi=high(hi,v);}
    bool intersects(const Box& t)const{
        return !(lo.x>t.hi.x||lo.y>t.hi.y||lo.z>t.hi.z||hi.x<t.lo.x||hi.y<t.lo.y||hi.z<t.lo.z);
    }
};
struct Header {
    char magic[8];
    uint32_t nodes,faces,blob,revision;
    uint64_t archiveBytes;
    float extent,detail;
    uint32_t reserved[6];
};
// Preorder traversal. Branch.next skips an entire subtree; at leaves it is
// a byte offset. Each leaf has one local quantization frame and one vertex
// table. This preserves tiny height changes even kilometres from the origin.
struct Node {
    Box box;
    uint32_t next;
    uint8_t count,vertices,mask,pad;
};
inline constexpr uint8_t side[][4]={{0,3,2,1},{4,5,6,7},{0,1,5,4},{1,2,6,5},{2,3,7,6},{3,0,4,7}};
struct Vertex {uint16_t x,y,z;};
struct Index {uint8_t a,b,c,flags;};
struct Triangle {V a,b,c;};
struct Wide { V p[4]; uint8_t masks[6],type,pad; };
static_assert(sizeof(Header)==64&&sizeof(Node)==32&&sizeof(Vertex)==6&&sizeof(Index)==4);
struct Segment {
    V a,d,inv;
    float begin,end;
    Segment(V p,V q):a(p),d(q-p){
        float len=std::sqrt(std::max(1.e-10f,dot(d,d)));
        begin=std::min(.4f,.036f/len);end=1.f-begin;
        auto r=[](float t){return std::abs(t)<1.e-10f?1.e10f:1.f/t;};
        inv={r(d.x),r(d.y),r(d.z)};
    }
    bool intersects(const Box& b) const {
        V p=(b.lo-a)*inv,q=(b.hi-a)*inv;
        V near=low(p,q),far=high(p,q);
        return std::max(std::max(begin,near.x),std::max(near.y,near.z))
            <= std::min(std::min(end,far.x),std::min(far.y,far.z));
    }
    bool hits(const Triangle& tri)const{
        V u=tri.b-tri.a,v=tri.c-tri.a,s=a-tri.a,h=cross(d,v);
        float det=dot(u,h);
        if(std::abs(det)<1.e-9f)return false;
        float x=dot(s,h)/det;
        if(x<-.00002f||x>1.00002f)return false;
        V q=cross(s,u);
        float y=dot(d,q)/det;
        if(y<-.00002f||x+y>1.00002f)return false;
        float t=dot(v,q)/det;
        return t>=begin&&t<=end;
    }
};
inline bool under(const Triangle&t,float x,float y,float& z){
    V u=t.b-t.a,v=t.c-t.a;
    float area=u.x*v.y-u.y*v.x;
    if(std::abs(area)<1.e-9f)return false;
    float px=x-t.a.x,py=y-t.a.y;
    float a=(px*v.y-py*v.x)/area,b=(py*u.x-px*u.y)/area;
    if(a<-.000055f||b<-.000055f||a+b>1.000055f)return false;
    z=t.a.z+a*u.z+b*v.z;
    return true;
}
inline bool edgeTouches(V a,V b,float r2,V* nearest=nullptr){
    float x=b.x-a.x,y=b.y-a.y;
    float u=std::clamp((-a.x*x-a.y*y)/(x*x+y*y+1.e-14f),0.f,1.f);
    float dx=a.x+u*x,dy=a.y+u*y;
    float d2=dx*dx+dy*dy;
    if(nearest&&d2<dot(*nearest,*nearest))*nearest={dx,dy,0};
    return d2<r2;
}
// Intersect the torso cylinder with the triangle clipped to its vertical
// interval. The continuous clipping catches railings between sampled heights.
inline bool touches(const Triangle& t,V foot,float r,V* nearest=nullptr){
    const float z0=foot.z+.308f,z1=foot.z+1.772f;
    V a=t.a-foot,b=t.b-foot,c=t.c-foot;
    if(std::max({a.z,b.z,c.z})<=.308f||std::min({a.z,b.z,c.z})>=1.772f||
       std::min({a.x,b.x,c.x})>r||std::max({a.x,b.x,c.x})< -r||
       std::min({a.y,b.y,c.y})>r||std::max({a.y,b.y,c.y})< -r)return false;
    float z;
    if(under(t,foot.x,foot.y,z)&&z>z0&&z<z1){if(nearest)*nearest={};return true;}
    if(r<=0)return false;
    V p[6]={a,b,c},q[6];
    auto clip=[](const V* in,int n,V* out,float plane,bool keepAbove){
        int m=0;
        for(int j=0,k=n-1;j<n;k=j++){
            V x=in[k],y=in[j];
            bool A=(x.z>plane)==keepAbove,B=(y.z>plane)==keepAbove;
            if(A!=B)out[m++]=x+(y-x)*((plane-x.z)/(y.z-x.z));
            if(B)out[m++]=y;
        }
        return m;
    };
    int n=clip(p,3,q,.308f,true);
    n=clip(q,n,p,1.772f,false);
    bool hit=false;
    for(int j=0,k=n-1;j<n;k=j++)if(edgeTouches(p[k],p[j],r*r,nearest)){
        if(!nearest)return true;
        hit=true;
    }
    return hit;
}

struct WalkStats {
    uint32_t advances=0,slides=0,stances=0;
    float maxRise=0,maxDrop=0,longest=0,reach=0;
    V lastSole{};
};

class Map {
    void *memory=nullptr;
    size_t bytes=0;
    struct Block { const Header *head; const Node *tree; const uint8_t *payload; };
    std::array<Block,128> blocks{};
    uint32_t parts=0;
    size_t total=0;
public:
    Map()=default;
    Map(const Map&)=delete;
    Map& operator=(const Map&)=delete;
    ~Map(){reset();}
    void reset(){
        if(memory)munmap(memory,bytes);
        bytes=0;memory=nullptr;parts=0;total=0;
    }
    bool load(const std::string& folder){
        return openFile(folder+(folder.empty()||folder.back()=='/'?"":"/")+"walk3.ucl");
    }
    bool openFile(const std::string& path){
        reset();
        int f=::open(path.c_str(),O_RDONLY|O_CLOEXEC);
        if(f<0)return false;
        struct stat st{};
        if(fstat(f,&st)||!S_ISREG(st.st_mode)||st.st_size<(off_t)sizeof(Header)){close(f);return false;}
        bytes=size_t(st.st_size);
        void *m=mmap(nullptr,bytes,PROT_READ,MAP_PRIVATE,f,0);close(f);
        if(m==MAP_FAILED)return false;
        memory=m;
        size_t cursor=0;
        while(cursor<bytes){
            if(parts>=blocks.size()||bytes-cursor<sizeof(Header)){reset();return false;}
            auto h=reinterpret_cast<const Header*>(static_cast<const uint8_t*>(memory)+cursor);
            size_t len=sizeof(Header)+size_t(h->nodes)*sizeof(Node)+h->blob;
            if(std::memcmp(h->magic,"UCLWK3A2",8)||h->revision!=2||!h->nodes||!h->faces||
               (h->blob&7)||len>bytes-cursor||h->reserved[1]!=parts||
               (parts&&h->archiveBytes!=blocks[0].head->archiveBytes)){reset();return false;}
            const Node *nodes=reinterpret_cast<const Node*>(h+1);
            blocks[parts++]={h,nodes,reinterpret_cast<const uint8_t*>(nodes+h->nodes)};
            total+=h->faces;cursor+=len;
        }
        if(!parts||blocks[0].head->reserved[0]!=parts){reset();return false;}
        return true;
    }
#ifdef UCL_WALK_BAKE
    void preview(const Header *h,const Node* nodes,const uint8_t* blob){
        blocks[0]={h,nodes,blob};total=h->faces;parts=1;
    }
#endif
    explicit operator bool()const{return parts!=0;}
    size_t size()const{return bytes;}
    size_t faces()const{return total;}
    uint64_t archiveBytes()const{return parts?blocks[0].head->archiveBytes:0;}
    template<class Region,class Fn> bool query(uint8_t mask,const Region& region,const Fn& fn)const {
        for(unsigned i=0;i<parts;++i)if(visit(blocks[i],mask,region,fn))return true;
        return false;
    }
    template<class Region,class Fn> static bool visit(Block block,uint8_t mask,const Region& region,const Fn& fn){
        auto [head,tree,payload]=block;
        for(uint32_t j=0;j<head->nodes;){
            auto& b=tree[j];
            if(!(b.mask&mask)||!region.intersects(b.box)){
                j=b.count||b.next<=j?j+1:b.next;
                continue;
            }
            ++j;
            if(!b.count)continue;
            if(b.pad==3){
                if(size_t(b.next)+sizeof(Wide)>head->blob)continue;
                Wide r;std::memcpy(&r,payload+b.next,sizeof(r));
                if(!r.type){
                    if(fn(Triangle{r.p[0],r.p[1],r.p[2]}))return true;
                }else{
                    V u=r.p[1]-r.p[0],v=r.p[2]-r.p[0];
                    V p[]={r.p[0],r.p[1],r.p[2]+u,r.p[2],r.p[3],r.p[3]+u,r.p[3]+v+u,r.p[3]+v};
                    for(unsigned f=0;f<6;f++)if(r.masks[f]&mask){
                        auto q=side[f];
                        if(fn(Triangle{p[q[0]],p[q[1]],p[q[2]]})||
                           fn(Triangle{p[q[0]],p[q[2]],p[q[3]]}))return true;
                    }
                }
                continue;
            }
            if(b.pad==1||b.pad==2) {
                const size_t stride=b.pad==2?16u:28u;
                if((b.next&1)||size_t(b.next)+size_t(b.count)*stride>head->blob)continue;
                V step=(b.box.hi-b.box.lo)*(1.f/65535.f);
                for(int k=0;k<b.count;k++){
                    const uint8_t* ptr=payload+b.next+stride*k;
                    if(!(ptr[3]&mask))continue;
                    auto read=[&](int n) {
                        Vertex x;std::memcpy(&x,ptr+4+n*6,6);
                        return b.box.lo+V{float(x.x),float(x.y),float(x.z)}*step;
                    };
                    V p[8];p[0]=read(0);p[1]=read(1);
                    if(b.pad==2){
                        p[6]=p[1];
                        if(!region.intersects(Box{low(p[0],p[6]),high(p[0],p[6])}))continue;
                        p[1]={p[6].x,p[0].y,p[0].z};
                        p[3]={p[0].x,p[6].y,p[0].z};
                        p[4]={p[0].x,p[0].y,p[6].z};
                    }else{
                        p[3]=read(2);p[4]=read(3);
                    }
                    V u=p[1]-p[0];
                    p[2]=p[3]+u;p[5]=p[4]+u;p[7]=p[4]+(p[3]-p[0]);p[6]=p[7]+u;
                    if(b.pad==1){Box item;for(auto v:p)item.extend(v);if(!region.intersects(item))continue;}
                    for(unsigned f=0;f<6;++f){
                        if(!((ptr[f/2]>>((f%2)*4))&mask))continue;
                        auto q=side[f];
                        if(fn(Triangle{p[q[0]],p[q[1]],p[q[2]]})||
                           fn(Triangle{p[q[0]],p[q[2]],p[q[3]]}))return true;
                    }
                }
                continue;
            }
            if(!b.vertices||(b.next&1)||size_t(b.next)+b.vertices*6u+b.count*4u>head->blob)continue;
            const auto *vertices=reinterpret_cast<const Vertex*>(payload+b.next);
            const auto *faces=reinterpret_cast<const Index*>(vertices+b.vertices);
            V step=(b.box.hi-b.box.lo)*(1.f/65535.f);
            auto vertex=[&](uint8_t i){
                Vertex v=vertices[i];
                return b.box.lo+V{float(v.x),float(v.y),float(v.z)}*step;
            };
            for(int i=0;i<b.count;i++){
                auto t=faces[i];
                if(!(t.flags&mask)||t.a>=b.vertices||t.b>=b.vertices||t.c>=b.vertices)continue;
                if(fn(Triangle{vertex(t.a),vertex(t.b),vertex(t.c)}))return true;
            }
        }
        return false;
    }
    float level(float x,float y,float expect,float drop=.42f,float rise=.284f)const {
        float best=-999.f;
        Box region{{x-.00018f,y-.00018f,expect-drop},{x+.00018f,y+.00018f,expect+rise}};
        query(Support,region,[&](const Triangle& t){
            float z;
            if(under(t,x,y,z)&&z>best&&z>=region.lo.z&&z<=region.hi.z)best=z;
            return false;
        });
        return best;
    }
    bool clear(float x,float y,float foot,float radius=.142f)const {
        if(!parts||foot< -500.f)return false;
        Box region{{x-radius,y-radius,foot+.308f},{x+radius,y+radius,foot+1.772f}};
        return !query(Solid,region,[&](const Triangle& t){return touches(t,{x,y,foot},radius);});
    }
private:
    // All movement uses the same cylinder as clear(). The body centre must
    // always be over support. When the leading shin meets a projecting stair
    // nosing, a foot can already be on the preceding, accessible tread.
    // Outside the solid district there are ONLY support faces, often both the
    // underside and top of a tread; track the exposed surface under both feet.
    bool stand(V from,V& dest,V& sole)const{
        float h=level(dest.x,dest.y,from.z);
        if(h< -500.f)return false;
        dest.z=h;sole=dest;
        bool central=clear(dest.x,dest.y,h);
        const bool terrain=std::max(std::abs(dest.x),std::abs(dest.y))>blocks[0].head->detail;
        if(central&&!terrain)return true;
        float dx=dest.x-from.x,dy=dest.y-from.y;
        float span=std::hypot(dx,dy);
        if(span<1.e-6f)return central;
        // Heel/toe contacts within a short two-foot stance, 38 cm by 18 cm.
        // Every candidate uses the previous level and the original rise/drop
        // limits. No averaging, interpolated steps or floating over a gap.
        const V along={dx/span,dy/span,0},side={-along.y,along.x,0};
        V best=dest;
        for(float offset:{.19f,-.19f})for(float lateral:{0.f,-.09f,.09f}){
            V trial=dest+along*offset+side*lateral;
            trial.z=level(trial.x,trial.y,from.z);
            if(trial.z<=h||trial.z-h>.42f)continue;
            // A shin clearance may already be available on the lowest tread.
            // Do not bypass that tread in favour of a higher neighbouring one.
            if(best.z>h&&(terrain?trial.z<=best.z:trial.z>=best.z))continue;
            if(clear(dest.x,dest.y,trial.z)&&clear(trial.x,trial.y,trial.z))best=trial;
        }
        if(terrain){
            // Reject the underside of a short riser when the person cannot
            // reach its upper face. In the detailed district clear() already
            // tests the actual faces rather than an assumed vertical column.
            float top=level(dest.x,dest.y,from.z,.42f,.42f);
            if(top>best.z)return false;
        }
        if(best.z<=h)return central;
        sole=best;dest.z=best.z;return true;
    }
    // Project a blocked displacement along the actual contact planes, rather
    // than the world X / Y axes. A centre-on impact has no sideways impulse.
    bool stride(V& p,V delta,WalkStats* stats=nullptr)const{
        constexpr float radius=.142f;
        V start=p,goal=start+delta,sole{};
        auto accept=[&](V dest,bool sliding){
            if(dest.x==start.x&&dest.y==start.y)return false;
            if(stats){
                ++stats->advances;stats->slides+=sliding;stats->lastSole=sole;
                float span=std::hypot(dest.x-sole.x,dest.y-sole.y);
                stats->stances+=span>0;
                stats->reach=std::max(stats->reach,span);
                stats->maxRise=std::max(stats->maxRise,dest.z-start.z);
                stats->maxDrop=std::max(stats->maxDrop,start.z-dest.z);
                stats->longest=std::max(stats->longest,std::hypot(dest.x-start.x,dest.y-start.y));
            }
            p=dest;return true;
        };
        if(stand(start,goal,sole))return accept(goal,false);
        V forward=delta;
        for(int corner=0;corner<3;++corner){
            float z=level(goal.x,goal.y,start.z);
            if(z< -500.f)break;
            float range=radius+std::hypot(forward.x,forward.y)+.0002f;
            Box region{{goal.x-radius,goal.y-radius,z+.308f},{goal.x+radius,goal.y+radius,z+1.772f}};
            V n={},next={};float penetration=0.f;
            query(Solid,region,[&](const Triangle& t){
                V g={radius,0,0};
                if(!touches(t,{goal.x,goal.y,z},radius,&g))return false;
                V q={range,0,0};
                if(!touches(t,{start.x,start.y,z},range,&q))return false;
                float d=std::sqrt(dot(q,q));
                if(d<1.e-6f)return false;
                V unit=q*(1.f/d);
                float into=dot(forward,unit)-std::max(0.f,d-radius-.0002f);
                if(into>penetration){penetration=into;n=unit;next=g;}
                return false;
            });
            if(penetration<=0.f)break;
            float budget=dot(forward,forward);
            forward=forward-n*penetration;
            // Steer round a convex corner in the direction in which the
            // contact normal rotates. Never exceed the requested length.
            // Flat walls retain the original tangential component.
            float a=dot(forward,n),b=dot(next,n);
            V along=forward-n*a,across=n*b-next;
            if(b>0.f&&dot(across,along)>0.f&&dot(across,across)>1.e-9f){
                float limit=std::sqrt(std::max(0.f,budget-a*a)/dot(across,across));
                V travel=across*limit;
                if(dot(travel,travel)>dot(along,along))forward=n*a+travel;
            }
            if(dot(delta,forward)<=1.e-10f)break;
            goal=start+forward;
            if(stand(start,goal,sole))return accept(goal,true);
        }
        // A missing floor at a ledge has no triangle normal. Preserve the old
        // axis fallback, but keep every trial subject to both physical tests.
        V a={delta.x,0,0},b={0,delta.y,0};
        if(std::abs(delta.y)>std::abs(delta.x))std::swap(a,b);
        for(V move:{a,b}){
            if(dot(move,move)<1.e-10f)continue;
            goal=start+move;
            if(stand(start,goal,sole))return accept(goal,true);
        }
        return false;
    }
public:
    bool walk(V& p,float dx,float dy,WalkStats* stats=nullptr)const{
        if(!parts||p.z< -500.f||!std::isfinite(dx)||!std::isfinite(dy))return false;
        float distance=std::hypot(dx,dy);
        if(!(distance>=1.e-6f&&distance<1.e8f))return false;
        int count=int(std::ceil(distance/.055f));
        // Preserve the input velocity across substeps so a long diagonal
        // command against a flat wall keeps its entire parallel component.
        V delta={dx/count,dy/count,0};
        bool moved=false;
        for(int i=0;i<count;++i){
            if(!stride(p,delta,stats))break;
            moved=true;
        }
        return moved;
    }
    bool covered(World p)const {
        float z0=p.z+.13f,z1=p.z+49.f;
        Box region{{p.x,p.y,z0},{p.x,p.y,z1}};
        return query(Cover,region,[&](const Triangle& t){
            float z;return under(t,p.x,p.y,z)&&z>z0&&z<z1;
        });
    }
    bool visible(World p,World q)const {
        Segment line(cv(p),cv(q));
        return !query(Opaque,line,[&](const Triangle& t){return line.hits(t);});
    }
};
} // namespace ucl_walk3
using WalkGrid3=ucl_walk3::Map;
#ifndef UCL_WALK_BAKE
static WalkGrid3 worldGrid;
#endif

#ifdef UCL_WALK_BAKE
#include <chrono>
#include <fstream>
#include <limits>
#include <stdexcept>
#include <vector>
#include <cstdlib>
#include <sys/resource.h>

namespace ucl_walk3 {
struct Mesh {uint32_t nv,ni,n,pad;float rgba[4];};
struct Point {V v;uint32_t padding;};
struct Matrix {
    float m[16];
    V transform(V p)const{
        return {m[0]*p.x+m[4]*p.y+m[8]*p.z+m[12],m[1]*p.x+m[5]*p.y+m[9]*p.z+m[13],
                m[2]*p.x+m[6]*p.y+m[10]*p.z+m[14]};
    }
};
static_assert(sizeof(Point)==16&&sizeof(Matrix)==64&&sizeof(Mesh)==32);
struct Archive {
    size_t bytes=0;
    const uint8_t *ptr=nullptr;
    size_t cursor=0;
    explicit Archive(const std::string& path){
        int f=::open(path.c_str(),O_RDONLY|O_CLOEXEC);
        if(f<0)throw std::runtime_error("Cannot open mesh archive");
        struct stat st{};
        if(fstat(f,&st)||!S_ISREG(st.st_mode)||st.st_size<16){close(f);throw std::runtime_error("Scene size");}
        bytes=size_t(st.st_size);
        auto m=mmap(nullptr,bytes,PROT_READ,MAP_PRIVATE,f,0);close(f);
        if(m==MAP_FAILED)throw std::runtime_error("Scene mapping");
        ptr=static_cast<const uint8_t*>(m);
        madvise(m,bytes,MADV_SEQUENTIAL);
    }
    ~Archive(){if(ptr)munmap(const_cast<uint8_t*>(ptr),bytes);}
    template<class T> const T *read(size_t n){
        if(cursor>bytes||n>(bytes-cursor)/sizeof(T))throw std::runtime_error("Truncated geometry");
        const auto *t=reinterpret_cast<const T*>(ptr+cursor);
        cursor+=n*sizeof(T);return t;
    }
};
struct Record {
    Triangle tri;
    V far;
    uint8_t masks[6],rank,type;
    V centre()const{return type?((tri.b+tri.c+far-tri.a)*.5f):(tri.a+tri.b+tri.c)*(1.f/3.f);}
    void extend(Box& box)const{
        box.extend(tri.a);box.extend(tri.b);box.extend(tri.c);
        if(type){
            box.extend(far);
            V e=tri.b-tri.a;
            box.extend(tri.c+e);box.extend(far+e);
            V f=far+(tri.c-tri.a);box.extend(f);box.extend(f+e);
        }
    }
    uint8_t mask()const{return masks[0]|masks[1]|masks[2]|masks[3]|masks[4]|masks[5];}
};
inline bool matchesCube(const uint32_t *idx,unsigned& base){
    // Store a transformed rectangular volume only after verifying all six faces.
    // Verify the six adjoining quadrilateral faces emitted by geo.box.
    // Reject a non-manifold diagonal or a Blender modifier changing their order.
    static constexpr unsigned sets[]={15,240,51,102,204,153};
    base=*std::min_element(idx,idx+6);
    if(idx[6]<base+4u||idx[6]>base+7u)return false;
    for(unsigned face=0;face<6;face++){
        unsigned halves[2]={};
        for(int j=0;j<6;++j){
            unsigned k=idx[6*face+j]-base;
            if(k>=8)return false;
            halves[j/3]|=1u<<k;
        }
        if((halves[0]|halves[1])!=sets[face]||__builtin_popcount(halves[0]&halves[1])!=2)return false;
        unsigned shared=halves[0]&halves[1];
        if(face<2){if(shared!=5&&shared!=10&&shared!=80&&shared!=160)return false;}
        else if(!((shared&15)&&(shared>>4))||((shared&15)==(shared>>4)))return false;
    }
    return true;
}
inline bool isPrism(const V *p){
    auto close=[](V a,V b){return dot(a-b,a-b)<1.5e-7f;};
    V u=p[1]-p[0],v=p[3]-p[0];
    return close(p[2],p[3]+u)&&close(p[5],p[4]+u)&&close(p[7],p[4]+v)&&close(p[6],p[7]+u);
}
struct Build;
inline void verify(const Map& map,const Build& b);
struct Build {
    std::ofstream file;
    uint32_t chunks=0;
    uint64_t total=0;
    size_t chunkSize=1150000;
    bool check=false;
    Header header{};
    std::vector<Record> records;
    std::vector<Node> nodes;
    std::vector<uint8_t> blob;
    uint64_t instances=0,triangles=0;uint32_t retained=0,prisms=0;
    size_t masks[4]={};
    float maximumError[3]={};
    float detail=600,extent=2000;
    // Limit peak working storage. Each part keeps all of its tree-local
    // offsets, so the reader jumps over unrelated branches without allocation.
    unsigned maxLeaf=14;
    Box volume()const{return {{-extent,-extent,-24.f},{extent,extent,115.f}};}
    Box inside()const{return {{-detail,-detail,-24.f},{detail,detail,115.f}};}
    uint8_t admit(V a,V b,V c,unsigned mat){
        V lo=low(a,low(b,c)),hi=high(a,high(b,c));
        V d=hi-lo;
        float xy=std::max(d.x,d.y);
        if((xy<.171f&&d.z<.35f)||!volume().intersects(Box{lo,hi}))return 0;
        if(!std::isfinite(dot(d,d))||xy>10000.f||d.z>900.f)return 0;
        V n=cross(b-a,c-a);
        float size=dot(n,n);
        if(size<.00086f||(mat==8&&lo.z>4.4f))return 0;
        bool close=inside().intersects(Box{lo,hi});
        bool flat=n.z*n.z>=.5095f*size;
        uint8_t flags=flat?Support:0;
        if(!close){
            // Beyond the walking district store only terrain and broad deck
            // surfaces. Avoid selecting roof tops as remote terrain.
            if(!flat||lo.z>19.f||hi.z< -19.f||size<.008f)return 0;
        }else{
            flags|=Solid;
            bool seeThrough=mat==14;
            if(flat&&mat!=8&&mat!=5)flags|=Cover;
            if(!seeThrough&&mat!=8&&size>.007f&&(d.z>.30f||flat))flags|=Opaque;
        }
        return flags;
    }
    static uint8_t tier(V d) {
        float width=std::max({d.x,d.y,d.z});
        return width<2.5f?0:(width<12.f?1:(width<58.f?2:3));
    }
    void count(uint8_t flags,unsigned n=1){
        for(int j=0;j<4;++j)if(flags&(1<<j))masks[j]+=n;
        retained+=n;
    }
    void collect(V a,V b,V c,unsigned mat) {
        uint8_t flags=admit(a,b,c,mat);if(!flags)return;
        V d=high(a,high(b,c))-low(a,low(b,c));
        records.push_back({{a,b,c},{},{flags},tier(d),0});
        count(flags);
    }
    bool prism(const V* v,const uint32_t* idx,unsigned mat){
        unsigned base=0;
        if(!matchesCube(idx,base))return false;
        const V* p=v+base;
        if(!isPrism(p))return false;
        Record rec{{p[0],p[1],p[3]},p[4],{},0,1};
        Box hull;rec.extend(hull);
        V d=hull.hi-hull.lo;
        if((std::max(d.x,d.y)<.17f&&d.z<.35f)||!volume().intersects(hull))return true;
        rec.rank=tier(d);
        V u=p[1]-p[0],w=p[3]-p[0],a=p[4]-p[0];
        if(u.y==0&&u.z==0&&w.x==0&&w.z==0&&a.x==0&&a.y==0)rec.type=2;
        unsigned active=0;
        for(unsigned f=0;f<6;++f){
            auto k=idx+f*6;
            uint8_t first=admit(v[k[0]],v[k[1]],v[k[2]],mat);
            if(first!=admit(v[k[3]],v[k[4]],v[k[5]],mat))return false;
            rec.masks[f]=first;
            if(first)++active;
        }
        if(active){
            for(auto flags:rec.masks)if(flags)count(flags,2);
            records.push_back(rec);++prisms;
        }
        return true;
    }
    void scan(const std::string& path){
        Archive in(path);
        if(std::memcmp(in.ptr,"UCL444V1",8))throw std::runtime_error("Expected UCL444V1");
        unsigned count=reinterpret_cast<const uint32_t*>(in.ptr)[2];
        in.cursor=16;
        header.archiveBytes=in.bytes;
        if(count>5000000)throw std::runtime_error("Invalid mesh count");
        records.reserve(chunkSize);
        std::vector<V> world;
        size_t retired=0;
        for(unsigned j=0;j<count;j++){
            if(in.cursor-retired>16*1024*1024){
                // Drop only fully processed pages. The renderer may have the
                // same archive open independently; this is our private mapping.
                size_t page=size_t(sysconf(_SC_PAGESIZE));
                size_t through=in.cursor/page*page;
                madvise(const_cast<uint8_t*>(in.ptr)+retired,through-retired,MADV_DONTNEED);
                retired=through;
            }
            auto m=*in.read<Mesh>(1);
            if(m.ni%3||!std::isfinite(m.rgba[3]))throw std::runtime_error("Invalid mesh header");
            auto v=in.read<Point>(m.nv);
            auto xforms=in.read<Matrix>(m.n);
            auto indices=in.read<uint32_t>(m.ni);
            in.read<uint8_t>((16-in.cursor%16)%16);
            unsigned mat=unsigned(std::max(0.f,m.rgba[3]+.5f));
            if((m.pad&0x80000000)||!m.nv||!m.ni||!m.n||mat==4||mat==17||mat==19)continue;
            if(m.nv>20000000)throw std::runtime_error("Oversized vertex block");
            for(uint32_t k=0;k<m.ni;k++)if(indices[k]>=m.nv)throw std::runtime_error("Invalid vertex index");
            world.resize(m.nv);
            Box base;
            if(m.n>1)for(uint32_t i=0;i<m.nv;i++)base.extend(v[i].v);
            for(unsigned instance=0;instance<m.n;instance++){
                const auto &m4=xforms[instance];
                if(m.n>1){
                    V size=base.hi-base.lo;
                    auto a=m4.m;
                    V d={std::abs(a[0])*size.x+std::abs(a[4])*size.y+std::abs(a[8])*size.z,
                         std::abs(a[1])*size.x+std::abs(a[5])*size.y+std::abs(a[9])*size.z,
                         std::abs(a[2])*size.x+std::abs(a[6])*size.y+std::abs(a[10])*size.z};
                    if(std::max(d.x,d.y)<.171f&&d.z<.35f)continue;
                    V center=m4.transform((base.lo+base.hi)*.5f);
                    if(!volume().intersects(Box{center-d*.5f,center+d*.5f}))continue;
                }
                ++instances;triangles+=m.ni/3;
                for(size_t k=0;k<m.nv;k++)world[k]=m4.transform(v[k].v);
                for(size_t k=0;k<m.ni;k+=3){
                    if(records.size()>=chunkSize)flushPart();
                    if(k+36<=m.ni&&prism(world.data(),indices+k,mat))k+=33;
                    else collect(world[indices[k]],world[indices[k+1]],world[indices[k+2]],mat);
                }
            }
        }
    }
    template<class T>void append(T *p,size_t n) {
        auto ptr=reinterpret_cast<const uint8_t*>(p);
        blob.insert(blob.end(),ptr,ptr+sizeof(T)*n);
    }
    void encode(Node& node,size_t first,size_t last){
        Vertex points[96];Index indices[32];
        V size=node.box.hi-node.box.lo;
        V scale={size.x>1e-8f?65535.f/size.x:0.f,size.y>1e-8f?65535.f/size.y:0.f,size.z>1e-8f?65535.f/size.z:0.f};
        V inverse=size*(1.f/65535.f);
        node.next=uint32_t(blob.size());node.count=uint8_t(last-first);
        auto quant=[&](V p){
            V q=(p-node.box.lo)*scale;
            auto fix=[](float a){return uint16_t(std::clamp(a+.5f,0.f,65535.f));};
            Vertex v{fix(q.x),fix(q.y),fix(q.z)};
            V error=p-(node.box.lo+V{float(v.x),float(v.y),float(v.z)}*inverse);
            for(unsigned k=0;k<3;k++)maximumError[k]=std::max(maximumError[k],std::abs(error[k]));
            return v;
        };
        node.pad=records[first].type;
        if(node.pad){
            for(size_t j=first;j<last;++j){
                auto& r=records[j];
                auto m=r.masks;
                uint8_t info[4]={uint8_t(m[0]|(m[1]<<4)),uint8_t(m[2]|(m[3]<<4)),uint8_t(m[4]|(m[5]<<4)),r.mask()};
                append(info,4);
                if(node.pad==2){
                    Vertex v[]={quant(r.tri.a),quant({r.tri.b.x,r.tri.c.y,r.far.z})};
                    append(v,2);
                }else{
                    Vertex v[]={quant(r.tri.a),quant(r.tri.b),quant(r.tri.c),quant(r.far)};
                    append(v,4);
                }
            }
            return;
        }
        auto pack=[&](V p)->uint8_t {
            Vertex v=quant(p);
            for(unsigned k=0;k<node.vertices;k++)if(!std::memcmp(&points[k],&v,sizeof(v)))return uint8_t(k);
            points[node.vertices]=v;
            return node.vertices++;
        };
        for(size_t j=first;j<last;j++){
            auto t=records[j].tri;
            indices[j-first]={pack(t.a),pack(t.b),pack(t.c),records[j].masks[0]};
        }
        append(points,node.vertices);append(indices,node.count);
    }
    void split(size_t first,size_t last){
        size_t n=last-first,key=nodes.size();
        Node b{};Box centres;
        for(size_t j=first;j<last;++j){
            auto& rec=records[j];
            rec.extend(b.box);b.mask|=rec.mask();
            centres.extend(rec.centre());
        }
        V volume=b.box.hi-b.box.lo;
        bool precise=volume.z<24.f&&std::max(volume.x,volume.y)<75.f;
        if(n==1&&!precise){
            // A road plane may span kilometres. Preserve its raw float corners
            // rather than spending the local fixed-point error budget on it.
            auto& r=records[first];
            b.count=1;b.pad=3;b.next=uint32_t(blob.size());
            Wide w{{r.tri.a,r.tri.b,r.tri.c,r.far},{},r.type,0};
            std::memcpy(w.masks,r.masks,6);
            append(&w,1);nodes.push_back(b);return;
        }
        if(n<=(records[first].type?9u:maxLeaf)&&precise){
            encode(b,first,last);nodes.push_back(b);return;
        }
        V spread=centres.hi-centres.lo;
        int axis=spread.x>spread.y?0:1;
        if(spread.z>spread[axis])axis=2;
        size_t mid=first+n/2;
        std::nth_element(records.begin()+first,records.begin()+mid,records.begin()+last,
                     [axis](const Record& a,const Record& b){return a.centre()[axis]<b.centre()[axis];});
        nodes.push_back(b);
        split(first,mid);split(mid,last);
        nodes[key].next=uint32_t(nodes.size());
    }
    void flushPart(){
        if(records.empty())return;
        // Four scale tiers limit the fan-out of city blocks over door and stair
        // detail. Each tier is a self-contained preorder tree in the same file.
        nodes.reserve(records.size()*2/5+64);blob.reserve(records.size()*22);
        auto first=records.begin();
        for(int k=0;k<12;k++){
            auto mid=std::partition(first,records.end(),[k](const Record& r){return (r.type*4+r.rank)==k;});
            if(mid!=first)split(first-records.begin(),mid-records.begin());
            first=mid;
        }
        if(blob.size()%8)blob.resize((blob.size()+7)&~size_t(7));
        std::memcpy(header.magic,"UCLWK3A2",8);
        header.nodes=uint32_t(nodes.size());header.faces=retained;
        header.blob=uint32_t(blob.size());header.revision=2;
        header.extent=extent;header.detail=detail;header.reserved[1]=chunks;
        file.write(reinterpret_cast<const char*>(&header),sizeof(header));
        file.write(reinterpret_cast<const char*>(nodes.data()),nodes.size()*sizeof(Node));
        file.write(reinterpret_cast<const char*>(blob.data()),blob.size());
        if(check){
            Map map;map.preview(&header,nodes.data(),blob.data());verify(map,*this);
        }
        total+=header.faces;retained=0;prisms=0;chunks++;
        records.clear();nodes.clear();blob.clear();
    }
    void bake(const std::string& src,const std::string& out,bool validate){
        check=validate;
        file.open(out,std::ios::binary|std::ios::trunc);
        file.exceptions(std::ofstream::badbit|std::ofstream::failbit);
        scan(src);flushPart();
        size_t bytes=size_t(file.tellp());
        if(!chunks||chunks>128)throw std::runtime_error("Empty or oversized collision mesh");
        file.seekp(offsetof(Header,reserved));
        file.write(reinterpret_cast<const char*>(&chunks),sizeof(chunks));file.close();
        std::printf("Walk mesh • %llu instances • %llu triangles • %llu retained • %u parts • %.2f MiB\n",
           (unsigned long long)instances,(unsigned long long)triangles,(unsigned long long)total,chunks,bytes/1048576.);
        std::printf("Support %zu · solids %zu · roofs %zu · opaque %zu · peak vertex errors %.3f / %.3f / %.3f mm\n",
            masks[0],masks[1],masks[2],masks[3],1000.*maximumError[0],1000.*maximumError[1],1000.*maximumError[2]);
    }
};


inline void require(bool okay,const char *reason){if(!okay)throw std::runtime_error(reason);}
inline void fixture(const Map& map){
    auto floor=[&](float x,float y,float guess=0){return map.level(x,y,guess);};
    require(std::abs(floor(-2.7f,0.f))<.0002f,"Missing lower floor");
    require(std::abs(floor(-2.7f,0.f,3.f)-3.f)<.0002f,"Wrong upper floor");
    require(std::abs(floor(-2.7f,0.f,17.f)+999.f)<.0002f,"Aerial snap through storey");
    require(map.covered({-2.7f,0.f,1.63f})&&!map.covered({-2.7f,0.f,4.63f}),"Roof probe");
    require(!map.visible({-.5f,-.8f,1.5f},{.5f,-.8f,1.5f}),"Wall visibility");
    require(!map.clear(-.109f,-.8f,0.f)&&map.clear(-.25f,-.8f,0.f),"Wall clearance");
    require(map.visible({-.5f,.8f,1.5f},{.5f,.8f,1.5f}),"Transparent partition");
    require(!map.clear(-.09f,.8f,0.f),"Walk through glass");
    require(map.clear(0.f,0.f,0.f)&&map.visible({-.5f,0,1.5f},{.5f,0,1.5f}),"Open doorway");
    require(map.clear(1.f,1.3f,0.f),"Ignored foliage");
    require(!map.clear(-1.305f,-1.f,0.f),"Narrow rail between sample heights");
    for(float x:{2.f,-2.f})for(int reverse=0;reverse<2;reverse++){
        float z=reverse?1.02f:0;
        for(int j=0;j<6;++j){
            int k=reverse?5-j:j;
            float y=-1.f+.31f*k;
            z=floor(x,y,z);
            require(std::abs(z-.17f*(k+1))<.00023f,"Stair support on reflected instance");
            require(map.clear(x,y,z),"Stair height blocked");
        }
    }
    require(!map.clear(1.352f,1.375f,0.f)&&map.clear(1.781f,1.375f,0.f),"Axis-aligned prism clearance");
    require(std::abs(floor(1.352f,1.375f,1.20f)-1.20f)<.0002f,"Prism lid");
    require(!map.clear(-2.25f,1.375f,0.f)&&!map.visible({-2.8f,1.375f,.64f},{-1.8f,1.375f,.64f}),
            "Rotated prism body");
    require(std::abs(floor(1024.f,0.f))<.0005f&&map.clear(1024.f,-.8f,0.f),"Peripheral floor/solid split");
    require(floor(2478.f,0.f)<-500,"Distant ground outside walking extent");
    require(!map.clear(0,0,-999.f),"Missing support should not enable walking");
    auto push=[&](V& p,float dx,float dy,WalkStats* s=nullptr){
        map.walk(p,dx,dy,s);
        require(map.clear(p.x,p.y,p.z),"Controller ended inside a solid");
        require(map.level(p.x,p.y,p.z)>-500.f,"Controller ended without ground");
    };
    V door={-.56f,0,0};
    push(door,1.12f,0);require(door.x>.55f,"Cannot cross an open door");
    for(float y:{-.82f,.82f}){
        V wall={-.51f,y,0};
        for(int i=0;i<12;++i)push(wall,.11f,0);
        require(wall.x<=-.142f&&std::abs(wall.y-y)<.001f,"Pushed through wall or glass");
    }
    V side={-.44f,-.84f,0};WalkStats slide;
    push(side,.8f,.3f,&slide);
    require(slide.slides&&side.x<=-.142f&&side.y>-.58f,"Failed to slide along the wall");
    V rail={-1.67f,-.98f,0};push(rail,.81f,0);
    require(rail.x< -1.44f,"Low rail crossed");
    V nose={5.45f,0,0};WalkStats steps;
    push(nose,.99f,0,&steps);
    require(nose.x>6.43f&&std::abs(nose.z-.17f)<.001f&&steps.stances,"Cannot put foot on the tread");
    V ledge={8.45f,0,0};push(ledge,1.f,0);
    require(ledge.x<8.86f,"Underside treated as accessible tread");
    V hole={11.25f,0,0};push(hole,.96f,0);
    require(hole.x<=11.7f,"A foot reached across a missing floor");
    V ramp={1031.25f,0,.06f};WalkStats approach;
    push(ramp,1.18f,0,&approach);
    require(ramp.x>1032.4f&&std::abs(ramp.z-.45f)<.001f&&approach.maxRise<=.284f,
            "Did not take reachable upper steps on a sloping approach");
    V high={1035.25f,0,0};push(high,1.18f,0);
    require(high.x<1036.f,"Climbed a 30 cm step from a level approach");
    V nowhere={0,0,-999};
    require(!map.walk(nowhere,1,0)&&!map.walk(high,0,0),"Unsupported or zero motion accepted");
    std::puts("Checked glass, wall, rail, doorway, mirrored stairs, tread contacts, blocked lip, gap and terrain");
}
inline void verify(const Map& map,const Build& b){
    size_t k=0,visited=0,rays=0;
    // Use points from the raw inputs, independent of their packed values.
    // Ignore grazing slivers when testing centroids near triangle edges.
    auto inspect=[&](const Triangle& t,uint8_t flags){
        V e=t.b-t.a,f=t.c-t.a,g=t.c-t.b;
        V n=cross(e,f);
        float area2=dot(n,n);
        if(area2<.0036f*std::max({dot(e,e),dot(f,f),dot(g,g)}))return;
        V p=t.a+(e+f)*(1.f/3.f);
        if(flags&Support){
            require(map.level(p.x,p.y,p.z,.008f,.008f)>-500,"Gap at source support centroid");
            ++visited;
        }
        if(flags&Opaque){
            V d=n*(.205f/std::sqrt(area2));
            require(!map.visible({p.x-d.x,p.y-d.y,p.z-d.z},{p.x+d.x,p.y+d.y,p.z+d.z}),
                "Visibility leak at source triangle centroid");
            ++rays;
        }
    };
    for(size_t j=0;j<b.records.size();j+=std::max<size_t>(1,b.records.size()/2500)){
        const auto& r=b.records[j];
        if(!r.type){inspect(r.tri,r.masks[0]);continue;}
        V a=r.tri.a,u=r.tri.b-a,v=r.tri.c-a;
        V p[]={a,r.tri.b,r.tri.c+u,r.tri.c,r.far,r.far+u,r.far+u+v,r.far+v};
        for(unsigned f=0;f<6;f++)if(r.masks[f]){
            auto ids=side[f];inspect({p[ids[0]],p[ids[1]],p[ids[2]]},r.masks[f]);
        }
    }
    for(size_t j=0;j<b.nodes.size();++j){
        auto node=b.nodes[j];
        if(!node.count){
            require(node.next>j+1&&node.next<=b.nodes.size(),"Invalid branch escape");
            continue;
        }
        if(node.pad==3){
            require(node.count==1&&size_t(node.next)+sizeof(Wide)<=b.blob.size(),"Wide face bounds");
            const auto& r=b.records.at(k++);
            Wide w;std::memcpy(&w,b.blob.data()+node.next,sizeof(w));
            require(!std::memcmp(&w.p,&r.tri,sizeof(Triangle))&&!std::memcmp(&w.p[3],&r.far,sizeof(V))
                &&!std::memcmp(w.masks,r.masks,6)&&w.type==r.type,"Wide record");
            continue;
        }
        if(node.pad) {
            unsigned stride=node.pad==1?28:16;
            require(node.pad<=2&&size_t(node.next)+node.count*stride<=b.blob.size(),"Invalid prism offset");
            for(unsigned i=0;i<node.count;++i,++k){
                const auto& r=b.records.at(k);
                auto ptr=b.blob.data()+node.next+stride*i;
                require(r.type==node.pad&&ptr[3]==r.mask(),"Invalid prism flags");
                for(int f=0;f<6;f++)require(((ptr[f/2]>>((f%2)*4))&15)==r.masks[f],"Invalid side flags");
                for(unsigned p=0;p<(node.pad==1?4u:2u);p++){
                    Vertex v;std::memcpy(&v,ptr+4+6*p,6);
                    V size=node.box.hi-node.box.lo;
                    V world=node.box.lo+V{float(v.x),float(v.y),float(v.z)}*(size*(1.f/65535.f));
                    V raw=node.pad==2&&p==1?V{r.tri.b.x,r.tri.c.y,r.far.z}:
                        (p==0?r.tri.a:(p==1?r.tri.b:(p==2?r.tri.c:r.far)));
                    for(unsigned axis=0;axis<3;axis++)
                        require(std::abs(raw[axis]-world[axis])<=.00048f+size[axis]/124000.f,"Prism precision loss");
                }
            }
            continue;
        }
        require(node.vertices>=1&&node.next+node.vertices*6+node.count*4<=b.blob.size(),"Invalid leaf offset");
        auto pts=reinterpret_cast<const Vertex*>(b.blob.data()+node.next);
        auto faces=reinterpret_cast<const Index*>(pts+node.vertices);
        for(unsigned i=0;i<node.count;++i,++k){
            require(k<b.records.size()&&faces[i].flags==b.records[k].masks[0],"Incorrect flags");
            auto verifyPoint=[&](uint8_t id,V raw){
                require(id<node.vertices,"Invalid leaf index");
                const auto& p=pts[id];
                V d=node.box.hi-node.box.lo;
                V q=node.box.lo+V{float(p.x),float(p.y),float(p.z)}*(d*(1.f/65535.f));
                for(unsigned axis=0;axis<3;axis++)
                    require(std::abs(raw[axis]-q[axis])<=.00048f+d[axis]/124000.f,"Precision loss");
            };
            auto r=b.records[k];
            verifyPoint(faces[i].a,r.tri.a);verifyPoint(faces[i].b,r.tri.b);verifyPoint(faces[i].c,r.tri.c);
        }
    }
    require(k==b.records.size()&&b.retained==map.faces(),"Wrong number of faces");
    std::printf("Verified %u packed faces (%u prisms), %zu support and %zu line tests\n",b.retained,b.prisms,visited,rays);
}
inline void probe(const Map& map,const std::string& src,const std::string& dst){
    std::ifstream in(src,std::ios::binary);std::ofstream out(dst),contacts(dst+".contacts");
    in.exceptions(std::ifstream::badbit|std::ifstream::failbit);
    for(auto* f:{&out,&contacts}){
        f->exceptions(std::ofstream::badbit|std::ofstream::failbit);f->precision(9);
    }
    auto read=[&](void *p,size_t bytes){in.read(static_cast<char*>(p),bytes);};
    uint32_t count;read(&count,4);
    uint32_t tested=0,issues=0,rawIssues=0;
    auto start=std::chrono::steady_clock::now();
    for(uint32_t i=0;i<count;++i){
        uint32_t id,n;read(&id,4);read(&n,4);
        require(n&&n<20000000,"Bad test track length");
        std::vector<V> pts(n);read(pts.data(),n*sizeof(V));
        for(int direction: {1,-1}){
            V first=direction==1?pts.front():pts.back();
            // Keep the original point-on-track test verbatim, separate from
            // the character. Never use the reference eye to re-seed a walk.
            float last=first.z-1.63f;
            struct Tally {
                unsigned gaps=0,blocked=0,drift=0;
                int first=-1;V point{};
                unsigned total()const{return gaps+blocked+drift;}
                void record(unsigned which,int k,V p){
                    if(!which)return;
                    if(first==-1){first=k;point={p.x,p.y,p.z-1.63f};}
                    if(which==1)++gaps;else if(which==2)++blocked;else ++drift;
                }
                void write(std::ostream& s)const{
                    s<<" "<<gaps<<" "<<blocked<<" "<<drift<<" "<<first<<" "
                     <<point.x<<" "<<point.y<<" "<<point.z;
                }
            }raw,actual;
            // Same initial snap as Navigation::enter -> land(.52).
            V here={first.x,first.y,map.level(first.x,first.y,first.z-1.63f,.52f,.31f)};
            WalkStats stats;stats.lastSole=here;
            float peak=0,vertical=0;
            for(uint32_t j=0;j<n;++j){
                unsigned k=direction==1?j:n-1-j;
                auto p=pts[k];
                if(j==0)last=map.level(p.x,p.y,p.z-1.63f,.55f,.39f);
                float h=map.level(p.x,p.y,last);
                unsigned rawFault=h< -500?1:!map.clear(p.x,p.y,h)?2:std::abs(h+1.63f-p.z)>.52f?3:0;
                raw.record(rawFault,k,p);
                last=(rawFault==1||rawFault==3)?map.level(p.x,p.y,p.z-1.63f,.55f,.39f):h;
                V before=here;
                float dx=p.x-here.x,dy=p.y-here.y;
                bool moved=j&&map.walk(here,dx,dy,&stats);
                bool stuck=j&&!moved&&std::hypot(dx,dy)>=1.e-6f;
                float error=std::hypot(here.x-p.x,here.y-p.y);
                float drift=std::abs(here.z+1.63f-p.z);
                peak=std::max(peak,error);vertical=std::max(vertical,drift);
                // A corridor is not a teleport. Reject a failed move, an
                // unsupported or intersecting body, or any requested position
                // outside the actor's own footprint. Check every sample.
                bool gap=here.z< -500||map.level(here.x,here.y,here.z)< -500||
                         (stuck&&map.level(p.x,p.y,before.z)< -500);
                unsigned fault=gap?1:(stuck||error>.142f||!map.clear(here.x,here.y,here.z))?2:drift>.52f?3:0;
                actual.record(fault,k,p);
                if(rawFault||fault){
                    contacts<<id<<" "<<direction<<" "<<k<<" "<<rawFault<<" "<<fault;
                    for(V v:{V{p.x,p.y,p.z-1.63f},here,stats.lastSole})
                        contacts<<" "<<v.x<<" "<<v.y<<" "<<v.z;
                    contacts<<" "<<error<<" "<<drift<<"\n";
                }
            }
            tested+=n;issues+=actual.total();rawIssues+=raw.total();
            out<<id<<" "<<direction<<" "<<n;
            actual.write(out);raw.write(out);
            out<<" "<<stats.advances<<" "<<stats.slides<<" "<<stats.stances<<" "<<peak<<" "<<vertical
               <<" "<<stats.maxRise<<" "<<stats.maxDrop<<" "<<stats.longest<<" "<<stats.reach<<"\n";
        }
    }
    double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
    std::printf("Two-way walking • %u paths • %u positions • %u original contacts • %u unresolved • %.2f μs / position\n",
        count,tested,rawIssues,issues,1.e6*sec/std::max(1u,tested));
}
} // namespace ucl_walk3
int main(int argc,char **argv){
  try{
    using namespace ucl_walk3;
    require(argc>=4,"Usage: walk3 MODE SOURCE OUTPUT [PARAMETERS]");
    std::string op=argv[1];Map map;
    if(op=="probe"){
        require(argc==5&&map.openFile(argv[2]),"Missing walk map");
        probe(map,argv[3],argv[4]);return 0;
    }
    require(argc==7&&(op=="fixture"||op=="build"),"Invalid walk command");
    Build baker;
    baker.detail=std::stof(argv[4]);baker.extent=std::stof(argv[5]);
    require(baker.detail>0.f&&baker.extent>=baker.detail&&baker.extent<=5000.f,"Invalid extents");
    if(op=="fixture")baker.chunkSize=9;
    baker.bake(argv[2],argv[3],std::atoi(argv[6])!=0);
    require(map.openFile(argv[3]),"Could not map output");
    require(map.faces()==baker.total,"Partial index");
    if(op=="fixture")fixture(map);
#ifdef __APPLE__
    if(op=="build"){
        struct rusage stats{};
        if(getrusage(RUSAGE_SELF,&stats)==0)
            std::printf("Peak mapped + resident pages during build %.1f MiB\n",double(stats.ru_maxrss)/1048576.);
    }
#endif
    return 0;
  }catch(const std::exception& e){
    std::fprintf(stderr,"Walk error: %s\n",e.what());return 1;
  }
}
#endif

