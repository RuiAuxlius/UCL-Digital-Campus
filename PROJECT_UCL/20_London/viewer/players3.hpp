#pragma once
// London cast for the native Metal renderer. Include AFTER motion.mm.
// All dynamic arrays are local or read-only by the time a command buffer is
// submitted. No mutable ring buffer, staging fence, or per-person texture copy.
#import <ImageIO/ImageIO.h>
#include <array>
#include <stdexcept>
#include <limits>
#include <cstdint>
#include <algorithm>

namespace ucl_people {
using F4=simd_float4;
using F3=simd_float3;
using M4=simd_float4x4;
struct Header {
    char magic[8];
    uint32_t nm,nt,ng,na,bytes,reserved;
    unsigned char code[32];
};
struct Model {
    char name[16];
    uint32_t nv,ni[3],nj,nf,kind,reserved;
    float period,height,radius,pad;
};
struct Actor {
    uint32_t model,kind,n,wrap;
    float tint[3],scale,start,period,reserved[2];
};
struct Key {
    float frame,x,y,z,a;
    F4 sample()const{return {x,y,z,a};}
};
struct Joint { F4 q,d; };
struct Foot {F4 point[3];};
struct Pose {
    F4 root;               // world XYZ, uniform scale
    F4 axis;               // cos and sin of heading, contact height, role
    F4 tint;
    Joint joints[20];      // 14 anatomical + 6 mechanical transforms
    F4 room,source;        // integrated local light and mean incident direction
};
struct Patch { F4 centre,axes; };
struct Mesh {
    Model info{};
    B vertices=nil,indices=nil;
    size_t offsets[3]={};
    std::vector<Joint> track;
    std::vector<Foot> feet;
};
struct Motion {Actor actor;std::vector<Key> path;};
struct Figure {uint32_t model;Pose pose;Foot feet;F3 bounds;float radius;};
struct Window {
    // clip inequalities in world units, for a conservative sphere test
    F4 planes[6];
    explicit Window(M4 vp) {
        auto r=simd_transpose(vp);
        planes[0]=r.columns[3]+r.columns[0];planes[1]=r.columns[3]-r.columns[0];
        planes[2]=r.columns[3]+r.columns[1];planes[3]=r.columns[3]-r.columns[1];
        planes[4]=r.columns[2];planes[5]=r.columns[3]-r.columns[2];
        for(auto& p:planes) {
            float n=simd_length(p.xyz);
            if(n>1.e-12f)p/=n;
        }
    }
    bool sees(F3 v,float r)const{
        F4 p=simd_make_float4(v,1.f);
        for(auto e:planes)if(simd_dot(e,p)<-r)return false;
        return true;
    }
};
static_assert(sizeof(Header)==64&&sizeof(Model)==64&&sizeof(Actor)==48&&sizeof(Key)==20);
static_assert(sizeof(Pose)==720&&sizeof(Joint)==32&&sizeof(Patch)==32);
static inline void check(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}

struct Cursor {
    const uint8_t* data;
    size_t bytes,pos=0;
    const void* take(size_t size){
        check(pos<=bytes&&size<=bytes-pos,"truncated players3.ucl");
        auto p=data+pos;pos+=size;return p;
    }
    template<class R> R one(){R item;std::memcpy(&item,take(sizeof(R)),sizeof(R));return item;}
    template<class R> void into(std::vector<R>& dst,size_t n){
        const void* source=take(n*sizeof(R));
        dst.resize(n);
        std::memcpy(dst.data(),source,n*sizeof(R));
    }
    void align(){take((16-pos%16)%16);}
};

static inline P makePipeline(NSString *vertex,NSString *pixel,bool mirror,bool contact=false) {
    auto desc=[MTLRenderPipelineDescriptor new];
    desc.vertexFunction=[lib newFunctionWithName:vertex];
    check(desc.vertexFunction!=nil,"missing cast vertex function");
    if(pixel) {
        desc.fragmentFunction=[lib newFunctionWithName:pixel];
        check(desc.fragmentFunction!=nil,"missing cast fragment function");
        auto a=desc.colorAttachments[0];
        a.pixelFormat=RGB;
        if(!mirror)desc.colorAttachments[1].pixelFormat=RGB;
        if(contact){
            a.blendingEnabled=YES;
            a.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;
            a.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
            a.writeMask=MTLColorWriteMaskRed|MTLColorWriteMaskGreen|MTLColorWriteMaskBlue;
            desc.colorAttachments[1].writeMask=MTLColorWriteMaskNone;
        }
    }
    desc.depthAttachmentPixelFormat=DEP;
    NSError* err=nil;
    auto ps=[gpu newRenderPipelineStateWithDescriptor:desc error:&err];
    if(!ps)throw std::runtime_error(err.localizedDescription.UTF8String?:"cast pipeline unavailable");
    return ps;
}
static inline D makeDepth(bool sun,bool writes){
    auto desc=[MTLDepthStencilDescriptor new];
    desc.depthCompareFunction=sun ? MTLCompareFunctionLess : MTLCompareFunctionGreater;
    desc.depthWriteEnabled=writes;
    return [gpu newDepthStencilStateWithDescriptor:desc];
}
static inline T decode(Cursor& in,unsigned count,int side){
    auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm_sRGB
                   width:side height:side mipmapped:YES];
    desc.textureType=MTLTextureType2DArray;
    desc.arrayLength=count;desc.usage=MTLTextureUsageShaderRead;
    desc.storageMode=MTLStorageModeShared;
    auto map=[gpu newTextureWithDescriptor:desc];
    check(map!=nil,"outfit texture allocation failed");
    std::vector<uint8_t> rgba((size_t)side*side*4);
    for(unsigned j=0;j<count;j++)@autoreleasepool {
        const auto n=in.one<uint32_t>();
        check(n>100&&n<=16000000,"cast texture size");
        auto raw=[NSData dataWithBytesNoCopy:(void*)in.take(n) length:n freeWhenDone:NO];in.align();
        CGImageSourceRef source=CGImageSourceCreateWithData((__bridge CFDataRef)raw,nullptr);
        check(source!=nullptr,"cast JPEG");
        NSDictionary* hints=@{(__bridge NSString*)kCGImageSourceThumbnailMaxPixelSize:@(side),
                              (__bridge NSString*)kCGImageSourceCreateThumbnailFromImageAlways:@YES};
        CGImageRef im=CGImageSourceCreateThumbnailAtIndex(source,0,(__bridge CFDictionaryRef)hints);
        CFRelease(source);
        check(im!=nullptr,"decode outfit");
        auto space=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
        auto ctx=CGBitmapContextCreate(rgba.data(),side,side,8,side*4,space,
                            CGBitmapInfo(kCGImageAlphaPremultipliedLast)|kCGBitmapByteOrder32Big);
        CGColorSpaceRelease(space);
        if(!ctx){CGImageRelease(im);throw std::runtime_error("outfit CGContext");}
        CGContextSetInterpolationQuality(ctx,kCGInterpolationHigh);
        CGContextDrawImage(ctx,CGRectMake(0,0,side,side),im);
        CGContextRelease(ctx);CGImageRelease(im);
        [map replaceRegion:MTLRegionMake2D(0,0,side,side) mipmapLevel:0 slice:j
                  withBytes:rgba.data() bytesPerRow:side*4 bytesPerImage:rgba.size()];
    }
    auto queue=[gpu newCommandQueue];auto cb=[queue commandBuffer];
    auto blit=[cb blitCommandEncoder];
    [blit generateMipmapsForTexture:map];[blit endEncoding];[cb commit];[cb waitUntilCompleted];
    check(cb.status==MTLCommandBufferStatusCompleted,"outfit mipmap");
    return map;
}

static inline F4 root(const Motion& motion,double frame) {
    const auto& a=motion.actor;
    const auto& path=motion.path;
    if(a.n==1)return path.front().sample();
    double t=std::max(0.,frame-1.);
    if(a.wrap)t=std::fmod(t,double(a.wrap));
    if(t>=path.back().frame)return path.back().sample();
    auto k=std::upper_bound(path.begin(),path.end(),float(t),[](float t,const Key& k){return t<k.frame;});
    if(k==path.end())return path.back().sample();
    const auto& prior=*(k-1);
    float f=float(t-prior.frame)/(k->frame-prior.frame);
    return prior.sample()+(k->sample()-prior.sample())*f;
}
static inline double phase(const Actor& a,double frame) {
    if(a.kind==3)return std::clamp((frame-1.)/a.period,0.,1.);
    const double t=(frame-a.start)/a.period;
    return t-std::floor(t);
}
static inline void pose(Figure& f,const Mesh& m,const Motion& motion,double frame) {
    const Actor& a=motion.actor;
    F4 r=root(motion,frame);
    auto& p=f.pose;
    p.root={r.x,r.y,r.z,a.scale};
    p.axis={std::cos(r.w),std::sin(r.w),a.kind==2?-.4f:0.f,float(a.kind)};
    p.tint={a.tint[0],a.tint[1],a.tint[2],1};
    p.room={};p.source={};
    if(a.kind==2 && a.reserved[0]>0.f && a.reserved[0]<=16777215.f &&
       a.reserved[1]>0.f && a.reserved[1]<=16777215.f){
        auto colour=[](unsigned n){return F3{float(n&255),float((n>>8)&255),float(n>>16)}*(1.f/255.f);};
        p.room=simd_make_float4(colour(unsigned(a.reserved[0])),1.f);
        F3 incident=colour(unsigned(a.reserved[1]))*2.f-1.f;
        p.source=simd_make_float4(simd_normalize(incident),1.f);
    }
    f.model=a.model;f.bounds=r.xyz+F3{0,0,m.info.height*a.scale};f.radius=m.info.radius*a.scale;
    double t=phase(a,frame)*(m.info.nf-1);
    uint32_t i=std::min(uint32_t(t),m.info.nf-2);
    float s=float(t-i);
    const auto *from=m.track.data()+i*m.info.nj;
    const auto *to=from+m.info.nj;
    for(unsigned j=0;j<m.info.nj;++j){
        F4 q=from[j].q+(to[j].q-from[j].q)*s;
        F4 d=from[j].d+(to[j].d-from[j].d)*s;
        float inv=1.f/simd_length(q);
        p.joints[j]={q*inv,d*inv};
    }
    for(int j=0;j<3;++j)f.feet.point[j]=m.feet[i].point[j]+(m.feet[i+1].point[j]-m.feet[i].point[j])*s;
}
// Optional traffic3 companion. The first minute still uses the precise
// original footage. Only free exploration reads the authored continuation.
struct RideKey {float frame,x,y,z,yaw,clip,second,mix,distance,fade;};
struct Ride {uint32_t model=0;std::vector<RideKey> key;};
struct RideHeader {char magic[8];uint32_t count,period;};
struct RideIndex {uint32_t n,model,id,reserved;};
struct Cycling {
    std::vector<Ride> runs;
    uint32_t period=0;
    void load(NSData* data,size_t expected) {
        if(!data||!expected)return;
        Cursor reader{static_cast<const uint8_t*>(data.bytes),data.length};
        auto h=reader.one<RideHeader>();
        check(!std::memcmp(h.magic,"UCLBKE03",8)&&h.period>=1441&&h.count==expected,"cycling count");
        period=h.period;
        for(size_t j=0;j<expected;++j){
            auto row=reader.one<RideIndex>();
            check(row.n>2&&row.n<200000&&row.id==j&&row.model<3,"cycling record");
            Ride r;r.model=row.model;
            reader.into(r.key,row.n);
            check(r.key.front().frame==1&&r.key.back().frame==period+1,"cycling period");
            for(size_t k=1;k<r.key.size();k++)check(r.key[k].frame>r.key[k-1].frame,"unsorted cycling keys");
            runs.push_back(std::move(r));
        }
        check(reader.pos==reader.bytes,"extra cycling data");
    }
    static void combine(Figure& a,const Figure& b,float t,unsigned n){
        for(unsigned i=0;i<n;i++){
            auto& p=a.pose.joints[i];auto& q=b.pose.joints[i];
            float s=simd_dot(p.q,q.q)<0.f?-t:t;
            auto real=(1.f-t)*p.q+s*q.q;
            auto dual=(1.f-t)*p.d+s*q.d;
            float k=1.f/simd_length(real);
            p={real*k,dual*k};
        }
        for(int j=0;j<3;j++)a.feet.point[j]+=t*(b.feet.point[j]-a.feet.point[j]);
    }
    static void atClip(Figure& actor,const Mesh& mesh,const Motion& mo,float t,float other,float blend) {
        pose(actor,mesh,mo,t);
        if(blend>0.f){
            Figure next{};
            pose(next,mesh,mo,other);
            combine(actor,next,blend,mesh.info.nj);
        }
    }
    void at(size_t index,Figure& actor,const Mesh& mesh,const Motion& mo,double frame)const{
        if(frame<=1441.||index>=runs.size()){pose(actor,mesh,mo,frame);return;}
        auto& run=runs[index];
        if(mesh.info.nj!=20||mesh.info.name[6]!=char('0'+run.model)){
            pose(actor,mesh,mo,frame);return;
        }
        double turns=std::floor((frame-1.)/period);
        float time=float(std::fmod(frame-1.,double(period))+1.);
        const auto& seq=run.key;
        auto iter=std::upper_bound(seq.begin(),seq.end(),time,[](float t,const RideKey& k){return t<k.frame;});
        const auto& a=iter[-1];const auto& b=iter==seq.end()?a:*iter;
        float w=b.frame>a.frame?(time-a.frame)/(b.frame-a.frame):0.f;
        if(std::abs(b.x-a.x)>200.f)w=w<.5f?0.f:1.f;
        auto mix=[w](float x,float y){return x+w*(y-x);};
        if(std::abs(a.clip-b.clip)>30||std::abs(a.second-b.second)>30){
            Figure next{};
            atClip(actor,mesh,mo,a.clip,a.second,a.mix);
            atClip(next,mesh,mo,b.clip,b.second,b.mix);
            combine(actor,next,w,mesh.info.nj);
        } else {
            atClip(actor,mesh,mo,mix(a.clip,b.clip),mix(a.second,b.second),mix(a.mix,b.mix));
        }
        auto& p=actor.pose;
        float heading=mix(a.yaw,b.yaw);
        p.root={mix(a.x,b.x),mix(a.y,b.y),mix(a.z,b.z),1.f};
        p.axis={std::cos(heading),std::sin(heading),0,3};
        float opacity=std::clamp((mix(a.fade,b.fade)-.31f)/.69f,0.f,1.f);
        p.tint.w=opacity*opacity*(3.f-2.f*opacity);
        actor.bounds=p.root.xyz+F3{0,0,mesh.info.height};
        // Rehearsed mechanical joints are sorted by name after the 14 bones.
        // Keep each wheel phase continuous across both a stop and a clock wrap.
        double distance=mix(a.distance,b.distance)+turns*seq.back().distance;
        double angle=std::remainder(-.5*distance/.341,2.*M_PI);
        float c=std::cos(angle),s=std::sin(angle);
        for(int j:{16,18}){
            float y=j==16?.628f:-.428f,z=.341f;
            p.joints[j]={{s,0,0,c},{0,.5f*(y*c+z*s),.5f*(z*c-y*s),0}};
        }
    }
};
} // namespace ucl_people

class Walkers {
    using Mesh=ucl_people::Mesh;
    using Figure=ucl_people::Figure;
    using Pose=ucl_people::Pose;
    using Patch=ucl_people::Patch;
    using Motion=ucl_people::Motion;
    using F3=ucl_people::F3;
    using F4=ucl_people::F4;
    std::vector<Mesh> models_;
    std::vector<Motion> motions_;
    std::vector<Figure> figures_;
    std::vector<std::array<std::vector<const Figure*>,3>> groups_;
    std::vector<Patch> contact_;
    T albedo_=nil;
    B materials_=nil;
    P solid_=nil,mirror_=nil,sun_=nil,foot_=nil;
    D mainZ_=nil,sunZ_=nil,soleZ_=nil;
    ucl_people::Cycling cycles_;
    bool live_=false;
    bool loaded_=false;
    int quality_=1024;
    void configure(NSData* data) {
        using namespace ucl_people;
        Cursor reader{static_cast<const uint8_t*>(data.bytes),data.length};
        const auto h=reader.one<Header>();
        check(!std::memcmp(h.magic,"UCLPLY03",8),"cast version mismatch");
        check(h.nt&&h.nt<128&&h.ng&&h.ng<512&&h.nm&&h.nm<4096&&h.na<=10000,"cast counts");
        check(h.bytes<=data.length-sizeof(Header),"cast size");
        solid_=makePipeline(@"castVertex",@"castColour",false);
        mirror_=makePipeline(@"castVertex",@"castMirror",true);
        sun_=makePipeline(@"castDepth",nil,false);
        foot_=makePipeline(@"castStep",@"castAO",false,true);
        mainZ_=makeDepth(false,true);sunZ_=makeDepth(true,true);soleZ_=makeDepth(false,false);
        auto buffer=[&](size_t length)->B{
            auto b=[gpu newBufferWithBytes:reader.take(length) length:length options:MTLResourceStorageModeShared];
            check(b!=nil,"cast buffer allocation");
            return b;
        };
        materials_=buffer(h.nm*32);
        if(auto env=std::getenv("UCL_PLAYER_SIZE")){
            int q=std::atoi(env);if(q==512||q==1024||q==2048)quality_=q;
        }
        albedo_=decode(reader,h.nt,quality_);
        for(unsigned i=0;i<h.ng;++i) {
            Mesh m;
            auto& d=m.info;d=reader.one<Model>();
            check(d.nv>0&&d.nv<3000000&&d.nj&&d.nj<=20&&d.nf>=2&&d.nf<50000&&d.kind<4,
                  "cast rig header");
            m.vertices=buffer(size_t(d.nv)*32);
            size_t n=0;
            for(int j=0;j<3;++j){m.offsets[j]=n;n+=d.ni[j]*sizeof(uint32_t);}
            m.indices=buffer(n);
            reader.into(m.track,size_t(d.nf)*d.nj);
            reader.into(m.feet,d.nf);reader.align();
            models_.emplace_back(std::move(m));
        }
        check(reader.pos==sizeof(Header)+h.bytes,"cast bank size");
        groups_.resize(h.ng);
        for(unsigned i=0;i<h.na;++i) {
            Motion m;
            auto& a=m.actor;a=reader.one<Actor>();
            check(a.model<h.ng&&a.kind==models_[a.model].info.kind&&a.n&&a.n<500000&&
                  a.scale>.1f&&a.scale<5.f&&a.period>0.f&&a.period<100000.f,"cast motion header");
            reader.into(m.path,a.n);
            check(m.path.front().frame==0,"cast motion start");
            for(size_t j=1;j<m.path.size();j++)check(m.path[j].frame>m.path[j-1].frame,"cast motion keys");
            motions_.emplace_back(std::move(m));
        }
        check(reader.pos==reader.bytes,"unexpected trailing cast data");
        figures_.resize(h.na);
        loaded_=true;
        fprintf(stderr,"Cast • %u actors / %u shared rigs / %u × %d px UV scans\n",h.na,h.ng,h.nt,quality_);
    }
    void marks(const Figure& f,F3 eye,float distance) {
        const auto& a=f.pose.axis;
        if(a.w==2.f||eye.z<f.pose.root.z+.20f||distance>=70.f)return;
        auto r=f.pose.root;
        float fade=std::clamp((70.f-distance)*.044f,0.f,1.f);
        for(int i=0;i<3;i++){
            F4 sole=f.feet.point[i];
            if(sole.w<=0.f||sole.z>.135f)continue;
            float x=r.x+(a.x*sole.x-a.y*sole.y)*r.w;
            float y=r.y+(a.y*sole.x+a.x*sole.y)*r.w;
            float z=std::max(0.f,sole.z*r.w);
            float amount=f.pose.tint.w*fade*sole.w*std::exp(-z*27.f);
            bool tyre=(a.w==3.f&&i!=2);
            float halfWidth=(tyre?.072f:.108f)+z*.65f;
            float halfLength=(tyre?.143f:.181f)+z*.44f;
            contact_.push_back({{x,y,r.z+.011f,amount},{a.x,a.y,halfWidth*r.w,halfLength*r.w}});
        }
    }
public:
    void load(std::string folder) {
        bool playing=live_;*this=Walkers{};live_=playing;
        if(!folder.empty()&&folder.back()!='/')folder+='/';
        auto path=folder+"players3.ucl";
        NSData* data=[NSData dataWithContentsOfFile:[NSString stringWithUTF8String:path.c_str()]
                                    options:NSDataReadingMappedIfSafe error:nullptr];
        if(!data)return;
        try{
            configure(data);
            size_t n=std::count_if(motions_.begin(),motions_.end(),[](const Motion& m){return m.actor.kind==3;});
            if(n){
                auto lane=folder+"traffic3_bikes.ucl";
                auto block=[NSData dataWithContentsOfFile:[NSString stringWithUTF8String:lane.c_str()]
                                                  options:NSDataReadingMappedIfSafe error:nullptr];
                try{cycles_.load(block,n);}
                catch(const std::exception& e){fprintf(stderr,"Continuing cycle path disabled: %s\n",e.what());cycles_={};}
            }
        }
        catch(const std::exception& e){
            fprintf(stderr,"Cast skipped: %s\n",e.what());*this=Walkers{};
        }
    }
    void continuous(bool enabled){live_=enabled;}
    size_t count()const{return loaded_?motions_.size():0;}
    void at(const U& u,float frame) {
        if(!loaded_)return;
        if(!std::isfinite(frame))frame=1;
        size_t nextBike=0;
        for(size_t j=0;j<motions_.size();j++){
            const auto& m=motions_[j];
            if(live_&&m.actor.kind==3)cycles_.at(nextBike++,figures_[j],models_[m.actor.model],m,std::max(1.f,frame));
            else ucl_people::pose(figures_[j],models_[m.actor.model],m,std::max(1.f,frame));
        }
    }
    void draw(Pass p,const U& u,T sh,bool depth){
        if(!loaded_||!motions_.size())return;
        const bool mirror=!depth&&u.image.z>.5f;
        ucl_people::Window clip(depth?u.shadow:u.cam.vp);
        F3 eye=u.cam.eye.xyz;
        if(mirror)eye.z=.015f-eye.z;
        for(auto& rows:groups_)for(auto& row:rows)row.clear();
        contact_.clear();
        for(auto& f:figures_) {
            if(f.pose.tint.w<=.02f)continue;
            auto centre=f.bounds;
            if(mirror)centre.z=.015f-centre.z;
            if(!clip.sees(centre,f.radius))continue;
            float range=simd_length(f.bounds-eye);
            int lod=range<54.f?0:(range<122.f?1:2);
            if(depth&&range>34.f)lod=range<91.f?1:2;
            if(mirror&&range>37.f)lod=range<88.f?1:2;
            groups_[f.model][lod].push_back(&f);
            if(!depth&&!mirror)marks(f,eye,range);
        }
        [p setCullMode:MTLCullModeNone];
        [p setRenderPipelineState:depth?sun_:(mirror?mirror_:solid_)];
        [p setDepthStencilState:depth?sunZ_:mainZ_];
        [p setVertexBytes:&u length:sizeof(U) atIndex:2];
        if(!depth){
            [p setFragmentBytes:&u length:sizeof(U) atIndex:2];
            [p setFragmentTexture:sh atIndex:0];[p setFragmentTexture:albedo_ atIndex:1];
            [p setFragmentBuffer:materials_ offset:0 atIndex:0];
        }
        // Each inlined group fits the 4 KiB Metal constant-data limit. The
        // encoder owns the copied bytes, so subsequent windows may overlap.
        std::array<Pose,5> poses;
        static_assert(sizeof(poses)<4096);
        for(size_t k=0;k<models_.size();k++){
            const auto& mesh=models_[k];
            bool bound=false;
            for(int l=0;l<3;l++){
                const auto& row=groups_[k][l];
                if(row.empty())continue;
                if(!bound){[p setVertexBuffer:mesh.vertices offset:0 atIndex:0];bound=true;}
                for(size_t j=0;j<row.size();j+=poses.size()){
                    auto n=std::min(row.size()-j,poses.size());
                    for(size_t q=0;q<n;q++)poses[q]=row[j+q]->pose;
                    [p setVertexBytes:poses.data() length:n*sizeof(Pose) atIndex:1];
                    [p drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:mesh.info.ni[l]
                               indexType:MTLIndexTypeUInt32 indexBuffer:mesh.indices
                               indexBufferOffset:mesh.offsets[l] instanceCount:n];
                }
            }
        }
        if(!contact_.empty()){
            [p setRenderPipelineState:foot_];[p setDepthStencilState:soleZ_];
            for(size_t j=0;j<contact_.size();j+=96){
                auto n=std::min(contact_.size()-j,size_t(96));
                [p setVertexBytes:contact_.data()+j length:n*sizeof(Patch) atIndex:0];
                [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:6 instanceCount:n];
            }
            [p setDepthStencilState:mainZ_];
        }
    }
#ifdef UCL_PLAYERS3_TEST
    const std::vector<Figure>& figures()const{return figures_;}
    const std::vector<Mesh>& meshes()const{return models_;}
    T texture()const{return albedo_;}
#endif
};

