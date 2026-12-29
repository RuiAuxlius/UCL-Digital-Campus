// Project UCL • off-screen Metal rasterizer. Compile with the motion.py wrapper.
// Input is the evaluated Blender triangle archive from motion_export.py.
// Stdout contains tightly packed RGBA8 frames. Diagnostics go only to stderr.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <simd/simd.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <fstream>
#include <string>
#include <algorithm>
#include <chrono>
using namespace simd;
using namespace std;
using B=id<MTLBuffer>;using T=id<MTLTexture>;using P=id<MTLRenderPipelineState>;using D=id<MTLDepthStencilState>;using Pass=id<MTLRenderCommandEncoder>;using Cmd=id<MTLCommandBuffer>;
using Clock=std::chrono::steady_clock;
struct Shot {float4x4 vp,inv;float4 eye;};
struct U {Shot cam;float4x4 shadow;float4 sun;float4 image;float4 mood;};
struct Mesh {uint32_t nv,ni,number,pad;float4 col;};
struct Batch {size_t points,xf,indices;uint32_t ni,number;float4 col;};
static id<MTLDevice> gpu;
static id<MTLLibrary> lib;
static int W=1920,H=1080;
constexpr MTLPixelFormat DEP=MTLPixelFormatDepth32Float,RGB=MTLPixelFormatRGBA16Float,OUT=MTLPixelFormatRGBA8Unorm;
void fail(const string& msg){fprintf(stderr,"motion: %s\n",msg.c_str());exit(2);}
vector<char> file(const string& path){
    ifstream fi(path,ios::binary|ios::ate);if(!fi)fail("cannot read "+path);
    vector<char>b(fi.tellg());fi.seekg(0);fi.read(b.data(),b.size());return b;
}
T surface(int w,int h,MTLPixelFormat format,bool shared=false){
    auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format width:w height:h mipmapped:NO];
    d.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;d.storageMode=shared?MTLStorageModeShared:MTLStorageModePrivate;
    auto t=[gpu newTextureWithDescriptor:d];if(!t)fail("out of memory for framebuffer");return t;
}
T texturePack(const string& path,int w,int h,int count,MTLPixelFormat fmt,bool mip,id<MTLCommandQueue> q){
    auto bytes=file(path);int pitch=w*(fmt==RGB?8:4),frame=pitch*h;
    if(bytes.size()!=size_t(count)*frame)fail("texture size mismatch: "+path);
    auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:mip];
    d.textureType=MTLTextureType2DArray;d.arrayLength=count;d.storageMode=MTLStorageModeShared;d.usage=MTLTextureUsageShaderRead;
    T t=[gpu newTextureWithDescriptor:d];
    for(int i=0;i<count;i++)[t replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 slice:i withBytes:bytes.data()+i*frame bytesPerRow:pitch bytesPerImage:frame];
    if(mip){auto c=[q commandBuffer];auto b=[c blitCommandEncoder];[b generateMipmapsForTexture:t];[b endEncoding];[c commit];[c waitUntilCompleted];}
    return t;
}
P pipeline(NSString* vs,NSString* fs,MTLPixelFormat fmt,bool depth=false,bool extra=false){
    auto d=[MTLRenderPipelineDescriptor new];d.vertexFunction=[lib newFunctionWithName:vs];
    if(fs){d.fragmentFunction=[lib newFunctionWithName:fs];d.colorAttachments[0].pixelFormat=fmt;}
    if(depth)d.depthAttachmentPixelFormat=DEP;if(extra)d.colorAttachments[1].pixelFormat=RGB;
    NSError* err=nil;auto p=[gpu newRenderPipelineStateWithDescriptor:d error:&err];if(!p)fail(err.localizedDescription.UTF8String);return p;
}
D depthTest(bool sun){
    auto d=[MTLDepthStencilDescriptor new];d.depthCompareFunction=sun?MTLCompareFunctionLess:MTLCompareFunctionGreater;d.depthWriteEnabled=YES;return [gpu newDepthStencilStateWithDescriptor:d];
}
Pass begin(Cmd cb,P pipeline,T c0,T c1,T depth,D dep,bool sun=false){
    MTLRenderPassDescriptor* d=[MTLRenderPassDescriptor renderPassDescriptor];
    if(c0){auto c=d.colorAttachments[0];c.texture=c0;c.loadAction=MTLLoadActionClear;c.clearColor=MTLClearColorMake(0,0,0,0);c.storeAction=MTLStoreActionStore;}
    if(c1){auto c=d.colorAttachments[1];c.texture=c1;c.loadAction=MTLLoadActionClear;c.clearColor=MTLClearColorMake(0,0,0,0);c.storeAction=MTLStoreActionStore;}
    if(depth){d.depthAttachment.texture=depth;d.depthAttachment.loadAction=MTLLoadActionClear;
        d.depthAttachment.clearDepth=sun?1:0;d.depthAttachment.storeAction=sun?MTLStoreActionStore:MTLStoreActionDontCare;}
    Pass p=[cb renderCommandEncoderWithDescriptor:d];[p setRenderPipelineState:pipeline];
    if(dep)[p setDepthStencilState:dep];return p;
}
void draw(Pass p,U u,B buf,const vector<Batch>& batches,T sh,T env,T atlas,bool depth){
    [p setVertexBytes:&u length:sizeof(U) atIndex:2];
    if(!depth){[p setFragmentBytes:&u length:sizeof(U) atIndex:2];[p setFragmentTexture:sh atIndex:0];
        [p setFragmentTexture:env atIndex:1];[p setFragmentTexture:atlas atIndex:2];}
    [p setVertexBuffer:buf offset:0 atIndex:0];[p setVertexBuffer:buf offset:0 atIndex:1];
    for(auto const& m:batches){
        // The winter Tilia trees retain the full branching structure.
        if(u.cam.eye.w< -6.5f&&m.col.w==4)continue;
        if(u.image.z>.5&&(m.col.w==1||m.col.w==5||m.col.w==9||m.col.w==12))continue;
        [p setVertexBufferOffset:m.points atIndex:0];[p setVertexBufferOffset:m.xf atIndex:1];
        if(!depth)[p setVertexBytes:&m.col length:16 atIndex:3];
        [p drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:m.ni indexType:MTLIndexTypeUInt32 indexBuffer:buf indexBufferOffset:m.indices instanceCount:m.number];
    }[p endEncoding];
}
float4x4 lightProjection(float3 l){
    float3 tangent=normalize(cross(float3{0,0,1},l));float3 t=cross(l,tangent),center={0,-21,8};
    float4 row1={tangent.x/103,tangent.y/103,tangent.z/103,-dot(center,tangent)/103};
    float4 row2={t.x/103,t.y/103,t.z/103,-dot(center,t)/103};
    float4 row3={-l.x/365,-l.y/365,-l.z/365,.5f+dot(center,l)/365};
    return transpose(float4x4(row1,row2,row3,float4{0,0,0,1}));
}
float smooth(float lo,float hi,float v){v=std::clamp((v-lo)/(hi-lo),0.f,1.f);return v*v*(3-2*v);}
T buildGroundField(id<MTLCommandQueue> queue,P dp,D sz,B buf,const vector<Batch>& batches,int shadowRes){
    // Ground contact field uses a one-off vertical projection of the actual
    // scene, so legs, wheels, furniture and the bases of walls stay grounded
    // even when the occluder is out of shot or hidden behind a leaf.
    int fieldW=std::clamp(shadowRes,3072,6144),fieldH=fieldW*7/17;
    T foot=surface(fieldW,fieldH,MTLPixelFormatR8Unorm);
    {
        T heights=surface(fieldW,fieldH,DEP);
        P shadeFoot=pipeline(@"screenQuad",@"groundContact",MTLPixelFormatR8Unorm);
        U f{};f.shadow=transpose(float4x4(
            float4{1.f/170,0,0,-80.f/170},float4{0,1.f/70,0,30.f/70},
            float4{0,0,1.f/2.9f,-.078f/2.9f},float4{0,0,0,1}));
        Cmd c0=[queue commandBuffer];auto pass=begin(c0,dp,nil,nil,heights,sz,true);
        f.image.z=1; // Omit paving, lawn and asphalt from the occluder pass
        draw(pass,f,buf,batches,nil,nil,nil,true);
        pass=begin(c0,shadeFoot,foot,nil,nil,nil);
        [pass setFragmentTexture:heights atIndex:0];
        [pass drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        [pass endEncoding];[c0 commit];[c0 waitUntilCompleted];
        if(c0.status==MTLCommandBufferStatusError)fail(c0.error.localizedDescription.UTF8String);
    }
    return foot;
}
P precipitationPipeline(MTLPixelFormat fmt){
    auto desc=[MTLRenderPipelineDescriptor new];desc.vertexFunction=[lib newFunctionWithName:@"precip"];
    desc.fragmentFunction=[lib newFunctionWithName:@"precipColour"];
    auto cc=desc.colorAttachments[0];cc.pixelFormat=fmt;cc.blendingEnabled=YES;
    cc.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;cc.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
    cc.sourceAlphaBlendFactor=MTLBlendFactorOne;cc.destinationAlphaBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
    NSError *err=nil;P pipe=[gpu newRenderPipelineStateWithDescriptor:desc error:&err];
    if(!pipe)fail(err.localizedDescription.UTF8String);
    return pipe;
}
void precipitation(Pass p,P pipe,const U &u,T normals,float dt,int weather){
    [p setRenderPipelineState:pipe];[p setVertexBytes:&u length:sizeof(U) atIndex:2];
    [p setVertexBytes:&dt length:sizeof(float) atIndex:4];[p setFragmentTexture:normals atIndex:0];
    [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:6 instanceCount:weather==8?39500:26800];
}
int main(int argc,char** argv){@autoreleasepool{
    if(argc<3)fail("motion CACHE SHADER [-start 1 -end 24 -width 1920 -step 1 -shadow 4096 -exposure 1]");
    string path=string(argv[1])+"/";
    int first=1,last=0,step=1,shadowRes=4096,weather=0;float exposure=1.f;
    for(int i=3;i<argc-1;i+=2){
        string k=argv[i];int n=atoi(argv[i+1]);
        if(k=="-start")first=n;else if(k=="-end")last=n;else if(k=="-width")W=n;
        else if(k=="-step")step=n;else if(k=="-shadow")shadowRes=n;else if(k=="-weather")weather=n;
        else if(k=="-exposure")exposure=atof(argv[i+1]);else fail("unknown switch "+k);
    }
    H=round(W*9./32)*2;
    if(weather<0||weather>8)fail("weather must be between 0 and 8");
    if(W<64||W>7680||step<=0||shadowRes<256||shadowRes>8192)fail("invalid dimensions / step");
    gpu=MTLCreateSystemDefaultDevice();if(!gpu)fail("no Metal device available");
    fprintf(stderr,"Metal: %s • %d × %d output\n",gpu.name.UTF8String,W,H);
    auto queue=[gpu newCommandQueue];
    auto shader=file(argv[2]);NSString* src=[[NSString alloc]initWithBytes:shader.data() length:shader.size() encoding:NSUTF8StringEncoding];
    src=[@"#define UCL_MOTION_STUDIO 1\n" stringByAppendingString:src];
    if(weather>0){
        // Share the seasonal surface and precipitation passes with UCL Walk.
        NSString* folder=[[NSString stringWithUTF8String:argv[2]] stringByDeletingLastPathComponent];
        auto module=[&](NSString* file){
            NSString *full=[folder stringByAppendingPathComponent:file];
            NSString *fragment=[NSString stringWithContentsOfFile:full encoding:NSUTF8StringEncoding error:nullptr];
            if(!fragment)fail(string("Missing Metal module ")+full.UTF8String);
            return fragment;
        };
        NSString *key=@"    c=haze(base*illumination+spec,dist,u);";
        src=[src stringByReplacingOccurrencesOfString:key withString:[module(@"viewer_surface.metal") stringByAppendingString:key]];
        if(weather==6||weather==8)src=[src stringByAppendingString:module(@"viewer_weather.metal")];
    }
    NSError* err=nil;lib=[gpu newLibraryWithSource:src options:nil error:&err];if(!lib)fail(err.localizedDescription.UTF8String);
    P dp=pipeline(@"depthVert",nil,RGB,true),geom=pipeline(@"geomVert",@"opaque",RGB,true,true);
    P mir=pipeline(@"geomVert",@"reflected",RGB,true),ambient=pipeline(@"screenQuad",@"contact",OUT),aa=pipeline(@"screenQuad",@"fx",OUT);
    D z=depthTest(false),sz=depthTest(true);
    P drops=(weather==6||weather==8)?precipitationPipeline(OUT):nil;
    auto track=file(path+"track.ucl");if(track.size()%sizeof(Shot))fail("incorrect camera record size");
    auto ncam=track.size()/sizeof(Shot);if(!last)last=ncam;if(first<1||last<first||last>int(ncam))fail("no such camera sample");
    int fd=open((path+"scene.ucl").c_str(),O_RDONLY);if(fd<0)fail("no scene.ucl");
    struct stat st;fstat(fd,&st);size_t len=st.st_size,pg=getpagesize(),bound=(len+pg-1)/pg*pg;
    auto base=(uint8_t*)mmap(nullptr,bound,PROT_READ|PROT_WRITE,MAP_PRIVATE,fd,0);close(fd);
    if(base==MAP_FAILED||memcmp(base,"UCL444V1",8))fail("unknown or unreadable scene header");
    B buf=[gpu newBufferWithBytesNoCopy:base length:bound options:MTLResourceStorageModeShared deallocator:nil];if(!buf)fail("Metal buffer allocation failed");
    uint32_t nn=((uint32_t*)base)[2];size_t a=16,tri=0;vector<Batch> batches;
    for(uint32_t i=0;i<nn;i++){
        if(a+sizeof(Mesh)>len)fail("truncated scene header");
        Mesh m;memcpy(&m,base+a,sizeof(Mesh));a+=sizeof(Mesh);
        Batch b;b.points=a;a+=16*m.nv;b.xf=a;a+=64*m.number;b.indices=a;a+=4*m.ni;
        b.ni=m.ni;b.number=m.number;b.col=m.col;batches.push_back(b);a=(a+15)/16*16;
        tri+=size_t(m.ni/3)*m.number;
    }
    if(a!=len)fail("scene length mismatch");
    fprintf(stderr,"%zu triangle instances, %u batches, %.1f MB geometry, %zu timeline records\n",tri,nn,len*1e-6,ncam);
    T env=texturePack(path+"skies.ucl",1536,768,3,RGB,false,queue),atlas=texturePack(path+"atlas.ucl",1024,1024,5,OUT,true,queue);
    T foot=buildGroundField(queue,dp,sz,buf,batches,shadowRes);
    T sh=surface(shadowRes,shadowRes,DEP),pos=surface(W,H,RGB),c=surface(W,H,RGB),depth=surface(W,H,DEP);
    T reflection=surface(W/2,H/2,RGB),rd=surface(W/2,H/2,DEP),post=surface(W,H,OUT);
    T final[3]={surface(W,H,OUT,true),surface(W,H,OUT,true),surface(W,H,OUT,true)};
    Cmd commands[3]={nil,nil,nil};
    int frameCount=0;vector<uint8_t> pixels(W*H*4);auto start=Clock::now();bool firstLight=true;
    auto finish=[&](int ix){
        int j=ix%3;Cmd cb=commands[j];[cb waitUntilCompleted];
        if(cb.status==MTLCommandBufferStatusError)fail(cb.error.localizedDescription.UTF8String);
        [final[j] getBytes:pixels.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
        if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())fail("video pipe closed");
        commands[j]=nil;
        if(ix%48==0||ix==frameCount-1){
            double dt=chrono::duration<double>(Clock::now()-start).count();
            fprintf(stderr,"sample %d, %.2f s, %.2f fps, %.2f ms GPU\n",first+ix*step,dt,(ix+1)/dt,(cb.GPUEndTime-cb.GPUStartTime)*1000.);
        }
    };
    for(int frame=first;frame<=last;frame+=step){@autoreleasepool{
        if(frameCount>=3)finish(frameCount-3);
        int slot=frameCount%3;
        U u{};memcpy(&u.cam,track.data()+(frame-1)*sizeof(Shot),sizeof(Shot));
        float t=u.cam.eye.w;
        float3 l=normalize(float3{.45f,-.63f,.86f});float sun=.535f,clear=0,blue=0,light=1;
        // The second walk has 3,840 samples and stays in the selected light.
        if(ncam==1440 && t>=1153)t+=1248;
        bool timeLapse=((ncam==2688||ncam==1440)&&t>=2401&&t<=2688)||weather>0;
        if(timeLapse){
            float f=std::clamp((t-2401)/287.f,0.f,1.f);if(weather>0)f=weather==1?.4f:weather==2?.72f:weather==3?.88f:1.f;
            float ang=2.98f*f-.72f;
            l=normalize(float3{cosf(ang),-sinf(ang),std::max(.11f,sinf((.059f+1.02f*f)*3.14159f))});
            clear=smooth(.0,.28,f)*(1-smooth(.61,.88,f));blue=smooth(.55,.84,f);
            sun=(.53f+1.15f*clear)*(1-smooth(.73,.86,f));
            light=(.86f+.14f*smooth(.0,.31,f))*(1-.956f*smooth(.69,.992f,f));
        }
        if(weather==5){l=normalize(float3{.35f,-.36f,.75f});sun=.16;clear=blue=0;light=.85;}
        if(weather==6){l=normalize(float3{.57f,-.59f,.39f});sun=.065;clear=blue=0;light=.676;}
        if(weather==7){l=normalize(float3{.35f,.63f,.16f});sun=.87;clear=.16;blue=.13;light=.742;}
        if(weather==8){l=normalize(float3{.54f,-.48f,.419f});sun=.142;clear=blue=0;light=.834;}
        if(weather>0)u.cam.eye.w=-float(weather);
        u.mood={clear,blue,light,exposure};u.sun={l.x,l.y,l.z,sun};
        u.shadow=lightProjection(l);u.image={(float)W,(float)H,0,1.58f/shadowRes};
        Cmd cb=[queue commandBuffer];commands[slot]=cb;
        if(firstLight||(timeLapse&&!weather)){auto pass=begin(cb,dp,nil,nil,sh,sz,true);[pass setDepthBias:.000015 slopeScale:1.1 clamp:.002];
            draw(pass,u,buf,batches,nil,nil,nil,true);firstLight=false;}
        u.image.z=1;auto p=begin(cb,mir,reflection,nil,rd,z);draw(p,u,buf,batches,sh,env,atlas,false);
        u.image.z=0;p=begin(cb,geom,c,pos,depth,z);draw(p,u,buf,batches,sh,env,atlas,false);
        p=begin(cb,ambient,post,nil,nil,nil);[p setFragmentBytes:&u length:sizeof(U) atIndex:2];
        [p setFragmentTexture:c atIndex:0];[p setFragmentTexture:pos atIndex:1];[p setFragmentTexture:reflection atIndex:2];[p setFragmentTexture:env atIndex:3];[p setFragmentTexture:foot atIndex:4];
        [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[p endEncoding];
        p=begin(cb,aa,final[slot],nil,nil,nil);[p setFragmentTexture:post atIndex:0];[p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        if(drops)precipitation(p,drops,u,pos,t/24.f,weather);
        [p endEncoding];
        [cb commit];frameCount++;
    }}
    for(int i=std::max(0,frameCount-3);i<frameCount;i++)finish(i);fflush(stdout);
    return 0;
}}
