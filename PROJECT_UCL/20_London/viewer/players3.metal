
// PROJECT_UCL • preserve-volume characters. Appended to motion.metal.
// No single-view cards or sprite atlases. Every pass uses the same joint palette.
struct CastJoint { float4 q,d; };
struct CastPose { float4 root,axis,tint; CastJoint joints[20]; float4 room,source; };
struct CastVertex {
    packed_float3 p;
    char4 n;
    ushort skin[5];
    ushort material;
    ushort2 uv;
};
struct CastSurface { float4 base,finish; };
struct CastFragment {
    float4 p [[position]];
    float3 world;
    float3 normal;
    float3 uvMask;
    float4 tint [[flat]];
    float above;
    half3 spill;
    uint material [[flat]];
};
struct CastPatch { float4 centre,axes; };
struct CastStep { float4 p [[position]]; float3 fade; };

static inline float3 castTurn(float3 a,float2 heading) {
    return float3(heading.x*a.x-heading.y*a.y,heading.y*a.x+heading.x*a.y,a.z);
}
static inline float3 castRotate(float4 q,float3 v) {
    return v+2.f*cross(q.xyz,cross(q.xyz,v)+q.w*v);
}
static inline CastJoint castWeights(CastVertex v,constant CastPose& obj) {
    // Blender's dual-quaternion blend uses antipodal correction against the
    // running sum. Coefficients are the original 1/127 weights, without pruning.
    ushort bits=v.skin[0];
    CastJoint a=obj.joints[bits>>8];
    if(v.skin[1]==0)return a;
    float4 q=a.q*float(bits&255),d=a.d*float(bits&255);
    for(uint k=1;k<5;k++) {
        bits=v.skin[k];if(!bits)break;
        CastJoint t=obj.joints[bits>>8];
        float w=float(bits&255)*(dot(q,t.q)<0.f?-1.f:1.f);
        q+=w*t.q;d+=w*t.d;
    }
    float scale=rsqrt(max(dot(q,q),1.e-15f));
    return CastJoint{q*scale,d*scale};
}
static inline float3 castPoint(float3 p,CastJoint joint,constant CastPose& obj) {
    float4 q=joint.q,d=joint.d;
    float3 loc=castRotate(q,p)+2.f*(q.w*d.xyz-d.w*q.xyz+cross(q.xyz,d.xyz));
    return obj.root.xyz+obj.root.w*castTurn(loc,obj.axis.xy);
}
vertex float4 castDepth(uint id[[vertex_id]],uint actor[[instance_id]],
                      device const CastVertex* vertices[[buffer(0)]],
                      constant CastPose* poses[[buffer(1)]],constant U& u[[buffer(2)]]) {
    CastVertex v=vertices[id];
    constant CastPose& obj=poses[actor];
    float3 p=castPoint(float3(v.p),castWeights(v,obj),obj);
    return u.shadow*float4(p,1);
}
vertex CastFragment castVertex(uint id[[vertex_id]],uint actor[[instance_id]],
                      device const CastVertex* vertices[[buffer(0)]],
                      constant CastPose* poses[[buffer(1)]],constant U& u[[buffer(2)]]) {
    CastVertex v=vertices[id];
    constant CastPose& obj=poses[actor];
    CastJoint joint=castWeights(v,obj);
    float3 p=castPoint(float3(v.p),joint,obj);
    CastFragment out;
    out.world=p;
    out.normal=castTurn(castRotate(joint.q,float3(v.n.xyz)*(1.f/127.f)),obj.axis.xy);
    out.uvMask=float3(float2(v.uv)*(1.f/65535.f),float(v.n.w)*(1.f/127.f));
    out.material=uint(v.material);
    out.tint=obj.tint;
    out.above=p.z-obj.root.z-obj.axis.z;
    // At fixed reading places integrate the architectural light field once
    // per seat. The dynamic normal still follows the head, eyes and hands.
    out.spill=half3(obj.room.xyz*(.46f+.54f*saturate(dot(out.normal,obj.source.xyz))));
    if(u.image.z>.5f)p.z=.015f-p.z;
    out.p=u.cam.vp*float4(p,1.f);
    return out;
}
constexpr sampler castSampler(address::clamp_to_edge,filter::linear,mip_filter::linear,max_anisotropy(4));
static inline Buff castLighting(CastFragment o,constant U& u,device const CastSurface* surfaces,
                            depth2d<float> sh,texture2d_array<half> scans) {
    if(o.tint.w<.999f&&fract(52.982f*fract(dot(floor(o.p.xy),float2(.06711056,.00583715))))>o.tint.w)
        discard_fragment();
    float3 p=o.world,eye=u.cam.eye.xyz;
    if(u.image.z>.5f)eye.z=.015f-eye.z;
    float3 delta=eye-p;
    float dist=length(delta);
    float3 V=delta/max(.0001f,dist);
    float3 geo=cross(dfdx(p),dfdy(p));
    geo*=rsqrt(max(dot(geo,geo),1.e-26f));
    float3 N=dot(o.normal,o.normal)>1.e-7f?normalize(o.normal):geo;
    if(dot(N,V)<0.f)N=-N;
    CastSurface mat=surfaces[o.material];
    float3 base=mat.base.xyz;
    float rough=mat.base.w;
    float metallic=mat.finish.x,coat=mat.finish.y;
    bool body=mat.finish.w>.5f;
    if(body) {
        float3 raw=float3(scans.sample(castSampler,o.uvMask.xy,uint(mat.finish.w-.5f)).rgb);
        // In linear RGB, the source HSV adjustment reduces saturation to
        // .888 and scales value to .813. Preserve exposed red skin and hands.
        float value=max(raw.x,max(raw.y,raw.z));
        base=.813f*mix(float3(value),raw,.888f);
        float allow=saturate((.023f-(base.r-base.g))*(1.f/.0189f));
        base*=mix(float3(1.f),o.tint.xyz,allow*saturate(o.uvMask.z));
    }
    base=max(base,float3(.0015f));
    float3 sun=u.sun.xyz;
    float vis=occ(p,N,sh,u);
    float up=saturate(N.z*.465f+.505f);
    float3 hemi=mix(float3(.211f,.202f,.193f),float3(.684f,.759f,.884f),up);
    float3 key=mix(float3(1.075f,.996f,.887f),float3(1.331f,.746f,.402f),u.mood.y);
    float light=saturate(dot(N,sun))*vis*u.sun.w;
    float fill=1.f-.278f*(1.f-smoothstep(.009f,.316f,o.above));
    float facing=saturate(dot(N,V));
    float edge=pow(1.f-facing,4.f);
    float3 R=reflect(-V,N);
    float3 reflected=mix(float3(.108f,.112f,.118f),float3(.55f,.634f,.784f),saturate(R.z*.84f+.47f));
    float roughPower=mix(142.f,5.f,rough*rough);
    float glint=pow(saturate(dot(R,sun)),roughPower)*vis*u.sun.w;
    float3 ambient=hemi*(.60f+.40f*vis);
    float3 lit=base*(ambient+key*light)*fill*(1.f-.74f*metallic);
    // Loose fibres catch the sky near grazing angles. Painted frames and
    // moving spokes take a narrow clearcoat highlight with a cool sky tint.
    if(body) {
        lit+=edge*.044f*reflected*(.44f+.56f*up)*fill;
        lit+=key*glint*.005f;
    } else {
        float3 F=mix(float3(.022f),base,metallic);
        F=mix(F,float3(.75f),edge);
        lit+=reflected*F*(.047f+.324f*coat+.945f*metallic)*(.43f+.57f*vis);
        lit+=key*glint*(.016f+.14f*coat+.39f*metallic)*(.285f+.715f*F);
    }
    float3 colour=lit*u.mood.z;
    float dark=pow(saturate(1.f-u.mood.z),1.17f);
    colour+=base*dark*float3(.093f,.117f,.184f);
    // Warm spill at the peristyle and neighbouring seating.
    float warmth=exp(-.056f*(p.y+4.f)*(p.y+4.f))*(1.f-smoothstep(9.f,16.f,abs(p.x)));
    colour+=dark*warmth*base*float3(.525f,.29f,.134f)*(.61f+.39f*up);
    colour+=base*float3(o.spill)*mix(float3(1.f),float3(1.08f,.935f,.783f),dark)*fill;
    colour+=base*mat.finish.z;
    float hazeAmount=1.f-exp(-max(dist-9.f,0.f)*.00038f);
    colour=mix(colour,float3(.337f,.407f,.495f)*u.mood.z,hazeAmount);
    Buff result;result.base=half4(half3(colour),0.h);result.norm=half4(half3(N),half(dist));return result;
}
fragment Buff castColour(CastFragment o[[stage_in]],constant U& u[[buffer(2)]],
                        device const CastSurface* surfaces[[buffer(0)]],
                        depth2d<float> sh[[texture(0)]],texture2d_array<half> scans[[texture(1)]]) {
    return castLighting(o,u,surfaces,sh,scans);
}
fragment half4 castMirror(CastFragment o[[stage_in]],constant U& u[[buffer(2)]],
                           device const CastSurface* surfaces[[buffer(0)]],
                           depth2d<float> sh[[texture(0)]],texture2d_array<half> scans[[texture(1)]]) {
    if(o.world.z<.052f)discard_fragment();
    return castLighting(o,u,surfaces,sh,scans).base;
}
vertex CastStep castStep(uint id[[vertex_id]],uint index[[instance_id]],
                         constant CastPatch* patches[[buffer(0)]],constant U& u[[buffer(2)]]) {
    CastPatch cell=patches[index];
    constexpr float2 corner[6]={float2(-1,-1),float2(1,-1),float2(-1,1),
                                float2(-1,1),float2(1,-1),float2(1,1)};
    float2 t=corner[id];
    float3 p=cell.centre.xyz+castTurn(float3(t*cell.axes.zw,0.f),cell.axes.xy);
    CastStep o;o.p=u.cam.vp*float4(p,1.f);o.fade=float3(t,cell.centre.w);return o;
}
fragment half4 castAO(CastStep o[[stage_in]]) {
    float x=saturate(1.f-dot(o.fade.xy,o.fade.xy));
    return half4(.001h,.001h,.001h,half(.357f*x*x*o.fade.z));
}

