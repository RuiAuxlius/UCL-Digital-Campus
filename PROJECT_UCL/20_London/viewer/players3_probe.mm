// Offscreen test only. No window or campus import. Build in 20_London.
// xcrun clang++ -std=c++17 -O2 -fobjc-arc -mmacosx-version-min=14.0 -framework Metal -framework Cocoa -framework ImageIO viewer/players3_probe.mm -o /tmp/players3/probe
#import <Cocoa/Cocoa.h>
#define main uclTemplateProgram
#include "../../04_Scripts/motion.mm"
#undef main
#define UCL_PLAYERS3_TEST
#include "players3.hpp"
#ifdef UCL_TRAFFIC3_TEST
#include "traffic3.hpp"
#endif

static const char* fixture=R"TEST(
kernel void testCastPoint(device const CastVertex* v[[buffer(0)]],
                          constant CastPose& pose[[buffer(1)]],
                          device float4* result[[buffer(2)]],uint i[[thread_position_in_grid]]) {
    CastJoint j=castWeights(v[i],pose);
    result[i]=float4(castPoint(float3(v[i].p),j,pose),v[i].material);
}
struct GroundVertex {float4 p [[position]];float3 loc;};
vertex GroundVertex testGround(uint id[[vertex_id]],constant U& u[[buffer(2)]],constant float4& center[[buffer(3)]]) {
    const float2 corners[]={float2(-1,-1),float2(1,-1),float2(-1,1),float2(-1,1),float2(1,-1),float2(1,1)};
    float3 p=center.xyz+float3(corners[id]*270,0);
    return GroundVertex{u.cam.vp*float4(p,1),p};
}
fragment Buff testStone(GroundVertex o[[stage_in]],constant U& u[[buffer(2)]],depth2d<float> sh[[texture(0)]]) {
    float3 up=float3(0,0,1);
    float light=occ(o.loc,up,sh,u);
    float2 tile=abs(fract(o.loc.xy)-.5);
    float3 c=float3(.208,.216,.227)*(.55+.52*light)*(.953+.047*smoothstep(.0,.006,.5-max(tile.x,tile.y)));
    Buff r;r.base=half4(half3(c),0);r.norm=half4(half3(up),half(length(u.cam.eye.xyz-o.loc)));return r;
}
)TEST";

static Shot lens(float3 eye,float3 look,float angle) {
    auto a=normalize(look-eye),r=normalize(cross(a,float3{0,0,1})),u=cross(r,a);
    const float f=1.f/std::tan(angle*.00872664626f);
    auto VP=transpose(float4x4(simd_make_float4(r,-dot(r,eye))*f,simd_make_float4(u,-dot(u,eye))*f,
             float4{0,0,0,.021},simd_make_float4(a,-dot(a,eye))));
    return {VP,inverse(VP),simd_make_float4(eye,1.f)};
}
static float4x4 sun(float3 target,float3 direction) {
    auto a=normalize(cross(float3{0,0,1},direction)),b=cross(direction,a);
    return transpose(float4x4(simd_make_float4(a,-dot(a,target))*.201f,simd_make_float4(b,-dot(b,target))*.201f,
           simd_make_float4(-direction/72.f,.5f+dot(target,direction)/72.f),float4{0,0,0,1}));
}
static Pass pass(Cmd c,T base,T norm,T z) {
    auto d=[MTLRenderPassDescriptor renderPassDescriptor];
    for(auto at:{0,1}) {
        auto image=at?norm:base;
        if(!image)continue;
        auto a=d.colorAttachments[at];
        a.texture=image;a.storeAction=MTLStoreActionStore;a.loadAction=MTLLoadActionClear;
        a.clearColor=MTLClearColorMake(.135,.163,.208,0);
    }
    d.depthAttachment.texture=z;d.depthAttachment.clearDepth=base?0:1;
    d.depthAttachment.loadAction=MTLLoadActionClear;d.depthAttachment.storeAction=MTLStoreActionStore;
    return [c renderCommandEncoderWithDescriptor:d];
}
static void complete(Cmd c) {
    [c commit];[c waitUntilCompleted];
    if(c.status!=MTLCommandBufferStatusCompleted)fail(c.error.localizedDescription.UTF8String?:"buffer");
}
static void dump(T image,string path) {
    size_t w=image.width,h=image.height;
    vector<char> raw(w*h*8);
    [image getBytes:raw.data() bytesPerRow:w*8 fromRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0];
    ofstream(path,ios::binary).write(raw.data(),raw.size());
}
struct Preview {
#ifdef UCL_TRAFFIC3_TEST
    static constexpr int N=768;
#else
    static constexpr int N=512;
#endif
    T shadow=surface(1024,1024,DEP),base=surface(N,N,RGB,true),norm=surface(N,N,RGB),
      depth=surface(N,N,DEP),mirror=surface(N,N,RGB,true);
    P ground=pipeline(@"testGround",@"testStone",RGB,true,true);
    D z=depthTest(false);
    void render(Walkers& crowd,id<MTLCommandQueue> queue,int id,float frame,float angle,float pitch,float focus,float metres,const string& out) {
        U u{};
        crowd.at(u,frame);
        const auto& actor=crowd.figures().at(id);
        const auto& p=actor.pose;
        float yaw=std::atan2(p.axis.y,p.axis.x)+angle*.017453293f;
        float3 centre=p.root.xyz+float3{0,0,focus};
        float3 shift={-std::sin(yaw),std::cos(yaw),0};
        float3 eye=centre+shift*metres+float3{0,0,pitch};
        u.cam=lens(eye,centre,46.f);
        u.mood={0,0,1,0};
        u.image={N,N,0,1.f/1024.f};
        float3 right=normalize(cross(shift,float3{0,0,1}));
        u.sun=simd_make_float4(normalize(shift*.49f-right*.75f+float3{0,0,1.05f}),.83f);
        u.shadow=sun(centre,u.sun.xyz);
        crowd.at(u,frame);
        auto cmd=[queue commandBuffer];
        auto enc=pass(cmd,nil,nil,shadow);
        crowd.draw(enc,u,nil,true);[enc endEncoding];
        u.image.z=1;
        float h=p.axis.w==2.f?.44f:0.f;
        // Tilt toward the reflected figure for this extra smoke test.
        U reflected=u;
        reflected.cam=lens(eye,float3{centre.x,centre.y,.015f-centre.z},49.f);
        enc=pass(cmd,mirror,nil,depth);
        crowd.draw(enc,reflected,shadow,false);[enc endEncoding];
        u.image.z=0;
        enc=pass(cmd,base,norm,depth);
        [enc setRenderPipelineState:ground];[enc setDepthStencilState:z];
        [enc setVertexBytes:&u length:sizeof(U) atIndex:2];[enc setFragmentBytes:&u length:sizeof(U) atIndex:2];
        float4 support=p.root;support.z-=h+.004f;
        [enc setVertexBytes:&support length:16 atIndex:3];[enc setFragmentTexture:shadow atIndex:0];
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:6];
        crowd.draw(enc,u,shadow,false);[enc endEncoding];
        complete(cmd);
        fprintf(stderr,"Actor %d / %.2f • three passes %.2f ms\n",id,frame,(cmd.GPUEndTime-cmd.GPUStartTime)*1.e3);
        dump(base,out+".bin");dump(mirror,out+"_mirror.bin");
    }
};

int main(int argc,char **argv) { @autoreleasepool {
    if(argc<2)return 1;
    string folder=string(argv[1])+"/";
    auto raw=file("../04_Scripts/motion.metal");
    auto cast=file("viewer/players3.metal");
    string source="#define UCL_MOTION_STUDIO 1\n"+string(raw.begin(),raw.end())+"\n"+string(cast.begin(),cast.end())+"\n"+fixture;
#ifdef UCL_TRAFFIC3_TEST
    auto road=file("viewer/traffic3.metal");
    source+="\n"+string(road.begin(),road.end());
#endif
    gpu=MTLCreateSystemDefaultDevice();
    if(!gpu)fail("No Metal GPU");
    NSError* error=nil;
    lib=[gpu newLibraryWithSource:[NSString stringWithUTF8String:source.c_str()] options:nil error:&error];
    if(error)fprintf(stderr,"shader: %s\n",error.localizedDescription.UTF8String);
    if(!lib)fail("shader compile failed");
    Walkers crowd;
    crowd.load(folder+"not_there/");
    U u{};
    crowd.at(u,1.f);
    crowd.draw(nil,u,nil,false);
    if(crowd.count()!=0)fail("Missing bank populated");
    crowd.load(folder);
    if(crowd.count()<1)fail("Missing cast");
    crowd.at(u,1.f);
#ifdef UCL_TRAFFIC3_TEST
    Traffic3 fleet;
    fleet.load(folder);
    if(fleet.count()!=55)fail("Vehicle count");
#endif
    auto queue=[gpu newCommandQueue];
    auto compute=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"testCastPoint"] error:&error];
    if(!compute)fail("check kernel");
    if(argc<3)return 0;
    ifstream spec(argv[2]);
    if(!spec)fail("No check specification");
    string op;
    Preview preview;
    while(spec>>op)@autoreleasepool{
        if(op=="roots") {
            int n;spec>>n;
            ofstream os(folder+"roots.bin",ios::binary);
            for(int i=0;i<n;i++) {
                float t;spec>>t;crowd.at(u,t);
                for(auto& a:crowd.figures())os.write((char*)&a.pose,32);
            }
        } else if(op=="pose") {
            int id;float frame;string name;
            spec>>id>>frame>>name;crowd.at(u,frame);
            const auto& f=crowd.figures().at(id);
            const auto& m=crowd.meshes().at(f.model);
            const auto* index=(const uint32_t*)m.indices.contents;
            size_t n=1+*max_element(index,index+m.info.ni[0]);
            auto buf=[gpu newBufferWithLength:16*n options:MTLResourceStorageModeShared];
            auto cmd=[queue commandBuffer];auto enc=[cmd computeCommandEncoder];
            [enc setComputePipelineState:compute];[enc setBuffer:m.vertices offset:0 atIndex:0];
            [enc setBytes:&f.pose length:sizeof(f.pose) atIndex:1];
            [enc setBuffer:buf offset:0 atIndex:2];
            [enc dispatchThreads:MTLSizeMake(n,1,1) threadsPerThreadgroup:MTLSizeMake(64,1,1)];
            [enc endEncoding];complete(cmd);
            // Distinct vertices are the subset referenced by level zero.
            vector<bool> seen(n);
            ofstream os(folder+name+".xyz",ios::binary);
            const char* points=(const char*)buf.contents;
            for(int j=0;j<m.info.ni[0];j++)if(!seen[index[j]]){
                seen[index[j]]=true;os.write(points+16*index[j],16);
            }
        } else if(op=="still"){
            int id;float frame,yaw,pitch,focus,radius;string name;
            spec>>id>>frame>>yaw>>pitch>>focus>>radius>>name;
            preview.render(crowd,queue,id,frame,yaw,pitch,focus,radius,folder+name);
        } else if(op=="atlas"){
            T tex=crowd.texture();
            size_t side=tex.width;
            vector<uint8_t> rgba(side*side*4);
            [tex getBytes:rgba.data() bytesPerRow:4*side bytesPerImage:4*side*side fromRegion:MTLRegionMake2D(0,0,side,side) mipmapLevel:0 slice:0];
            ofstream(folder+"atlas.rgba",ios::binary).write((char*)rgba.data(),rgba.size());
#ifdef UCL_TRAFFIC3_TEST
        } else if(op=="traffic") {
            int id;float f,angle,pitch,focus,dist;string name;
            spec>>id>>f>>angle>>pitch>>focus>>dist>>name;
            U v{};
            fleet.at(v,f);
            const auto& pose=fleet.poses().at(id).body;
            float t=angle*.017453293f;
            auto target=pose.origin.xyz+float3{0,0,focus};
            auto dir=pose.i.xyz*std::cos(t)+pose.j.xyz*std::sin(t);
            auto eye=target+dir*dist+float3{0,0,pitch};
            v.cam=lens(eye,target,46.f);v.mood={0,0,1,0};v.image={Preview::N,Preview::N,0,1.f/1024.f};
            v.sun=simd_make_float4(normalize(dir*.28f+cross(float3{0,0,1},dir)*.81f+float3{0,0,.92f}),.91f);
            if(name.find("night")!=string::npos){v.mood={0,.52f,.098f,0};v.sun.w=.029f;}
            v.shadow=sun(target,v.sun.xyz);
            v.shadow.columns[0].xy*=.5f; v.shadow.columns[1].xy*=.5f;
            v.shadow.columns[2].xy*=.5f; v.shadow.columns[3].xy*=.5f;
            auto cmd=[queue commandBuffer];
            auto enc=pass(cmd,nil,nil,preview.shadow);fleet.draw(enc,v,nil,true);[enc endEncoding];
            U reflected=v;reflected.image.z=1;
            reflected.cam=lens(eye,float3{target.x,target.y,.015f-target.z},51.f);
            enc=pass(cmd,preview.mirror,nil,preview.depth);
            fleet.draw(enc,reflected,preview.shadow,false);[enc endEncoding];
            enc=pass(cmd,preview.base,preview.norm,preview.depth);
            [enc setRenderPipelineState:preview.ground];[enc setDepthStencilState:preview.z];
            [enc setVertexBytes:&v length:sizeof(U) atIndex:2];[enc setFragmentBytes:&v length:sizeof(U) atIndex:2];
            float4 support=pose.origin;support.z+=.003f;
            [enc setVertexBytes:&support length:16 atIndex:3];[enc setFragmentTexture:preview.shadow atIndex:0];
            [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:6];
            fleet.draw(enc,v,preview.shadow,false);[enc endEncoding];
            complete(cmd);
            fprintf(stderr,"Vehicle %d / %.2f • three passes %.2f ms\n",id,f,(cmd.GPUEndTime-cmd.GPUStartTime)*1.e3);
            dump(preview.base,folder+name+".bin");dump(preview.mirror,folder+name+"_mirror.bin");
        } else if(op=="flow"){
            int count;spec>>count;
            fleet.continuous(true);crowd.continuous(true);
            ofstream os(folder+"traffic_roots.bin",ios::binary);
            ofstream points(folder+"traffic_cycles.bin",ios::binary);
            ofstream signals(folder+"traffic_signal.bin",ios::binary);
            for(int i=0;i<count;i++){
                float f=i+1;
                fleet.at(u,f);crowd.at(u,f);
                for(auto& a:fleet.poses())os.write((char*)&a.body,32);
                for(auto& a:crowd.figures())if(a.pose.axis.w==3.f){
                    points.write((char*)&a.pose,48);
                    const auto& ankle=a.pose.joints[16];
                    points.write((char*)&ankle,32);
                }
                signals.write((char*)&fleet.lamps(),32);
            }
        } else if(op=="clocks"){
            int count;spec>>count;
            fleet.continuous(true);crowd.continuous(true);
            ofstream os(folder+"traffic_clock.bin",ios::binary);
            for(int i=0;i<count;i++){
                float f;spec>>f;
                fleet.at(u,f);crowd.at(u,f);
                for(auto& a:fleet.poses())os.write((char*)&a.body,5*sizeof(ucl_traffic::Pose));
                for(auto& a:crowd.figures())if(a.pose.axis.w==3.f)os.write((char*)&a.pose,offsetof(ucl_people::Pose,room));
            }
        } else if(op=="cars"){
            int live,n;spec>>live>>n;
            fleet.continuous(live);
            ofstream os(folder+(live?"traffic_live.bin":"traffic_original.bin"),ios::binary);
            for(int j=0;j<n;j++){
                float t;spec>>t;fleet.at(u,t);
                for(auto& a:fleet.poses())os.write((char*)&a.body,5*sizeof(ucl_traffic::Pose));
                os.write((char*)&fleet.lamps(),sizeof(ucl_traffic::Signal));
            }
#endif
        } else fail("Unknown probe command");
    }
    return 0;
}}

