#pragma once

// Optional, single-threaded off-line structural occlusion baker. Enabled only
// by lamps3.py --walls. This section is excluded from the macOS application.
#ifdef UCL_LAMPS_BAKE
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <vector>
#include <memory>
#include <limits>
#include <stdexcept>
#include <cstdint>

namespace lamp3_cpu {
struct V {float x,y,z;};
struct Vertex {V p;uint32_t n;};
struct Transform {float m[16];};
struct Mesh {uint32_t nv,ni,n,pad;float finish[4];};
inline V operator-(V p,V q){return {p.x-q.x,p.y-q.y,p.z-q.z};}
inline V operator+(V p,V q){return {p.x+q.x,p.y+q.y,p.z+q.z};}
inline V operator*(V p,float s){return {p.x*s,p.y*s,p.z*s};}
inline float dot(V p,V q){return p.x*q.x+p.y*q.y+p.z*q.z;}
inline V cross(V p,V q){return {p.y*q.z-p.z*q.y,p.z*q.x-p.x*q.z,p.x*q.y-p.y*q.x};}
inline float axis(V v,int j){return j==0?v.x:j==1?v.y:v.z;}
inline V position(const Transform& t,V p){
    const auto m=t.m;
    return {m[0]*p.x+m[4]*p.y+m[8]*p.z+m[12],m[1]*p.x+m[5]*p.y+m[9]*p.z+m[13],
            m[2]*p.x+m[6]*p.y+m[10]*p.z+m[14]};
}
struct Box {
    V lo={1.e9f,1.e9f,1.e9f},hi={-1.e9f,-1.e9f,-1.e9f};
    void put(V p){
        lo={std::min(lo.x,p.x),std::min(lo.y,p.y),std::min(lo.z,p.z)};
        hi={std::max(hi.x,p.x),std::max(hi.y,p.y),std::max(hi.z,p.z)};
    }
    bool overlaps(const Box& q)const{
        return !(lo.x>q.hi.x||lo.y>q.hi.y||lo.z>q.hi.z||hi.x<q.lo.x||hi.y<q.lo.y||hi.z<q.lo.z);
    }
};
struct Face {
    V a,s,t;
    V centroid()const{return a+(s+t)*.33333334f;}
    void expand(Box& b)const{b.put(a);b.put(a+s);b.put(a+t);}
};
struct Ray {
    V start,r,inv;
    float end;
    Ray(V p,V q){
        V d=q-p;
        float length=std::max(.00001f,std::sqrt(dot(d,d)));
        r=d*(1.f/length);start=p+r*.232f;end=length-.421f;
        auto reciprocal=[](float x){return std::abs(x)<1.e-9f?1.e10f:1.f/x;};
        inv={reciprocal(r.x),reciprocal(r.y),reciprocal(r.z)};
    }
    bool crosses(const Box& q)const{
        float near=0.f,far=end;
        for(int j=0;j<3;++j){
            float u=(axis(q.lo,j)-axis(start,j))*axis(inv,j),v=(axis(q.hi,j)-axis(start,j))*axis(inv,j);
            near=std::max(near,std::min(u,v));far=std::min(far,std::max(u,v));
            if(near>far)return false;
        }
        return true;
    }
    bool hits(const Face& tri)const{
        V g=cross(r,tri.t),x=start-tri.a;
        float det=dot(tri.s,g);
        if(std::abs(det)<1.e-7f)return false;
        float f=1.f/det,u=f*dot(x,g);
        if(u<-.0001f||u>1.0001f)return false;
        V k=cross(x,tri.s);
        float v=f*dot(r,k);
        if(v<-.0001f||u+v>1.0001f)return false;
        float t=f*dot(tri.t,k);
        return t>0&&t<end;
    }
};
struct Branch {Box bounds;uint32_t start,count,right;};
struct Walls {
    std::vector<Face> faces;
    std::vector<Branch> tree;
    Box active;
    void add(V a,V b,V c){
        V s=b-a,t=c-a,g=b-c;
        float long2=std::max({dot(s,s),dot(t,t),dot(g,g)});
        if(long2<1.24f||long2>1.e7f)return;
        V n=cross(s,t);
        float size=dot(n,n);
        if(size<.68f||size<long2*.0841f)return;
        Box bounds;bounds.put(a);bounds.put(b);bounds.put(c);
        if(!bounds.overlaps(active))return;
        // Limit blockers to substantial walls, floors and roof slopes.
        if(n.z*n.z<.34f*size&&bounds.hi.z-bounds.lo.z<1.12f)return;
        faces.push_back({a,s,t});
        if(faces.size()>1700000)throw std::runtime_error("Too many structural faces");
    }
    uint32_t split(uint32_t start,uint32_t last){
        Branch branch{};
        Box centres;
        for(uint32_t j=start;j<last;j++){
            faces[j].expand(branch.bounds);centres.put(faces[j].centroid());
        }
        uint32_t key=uint32_t(tree.size());
        tree.push_back(branch);
        if(last-start<=8){tree[key].start=start;tree[key].count=last-start;return key;}
        V d=centres.hi-centres.lo;
        int k=d.x>d.y?0:1;k=axis(d,k)>d.z?k:2;
        uint32_t mid=start+(last-start)/2;
        std::nth_element(faces.begin()+start,faces.begin()+mid,faces.begin()+last,
            [k](const Face& a,const Face& b){return axis(a.centroid(),k)<axis(b.centroid(),k);});
        split(start,mid);
        uint32_t right=split(mid,last);
        tree[key].right=right;return key;
    }
    bool occluded(const Ray& ray,uint32_t ix=0)const{
        auto& b=tree[ix];
        if(!ray.crosses(b.bounds))return false;
        if(!b.count)return occluded(ray,ix+1)||occluded(ray,b.right);
        for(uint32_t i=0;i<b.count;++i)if(ray.hits(faces[b.start+i]))return true;
        return false;
    }
    void parse(const char* path,V low,V high){
        std::ifstream file(path,std::ios::binary);
        file.exceptions(std::ifstream::badbit|std::ifstream::failbit);
        auto copy=[&](void* address,size_t n){file.read((char*)address,n);};
        char magic[8];uint32_t count,extra;
        copy(magic,8);copy(&count,4);copy(&extra,4);
        if(std::memcmp(magic,"UCL444V1",8)||count>2000000)throw std::runtime_error("Wrong UCL444V1 header");
        active.put(low);active.put(high);
        std::vector<Vertex> v;
        std::vector<Transform> xf;
        std::vector<uint32_t> idx;
        std::vector<V> wp;
        for(uint32_t mesh=0;mesh<count;mesh++){
            Mesh h;copy(&h,sizeof(h));
            if(h.nv>7500000||h.ni>36000000||h.n>1000000||h.ni%3)throw std::runtime_error("Bad mesh size");
            unsigned material=unsigned(h.finish[3]+.5f);
            // Class 14 is transmissive glass. Class 2 is rendered as an opaque
            // mirrored façade. Thin vegetation and light panels transmit light.
            bool transparent=material==3||material==4||material==5||material==8||
                             material==12||material==14||material==17||material==21;
            size_t pad=(16-size_t(h.ni)*4%16)%16;
            if(transparent){
                file.seekg(size_t(h.nv)*16+size_t(h.n)*64+size_t(h.ni)*4+pad,std::ios::cur);
                continue;
            }
            v.resize(h.nv);xf.resize(h.n);idx.resize(h.ni);wp.resize(h.nv);
            copy(v.data(),16*h.nv);copy(xf.data(),64*h.n);copy(idx.data(),4*h.ni);
            if(pad)file.seekg(pad,std::ios::cur);
            for(auto i:idx)if(i>=v.size())throw std::runtime_error("Out-of-bounds triangle");
            for(const auto& transform:xf){
                Box hull;
                for(size_t i=0;i<v.size();i++)hull.put(wp[i]=position(transform,v[i].p));
                V d=hull.hi-hull.lo;
                if(dot(d,d)<1.24f||!hull.overlaps(active))continue;
                for(size_t k=0;k<idx.size();k+=3)add(wp[idx[k]],wp[idx[k+1]],wp[idx[k+2]]);
            }
        }
        if(!faces.empty())split(0,uint32_t(faces.size()));
    }
};
} // namespace lamp3_cpu

extern "C" void* lamp3Open(const char* path,const float* bounds,uint64_t* count){
    try{
        auto walls=std::make_unique<lamp3_cpu::Walls>();
        walls->parse(path,{bounds[0],bounds[1],bounds[2]},{bounds[3],bounds[4],bounds[5]});
        *count=walls->faces.size();return walls.release();
    }catch(const std::exception& e){std::fprintf(stderr,"Lamp occlusion: %s\n",e.what());return nullptr;}
}
extern "C" void lamp3Close(void* ref){delete static_cast<lamp3_cpu::Walls*>(ref);}
extern "C" void lamp3Trace(void* ref,const float* setup,const float* offsets,float* values,size_t n){
    using namespace lamp3_cpu;
    auto* walls=static_cast<Walls*>(ref);
    if(!walls||walls->tree.empty())return;
    V source={setup[0],setup[1],setup[2]},u={setup[3],setup[4],setup[5]},v={setup[6],setup[7],setup[8]};
    float scatter=setup[9];
    for(size_t i=0;i<n;i++)if(values[i]>.00002f){
        V q=source+V{offsets[3*i],offsets[3*i+1],offsets[3*i+2]};
        float blocked=walls->occluded(Ray(source,q))?.5f:0.f;
        // Paired, deterministic samples from either half of the emitter.
        for(float sign:{-1.f,1.f}){
            V origin=source+u*sign+v*(sign*.61f);
            if(walls->occluded(Ray(origin,q)))blocked+=.25f;
        }
        values[i]*=1.f-(1.f-scatter)*blocked;
    }
}
#else

// Include after the Metal renderer has declared B, Pass, gpu and Foundation.
// Fragment buffers 8–10 are independent of the mesh, camera and shadow inputs.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <stdexcept>
#include <string>

namespace ucl_lamps {
struct Header {
    char code[8];
    uint32_t x,y,z,bricks,emitters,revision;
    simd_float4 origin,inverse;
};
struct Grid {
    simd_float4 origin,inverse;          // .w = compressed energy range, padding
    simd_uint4 dims;                     // brick dimensions and allocated count
    simd_float4 settings;                // gain, mode, fade start and fade end
};
static_assert(sizeof(Grid)==64&&sizeof(Header)==64);
} // namespace ucl_lamps

class Lamps3 {
    B table_=nil,nodes_=nil;
    id<MTLTexture> detail_=nil;
    bool fine_=false;
    float contrast_=1.f;
    bool localVolume(std::string folder){
        NSString* file=[NSString stringWithUTF8String:(folder+"interiors.ucl").c_str()];
        NSData* voxels=[NSData dataWithContentsOfFile:file options:NSDataReadingMappedIfSafe error:nullptr];
        if(voxels && voxels.length!=224ull*160*390*2 && voxels.length!=224ull*160*740*2
#if UCL_VENUES_16
           && voxels.length!=224ull*160*2046*2
#endif
        )return false;
        const NSUInteger layers=voxels.length/(224ull*160*2);
        fine_=voxels!=nil;
        MTLTextureDescriptor* d=[MTLTextureDescriptor new];
        d.textureType=MTLTextureType3D;d.pixelFormat=MTLPixelFormatRG8Unorm;
        d.width=fine_?224:1;d.height=fine_?160:1;d.depth=fine_?layers:1;
        d.storageMode=MTLStorageModeShared;d.usage=MTLTextureUsageShaderRead;
        detail_=[gpu newTextureWithDescriptor:d];if(!detail_)return false;
        uint16_t empty=0;
        [detail_ replaceRegion:MTLRegionMake3D(0,0,0,d.width,d.height,d.depth) mipmapLevel:0 slice:0
                     withBytes:(fine_?voxels.bytes:&empty) bytesPerRow:d.width*2 bytesPerImage:d.width*d.height*2];
        detail_.label=@"Thresholds / diffuse transfer";
        if(fine_)fprintf(stderr,"Thresholds • %.2f MiB • %d local volumes, %d reflections\n",double(voxels.length)/1048576.,layers>740?14:layers>390?9:3,layers>740?103:layers>390?57:19);
        return true;
    }
    ucl_lamps::Grid grid_{};
    int mode_=1;
    float scale_=1.f;
    size_t emitters_=0;

    void reset(){
        nodes_=nil;table_=nil;grid_={};emitters_=0;detail_=nil;fine_=false;
    }
    bool read(NSData *bytes) {
        using namespace ucl_lamps;
        auto size=bytes.length;
        if(size<sizeof(Header))return false;
        Header h{};
        auto ptr=static_cast<const uint8_t*>(bytes.bytes);
        std::memcpy(&h,ptr,sizeof(h));
        if(std::memcmp(h.code,"UCLLUX03",8)||h.revision!=1||!h.x||!h.y||!h.z||
           h.x>16384||h.y>16384||h.z>2048||h.bricks>500000||!h.bricks)return false;
        for(int i=0;i<3;i++)
            if(!std::isfinite(h.origin[i])||!(h.inverse[i]>.1f&&h.inverse[i]<3.f))return false;
        if(!(h.origin.w>.5f&&h.origin.w<8.f))return false;
        size_t n=size_t(h.x)*h.y*h.z;
        size_t a=4*n,b=size_t(h.bricks)*125*16;
        if(n>32000000||sizeof(h)+a+b!=size)return false;
        ptr+=sizeof(h);
        for(size_t i=0;i<n;i++){
            uint32_t id;
            std::memcpy(&id,ptr+4*i,4);
            if(id>h.bricks)return false;
        }
        table_=[gpu newBufferWithBytes:ptr length:a options:MTLResourceStorageModeShared];
        nodes_=[gpu newBufferWithBytes:ptr+a length:b options:MTLResourceStorageModeShared];
        if(!table_||!nodes_){reset();return false;}
        grid_.dims={h.x,h.y,h.z,h.bricks};
        grid_.origin=h.origin;grid_.inverse=h.inverse;
        emitters_=h.emitters;
        return true;
    }
public:
    // folder can be a project's mounted data directory or a custom test path.
    bool load(std::string folder){
        reset();
        if(!folder.empty()&&folder.back()!='/')folder+='/';
        if(!localVolume(folder))return false;
        std::string path=folder+"lamps3.ucl";
        auto bytes=[NSData dataWithContentsOfFile:[NSString stringWithUTF8String:path.c_str()]
                                          options:NSDataReadingMappedIfSafe error:nullptr];
        if(!bytes||!read(bytes)){
            if(bytes&&bytes.length>sizeof(ucl_lamps::Header))
                fprintf(stderr,"Lamps • no valid illuminated bricks, local light disabled\n");
            reset();return false;
        }
        fprintf(stderr,"Lamps • %zu sources, %u bricks, %.2f MiB\n",
                emitters_,grid_.dims.w,double(bytes.length)/1048576.);
        return true;
    }
    void localContrast(float amount){contrast_=std::clamp(amount,0.f,1.35f);}
    size_t count()const{return emitters_;}
    bool ready()const{return bool(table_)&&bool(nodes_);}
    // -1 off, 0 tetrahedral, 1 trilinear diffuse, 2 trilinear with highlights.
    void quality(int preset){mode_=std::clamp(preset,-1,2);}
    int quality()const{return mode_;}
    void gain(float factor){scale_=std::isfinite(factor)?std::clamp(factor,0.f,4.f):1.f;}
    float gain()const{return scale_;}
    void bind(Pass p,bool mirror=false)const{
        if(!p)return;
        auto data=grid_;
        const int q=mirror?std::min(mode_,0):mode_;
        data.settings={scale_,float(q),q==0?40.f:q==1?73.f:124.f,q==0?72.f:q==1?146.f:235.f};
        if(q<0||!ready()||scale_<=0.f){
            // A no-data scene must still bind both resources on Metal.
            data.dims={};
            const simd_uint4 blank={};
            [p setFragmentBytes:&blank length:sizeof(blank) atIndex:8];
            [p setFragmentBytes:&blank length:sizeof(blank) atIndex:9];
        } else {
            [p setFragmentBuffer:table_ offset:0 atIndex:8];
            [p setFragmentBuffer:nodes_ offset:0 atIndex:9];
        }
        [p setFragmentTexture:detail_ atIndex:7];
        data.inverse.w=(fine_&&q>0)?contrast_:0.f;
        [p setFragmentBytes:&data length:sizeof(data) atIndex:10];
    }
};

#endif // UCL_LAMPS_BAKE
