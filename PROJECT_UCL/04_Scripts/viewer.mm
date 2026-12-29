// Standalone macOS Walkable viewer. The renderer shares the offline build's
// vertex format, material atlas and shader source, with no Python at runtime.
#import <Cocoa/Cocoa.h>
#import <MetalKit/MetalKit.h>
#import <QuartzCore/QuartzCore.h>
#define main offlineMotionMethod
#include "motion.mm"
#undef main

struct World {
    id<MTLCommandQueue> queue;
    P shPipe,geometry,mirrorPipe,ambient,antialias,drops;D dep,shadowDep;
    T sh,normals,col,depth,reflection,reflectDepth,post,env,atlas,foot;
    vector<Batch> batches;B buf;vector<Shot> shots,south;
    int shadowSize=3072;int modeLast=-1,oldBucket=-1;float3 oldSun={0,0,1};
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
        drops=precipitationPipeline(fmt);
        dep=depthTest(false);shadowDep=depthTest(true);
        auto track=file(path+"track.ucl");if(track.size()<sizeof(Shot)||track.size()%sizeof(Shot))fail("Invalid camera data");
        shots.resize(track.size()/sizeof(Shot));memcpy(shots.data(),track.data(),track.size());
        if(access((path+"south.ucl").c_str(),R_OK)==0){
            auto second=file(path+"south.ucl");if(second.size()%sizeof(Shot))fail("Invalid CAM 21 track");
            south.resize(second.size()/sizeof(Shot));memcpy(south.data(),second.data(),second.size());
            fprintf(stderr,"CAM 21 • %zu samples\n",south.size());
        }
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
            b.points=off;off+=size_t(16)*m.nv;b.xf=off;off+=size_t(64)*m.number;
            b.indices=off;off+=size_t(4)*m.ni;b.ni=m.ni;b.number=m.number;b.col=m.col;
            off=(off+15)/16*16;if(off>len)fail("Incomplete mesh");
            nt+=size_t(m.ni/3)*m.number;batches.push_back(b);
        }
        if(off!=len||!nn)fail("No usable geometry");
        fprintf(stderr,"Walkable • %s • %zu triangles in %zu batches • %zu camera samples\n",gpu.name.UTF8String,nt,batches.size(),shots.size());
        env=texturePack(path+"skies.ucl",1536,768,3,RGB,false,queue);atlas=texturePack(path+"atlas.ucl",1024,1024,5,OUT,true,queue);
        foot=buildGroundField(queue,shPipe,shadowDep,buf,batches,shadowSize);
        sh=surface(shadowSize,shadowSize,DEP);
        normals=surface(W,H,RGB);col=surface(W,H,RGB);depth=surface(W,H,DEP);
        reflection=surface(W/2,H/2,RGB);reflectDepth=surface(W/2,H/2,DEP);post=surface(W,H,OUT);
    }
    void render(Shot cam,int mode,T target,id<CAMetalDrawable> present=nil){
        U u{};u.cam=cam;
        float3 l=normalize(float3{.45f,-.63f,.86f});float power=.535f,clear=0,blue=0,light=1;
        if(mode>0||cam.eye.w>=2401){
            float f=mode==0?std::clamp((cam.eye.w-2401)/287.f,0.f,1.f):mode==1?.39f:mode==2?.702f:mode==3?.868f:1.f;
            float ang=2.98f*f-.72f;l=normalize(float3{cosf(ang),-sinf(ang),std::max(.11f,sinf((.059f+1.02f*f)*3.14159f))});
            clear=smooth(.0,.28,f)*(1-smooth(.61,.88,f));blue=smooth(.55,.84,f);
            power=(.53f+1.15f*clear)*(1-smooth(.73,.86,f));
            light=(.86f+.14f*smooth(.0,.31,f))*(1-.956f*smooth(.69,.992f,f));
        }
        if(mode==5){l=normalize(float3{.35f,-.36f,.75f});power=.16;clear=blue=0;light=.85;}
        if(mode==6){l=normalize(float3{.57f,-.59f,.39f});power=.065;clear=blue=0;light=.676;}
        if(mode==7){l=normalize(float3{.35f,.63f,.16f});power=.87;clear=.16;blue=.13;light=.742;}
        if(mode==8){l=normalize(float3{.54f,-.48f,.419f});power=.142;clear=blue=0;light=.834;}
        u.cam.eye.w=-float(mode);
        u.mood={clear,blue,light,1.f};u.sun={l.x,l.y,l.z,power};u.shadow=lightProjection(l);u.image={(float)W,(float)H,0,1.58f/shadowSize};
        Cmd cb=[queue commandBuffer];
        if(mode!=modeLast||distance(l,oldSun)>.0001f){
            auto zpass=begin(cb,shPipe,nil,nil,sh,shadowDep,true);[zpass setDepthBias:.000015 slopeScale:1.1 clamp:.002];
            draw(zpass,u,buf,batches,nil,nil,nil,true);modeLast=mode;oldSun=l;
        }
        u.image.z=1;auto p=begin(cb,mirrorPipe,reflection,nil,reflectDepth,dep);draw(p,u,buf,batches,sh,env,atlas,false);
        u.image.z=0;p=begin(cb,geometry,col,normals,depth,dep);draw(p,u,buf,batches,sh,env,atlas,false);
        p=begin(cb,ambient,post,nil,nil,nil);[p setFragmentBytes:&u length:sizeof(U) atIndex:2];
        [p setFragmentTexture:col atIndex:0];[p setFragmentTexture:normals atIndex:1];[p setFragmentTexture:reflection atIndex:2];[p setFragmentTexture:env atIndex:3];[p setFragmentTexture:foot atIndex:4];
        [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[p endEncoding];
        p=begin(cb,antialias,target,nil,nil,nil);[p setFragmentTexture:post atIndex:0];[p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        if(mode==6||mode==8){
            float dt=float(fmod(CACurrentMediaTime(),3600.));
            precipitation(p,drops,u,normals,dt,mode);
        }
        [p endEncoding];
        if(present)[cb presentDrawable:present];[cb commit];
        if(!present){[cb waitUntilCompleted];if(cb.status==MTLCommandBufferStatusError)fail(cb.error.localizedDescription.UTF8String);}
    }
};
static World map3D;
static bool circle(float x,float y,float a,float b,float r){return (x-a)*(x-a)+(y-b)*(y-b)<r*r;}
static float floorAt(float x,float y){
    // Height field follows the actual 11 + 6 + 16 return stair geometry.
    // A negative sample is a wall or a non-walkable edge, not a change in level.
    float a=fabsf(x);
    // Continue along Gower Street to the independent south route. Keep
    // medical-sciences walls intact. Only the undercrofts are permeable.
    // CAM 21 continues south along the Malet Place pedestrian axis.
    if(x>=168.84&&x<239.45&&y> -9.24&&y< -5.30)return 0;
    if(y< -81.35||x< -80.25||x>174.5)return -1;
    if(y< -67.04)return 0;
    if(x>64){
        if(x>76.72&&x<80.02&&y< -27.06)return 0; // Anatomy tunnel
        if(y< -26.65&&y> -30.7&&x>68.27&&x<79.93)return 0;
        if(x>69.57&&x<75.32&&y>= -27.21&&y<4.54)return 0;
        if(x>73.93&&x<93.98&&y> -12.03&&y<4.46)return 0;
        if(x>74.92&&x<83.42&&y> -21.83&&y< -11.88)return 0;
        if(x>91.77&&x<94.32&&y>3.19&&y<26.3)return 0;
        if(x>92.82&&x<109.62&&y> -8.03&&y< -5.13)return 0;
        if(x>=109.02&&x<169.22&&y> -10.72&&y< -3.25)return 0;
        if(x>110.03&&x<117.61&&y> -37.1&&y< -9.98)return 0;
        return -1;
    }
    if(a>49.34||y>5.96)return -1;
    if(y< -59.06&&fabsf(x+.43f)>1.77f)return -1;
    if(y< -46.67&& (x< -11.01||x>10.12))return -1;
    if(y<=-10.35||a>15.98){
        if(circle(x,y,-16.92,-24.,2.89)||circle(x,y,16.68,-23.8,2.82))return -1;
        if(circle(x,y,-50.4,-20.8,5.29)||circle(x,y,51.4,-20.8,5.3))return -1;
        static const float trunk[][2]={{-5.47,-50.62},{6.4,-49.93},{-36.02,-11.34},{-31.15,-17.14},{39.25,-22.15},{10.6,-33.95},{-27.63,-32.02},{-6.44,-41.05},{27.70,-18.51},{39.85,-30.12},{10.49,-41.10},{-39.85,-5.58},{-35.39,-29.27},{41.72,-13.29},{40.27,-6.07},{40.25,-1.63}};
        for(auto& p:trunk)if(circle(x,y,p[0],p[1],1.07))return -1;
        if(a<5.25&&y> -12.41&&y< -10.46)return -1;
        return 0;
    }
    if(y>=-.772&&a<11.40){
        for(int j=0;j<10;j++)if(circle(x,y,(j-4.5f)*2.54f,0,.945))return -1;
        if(circle(a,y,11.43,2.54,.93))return -1;
        return 5.445;
    }
    if(a<5.64&&y>=-7.49)return 2.805+2.64*std::clamp((y+5.24f)/4.48f,0.f,1.f);
    if(a>=5.64&&a<8.05&&y>=-7.47&&y<=-5.51)return 1.815+.99*std::clamp((8.05f-a)/2.20f,0.f,1.f);
    if(a>=7.93&&a<=11.27&&y< -5.55)return 1.815*std::clamp((y+10.05f)/3.2f,0.f,1.f);
    if(a>14.44&&y< -1.75)return 0;
    return -1;
}
struct Navigation {
    float3 eye={0,-45.2,1.68};float yaw=0,pitch=.153f,fov=1.33f;int weather=0;
    bool flying=false,playing=false,south=false,hud=true,keys[128]={};double playhead=0;float stride=0,walkbob=0;
    const vector<Shot>& route()const{return south&&!map3D.south.empty()?map3D.south:map3D.shots;}
    Shot now(){
        if(playing){
            Shot q=route()[(size_t)playhead%route().size()];
            if(south)q.eye.w=1; // CAM 21 has no twilight segment
            return q;
        }
        const float3 pos=eye+float3{0,0,walkbob};
        float3 forward={sinf(yaw)*cosf(pitch),cosf(yaw)*cosf(pitch),sinf(pitch)};
        float3 side={cosf(yaw),-sinf(yaw),0};float3 up=cross(side,forward);
        float4x4 iv(float4{side.x,side.y,side.z,0},float4{up.x,up.y,up.z,0},float4{-forward.x,-forward.y,-forward.z,0},float4{pos.x,pos.y,pos.z,1});
        float n=.042f,f=1650.f,r=1.f/tanf(.5*fov);
        float4x4 proj(float4{r,0,0,0},float4{0,r*W/H,0,0},float4{0,0,n/(f-n),-1},float4{0,0,f*n/(f-n),0});
        Shot q{};q.vp=proj*inverse(iv);q.inv=inverse(q.vp);q.eye={pos.x,pos.y,pos.z,0.f};return q;
    }
    void stop(){
        if(!playing)return;auto shot=now();playing=false;
        float4 p=shot.inv*float4{0,0,.005,1};eye=shot.eye.xyz;
        auto dir=normalize(p.xyz/p.w-eye);pitch=asinf(std::clamp(dir.z,-.993f,.993f));yaw=atan2f(dir.x,dir.y);
        float hz=floorAt(eye.x,eye.y);flying=hz<0||fabsf(eye.z-1.68f-hz)>.72f;
    }
    void look(float dx,float dy){stop();yaw+=dx;pitch=std::clamp(pitch+dy,-1.506f,1.506f);}
    void bookmark(int n){
        playing=false;flying=false;walkbob=0;fov=1.32f;weather=0;south=n==0;
        switch(n){
            case 0:eye={78.18f,-67.96f,1.68f};yaw=0;pitch=.121;playhead=0;break;
            case 1:eye={-.47f,-68.2f,1.68f};yaw=0;pitch=.098;playhead=0;break;
            case 2:eye={0,-45.2f,1.68f};yaw=0;pitch=.166;playhead=390;break;
            case 3:eye={8.92f,-14.78f,1.68f};yaw=-.29;pitch=.37;playhead=1000;break;
            case 4:eye={0,3.14f,7.125f};yaw=3.141593f;pitch=-.092;playhead=1742;break;
            case 5:eye={-18.07f,-17.2f,1.68f};yaw=-1.35f;pitch=.148;playhead=1782;break;
            case 6:eye={23,-28,1.68};yaw=-.595;pitch=.251;playhead=551;break;
            case 7:eye={-55,-99,80};yaw=.60;pitch=-.684;flying=true;playhead=2064;break;
            case 8:eye={0,-41.2f,1.68};yaw=0;pitch=.174;weather=4;playhead=2400;break;
            case 9:eye={-1.15f,-70.2f,1.68};yaw=3.141593;pitch=.371;playhead=0;break;
        }if(playhead>=route().size())playhead=0;
    }
    void mode(){
        stop();if(!flying){flying=true;walkbob=0;}else{flying=false;float h=floorAt(eye.x,eye.y);if(h<0)bookmark(2);else eye.z=h+1.68f;}
    }
    void input(int k){
        const int ns[]={18,19,20,21,23,22,26,28,25};for(int j=0;j<9;j++)if(k==ns[j]){bookmark(j+1);return;}
        if(k==29){bookmark(0);return;}
        if(k==46&&!map3D.south.empty()){bookmark(south?1:0);playing=true;return;}
        if(k==35||k==49){if(playing)stop();else{playing=true;weather=0;walkbob=0;}return;}
        if(k==3){mode();return;}if(k==17){weather=(weather+1)%9;return;}
        if(k==4){hud=!hud;return;}if(k==15){bookmark(1);return;}
        if(k==53){if(playing)stop();else hud=!hud;return;}
        if(k<=2||k==13||k>=123||k==12||k==14)stop();
    }
    void integrate(float dt,bool fast){
        if(playing){playhead=fmod(playhead+24*dt,(double)route().size());return;}
        look((keys[124]-keys[123])*dt*1.40,(keys[126]-keys[125])*dt*1.16);
        float f=keys[13]-keys[1],r=keys[2]-keys[0],z=keys[14]-keys[12];
        float len=std::max(1.f,hypotf(f,r));f/=len;r/=len;
        float vel=(flying?(fast?24.f:7.f):(fast?3.61f:1.55f));
        float dx=dt*vel*(sinf(yaw)*f+cosf(yaw)*r),dy=dt*vel*(cosf(yaw)*f-sinf(yaw)*r);
        if(flying){
            eye.x=std::clamp(eye.x+dx,-192.f,273.f);eye.y=std::clamp(eye.y+dy,-220.f,178.f);
            eye.z=std::clamp(eye.z+dt*vel*z,.34f,239.f);walkbob=0;return;
        }
        float base=floorAt(eye.x,eye.y);
        if(base<0){bookmark(2);return;}
        auto pass=[&](float x,float y){
            float z=floorAt(x,y);if(z<0||fabs(z-base)>.38f)return;
            eye.x=x;eye.y=y;base=z;
        };
        pass(eye.x+dx,eye.y);pass(eye.x,eye.y+dy);
        eye.z+=(base+1.68f-eye.z)*(1.-expf(-dt*21.f));
        stride+=hypotf(dx,dy)*7.02f;
        walkbob+=(.009f*sinf(stride)*len*(f!=0||r!=0)-walkbob)*(1.-expf(-dt*13.f));
    }
};
static Navigation nav;
static NSString* status(){
    NSArray* skies=@[@"雨后",@"夏日",@"金秋",@"蓝调",@"夜景",@"阴天",@"小雨",@"冬晨",@"降雪"];
    NSString* mode=nav.playing?(nav.south?@"南门回放":@"主庭院回放"):nav.flying?@"自由飞行":@"步行";
    NSString* sky=(nav.playing&&!nav.south&&nav.playhead>=2400&&!nav.weather)?@"昼夜变化":skies[nav.weather];
    return [NSString stringWithFormat:@"   UCL    /    %@    ·    %@       |       WASD 移动    拖动 环视    F 飞行    QE 升降    P 回放    M 换线    T 天气    0 南门    1–9 机位    H 隐藏   ",mode,sky];
}
@interface CampusView: MTKView <MTKViewDelegate>
@property(nonatomic,strong) NSTextField* controls;
@property(nonatomic) double previous;
@end
@implementation CampusView
-(BOOL)acceptsFirstResponder{return YES;}
-(BOOL)resignFirstResponder{memset(nav.keys,0,sizeof(nav.keys));return YES;}
-(void)keyDown:(NSEvent*)event{
    auto k=event.keyCode;if(k>=128)return;
    if(event.modifierFlags&NSEventModifierFlagCommand){[super keyDown:event];return;}
    nav.keys[k]=true;if(!event.isARepeat)nav.input(k);
}
-(void)keyUp:(NSEvent*)e{if(e.keyCode<128)nav.keys[e.keyCode]=false;}
-(void)mouseDown:(NSEvent*)e{[self.window makeFirstResponder:self];nav.stop();}
-(void)mouseDragged:(NSEvent*)e{nav.look(e.deltaX*.0038,-e.deltaY*.0038);}
-(void)scrollWheel:(NSEvent*)e{nav.stop();nav.fov=std::clamp(nav.fov-.013f*float(e.scrollingDeltaY),.41f,1.81f);}
-(void)mtkView:(MTKView*)view drawableSizeWillChange:(CGSize)size{}
-(void)drawInMTKView:(MTKView*)view{
    auto drawable=view.currentDrawable;if(!drawable)return;
    auto ts=CACurrentMediaTime();float dt=self.previous?std::clamp(float(ts-self.previous),.0001f,.12f):.016f;self.previous=ts;
    if(!self.window.isKeyWindow)memset(nav.keys,0,sizeof(nav.keys));
    nav.integrate(dt,([NSEvent modifierFlags]&NSEventModifierFlagShift)!=0);
    map3D.render(nav.now(),nav.weather,drawable.texture,drawable);
    self.controls.hidden=!nav.hud;
    if(nav.hud){NSString* t=status();if(![self.controls.stringValue isEqualToString:t])self.controls.stringValue=t;}
}
@end

@interface CampusDelegate: NSObject<NSApplicationDelegate>
@property(nonatomic,strong) NSWindow* window;
@property(nonatomic,strong) CampusView* renderer;
@end
@implementation CampusDelegate
-(BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication*)a{return YES;}
-(void)applicationDidFinishLaunching:(NSNotification*)notification{
    NSRect screen=NSScreen.mainScreen.visibleFrame;
    CGFloat w=std::min(1440.,std::min(screen.size.width*.9,screen.size.height*1.50));
    NSRect b=NSMakeRect(0,0,w,w*9./16);
    self.window=[[NSWindow alloc]initWithContentRect:b styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskResizable|NSWindowStyleMaskMiniaturizable backing:NSBackingStoreBuffered defer:NO];
    self.window.contentAspectRatio=NSMakeSize(16,9);self.window.contentMinSize=NSMakeSize(768,432);
    self.window.title=@"UCL   ·   Bloomsbury   /   Main Quadrangle";self.window.releasedWhenClosed=NO;
    CampusView* v=[[CampusView alloc]initWithFrame:b device:gpu];self.renderer=v;
    v.colorPixelFormat=MTLPixelFormatBGRA8Unorm;v.autoResizeDrawable=NO;v.drawableSize=CGSizeMake(W,H);
    v.preferredFramesPerSecond=40;v.framebufferOnly=YES;v.enableSetNeedsDisplay=NO;v.paused=NO;
    self.window.contentView=v;v.delegate=v;
    NSTextField* t=[NSTextField labelWithString:status()];v.controls=t;
    t.lineBreakMode=NSLineBreakByTruncatingTail;t.alignment=NSTextAlignmentCenter;t.font=[NSFont systemFontOfSize:12 weight:NSFontWeightMedium];
    t.backgroundColor=[NSColor colorWithCalibratedWhite:.052 alpha:.81];t.drawsBackground=YES;t.textColor=NSColor.whiteColor;
    t.frame=NSMakeRect(17,16,w-34,24);t.autoresizingMask=NSViewWidthSizable|NSViewMaxYMargin;
    [v addSubview:t];[self.window center];[self.window makeKeyAndOrderFront:nil];[self.window makeFirstResponder:v];
    [NSApp activateIgnoringOtherApps:YES];
}
@end

static void probe(NSString* png){
    // No NSApplication and no visible view are created in probe mode.
    T b=surface(W,H,OUT,true);
    vector<unsigned char> pixels(W*H*4);unsigned int signatures[9]={};
    for(int i=0;i<9;i++){
        nav.bookmark(2);nav.weather=i;
        map3D.render(nav.now(),i,b);
        [b getBytes:pixels.data() bytesPerRow:4*W fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
        uint32_t hash=2166136261u;for(size_t k=0;k<pixels.size();k+=13)hash=(hash^pixels[k])*16777619u;
        signatures[i]=hash;fprintf(stderr,"lighting %d checksum %x\n",i,hash);
        for(int j=0;j<i;j++)if(signatures[i]==signatures[j])fail("identical light variants");
        if(png&&(i==0||((i==6||i==8)&&getenv("UCL_VIEWER_WEATHER_QA")))){
            NSBitmapImageRep *image=[[NSBitmapImageRep alloc] initWithBitmapDataPlanes:nil pixelsWide:W pixelsHigh:H bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:W*4 bitsPerPixel:32];
            memcpy(image.bitmapData,pixels.data(),pixels.size());
            NSData* output=[image representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
            NSString* dst=i==0?png:[png.stringByDeletingPathExtension stringByAppendingFormat:@"_%d.png",i];
            if(![output writeToFile:dst atomically:YES])fail("PNG write failed");
        }
    }
    for(int i=0;i<=9;i++){nav.bookmark(i);auto clip=nav.now();if(!isfinite(clip.vp.columns[0].x)||(!nav.flying&&floorAt(nav.eye.x,nav.eye.y)<0))fail("bad landmark");}
    nav.bookmark(1);nav.keys[13]=true;for(int j=0;j<300;j++)nav.integrate(1.f/60,false);
    if(nav.eye.y< -61.5)fail("entry failed");
    nav.keys[13]=false;nav.input(3);nav.keys[14]=true;
    for(int j=0;j<180;j++)nav.integrate(1.f/60,false);if(nav.eye.z<17)fail("flight failed");
    nav.keys[14]=false;nav.input(35);nav.integrate(1.f/24,false);
    if(!nav.playing||!isfinite(nav.now().eye.x))fail("playback failed");
    nav.stop();
    // Physical turning route, following the southern flight to the portico.
    float pts[][2]={{9.45f,-10.5f},{9.45f,-6.04f},{0,-6.04f},{0,3.2f}};
    float previous=0;for(int i=0;i<3;i++)for(int j=0;j<=80;j++){
        float f=j/80.f;float z=floorAt(pts[i][0]*(1-f)+pts[i+1][0]*f,pts[i][1]*(1-f)+pts[i+1][1]*f);
        if(z<0||fabs(z-previous)>.14)fail("stair continuity failed");previous=z;
    }
    if(!map3D.south.empty()){
        int invalid=0;for(const auto& pose:map3D.south){
            if(floorAt(pose.eye.x,pose.eye.y)<0){if(invalid<4)fprintf(stderr,"Outside walk bounds %.2f %.2f\n",pose.eye.x,pose.eye.y);invalid++;}
        }
        fprintf(stderr,"CAM 21 boundary check: %d / %zu samples outside walkable cells.\n",invalid,map3D.south.size());
        if(invalid)fail("CAM 21 boundary check failed");
        nav.bookmark(1);nav.input(46);if(!nav.south||!nav.playing)fail("Route switch failed");
        for(int k=0;k<3;k++){nav.playhead=k*(map3D.south.size()-1)*.5;map3D.render(nav.now(),0,b);}
        nav.input(46);if(nav.south||!nav.playing)fail("Return to quad failed");
    }
    fprintf(stderr,"Validated 9 lighting states, 10 bookmarks, gate, stairs to %.3f m, flight and playback.\n",previous);
}
int main(int argc,char** argv){@autoreleasepool{
    bool check=argc>1&&strcmp(argv[1],"--probe")==0;
    NSBundle* bundle=NSBundle.mainBundle;
    NSString* data=[[bundle.bundlePath stringByDeletingLastPathComponent]stringByAppendingPathComponent:@"data"];
    NSString* source=[bundle pathForResource:@"motion" ofType:@"metal"];
    if(check&&argc>2)data=[NSString stringWithUTF8String:argv[2]];
    if(check&&argc>4)source=[NSString stringWithUTF8String:argv[4]];
    if(!source)fail("Missing bundled Metal shader");
    if(!check&&![[NSFileManager defaultManager]fileExistsAtPath:[data stringByAppendingPathComponent:@"scene.ucl"]]){
        [NSApplication sharedApplication];NSAlert* prompt=[NSAlert new];prompt.messageText=@"找不到校园数据";
        prompt.informativeText=@"请将 UCL Walk.app 和 data 文件夹放回同一目录，随后重新打开。";[prompt runModal];return 2;
    }
    W=check?1024:1600;H=W*9/16;
    map3D.load(data,source,check?OUT:MTLPixelFormatBGRA8Unorm);
    if(check){probe(argc>3?[NSString stringWithUTF8String:argv[3]]:nil);return 0;}
    [NSApplication sharedApplication];[NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
    NSMenu* bar=[NSMenu new];NSMenuItem* main=[bar addItemWithTitle:@"UCL" action:nil keyEquivalent:@""];
    NSMenu* app=[NSMenu new];[app addItemWithTitle:@"隐藏校园浏览器" action:@selector(hide:) keyEquivalent:@"h"];
    [app addItemWithTitle:@"关闭窗口" action:@selector(performClose:) keyEquivalent:@"w"];
    [app addItemWithTitle:@"退出校园浏览器" action:@selector(terminate:) keyEquivalent:@"q"];
    [bar setSubmenu:app forItem:main];NSApp.mainMenu=bar;
    __attribute__((objc_precise_lifetime)) CampusDelegate* delegate=[CampusDelegate new];NSApp.delegate=delegate;[NSApp run];(void)delegate;
    return 0;
}}
