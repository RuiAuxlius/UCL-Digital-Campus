// PROJECT UCL  /  Bloomsbury  ·  optional local microclimate experiment.
// Include only in the native viewer TU. All compute and rendering use its queue.
// No file reads, calls to Metal or dynamic buffers on the ordinary rendering path.
#pragma once
#import <CoreText/CoreText.h>
#import <CoreGraphics/CoreGraphics.h>
#include "../climate/engine.hpp"
#include "../climate/frame_steps.hpp"
#include <atomic>
#include <memory>
#include <stdexcept>
#include <utility>

namespace climate3 {
using UCL::fs;
using UCL::Engine;
using UCL::require;
using UCL::Inputs;
using simd::float4;
using simd::uint4;
using simd::float4x4;
using Device=id<MTLDevice>;
using Queue=id<MTLCommandQueue>;
using Texture=id<MTLTexture>;
using Command=id<MTLCommandBuffer>;
using Encoder=id<MTLRenderCommandEncoder>;
using Pipe=id<MTLRenderPipelineState>;
enum Layer : unsigned {Off,Wind,Temperature,Solar};
enum Flag : unsigned {Probe=1,Covered=2,Paused=4,Warming=8};
constexpr unsigned threads=128*96,points=13;
constexpr float cardW=322,cardH=152,sheetH=216;
struct Packet {
    float4x4 vp,inv;
    float4 eye,image,range,card,clock;
    uint4 flags;
    float4 ramp[8];
};
static_assert(sizeof(Packet)==352 && sizeof(UCL::Panel)==32,"MSL layout");
static const uint32_t shades[][8]={
    // Display RGB, shared by the Metal fields and their legend.
    {0x4f99f1,0x41cdec,0x33ddcf,0x6fe8ac,0xd0ee80,0xffdc68,0xff9e50,0xff664e},
    {0x1e3960,0x227e9a,0x6eb8be,0xc1d5cc,0xf0d495,0xe89657,0xc8573c,0x9a2442},
    {0x263047,0x484365,0x84516d,0xba6265,0xe98253,0xf7ae54,0xf9d87d,0xfff4c3}
};
static inline float4 color(uint32_t c,float a=1) {
    return {((c>>16)&255)/255.f,((c>>8)&255)/255.f,(c&255)/255.f,a};
}
static inline float wrap(float x,float n) {return x<0.f?fmodf(x,n)+n:fmodf(x,n);}
static inline bool valid(float f) {
    uint32_t q;memcpy(&q,&f,4);return (q&0x7f800000u)!=0x7f800000u; // also under -ffast-math
}
struct Options {
    Layer layer=Off;
    bool quad=false,legend=true,probe=true,carry=false;
    Inputs input{};
    int warmup=160,steps=2,sunSeconds=0;
    const char *region()const{return quad?"quad":"campus";}
    bool compatible(const Options& o)const {
        auto& a=input;auto& b=o.input;
        return quad==o.quad && a.year==b.year && a.day==b.day && a.utc==b.utc &&
            a.wind==b.wind && a.from==b.from && a.cloud==b.cloud && a.canopy==b.canopy &&
            a.ext==b.ext && a.room==b.room && a.ground==b.ground && a.insulation==b.insulation;
    }
    simd::float2 bounds()const {
        if(layer==Temperature)return {input.ext-8.f,input.ext+22.f};
        if(layer==Solar)return {0,1000};
        return {0,std::max(2.f,roundf(1.65f*input.wind))};
    }
    // Scripted rows are independent unless continuation is explicitly requested.
    // The ordinary weather/clock code remains in charge if climate is absent.
    static Options parse(NSDictionary *row,bool east){
        Options r;
        id obj=row[@"climate"];
        if(!obj||obj==NSNull.null||[obj isEqual:@"off"])return r;
        if([obj isKindOfClass:NSString.class])obj=@{@"mode":obj};
        require([obj isKindOfClass:NSDictionary.class],"climate expects an object, a mode or off");
        NSDictionary *d=obj;
        id mode=d[@"mode"];
        if([mode isEqual:@"off"])return r;
        require(!east,"Climate data cover Bloomsbury only");
        if([mode isEqual:@"wind"])r.layer=Wind;
        else if([mode isEqual:@"temperature"])r.layer=Temperature;
        else if([mode isEqual:@"solar"])r.layer=Solar;
        else throw std::runtime_error("climate.mode expects wind, temperature, solar or off");
        if(id k=d[@"region"]){
            require([k isEqual:@"quad"]||[k isEqual:@"campus"],"climate.region expects quad or campus");
            r.quad=[k isEqual:@"quad"];
        }
        auto check=[&](NSString* key,float fallback,float lo,float hi,bool integer=false)->float {
            id x=d[key];if(!x && [key isEqual:@"utc"])x=row[key];
            if(!x)return fallback;
            float v=[x isKindOfClass:NSNumber.class]?[x floatValue]:hi+1;
            if(!valid(v)||v<lo||v>hi||(integer&&v!=roundf(v)))
                throw std::runtime_error(std::string("Bad climate parameter: ")+key.UTF8String);
            return v;
        };
        auto& a=r.input;
        a.year=int(check(@"year",a.year,1901,2099,true));
        a.day=int(check(@"day",a.day,1,365+UCL::leap(a.year),true));
        a.utc=check(@"utc",a.utc,0.f,23.f+59.f/60.f);
        if(row[@"until"])require([row[@"until"] isKindOfClass:NSNumber.class] &&
            [row[@"until"] floatValue]==a.utc,"A climate row has fixed UTC. Use distinct rows to change forcing.");
        a.wind=check(@"wind",a.wind,0,18);
        a.from=wrap(check(@"from",a.from,0,360),360);
        a.cloud=check(@"cloud",a.cloud,0,1);
        a.canopy=check(@"canopy",a.canopy,0,1);
        a.ext=check(@"ext",a.ext,-10,42);
        a.room=check(@"room",a.room,5,34);
        a.ground=check(@"ground",a.ground,0,28);
        a.insulation=check(@"insulation",a.insulation,.015f,.240f);
        r.warmup=int(check(@"warmup",r.warmup,0,4096,true));
        r.steps=int(check(@"steps",r.steps,0,8,true));
        r.sunSeconds=int(check(@"sunSeconds",0,0,240,true));
        require(r.sunSeconds%15==0,"climate.sunSeconds must be a multiple of 15 seconds");
        r.legend=check(@"legend",1,0,1,true);
        r.probe=check(@"probe",1,0,1,true);
        r.carry=check(@"continue",0,0,1,true);
        return r;
    }
};
// Optional app bundle and development paths. Packaged builds never consult
// another copy of the project if an asset has been removed from their bundle.
struct Assets {
    fs base,display;
    static Assets find(const std::string& custom) {
        fs root;
        bool app=[NSBundle.mainBundle.bundlePath.pathExtension isEqual:@"app"];
        if(!custom.empty())root=custom;
        else if(app)root=fs(NSBundle.mainBundle.resourcePath.fileSystemRepresentation)/"Climate";
        else{
            fs here=fs(__FILE__).parent_path();
            root=here.parent_path()/"climate";
            if(!std::filesystem::exists(root/"compute.metal")){
                if(std::filesystem::exists("../climate/compute.metal"))root="../climate";
                else if(std::filesystem::exists("viewer/climate3.metal"))root="climate";
            }
        }
        fs display=root/"climate3.metal";
        if(!std::filesystem::exists(display) && (!app || !custom.empty()))display=root.parent_path()/"viewer"/"climate3.metal";
        require(std::filesystem::is_regular_file(root/"compute.metal")&&std::filesystem::is_regular_file(display),
            "Missing compute.metal or climate3.metal");
        return {root,display};
    }
    // Only the two audited grids are valid here, both registered to local
    // Blender metres. Never accept unchecked material IDs in conduction().
    static size_t validate(const UCL::Header& h,bool quad) {
        require(h.magic==0x55434c33&&h.nfield==5&&h.extra==4&&h.w==1024&&h.h==768&&
            h.nz==(quad?52:32)&&h.dx==(quad?1.f:3.f)&&h.ds==h.dx*.25f&&
            h.x==(quad?-128.f:-256.f)&&h.y==(quad?-104.f:-204.f),"Unexpected climate grid or site coordinates");
        return sizeof(h)+size_t(h.w)*h.h*sizeof(UCL::Column);
    }
    static void verify(const fs& root,const Options& opts){
        auto file=root/"assets"/(std::string(opts.region())+".grid");
        std::ifstream f(file,std::ios::binary);
        UCL::Header h{};
        require(bool(f.read((char*)&h,sizeof h)),"Cannot read "+file.string());
        auto need=validate(h,opts.quad);
        require(std::filesystem::file_size(file)==need,"Invalid climate grid length");
    }
    static void verifyLoaded(Engine& e,bool quad){
        validate(e.head,quad);
        auto g=(const UCL::Column*)e.terrain.contents;
        for(unsigned i=0;i<e.mapsize;++i)if(g[i].mat>=10)
            throw std::runtime_error("Out-of-range climate material index");
    }
};

// Cached transparent legend plus a small glyph atlas. All text is rasterised
// off screen using CoreText, including in headless --job. The Metal pass adds
// the live reading, scale pointer, tick count and progress without readback.
struct Card {
    int width=0,height=0;
    float dpi=1;
    std::vector<uint8_t> rgba;
    CGContextRef ctx=nullptr;
    static constexpr uint32_t paper=0xfffcf3,muted=0xb6c7d4;
    explicit Card(float scale) : dpi(std::clamp(ceilf(scale*1.5f),2.f,5.f)) {
        width=int(cardW*dpi);height=int(sheetH*dpi);
        rgba.resize(size_t(width)*height*4);
        auto rgb=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
        ctx=CGBitmapContextCreate(rgba.data(),width,height,8,width*4,rgb,
              kCGImageAlphaPremultipliedLast|kCGBitmapByteOrder32Big);
        CGColorSpaceRelease(rgb);
        require(ctx,"Cannot allocate climate legend");
        CGContextScaleCTM(ctx,dpi,dpi);
        CGContextSetShouldAntialias(ctx,true);CGContextSetShouldSmoothFonts(ctx,false);
        CGContextSetLineCap(ctx,kCGLineCapRound);
    }
    ~Card(){if(ctx)CGContextRelease(ctx);}
    Card(const Card&)=delete;
    void ink(uint32_t c,float opacity=1){
        auto v=color(c,opacity);
        CGContextSetRGBFillColor(ctx,v.x,v.y,v.z,v.w);
        CGContextSetRGBStrokeColor(ctx,v.x,v.y,v.z,v.w);
    }
    void disk(float x,float y,float r,uint32_t c,float alpha=1){
        ink(c,alpha);CGContextFillEllipseInRect(ctx,CGRectMake(x-r,sheetH-y-r,2*r,2*r));
    }
    void stroke(float x,float y,float xx,float yy,float line=1){
        CGContextSetLineWidth(ctx,line);CGContextMoveToPoint(ctx,x,sheetH-y);
        CGContextAddLineToPoint(ctx,xx,sheetH-yy);CGContextStrokePath(ctx);
    }
    void box(float x,float y,float w,float h,float radius,uint32_t c,float a){
        auto path=CGPathCreateWithRoundedRect(CGRectMake(x,sheetH-y-h,w,h),radius,radius,nullptr);
        ink(c,a);CGContextAddPath(ctx,path);CGContextFillPath(ctx);CGPathRelease(path);
    }
    float text(NSString* content,float x,float baseline,float px,uint32_t tint,int weight=0,
               float alignment=0,float limit=cardW){
        CFStringRef name=weight==3?CFSTR("Menlo-Bold"):weight==2?CFSTR("PingFangSC-Semibold"):
                          weight==1?CFSTR("PingFangSC-Medium"):CFSTR("PingFangSC-Regular");
        auto font=CTFontCreateWithName(name,px,nullptr);
        NSDictionary *attributes=@{(__bridge NSString*)kCTFontAttributeName:(__bridge id)font,
                                   (__bridge NSString*)kCTForegroundColorFromContextAttributeName:@YES};
        auto attr=CFAttributedStringCreate(nullptr,(__bridge CFStringRef)content,(__bridge CFDictionaryRef)attributes);
        auto line=CTLineCreateWithAttributedString(attr);
        float span=float(CTLineGetTypographicBounds(line,nullptr,nullptr,nullptr));
        CGFloat fit=span>limit?limit/span:1.f;
        CGContextSaveGState(ctx);
        CGContextSetTextMatrix(ctx,CGAffineTransformIdentity);ink(tint);
        CGContextTranslateCTM(ctx,x-span*fit*alignment,sheetH-baseline);
        CGContextScaleCTM(ctx,fit,1);CGContextSetTextPosition(ctx,0,0);CTLineDraw(line,ctx);
        CGContextRestoreGState(ctx);
        CFRelease(line);CFRelease(attr);CFRelease(font);
        return span*fit;
    }
    static NSString* tick(float x) {
        if(fabsf(roundf(x)-x)<.001f)return [NSString stringWithFormat:@"%.0f",x];
        return [NSString stringWithFormat:@"%.1f",x];
    }
    void symbol(Layer mode,uint32_t tint){
        ink(tint);
        if(mode==Wind){
            for(int n=0;n<3;++n){
                float y=17.f+n*5.f,x=n==0?25.f:n==1?29.f:24.f;
                stroke(16,y,x,y,1.65f);
                CGContextSetLineWidth(ctx,1.65);
                CGContextAddArc(ctx,x,sheetH-y+(n==2?-2.f:2.f),2.,n==2?M_PI_2:-M_PI_2,
                                n==2?-M_PI_2:M_PI_2,n==2);CGContextStrokePath(ctx);
            }
        }else if(mode==Temperature){
            disk(23,26,4.35f,tint);ink(tint);stroke(23,14,23,26,5.25f);
            for(int i=0;i<3;++i)stroke(28,15+3*i,30-i%2,15+3*i,1.1f);
        }else{
            disk(24,22,4.25f,tint);ink(tint);
            for(int i=0;i<8;++i){float x=cosf(i*M_PI_4),y=sinf(i*M_PI_4);
              stroke(24+6.4*x,22+6.4*y,24+8.7*x,22+8.7*y,1.4f);}
        }
    }
    void paint(const Options& cfg,const UCL::Header& h,unsigned flags){
        auto mode=cfg.layer;auto a=cfg.input;
        bool sample=(flags&Probe)&&!(flags&Covered);
        uint32_t tint=mode==Wind?0x82ebd6:mode==Temperature?0xffad83:0xffd774;
        box(.5,.5,321,151,13.25,0xb8d0d8,.22);
        box(1.1,1.1,319.8,149.8,12.75,0x071923,.937f);
        symbol(mode,tint);
        float span=text(mode==Wind?@"三维风速":mode==Temperature?@"表面温度":@"短波辐照度",
                        41,28,16,paper,2);
        box(49+span,13,36,17,4,tint,.126f);
        text(@"模拟",67+span,25.5,11.2,tint,1,.5f);
        auto ground=cfg.quad?@"Main Quad":@"Bloomsbury";
        auto spacing=mode==Wind?h.dx:h.ds;
        text([NSString stringWithFormat:@"%@   /   %@ m",ground,
                    spacing==roundf(spacing)?tick(spacing):[NSString stringWithFormat:@"%.2f",spacing]],
                    305,27,12.5,muted,1,1,132);
        if(!sample)text(@"单位",16,63,14,muted,1);
        text(mode==Wind?@"m/s":mode==Temperature?@"°C":@"W/m²",sample?101:58,64,14.2,tint,1);
        int doy=a.day,month=1,dim[]={31,28+int(UCL::leap(a.year)),31,30,31,30,31,31,30,31,30,31};
        while(month<12&&doy>dim[month-1]){doy-=dim[month-1];++month;}
        int mins=std::clamp(int(floorf(a.utc*60.f+.00008f)),0,1439);
        text([NSString stringWithFormat:@"%04d.%02d.%02d   %02d:%02d UTC",a.year,month,doy,mins/60,mins%60],
              305,48,12.3,paper,1,1,157);
        NSString *meteo=mode==Wind?[NSString stringWithFormat:@"10 m 来风 %.0f°  %.1f m/s   云 %.0f%%",a.from,a.wind,100*a.cloud]:
              mode==Temperature?[NSString stringWithFormat:@"气温 %.1f °C    云量 %.0f%%",a.ext,100*a.cloud]:
              [NSString stringWithFormat:@"太阳方位 %.1f°    云量 %.0f%%",UCL::solar(a).bearing,100*a.cloud];
        text(meteo,305,66,12.f,muted,0,1,161);
        auto range=cfg.bounds();
        for(int n=0;n<3;++n)
            text(tick(range.x+(range.y-range.x)*.5f*n),17.f+n*144.f,105,11.5,muted,1,.5f*n);
        ink(0xb9ced6,.18);stroke(17,114,305,114,.8);
        bool heating=flags&Warming,pause=flags&Paused,under=flags&Covered;
        uint32_t status=under||pause?0xb1c4cf:heating?0xffcd86:tint;
        disk(20,132.6,3,status);
        NSString* motion=cfg.sunSeconds?[NSString stringWithFormat:@"日照 +%ds",cfg.sunSeconds]:@"计算中";
        text(under?@"室内隐藏":pause?@"已暂停":heating?@"风场预热":motion,30,137,11.6,status,1,0,61);
        if(sample)text(@"标高",94,137,11.8,muted);
        if(sample)text(@"m",178,137,11.3,muted);
        if(heating){
            text([NSString stringWithFormat:@"/ %d 步",cfg.warmup],305,137,11.3,muted,0,1);
        }else{
            text(mode==Wind?@"风场 t":mode==Temperature?@"传热 t":@"太阳高度",202,137,11.5,muted);
            text(mode==Wind?@"s":mode==Temperature?@"min":@"°",305,137,11.3,muted,0,1);
        }
        text(@"无取样",287,189,16,0xffffff,1,.5f);
        for(int i=0;i<12;i++){
            NSString* c=[NSString stringWithFormat:@"%c",i<10?'0'+i:i==10?'.':'-'];
            text(c,10+20*i,194,28,0xffffff,3,.5f);
        }
    }
    Texture upload(Device device){
        auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm
                      width:width height:height mipmapped:NO];
        d.usage=MTLTextureUsageShaderRead;d.storageMode=MTLStorageModeShared;
        Texture tex=[device newTextureWithDescriptor:d];
        require(tex!=nil,"Legend texture allocation failed");
        [tex replaceRegion:MTLRegionMake2D(0,0,width,height) mipmapLevel:0 withBytes:rgba.data() bytesPerRow:width*4];
        return tex;
    }
};

// A field instance holds a single district. Commands use the renderer queue so
// the same buffers can be consumed by two in-flight frames without CPU copies.
struct Session {
    Engine e;
    UCL::ForcingClock clock;
    int solarSeconds=0;
    Pipe stream,tip,paint,label;
    UCL::Work integrate;
    UCL::Buffer strands=nil;
    Texture face=nil;
    Packet vars{};
    Command last=nil;
    struct Report {Command cmd=nil;UCL::Buffer alarm=nil;};
    Report report[3];
    unsigned faceFlags=~0u;
    int faceDpi=0;
    bool reset=true,firstMovieFrame=false,show=false;
    int plannedHeat=-1;
    explicit Session(Assets assets,Device device,Queue queue,MTLPixelFormat fmt)
        :e(assets.base,device,UCL::loadText(assets.display)) {
        e.queue=queue;
        if([e.lib.functionNames containsObject:@"propagate"])e.intermediate=e.kernel(@"propagate");
        integrate=e.kernel(@"uclStreamlines");
        stream=pipeline(@"uclRibbon",@"uclInk",fmt);
        tip=pipeline(@"uclTip",@"uclTipInk",fmt);
        paint=pipeline(@"uclScreen",@"uclField",fmt);
        label=pipeline(@"uclKey",@"uclLegend",fmt);
    }
    Pipe pipeline(NSString *vs,NSString *fs,MTLPixelFormat fmt) {
        auto d=[MTLRenderPipelineDescriptor new];
        d.vertexFunction=[e.lib newFunctionWithName:vs];d.fragmentFunction=[e.lib newFunctionWithName:fs];
        require(d.vertexFunction!=nil&&d.fragmentFunction!=nil,"Incomplete climate render library");
        auto a=d.colorAttachments[0];a.pixelFormat=fmt;a.blendingEnabled=YES;
        a.sourceRGBBlendFactor=MTLBlendFactorOne;a.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
        a.writeMask=MTLColorWriteMaskRed|MTLColorWriteMaskGreen|MTLColorWriteMaskBlue;
        NSError *err=nil;
        Pipe p=[e.gpu newRenderPipelineStateWithDescriptor:d error:&err];
        if(!p)throw std::runtime_error(err?err.localizedDescription.UTF8String:"Climate render pipeline failed");
        return p;
    }
    void drain(){
        if(last){if(last.status>=MTLCommandBufferStatusCommitted)[last waitUntilCompleted];last=nil;}
        for(auto& r:report)r.cmd=nil;
    }
    void clearFace(){face=nil;faceFlags=~0u;}
    // One heat step (15 s) per two collision steps. Neither clock is a
    // statement about a measured wall time or a thermally steady solution.
    void step(Command cb,int n,int therm=-1) {
        if(!reset&&n==0)return;
        int was=reset?0:e.ticks;
        int m=therm<0?(was+n+1)/2-(was+1)/2:therm;
        e.encode(cb,n,m,15.f,reset,reset,reset,reset);
        reset=false;
    }
    void check()const{require(!e.alarms(),"Field computation stopped after a stability warning");}
    void prime(const Options& opts) {
        int remain=opts.warmup;
        do @autoreleasepool {
            auto cb=[e.queue commandBuffer];
            require(cb!=nil,"Unable to prepare field");
            int count=std::min(remain,16);
            do {
                int n=std::min(4,count);step(cb,n);remain-=n;count-=n;
            }while(count>0);
            [cb commit];[cb waitUntilCompleted];
            if(cb.error)throw std::runtime_error(cb.error.localizedDescription.UTF8String);
            check();
        }while(remain>0);
        firstMovieFrame=true;
    }
    void configure(const Options& opts,bool restart,bool movie) {
        if(restart){
            drain();reset=true;firstMovieFrame=false;solarSeconds=0;clock.sync(opts.input);
            if(e.region!=opts.region()) {
                Assets::verify(e.folder,opts);
                strands=nil;clearFace();
                e.load(opts.region(),opts.input);
                e.walls();
                Assets::verifyLoaded(e,opts.quad);
            }else{
                e.inputs=opts.input;
                memcpy(e.materials.contents,UCL::catalog(opts.input.insulation).data(),e.materials.length);
            }
            fprintf(stderr,"Climate • %s • %.2f MB • %04d day %d • %05.2f UTC • %.0f° @ %.1f m/s • %.0f%% cloud • warm-up %d\n",
                 opts.region(),e.allocMB,opts.input.year,opts.input.day,opts.input.utc,opts.input.from,opts.input.wind,
                 opts.input.cloud*100,opts.warmup);
            if(movie)prime(opts);
        }
        if(!movie)for(auto& r:report)if(!r.alarm)r.alarm=e.block(4,true,@"Climate stability");
        if(opts.layer==Wind && !strands)
            strands=e.block(size_t(threads)*points*sizeof(float4),false,@"3D streamlines");
        clearFace();
    }
    // UI only. Blit the cumulative 32-bit alarm, never map a solver buffer
    // which the next in-flight frame might still be writing.
    void checkAsync() {
        for(auto& r:report){
            if(!r.cmd)continue;
            if(r.cmd.status==MTLCommandBufferStatusError)throw std::runtime_error("Field command buffer failed");
            if(r.cmd.status==MTLCommandBufferStatusCompleted) {
                require(*static_cast<uint32_t*>(r.alarm.contents)==0,"Unstable climate step");r.cmd=nil;
            }
        }
    }
    void readAlarm(Command cb) {
        for(auto& r:report)if(!r.cmd) {
            auto b=[cb blitCommandEncoder];[b copyFromBuffer:e.errors sourceOffset:0 toBuffer:r.alarm destinationOffset:0 size:4];[b endEncoding];
            r.cmd=cb;break;
        }
    }
    template<class Frame>
    void prepare(const Frame& u,const Options& opts,bool movie,bool stopped,bool hud,bool inside,float window,float seconds,bool snapshot,int budget) {
        unsigned f=0;
        if(inside)f|=Covered;
        if(opts.probe)f|=Probe;
        if(stopped)f|=Paused;
        int planned=0;
        int ticks=reset?0:e.ticks;
        solarSeconds=0;plannedHeat=-1;
        if(!snapshot&&!stopped&&!firstMovieFrame){
            if(movie){
                planned=opts.steps;
                if(ticks>=opts.warmup&&!reset)solarSeconds=opts.sunSeconds;
            }else{
                // Keep the wind and heat clocks intact at the ends of the
                // original groups of four (warm) or two (running) wind steps.
                auto q=UCL::fieldFrame(ticks,opts.warmup,opts.steps,opts.sunSeconds,budget);
                planned=q.wind;plannedHeat=q.heat;solarSeconds=q.solarSeconds;
            }
        }
        if(ticks+planned<opts.warmup)f|=Warming;
        if(solarSeconds){
            clock.advance(e.inputs,double(solarSeconds));
            if(show||hud)clearFace();
        }
        show=hud&&opts.legend;
        float ratio=std::max(.38f,u.image.x/1440.f);
        float scale=ratio*(movie?std::clamp(1376.f/u.image.x,1.f,1.42f):std::clamp(1250.f/std::max(window,1.f),1.f,1.33f));
        auto bounds=opts.bounds();
        vars.vp=u.cam.vp;vars.inv=u.cam.inv;vars.eye=u.cam.eye;
        vars.image={u.image.x,u.image.y,ratio,e.head.dx};
        vars.range={bounds.x,bounds.y,opts.input.wind,float(UCL::solar(e.inputs).elev)};
        vars.card={roundf(u.image.x-(cardW+19)*scale),roundf(19*scale),scale,0.f};
        vars.flags={opts.layer,f,threads,points};
        for(int i=0;i<8;++i)vars.ramp[i]=color(shades[unsigned(opts.layer)-1][i]);
        if(show && (!face||f!=faceFlags||faceDpi!=int(ceilf(scale*1.5f))) ){
            Options shown=opts;shown.input=e.inputs;Card art(scale);art.paint(shown,e.head,f);
            face=art.upload(e.gpu);faceFlags=f;faceDpi=int(ceilf(scale*1.5f));
        }
        vars.clock.x=seconds;vars.clock.y=float(planned);
    }
    void encode(Command cb,const Options& opts,bool movie) {
        int planned=int(vars.clock.y);
        // Each interval is forced with its new endpoint sun. The wall/slab
        // state carries over. Time is stepped implicitly in 15 s increments.
        if(solarSeconds>0)e.encode(cb,planned,solarSeconds/15,15.f,true,false,false,false);
        else step(cb,planned,plannedHeat);
        firstMovieFrame=false;last=cb;
        if(!movie)readAlarm(cb);
        vars.clock.y=float(e.ticks);
        vars.clock.z=float(e.fluidTime);
        vars.clock.w=float(e.thermalTime/60.);
        vars.card.w=std::min(1.f,e.ticks/float(std::max(1,opts.warmup)));
        if(opts.layer!=Wind||(vars.flags.y&Covered))return;
        auto q=[cb computeCommandEncoder];
        [q setComputePipelineState:integrate];
        [q setBytes:&e.uniform length:sizeof(e.uniform) atIndex:0];
        [q setBytes:&vars length:sizeof(vars) atIndex:1];
        [q setBuffer:e.terrain offset:0 atIndex:2];[q setBuffer:e.flow offset:0 atIndex:3];
        [q setBuffer:strands offset:0 atIndex:5];
        [q dispatchThreads:MTLSizeMake(threads,1,1) threadsPerThreadgroup:MTLSizeMake(128,1,1)];
        [q endEncoding];
    }
    void draw(Encoder q,Texture normal) {
        bool under=vars.flags.y&Covered;
        if(!show&&under)return;
        // A synthetic control without a .walls sidecar binds a valid dummy.
        // u.control.w keeps the surface function from reading it.
        id<MTLBuffer> side[4]={e.wallTable,e.wallList,e.wallRows,e.wallCal};
        for(unsigned j=0;j<4;j++){
            id<MTLBuffer> b=side[j]?side[j]:e.terrain;
            [q setVertexBuffer:b offset:0 atIndex:6+j];
            [q setFragmentBuffer:b offset:0 atIndex:6+j];
        }
        [q setVertexBytes:&e.uniform length:sizeof(e.uniform) atIndex:0];
        [q setVertexBytes:&vars length:sizeof(vars) atIndex:1];
        [q setFragmentBytes:&e.uniform length:sizeof(e.uniform) atIndex:0];
        [q setFragmentBytes:&vars length:sizeof(vars) atIndex:1];
        [q setFragmentTexture:normal atIndex:0];
        if(!under){
            if(vars.flags.x==Wind){
                [q setRenderPipelineState:stream];
                [q setVertexBuffer:strands offset:0 atIndex:5];
                [q drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:points*2 instanceCount:threads];
                [q setRenderPipelineState:tip];
                [q drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:4 instanceCount:threads];
            }else{
                [q setRenderPipelineState:paint];
                [q setFragmentBuffer:e.terrain offset:0 atIndex:2];
                [q setFragmentBuffer:e.cal offset:0 atIndex:4];
                [q drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
            }
        }
        if(show&&face){
            [q setRenderPipelineState:label];
            [q setVertexTexture:normal atIndex:0];
            [q setVertexBuffer:e.terrain offset:0 atIndex:2];
            [q setVertexBuffer:e.flow offset:0 atIndex:3];
            [q setVertexBuffer:e.cal offset:0 atIndex:4];
            [q setFragmentTexture:face atIndex:1];
            [q drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:12];
        }
    }
};

// Compile the optional library on the first explicit request only. Compilation
// may finish after C was pressed again. Only the render thread loads grids, so
// cancelling a request never leaves another 200–300 MB field in the background.
struct Build {
    std::unique_ptr<Session> result;
    std::string reason;
    std::atomic<bool> done{false};
    void compile(const std::string& custom,Device device,Queue queue,MTLPixelFormat fmt) {
        @autoreleasepool {
            try{result=std::make_unique<Session>(Assets::find(custom),device,queue,fmt);}
            catch(const std::exception& ex){reason=ex.what();}
            done.store(true,std::memory_order_release);
        }
    }
};

struct Overlay {
    Options opts{};
    std::unique_ptr<Session> scene;
    std::shared_ptr<Build> pending;
    std::string custom;
    bool restart=true,dirty=true,movie=false,pause=false,hud=true;
    float window=1440.f;
    double notifyUntil=0.;
    inline bool requested()const{return opts.layer!=Off;}
    inline bool active()const{return requested()&&scene!=nullptr;}
    void source(int argc,char **argv){
        for(int i=1;i+1<argc;++i)if(strcmp(argv[i],"--climate")==0){custom=argv[i+1];return;}
    }
    void disable(){
        if(scene)scene->drain();
        scene.reset();pending.reset();opts.layer=Off;restart=dirty=true;
    }
    void error(const char *message){
        fprintf(stderr,"Climate • %s\n",message);
        if(movie)exit(2);
        disable();notifyUntil=UCL::seconds()+6.;
    }
    NSString *status()const {
        if(requested()&&!scene)return @"   正在准备校园微气候模拟…";
        if(notifyUntil>0.&&UCL::seconds()<notifyUntil)return @"   微气候暂不可用，已返回普通漫游。请检查 Climate 资源。";
        return nil;
    }
    void edit(NSDictionary *row,bool east){
        movie=true;
        try{
            auto r=Options::parse(row,east);
            if(r.layer==Off){disable();return;}
            if(r.carry)require(active()&&r.compatible(opts),
                   "climate.continue requires the same preceding grid and inputs");
            opts=r;dirty=true;restart=!r.carry;
        }catch(const std::exception& ex){error(ex.what());}
    }
    bool key(int code,bool shift){
        auto before=opts;
        if(code==8){
            opts.layer=Layer((unsigned(opts.layer)+(shift?3u:1u))%4u);
            if(!requested()){disable();return true;}
            notifyUntil=0.;
        }else{
            if(!requested())return false;
            auto& a=opts.input;
            // A manual forcing change starts at the most recently displayed
            // UTC. Changing only the displayed layer never resets temperature.
            if(active()&&!restart&&code!=38){
                a.year=scene->e.inputs.year;a.day=scene->e.inputs.day;
                a.utc=scene->e.inputs.utc;before.input=a;
            }
            switch(code){
                case 11:opts.quad=!opts.quad;break;
                case 38:{
                    constexpr int rates[]={0,15,60,120};
                    int j=0;while(j<3&&opts.sunSeconds!=rates[j])++j;
                    opts.sunSeconds=rates[(j+(shift?3:1))%4];
                    dirty=true;return true;
                }
                case 43:case 47:a.from=wrap(a.from+(code==43?-15.f:15.f),360);break;
                case 27:case 24:a.utc=wrap(a.utc+(code==27?-1.f:1.f)*(shift?.25f:1.f),24.f);break;
                case 41:case 39:a.wind=std::clamp(a.wind+(code==41?-.5f:.5f),0.f,18.f);break;
                case 31:{
                    constexpr float fields[]={0.f,.27f,.5f,.77f,1.f};
                    int j=0;while(j<4&&a.cloud>fields[j])++j;
                    a.cloud=fields[(j+(shift?4:1))%5];break;
                }
                case 16:case 17:disable();return false; // let Y and T keep their original actions
                default:return false;
            }
        }
        if(!opts.compatible(before)||before.layer==Off)restart=true;
        dirty=dirty||restart||opts.layer!=before.layer;
        return true;
    }
    int budget=2;
    void view(bool stop,bool labels,float width,int preset){pause=stop;hud=labels;window=width;budget=UCL::frameBudget(preset);}
    bool begin(Device device,Queue queue,MTLPixelFormat fmt) {
        try {
            if(!scene){
                if(movie)scene=std::make_unique<Session>(Assets::find(custom),device,queue,fmt);
                else if(!pending){
                    auto task=std::make_shared<Build>();pending=task;
                    auto path=custom;
                    dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED,0),^{
                        task->compile(path,device,queue,fmt);
                    });
                    return false;
                }else{
                    if(!pending->done.load(std::memory_order_acquire))return false;
                    if(!pending->result)throw std::runtime_error(pending->reason);
                    scene=std::move(pending->result);pending.reset();
                }
            }
            if(!movie)scene->checkAsync();
            if(dirty){scene->configure(opts,restart,movie);dirty=restart=false;}
            return true;
        }catch(const std::exception& ex){error(ex.what());return false;}
    }
    template<class Frame> void advance(Command cb,Frame& u,float4& flow,bool inside,bool snapshot=false) {
        try{
            scene->prepare(u,opts,movie,pause,hud,inside,window,flow.x,snapshot&&!movie,budget);
            scene->encode(cb,opts,movie);
        }catch(const std::exception& ex){error(ex.what());return;}
        // Lighting uses the solver's actual beam. HDR environment blends and
        // photographic exposure remain illustrative, never the source of data.
        auto& a=scene->e.inputs;
        auto s=UCL::solar(a);
        auto beam=s.beam;
        float sky=simd_smoothstep(-6.3f,9.1f,float(s.elev));
        float blue=1.f-simd_smoothstep(1.f,27.f,float(s.elev));
        float clear=(1.f-a.cloud)*simd_smoothstep(3.f,26.f,float(s.elev));
        if(beam.z<.001f)beam=simd_normalize(simd::float3{beam.x,beam.y,.001f});
        u.cam.eye.w=-1.f;
        u.sun={beam.x,beam.y,beam.z,float(s.DNI)*.00178f};
        u.mood={clear,blue,.053f+sky*(.95f-.095f*a.cloud),1.097f+.776f*sky*(1.f-sky)-.105f*sky};
        auto dir=-UCL::gridVector(a.from);
        flow.y=dir.x;flow.z=dir.y;flow.w=std::min(2.5f,a.wind/4.5f);
    }
    void draw(Encoder p,Texture normals){scene->draw(p,normals);}
    void check()const {
        if(movie&&active()&&scene->e.alarms()!=0){
            fprintf(stderr,"Climate • numerical stability alarm\n");exit(2);
        }
    }
};
} // namespace climate3
