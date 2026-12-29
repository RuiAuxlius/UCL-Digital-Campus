#pragma once
// The London fleet. Include in the same translation unit as motion.mm.
// Passes mirror the building renderer. No command encoder is ended here.
#include <vector>
#include <array>
#include <algorithm>
#include <stdexcept>
#include <cmath>
#include <cstring>
#include <cstdint>

namespace ucl_traffic {
using F3=simd_float3;
using F4=simd_float4;
using Matrix=simd_float4x4;
struct Header { char magic[8];uint32_t meshes,materials,count,wheel,clock,revision; };
struct Model {char name[64];uint32_t nv,ni,windows,kind;F4 bounds;};
struct Movement {uint32_t model,id,road,keys;float radius,back,front,track,half,lane,drift,base;};
struct Key {float frame,x,y,z,yaw,pitch,spin,pad;};
struct Signal {F4 lamps,pedestrian;};
struct Pose {F4 origin,i,j,k;};
struct Route {Movement info;std::vector<Key> path;};
struct Mesh {Model info;B v=nil,ix=nil;};
struct Item {unsigned model;Pose pose;F3 center;float radius;};
struct Mark {F4 centre,dx,dy;};
struct Vessel {Pose body;std::array<Pose,4> rims;float alpha;};
static_assert(sizeof(Header)==32&&sizeof(Model)==96&&sizeof(Movement)==48);
static_assert(sizeof(Pose)==64&&sizeof(Key)==32&&sizeof(Signal)==32);
static inline void require(bool ok,const char* message){if(!ok)throw std::runtime_error(message);}
struct Read {
    const uint8_t *data;
    size_t bytes,at=0;
    const void* pull(size_t n){
        require(at<=bytes&&n<=bytes-at,"truncated traffic3.ucl");
        auto start=data+at;at+=n;
        return start;
    }
    template<typename R>R record(){R r;std::memcpy(&r,pull(sizeof(R)),sizeof(R));return r;}
    template<typename R>void records(std::vector<R>& dst,size_t count){
        const void* p=pull(count*sizeof(R));
        dst.resize(count);std::memcpy(dst.data(),p,count*sizeof(R));
    }
    B upload(size_t n){
        auto buf=[gpu newBufferWithBytes:pull(n) length:n options:MTLResourceStorageModeShared];
        require(buf!=nil,"vehicle memory");return buf;
    }
};
static inline P pipe(NSString* vs,NSString* fs,bool mirror=false,bool transparent=false) {
    auto d=[MTLRenderPipelineDescriptor new];
    d.vertexFunction=[lib newFunctionWithName:vs];
    require(d.vertexFunction!=nil,"traffic vertex program");
    if(fs){
        d.fragmentFunction=[lib newFunctionWithName:fs];
        require(d.fragmentFunction!=nil,"traffic pixel program");
        auto c=d.colorAttachments[0];
        c.pixelFormat=RGB;
        if(!mirror)d.colorAttachments[1].pixelFormat=RGB;
        if(transparent){
            c.blendingEnabled=YES;c.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;
            c.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
            c.writeMask=MTLColorWriteMaskRed|MTLColorWriteMaskGreen|MTLColorWriteMaskBlue;
            if(!mirror)d.colorAttachments[1].writeMask=MTLColorWriteMaskNone;
        }
    }
    d.depthAttachmentPixelFormat=DEP;
    NSError* error=nil;
    auto program=[gpu newRenderPipelineStateWithDescriptor:d error:&error];
    if(!program)throw std::runtime_error(error.localizedDescription.UTF8String?:"traffic pipe");
    return program;
}
static inline D depthState(bool shadow,bool write) {
    auto d=[MTLDepthStencilDescriptor new];d.depthWriteEnabled=write;
    d.depthCompareFunction=shadow?MTLCompareFunctionLess:MTLCompareFunctionGreater;
    return [gpu newDepthStencilStateWithDescriptor:d];
}
struct Frustum {
    F4 plane[6];
    explicit Frustum(Matrix vp) {
        auto r=simd_transpose(vp);
        for(int j=0;j<2;++j){
            plane[2*j]=r.columns[3]-r.columns[j];
            plane[2*j+1]=r.columns[3]+r.columns[j];
        }
        plane[4]=r.columns[2];plane[5]=r.columns[3]-r.columns[2];
        for(auto& p:plane)p/=std::max(1.e-9f,simd_length(p.xyz));
    }
    bool sees(F3 centre,float radius)const{
        F4 p=simd_make_float4(centre,1.f);
        for(auto q:plane)if(simd_dot(q,p)<-radius)return false;
        return true;
    }
};
static inline float fade(float d,float reach){
    float s=std::clamp(d/reach,0.f,1.f);return s*s*(3.f-2.f*s);
}
static inline F3 position(const Pose& p,F3 v){
    return p.origin.xyz+v.x*p.i.xyz+v.y*p.j.xyz+v.z*p.k.xyz;
}
static inline Vessel evaluate(const Route& route,double frame,bool live) {
    const auto& m=route.info;
    const auto& keys=route.path;
    const double loop=keys.back().frame-1.;
    const double time=std::max(0.,frame-1.);
    const double rounds=live?std::floor(time/loop):0.;
    float f=float(1.+(live?std::fmod(time,loop):std::min(time,1440.)));
    auto p=std::upper_bound(keys.begin(),keys.end(),f,[](float t,const Key& k){return t<k.frame;});
    const auto& a=p[-1];
    const auto& b=p==keys.end()?a:*p;
    float t=b.frame>a.frame?(f-a.frame)/(b.frame-a.frame):0.f;
    // Never interpolate a body across a wrap at the distant road boundary.
    if(std::abs(a.x-b.x)>100.f||std::abs(a.y-b.y)>100.f)t=(t>.5f?1.f:0.f);
    F3 x={a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t};
    float opacity=1.f;
    if(live){
        if(m.road==0)opacity=fade(std::min(x.x+154.f,614.f-x.x)-1.f,2.5f);
        if(m.road==1)opacity=fade(std::min(x.y+207.f,120.f-x.y)-1.f,6.4f);
        if(m.road==2)opacity=fade(std::min(x.y+226.f,120.f-x.y)-1.f,2.8f);
    }
    float yaw=a.yaw+(b.yaw-a.yaw)*t;
    float tilt=a.pitch+(b.pitch-a.pitch)*t;
    double roll=a.spin+(b.spin-a.spin)*double(t);
    roll=std::remainder(roll+rounds*(keys.back().spin-keys.front().spin),2.*M_PI);
    float sy=std::sin(yaw),cy=std::cos(yaw),sp=std::sin(tilt),cp=std::cos(tilt);
    F3 i={cy*cp,sy*cp,-sp},j={-sy,cy,0},k={cy*sp,sy*sp,cp};
    Vessel v{};
    v.alpha=opacity;
    v.body={simd_make_float4(x,opacity),simd_make_float4(i,m.half>5.f?3.f:0.f),simd_make_float4(j,0.f),simd_make_float4(k,x.z)};
    float sr=std::sin(roll),cr=std::cos(roll);
    // Parent Rz(yaw) Ry(tilt); children Rz(side) Ry(side*roll).
    for(int u=0;u<4;u++){
        const float side=(u&1)?1.f:-1.f,axle=u<2?m.back:m.front;
        F3 centre=x+i*axle+j*side*m.track+k*m.radius;
        F3 I=(i*cr-k*sr)*(m.radius*side),J=j*(m.radius*side),K=(i*sr+k*cr)*m.radius;
        v.rims[u]={simd_make_float4(centre,opacity),simd_make_float4(I,1.f),
                   simd_make_float4(J,0.f),simd_make_float4(K,x.z)};
    }
    return v;
}
} // namespace ucl_traffic

class Traffic3 {
    using Pose=ucl_traffic::Pose;
    using Mark=ucl_traffic::Mark;
    using Item=ucl_traffic::Item;
    using Mesh=ucl_traffic::Mesh;
    using Route=ucl_traffic::Route;
    using F3=ucl_traffic::F3;
    using F4=ucl_traffic::F4;
    std::vector<Mesh> models_;
    std::vector<Route> routes_;
    std::vector<ucl_traffic::Signal> lamps_;
    std::vector<ucl_traffic::Vessel> poses_;
    std::vector<std::vector<Pose>> visible_;
    std::vector<Mark> marks_;
    unsigned wheel_=0;
    P standard_=nil,mirror_=nil,depth_=nil,window_=nil,windowMirror_=nil,patch_=nil;
    D mainZ_=nil,sunZ_=nil,thinZ_=nil;
    T sky_=nil;
    B palette_=nil;
    bool live_=false,ready_=false;
    ucl_traffic::Signal state_{};
    void decode(NSData* data){
        using namespace ucl_traffic;
        Read r{static_cast<const uint8_t*>(data.bytes),data.length};
        auto h=r.record<Header>();
        require(!std::memcmp(h.magic,"UCLTRF03",8)&&h.revision==1,"traffic archive version");
        require(h.count<4096&&h.wheel<h.meshes&&h.meshes<256&&h.materials<=256&&h.clock>1441&&h.clock<100000,"traffic header");
        palette_=r.upload(h.materials*48);
        r.records(lamps_,h.clock);
        wheel_=h.wheel;
        for(unsigned i=0;i<h.meshes;++i){
            Mesh m;
            auto& info=m.info;
            info=r.record<Model>();
            require(info.nv&&info.nv<4000000&&info.ni&&info.ni<6000000&&info.windows<6000000,"vehicle size");
            m.v=r.upload(size_t(info.nv)*16);
            m.ix=r.upload(size_t(info.ni+info.windows)*4);
            models_.push_back(std::move(m));
        }
        require(models_.back().info.kind==2&&models_[wheel_].info.kind==1,"missing traffic geometry");
        visible_.resize(models_.size());
        for(unsigned i=0;i<h.count;i++){
            Route route;
            auto& m=route.info;
            m=r.record<Movement>();
            require(m.model<h.meshes&&m.road<3&&m.keys>=2&&m.keys<80000,"vehicle path header");
            r.records(route.path,m.keys);
            require(route.path.front().frame==1&&route.path.back().frame>1441,"bad driving period");
            for(size_t j=1;j<route.path.size();j++)
                require(route.path[j].frame>route.path[j-1].frame,"unsorted vehicle keys");
            routes_.push_back(std::move(route));
        }
        require(r.at==data.length,"unexpected traffic bytes");
        standard_=ucl_traffic::pipe(@"trafficVertex",@"trafficSolid");
        mirror_=ucl_traffic::pipe(@"trafficVertex",@"trafficMirror",true);
        depth_=ucl_traffic::pipe(@"trafficDepth",nil);
        window_=ucl_traffic::pipe(@"trafficVertex",@"trafficGlass",false,true);
        windowMirror_=ucl_traffic::pipe(@"trafficVertex",@"trafficGlass",true,true);
        patch_=ucl_traffic::pipe(@"trafficPatch",@"trafficContact",false,true);
        mainZ_=depthState(false,true);sunZ_=depthState(true,true);thinZ_=depthState(false,false);
        poses_.resize(h.count);
        ready_=true;
        fprintf(stderr,"Traffic • %u vehicles, %u shared meshes, 5 animated signal aspects\n",h.count,h.meshes);
    }
    void footprint(const ucl_traffic::Movement& m,const ucl_traffic::Vessel& v,const F3& eye){
        const Pose& b=v.body;
        F3 delta=eye-b.origin.xyz;
        float range=simd_length(delta);
        if(range>109.f||delta.z<-.05f)return;
        const float soft=v.alpha*ucl_traffic::fade(109.f-range,37.f);
        F3 ground=b.origin.xyz+b.k.xyz*.018f;
        marks_.push_back({simd_make_float4(ground,soft*.51f),simd_make_float4(b.i.xyz*(m.half*1.17f),0.f),
                           simd_make_float4(b.j.xyz*(m.track*1.65f),0.f)});
        for(const auto& wheel:v.rims){
            F3 spot=wheel.origin.xyz-b.k.xyz*(m.radius-.017f);
            marks_.push_back({simd_make_float4(spot,soft*.63f),simd_make_float4(b.i.xyz*.376f,0.f),
                               simd_make_float4(b.j.xyz*.168f,0.f)});
        }
        // The local fall of the pitch follows the carriageway through the
        // underpass. Each headlamp makes a small patch confined to that plane.
        for(float side:{-1.f,1.f}){
            F3 spot=ground+b.i.xyz*(m.half+1.32f)+b.j.xyz*(side*m.track*.71f);
            marks_.push_back({simd_make_float4(spot,soft),simd_make_float4(b.i.xyz*1.984f,1.f),
                               simd_make_float4(b.j.xyz*.79f,0.f)});
        }
    }
    void batch(Pass p,bool glass){
        for(size_t m=0;m<models_.size();m++){
            auto& rows=visible_[m];
            auto& mesh=models_[m];
            unsigned count=glass?mesh.info.windows:mesh.info.ni;
            if(rows.empty()||!count)continue;
            [p setVertexBuffer:mesh.v offset:0 atIndex:0];
            for(size_t j=0;j<rows.size();j+=60){
                size_t n=std::min(size_t(60),rows.size()-j);
                [p setVertexBytes:rows.data()+j length:n*sizeof(Pose) atIndex:1];
                [p drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:count indexType:MTLIndexTypeUInt32
                    indexBuffer:mesh.ix indexBufferOffset:glass?mesh.info.ni*4:0 instanceCount:n];
            }
        }
    }
public:
    void load(std::string folder){
        T saved=sky_;bool live=live_;
        *this=Traffic3{};sky_=saved;live_=live;
        if(!folder.empty()&&folder.back()!='/')folder+='/';
        auto path=folder+"traffic3.ucl";
        auto data=[NSData dataWithContentsOfFile:[NSString stringWithUTF8String:path.c_str()]
                                       options:NSDataReadingMappedIfSafe error:nullptr];
        if(!data)return;
        try{decode(data);}
        catch(const std::exception& problem){
            fprintf(stderr,"Traffic disabled: %s\n",problem.what());*this=Traffic3{};
        }
    }
    void environment(T env){sky_=env;}
    void continuous(bool enabled){live_=enabled;}
    size_t count()const{return ready_?routes_.size():0;}
    void at(const U& u,float frame){
        if(!ready_)return;
        if(!std::isfinite(frame))frame=1;
        double f=std::max(1.f,frame);
        double t=live_?std::fmod(f-1.,double(lamps_.size()-1)):std::min(f-1.,1440.);
        auto a=size_t(t);
        const auto& curr=lamps_[a];const auto& next=lamps_[a+1];float mix=float(t-a);
        state_.lamps=curr.lamps+(next.lamps-curr.lamps)*mix;
        state_.pedestrian=curr.pedestrian+(next.pedestrian-curr.pedestrian)*mix;
        state_.pedestrian.w=sky_?1.f:0.f;
        for(size_t k=0;k<routes_.size();++k)poses_[k]=ucl_traffic::evaluate(routes_[k],f,live_);
    }
    void draw(Pass p,const U& u,T sh,bool depth){
        if(!ready_)return;
        const bool mirror=!depth&&u.image.z>.5f;
        ucl_traffic::Frustum clip(depth?u.shadow:u.cam.vp);
        for(auto& batch:visible_)batch.clear();
        marks_.clear();
        auto active=[&](F3 p,float r){
            if(mirror)p.z=.015f-p.z;
            return clip.sees(p,r);
        };
        for(size_t j=0;j<routes_.size();++j){
            const auto& v=poses_[j];
            if(v.alpha<.003f)continue;
            const auto& m=routes_[j].info;
            const auto& obj=models_[m.model];
            F3 center=ucl_traffic::position(v.body,obj.info.bounds.xyz);
            if(!active(center,obj.info.bounds.w+.13f))continue;
            visible_[m.model].push_back(v.body);
            for(const auto& tyre:v.rims)visible_[wheel_].push_back(tyre);
            if(!depth&&!mirror)footprint(m,v,u.cam.eye.xyz);
        }
        F4 b=models_.back().info.bounds;
        if(active(b.xyz,b.w))visible_.back().push_back({{0,0,0,1},{1,0,0,2},{0,1,0,0},{0,0,1,0}});
        [p setCullMode:MTLCullModeNone];
        [p setRenderPipelineState:depth?depth_:(mirror?mirror_:standard_)];
        [p setDepthStencilState:depth?sunZ_:mainZ_];
        [p setVertexBytes:&u length:sizeof(U) atIndex:2];
        if(!depth){
            [p setFragmentBuffer:palette_ offset:0 atIndex:0];
            [p setFragmentBytes:&state_ length:sizeof(state_) atIndex:1];
            [p setFragmentBytes:&u length:sizeof(U) atIndex:2];
            [p setFragmentTexture:sh atIndex:0];[p setFragmentTexture:sky_ atIndex:1];
        }
        batch(p,false);
        if(!depth){
            [p setDepthStencilState:thinZ_];
            if(!marks_.empty()){
                [p setRenderPipelineState:patch_];
                for(size_t j=0;j<marks_.size();j+=80){
                    size_t n=std::min(size_t(80),marks_.size()-j);
                    [p setVertexBytes:marks_.data()+j length:n*sizeof(Mark) atIndex:0];
                    [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:6 instanceCount:n];
                }
            }
            [p setRenderPipelineState:mirror?windowMirror_:window_];
            batch(p,true);
            [p setDepthStencilState:mainZ_];
        }
    }
#ifdef UCL_TRAFFIC3_TEST
    const auto& poses()const{return poses_;}
    const auto& roads()const{return routes_;}
    const auto& lamps()const{return state_;}
#endif
};

