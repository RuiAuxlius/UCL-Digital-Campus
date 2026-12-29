// UCL Inside • interactive and offscreen Metal application
#import <Cocoa/Cocoa.h>
#import <MetalKit/MetalKit.h>
#import <QuartzCore/QuartzCore.h>
#define main offlineMotionMethod
#include "../../04_Scripts/motion.mm"
#undef main
#include "walk_grid.hpp"
struct Emitter {float4 location,direction,colour;};
struct Fixtures {float4 counts;Emitter lights[20];};
struct Mark {int key;string title;Shot frame;};
struct Walk {int key;string title;vector<Shot> frames;};
vector<Mark> marks;
vector<Walk> walks;
vector<Emitter> fixtures;
#include "landings.hpp"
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
    if([dict[@"schema"] intValue]!=2)fail("Unsupported metadata version");
    NSArray *shots=dict[@"shots"];auto views=readTrack(path+"bookmarks.ucl",(int)shots.count);
    for(NSDictionary *s in shots){
        marks.push_back({[s[@"id"] intValue],[s[@"name"] UTF8String],views[marks.size()]});
    }
    for(NSDictionary *s in dict[@"walks"]){
        auto t=readTrack(path+string([s[@"file"] UTF8String]),[s[@"frames"] intValue]);
        int key=[s[@"id"] intValue];
        if(key!=11)for(auto& frame:t)frame.eye.w=1;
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
static Fixtures selectLights(float3 eye,bool inside){
    Fixtures f{};
    vector<pair<float,int>> rank;
    for(int i=0;i<fixtures.size();i++){
        float3 d=fixtures[i].location.xyz-eye;float key=dot(d,d)+1.7f*d.z*d.z;
        if(key<58.f*58.f)rank.emplace_back(key,i);
    }
    size_t n=std::min(rank.size(),size_t(20));std::partial_sort(rank.begin(),rank.begin()+n,rank.end());
    f.counts={float(n),float(inside),0,0};
    for(size_t j=0;j<n;j++)f.lights[j]=fixtures[rank[j].second];
    return f;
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
struct Cluster {float3 center;float radius;Batch part;};
struct Visibility {
    vector<Cluster> list;
    vector<Batch> casters,visible,glazing,mirrors;
    void build(const uint8_t *data,const vector<Batch>& batches){
        for(auto& b:batches){
            if(b.col.w!=14)casters.push_back(b);
            auto v=(const float*)(data+b.points);auto mat=(const float4x4*)(data+b.xf);
            float3 lo=1.e8f,hi=-1.e8f;
            for(size_t k=0;k<(b.xf-b.points)/16;k++){
                float3 x={v[k*4],v[k*4+1],v[k*4+2]};lo=simd::min(lo,x);hi=simd::max(hi,x);
            }
            auto local=(hi+lo)*.5f,size=(hi-lo)*.5f;
            for(int j=0;j<b.number;j++){
                auto a=mat[j];
                float3 c=(a*float4{local.x,local.y,local.z,1}).xyz;
                float3 e=simd::abs(a.columns[0].xyz)*size.x+simd::abs(a.columns[1].xyz)*size.y+simd::abs(a.columns[2].xyz)*size.z;
                Batch q=b;q.xf+=j*64;q.number=1;
                list.push_back({c,length(e)+.025f,q});
            }
        }
    }
    static void push(vector<Batch>& v,const Batch& b){
        if(v.size()&&v.back().points==b.points&&v.back().xf+64*v.back().number==b.xf)++v.back().number;
        else v.push_back(b);
    }
    void find(Shot frame){
        visible.clear();mirrors.clear();glazing.clear();
        auto r=transpose(frame.vp);auto a=r.columns[3],x=r.columns[0],y=r.columns[1];
        float4 plane[]={a+x,a-x,a+y,a-y,a-r.columns[2],r.columns[2]};
        for(auto& t:plane)t=t/length(t.xyz);
        auto show=[&](float3 c,float rad){
            for(auto t:plane)if(dot(t.xyz,c)+t.w < -rad)return false;
            return true;
        };
        for(const auto& q:list){
            auto c=q.center;
            if(show(c,q.radius))push(q.part.col.w==14?glazing:visible,q.part);
            if(q.part.col.w==14||c.z+q.radius<0)continue;
            c.z=.015f-c.z;
            if(show(c,q.radius))push(mirrors,q.part);
        }
    }
};
static void encodeOpaque(Pass p,U u,B buf,const vector<Batch>& batches,T sh,T env,T atlas,bool depth){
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
    }
}
struct World {
    id<MTLCommandQueue> queue;
    P shPipe,geometry,mirrorPipe,ambient,antialias,drops;D dep,shadowDep;
    T sh,normals,col,depth,reflection,reflectDepth,post,env,atlas,foot;

    vector<Batch> batches;B buf;P glass;D glassDepth;Visibility cull;
    T room,heights;P paintRoom;float4 floorBox={0,0,-100,0};
    float3 centre={0,-21,8};float frameTime=0;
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

        glass=glassPipe();
        auto dd=[MTLDepthStencilDescriptor new];dd.depthCompareFunction=MTLCompareFunctionGreaterEqual;dd.depthWriteEnabled=NO;glassDepth=[gpu newDepthStencilStateWithDescriptor:dd];
        readMetadata(folder,path);addLandings();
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

        fprintf(stderr,"UCL Inside • %s • %zu triangles in %zu batches\n",gpu.name.UTF8String,nt,batches.size());
        worldGrid.bake(bytes,batches);cull.build(bytes,batches);
        if(W>=2560)shadowSize=5120;
        env=texturePack(path+"skies.ucl",1536,768,3,RGB,false,queue);atlas=texturePack(path+"atlas.ucl",1024,1024,5,OUT,true,queue);
        foot=buildGroundField(queue,shPipe,shadowDep,buf,batches,shadowSize);
        room=surface(1024,1024,MTLPixelFormatR8Unorm);
        heights=surface(1024,1024,DEP);paintRoom=pipeline(@"screenQuad",@"roomContact",MTLPixelFormatR8Unorm);
        sh=surface(shadowSize,shadowSize,DEP);
        normals=surface(W,H,RGB);col=surface(W,H,RGB);depth=surface(W,H,DEP);
        reflection=surface(W/2,H/2,RGB);reflectDepth=surface(W/2,H/2,DEP);post=surface(W,H,OUT);
    }
    float4 contacts(Cmd cb,float3 eye,bool inside){
        float z=worldGrid.level(eye.x,eye.y,eye.z-1.63f,.75f,.39f);
        if(z< -500||(!inside&&fabsf(z)<.13f))return {0,0,0,0};
        if(fabsf(floorBox.z-z)<.085f&&distance(eye.xy,floorBox.xy)<9.25f&&floorBox.w>.5f)return floorBox;
        // Ignore stair risers while the camera is transitioning to a new level.
        int same=0;
        for(float2 d:{float2{.5,0},float2{-.5,0},float2{0,.5},float2{0,-.5}})
            if(fabsf(worldGrid.level(eye.x+d.x,eye.y+d.y,z)-z)<.06f)same++;
        if(same<3)return {0,0,0,0};
        float x=roundf(eye.x/8)*8,y=roundf(eye.y/8)*8;
        floorBox={x,y,z,1};
        U f{};f.shadow=transpose(float4x4(float4{1.f/22,0,0,-x/22},float4{0,1.f/22,0,-y/22},
            float4{0,0,1.f/2.57f,-(z+.047f)/2.57f},float4{0,0,0,1}));
        auto floor=begin(cb,shPipe,nil,nil,heights,shadowDep,true);
        vector<Batch> local;
        for(const auto &q:cull.list){
            auto d=simd::abs(q.center-float3{x,y,z+1.28f});
            if(d.x>22+q.radius||d.y>22+q.radius||d.z>1.30f+q.radius||q.part.col.w==14||q.part.col.w==4)continue;
            cull.push(local,q.part);
        }
        draw(floor,f,buf,local,nil,nil,nil,true);
        auto painter=begin(cb,paintRoom,room,nil,nil,nil);
        [painter setFragmentTexture:heights atIndex:0];
        [painter drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[painter endEncoding];
        return floorBox;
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

        auto eye=cam.eye.xyz;
        bool covered=worldGrid.covered(eye);
        Fixtures active=selectLights(eye,covered);
        float4 ground=contacts(cb,eye,covered);
        cull.find(cam);
        float3 anchor={roundf(eye.x/54)*54,roundf((eye.y+21)/54)*54-21,8};
        float3 delta=anchor-float3{0,-21,8};
        u.shadow.columns[3]-=u.shadow*float4{delta.x,delta.y,delta.z,0};
        if(mode!=modeLast||distance(l,oldSun)>.0001f||distance(anchor,centre)>.001f){
            centre=anchor;
            auto zpass=begin(cb,shPipe,nil,nil,sh,shadowDep,true);[zpass setDepthBias:.000015 slopeScale:1.1 clamp:.002];
            draw(zpass,u,buf,cull.casters,nil,nil,nil,true);modeLast=mode;oldSun=l;
        }

        u.image.z=1;auto p=begin(cb,mirrorPipe,reflection,nil,reflectDepth,dep);
        [p setFragmentBytes:&active length:sizeof(active) atIndex:4];
        draw(p,u,buf,cull.mirrors,sh,env,atlas,false);
        u.image.z=0;p=begin(cb,geometry,col,normals,depth,dep);
        [p setFragmentBytes:&active length:sizeof(active) atIndex:4];
        encodeOpaque(p,u,buf,cull.visible,sh,env,atlas,false);
        [p setRenderPipelineState:glass];[p setDepthStencilState:glassDepth];
        draw(p,u,buf,cull.glazing,sh,env,atlas,false);
        p=begin(cb,ambient,post,nil,nil,nil);[p setFragmentBytes:&u length:sizeof(U) atIndex:2];
        [p setFragmentTexture:room atIndex:5];[p setFragmentBytes:&ground length:sizeof(ground) atIndex:5];
        [p setFragmentTexture:col atIndex:0];[p setFragmentTexture:normals atIndex:1];[p setFragmentTexture:reflection atIndex:2];[p setFragmentTexture:env atIndex:3];[p setFragmentTexture:foot atIndex:4];
        [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[p endEncoding];
        p=begin(cb,antialias,target,nil,nil,nil);[p setFragmentTexture:post atIndex:0];[p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        if(!covered&&(mode==6||mode==8)){
            float dt=present?float(fmod(CACurrentMediaTime(),3600.)):frameTime;
            precipitation(p,drops,u,normals,dt,mode);
        }
        [p endEncoding];
        if(present)[cb presentDrawable:present];[cb commit];
        if(!present){[cb waitUntilCompleted];if(cb.status==MTLCommandBufferStatusError)fail(cb.error.localizedDescription.UTF8String);}
    }
};
static World map3D;
struct Navigation {
    float3 eye={0,-45.2,1.63};float yaw=0,pitch=.153f,fov=1.33f;int weather=0;
    bool guide=false,flying=false,playing=false,hud=true,keys[128]={};double playhead=0;
    float stride=0,walkbob=0,foot=0;
    int markIndex=0,walkIndex=0;
    const vector<Shot>& route()const{return walks[walkIndex].frames;}
    Shot now(){
        if(playing)return route()[(size_t)playhead%route().size()];
        const float3 pos=eye+float3{0,0,walkbob};
        float3 forward={sinf(yaw)*cosf(pitch),cosf(yaw)*cosf(pitch),sinf(pitch)};
        float3 side={cosf(yaw),-sinf(yaw),0};float3 up=cross(side,forward);
        float4x4 iv(float4{side.x,side.y,side.z,0},float4{up.x,up.y,up.z,0},float4{-forward.x,-forward.y,-forward.z,0},float4{pos.x,pos.y,pos.z,1});
        float n=.042f,f=1650.f,r=1.f/tanf(.5*fov);
        float4x4 proj(float4{r,0,0,0},float4{0,r*W/H,0,0},float4{0,0,n/(f-n),-1},float4{0,0,f*n/(f-n),0});
        Shot q{};q.vp=proj*inverse(iv);q.inv=inverse(q.vp);q.eye={pos.x,pos.y,pos.z,0.f};return q;
    }
    bool land(float maxdrop){
        float z=worldGrid.level(eye.x,eye.y,eye.z-1.63f,maxdrop,.31f);
        if(z< -500||!worldGrid.clear(eye.x,eye.y,z))return false;
        foot=z;eye.z=z+1.63f;flying=false;return true;
    }
    void enter(Shot s){
        playing=false;walkbob=0;eye=s.eye.xyz;
        float4 p=s.inv*float4{0,0,.005,1},w=s.inv*float4{1,0,.005,1};
        auto dir=normalize(p.xyz/p.w-eye),edge=normalize(w.xyz/w.w-eye);
        pitch=asinf(std::clamp(dir.z,-.99999f,.99999f));yaw=atan2f(dir.x,dir.y);
        fov=std::clamp(2.f*acosf(std::clamp(dot(dir,edge),.01f,1.f)),.23f,2.17f);
        flying=true;land(.52f);
    }
    void stop(){if(playing)enter(now());}
    void look(float dx,float dy){stop();yaw+=dx;pitch=std::clamp(pitch+dy,-1.56f,1.56f);}
    void bookmark(int index){
        if(index<0||index>=marks.size())return;
        markIndex=index;enter(marks[index].frame);
        float best=1.e12f;
        for(int i=0;i<walks.size();i++){
            if(walks[i].key==120||walks[i].key==28)continue;
            const auto &track=walks[i].frames;
            for(size_t k=0;k<track.size();k+=16){
                auto d=track[k].eye.xyz-eye;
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
        if(k==9){play(findWalk(120));return;}
        if(k==38||k==40){
            double n=double(route().size());
            playhead=fmod(playhead+n+(k==38?-240:240),n);playing=true;return;
        }
        if(k==3){mode();return;}if(k==17){weather=(weather+1)%9;return;}
        if(k==5){guide=!guide;return;}if(k==4){guide=false;hud=!hud;return;}if(k==15){bookmark(findView(2));return;}
        if(k==53){if(guide)guide=false;else if(playing)stop();else hud=!hud;return;}
        if(k<=2||k==13||k>=123||k==12||k==14)stop();
        if(k==12||k==14)flying=true;
    }
    void integrate(float dt,bool fast){
        if(playing){playhead=fmod(playhead+24*dt,(double)route().size());return;}
        if(keys[124]||keys[123]||keys[125]||keys[126])look((keys[124]-keys[123])*dt*1.40,(keys[126]-keys[125])*dt*1.16);
        float f=keys[13]-keys[1],r=keys[2]-keys[0],z=keys[14]-keys[12];
        float len=std::max(1.f,hypotf(f,r));f/=len;r/=len;
        float vel=(flying?(fast?24.f:5.3f):(fast?3.61f:1.55f));
        float dx=dt*vel*(sinf(yaw)*f+cosf(yaw)*r),dy=dt*vel*(cosf(yaw)*f-sinf(yaw)*r);
        if(flying){
            eye.x=std::clamp(eye.x+dx,-1400.f,1400.f);eye.y=std::clamp(eye.y+dy,-1400.f,1400.f);
            eye.z=std::clamp(eye.z+dt*vel*z,-17.f,1100.f);walkbob=0;return;
        }
        auto attempt=[&](float x,float y){
            float h=worldGrid.level(x,y,foot);if(h< -500||!worldGrid.clear(x,y,h))return false;
            eye.x=x;eye.y=y;foot=h;return true;
        };
        int steps=int(ceilf(hypotf(dx,dy)/.055f));
        float3 initial=eye;
        for(int j=0;j<steps;j++){
            float x=eye.x+dx/steps,y=eye.y+dy/steps;
            if(!attempt(x,y)){attempt(x,eye.y);attempt(eye.x,y);}
        }
        bool moving=distance(initial,eye)>.0001f;
        eye.z+=(foot+1.63f-eye.z)*(1.-expf(-dt*21.f));stride+=distance(initial,eye)*7.02f;
        walkbob+=(.008f*sinf(stride)*moving-walkbob)*(1.-expf(-dt*13.f));
    }
};
static Navigation nav;
static bool checkingUI=false;
static NSString* skyName(int mood){
    return @[@"雨后",@"夏日",@"金秋",@"蓝调",@"夜景",@"阴天",@"小雨",@"冬晨",@"降雪"][mood];
}
static NSString* status(){
    NSString* mode=nav.playing?@"回放":nav.flying?@"飞行":@"步行";
    NSString* sky=(nav.playing&&walks[nav.walkIndex].key==11&&nav.playhead>=2400&&!nav.weather)?@"昼夜变化":skyName(nav.weather);
    return [NSString stringWithFormat:@"  %@  ·  %@      WASD 移动    拖动环视    F 步行与飞行    QE 升降    P 回放    N / M 换线    G 地图    T 天气    H 隐藏  ",mode,sky];
}
static NSString* caption(){
    if(nav.playing){
        auto& w=walks[nav.walkIndex];int t=int(nav.playhead)/24;
        return [NSString stringWithFormat:@"  ▶  %02d:%02d   %s   ",t/60,t%60,w.title.c_str()];
    }
    if(nav.playhead>0){
        auto& r=walks[nav.walkIndex];int t=int(nav.playhead)/24;
        return [NSString stringWithFormat:@"  Ⅱ  %02d:%02d   %s   ",t/60,t%60,r.title.c_str()];
    }
    auto &m=marks[nav.markIndex];
    return [NSString stringWithFormat:@"   %02d    %s   ",m.key,m.title.c_str()];
}
#include "guide.hpp"
@interface CampusView: MTKView <MTKViewDelegate>
@property(nonatomic,strong) SiteGuide* guide;
@property(nonatomic,strong) NSTextField* controls;
@property(nonatomic,strong) NSTextField* heading;
@property(nonatomic,strong) NSPopUpButton* places;
@property(nonatomic,strong) NSPopUpButton* tours;
@property(nonatomic,strong) NSPopUpButton* floors;
@property(nonatomic) double previous;
@end
@implementation CampusView
-(void)chooseView:(NSMenuItem*)s{nav.bookmark((int)s.tag);[self.window makeFirstResponder:self];}
-(void)chooseWalk:(NSMenuItem*)s{nav.play((int)s.tag);[self.window makeFirstResponder:self];}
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
    if(!NSApp.active||!(self.window.occlusionState&NSWindowOcclusionStateVisible)){
        memset(nav.keys,0,sizeof(nav.keys));self.previous=0;return;
    }
    auto drawable=view.currentDrawable;if(!drawable)return;
    auto ts=CACurrentMediaTime();float dt=self.previous?std::clamp(float(ts-self.previous),.0001f,.12f):.016f;self.previous=ts;
    if(!self.window.isKeyWindow)memset(nav.keys,0,sizeof(nav.keys));
    nav.integrate(dt,([NSEvent modifierFlags]&NSEventModifierFlagShift)!=0);
    map3D.render(nav.now(),nav.weather,drawable.texture,drawable);
    self.guide.hidden=!nav.guide;
    if(nav.guide&&ts-self.guide.lastPaint>.08){
        auto d=self.bounds.size;
        double a=std::min((d.width-34)/938.,(d.height-103)/484.);
        self.guide.frame=NSMakeRect((d.width-938*a)*.5,(d.height-484*a)*.5,938*a,484*a);
        self.guide.lastPaint=ts;self.guide.needsDisplay=YES;
    }
    self.controls.hidden=!nav.hud;
    if(nav.hud){NSString* t=status();if(![self.controls.stringValue isEqualToString:t])self.controls.stringValue=t;}
    self.heading.hidden=self.places.hidden=self.tours.hidden=self.floors.hidden=!nav.hud;
    if(nav.hud){NSString* t=caption();if(![self.heading.stringValue isEqualToString:t])self.heading.stringValue=t;}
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
    self.window.title=@"UCL Inside     /     Bloomsbury";self.window.releasedWhenClosed=NO;
    CampusView* v=[[CampusView alloc]initWithFrame:b device:gpu];self.renderer=v;
    v.colorPixelFormat=MTLPixelFormatBGRA8Unorm;v.autoResizeDrawable=NO;v.drawableSize=CGSizeMake(W,H);
    v.preferredFramesPerSecond=30;v.framebufferOnly=YES;v.enableSetNeedsDisplay=NO;v.paused=checkingUI;
    self.window.contentView=v;v.delegate=v;
    NSTextField* t=[NSTextField labelWithString:status()];v.controls=t;
    t.lineBreakMode=NSLineBreakByTruncatingTail;t.alignment=NSTextAlignmentCenter;t.font=[NSFont systemFontOfSize:12 weight:NSFontWeightMedium];
    t.backgroundColor=[NSColor colorWithCalibratedWhite:.052 alpha:.81];t.drawsBackground=YES;t.textColor=NSColor.whiteColor;
    t.frame=NSMakeRect(17,16,w-34,24);t.autoresizingMask=NSViewWidthSizable|NSViewMaxYMargin;
    NSTextField* hd=[NSTextField labelWithString:caption()];v.heading=hd;
    hd.lineBreakMode=NSLineBreakByTruncatingTail;hd.textColor=NSColor.whiteColor;
    hd.font=[NSFont systemFontOfSize:14 weight:NSFontWeightMedium];hd.backgroundColor=t.backgroundColor;hd.drawsBackground=YES;
    hd.frame=NSMakeRect(17,b.size.height-44,w-360,25);hd.autoresizingMask=NSViewWidthSizable|NSViewMinYMargin;
    [v addSubview:hd];
    for(int i=0;i<3;i++){
        auto pop=[[NSPopUpButton alloc] initWithFrame:NSMakeRect(w-325+104*i,b.size.height-45,99,27) pullsDown:YES];
        pop.autoresizingMask=NSViewMinXMargin|NSViewMinYMargin;
        [pop addItemWithTitle:i==0?@"摄影机位":i==1?@"直达楼层":@"漫游路线"];
        if(i==0)v.places=pop;else if(i==1)v.floors=pop;else v.tours=pop;
        auto append=[&](NSString *label,SEL action,int j){
            NSMenuItem* item=[pop.menu addItemWithTitle:label action:action keyEquivalent:@""];
            item.target=v;item.tag=j;
        };
        if(i==2){
            for(int j=0;j<walks.size();++j){
                auto& r=walks[j];
                append([NSString stringWithFormat:@"%02d   %s    ·   %.0fs",r.key,r.title.c_str(),r.frames.size()/24.],@selector(chooseWalk:),j);
            }
        }else{
            for(int j=i?int(mainViews):0;j<(i?marks.size():mainViews);j++){
                auto& m=marks[j];
                if(j>int(i?mainViews:0)&&m.key/10!=marks[j-1].key/10)[pop.menu addItem:NSMenuItem.separatorItem];
                append([NSString stringWithFormat:@"%02d   %s",m.key,m.title.c_str()],@selector(chooseView:),j);
            }
        }
        [v addSubview:pop];
    }
    [v addSubview:t];
    v.guide=[[SiteGuide alloc]initWithFrame:NSMakeRect(0,0,938,484)];v.guide.hidden=YES;[v addSubview:v.guide];
    if(checkingUI)return;
    [self.window center];[self.window makeKeyAndOrderFront:nil];[self.window makeFirstResponder:v];
    [NSApp activateIgnoringOtherApps:YES];
}
@end

static void verifyInterface(NSString *preview){
    [NSApplication sharedApplication];[NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
    CampusDelegate *test=[CampusDelegate new];
    [test applicationDidFinishLaunching:[NSNotification notificationWithName:NSApplicationDidFinishLaunchingNotification object:NSApp]];
    auto v=test.renderer;
    for(NSPopUpButton* item in @[v.places,v.floors,v.tours]){
        NSUInteger hits=0;
        for(NSMenuItem* entry in item.menu.itemArray){
            if(entry.isSeparatorItem||entry.target!=v)continue;
            [item.menu performActionForItemAtIndex:[item.menu indexOfItem:entry]];
            ++hits;
            bool selected=item==v.tours?(nav.playing&&nav.walkIndex==entry.tag):(!nav.playing&&nav.markIndex==entry.tag);
            if(!selected)fail("Menu item failed: "+string(entry.title.UTF8String));
        }
        NSUInteger expect=item==v.places?mainViews:item==v.tours?walks.size():marks.size()-mainViews;
        if(hits!=expect)fail("Incorrect menu population");
        fprintf(stderr,"Menu %s • %lu actions verified\n",item.title.UTF8String,(unsigned long)hits);
    }
    nav.input(15);
    if(nav.flying||nav.playing||marks[nav.markIndex].key!=2)fail("Invalid starting position");
    float3 start=nav.eye;nav.input(13);nav.keys[13]=true;
    for(int i=0;i<120;i++)nav.integrate(1.f/60,false);nav.keys[13]=false;
    if(distance(nav.eye,start)<2.6f)fail("Walking blocked at start");
    fprintf(stderr,"Headless controls • walk %.2f m • start %.2f %.2f %.2f\n",distance(nav.eye,start),start.x,start.y,start.z);
    nav.input(5);if(!nav.guide)fail("Map shortcut failed");
    for(int i=0;i<12;i++){
        [v.guide goTo:NSMakePoint(720,394-i*31)];
        if(findView(POI[i].id)!=nav.markIndex)fail("Map jump failed");
    }
    if(preview){
        nav.play(findWalk(108));
        NSBitmapImageRep *img=[[NSBitmapImageRep alloc]initWithBitmapDataPlanes:nil pixelsWide:938 pixelsHigh:484 bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
        [NSGraphicsContext saveGraphicsState];[NSGraphicsContext setCurrentContext:[NSGraphicsContext graphicsContextWithBitmapImageRep:img]];
        [v.guide drawRect:v.guide.bounds];[NSGraphicsContext restoreGraphicsState];
        auto png=[img representationUsingType:NSBitmapImageFileTypePNG properties:@{}];[png writeToFile:preview atomically:YES];
    }
    v.paused=YES;[test.window orderOut:nil];
}
struct Capture {
    T target;vector<unsigned char> pixels;
    Capture():target(surface(W,H,OUT,true)),pixels(W*H*4){}
    void shot(Shot q,int mood,NSString* dst=nil){
        @autoreleasepool{
            if(mood<0||mood>8)fail("Invalid mood 0–8");
            map3D.render(q,mood,target);
            [target getBytes:pixels.data() bytesPerRow:4*W fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
            if(!dst){
                if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())fail("Video write failed");
                return;
            }
            NSBitmapImageRep *image=[[NSBitmapImageRep alloc] initWithBitmapDataPlanes:nil pixelsWide:W pixelsHigh:H bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:W*4 bitsPerPixel:32];
            memcpy(image.bitmapData,pixels.data(),pixels.size());
            NSData* output=[image representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
            if(![output writeToFile:dst atomically:YES])fail("PNG write failed");
        }
    }
    void still(int key,int mood,NSString* dst){
        int ix=findView(key);if(ix<0)fail("Unknown bookmark ID "+to_string(key));
        shot(marks[ix].frame,mood,dst);
    }
    void segment(int key,int first,int last,int mood){
        int ix=findWalk(key);if(ix<0)fail("Unknown route ID "+to_string(key));auto& r=walks[ix];
        if(first<1||last<first||last>r.frames.size())fail("Invalid track interval "+to_string(first)+"–"+to_string(last));
        fprintf(stderr,"Route %02d • %s • %d–%d • %d × %d RGBA8\n",key,r.title.c_str(),first,last,W,H);
        double start=CACurrentMediaTime();
        for(int k=first;k<=last;k++){
            map3D.frameTime=(k-1)/24.f;shot(r.frames[k-1],mood);
            if((k-first+1)%96==0||k==last)fprintf(stderr,"%d/%d • %.2f fps\n",k,last,(k-first+1)/(CACurrentMediaTime()-start));
        }
    }
    void probe(NSString* prefix){
        int landed=0;
        for(int i=0;i<marks.size();i++){
            nav.bookmark(i);auto q=nav.now();
            if(!isfinite(q.vp.columns[0].x))fail("Invalid view");
            if(!nav.flying)landed++;
            int key=marks[i].key;
            if(key>=0)fprintf(stderr,"CAM %d • %s • %.2f %.2f %.2f • %s\n",key,nav.flying?"fly":"walk",q.eye.x,q.eye.y,q.eye.z,marks[i].title.c_str());
            if(prefix&&(key==2||key==42||key==45||key==50||key==58||key==62||key==66||key==72))
                still(key,0,[prefix stringByAppendingFormat:@"_%02d.png",key]);
        }
        for(int i=0;i<walks.size();i++){
            nav.play(i);auto& r=walks[i];
            int supported=0,clear=0,j=0;
            for(auto& f:r.frames){
                if(!isfinite(f.eye.z)||!isfinite(f.vp.columns[0].x))fail("Invalid playback");
                if((j++%4)!=0||r.key==120)continue;
                float z=worldGrid.level(f.eye.x,f.eye.y,f.eye.z-1.63f,.55f,.39f);
                if(z> -500){supported++;if(worldGrid.clear(f.eye.x,f.eye.y,z,.10f))clear++;}
            }
            if(r.key!=120)fprintf(stderr,"CAM %d • samples %d • supported %d • clear %d\n",r.key,(j+3)/4,supported,clear);
            if(r.key>=90&&r.key<120) for(int rev:{0,1}){
                auto at=[&](int i){return r.frames[rev?r.frames.size()-1-i:i].eye.xyz;};
                auto origin=at(0);float last=worldGrid.level(origin.x,origin.y,origin.z-1.63f,.55f,.39f);
                int off=0,blocked=0,drift=0;string detail;
                for(int i=0;i<r.frames.size();i++){
                    auto x=at(i);
                    float h=worldGrid.level(x.x,x.y,last);
                    if(h< -500){
                        if(off++<2)detail+=" gap @"+to_string(i)+" ("+to_string(x.x)+","+to_string(x.y)+","+to_string(x.z-1.63f)+") last "+to_string(last);
                        h=worldGrid.level(x.x,x.y,x.z-1.63f,.55f,.39f);
                    }else if(!worldGrid.clear(x.x,x.y,h)){
                        if(blocked++<2)detail+=" wall @"+to_string(i)+" ("+to_string(x.x)+","+to_string(x.y)+","+to_string(h)+")";
                    }else if(fabsf(h+1.63f-x.z)>.52f){
                        if(drift++<2)detail+=" drift @"+to_string(i);
                    }
                    last=h;
                }
                fprintf(stderr,"Stairs %d%s • gaps %d • collisions %d • missed levels %d •%s\n",r.key,rev?" reverse":" forward",off,blocked,drift,detail.c_str());
            }
            nav.playhead=.5*r.frames.size();nav.integrate(1.f/24,false);nav.stop();
            if(!isfinite(nav.now().eye.x))fail("Invalid playback stop");
        }
        nav.input(14);nav.keys[14]=true;float z=nav.eye.z;nav.integrate(.1,false);
        if(nav.eye.z<=z)fail("Flight integration failed");
        fprintf(stderr,"Tested all %zu views and %zu routes • %d pedestrian views\n",marks.size(),walks.size(),landed);
    }
};
int main(int argc,char** argv){@autoreleasepool{
    string verb=argc>1?argv[1]:"";
    bool probe=verb=="--probe",video=verb=="--video",still=verb=="--view",sequence=verb=="--sequence";
    checkingUI=verb=="--ui-check";
    if(checkingUI&&argc<3)fail("--ui-check DATA");
    bool check=probe||video||still||sequence||checkingUI;
    if((video&&argc!=8)||(still&&argc!=7)||(sequence&&argc!=6)||(probe&&argc<3)||(!check&&verb.rfind("--",0)==0))fail("--probe DATA [PNG_PREFIX] | --view DATA ID WIDTH MOOD PNG | --video DATA ID FIRST LAST WIDTH MOOD | --sequence DATA WIDTH MOOD FILE");
    NSBundle* bundle=NSBundle.mainBundle;
    NSString* data=[[bundle.bundlePath stringByDeletingLastPathComponent]stringByAppendingPathComponent:@"data"];
    NSString* source=[bundle pathForResource:@"inside" ofType:@"metal"];
    if(check)data=[NSString stringWithUTF8String:argv[2]];
    if(!source)fail("Missing bundled Metal shader");
    if(!check&&![[NSFileManager defaultManager]fileExistsAtPath:[data stringByAppendingPathComponent:@"inside.json"]]){
        [NSApplication sharedApplication];NSAlert* prompt=[NSAlert new];prompt.messageText=@"找不到校园数据";
        prompt.informativeText=@"请将 UCL Inside.app 和 data 文件夹放回同一目录，随后重新打开。";[prompt runModal];return 2;
    }
    W=probe?1024:video?atoi(argv[6]):still?atoi(argv[4]):sequence?atoi(argv[3]):1440;
    if(W<160||W>7680||W%16)fail("Width must be a multiple of 16 between 160 and 7680");
    H=W*9/16;
    map3D.load(data,source,check?OUT:MTLPixelFormatBGRA8Unorm);
    if(checkingUI){verifyInterface(argc>3?[NSString stringWithUTF8String:argv[3]]:nil);return 0;}
    if(check){
        Capture png;
        if(probe)png.probe(argc>3?[NSString stringWithUTF8String:argv[3]]:nil);
        if(still)png.still(atoi(argv[3]),atoi(argv[5]),[NSString stringWithUTF8String:argv[6]]);
        if(video)png.segment(atoi(argv[3]),atoi(argv[4]),atoi(argv[5]),atoi(argv[7]));
        if(sequence){
            ifstream fi(argv[5]);if(!fi)fail("Missing edit list");
            int k,a,b,n=0;
            while(fi>>ws&&!fi.eof()){
                if(!(fi>>k>>a>>b))fail("Expected ID FIRST LAST");
                int mood=atoi(argv[4]);
                if(k<0){
                    int index=findView(-k);if(index<0)fail("Unknown bookmark ID "+to_string(-k));
                    auto& v=marks[index];
                    fprintf(stderr,"View %d • %s • %d × %d RGBA8\n",v.key,v.title.c_str(),W,H);
                    map3D.frameTime=0;png.shot(v.frame,mood);
                }else png.segment(k,a,b,mood);
                n++;
            }
            if(!n)fail("Empty edit list");
        }
        return 0;
    }
    nav.bookmark(findView(2));
    [NSApplication sharedApplication];[NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
    NSMenu* bar=[NSMenu new];NSMenuItem* main=[bar addItemWithTitle:@"UCL" action:nil keyEquivalent:@""];
    NSMenu* app=[NSMenu new];[app addItemWithTitle:@"隐藏校园浏览器" action:@selector(hide:) keyEquivalent:@"h"];
    [app addItemWithTitle:@"关闭窗口" action:@selector(performClose:) keyEquivalent:@"w"];
    [app addItemWithTitle:@"退出校园浏览器" action:@selector(terminate:) keyEquivalent:@"q"];
    [bar setSubmenu:app forItem:main];NSApp.mainMenu=bar;
    __attribute__((objc_precise_lifetime)) CampusDelegate* delegate=[CampusDelegate new];NSApp.delegate=delegate;[NSApp run];(void)delegate;
    return 0;
}}
