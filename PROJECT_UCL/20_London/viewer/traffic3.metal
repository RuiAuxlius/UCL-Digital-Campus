
// PROJECT_UCL • native traffic. Uses motion.metal's common U, Buff and occlusion.
struct TrafficVertex { packed_float3 position; char4 data; };
struct TrafficPose { float4 origin,i,j,k; };
struct TrafficPaint { float4 base,glow,finish; };
struct TrafficLamp { float4 lamps,pedestrian; };
struct TrafficMark { float4 centre,dx,dy; };
struct TrafficFragment {
    float4 p [[position]];
    float3 world;
    float3 normal;
    float3 local;
    float visibility [[flat]];
    uint m [[flat]];
    uint body [[flat]];
};
struct TrafficGround { float4 p [[position]];float2 uv;float strength [[flat]];float lamp [[flat]]; };
static inline float3 trafficRotate(float3 p,constant TrafficPose& m) {
    return m.i.xyz*p.x+m.j.xyz*p.y+m.k.xyz*p.z;
}
vertex float4 trafficDepth(uint id[[vertex_id]],uint item[[instance_id]],
                           device const TrafficVertex* vertices[[buffer(0)]],
                           constant TrafficPose* transforms[[buffer(1)]],constant U& u[[buffer(2)]]) {
    constant TrafficPose& pose=transforms[item];
    return u.shadow*float4(pose.origin.xyz+trafficRotate(float3(vertices[id].position),pose),1.f);
}
vertex TrafficFragment trafficVertex(uint id[[vertex_id]],uint item[[instance_id]],
                           device const TrafficVertex* vertices[[buffer(0)]],
                           constant TrafficPose* transforms[[buffer(1)]],constant U& u[[buffer(2)]]) {
    constant TrafficPose& pose=transforms[item];
    TrafficVertex v=vertices[id];
    float3 p=pose.origin.xyz+trafficRotate(float3(v.position),pose);
    TrafficFragment o;
    o.world=p;o.local=float3(v.position);
    o.normal=trafficRotate(float3(v.data.xyz)*(1.f/127.f),pose);
    o.m=uint(as_type<uchar>(v.data.w));o.visibility=pose.origin.w;o.body=uint(pose.i.w);
    if(u.image.z>.5f)p.z=.015f-p.z;
    o.p=u.cam.vp*float4(p,1.f);
    return o;
}
static inline float3 trafficEnv(float3 r,float rough,texture2d_array<half> env,constant U& u,float available) {
    float z=smoothstep(-.097f,.162f,r.z);
    float3 blue=mix(float3(.39f,.502f,.663f),float3(.703f,.761f,.911f),u.mood.x);
    float3 top=blue*u.mood.z;
    if(available>.5f&&!is_null_texture(env)) {
        float3 measured=sky(r,env,u);
        // Approximate the clear coat's broad lobe, leaving the fine solar
        // reflection to the analytic highlight below.
        top=mix(min(measured,float3(3.5f)),top,rough*.78f);
    }
    float3 bottom=float3(.099f,.106f,.113f)*u.mood.z;
    return mix(bottom,top,z);
}
static inline void trafficClip(TrafficFragment o,constant U& u) {
    if(u.image.z>.5f&&o.world.z<.052f)discard_fragment();
    // At the remote ends of the road an entire vehicle recirculates.
    // A narrow screen-door transition avoids a jump at the boundary.
    if(o.visibility<.999f&&fract(52.982f*fract(dot(floor(o.p.xy),float2(.06711056,.00583715))))>o.visibility)
        discard_fragment();
}
static inline Buff trafficLighting(TrafficFragment o,constant U& u,device const TrafficPaint* palette,
             constant TrafficLamp& signals,depth2d<float> sh,texture2d_array<half> env) {
    trafficClip(o,u);
    TrafficPaint paint=palette[o.m];
    float3 eye=u.cam.eye.xyz;
    if(u.image.z>.5f)eye.z=.015f-eye.z;
    float3 delta=eye-o.world;
    float dist=length(delta);
    float3 V=delta/max(.0001f,dist);
    float3 geometric=cross(dfdx(o.world),dfdy(o.world));
    geometric*=rsqrt(max(dot(geometric,geometric),1.e-25f));
    float3 N=dot(o.normal,o.normal)>.000001f?normalize(o.normal):geometric;
    if(dot(N,V)<0.f)N=-N;
    float3 R=reflect(-V,N);
    float vis=occ(o.world,N,sh,u);
    float3 base=paint.base.rgb;
    float rough=paint.base.w,metallic=paint.finish.x,coat=paint.finish.y;
    float ndv=saturate(dot(N,V)),up=saturate(.49f*N.z+.49f);
    float ndl=saturate(dot(N,u.sun.xyz));
    float skyVis=.31f+.69f*vis;
    float3 hemi=mix(float3(.174f,.177f,.182f),float3(.695f,.759f,.906f),up);
    float3 key=mix(float3(1.12f,1.026f,.925f),float3(1.31f,.731f,.427f),u.mood.y);
    float3 sun=key*vis*u.sun.w;
    float3 envRadiance=trafficEnv(R,rough,env,u,signals.pedestrian.w);
    float edge=pow(1.f-ndv,5.f);
    float3 f0=mix(float3(.028f),base,metallic);
    float3 fresnel=mix(f0,float3(1.f),edge);
    float highlight=pow(saturate(dot(R,u.sun.xyz)),mix(225.f,5.f,rough*rough));
    float3 diffuse=base*(1.f-.74f*metallic);
    float fill=.62f+.38f*vis;
    float3 lit=diffuse*(hemi*fill+sun*ndl)*u.mood.z;
    lit+=envRadiance*skyVis*(fresnel*(.195f+.74f*metallic)+coat*(.061f+.26f*edge))*(1.f-.67f*rough);
    lit+=sun*highlight*(fresnel*(.57f+.79f*metallic)+coat*.235f)*u.mood.z;
    int tag=int(paint.finish.z+.5f);
    float glow=paint.glow.w;
    if(tag>=10&&tag<=14) {
        glow=tag==14?signals.pedestrian.x:signals.lamps[min(3,tag-10)];
        lit*=.48f;
    }
    lit+=glow*paint.glow.xyz;
    float dark=pow(saturate(1.f-u.mood.z),1.17f);
    lit+=dark*base*float3(.099f,.113f,.171f);
    if(o.body==3&&abs(o.local.y)<1.16f&&abs(o.local.x)<5.17f&&o.local.z>.4f)
        lit+=base*float3(.573f,.39f,.213f)*dark*(.66f+.34f*up);
    float hazeAmt=1.f-exp(-max(dist-9.f,0.f)*.00038f);
    lit=mix(lit,float3(.337f,.407f,.495f)*u.mood.z,hazeAmt);
    Buff b;b.base=half4(half3(lit),0.h);b.norm=half4(half3(N),half(dist));return b;
}
fragment Buff trafficSolid(TrafficFragment o[[stage_in]],constant U& u[[buffer(2)]],
                     device const TrafficPaint* palette[[buffer(0)]],constant TrafficLamp& signals[[buffer(1)]],
                     depth2d<float> sh[[texture(0)]],texture2d_array<half> env[[texture(1)]]) {
    return trafficLighting(o,u,palette,signals,sh,env);
}
fragment half4 trafficMirror(TrafficFragment o[[stage_in]],constant U& u[[buffer(2)]],
                     device const TrafficPaint* palette[[buffer(0)]],constant TrafficLamp& signals[[buffer(1)]],
                     depth2d<float> sh[[texture(0)]],texture2d_array<half> env[[texture(1)]]) {
    return trafficLighting(o,u,palette,signals,sh,env).base;
}
fragment half4 trafficGlass(TrafficFragment o[[stage_in]],constant U& u[[buffer(2)]],
                     device const TrafficPaint* palette[[buffer(0)]],constant TrafficLamp& signals[[buffer(1)]],
                     depth2d<float> sh[[texture(0)]],texture2d_array<half> env[[texture(1)]]) {
    trafficClip(o,u);
    float3 eye=u.cam.eye.xyz;
    if(u.image.z>.5f)eye.z=.015f-eye.z;
    float3 N=o.normal*rsqrt(max(dot(o.normal,o.normal),1.e-19f));
    float3 V=normalize(eye-o.world);
    if(dot(N,V)<0.f)N=-N;
    float3 R=reflect(-V,N);
    float e=pow(1.f-saturate(dot(N,V)),5.f);
    float vis=occ(o.world,N,sh,u);
    TrafficPaint pane=palette[o.m];
    bool tinted=pane.finish.z>1.5f;
    float alpha=mix(tinted?.524f:.346f,.913f,e);
    float3 envRadiance=trafficEnv(R,.088f,env,u,signals.pedestrian.w);
    float3 glass=pane.base.rgb*(.18f+.19f*vis)*u.mood.z;
    glass+=envRadiance*(.23f+.42f*e)*(.33f+.67f*vis);
    glass+=pow(saturate(dot(u.sun.xyz,R)),191.f)*float3(1.3f,1.1f,.96f)*vis*u.sun.w;
    return half4(half3(glass),half(alpha));
}
vertex TrafficGround trafficPatch(uint id[[vertex_id]],uint item[[instance_id]],
                  constant TrafficMark* marks[[buffer(0)]],constant U& u[[buffer(2)]]) {
    constexpr float2 corner[6]={float2(-1,-1),float2(1,-1),float2(-1,1),float2(-1,1),float2(1,-1),float2(1,1)};
    TrafficMark q=marks[item];float2 co=corner[id];
    float3 p=q.centre.xyz+co.x*q.dx.xyz+co.y*q.dy.xyz;
    return TrafficGround{u.cam.vp*float4(p,1),co,q.centre.w,q.dx.w};
}
fragment half4 trafficContact(TrafficGround o[[stage_in]],constant U& u[[buffer(2)]]) {
    float t=saturate(1.f-dot(o.uv,o.uv));
    if(o.lamp>.5f) {
        float w=.024f+.199f*pow(saturate(1.f-u.mood.z),1.16f);
        return half4(.964h,.82h,.65h,half(w*o.strength*t*t));
    }
    return half4(.002h,.002h,.002h,half(t*o.strength));
}

