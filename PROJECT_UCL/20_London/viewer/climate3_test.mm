// Native, windowless tests only. No Blender meshes, survey files, audio, network,
// viewer data or user settings. The default --dry path never creates a device.
#include "climate3.hpp"
#import <ImageIO/ImageIO.h>
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <iostream>
using namespace climate3;
using simd::float2;
using simd::float3;
using simd::float4;

static void dry() {
    Overlay a;
    require(!a.requested()&&!a.active()&&!a.scene&&!a.pending,"Startup should be empty");
    for(int i=0;i<128;++i)if(i!=8)require(!a.key(i,false),"Unexpected keyboard capture while disabled");
    require(a.key(8,false)&&a.opts.layer==Wind,"C");
    auto original=a.opts;
    a.key(11,false);require(a.opts.quad&&a.restart,"B");
    a.key(43,false);require(a.opts.input.from==222,"Rotate");
    a.key(47,false);a.key(11,false);require(a.opts.compatible(original),"Restore grid and wind");
    a.key(27,true);require(a.opts.input.utc==13.25f,"Shift minus");
    for(int i=0;i<24;i++)a.key(24,false);
    require(a.opts.input.utc==13.25f,"UTC wrap");
    for(int i=0;i<100;i++)a.key(41,false);
    require(a.opts.input.wind==0.f,"Calm limit");
    a.key(39,false);a.key(31,false);
    require(a.opts.input.wind==.5f&&a.opts.input.cloud==.5f,"Speed, cloud");
    a.key(8,false);require(a.opts.layer==Temperature,"temperature");
    a.key(8,false);require(a.opts.layer==Solar,"solar");
    a.key(8,false);require(!a.requested(),"off");
    a.key(8,true);require(a.opts.layer==Solar,"reverse");
    require(!a.key(17,false)&&!a.requested(),"Return to native weather key");
    require(Options::parse(@{},false).layer==Off&&Options::parse(@{@"climate":@"off"},true).layer==Off,"Legacy job");
    require(Options::parse(@{@"climate":@"temperature"},false).layer==Temperature,"Shorthand");
    NSDictionary *good=@{@"climate":@{@"mode":@"solar",@"region":@"quad",@"year":@2024,@"day":@366,
        @"from":@360,@"wind":@18,@"cloud":@.3,@"ext":@(-3.5),@"steps":@0,@"legend":@NO,@"warmup":@0},@"utc":@9.5};
    auto o=Options::parse(good,false);
    require(o.quad&&o.layer==Solar&&o.input.from==0&&o.input.utc==9.5&&!o.legend&&!o.steps&&!o.warmup,"Bounds");
    auto reject=[](NSDictionary *r,bool east=false) {
        try{Options::parse(r,east);}catch(const std::exception&){return true;}return false;
    };
    require(reject(good,true),"Reject Stratford");
    for(id k in @[@"bad",@12,@{@"mode":@"solar",@"cloud":@1.1},@{@"mode":@"wind",@"region":@"east"},
                 @{@"mode":@"wind",@"day":@366},@{@"mode":@"wind",@"from":@(-1)},
                 @{@"mode":@"temperature",@"steps":@1.5},@{@"mode":@"wind",@"probe":@"no"}])
        require(reject(@{@"climate":k}),"Invalid forcing accepted");
    require(reject(@{@"climate":@"solar",@"utc":@10,@"until":@11}),"Standalone moving sun incompatible");
    for(bool quad:{false,true}){
        UCL::Header h{0x55434c33,1024,768,quad?52:32,4,5,quad?-128.f:-256.f,quad?-104.f:-204.f,
                   quad?1.f:3.f,quad?.25f:.75f};
        require(Assets::validate(h,quad)==7864360,"Grid header");
        for(auto mode:{Wind,Temperature,Solar}){
            Options p;p.layer=mode;p.quad=quad;
            Card face(1);face.paint(p,h,Probe);
            require(face.rgba.front()==0&&face.rgba[(20*face.width+64)*4+3]>120,"Card drawing");
        }
    }
    std::cerr<<"Climate dry • controls, clock, grids, job parser, malformed inputs, six keys OK\n";
}

struct Camera {float4x4 vp,inv;float4 eye;};
struct Frame {Camera cam;float4 image,sun,mood;};
struct Box {float3 lo,hi;int mat;uint32_t tint;bool visible;};
struct Pixel {uint8_t r,g,b,a;};
struct Surface {__fp16 x,y,z,d;};
static_assert(sizeof(Pixel)==4&&sizeof(Surface)==8,"Test texture format");
constexpr int w=1152,h=648;
using Pixels=std::vector<Pixel>;
static std::vector<Box> blocks={
    {{-36,-4,0},{-21,29,10},3,0xa2785e,true},
    {{17,-9,0},{41,31,13},3,0x935b46,true},
    {{-29,24,0},{27,32,7.5},0,0xc1b39c,true},
    {{-10,22,0},{10,25,10},0,0xd2c9b3,true},
    {{-17,7,0},{-11,13,4},5,0xd7b4a5,false}, // deliberately exposed lower deck beneath an omitted upper storey
    {{7,9,0},{12,15,3},5,0x8a6f59,true}
};
static Frame view(float z,float pitch) {
    float3 pos={0,-17,z},fw={0,cosf(pitch),sinf(pitch)},right={1,0,0},up=simd_cross(right,fw);
    float4x4 iv(float4{1,0,0,0},float4{up.x,up.y,up.z,0},float4{-fw.x,-fw.y,-fw.z,0},float4{pos.x,pos.y,pos.z,1});
    float n=.042f,f=4000.f,r=1.15f;
    float4x4 proj(float4{r,0,0,0},float4{0,r*w/h,0,0},float4{0,0,n/(f-n),-1},float4{0,0,f*n/(f-n),0});
    Frame t{};t.cam.vp=proj*simd_inverse(iv);t.cam.inv=simd_inverse(t.cam.vp);
    t.cam.eye={pos.x,pos.y,pos.z,1};t.image={w,h,0,0};
    return t;
}
static void png(const Pixels& p,fs out){
    auto provider=CGDataProviderCreateWithData(nullptr,p.data(),p.size()*4,nullptr);
    auto cs=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    auto image=CGImageCreate(w,h,8,32,w*4,cs,kCGImageAlphaLast|kCGBitmapByteOrder32Big,provider,nullptr,false,kCGRenderingIntentDefault);
    auto url=[NSURL fileURLWithPath:[NSString stringWithUTF8String:out.c_str()]];
    auto writer=CGImageDestinationCreateWithURL((__bridge CFURLRef)url,CFSTR("public.png"),1,nullptr);
    require(writer!=nil,"Need existing output directory");
    CGImageDestinationAddImage(writer,image,nullptr);require(CGImageDestinationFinalize(writer),"Image write failure");
    CFRelease(writer);CGImageRelease(image);CGColorSpaceRelease(cs);CGDataProviderRelease(provider);
}
static void terrain(Engine& e){
    // Engine's synthetic uniform fixture reserves only 100 × 56 × 24 cells.
    Inputs a;a.test=1;e.load("fixture",a);
    e.head.x=-50;e.head.y=-18;e.inputs.test=0;
    auto g=(UCL::Column*)e.terrain.contents;
    for(int j=0;j<e.head.h;++j)for(int i=0;i<e.head.w;++i){
        float x=(i+.5f)*e.head.ds+e.head.x,y=(j+.5f)*e.head.ds+e.head.y;
        auto& q=g[j*e.head.w+i];
        q.mat=(fabsf(x)>2.f&&fabsf(x)<14&&y>0&&y<20)?2:0;
        for(const auto& b:blocks)if(x>b.lo.x&&x<b.hi.x&&y>b.lo.y&&y<b.hi.y&&b.hi.z*100.f>q.roof){
            q.roof=uint16_t(b.hi.z*100.f);q.mat=b.mat;
        }
    }
}
static Pixel paint(float3 rgb){
    auto a=simd_clamp(rgb*255.f,float3{0,0,0},float3{255,255,255});
    return {uint8_t(a.x),uint8_t(a.y),uint8_t(a.z),255};
}
static bool same(Pixel a,Pixel b){return !memcmp(&a,&b,4);}
struct Proof {
    Overlay overlay;
    Device dev;
    Queue queue;
    Frame screen;
    Texture normal,target;
    Pixels plate;
    std::vector<Surface> buffer;
    std::vector<uint8_t> tags;
    fs out;
    Proof(const fs& path):dev(MTLCreateSystemDefaultDevice()),queue([dev newCommandQueue]),out(path) {
        require(dev!=nil,"Metal unavailable");
        auto src=Assets::find("");
        auto& session=overlay.scene;
        session=std::make_unique<Session>(src,dev,queue,MTLPixelFormatRGBA8Unorm);
        auto& e=session->e;terrain(e);
        overlay.movie=true;overlay.dirty=overlay.restart=false;
        auto& o=overlay.opts;o.quad=true;o.layer=Wind;o.steps=0;o.warmup=32;
        session->strands=e.block(size_t(threads)*points*sizeof(float4),false);
        session->prime(o);
        require(e.allocMB<20.&&e.ticks==32&&e.thermalTime==240.,"Synthetic warmup");
        std::cerr<<"Synthetic geometry • "<<dev.name.UTF8String<<" • solver + streamlines "<<e.allocMB<<" MB\n";
        auto make=[&](MTLPixelFormat fmt){
            auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:NO];
            d.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget;d.storageMode=MTLStorageModeShared;
            return [dev newTextureWithDescriptor:d];
        };
        normal=make(MTLPixelFormatRGBA16Float);target=make(MTLPixelFormatRGBA8Unorm);
        plate.resize(size_t(w)*h);buffer.resize(size_t(w)*h);tags.resize(size_t(w)*h);
    }
    void surveyStretch(){
        // Mimic the coarser district on the same tiny lattice, without opening
        // either survey. Physical extent changes. Repaint the toy terrain.
        auto& e=overlay.scene->e;
        e.head.dx=3.f;e.head.ds=1.5f;e.head.x=-150.f;e.head.y=-54.f;
        std::memset(e.terrain.contents,0,e.terrain.length);
        auto g=(UCL::Column*)e.terrain.contents;
        for(int j=0;j<e.head.h;++j)for(int i=0;i<e.head.w;++i){
            float x=(i+.5f)*e.head.ds+e.head.x,y=(j+.5f)*e.head.ds+e.head.y;
            auto& q=g[j*e.head.w+i];
            for(const auto& b:blocks)if(x>b.lo.x&&x<b.hi.x&&y>b.lo.y&&y<b.hi.y&&b.hi.z*100.f>q.roof){
                q.roof=uint16_t(b.hi.z*100.f);q.mat=b.mat;
            }
        }
        overlay.opts.quad=false;overlay.opts.input.from=183.;
        e.inputs=overlay.opts.input;
        overlay.scene->clearFace();overlay.scene->reset=true;overlay.scene->prime(overlay.opts);
    }
    void project(float z,float pitch){
        screen=view(z,pitch);
        auto eye=screen.cam.eye.xyz;
        for(int y=0;y<h;++y)for(int x=0;x<w;++x){
            int i=y*w+x;tags[i]=0;
            float4 end=screen.cam.inv*float4{(x+.5f)*2/w-1.f,1-(y+.5f)*2/h,.004,1};
            auto dir=simd_normalize(end.xyz/end.w-eye);
            float dist=dir.z<-.0001f?-z/dir.z:1.e5f;
            float3 n={0,0,1};
            float3 ground=eye+dir*dist;
            float3 rgb=color(0xa6b4be).xyz;
            if(dist<200.f){
                rgb=color(fabsf(ground.x)>2.f&&fabsf(ground.x)<14.f&&ground.y>0&&ground.y<20?0x678159:0xb7aba2).xyz;
                if(fmodf(fabsf(ground.x),1.f)<.023f||fmodf(fabsf(ground.y),1.f)<.023f)rgb*=.82f;
                if(ground.x< -11.3f&&ground.x> -16.7f&&ground.y>7.3f&&ground.y<12.7f)tags[i]=1;
            }
            for(const auto& box:blocks)if(box.visible){
                auto a=(box.lo-eye)/dir,b=(box.hi-eye)/dir;
                auto t0=simd_min(a,b),t1=simd_max(a,b);
                float enter=simd_reduce_max(t0),leave=simd_reduce_min(t1);
                if(enter<0.f||enter>leave||enter>dist)continue;
                dist=enter;tags[i]=0;
                n=t0.z==dist?float3{0,0,1}:t0.x==dist?float3{dir.x>0?-1.f:1.f,0,0}:float3{0,-1,0};
                auto q=eye+dist*dir;
                rgb=color(box.tint).xyz;
                if(n.z<.1f){
                    auto u=fabsf(n.x>.1f?q.y:q.x);
                    if(fmodf(u,2.5f)<.93f&&fmodf(q.z,3.5f)>1.3f)rgb*=float3{.31f,.37f,.47f};
                }
                if(n.x<-.1f)rgb*=.6f;
            }
            if(dist>200){dist=0;n={};}
            plate[i]=paint(rgb);buffer[i]={(__fp16)n.x,(__fp16)n.y,(__fp16)n.z,(__fp16)dist};
        }
        [normal replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:buffer.data() bytesPerRow:w*8];
    }
    Pixels draw(Layer mode,float t,bool legend,bool covered=false){
        if(overlay.opts.layer!=mode)overlay.scene->clearFace();
        overlay.opts.layer=mode;overlay.opts.legend=legend;
        [target replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:plate.data() bytesPerRow:w*4];
        auto cb=[queue commandBuffer];
        float4 flow={t,0,0,0};auto frame=screen;
        overlay.advance(cb,frame,flow,covered);
        require(simd_distance(frame.sun.xyz,UCL::solar(overlay.opts.input).beam)<1.e-5f,"Solar and lighting disagreement");
        auto desc=[MTLRenderPassDescriptor renderPassDescriptor];
        auto col=desc.colorAttachments[0];col.texture=target;
        col.loadAction=MTLLoadActionLoad;col.storeAction=MTLStoreActionStore;
        auto p=[cb renderCommandEncoderWithDescriptor:desc];
        overlay.draw(p,normal);[p endEncoding];[cb commit];[cb waitUntilCompleted];
        if(cb.error)throw std::runtime_error(cb.error.localizedDescription.UTF8String);
        overlay.check();
        Pixels pixels(plate.size());
        [target getBytes:pixels.data() bytesPerRow:w*4 fromRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0];
        return pixels;
    }
    int changes(const Pixels& a,const Pixels& b){
        int diff=0;for(size_t i=0;i<a.size();++i)diff+=!same(a[i],b[i]);return diff;
    }
    void check(){
        project(11.5f,-.412f);
        for(auto mode:{Wind,Temperature,Solar})@autoreleasepool {
            auto p=draw(mode,.17f,false);
            int diff=changes(plate,p),walls=0,below=0,n=0;
            for(size_t i=0;i<plate.size();++i){
                if(tags[i])++n;
                if(!same(plate[i],p[i])){
                    if(buffer[i].z<.9f)++walls;
                    if(tags[i])++below;
                }
            }
            std::cerr<<mode<<" • "<<diff<<" altered, "<<walls<<" over façades/sky, "<<below<<" / "<<n<<" below a roof\n";
            require(diff>300,"No field visible");
            if(mode!=Wind)require(walls==0&&below==0&&n>100,"Surface projected through a building");
            else require(changes(p,draw(mode,.46f,false))>200,"Stationary trace");
            require(changes(plate,draw(mode,.5f,false,true))==0,"Inside must suppress field");
            png(draw(mode,.17f,true),out/("climate-"+std::to_string(mode)+".png"));
        }
        project(1.64f,-.02f);
        png(draw(Wind,.08f,true),out/"climate-street.png");
        std::fill(buffer.begin(),buffer.end(),Surface{0,-1,0,.25f});
        [normal replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:buffer.data() bytesPerRow:w*8];
        require(changes(plate,draw(Wind,.05f,false))==0,"Opaque wall leaked wind");
        auto& e=overlay.scene->e;
        overlay.opts.steps=2;draw(Wind,.2f,false);
        require(e.ticks==34&&e.thermalTime==255.,"Clocks");
        overlay.pause=true;draw(Wind,.25f,false);
        require(e.ticks==34&&e.thermalTime==255.,"Paused");
        overlay.pause=false;
        surveyStretch();
        project(1.64f,-.02f);
        auto wind=draw(Wind,.4f,false);
        std::cerr<<"District-scale wind • "<<changes(plate,wind)<<" changed pixels\n";
        require(changes(plate,wind)>500,"Too sparse at campus scale");
        png(draw(Wind,.4f,true),out/"climate-wide.png");
        overlay.opts.warmup=160;overlay.movie=false;
        overlay.scene->configure(overlay.opts,false,false);
        png(draw(Wind,.8f,true),out/"climate-warming.png");
        overlay.scene->checkAsync();
        require(e.ticks==38&&e.thermalTime==285.,"Incremental UI warm-up");
        overlay.edit(@{@"climate":@{@"mode":@"temperature",@"continue":@YES,@"from":@183}},false);
        overlay.begin(dev,queue,MTLPixelFormatRGBA8Unorm);
        draw(Temperature,.96f,true);require(e.ticks==40,"Cut continuity");
        overlay.opts.probe=false;overlay.scene->clearFace();png(draw(Solar,.92f,true),out/"climate-nodot.png");
        overlay.disable();
        require(!overlay.scene&&!overlay.requested(),"Resource release");
        std::cerr<<"Synthetic offscreen • occlusion, motion, pause and solver clocks OK\n";
    }
};
int main(int argc,char **argv){@autoreleasepool{
    try{
        dry();
        if(argc==3&&std::string(argv[1])=="--synthetic")Proof(argv[2]).check();
        else if(argc>1&&std::string(argv[1])!="--dry")throw std::runtime_error("Use --dry or --synthetic DIR");
    }catch(const std::exception& ex){std::cerr<<"FAIL "<<ex.what()<<"\n";return 1;}
    return 0;
}}
