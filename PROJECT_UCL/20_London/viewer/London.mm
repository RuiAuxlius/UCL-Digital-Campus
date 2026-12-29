// PROJECT UCL  /  London · walk, film and offscreen application
#import <Cocoa/Cocoa.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>
#import <MetalKit/MetalKit.h>
#import <QuartzCore/QuartzCore.h>
#include "climate3.hpp"
#define main offlineMotionMethod
#include "../../04_Scripts/motion.mm"
#undef main
#include "walk3.hpp"
#include "support3.hpp"
#include "sight3.hpp"
#include "sun3.hpp"
#include "wind3.hpp"
#include "hearing3.hpp"
static climate3::Overlay climateLayer;
#include "players3.hpp"
#include "traffic3.hpp"
#include "lamps3.hpp"
#include "sound3.hpp"
#include "guide3.hpp"
static bool eastCampus=false;
// Explicit offline capture. Interactive presentation stays at its original aspect.
static bool portraitPlate15=false;
static dispatch_semaphore_t throttle;
#include "lap3.hpp"
#include "stride3.hpp"
#include "pupil15.hpp"
#include "track3.hpp"
#include "refresh3.hpp"

struct Emitter {float4 location,direction,colour;};
struct Fixtures {float4 counts;Emitter lights[20];};
struct Mark {int key;string title;Shot frame;};
struct Walk {int key;string title;Track3 frames;};
vector<Mark> marks;
vector<Walk> walks;
vector<Emitter> fixtures;

static int findView(int key){for(int i=0;i<marks.size();i++)if(marks[i].key==key)return i;return -1;}
static int findWalk(int key){for(int i=0;i<walks.size();i++)if(walks[i].key==key)return i;return -1;}
static float3 vec3(NSArray* a){return {[a[0] floatValue],[a[1] floatValue],[a[2] floatValue]};}
static vector<Shot> readTrack(string path,int expected){
    auto raw=file(path);if(expected<=0||raw.size()!=expected*sizeof(Shot))fail("Invalid shot count in "+path);
    vector<Shot> v(expected);memcpy(v.data(),raw.data(),raw.size());return v;
}
static void readMetadata(NSString *folder,const string& path){
    NSData *data=[NSData dataWithContentsOfFile:[folder stringByAppendingPathComponent:@"inside.json"]];
    if(!data)fail("Missing data/inside.json");
    NSDictionary *dict=[NSJSONSerialization JSONObjectWithData:data options:0 error:nullptr];
    eastCampus=[dict[@"site"]isEqual:@"east"];
    if([dict[@"schema"] intValue]!=3)fail("Unsupported metadata version");
    NSArray *shots=dict[@"shots"];auto views=readTrack(path+"bookmarks.ucl",(int)shots.count);
    for(NSDictionary *s in shots){
        marks.push_back({[s[@"id"] intValue],[s[@"name"] UTF8String],views[marks.size()]});
    }
    for(NSDictionary *s in dict[@"walks"]){
        int key=[s[@"id"] intValue];
        Track3 t;
        if(!t.open([folder stringByAppendingPathComponent:s[@"file"]],[s[@"frames"] intValue],key))
            fail("Invalid route / "+string([s[@"file"] UTF8String]));
        walks.push_back({key,[s[@"name"] UTF8String],std::move(t)});
    }
    for(NSArray *s in dict[@"lights"]){
        auto x=vec3(s[1]),z=vec3(s[5])-x,c=vec3(s[6]);z=length(z)<.001f?float3{0,0,-1}:normalize(z);
        float watts=[s[2] floatValue],area=[s[3] floatValue]*[s[4] floatValue];
        fixtures.push_back({{x.x,x.y,x.z,watts*.02f},{z.x,z.y,z.z,area},{c.x,c.y,c.z,0}});
    }
    if(walks.empty()||marks.empty())fail("No named cameras in this package");
    fprintf(stderr,"%zu views • %zu routes • %zu practical lights\n",marks.size(),walks.size(),fixtures.size());
}
static P glassPipe(){
    auto d=[MTLRenderPipelineDescriptor new];d.vertexFunction=[lib newFunctionWithName:@"geomVert"];
    d.fragmentFunction=[lib newFunctionWithName:@"glass"];
    auto c=d.colorAttachments[0];c.pixelFormat=RGB;c.blendingEnabled=YES;
    c.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;c.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
    c.writeMask=MTLColorWriteMaskRed|MTLColorWriteMaskGreen|MTLColorWriteMaskBlue;
    d.colorAttachments[1].pixelFormat=RGB;d.colorAttachments[1].writeMask=MTLColorWriteMaskNone;d.depthAttachmentPixelFormat=DEP;
    NSError* err=nil;auto p=[gpu newRenderPipelineStateWithDescriptor:d error:&err];if(!p)fail(err.localizedDescription.UTF8String);return p;
}
#include "focus3.hpp"
#if UCL_VENUES_16
#include "gordon16.hpp"
#endif
struct World {
#if UCL_VENUES_16
    Gordon16 coated;
#endif
    Optics3 optic;
    void size(int width){
        W=width;H=portraitPlate15?W*16/9:W*9/16;
        resting=false;
        auto& a=optic.active();
        if(a.width!=W||a.height!=H){a.size(W,H);optic.serial=0;}
        normals=a.normals;col=a.col;depth=a.depth;
        reflection=a.reflection;reflectDepth=a.reflectDepth;post=a.post;
        if(quality<2){
         float tol=optic.snapshot?0.f:optic.still?.46f:optic.preset==1?1.08f:optic.preset==2?.61f:.80f;
         if(cull.tolerance!=tol)cull.oldMode=-1;
         cull.tolerance=tol;cull.lean=optic.preset==1;
         cull.fidelity=optic.snapshot?2:quality;
         cull.cruising=!optic.still&&!optic.snapshot;
         lamps.quality(optic.still||optic.snapshot?2:1);
        }
    }
    // Only a dormant, non-key window may shed its presentation buffers.
    // Every encoding uses a retained command buffer. The model, analytic
    // fields, shadow maps, navigation clock and audio positions stay resident.
    bool resting=false;
    void parkSurfaces(){
        if(resting||quality>=2||optic.snapshot)return;
        normals=nil;col=nil;depth=nil;reflection=nil;reflectDepth=nil;post=nil;
        optic.cruise={};optic.study={};optic.print={};
        optic.motion.trail[0]=nil;optic.motion.trail[1]=nil;
        optic.motion.width=0;optic.motion.reset();
        optic.serial=0;optic.lastMode=-1;
#if UCL_VENUES_16
        coated.park();
#endif
        resting=true;
    }
    id<MTLCommandQueue> queue;
    P mirrorEarly=nil;bool useMirrorClip=false;
    P shPipe,geometry,mirrorPipe,ambient,antialias,drops;D dep,shadowDep;
    T sh,normals,col,depth,reflection,reflectDepth,post,env,atlas,foot;

    vector<Batch> batches;B buf;P glass;D glassDepth;Visibility cull;
    T room,heights;P paintRoom;float4 floorBox={0,0,-100,0};
    float3 centre={0,-21,8};float frameTime=0;
    T shadowBase,animatedShadow;
    bool hingeReference=false;
    float oakClockOffset=0.f;
    float4x4 cachedProjection{};
    float shadowSpan=110,solarHour=-1,exposure=1.;
    double gpuSeconds=0.;
    bool live=false;
    WindCoupling3 localWind;
    ListeningPost3 postMic;
    Walkers crowd;Traffic3 fleet;Lamps3 lamps;
    int quality=1,shadowRoute=0;
    float clothFootprint=.52f;
    int shadowSize=2944;int modeLast=-1,oldBucket=-1;float3 oldSun={0,0,1};
    void load(NSString *folder,NSString *source,MTLPixelFormat fmt){
        string path=string(folder.fileSystemRepresentation)+"/";
        gpu=MTLCreateSystemDefaultDevice();if(!gpu)fail("Requires Metal on Apple silicon.");
        queue=[gpu newCommandQueue];
        NSError* err=nil;NSString* text=[NSString stringWithContentsOfFile:source encoding:NSUTF8StringEncoding error:&err];
        if(!text)fail(err.localizedDescription.UTF8String);
        text=[@"#define UCL_MOTION_STUDIO 1\n" stringByAppendingString:text];
        lib=[gpu newLibraryWithSource:text options:nil error:&err];if(!lib)fail(err.localizedDescription.UTF8String);
        shPipe=pipeline(@"depthVert",nil,RGB,true);geometry=pipeline(@"geomVert",@"opaque",RGB,true,true);
        mirrorPipe=pipeline(@"geomVert",@"reflected",RGB,true);ambient=pipeline(@"screenQuad",@"contact",OUT);antialias=pipeline(@"screenQuad",@"fx",fmt);
        if([lib newFunctionWithName:@"mirrorFront"])mirrorEarly=pipeline(@"mirrorFront",@"mirrorLight",RGB,true);
        drops=precipitationPipeline(fmt);
        dep=depthTest(false);shadowDep=depthTest(true);

        glass=glassPipe();
        auto dd=[MTLDepthStencilDescriptor new];dd.depthCompareFunction=MTLCompareFunctionGreaterEqual;dd.depthWriteEnabled=NO;glassDepth=[gpu newDepthStencilStateWithDescriptor:dd];
        readMetadata(folder,path);throttle=dispatch_semaphore_create(2);
        int fd=open((path+"scene.ucl").c_str(),O_RDONLY);if(fd<0)fail("No data/scene.ucl");
        struct stat st{};fstat(fd,&st);size_t len=st.st_size,pg=getpagesize(),bound=(len+pg-1)/pg*pg;
        auto bytes=(uint8_t*)mmap(nullptr,bound,PROT_READ|PROT_WRITE,MAP_PRIVATE,fd,0);close(fd);
        if(bytes==MAP_FAILED||len<16||memcmp(bytes,"UCL444V1",8))fail("Unknown scene format");
        buf=[gpu newBufferWithBytesNoCopy:bytes length:bound options:MTLResourceStorageModeShared deallocator:nil];
        if(!buf)fail("Allocation failed.");
        auto nn=((uint32_t*)bytes)[2];size_t off=16,nt=0;
        for(uint32_t i=0;i<nn;i++){
            if(off+sizeof(Mesh)>len)fail("Incomplete scene header");
            Mesh m;memcpy(&m,bytes+off,sizeof(m));off+=sizeof(m);Batch b;
            if(!m.nv||!m.number||!m.ni||m.ni%3u)fail("Invalid triangle or placement count");
            b.points=off;off+=size_t(16)*m.nv;b.xf=off;off+=size_t(64)*m.number;
            b.indices=off;off+=size_t(4)*m.ni;b.ni=m.ni;b.number=m.number;b.col=m.col;
            off=(off+15)/16*16;if(off>len)fail("Incomplete mesh");
            // Cover and relief now also read indices on the CPU.
            auto faces=(const uint32_t*)(bytes+b.indices);
            if(*std::max_element(faces,faces+m.ni)>=m.nv)fail("Archive index outside vertex table");
            nt+=size_t(m.ni/3)*m.number;batches.push_back(b);
        }
        if(off!=len||!nn)fail("No usable geometry");

        fprintf(stderr,"UCL London • %s • %zu triangles in %zu batches\n",gpu.name.UTF8String,nt,batches.size());
        if(!worldGrid.load(path)||worldGrid.archiveBytes()!=len)fail("Use the matching walk3.ucl and scene.ucl.");
        cull.fidelity=quality;cull.build(bytes,batches);
#if UCL_VENUES_16
        coated.index(cull);
#endif
        crowd.load(path);fleet.load(path);live=!eastCampus;
        if(!lamps.load(path))fail("Lamp field not found");
        lamps.quality(quality);
        if(W>=2560)shadowSize=4096;else if(quality==0)shadowSize=2048;
        env=texturePack(path+"skies.ucl",1536,768,3,RGB,false,queue);atlas=texturePack(path+"atlas.ucl",1024,1024,eastCampus?5:11,OUT,true,queue);
        fleet.environment(env);
        foot=buildGroundField(queue,shPipe,shadowDep,buf,cull.staticLand,shadowSize);
        int roomWidth=1024;
#if UCL_VENUES_16
        if(!eastCampus&&quality>=2)roomWidth=W>=2560?2304:1536;
#endif
        room=surface(roomWidth,roomWidth,MTLPixelFormatR8Unorm);
        heights=surface(roomWidth,roomWidth,DEP);paintRoom=pipeline(@"screenQuad",@"roomContact",MTLPixelFormatR8Unorm);
        shadowBase=surface(shadowSize,shadowSize,DEP);if(live)animatedShadow=surface(shadowSize,shadowSize,DEP);
        if(quality<2)optic.load(fmt);
        size(W);
    }
    float4 contacts(Cmd cb,float3 eye,bool inside){
        float z=ucl_shade3::floor(worldGrid,eye.x,eye.y,eye.z-1.63f,inside);
#if UCL_VENUES_16
        // Stable slab heights at the three rooms where a raised step, a
        // movable chair or an instrument lies beneath the handheld camera.
        if(!eastCampus){
           if(fabsf(eye.x)<11.52f&&eye.y>37.91f&&eye.y<54.136f&&eye.z>1.69f&&eye.z<5.84f)z=1.228f;
           if(eye.x>8.f&&eye.x<14.18f&&eye.y>82.59f&&eye.y<88.192f&&eye.z>2.6f&&eye.z<4.45f)z=1.798f;
           if(eye.x>21.62f&&eye.x<46.787f&&eye.y>73.91f&&eye.y<85.736f&&eye.z>.671f&&eye.z<2.86f)z=.045f;
           if(eye.x> -9.433f&&eye.x<6.557f&&eye.y>69.517f&&eye.y<73.891f&&eye.z>1.193f&&eye.z<3.61f)z=1.142f;
        }
#endif
        if(z< -500.f)return {0,0,0,0};
        if(floorBox.w>.5f&&ucl_shade3::current(floorBox.z,z,distance(eye.xy,floorBox.xy)))return floorBox;
        float x=roundf(eye.x/8)*8,y=roundf(eye.y/8)*8;
        float use=1.f;
#if UCL_VENUES_16
        if(!eastCampus&&x>-19.f&&x<58.f&&y>=32.f&&y<94.f)use=2.f;
#endif
        floorBox={x,y,z,use};
        U f{};f.shadow=transpose(float4x4(float4{1.f/22,0,0,-x/22},float4{0,1.f/22,0,-y/22},
            float4{0,0,1.f/2.57f,-(z+.047f)/2.57f},float4{0,0,0,1}));
#if UCL_VENUES_16
        // The 279 mm rostrum top is a second shadow receiving plane.
        // This flag is local to the orthographic floor-depth render.
        if(!eastCampus&&fabsf(z-1.228f)<.011f&&fabsf(x)<16.4f&&y>=32.f&&y<=64.f)f.image.w=-279.f;
#endif
        auto floor=begin(cb,shPipe,nil,nil,heights,shadowDep,true);
        vector<Batch> local;
        for(const auto& sector:cull.sectors){
          auto away=simd::abs(sector.centre-float3{x,y,z+1.28f});
          if(away.x>22+sector.radius||away.y>22+sector.radius||away.z>1.30f+sector.radius)continue;
          for(unsigned j=sector.a;j<sector.b;j++){
            const auto &q=cull.list[j];
            auto d=simd::abs(q.center-float3{x,y,z+1.28f});
            if((q.flags&(Town|Foliage|Blossom))||d.x>22+q.radius||d.y>22+q.radius||d.z>1.30f+q.radius||q.part.col.w==14||q.part.col.w==4)continue;
            cull.push(local,q.part);
          }
        }
        draw(floor,f,buf,local,nil,nil,nil,true);
        auto painter=begin(cb,paintRoom,room,nil,nil,nil);
        [painter setFragmentTexture:heights atIndex:0];
        [painter drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[painter endEncoding];
        return floorBox;
    }
#include "passes3.hpp"
};
static World map3D;
struct Navigation {
    float3 eye={0,-45.2,1.63};float yaw=0,pitch=.153f,fov=1.33f;int weather=0;
    bool guide=false,flying=false,playing=false,hud=true,keys[128]={};double playhead=0;
    float stride=0,walkbob=0,foot=0;
    // The controller lands immediately. Blend only the camera-to-eye offset.
    float eyeGap=0.f,settle=0.f;
    static constexpr float settleTime=.28f;
    int markIndex=0,walkIndex=0,pace=0;
    bool precise=false;
    float speed(bool fast)const{
        if(precise)return flying?2.4f:1.32f;
        if(flying)return fast?32.f:8.f;
        const float walk[3]={3.8f,6.2f,1.55f},run[3]={8.6f,14.f,3.61f};
        return fast?run[pace]:walk[pace];
    }
    void tick(double elapsed,bool fast,bool slow){
        precise=slow;
        // Resolve turns and eye easing in short time steps even across slow
        // encoders. The collision solver additionally divides travel at 55 mm.
        double duration=std::clamp(elapsed,0.,.25);
        if(duration<=0)return;
        int n=std::max(1,int(ceil(duration*36.)));
        for(int j=0;j<n;j++)integrate(float(duration/n),fast);
    }
    const Track3& route()const{return walks[walkIndex].frames;}
    Shot now(){
        if(playing)return stride3::position(route(),walks[walkIndex].key,eastCampus,playhead);
        float t=settle/settleTime;
        float drift=eyeGap*(t*t*(3.f-2.f*t));
        const float3 pos=eye+float3{0,0,walkbob+drift};
        float3 forward={sinf(yaw)*cosf(pitch),cosf(yaw)*cosf(pitch),sinf(pitch)};
        float3 side={cosf(yaw),-sinf(yaw),0};float3 up=cross(side,forward);
        float4x4 iv(float4{side.x,side.y,side.z,0},float4{up.x,up.y,up.z,0},float4{-forward.x,-forward.y,-forward.z,0},float4{pos.x,pos.y,pos.z,1});
        float n=.042f,f=4000.f,r=1.f/tanf(.5*fov);
        float4x4 proj(float4{r,0,0,0},float4{0,r*(16.f/9.f),0,0},float4{0,0,n/(f-n),-1},float4{0,0,f*n/(f-n),0});
        Shot q{};q.vp=proj*inverse(iv);q.inv=inverse(q.vp);q.eye={pos.x,pos.y,pos.z,0.f};return q;
    }
    bool land(float maxdrop){
        float z=worldGrid.level(eye.x,eye.y,eye.z-1.63f,maxdrop,.31f);
        if(z< -500||!worldGrid.clear(eye.x,eye.y,z))return false;
        foot=z;eye.z=z+1.63f;flying=false;return true;
    }
    void enter(Shot s){
        playing=false;walkbob=0;settle=eyeGap=0.f;eye=s.eye.xyz;
        float4 p=s.inv*float4{0,0,.005,1},w=s.inv*float4{1,0,.005,1};
        auto dir=normalize(p.xyz/p.w-eye),edge=normalize(w.xyz/w.w-eye);
        pitch=asinf(std::clamp(dir.z,-.99999f,.99999f));yaw=atan2f(dir.x,dir.y);
        fov=std::clamp(2.f*acosf(std::clamp(dot(dir,edge),.01f,1.f)),.23f,2.17f);
        flying=true;land(.52f);
    }
    void handoff(const Shot& q){
        enter(q);
        if(!flying&&fabsf(q.eye.z-eye.z)<.265f){
            eyeGap=q.eye.z-eye.z;settle=settleTime;
        }
    }
    void stop(){if(playing)handoff(now());}
    void look(float dx,float dy){stop();yaw+=dx;pitch=std::clamp(pitch+dy,-1.56f,1.56f);}
    void bookmark(int index){
        if(index<0||index>=marks.size())return;
        markIndex=index;enter(marks[index].frame);
        float best=1.e12f;
        for(int i=0;i<walks.size();i++){
            if(stride3::itinerary(walks[i].key)||walks[i].key==120||walks[i].key==28||walks[i].key==1799)continue;
            for(const auto& pt:walks[i].frames.nearby){
                auto d=pt-eye;
                float delta=dot(d,d)+d.z*d.z;
                if(delta<best){best=delta;walkIndex=i;}
            }
        }
        playhead=0;
    }
    void play(int index){
        if(index<0||index>=walks.size())return;
        walkIndex=index;playing=true;playhead=0;walkbob=0;
    }
    void mode(){
        stop();if(!flying){flying=true;walkbob=0;}else land(500);
    }
    void input(int k){
        const int ns[]={18,19,20,21,23,22,26,28,25,29};
        const int ids[]={1,2,42,45,46,50,58,62,66,72};
        for(int j=0;j<10;j++)if(k==ns[j]){bookmark(findView(ids[j]));return;}
        if(k==33||k==30){bookmark((markIndex+(k==30?1:-1)+int(marks.size()))%marks.size());return;}
        if(k==46||k==45){play((walkIndex+(k==46?1:-1)+int(walks.size()))%walks.size());return;}
        if(k==35||k==49){if(playing)stop();else playing=true;return;}
        if(k==9){play(eastCampus?0:findWalk(1799));return;}
        if(k==38||k==40){
            double n=double(route().size());
            double cursor=playhead+(k==38?-240:240);
            playhead=stride3::itinerary(walks[walkIndex].key)?std::clamp(cursor,0.,n-1.):fmod(cursor+n,n);
            playing=true;return;
        }
        if(k==3){mode();return;}if(k==17){weather=(weather+1)%10;return;}
        if(k==5){guide=!guide;return;}if(k==4){guide=false;hud=!hud;return;}if(k==15){bookmark(findView(2));return;}
        if(k==53){if(guide)guide=false;else if(playing)stop();else hud=!hud;return;}
        if(k<=2||k==13||k>=123||k==12||k==14)stop();
        if(k==12||k==14)flying=true;
    }
    void integrate(float dt,bool fast){
        if(playing){
            double n=double(route().size());
            if(!stride3::itinerary(walks[walkIndex].key)){playhead=fmod(playhead+24*dt,n);return;}
            // Faster crossings on request. Retain the final station rather
            // than wrapping a multi-building walk to the far end of town.
            playhead+=24.*dt*(precise?.5:(fast?2.:1.));
            if(playhead>=n-1.){
                auto end=route()[route().size()-1];
                playhead=0;handoff(end);
            }
            return;
        }
        if(settle>0.f)settle=std::max(0.f,settle-dt);
        if(keys[124]||keys[123]||keys[125]||keys[126])look((keys[124]-keys[123])*dt*1.40,(keys[126]-keys[125])*dt*1.16);
        float f=keys[13]-keys[1],r=keys[2]-keys[0],z=keys[14]-keys[12];
        float len=std::max(1.f,hypotf(f,r));f/=len;r/=len;
        float vel=speed(fast);
        float dx=dt*vel*(sinf(yaw)*f+cosf(yaw)*r),dy=dt*vel*(cosf(yaw)*f-sinf(yaw)*r);
        if(flying){
            eye.x=std::clamp(eye.x+dx,-1400.f,1400.f);eye.y=std::clamp(eye.y+dy,-1400.f,1400.f);
            eye.z=std::clamp(eye.z+dt*vel*z,-17.f,1100.f);walkbob=0;return;
        }
        float3 initial=eye;
        ucl_walk3::V stance{eye.x,eye.y,foot};
        worldGrid.walk(stance,dx,dy);
        eye.x=stance.x;eye.y=stance.y;foot=stance.z;
        bool moving=distance(initial,eye)>.0001f;
        eye.z+=(foot+1.63f-eye.z)*(1.-expf(-dt*21.f));stride+=distance(initial,eye)*std::min(7.02f,14.f/vel);
        walkbob+=(.005f*sinf(stride)*moving-walkbob)*(1.-expf(-dt*13.f));
    }
};
static Navigation nav;

#include "dispatch3.hpp"
#include "measure3.hpp"
struct Capture {
    T target;vector<unsigned char> pixels;
    Capture():target(surface(W,H,OUT,true)),pixels(W*H*4){}
    void shot(Shot q,int mood,NSString* dst=nil){
        @autoreleasepool{
            if(mood<0||mood>9)fail("Invalid mood 0–9");
            map3D.render(q,mood,target);
            [target getBytes:pixels.data() bytesPerRow:4*W fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
            if(!dst){
                if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())fail("Video write failed");
                return;
            }
            NSBitmapImageRep *image=[[NSBitmapImageRep alloc] initWithBitmapDataPlanes:nil pixelsWide:W pixelsHigh:H bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:W*4 bitsPerPixel:32];
            memcpy(image.bitmapData,pixels.data(),pixels.size());
            NSData* output=[image representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
            if(![output writeToFile:dst atomically:YES])fail("PNG write failed");
        }
    }
    void still(int key,int mood,NSString* dst){
        int ix=findView(key);if(ix<0)fail("Unknown bookmark ID "+to_string(key));
        shot(marks[ix].frame,mood,dst);
    }
    Shot position(int key,int frame){
        int i=findWalk(key);if(i<0)fail("Unknown route "+to_string(key));
        if(frame<1||frame>walks[i].frames.size())fail("Frame out of route");
        return walks[i].frames[frame-1];
    }
    void run(NSString* sheet){
        NSData *data=[NSData dataWithContentsOfFile:sheet];if(!data)fail("Missing request file");
        NSError* err=nil;
        NSArray* line=[NSJSONSerialization JSONObjectWithData:data options:0 error:&err];
        if(![line isKindOfClass:NSArray.class]||!line.count)fail("Expected a list of views");
        for(NSDictionary* r in line) @autoreleasepool{
            int key=[r[@"id"]intValue],first=[r[@"first"]intValue],last=[r[@"last"]intValue],sky=[r[@"weather"]intValue];
            bool moving=first>0;
            map3D.shadowRoute=moving?key:0;
            if(!moving)first=1;if(!last)last=first;
            if(last<first)fail("Frame span is negative");
            int ix=moving?findWalk(key):findView(key);
            if(ix<0)fail("Unknown ID "+to_string(key));
            NSString* path=r[@"path"];
            // takeTime is measured from source frame 1, so that resumable
            // subsequences retain the same timing at either side of a join.
            float offset=[(r[@"seconds"]?:r[@"takeTime"]) floatValue];
            auto start=CACurrentMediaTime();double total=0;
            float from=[r[@"utc"]isKindOfClass:NSNumber.class]?[r[@"utc"] floatValue]:-1.f;
            float to=r[@"until"]?[r[@"until"] floatValue]:from;
            if(r[@"climate"]||climateLayer.requested())climateLayer.edit(r,eastCampus);
            map3D.postMic.enabled=map3D.postMic.test=[r[@"listener"]boolValue];
            // The film uses multiple thin-lens positions within one finite
            // exposure. Reset on *every* frame and at every cut. Tests,
            // interactive control and single-tap archive jobs are unchanged.
            int taps=r[@"taps"]?[r[@"taps"]intValue]:1;
            if(taps!=1&&taps!=4&&taps!=8)fail("Use one, four or eight exposure samples");
            float stop=[r[@"stop"]floatValue];simd::float3 plane={0,0,0};
            if(stop>0.f){
                NSArray *q=r[@"sharp"];
                if(q.count!=3||stop<1.4f||stop>32.f)fail("Expected a 3D focus point and f-number");
                plane={[q[0]floatValue],[q[1]floatValue],[q[2]floatValue]};
            }
            float shutter=r[@"shutter"]?[r[@"shutter"]floatValue]:.375f;
            if(shutter<0.f||shutter>1.f)fail("Shutter outside the frame");
            if(taps>1&&(climateLayer.requested()||[r[@"observations"]boolValue]))fail("Use one sample on scientific captures");
            if(taps>1&&!map3D.optic.gather)map3D.optic.load(OUT);
            map3D.optic.snapshot=taps>1;
            bool continuous=![r[@"baked"]boolValue];
            bool reference=[r[@"fullGateShadow"]boolValue];
            if(reference!=map3D.hingeReference){map3D.hingeReference=reference;map3D.modeLast=-1;}
            gate15::iron.command=r[@"iron"]?[r[@"iron"] floatValue]:-1.f;
            if(gate15::iron.command!=-1.f&&gate15::iron.parts.size()<2)fail("No Malet hinges in source");
            gate15::gate.command=r[@"gate"]?[r[@"gate"] floatValue]:-1.f;
            // Set the crowd call time and the first door cue independently.
            map3D.oakClockOffset=r[@"oakClockOffset"]?[r[@"oakClockOffset"]floatValue]:0.f;
            if(gate15::gate.command!=-1.f&&gate15::gate.parts.size()<2)fail("No hinged leaves in source");
            map3D.crowd.continuous(continuous);map3D.fleet.continuous(continuous);
            map3D.exposure=exp2f([r[@"ev"]floatValue]);
            fprintf(stderr,"Load %s %d • %d–%d, mode %d, %d × %d\n",moving?"route":"view",key,first,last,sky,W,H);
            climate3::FieldTrace samples;
            bool trace=[r[@"observations"]boolValue];
            for(int k=first;k<=last;k++)@autoreleasepool{
                map3D.solarHour=from+(to-from)*(float(k-first)/std::max(1,last-first));
                map3D.frameTime=offset+(k-(r[@"seconds"]?first:1))/24.f;
                auto cam=moving?position(key,k):marks[ix].frame;
                NSString* dst=path?[path stringByReplacingOccurrencesOfString:@"{frame}" withString:[NSString stringWithFormat:@"%05d",k]]:nil;
                map3D.optic.serial=0;
                const float frameTime=map3D.frameTime;
                for(int tap=0;tap<taps;tap++)@autoreleasepool{
                    // Midpoint quadrature, symmetrically paired with the
                    // rotated subpixel offsets in focus3. A new actor pose
                    // and a new rigid camera are evaluated at each time.
                    float sign=tap%2==0?-1.f:1.f;
                    float tick=sign*(tap/2+.5f)*shutter/float(taps);
                    if(taps==1)tick=0.f;
                    Shot sub=cam;
                    if(moving && tick!=0.f){
                        int ix2=k+(tick>0.f?1:-1);
                        if(ix2>=1 && ix2<=walks[ix].frames.size())
                            sub=stride3::fractional(cam,position(key,ix2),fabsf(tick),true);
                    }
                    sub=pupil15::integrate(sub,plane,stop,taps,tap,portraitPlate15);
                    map3D.frameTime=std::max(0.f,frameTime+tick/24.f);
                    if(tap+1==taps)shot(sub,sky,dst);
                    else map3D.render(sub,sky,target);
                    total+=map3D.gpuSeconds;
                }
                map3D.frameTime=frameTime;
                if(trace)samples.log(climateLayer,k);
                if(k==first||k==last||(k-first+1)%72==0){
                 auto elapsed=CACurrentMediaTime()-start;
                 fprintf(stderr,"CAM %04d • %5d • %4zu + %4zu draws, %5.2f M + %.2f M tris • %.2f fps, %.1f ms GPU\n",
                   key,k,map3D.cull.visible.size(),map3D.cull.mirrors.size(),map3D.cull.drawFaces*1.e-6,map3D.cull.mirrorFaces*1.e-6,
                   double(k-first+1)/elapsed,1000.*total/(k-first+1));
                }
            }
        }
    }
};
static void probeInterface(){
 [NSApplication sharedApplication];[NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
 auto v=[[CampusView alloc]initWithFrame:NSMakeRect(0,0,1264,711) device:gpu];
 v.paused=YES;v.drawableSize=CGSizeMake(W,H);
 [v arrange];[v updateHUD:nav.now()];
 goto3(1,walks[0].key,46);
 if(!nav.playing||nav.playhead!=46.)fail("No guide jump");
 goto3(2,walks[0].key,62);if(nav.playing)fail("Jump did not pause");
 goto3(0,marks.back().key,0);if(nav.markIndex!=marks.size()-1)fail("No bookmark jump");
 [v.guide search:eastCampus?@"Marshgate":@"Japanese Garden"];[v.guide dismiss];
 nav.bookmark(findView(2));[v updateHUD:nav.now()];
 if(soundscape.enabled())fail("Sound should start muted");
 // Validate the X-key layout without activating a window or sending input.
 v.stats=YES;v.refreshed=0;v.measured=53;
 refresh3->show(true);auto counter=refresh3->ticket();auto now=CACurrentMediaTime();
 for(int k=0;k<=60;++k){
  refresh3->display(counter,now-1.+k/60.);refresh3->complete(counter,now-1.+k/60.,.017);
 }
 [v updateHUD:nav.now()];
 if(v.cadence.hidden||![v.cadence.stringValue containsString:@"屏幕 60 fps"]||
    ![v.cadence.stringValue containsString:@"GPU 17.0 ms"]||
    v.cadence.intrinsicContentSize.width>v.cadence.frame.size.width)
    fail("Presentation overlay test");
 v.stats=NO;v.refreshed=0;[v updateHUD:nav.now()];refresh3->show(false);
 if(!v.cadence.hidden)fail("Presentation overlay did not close");
 fprintf(stderr,"Interface • pass for %zu views, %zu walks\n",marks.size(),walks.size());
}
#include "pace3.hpp"
#include "playercheck3.hpp"
#include "journey_check.hpp"
#ifdef LONDON_BENCH_SCREEN
#include "present_check.hpp"
#endif
int main(int argc,char** argv){@autoreleasepool{
 string option=argc>1?argv[1]:"";
#ifdef UCL_OPEN_HOUSE
 if(option=="--interior-check"&&argc==3)return interiorTest17(bundledArea17(),[NSString stringWithUTF8String:argv[2]]);
#endif
 if(option=="--connections"&&argc==3)return checkConnections3([NSString stringWithUTF8String:argv[2]]);
 bool lap=option=="--lap";
 bool bench=option=="--pace"||lap;
 portraitPlate15=option=="--portrait";
 bool command=bench||portraitPlate15||option=="--job"||option=="--probe"||option=="--window";
 debugWindow=option=="--probe";
#ifdef LONDON_BENCH_SCREEN
 if(option=="--display"){displayOnly3=true;command=true;}
#endif
 bool east=option=="--east";
 NSString* source=nil;
 if(command){
  if(argc<5||((bench||portraitPlate15||option=="--job")&&argc<6))fail("--portrait DATA METAL LONGEDGE EDIT.json, --job DATA METAL WIDTH EDIT.json, --probe DATA METAL WIDTH, or --window DATA METAL WIDTH");
  pathsHome=[NSString stringWithUTF8String:argv[2]];source=[NSString stringWithUTF8String:argv[3]];W=atoi(argv[4]);
 }else{
  auto bundle=NSBundle.mainBundle;
  source=[bundle pathForResource:@"london" ofType:@"metal"];
  pathsHome=[bundle.resourcePath stringByAppendingPathComponent:east?@"Stratford":@"Bloomsbury"];
  W=1440;
 }
 bool app=!command||option=="--window"||displayOnly3;
 if(!source||W<320||W>8192||W%16)fail("Check Metal source or width");
 H=W*9/16;if(portraitPlate15){if(W%32)fail("Portrait long edge must divide by 32");std::swap(W,H);}map3D.quality=(app||bench)?1:2;
 if(app)[NSApplication sharedApplication];
 map3D.load(pathsHome,source,(app||bench)?MTLPixelFormatBGRA8Unorm:OUT);
 if(findView(2)<0)nav.bookmark(0);else nav.bookmark(findView(2));
 soundscape.campus(eastCampus);
 if(!eastCampus)climateLayer.source(argc,argv);
 if(lap){map3D.crowd.continuous(true);map3D.fleet.continuous(true);return playcheck3(argv[5]);}
 if(bench)return pace3(argv[5]);
 if(debugWindow){probeInterface();return 0;}
#ifdef LONDON_BENCH_SCREEN
 if(displayOnly3)return screencheck3();
#endif
 if(!app){Capture c;c.run([NSString stringWithUTF8String:argv[5]]);return 0;}
 map3D.crowd.continuous(true);map3D.fleet.continuous(true);
 [NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
 auto pilot=[CampusDelegate new];NSApp.delegate=pilot;[NSApp run];(void)pilot;
 return 0;
}}
