#include <metal_stdlib>
using namespace metal;
struct V {packed_float3 p;char4 norm;};
struct Shot {float4x4 vp,inv;float4 eye;};
struct U {Shot cam;float4x4 shadow;float4 sun;float4 image;float4 mood;};
struct Emitter { float4 location, direction, colour; };
struct Fixtures { float4 counts; Emitter lights[20]; };
struct Var {float4 p[[position]];float3 loc;float3 norm;float4 finish;float2 cloth;};
struct Pull {
    float4 p[[position]];
    interpolant<float3,interpolation::perspective> loc;
    float3 norm;float4 finish;
    interpolant<float2,interpolation::perspective> cloth;
};
struct Buff {half4 base[[color(0)]];half4 norm[[color(1)]];};
constexpr sampler smp(filter::linear,address::clamp_to_edge);
constexpr sampler tile(address::repeat,filter::linear,mip_filter::linear);
constexpr sampler cmpf(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
float hash12(float2 vec){
    float3 v=fract(float3(vec.xyx)*float3(.1031,.11369,.13787));
    v+=dot(v,v.yzx+19.19);return fract((v.x+v.y)*v.z);
}
float noise(float2 p){
    float2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
    return mix(mix(hash12(a),hash12(a+float2(1,0)),b.x),mix(hash12(a+float2(0,1)),hash12(a+1.),b.x),b.y);
}
float3 sky(float3 dir,texture2d_array<half> env,constant U& u){
    dir=normalize(dir);float2 co=float2(fract(atan2(dir.y,dir.x)*.15915494+.38),acos(clamp(dir.z,.016,.9999))*.318309886);
    float3 s=float3(env.sample(smp,co,0,level(0)).rgb);
    if(u.mood.x>0) s=mix(s,float3(env.sample(smp,co,2,level(0)).rgb),u.mood.x);
    if(u.mood.y>0)s=mix(s,float3(env.sample(smp,co,1,level(0)).rgb)*float3(.61,.58,.74),u.mood.y);
    s*=u.mood.z*float3(.845,.89,.966);
    s=mix(s,float3(.34,.42,.48)*u.mood.z,saturate(-dir.z*1.8));
    return s;
}
vertex float4 depthVert(uint id[[vertex_id]],uint ins[[instance_id]],device const V* vert[[buffer(0)]],device const float4x4* xf[[buffer(1)]],constant U& u[[buffer(2)]]){
    float4 local=xf[ins]*float4(float3(vert[id].p),1);
    if(u.image.w== -279.f&&abs(local.x)<5.824f&&local.y>=51.612f&&local.y<54.695f&&local.z>1.434f)local.z-=.279f;
    return u.shadow*local;
}
// Distance-dependent cloth relief. Time in SI seconds is continuous while walking.
float3 freeAir(float3 p, int kind,float4 flow){
 float t=flow.x;
 if(kind==24){
    // The same displacement law as wind.py. The baseline already carries
    // the still-air folds, including the embroidery and the stitched edge.
    float d=clamp((-p.x-.03)/1.95,0.f,1.f);
    float3 o=p;
    for(int j=0;j<2;j++){
        float phase=(j?12.1:6.66)*d+.56*(p.z-25.);
        float omega=t*(j?3.14159265:1.7951958);
        float amp=(j?.054:.164)*d;
        float dy=amp*(sin(phase-omega)-sin(phase));
        o+=float3(.132*d*dy,dy,.3*amp*(sin(phase-.74-omega)-sin(phase-.74)));
    }
    return o;
 }
 if(kind==4){
    float h=smoothstep(.43f,3.8f,p.z);
    float u=.021*flow.w*h*(.57*sin(.744*t-.53*p.x-.143*p.y)+.44*cos(.311*p.z+1.097*t));
    float3 q=p+u*float3(flow.yz,.15);
    return q+float3(.002,.003,.007)*h*sin(dot(p,float3(1.72,3.15,4.61))+3.727*t);
 }
 return p;
}


vertex Var geomVert(uint id[[vertex_id]],uint ins[[instance_id]],device const V* vert[[buffer(0)]],device const float4x4* xf[[buffer(1)]],constant U& u[[buffer(2)]],constant float4& col[[buffer(3)]],constant float4& weatherClock[[buffer(5)]]){
    auto q=vert[id];float4x4 m=xf[ins];Var o;float4 p=m*float4(float3(q.p),1);
    int kind=int(col.w+.5);
    p.xyz=freeAir(p.xyz,kind,weatherClock);
    o.loc=p.xyz;o.cloth=float2(.5,.5);
    if(kind>=25&&kind<=33){
        float2 uv=float2(float(id%37)/36.,1.-float(id/37)/87.);
        o.cloth=uv;
        float f=max(0.,sin(3.14159*uv.x)*sin(3.14159*uv.y));
        p.y+=f*.046*sin(2.68*weatherClock.x+uv.y*4.526-float(kind)*.56);
        o.loc.y=p.y;
    }
    float3x3 R=float3x3(m[0].xyz,m[1].xyz,m[2].xyz);
    o.norm=R*(float3(q.norm.xyz)/127./max(float3(.000001),float3(dot(R[0],R[0]),dot(R[1],R[1]),dot(R[2],R[2]))));
    if(u.image.z>.5)p.z=.015-p.z;
    o.p=u.cam.vp*p;o.finish=col;
    if(kind==34){
      o.norm=float3(0);
      o.cloth=float2(as_type<uchar4>(q.norm).xy)*.0005f;
    }
    if(kind==23){
      o.norm=float3(0);
      float3 gamma=float3(as_type<uchar4>(q.norm).xyz)/255.f;
      o.finish.rgb=gamma*gamma;
    }
    return o;
}
float occ(float3 p,float3 n,depth2d<float> sh,constant U& u){
    float4 tc=u.shadow*float4(p+n*.061,1);
    float2 suv=tc.xy*float2(.5,-.5)+.5;
    if(any(suv<.0003)||any(suv>.9997))return .8;
    float t=tc.z-.00018;
    float v=0.;
    const float2 po[8]={float2(-.23,-.21),float2(.37,-.49),float2(.18,.37),float2(-.66,.33),float2(.81,.04),float2(.55,.78),float2(-.77,-.56),float2(-.28,.95)};
    for(int i=0;i<8;i++)v+=sh.sample_compare(cmpf,suv+po[i]*u.image.w,t);
    float rim=max(abs(tc.x),abs(tc.y));
    float farZ=abs(tc.z-.5)*2.;
    float fade=max(smoothstep(.877,.996,rim),smoothstep(.91,.999,farZ));
    return mix(v*.125,.8,fade);
}
#if defined(UCL_MOTION_STUDIO)
constexpr sampler nearfield(filter::nearest,address::clamp_to_edge);
fragment half groundContact(float4 q[[position]],depth2d<float> heights[[texture(0)]]){
    float2 co=q.xy/float2(heights.get_width(),heights.get_height());
    float2 dir=float2(.261819,.965109);
    const float2x2 rot=float2x2(-.737369,.67549,-.67549,-.737369);
    float n=0.,b=0.;
    for(int i=0;i<56;i++){
        float t=(float(i)+.5)/56.;
        float radius=.031+1.175*t*t;
        float d=heights.sample(nearfield,co+dir*radius/float2(340,140));
        float reach=(1.-smoothstep(.065,.67,d))*(1.-smoothstep(.22,1.18,radius));
        n+=reach; b+=(1.-smoothstep(.18,.92,d));dir=rot*dir;
    }
    float shade=1.-exp(-(1.59*n+.81*b)/56.);
    return half(max(.23,1.-.88*shade));
}
#endif
float3 haze(float3 rgb,float dist,constant U& u){
    float h=1.-exp(-max(dist-9.,0.)*.00038);
    return mix(rgb,float3(.337,.407,.495)*u.mood.z,h);
}

// PROJECT_UCL / sparse architectural light field. This block follows U.
// A level in a different building or a source behind the world camera does
// not replace nearby fittings. Every visible surface uses its own world cell.
struct Lamp3Grid {
    float4 origin,inverse;
    uint4 dims;
    float4 settings;
};
struct Lamp3Node {
    uchar4 practical,daylight;
    char4 principal,skyward;
};
struct Lamp3Sum {
    float4 practical,daylight;
    float3 principal,skyward;
};
struct Lamp3Field {float3 irradiance,polish;float indoor;};
#define LAMP3_BINDINGS device const uint* lamp3Map [[buffer(8)]], device const Lamp3Node* lamp3Pool [[buffer(9)]], constant Lamp3Grid& lamp3Grid [[buffer(10)]], texture3d<half> lamp3Fine [[texture(7)]]
#define LAMP3_PARAMETERS device const uint* lamp3Map, device const Lamp3Node* lamp3Pool, constant Lamp3Grid& lamp3Grid, texture3d<half> lamp3Fine
#define LAMP3_FORWARD lamp3Map,lamp3Pool,lamp3Grid,lamp3Fine

static inline void lamp3Add(thread Lamp3Sum& s,Lamp3Node n,float weight,bool directional) {
    s.practical+=float4(n.practical)*weight;
    s.daylight+=float4(n.daylight)*weight;
    if(directional){
        s.principal+=float3(n.principal.xyz)*weight;
        s.skyward+=float3(n.skyward.xyz)*weight;
    }
}
static inline float3 lamp3Angle(float3 normal,float3 view,float3 incident,bool polished) {
    float ss=max(1.e-9f,dot(incident,incident));
    float3 axis=incident*rsqrt(ss);
    float power=saturate(sqrt(ss));
    float angle=saturate(dot(normal,axis));
    // The first angular moment contains the strength as well as the direction.
    // When emitters cancel, return a diffuse field instead of a dark seam.
    float bounce=mix(.582f,.286f+.778f*angle,power);
    float shine=0.f;
    if(polished){
        float cosine=saturate(dot(reflect(-axis,normal),view));
        float p=cosine*cosine;p*=p;p*=p;
        shine=p*p*power*(.32f+.68f*angle);
    }
    return float3(bounce,shine,power);
}
static inline Lamp3Field lamp3Gather(float3 world,float3 normal,float3 view,float dist,
                                    constant U& u,LAMP3_PARAMETERS) {
    Lamp3Field result={float3(0.f),float3(0.f),0.f};
    uint4 count=lamp3Grid.dims;
    if(!count.w||dist>=lamp3Grid.settings.w)return result;
    // Push a sample toward the air side of a partition. This is deliberately
    // shorter than one cell and does not shift with the viewer's position.
    float3 location=world+normal*.216f;
    float3 q=(location-lamp3Grid.origin.xyz)*lamp3Grid.inverse.xyz;
    if(any(q<0.f)||any(q>=float3(count.xyz)*4.f))return result;
    uint3 address=uint3(q);
    uint3 brick=address>>2u;
    uint ref=lamp3Map[(brick.z*count.y+brick.y)*count.x+brick.x];
    if(!ref||ref>count.w)return result;
    uint3 sub=address&3u;
    uint first=(ref-1u)*125u+sub.z*25u+sub.y*5u+sub.x;
    device const Lamp3Node* b=lamp3Pool+first;
    float3 f=fract(q);
    bool low=lamp3Grid.settings.y<.5f;
    bool polished=lamp3Grid.settings.y>1.5f;
    Lamp3Sum sum={float4(0.f),float4(0.f),float3(0.f),float3(0.f)};
    if(low) {
        // Six consistently oriented tetrahedra share cell faces. Unlike a
        // single nearest probe, this is continuous while walking and turning.
        float hi=max(f.x,max(f.y,f.z));
        float lo=min(f.x,min(f.y,f.z));
        float med=clamp(f.x+f.y+f.z-hi-lo,lo,hi);
        uint a=f.x>=max(f.y,f.z)?1u:(f.y>=f.z?5u:25u);
        uint z=f.z<=min(f.x,f.y)?25u:(f.y<=f.x?5u:1u);
        lamp3Add(sum,b[0],1.f-hi,false);
        lamp3Add(sum,b[a],hi-med,false);
        lamp3Add(sum,b[31u-z],med-lo,false);
        lamp3Add(sum,b[31],lo,false);
    } else {
        float3 g=1.f-f;
        lamp3Add(sum,b[0], g.x*g.y*g.z,true);
        lamp3Add(sum,b[1], f.x*g.y*g.z,true);
        lamp3Add(sum,b[5], g.x*f.y*g.z,true);
        lamp3Add(sum,b[6], f.x*f.y*g.z,true);
        lamp3Add(sum,b[25],g.x*g.y*f.z,true);
        lamp3Add(sum,b[26],f.x*g.y*f.z,true);
        lamp3Add(sum,b[30],g.x*f.y*f.z,true);
        lamp3Add(sum,b[31],f.x*f.y*f.z,true);
    }
    float fade=1.f-smoothstep(lamp3Grid.settings.z,lamp3Grid.settings.w,dist);
    sum.practical*=1.f/255.f;
    sum.daylight*=1.f/255.f;
    float day=smoothstep(.038f,.998f,u.mood.z);
    float dark=1.f-day;
    float energy=fade*lamp3Grid.settings.x*lamp3Grid.origin.w;
    float3 practical=sum.practical.xyz*sum.practical.xyz*energy;
    float3 daylight=sum.daylight.xyz*sum.daylight.xyz*energy;
    // Window-shaped sources fade with exterior luminance. Tungsten, task
    // lights and display cases keep both colour and intensity in the evening.
    practical*=mix(float3(.895f,.884f,.864f),float3(1.103f,1.025f,.893f),dark);
    daylight*=mix(float3(.027f,.042f,.083f),float3(.971f,1.004f,1.056f),day);
    float3 amp=low?float3(.55f+.145f*normal.z,0,0):lamp3Angle(normal,view,sum.principal*(1.f/127.f),polished);
    float3 win=low?float3(.55f+.113f*normal.z,0,0):lamp3Angle(normal,view,sum.skyward*(1.f/127.f),polished);
    float3 flow=practical*amp.x+daylight*win.x;
    float gate=max(flow.x,max(flow.y,flow.z));
    // An achromatic shoulder preserves the original fixture chromaticity.
    result.irradiance=flow/(1.f+.279f*gate);
    result.polish=(practical*amp.y+daylight*win.y)*.103f;
    result.indoor=fade*saturate(sum.practical.w)*saturate(lamp3Grid.settings.x*2.f);
    return result;
}

static inline void lamp3Apply(Lamp3Field field,int material,float daylight,
                              thread float3& illumination,thread float3& spec,thread float& wet) {
    if(material==17||material==21)return;
    float interior=field.indoor;
    float night=1.f-smoothstep(.04f,.86f,daylight);
    // Reduce the cool exterior wash and sky-dependent highlights inside.
    // Retain coloured wood, textile, plaster and tile albedos from the scene.
    illumination*=1.f-(.32f+.461f*night)*interior;
    illumination+=field.irradiance;
    if(material==2||material==7||material==15||material==18||material==20) {
        spec*=1.f-.38f*interior;
        spec+=field.polish*(material==15?.61f:1.f);
    }
    wet*=1.f-.976f*interior;
}


// Camera-independent, world-space probes. Gradual transitions at the actual
// volume boundaries and at distance prevent popping. No screen-history data.
constant float4 roomSpec14[103]={ float4(380.56600f,233.00900f,1.71200f,3.70000f),
float4(388.62100f,222.59300f,0.81200f,3.50000f),
float4(373.90100f,212.17000f,5.53000f,3.10000f),
float4(382.64200f,222.80400f,0.81200f,3.50000f),
float4(18.66000f,-396.36600f,2.56700f,2.70000f),
float4(23.18100f,-398.30900f,2.49100f,2.10000f),
float4(19.66100f,-406.42800f,4.18400f,2.40000f),
float4(26.30800f,-404.45500f,5.85900f,2.20000f),
float4(-75.74100f,88.81200f,1.60000f,2.40000f),
float4(-78.95960f,81.69930f,1.32000f,2.58000f),
float4(-77.17100f,82.23590f,1.41900f,1.43100f),
float4(-79.02700f,81.31330f,4.95400f,2.34000f),
float4(-79.02700f,81.31330f,8.52300f,2.34000f),
float4(-79.02700f,81.31330f,12.09200f,2.34000f),
float4(-79.02700f,81.31330f,16.35500f,2.34000f),
float4(-79.02700f,81.31330f,19.83000f,2.34000f),
float4(-79.02700f,81.31330f,23.29000f,2.34000f),
float4(-79.02700f,81.31330f,26.68500f,2.34000f),
float4(-79.02700f,81.31330f,29.79100f,2.34000f),
float4(74.98000f,-65.83000f,1.67300f,2.09000f),
float4(74.96000f,-60.38500f,1.66900f,1.38000f),
float4(74.84100f,-51.94200f,1.61400f,1.71900f),
float4(74.67400f,-43.00800f,1.65000f,2.39100f),
float4(74.15000f,-31.22800f,1.68400f,2.44000f),
float4(74.18200f,-15.40200f,1.66700f,4.16700f),
float4(87.21500f,-6.41400f,1.37100f,3.93000f),
float4(99.71500f,-6.61200f,1.06100f,2.03000f),
float4(113.32400f,-40.74000f,1.69800f,2.70000f),
float4(115.34000f,-16.77200f,1.69700f,3.70000f),
float4(123.21000f,-7.13000f,1.66400f,3.65000f),
float4(131.22300f,-10.72700f,1.69700f,1.82500f),
float4(131.25100f,-16.34400f,3.29700f,1.46700f),
float4(154.86400f,-11.14900f,1.96500f,2.61600f),
float4(154.32200f,-73.74800f,1.66300f,4.50000f),
float4(164.70100f,-62.97000f,-0.98100f,2.80000f),
float4(169.04200f,-56.30400f,2.51600f,1.97000f),
float4(169.65300f,-53.67600f,2.56400f,2.23000f),
float4(169.56700f,-49.97200f,2.57600f,2.21000f),
float4(169.17200f,-44.27100f,1.64500f,3.05000f),
float4(169.14000f,-29.97000f,1.67200f,2.40000f),
float4(176.18800f,-10.64200f,1.63800f,3.26000f),
float4(176.58300f,-14.67900f,1.58200f,2.16000f),
float4(177.97000f,-19.34400f,1.67700f,2.06700f),
float4(177.16600f,-24.67300f,1.12800f,3.02000f),
float4(179.35900f,-30.21500f,1.10000f,2.97900f),
float4(174.13900f,-32.18700f,3.70500f,1.69600f),
float4(185.79000f,-10.71300f,1.72000f,3.20000f),
float4(186.21200f,-14.89100f,1.68500f,2.39000f),
float4(188.56200f,-18.41500f,1.79700f,1.84000f),
float4(185.54800f,-14.72300f,6.43100f,2.36600f),
float4(205.62800f,-7.79200f,1.72100f,4.44900f),
float4(215.21000f,-7.61800f,1.66700f,4.12200f),
float4(220.47800f,-7.61700f,1.66000f,4.53100f),
float4(225.66200f,-11.28900f,1.60500f,2.84900f),
float4(228.93900f,-16.41600f,1.69000f,3.10000f),
float4(234.71800f,-7.77100f,2.17300f,3.90000f),
float4(237.97700f,-9.11000f,1.69100f,4.51000f),
float4(35.26000f,87.72000f,1.74000f,5.10000f),
float4(34.54000f,81.63800f,1.72000f,4.32000f),
float4(36.87000f,76.15000f,1.48000f,4.28000f),
float4(32.81600f,74.34000f,1.70000f,3.46000f),
float4(39.16200f,72.35400f,2.05000f,3.30000f),
float4(35.48100f,69.24000f,3.52000f,3.81000f),
float4(36.54700f,64.17400f,4.83000f,3.79000f),
float4(37.91000f,66.84000f,8.91300f,4.20000f),
float4(36.73000f,73.25300f,12.58000f,5.07000f),
float4(35.36000f,70.37200f,16.59000f,4.60000f),
float4(35.42000f,69.45400f,21.11000f,5.39000f),
float4(32.13200f,67.72600f,-2.16700f,3.12000f),
float4(-0.15800f,27.55000f,2.86000f,2.06000f),
float4(0.16500f,36.22300f,2.78000f,2.11000f),
float4(-0.22000f,39.83600f,2.89000f,3.16000f),
float4(-0.64000f,45.36500f,3.00800f,4.84000f),
float4(-5.36200f,48.11200f,2.88000f,3.04000f),
float4(5.26400f,43.45000f,2.97100f,3.26000f),
float4(0.64000f,52.18000f,3.21400f,3.14000f),
float4(-9.36300f,45.79300f,2.92000f,2.94000f),
float4(-2.09000f,57.55000f,6.87800f,5.50000f),
float4(-6.13300f,62.21000f,4.78000f,4.30000f),
float4(1.13000f,65.09400f,4.98100f,4.80000f),
float4(-1.96400f,66.01800f,8.69000f,5.14000f),
float4(-6.10800f,70.86400f,3.24700f,3.21000f),
float4(1.45300f,71.21900f,2.62000f,2.21000f),
float4(-4.12000f,72.34100f,2.71400f,1.68000f),
float4(-1.90500f,73.11200f,2.43000f,1.83200f),
float4(0.47100f,73.28300f,2.49100f,1.53200f),
float4(-3.41500f,76.51000f,4.59000f,3.30000f),
float4(-0.01200f,77.85000f,4.80600f,4.33000f),
float4(-2.11000f,70.05300f,10.28800f,5.59000f),
float4(11.71400f,91.27400f,2.33400f,3.18300f),
float4(10.81200f,88.14000f,3.54900f,3.09600f),
float4(8.12200f,86.33100f,3.51800f,2.07000f),
float4(13.74000f,85.89200f,3.52800f,2.92000f),
float4(10.83400f,81.77300f,3.61300f,2.51000f),
float4(11.15800f,84.55900f,6.31000f,3.74300f),
float4(6.23600f,87.69400f,3.48400f,2.56200f),
float4(11.51900f,90.21200f,4.81400f,2.97200f),
float4(0.07100f,28.91300f,8.05900f,4.18200f),
float4(-3.32000f,35.40500f,8.03300f,3.51100f),
float4(0.12800f,41.32100f,8.08600f,3.16300f),
float4(4.24700f,45.86200f,8.26200f,3.02000f),
float4(-1.21200f,51.43600f,8.13600f,3.61300f),
float4(0.64000f,40.91100f,12.27300f,5.79000f) };
// Octahedral charts are blurred in linear light. Pull the reflection vector
// toward a fixed wall distance for parallax, then read the two packed lobes.
static inline float3 reflection14(texture3d<half> cache,float3 p,float3 r,int i) {
    float4 pivot=roomSpec14[i];
    float3 q=p-pivot.xyz;
    float3 u=r+q*min(1.f/pivot.w,.82f/max(.01f,length(q)));
    u/=max(.001f,dot(abs(u),float3(1.f)));
    float2 a=(u.z>=0.f)?u.xy:(1.f-abs(u.yx))*select(float2(-1.f),float2(1.f),u.xy>=float2(0.f));
    float slices=float(cache.get_depth());
    float3 uv=float3(.5f+a.x*.495f,.25f+a.y*.244f,((slices>740.f?1943.5f:slices>390.f?683.5f:371.5f)+float(i))/slices);
    constexpr sampler tri(coord::normalized,address::clamp_to_edge,filter::linear);
    float3 enc=float3(float2(cache.sample(tri,uv).rg),float(cache.sample(tri,uv+float3(0.f,.5f,0.f)).r));
    return 2.f*enc*enc;
}
static inline void arrival14(float3 p,float3 N,float3 v,int mat,float dist,float daylight,float3 albedo,
                           Lamp3Field lights,texture3d<half> cache,float gain,
                           thread float3& illumination,thread float3& spec){
    if(gain<.01f||dist>=30.f||mat==17||mat==3||mat==2||mat==4||mat==5)return;
    float3 lo;float h,z,d;int first=0,last=4;
    if(p.x>346.f&&p.x<396.f&&p.y>204.f&&p.y<240.f){
        lo=float3(347.f,204.88f,-4.10f);h=.214f;z=0.f;d=64.f;
    }else if(p.y< -389.f&&p.y> -416.f&&p.x>11.f&&p.x<49.f){
        lo=float3(11.50f,-415.65f,-4.18f);h=.164f;z=64.f;d=83.f;first=4;last=8;
    }else if(p.x< -58.f&&p.x> -95.f&&p.y>71.f&&p.y<97.f){
        lo=float3(-94.f,71.25f,-1.87f);h=.156f;z=147.f;d=224.f;first=8;last=19;
    } else if(cache.get_depth()>390 && p.x>49.f && p.x<248.f && p.y<17.f && p.y> -81.f){
  if(p.y < -26.22f && p.x<110.f){
    lo=float3(50.00000f,-72.70000f,-1.91000f);h=0.30000f;z=371.00000f;d=42.00000f;
    first=19;last=24;
  }
  else if(p.x<111.f){
    lo=float3(65.71700f,-28.12000f,-2.13000f);h=0.27800f;z=413.00000f;d=44.00000f;
    first=24;last=27;
  }
  else if(p.x<163.6f && p.y> -44.1f){
    lo=float3(107.25800f,-47.82000f,-1.92000f);h=0.31500f;z=457.00000f;d=41.00000f;
    first=27;last=33;
  }
  else if(p.y< -41.68f){
    lo=float3(131.76400f,-79.88900f,-5.11700f);h=0.24100f;z=498.00000f;d=68.00000f;
    first=33;last=39;
  }
  else if(p.x<203.412f){
    lo=float3(156.98000f,-41.23100f,-3.62900f);h=0.23800f;z=566.00000f;d=64.00000f;
    first=39;last=50;
  }
  else if(true){
    lo=float3(194.74800f,-32.00900f,-2.11500f);h=0.23500f;z=630.00000f;d=53.00000f;
    first=50;last=57;
  }
  else return;
} else if(cache.get_depth()>740 && p.x>15.02f && p.y>53.724f && p.x>11.04600f && p.x<66.15000f && p.y>53.07100f && p.y<92.43100f && p.z>-5.32000f && p.z<28.62800f){
    lo=float3(11.04600f,53.07100f,-5.32000f);h=0.24600f;z=683.00000f;d=138.00000f;
    first=57;last=69;
}
else if(cache.get_depth()>740 && p.y<54.524f && p.z>.822f && p.z<6.306f && abs(p.x)<12.73f && p.x>-17.32000f && p.x<27.03200f && p.y>25.47000f && p.y<57.15000f && p.z>-1.56000f && p.z<9.13200f){
    lo=float3(-17.32000f,25.47000f,-1.56000f);h=0.19800f;z=1097.00000f;d=54.00000f;
    first=69;last=77;
}
else if(cache.get_depth()>740 && p.y>54.523f && (p.y<79.83f || (p.y<81.876f && p.x<7.11f)) && p.x>-20.53000f && p.x<21.58200f && p.y>52.15000f && p.y<82.23000f && p.z>-1.20300f && p.z<19.47700f){
    lo=float3(-20.53000f,52.15000f,-1.20300f);h=0.18800f;z=1259.00000f;d=110.00000f;
    first=77;last=89;
}
else if(cache.get_depth()>740 && p.y>79.82f && p.x>-11.42100f && p.x<22.40300f && p.y>75.90000f && p.y<100.06000f && p.z>-1.68000f && p.z<10.55100f){
    lo=float3(-11.42100f,75.90000f,-1.68000f);h=0.15100f;z=1589.00000f;d=81.00000f;
    first=89;last=97;
}
else if(cache.get_depth()>740 && p.z>6.307f && p.y>25.482f && p.y<54.524f && abs(p.x)<12.49f && p.x>-26.70000f && p.x<39.82800f && p.y>18.90000f && p.y<66.42000f && p.z>5.72000f && p.z<16.70900f){
    lo=float3(-26.70000f,18.90000f,5.72000f);h=0.29700f;z=1832.00000f;d=37.00000f;
    first=97;last=103;
} else return;
    float3 pos=(p-lo)/h+N*1.19f;
    float3 margin=min(pos,float3(224.f,160.f,d)-pos);
    float fade=smoothstep(.65f,5.f,min(margin.x,min(margin.y,margin.z)));
    if(fade<=.001f)return;
    constexpr sampler tri(coord::normalized,address::clamp_to_edge,filter::linear);
    pos.z+=z;
    float2 s=float2(cache.sample(tri,pos/float3(224.f,160.f,float(cache.get_depth()))).rg);
    float inside=max(lights.indoor,smoothstep(.053f,.49f,s.y)*.886f);
    float mask=gain*fade*(1.f-smoothstep(16.f,30.f,dist));
    // Occurrence-specific transport for the glazed forum, high refectory,
    // stage house and foyer. Local indirect RGB and skylight use the same
    // air cells as the geometrical occlusion and direct light fields.
    if(first>=57) {
        float3 stride=float3(0.f,0.f,d);
        float3 extent=float3(224.f,160.f,float(cache.get_depth()));
        float4 energy=float4(half4(cache.sample(tri,(pos+stride)/extent).rg,
                             cache.sample(tri,(pos+2.f*stride)/extent).rg));
        energy=.5f*energy*energy;
        float3 warm=float3(1.f,.882f,.727f);
        float3 neutral=float3(.913f,.991f,1.094f);
        float day=smoothstep(.032f,.913f,daylight);
        float lightness=dot(albedo,float3(.237f,.663f,.1f));
        float edge=pow(1.f-saturate(dot(N,v)),4.f);
        float up=saturate(.52f+.47f*N.z);
        float3 specular=reflect(-v,N);
        float3 world=illumination;
        float cover=clamp(1.19f-.88f*s.x,.434f,1.076f);
        float3 glow=energy.rgb*(1.73f+.52f*up)*mix(warm,float3(1.f),.66f*day);
        float3 daylightTerm=neutral*day*sqrt(max(.0f,energy.w))*(.271f+.528f*up);
        float fill=.804f+.429f*s.y;
        float strength=mask;
        bool atrium=first==57;
        bool hall=first==69;
        bool auditorium=first==77;
        bool lobby=first==89;
        if(first==97){
            // Fig. 38, Donaldson Library. Bright lateral light, a warm
            // long-table datum and deliberately dark coffer grounds.
            float side=smoothstep(1.65f,6.1f,abs(p.x));
            float patch=.73f+.27f*cos((p.y-28.706f)*1.5728f);
            float wall=saturate(.45f+.55f*abs(N.x));
            float height=smoothstep(7.1f,13.324f,p.z);
            float3 window=float3(.972f,.986f,1.047f)*day*(.17f+.43f*side)*(.47f+.53f*patch)*(.7f+.3f*wall);
            float3 fillLight=window+glow*1.67f+daylightTerm+.092f;
            float3 ceiling=float3(1.083f,1.027f,1.075f)*(.12f+.15f*s.y)*height;
            float3 bounce=world*(.978f+.478f*s.y)+fillLight+ceiling;
            float flow=smoothstep(25.54f,26.847f,p.y)*(1.f-smoothstep(11.26f,12.48f,abs(p.x)));
            illumination=mix(world,bounce*mix(1.f,cover,.57f),strength*flow);
            if(p.z>10.67f&&lightness<.053f&&abs(p.x)<4.762f){
                spec+=float3(.023f,.019f,.022f)*(.577f+.446f*s.y)*strength*flow;
            }
        }
        if(atrium){
            // North-facing sawtooth and open floor. A view high into the
            // lantern receives diffuse light through the true roof aperture.
            float2 disk=(p.xy-float2(35.617f,70.165f))/float2(7.84f,9.841f);
            float cone=exp(-dot(disk,disk)*.928f);
            float3 toRoof=normalize(float3(35.71f,69.634f,25.676f)-p);
            float approach=smoothstep(87.5f,89.37f,p.y);
            float3 lantern=neutral*cone*day*(.57f+.41f*saturate(dot(toRoof,N)));
            float entrance=exp(-.053f*(p.y-87.45f)*(p.y-87.45f));
            float3 arch=lantern*(.472f+.43f*s.y)+.17f*day*neutral*entrance;
            float3 atrial=world*fill+glow*1.347f+daylightTerm+arch;
            illumination=mix(world,mix(atrial,world*1.016f,approach)*cover,strength);
            if(mat==44||mat==47||mat==13){
                float2 u=(p.xy+specular.xy*max(0.f,24.f-p.z)/max(.14f,specular.z)-float2(35.6f,70.2f))/float2(7.21f,5.54f);
                float soft=exp(-.722f*dot(u,u))*smoothstep(.08f,.8f,specular.z);
                spec+=strength*soft*day*neutral*(.023f+.123f*edge)*up;
            }
        }
        if(hall){
            // Lit from the two long walls. The third west opening and
            // last east opening have less borrowed light from the terrace.
            float area=0.f;
            for(int j=0;j<4;j++){
                for(int k=-1;k<=1;k+=2){
                   float3 opening=float3(12.007f*float(k),41.419f+3.979f*j,3.36f)-p;
                   float d2=dot(opening,opening);
                   float3 inRay=opening*rsqrt(max(.0001f,d2));
                   float present=(j==2&&k==-1)?.4f:(j==3&&k==1)?0.f:1.f;
                   float omega=.128f+.872f*abs(inRay.x);
                   float direct=saturate(dot(inRay,N));
                   float t=present*omega*(k<0?1.485f:.648f)/(d2+4.166f);
                   area+=t*(.32f+.85f*direct);
                   if(mat==15||mat==44||mat==47||mat==45){
                       float match=saturate(dot(specular,inRay));
                       spec+=day*neutral*t*(.061f+.731f*edge)*pow(match,11.f)*strength;
                   }
                }
            }
            float nearWindow=smoothstep(37.236f,39.061f,p.y)*(1.f-smoothstep(10.146f,11.573f,abs(p.x)));
            float3 roof=day*neutral*area*4.371f*nearWindow;
            float bounce=smoothstep(37.95f,41.1f,p.y)*(.116f+.149f*day);
            float3 indirect=glow*1.72f+daylightTerm+roof+float3(1.f,.934f,.824f)*bounce;
            float feet=saturate(1.f-(p.z-1.226f)*5.373f);
            float kick=.176f*(1.f-abs(N.z))*(.46f+.54f*s.y);
            float3 bounceLight=(world*(fill+.105f)+indirect)*cover;
            illumination=mix(world,bounceLight*(1.f-kick*feet),strength);
        }
        if(auditorium){
            // Track lighting on the forestage. Additional warmth comes from
            // occupied cells, not from a tint on the upholstered geometry.
            float fore=exp(-.049f*(p.y-74.106f)*(p.y-74.106f));
            float cone=0.f;
            for(int j=0;j<4;j++){
               float3 ax=float3(-6.985f+j*3.413f,67.2f,12.482f);
               float3 r=normalize(p-ax);
               float3 w=normalize(float3(-6.056f+j*2.772f,74.965f,2.15f)-ax);
               float a=saturate(dot(r,w));
               cone+=pow(a,112.f)*(.214f+.886f*saturate(dot(-r,N)));
            }
            float row=smoothstep(56.317f,59.37f,p.y)*(1.f-smoothstep(68.9f,71.749f,p.y));
            float middle=1.f-smoothstep(6.65f,10.936f,abs(p.x+1.967f));
            float highlight=.153f+.383f*up;
            float roof=.52f+.48f*smoothstep(1.054f,3.22f,p.z);
            float3 top=warm*(.481f*cone+fore*highlight*.338f+row*highlight*roof*.729f)*middle;
            float3 ambience=(world*(.628f+.593f*s.y)+top+glow*1.482f+daylightTerm*.47f)*cover;
            float clouds=smoothstep(8.54f,12.39f,p.z)*middle;
            float shade=abs(N.z)*clouds;
            ambience*=mix(float3(1.f),float3(.792f,.847f,.914f),shade);
            // Adjacent dimmer groups in the lighting bridge.
            float offAxis=cos(.837f*p.x-.217f*p.y)+.677f*cos(p.x*.592f+p.y*1.365f);
            ambience*=1.f+.047f*row*middle*offAxis;
            illumination=mix(world,ambience,strength);
            if(mat==16){
                float rim=pow(1.f-saturate(dot(N,v)),2.43f);
                float field=clamp(albedo.x*6.02f,.11f,1.f);
                float velvet=smoothstep(.06f,.185f,albedo.r-albedo.g);
                float3 fibre=mix(float3(.006f),float3(.092f,.036f,.041f),velvet);
                spec+=fibre*strength*(.062f+.979f*rim)*field*cover*(.22f+1.76f*s.y);
                illumination+=strength*velvet*float3(.17f,.235f,.236f)*(.31f+.689f*up);
            }
            // The visual guide shows the house lights on. Local form factors
            // correspond to the fixed brass pearls on each third of the
            // 36-facet balcony and wall wash from the aisle downlights.
            float centreX=p.x+2.018f;
            float along=abs(centreX);
            float depth=p.y-65.228f-.026f*centreX*centreX;
            float3 pearl=float3(1.f,.694f,.431f);
            if(along<8.591f && abs(depth)<.742f && abs(p.z-7.108f)<.666f){
                float f=(centreX/(8.345f/18.f)+17.5f);
                int nearIndex=int(clamp(round(f),0.f,35.f));
                float gold=0.f;
                float halo=0.f;
                for(int j=max(0,nearIndex-1);j<=min(35,nearIndex+1);++j){
                    if(j%3==1)continue;
                    float x=(float(j)-17.5f)*(8.345f/18.f);
                    float3 foot=float3(x-2.018f,65.22940f+.026f*x*x,7.108f);
                    float3 outward=normalize(float3(-.052f*x,1.f,0.f));
                    float3 away=foot+outward*.196f-p;
                    float sq=dot(away,away);
                    float spill=.0162f/(.0051f+sq);
                    float3 lightRay=foot+outward*.164f-p;
                    float ahead=dot(lightRay,v);
                    float3 across=lightRay-v*ahead;
                    float ring=dot(across,across);
                    float aperture=clamp(.0032f*(dist-ahead),.0231f,.0663f);
                    float rr=ring/(aperture*aperture);
                    // Filter the luminous rim in angular space. Only receivers
                    // on or behind the luminous lip have an unobstructed ray.
                    float visible=smoothstep(-.022f,.008f,ahead)*(1.f-smoothstep(.176f,.33f,ahead));
                    halo+=visible*(1.14f*exp(-.82f*rr)+.105f*exp(-.091f*rr));
                    gold+=spill*(.31f+.69f*saturate(dot(N,away)*rsqrt(max(.0001f,sq))))*(1.f-smoothstep(.070f,.391f,sq));
                }
                // Black tape, wood, and brass receive different amounts.
                illumination+=pearl*(gold*1.165f+.122f)*strength;
                spec+=pearl*strength*(gold*.0437f+halo);
                // The luminous faces themselves use the emissive path.
            }
            if(along>8.037f && p.z>1.81f){
                float side=1.f-smoothstep(.153f,1.793f,abs(along-10.542f));
                float point=0.f;
                for(int j=0;j<5;j++){
                   float y=j==0?69.521f:j==1?66.965f:j==2?62.162f:j==3?68.854f:59.121f;
                   float z=j==0?2.775f:j==1?3.247f:j==2?4.146f:j==3?6.936f:8.184f;
                   float h=z+3.104f-p.z;
                   float width=.213f+.219f*max(h,0.f);
                   float t=(p.y-y)/width;
                   point+=exp(-.49f*t*t)*smoothstep(-.212f,.544f,h)*(1.f-smoothstep(2.036f,3.699f,h));
                }
                point*=side*strength*1.21f;
                illumination+=point*float3(.747f,.644f,.467f);
                spec+=point*float3(.021f,.019f,.016f);
            }
            // Spill onto the cast soffit and the first rows below the curve.
            float rimZone=1.f-smoothstep(6.52f,8.71f,along);
            float ceiling=1.f-smoothstep(.21f,.71f,abs(p.z-6.548f));
            float pool=exp(-.194f*(depth+1.21f)*(depth+1.21f));
            float off=abs(centreX*.718f-round(centreX*.718f));
            float patch=.349f+.651f*exp(-14.6f*off*off);
            illumination+=warm*strength*rimZone*(.142f+.329f*patch)*ceiling*pool;
            if(mat==16&&p.y<70.893f&&p.y>58.f){
                float fill=saturate((albedo.r-albedo.b)*6.145f);
                float diffuse=.527f+.473f*saturate(.335f*N.y+.923f*N.z);
                float headlight=.356f+.431f*pool+.125f*patch;
                // Light falls away over the lower roll. The pile on a facing
                // cushion catches more across the nap than along it.
                float beam=saturate(.538f*N.z+.618f*N.y+.027f*N.x);
                float tangent=pow(saturate(.116f+.822f*abs(dot(N,float3(.222f,.721f,.654f)))),2.295f);
                float variation=.961f+.067f*cos(p.x*2.339f+p.z*.67f)+.046f*cos(p.y*2.604f);
                illumination*=mix(1.f,variation*(.718f+.346f*beam+.082f*tangent),fill*strength);
                illumination+=float3(.576f,.308f,.285f)*diffuse*headlight*strength*fill;
                spec*=mix(1.f,.637f,fill*strength);
                spec+=float3(.055f,.024f,.022f)*strength*fill*(.24f+.76f*up)*(headlight+edge*.931f);
            }
        }
        if(lobby){
            float lamp=exp(-.44f*(p.x-9.72f)*(p.x-9.72f)-.343f*(p.y-84.44f)*(p.y-84.44f));
            float front=smoothstep(89.637f,92.439f,p.y);
            float3 face=glow*1.456f+daylightTerm*.77f+lamp*float3(.18f,.058f,.027f);
            illumination=mix(world,mix(world*fill+face,world,front)*cover,strength);
        }
        // Rough local reflections from the two nearest physical probes.
        if((mat==45||mat==7||mat==40||mat==41||mat==44||(mat==15&&hall))&&dist<18.41f){
            int pick=first,other=first;
            float best=119.f,next=119.f;
            for(int j=first;j<last;j++){
                float3 t=roomSpec14[j].xyz-p;
                float a=dot(t,t)+.786f*t.z*t.z;
                if(a<best){other=pick;pick=j;next=best;best=a;}
                else if(a<next){other=j;next=a;}
            }
            float3 metal=reflection14(cache,p,specular,pick);
            float swap=.5f*(1.f-smoothstep(.0f,1.46f+.428f*best,next-best));
            if(swap>.003f)metal=mix(metal,reflection14(cache,p,specular,other),swap);
            float amount=(1.f-smoothstep(53.f,112.f,best))*strength*(1.f-smoothstep(11.f,18.41f,dist));
            float3 sheen=metal+glow*.396f+daylightTerm*.471f;
            if(mat==45||mat==7||mat==41){
                float3 alloy=mix(float3(1.f),albedo/max(lightness,.15f),.485f);
                float ray=mat==45?.675f:.325f;
                illumination*=1.f-ray*amount*.68f;
                spec=mix(spec,spec*.445f+ray*alloy*sheen*(.718f+.623f*edge),amount);
            }else if(mat==40)spec=mix(spec,spec*.391f+sheen*(.201f+.443f*edge),amount);
            else spec+=amount*sheen*(.033f+.17f*edge)*up*up;
        }
        return;
    }

    float ambient=clamp(1.03f-.84f*(s.x-.333f),.61f,1.12f);
    float diffuse=clamp(.639f+.906f*s.y,.62f,1.295f);
    float3 tint=mix(float3(.959f,.985f,1.02f),float3(1.073f,1.01f,.94f),s.y);
    float3 transport=ambient*mix(float3(1.f),tint*diffuse,inside);
    // Recessed masonry and yard surfaces receive less sky than the open
    // street. Screens and the eaves retain a cool, weak outer bounce.
    if(first>=19){
        float closeWall=smoothstep(.23f,.74f,s.x);
        float ambientSouth=clamp(1.116f-.83f*s.x,.47f,1.095f);
        float3 lampCurve=tint*(.785f+.895f*s.y);
        transport=ambientSouth*mix(float3(1.f),lampCurve,inside);
        transport*=1.f-.066f*closeWall*(1.f-inside);
    }
    illumination*=mix(float3(1.f),transport,mask*mix(first>=19?.812f:.294f,1.f,inside));
    // The oak cases have 4 separate LED valances. A 238 mm voxel cannot
    // represent the shadow of each 44 mm shelf. Integrate a short line at the
    // lip on its own register only. Bloom is never painted into the albedo.
    if(first==39 && p.x>173.622f && p.x<176.466f && p.y> -21.25f && p.y< -12.436f && p.z>-.028f && p.z<3.517f){
        float bay=(p.y+21.255f)*1.58874262f;
        float across=(fract(bay)-.5f)*.629429f;
        float inset=174.237f-p.x;
        float depth=inset-.185f;
        float bank=smoothstep(-.122f,.084f,inset)*(1.f-smoothstep(.525f,.587f,inset));
        float upper=p.z<1.562f?1.509f:(p.z<2.169f?2.115f:(p.z<2.789f?2.738f:3.351f));
        bool closed=bay>8.f && p.z<2.169f;
        if(closed)upper=2.105f;
        float below=upper-p.z;
        float3 delta=float3(depth,-.32f*across,below);
        float rsq=dot(delta,delta);
        float c=saturate(dot(N,delta)*rsqrt(.001f+rsq));
        float direct=(.263f+.761f*c)*(.482f+.55f*smoothstep(-.021f,.335f,below));
        float shadow=.94f-.29f*smoothstep(.19f,.31f,abs(across));
        float strength=.783f*shadow*(.283f+direct*rsqrt(.057f+rsq));
        float lower=closed?.67f+.51f*saturate(below):smoothstep(.832f,1.011f,p.z);
        float end=smoothstep(.002f,.127f,bay)*smoothstep(0.f,.143f,14.f-bay);
        float wash=1.f-smoothstep(.32f,2.14f,-inset);
        float3 warm=float3(1.f,.774f,.498f);
        float liner=smoothstep(.437f,.531f,inset)*smoothstep(.33f,.975f,N.x);
        float lowerReturn=closed?(1.f-smoothstep(.1f,1.994f,p.z)):0.f;
        illumination+=mask*end*warm*(liner*(.91f+.365f*strength)+bank*(.215f+.172f*lowerReturn))*lower;
        illumination+=mask*end*warm*(.155f*wash+bank*strength*lower*1.079f);
        spec+=warm*mask*end*strength*lower*bank*.012f;
    }
    float sheen=mat==45?.94f:mat==44?.41f:mat==47?.33f:mat==7?.46f:mat==15?.19f:0.f;
    // Grazing views through both layers of the vial bank. The warm-white
    // base and head strips are 2.75 m apart with small pools at the sill.
    if(first==39 && p.x>178.54f && p.x<179.279f && p.y> -18.24f && p.y< -12.865f && p.z>.192f && p.z<2.971f){
        float uplight=1.f-smoothstep(.212f,.96f,p.z);
        float downlight=smoothstep(1.787f,2.964f,p.z);
        float v=abs(fract((p.y+12.923f)/1.317f)-.5f);
        float bead=(1.f-smoothstep(.0f,.375f,v))*(uplight+downlight);
        float rim=smoothstep(.34f,.45f,v);
        float target=.320f+.503f*(uplight+downlight)+.482f*bead+.625f*rim;
        float liner=smoothstep(179.14f,179.22f,p.x)*smoothstep(.37f,.93f,-N.x);
        illumination+=float3(.998f,.922f,.803f)*mask*(target+.323f*liner);
        spec+=float3(.86f,.919f,1.f)*mask*(.023f+.048f*target);
    }
    spec*=1.f-mask*inside*(1.f-s.y)*.26f;
    if(sheen>0.f){
        float3 reflected=reflect(-v,N);
        float edge=pow(1.f-saturate(dot(v,N)),4.f);
        float upper=smoothstep(.12f,.8f,reflected.z);
        spec+=mask*inside*sheen*(.29f+.71f*edge)*(.047f+.29f*upper)*s.y*tint;
        if(mat==45 && inside>.03f && dist<12.5f){
            int a=first,b=last;
            float best=82.f,next=82.f;int pick=a,other=a;
            for(int i=a;i<b;i++){
                float3 delta=p-roomSpec14[i].xyz;
                float d2=dot(delta,delta)+1.56f*delta.z*delta.z;
                if(d2<best){other=pick;next=best;pick=i;best=d2;}
                else if(d2<next){other=i;next=d2;}
            }
            float s1=mask*inside*(1.f-smoothstep(6.f,12.5f,dist))*(1.f-smoothstep(19.f,81.f,best));
            float3 metal=reflection14(cache,p,reflected,pick);
            // Cross-fade across neighbouring reception and lift charts.
            // Moving panel edges may straddle their bisector on one triangle.
            float weight=.5f-.5f*smoothstep(0.f,1.63f+.36f*best,next-best);
            if(weight>.001f)metal=mix(metal,reflection14(cache,p,reflected,other),weight);
            metal*=float3(1.094f,1.001f,.901f);
            illumination*=1.f-.612f*s1;
            spec=mix(spec,.52f*spec+(.495f+.23f*edge)*metal*float3(1.043f,1.f,.927f),s1);
        }
    }
}

Buff light(Pull o,LAMP3_PARAMETERS,constant Fixtures& fit,constant U& u,depth2d<float> sh,texture2d_array<half> env,texture2d_array<half> atlas){
    float3 p=o.loc.interpolate_at_center();float3 eye=u.cam.eye.xyz;if(u.image.z>.5)eye.z=-eye.z+.015;
    float3 delta=eye-p;float dist=length(delta),wet=0;float3 v=delta/max(dist,.001);
    float3 dx=o.loc.interpolate_at_offset(float2(.375,0))-o.loc.interpolate_at_offset(float2(-.375,0));
    float3 dy=o.loc.interpolate_at_offset(float2(0,.375))-o.loc.interpolate_at_offset(float2(0,-.375));
    float3 g=cross(dx,dy);
    float3 N=dot(o.norm,o.norm)>.000001 ? normalize(o.norm) : g*rsqrt(max(1e-25,dot(g,g)));
    if(dot(N,v)<0)N=-N;
    Lamp3Field localLamps=lamp3Gather(p,N,v,dist,u,LAMP3_FORWARD);
    float3 base=clamp(o.finish.rgb,.002,4.);int m=int(o.finish.w+.5);
    // Classification fallback for the 005 arch and pavement cache. Newer
    // exports carry an explicit masonry or flagstone material tag.
    if(m==0&&distance(base,float3(.093876,.056374,.034230))<.00036)m=6;
    if(m==0&&distance(base,float3(.404541,.388910,.339223))<.00042)m=6;
    if(m==0&&distance(base,float3(.284452,.275833,.227137))<.00042)m=1;
    if(m>=25&&m<=33){
      uint strip=(m-25)%2==0?uint((m-25)/2):5;
      float2 pos=clamp(o.cloth.interpolate_at_center(),float2(.00049),float2(.99951));
      float3 printColor;
      if(fit.counts.z>0.f&&atlas.get_array_size()>=11){
        // Each folded strip is a set of narrow triangles. Use the change
        // of its own interpolant over a pixel instead of a neighbouring
        // pixel that might belong to another fold or the sky.
        constexpr sampler ink(coord::normalized,filter::linear,address::clamp_to_edge,
                              mip_filter::linear,max_anisotropy(4));
        float2 du=o.cloth.interpolate_at_offset(float2(.375f,0))-o.cloth.interpolate_at_offset(float2(-.375f,0));
        float2 dv=o.cloth.interpolate_at_offset(float2(0,.375f))-o.cloth.interpolate_at_offset(float2(0,-.375f));
        float k=(4.f/3.f)*fit.counts.z;
        printColor=float3(atlas.sample(ink,pos,5+strip,gradient2d(du*k,dv*k)).rgb);
      }else printColor=float3(atlas.sample(smp,pos,5+strip).rgb);
      base=pow((printColor+.055)/1.055,float3(2.4));
    }
    float3 absn=abs(N);
    float2 st=absn.z>.61?p.xy:(absn.x>absn.y?p.yz:p.xz);
    float2 tx=(absn.z>.61?dx.xy:(absn.x>absn.y?dx.yz:dx.xz))*(4.f/3.f);
    float2 ty=(absn.z>.61?dy.xy:(absn.x>absn.y?dy.yz:dy.xz))*(4.f/3.f);
    float3 r=reflect(-v,N);
    float3 solar=u.sun.xyz;float ndl=saturate(dot(N,solar));
    float vis=occ(p,N,sh,u);
    float face=saturate(N.z*.46+.46);
    float ao=mix(.65,1.,smoothstep(.0,1.56,p.z)+.0);
    if(N.z>.7)ao=1.;
    float3 ambient=mix(float3(.212,.207,.197),float3(.667,.754,.896),face);
    float3 key=mix(float3(1.06,.996,.875),float3(1.41,.768,.409),u.mood.y);
    float3 illumination=((ambient*(.58+.42*vis)+key*ndl*vis*u.sun.w)*u.mood.z)*ao;
    float3 spec=0;
    float3 c;
    if(m==1||m==9||m==12){
        float2 sc=st*.22;
        float3 rock=float3(atlas.sample(tile,sc,m==9?1:0,gradient2d(tx*.22,ty*.22)).rgb)*2.;
        float3 weather=float3(atlas.sample(tile,st*.119,4,gradient2d(tx*.119,ty*.119)).rgb)*2.;
        float damp=noise(st*.71+8.37)*.56+noise(st*.207)*.44;
        float grit=rock.g*.68+weather.g*.32;
        float pool=smoothstep(.51,.678,damp+.16*(grit-.93));
        bool maletTar=m==9 && p.x>106.f && p.x<241.f && p.y> -47.f && p.y<3.f;
        float flake=maletTar?.51f:hash12(floor(st*float2(1.1,2.11)));
        base*=mix(float3(1),rock,.43)*mix(float3(1),weather,.18)*(.84+.18*flake);
        base*=mix(.96,.69,.28+pool*.72);
        if(m==9)base*=maletTar?.978f:.78f;
        if(maletTar){
            float2x2 turn=float2x2(.663f,.498f,-.498f,.663f);
            float3 fine=float3(atlas.sample(tile,turn*st,1,gradient2d(turn*tx,turn*ty)).rgb)*2.f;
            base*=mix(float3(1.f),fine,.306f);
            float val=dot(fine,float3(.327f,.569f,.104f));
            float relief=clamp(.256f*(val-1.f),-.095f,.089f);
            base*=1.f+relief;
            float abrasion=noise(float2(st.x*.285f,st.y*2.15f));
            base*=mix(.944f,1.058f,abrasion);
        }
        wet=clamp((m==12?.78:(.062+.52*pool+(.125+.248*pool)*pow(1.-saturate(dot(N,v)),3.)))*(.858-.57*u.mood.x),0.,.81)*smoothstep(.63,.93,N.z);
        if(p.z>.21||p.z<-.185)wet=0.;
        wet*=mix(.285,1.,1.-smoothstep(.18,.73,saturate(dot(N,v))));
        if(m==9)wet*=maletTar?(.196f+.156f*pool):.43f;
    }else if(m==2){
        float3 reflected=sky(r,env,u);float fres=pow(1.-saturate(dot(v,N)),3.);
        spec=reflected*(.085+.20*fres)*(.48+.52*vis)*mix(.52,1.,smoothstep(-.1,.17,r.z));
        // Low-contrast internal mullions, blue-grey sky and varying glass tint
        // retain the actual glazing bars and splayed reveals in silhouette.
        float reflectionBias=.79+.26*noise(st*.73+6.12);
        spec*=float3(.778,.889,1.005)*reflectionBias;
        spec+=float3(.011,.012,.013)*smoothstep(.75,1.,N.z)*u.mood.z;
        base*=.365;
    }else if(m==3){
        spec=mix(float3(.37,.245,.132),float3(2.,1.15,.44),1.-u.mood.z);
        base*=.09;
    }else if(m==4||m==5){
        float rng=hash12(floor(p.xy*2.74));
        float t=float(atlas.sample(tile,st*.343,4,gradient2d(tx*.343,ty*.343)).g)*2.;
        base*=mix(float3(.80,.84,.83),float3(1.12,1.08,.93),rng);
        if(m==5)base*=mix(1.,t,.62);
        if(m==4){
            float patch=noise(p.xy*.336+p.z*.279);
            float translucent=pow(saturate(dot(-v,solar)),3.)*(.41+.59*vis);
            base*=mix(float3(.78,.83,.69),float3(1.29,1.11,.73),patch);
            illumination+=(float3(.104,.147,.048)+float3(.61,.683,.286)*translucent)*u.mood.z;
            spec+=float3(.014,.019,.011)*pow(saturate(dot(r,solar)),9.)*vis*u.mood.z;
        }
    }else if(m==43){
        // Lasdun formwork. Raking vertical traces extend across each cast
        // bay. Derivatives refer to the local face, never to a silhouette.
        float2 s=float2(.37f,.32f);
        float2 t=float2(1.47f,.086f);
        float3 a=2.f*float3(atlas.sample(tile,st*s,0,gradient2d(tx*s,ty*s)).rgb);
        float b=2.f*float(atlas.sample(tile,st*t,4,gradient2d(tx*t,ty*t)).r);
        float z=mix(1.f,.844f+.222f*noise(st*float2(24.7f,.87f)),1.f-absn.z);
        float streak=clamp(b,.53f,1.34f);
        float rough=clamp(dot(a,float3(.33f,.34f,.33f)),.57f,1.42f);
        base*=(.63f+.37f*rough)*(.75f+.25f*streak)*z;
        base*=mix(.913f,1.f,smoothstep(.26f,2.118f,p.z));
    }else if(m==44||m==47){
        // Matte Forbo and polished terrazzo. Fade the aggregate before
        // subpixel motion can cause the fine chips to flicker.
        float pixel=max(length(tx),length(ty));
        float rim=pow(1.f-saturate(dot(v,N)),4.f);
        float nearAmount=1.f-smoothstep(.002f,.011f,pixel);
        float s=m==44?.91f:.624f;
        float floorGrain=2.f*float(atlas.sample(tile,st*s,0,gradient2d(tx*s,ty*s)).g);
        base*=mix(1.f,clamp(floorGrain,.67f,1.3f),m==44?.27f:.114f);
        if(nearAmount>.001f){
           float fine=noise(st*157.f+.078f*p.z);
           float fleck=m==44?(smoothstep(.641f,.77f,fine)-.66f*(1.f-smoothstep(.18f,.307f,fine))):.26f*(fine-.5f);
           base*=1.f+nearAmount*fleck*.53f;
        }
        spec+=float3(.049f,.046f,.043f)*(.12f+.62f*rim);
    }else if(m==45){
        float2 t=float2(.24f,12.f);
        float g=2.f*float(atlas.sample(tile,st*t,0,gradient2d(tx*t,ty*t)).g);
        float glint=.32f+.33f*pow(1.f-saturate(dot(v,N)),3.f);
        float broad=.65f+.21f*sin(7.f*r.x+5.f*r.y)+.14f*cos(3.f*r.z);
        base*=.89f+.11f*clamp(g,.43f,1.28f);
        spec+=glint*mix(float3(.183f,.169f,.156f)*broad,sky(r,env,u)*.53f,vis);
    }else if(m==46){
        float s=.763f;
        float g=2.f*float(atlas.sample(tile,st*s,0,gradient2d(tx*s,ty*s)).g);
        base*=mix(1.f,clamp(g,.57f,1.4f),.102f);
    }else if(m==42){
        float2 scale=float2(.316f,.299f);
        float3 clay=2.f*float3(atlas.sample(tile,st*scale+float2(.143f,.718f),0,gradient2d(tx*scale,ty*scale)).rgb);
        float2 band=float2(.716f,.083f);
        float stain=2.f*float(atlas.sample(tile,st*band,4,gradient2d(tx*band,ty*band)).r);
        float damp=1.-smoothstep(.12f,2.27f,p.z);
        float moire=smoothstep(.036f,.135f,max(length(tx),length(ty)));
        base*=mix(float3(1.f),clamp(clay,.53f,1.46f),.41f-.21f*moire);
        base*=mix(1.f,clamp(stain,.52f,1.5f),.185f)*(1.f-.178f*damp);
        base*=mix(float3(.927f,.903f,.883f),float3(1.015f),vis);
        spec+=sky(r,env,u)*(.0052f+.0093f*damp)*(.68f+.32f*vis);
    }else if(m==6){
        // Mortar follows 78 mm courses in world space. Low-pass the edges
        // at a distance to avoid crawling horizontal lines on camera moves.
        float2 t=st*float2(.492,.475);
        float3 brick=float3(atlas.sample(tile,t,2,gradient2d(tx*float2(.492,.475),ty*float2(.492,.475))).rgb)*2.;
        float3 mineral=float3(atlas.sample(tile,st*.195,4,gradient2d(tx*.195,ty*.195)).rgb)*2.;
        float axis=st.x, row=st.y/.078;
        float2 cell=float2(axis/.224+.5*fmod(floor(row),2.),row);
        float2 edge=(.5-abs(fract(cell)-.5))*float2(.224,.078);
        float footprint=max(abs(tx.x)+abs(ty.x),abs(tx.y)+abs(ty.y));
        float soft=clamp(footprint*.63,.0004,.014);
        float bond=1.-smoothstep(.0046-soft,.0046+soft,min(edge.x,edge.y));
        float heat=hash12(floor(cell));
        float close=1.-smoothstep(.014,.058,footprint);
        bool lodge=base.r<.13;
        float3 mortar=lodge?float3(.172,.143,.112):float3(.221,.190,.154);
        float3 weathered=base*mix(float3(1.),brick,.532)*mix(float3(1.),mineral,.18)*mix(1.,.74+.53*heat,close);
        weathered*=lodge?float3(1.34,1.43,1.49):float3(1.02,.989,.958);
        base=mix(weathered,mortar*mix(float3(1.),mineral,.35),mix(.093,bond,close)*.79);
        base*=mix(.69,1.,smoothstep(.01,.66,p.z));
        if(lodge&&absn.z<.25&&p.z>2.17&&abs(p.y+62.5)<4.1&&abs(p.x)<9.1){
            float2 a=float2(p.x-(p.x>0.?4.9855:-5.7095),p.z-2.219);
            if(length(a)>.749&&length(a)<.963&&absn.y>.9)base=weathered*float3(1.10,.968,.898);
        }
    }else if(m==7){
        spec=sky(r,env,u)*(.035+.12*pow(1.-saturate(dot(N,v)),4.))*(.33+.67*vis);
    }else if(m==8){
        base*=float3(atlas.sample(tile,st*.43,3,gradient2d(tx*.43,ty*.43)).rgb)*1.8;
    }else if(m==34){
        // As in Blender, draw from the individual stone borders instead
        // of laying a periodic screen over the engraved memorial.
        float2 cut=o.cloth.interpolate_at_center();
        float h=min(cut.x,cut.y);
        float a=noise(st*float2(9.09,3.43)+base.gb*16.5);
        float b=noise(st*float2(36.4,11.7)+4.23);
        float edge=h+.032*(a-.37)+.016*(b-.5);
        float spread=max(.002,fwidth(edge)*.42);
        float lime=(1.-smoothstep(.005-spread,.043+spread,edge))*(1.-.66*smoothstep(2.69,2.79,p.z));
        float3 bloom=float3(atlas.sample(tile,st*float2(.493,.38)+base.gb*13.7,4,gradient2d(tx*float2(.493,.38),ty*float2(.493,.38))).rgb)*2.;
        float grey=dot(bloom,float3(.294,.58,.126));
        base*=mix(1.,clamp(grey,.47,1.53),.735)*(.774+.231*a+.202*b);
        base=mix(base,float3(.723,.675,.573),lime*.749);
    }else if(m==36){
        float oxide=noise(st*.935)*.73+noise(st*6.78)*.27;
        base*=float3(.906,.943,.922)*(.774+.461*oxide);
        spec=sky(r,env,u)*(.039+.091*pow(1.-saturate(dot(N,v)),4.))*(.36+.49*vis);
    }else if(m==37){
        spec=sky(r,env,u)*(.17+.32*pow(1.-saturate(dot(N,v)),4.))*(.437+.54*vis);
        base*=.671;
    }else if(m==38||m==39){
        float lamps=.013+.987*(1.-smoothstep(.05,.88,u.mood.z));
        float rim=pow(1.-saturate(dot(N,v)),3.);
        float3 radiance=m==38?float3(.031,.121,1.)*3.92:base*2.74;
        spec=(.074+.105*rim)*sky(r,env,u)*vis+radiance*lamps;
        base*=.72;
    }else if(m==40||m==41){
        float edge=pow(1.-saturate(dot(N,v)),4.);
        float3 refl=sky(r,env,u)*(.13+.74*vis);
        if(m==40){
            float x=clamp(1.-abs(r.x)*1.88,0.,1.);
            float3 blue=float3(.037,.056,.137)*x;
            spec=(.129+edge*.331)*refl+blue*.135;
            base*=.85+.15*noise(st*44.);
        }else{
            spec=base*(.271+.408*edge)*(.14+refl);
        }
    }else if(m==10||m==13||m==35){
        float3 stone=float3(atlas.sample(tile,st*.261,0,gradient2d(tx*.261,ty*.261)).rgb)*2.;
        float3 blotch=float3(atlas.sample(tile,st*float2(.104,.066),4,gradient2d(tx*float2(.104,.066),ty*float2(.104,.066))).rgb)*2.;
        float3 streak=float3(atlas.sample(tile,st*float2(.61,.14),4,gradient2d(tx*float2(.61,.14),ty*float2(.61,.14))).rgb)*2.;
        base*=mix(float3(1),stone,.44)*mix(float3(1),blotch,.20)*mix(float3(1),streak,.125);
        float drip=1.-smoothstep(.124,.55,noise(st*float2(3.61,.196)+3.83));
        float wetfoot=1.-smoothstep(.07,1.59,p.z);
        base*=float3(1.027,1.009,.966)*(1.-.24*wetfoot-.10*drip*(1.-absn.z));
        if(m==35){
            float under=1.-smoothstep(-.31,.34,N.z);
            base*=mix(float3(.966,.942,.888),float3(1.),vis)*(.682+.318*vis+.09*face);
            base*=1.-under*.213*(1.-vis);
        }
        float mineral=stone.g+blotch.g*.42;
        float micro=0.;
        if(dist<21.){
           float2 delta=tx+ty;
           float accent=2.*float(atlas.sample(tile,(st+delta)*.261,0,gradient2d(tx*.261,ty*.261)).g);
           float2 scale=float2(.104,.066);
           accent+=.84*float(atlas.sample(tile,(st+delta)*scale,4,gradient2d(tx*scale,ty*scale)).g);
           micro=clamp(.36*(accent-mineral),-.092,.092);
        }
        base*=1.+micro*(1.-smoothstep(8.,21.,dist));
    }else if(m==11){
        base*=mix(float3(1),float3(atlas.sample(tile,st*.38,1,gradient2d(tx*.38,ty*.38)).rgb)*2.,.38);
    }
    // Wall-wash lights for the hour after sunset. The lanterns use actual
    // model coordinates, with broad throw on the pediment and spill on wet flags.
    float dusk=pow(saturate(1.-u.mood.z),1.25);
    if(dusk>.001){
        float x=abs(p.x);
        float3 amber=float3(1.,.646,.346);
        float3 cream=float3(1.,.811,.566);
        float D=abs(fract(p.x/2.54)*2.-1.);
        float wash=exp(-.115*(p.y+.1)*(p.y+.1))*smoothstep(3.2,6.,p.z)*(1.-smoothstep(16.,20.7,p.z))*(1.-smoothstep(11.7,13.3,x));
        float f=exp(-.5*D*D/(.059+.0027*(p.z-4.)*(p.z-4.)));
        illumination+=dusk*(cream*(.17+.63*f)*wash+float3(.092,.116,.18));
        float along=abs(fract((x-1.1)/7.56)-.5)*7.56;
        float side=exp(-.26*(p.y-5.9)*(p.y-5.9))*smoothstep(11.,16.,x)*(1.-smoothstep(46.5,52.,x));
        illumination+=dusk*side*amber*(.073+.56*exp(-along*along/(1.f+max(p.z,0.f)*.43f)))*exp(-.007*(p.z-6.)*(p.z-6.));
        float head=exp(-.005*dot(p.xy-float2(0,15.),p.xy-float2(0,15.)))*smoothstep(16.,21.,p.z);
        illumination+=dusk*head*float3(.26,.34,.54);
        if(m==2&&p.z<15.&&p.z>1.&&x>13.){
            float a=hash12(floor(float2(x/3.6,p.z/7.5)));
            spec+=smoothstep(.36,.67,a)*dusk*amber*.31;
        }
        if(m==1||m==12){
            float2 lamp=float2(x-16.85,p.y+24.);
            float2 lamp2=float2(x-6.12,p.y+46.2);
            illumination+=amber*dusk*(.52*exp(-.028*dot(lamp,lamp))+.28*exp(-.042*dot(lamp2,lamp2)));
        }
    }
// Shared between the offline Metal render and the viewer. Negative eye.w selects a preset.
    int season=int(-u.cam.eye.w+.5);
    if(season==9&&m==4&&base.g>base.r*.955)base*=float3(1.108,1.177,.986);
    if(season==9)wet*=.35;
    if(season==2&&m==4){
        float age=noise(p.xy*.173+p.z*.073);
        float3 leaf=mix(float3(.266,.039,.008),float3(.583,.299,.036),age);
        base=mix(base,leaf*(.69+.67*noise(p.xy*2.39)),.82);
    }
    if(season==1||season==5)wet*=.14;
    if(p.z<.18f && p.x>73.66f && p.x<76.28f && p.y> -65.5f && p.y< -46.94f && lamp3Fine.get_depth()>390){
        float reach=min(p.y+65.51f,-46.939f-p.y);
        float edge=smoothstep(.694f,1.081f,abs(p.x-74.97f));
        wet*=mix(.658f,.097f+.226f*edge,smoothstep(0.f,3.728f,reach));
    }
    if(p.z<.22f && p.x>91.22f && p.x<109.164f && abs(p.y+6.59f)<1.882f && lamp3Fine.get_depth()>390){
        wet*=1.f-.876f*smoothstep(0.f,3.052f,min(p.x-91.217f,109.174f-p.x));
    }
    if(season==6){wet=min(.85,wet*1.48);illumination*=float3(.82,.902,.97);}
    if(season==7||season==8){
        wet*=.27;illumination*=float3(.791,.917,1.124);
        if(m==4||m==5)base=mix(base,float3(.113,.081,.048),.58);
        if(season==8 && localLamps.indoor<.94f){
            float fleck=noise(p.xy*1.3)*.33+noise(p.xy*.196)*.67;
            float settle=smoothstep(.38,.89,N.z+.23*(fleck-.5))*(1.f-localLamps.indoor);
            if(m==2||m==3||m==12)settle=0.;
            if(m==9)settle*=smoothstep(.3,.72,fleck);
            if(m==1||m==10){
                settle*=.45+.53*smoothstep(.24,.64,fleck);
                if(abs(p.x)<3.8&&p.y< -9.)settle*=.27;
            }
            if(abs(p.x)<12.45&&p.y>-.80&&p.y<8.50&&p.z<14.)settle=0.;
            base=mix(base,float3(.781,.847,.922)*(.87+.18*fleck),settle);
            spec*=1.-settle;wet*=1.-settle;
        }
    }

// A soft cone for each nearby luminous patch in the actual Blender scene.
// The final Cycles stills use full ray transport; this preview interpolates
// area sources, geometric contact shadows and world-space texture detail.
    if(m==0&&distance(base,float3(.708298,.804559,.859174))<.0002)m=21;
    
    if(m==15){
        float2 grain=st*float2(1.78,39.);
        if(absn.z<.49)grain=st.yx*float2(1.92,32.);
        float bands=sin(grain.y*1.74+noise(grain*.327)*8.1+noise(grain*1.31)*1.7);
        float shade=noise(grain*1.72);
        base *= mix(1.,.847+.232*shade+.071*bands,1.-smoothstep(7.,27.,dist));
        spec+=.022*pow(1.-saturate(dot(N,v)),3.);
    }
    if(m==16)base*=.9+.136*noise(st*99.)+.071*noise(st*14.);
    if(m==20)base*=.936+.094*noise(st*3.2)+.038*noise(st*166.);
    if(m==18)spec+=float3(.105,.109,.117)*(.23+.71*abs(r.z));
    if(m==17){spec=base*2.79;base*=.11;}
    if(m==21){spec=base*(.15+1.61*u.mood.z);base*=.16;}
    if(m==19){spec=base*.57;base*=.23;}
    

    lamp3Apply(localLamps,m,u.mood.z,illumination,spec,wet);
    arrival14(p,N,v,m,dist,u.mood.z,base,localLamps,lamp3Fine,lamp3Grid.inverse.w,illumination,spec);
    // Velvet, painted metal, fair-faced concrete and rough maple.
    if(lamp3Fine.get_depth()>740 && p.y>31.49f && p.y<93.39f && p.x> -15.32f && p.x<58.241f){
        float sampleRange=clamp(max(length(tx),length(ty)),.0001f,.94f);
        float pixel=1.f-smoothstep(.004f,.022f,sampleRange);
        if(m==16){
            float tuft=noise(st*float2(98.173f,155.671f)+p.z*.623f);
            float nap=noise(st*float2(19.65f,3.198f)+p.y*.511f);
            float blend=mix(.971f,1.042f,nap)*(1.f+.137f*pixel*(tuft-.58f));
            base*=blend;
            if(p.x<9.52f && p.y>54.462f && p.y<73.039f && base.x>base.y*2.92f && p.z>.991f){
               float dye=smoothstep(.085f,.271f,base.x);
               base.g+=dye*(.0066f+.0097f*nap);
               base.b+=dye*(.0154f+.0137f*nap);
               base.r*=.963f+.079f*tuft;
            }
        }
        if(m==15){
            float2 grain=st*float2(2.81f,96.24f);
            if(absn.z<.58f)grain=st.yx*float2(2.214f,75.f);
            float fleck=noise(grain+4.398f);
            base*=1.f+.134f*pixel*(fleck-.5f);
        }
        if(m==43||m==46){
            float marks=noise(st*float2(18.967f,15.221f));
            float pits=noise(st*float2(84.869f,106.612f));
            float cast=m==43?.114f:.039f;
            float grain=cast*(.68f*(marks-.5f)+pixel*(pits-.5f));
            base*=1.f+grain;
        }
        if(m==45&&p.y>55.f&&p.x<16.36f&&base.r>1.5f*base.b){
            float edge=1.f-saturate(dot(N,v));
            float shine=pow(saturate(.362f*r.x+.084f*r.y+.928f*r.z),18.f);
            spec+=float3(1.f,.722f,.288f)*(.042f+.428f*shine+.123f*edge*edge)*(.81f+.316f*localLamps.indoor);
        }
    }

    if(m>=25&&m<=33)illumination+=float3(.125,.122,.13)*u.mood.z;
    if(m==23){illumination+=.27+float3(.235,.291,.36)*u.mood.z;spec+=.18*base;}
    if(m==44 && N.z>.967f && abs(p.z-.028f)<.004f &&
       p.x>171.897f && p.x<181.694f && p.y> -22.467f && p.y< -12.346f){
        float grazing=1.f-saturate(dot(N,v));
        float gloss=.052f+.465f*grazing*grazing*grazing;
        float variation=noise(p.xy*float2(3.71f,.77f));
        float wear=smoothstep(.27f,.91f,variation)*smoothstep(.3f,1.42f,abs(p.x-176.44f));
        wet=1.f+gloss*(.91f+.215f*wear);
        base*=float3(.911f,.994f,1.123f)*(.91f+.153f*variation);
    }
    c=haze(base*illumination+spec,dist,u);
    Buff b;b.base=half4(half3(c),half((m>=24&&m<=33)?-1.f:wet));b.norm=half4(half3(N),half(dist));return b;
}
fragment Buff opaque(Pull o[[stage_in]],LAMP3_BINDINGS,constant Fixtures& fit[[buffer(4)]],constant U& u[[buffer(2)]],depth2d<float> sh[[texture(0)]],texture2d_array<half> env[[texture(1)]],texture2d_array<half> atlas[[texture(2)]]){
    return light(o,LAMP3_FORWARD,fit,u,sh,env,atlas);
}
fragment half4 reflected(Pull o[[stage_in]],LAMP3_BINDINGS,constant Fixtures& fit[[buffer(4)]],constant U& u[[buffer(2)]],depth2d<float> sh[[texture(0)]],texture2d_array<half> env[[texture(1)]],texture2d_array<half> atlas[[texture(2)]]){
    float3 reflectedSource=o.loc.interpolate_at_center();if(u.image.z< -1.5f ? reflectedSource.z < (u.image.z> -2.5f?1.235f:(u.image.z> -3.5f?.067f:1.808f)) : (u.image.z< -.5f ? reflectedSource.y<88.511f:reflectedSource.z<.052f))discard_fragment();
    auto b=light(o,LAMP3_FORWARD,fit,u,sh,env,atlas);return half4(b.base.xyz,1.);
}
vertex float4 screenQuad(uint v[[vertex_id]]){return float4(float2(v==1?3.:-1.,v==2?3.:-1.),.2,1.);}
float3 ray(float2 uv,constant U& u){
    float4 p=u.cam.inv*float4(uv*float2(2,-2)+float2(-1,1),.004,1);
    return normalize(p.xyz/p.w-u.cam.eye.xyz);
}
float luma(float3 v){return dot(v,float3(.299,.587,.114));}
float3 tonemap(float3 x){
    x=max(x,.0);float3 c=(x*(2.22*x+.036))/(x*(2.12*x+.632)+.181);
    return pow(saturate(mix(float3(luma(c)),c,.981)),float3(.454545));
}
fragment half4 contact(float4 q[[position]],texture2d<half> varnish[[texture(6)]],constant float& coatingIndex[[buffer(6)]],constant U& u[[buffer(2)]],texture2d<half> base[[texture(0)]],texture2d<half> nr[[texture(1)]],texture2d<half> mirror[[texture(2)]],texture2d_array<half> env[[texture(3)]]
#if defined(UCL_MOTION_STUDIO)
,texture2d<half> foot[[texture(4)]],texture2d<half> ground[[texture(5)]],constant float4 &room[[buffer(5)]]
#endif
){
    float2 size=u.image.xy;float2 uv=q.xy/size;
    float4 ns=float4(nr.read(uint2(q.xy)));float dist=ns.w;float3 d=ray(uv,u);
    float4 b=float4(base.read(uint2(q.xy)));
    float3 c=b.rgb;
    if(dist<=.0001){
        c=sky(d,env,u);
    }else{
        float3 p=d*dist;float3 normal=ns.xyz;
        float total=0.;
        float stepSize=clamp(size.y*.72/(dist+.18),5.,94.);
        float angle=fract(52.982*fract(dot(floor(q.xy),float2(.06711056,.00583715))))*6.283185;
        bool moving=u.image.z>.5f;
        if(moving)angle+=u.image.z*2.39996323f;
        else if(u.image.z<-.5f)angle+=(-u.image.z-1.f)*1.94161104f;
        float2 vec=float2(cos(angle),sin(angle));
        const float2x2 rot=float2x2(-.737369,.67549,-.67549,-.737369);
        int taps=moving?10:(u.image.z<-.5f?28:20);for(int i=0;i<taps;i++){
            float r=(float(i)+.6)/float(taps);
            float2 off=vec*(1.49+stepSize*r*r);
            float2 pixel=clamp(floor(q.xy+off)+.5,.5,size-.5);vec=rot*vec;
            float dd=float(nr.read(uint2(pixel)).w);
            float3 dif=ray(pixel/size,u)*dd-p;
            float l=length(dif);
            total+=saturate((dot(dif,normal)-(.006+.00038*dist))/max(l,.0001))*(1.-smoothstep(.04,1.35,l));
        }
        c*=max(.32,1.-(total/float(taps))*2.53);
        if(b.w>1.f){
            // Low, broad reflections follow the real cabinet faces. Move the
            // reflection up to the 28 mm floor finish above the campus datum.
            float2 wp=p.xy+u.cam.eye.xy;
            float rough=1.f-smoothstep(.11f,.51f,b.w-1.f);
            float2 bend=float2(noise(wp*float2(4.31f,3.12f)),noise(wp.yx*7.42f))-.5f;
            float2 centre=uv+float2(.0035f,.0092f)*bend;
            float3 reflectedPoint=p;
            reflectedPoint.z-=.033f; // 0.041 at contact, receding along the ray
            float4 correction=u.cam.vp*float4(reflectedPoint+u.cam.eye.xyz,1.f);
            if(correction.w>.0001f)centre+=float2(.5f,-.5f)*correction.xy/correction.w+.5f-uv;
            float4 radiance=float4(mirror.sample(smp,centre))*1.57f;
            float2 spoke=float2(1.f,0.f);
            float2 width=float2(.0084f,.0275f)*(.47f+rough*.991f);
            int rays=moving?6:14;
            for(int i=0;i<rays;i++){
                float frac=(float(i)+.5f)/float(rays);
                float2 t=centre+width*spoke*sqrt(frac);
                radiance+=float4(mirror.sample(smp,t))*(1.f-.636f*frac);
                spoke=rot*spoke;
            }
            float amount=(b.w-1.f)*smoothstep(.001f,2.f,radiance.a);
            float3 signal=radiance.rgb/max(radiance.a,.001f);
            c=mix(c,min(signal,float3(3.5f)),amount);
        }else if(b.w>.005){
            float2 wp=p.xy+u.cam.eye.xy;
            float2 drift=(float2(noise(wp*8.1),noise(wp*11.2+1.3))-.5)*float2(.0025,.011);
            float2 t=uv+drift;
            float4 rc=float4(mirror.sample(smp,t));
            float2 dx=float2(.00088,.00275)*(1.3-b.w);
            rc+=float4(mirror.sample(smp,t+dx))+float4(mirror.sample(smp,t-dx));
            rc+=float4(mirror.sample(smp,t+float2(-dx.x,dx.y)))+float4(mirror.sample(smp,t+float2(dx.x,-dx.y)));
            rc*=.2;
            float3 reflectC=rc.rgb+sky(float3(d.xy,-d.z),env,u)*(1.-rc.a);
            c=mix(c,reflectC*.84,b.w);
        }
#if defined(UCL_MOTION_STUDIO)
        float3 world=p+u.cam.eye.xyz;
        // The finish is a second lobe over the diffuse bounce. Integrate it
        // in linear light before the ground pass so chair shadows still read.
        if(coatingIndex>1.5f&&normal.z>.941f){
            bool oak=coatingIndex<2.5f;
            bool stone=!oak&&coatingIndex<3.5f;
            float surface=oak?1.228f:(stone?.045f:1.798f);
            bool inside=oak?(abs(world.x)<11.668f && world.y>38.31f && world.y<54.701f):
                        (stone?(world.x>21.445f&&world.x<50.818f&&world.y>65.2f&&world.y<86.787f):
                               (world.x>7.038f&&world.x<15.741f&&world.y>78.9f&&world.y<89.121f));
            if(inside&&abs(world.z-surface)<.023f){
                float2 floorPoint=world.xy;
                float weathering=noise(floorPoint*float2(3.189f,.79f)+.873f);
                float2 wear=float2(noise(floorPoint*float2(21.7f,3.14f)),noise(floorPoint.yx*float2(1.641f,7.34f)))-.5f;
                float2 mid=uv+float2(.00109f,.00346f)*wear;
                float3 plateRay=world;
                plateRay.z+=(surface-world.z)*2.f;
                float4 plateClip=u.cam.vp*float4(plateRay,1.f);
                mid+=float2(.5f,-.5f)*plateClip.xy/max(.008f,plateClip.w)+.5f-uv;
                float4 glossy=float4(varnish.sample(smp,mid))*1.141f;
                float2 sampleAxis=float2(.421f,.907f);
                float incidence=saturate(-dot(d,normal));
                float graze=pow(1.f-incidence,3.95f);
                float softness=(.81f+.307f*weathering)*(.641f+.511f*incidence);
                float2 blur=(oak?float2(.0042f,.0168f):float2(.0058f,.0226f))*softness;
                for(int i=0;i<13;i++){
                    float u1=(float(i)+.5f)/13.f;
                    glossy+=float4(varnish.sample(smp,mid+blur*sampleAxis*sqrt(u1)))*(1.f-.737f*u1);
                    sampleAxis=rot*sampleAxis;
                }
                float3 signal=glossy.rgb/max(.001f,glossy.a);
                float3 colour=mix(signal,float3(dot(signal,float3(.214f,.707f,.079f))),.18f);
                float fresnel=oak?.051f+.381f*graze:(stone?.041f+.294f*graze:.055f+.315f*graze);
                float amount=fresnel*smoothstep(.486f,6.54f,glossy.a)*(.868f+.275f*weathering);
                c=mix(c,min(colour,float3(2.694f)),min(amount,.321f));
            }
        }

        if(room.w>.5&&normal.z>.11){
            float2 guv=.5+(world.xy-room.xy)/float2(44.,-44.);
            float side=max(abs(guv.x-.5),abs(guv.y-.5));
            if(side<.5){
                float a=float(ground.sample(smp,guv).r);if(room.w>1.5f)a=pow(max(.15f,a),1.38f);
                bool stage=room.w>1.5f&&abs(room.z-1.228f)<.011f&&abs(world.x)<5.824f&&world.y>=51.612f&&world.y<54.695f;
                float over=world.z-room.z-(stage?.279f:0.f);
                float albedo=((1.-smoothstep(.045,.175,abs(over)))*(1.-smoothstep(.017,.046,over)))*(1.-smoothstep(.293,.5,side));
                c*=mix(float3(1.),float3(a,a*.979+.021,a*.935+.065),albedo);
            }
        }

        if(world.z<.19&&world.z>-.18&&normal.z>.24){
            float2 groundUV=(world.xy-float2(-90.,40.))/float2(340.,-140.);
            if(all(groundUV>.001)&&all(groundUV<.999)){
                float atten=float(foot.sample(smp,groundUV).r);
                c*=mix(atten,1.,smoothstep(.057,.19,world.z));
            }
        }
#endif
    }
    float2 centered=uv-.5;float falloff=1.-.39*dot(centered,centered);
    c=tonemap(c*falloff*u.mood.w);
    return half4(half3(c),half(luma(c)));
}
fragment half4 fx(float4 q[[position]],texture2d<half> src[[texture(0)]]){
    float2 stepUV=1./float2(src.get_width(),src.get_height());float2 u=q.xy*stepUV;
    float4 mid=float4(src.sample(smp,u));
    float a=src.sample(smp,u+stepUV*float2(-1,-1)).w,b=src.sample(smp,u+stepUV*float2(1,-1)).w;
    float c=src.sample(smp,u+stepUV*float2(-1,1)).w,d=src.sample(smp,u+stepUV).w;
    float lo=min(mid.a,min(min(a,b),min(c,d))),hi=max(mid.a,max(max(a,b),max(c,d)));
    if(hi-lo<max(.028,hi*.09))return half4(half3(mid.rgb),1.);
    float2 dir=float2(-((a+b)-(c+d)),((a+c)-(b+d)));
    float lim=max((a+b+c+d)*.03125,.0078125);
    dir=clamp(dir/(min(abs(dir.x),abs(dir.y))+lim),-7.,7.)*stepUV;
    float3 p=.5*(float3(src.sample(smp,u+dir*-.1667).rgb)+float3(src.sample(smp,u+dir*.1667).rgb));
    float3 outv=.5*p+.25*(float3(src.sample(smp,u-dir*.5).rgb)+float3(src.sample(smp,u+dir*.5).rgb));
    float l=luma(outv);
    return half4(half3(mix(mid.rgb,(l<lo||l>hi)?p:outv,.86)),1.);
}

// Orthographic local contact field. The first surface above the support
// plane determines the penumbra cast by each chair, bookcase or baluster.
fragment half roomContact(float4 q[[position]],depth2d<float> heights[[texture(0)]]){
    float2 co=q.xy/float2(heights.get_width(),heights.get_height());
    float2 axis=float2(.548689,.836027);
    const float2x2 rot=float2x2(-.737369,.67549,-.67549,-.737369);
    float n=0.,b=0.,core=0.;
    for(int i=0;i<72;i++){
        float t=(float(i)+.5)/72.;
        float radius=.021+1.737*t*t;
        float d=heights.sample(nearfield,co+axis*radius/float2(44));
        float w=1.-smoothstep(.02,1.53,radius);
        n+=(1.-smoothstep(.03,.53,d))*w;
        b+=(1.-smoothstep(.22,.90,d));
        core+=(1.-smoothstep(.0,.06,d))*(1.-smoothstep(.005,.36,radius));
        axis=rot*axis;
    }
    float shade=exp(-(1.67*n+.587*b+1.65*core)/72.);
    return half(max(.193,shade));
}

// Shared world-space precipitation, composited against the geometry depth buffer.
struct Drop {
    float4 screen [[position]];
    float2 uv;
    float4 tint;
    float range;
};
float rand1(uint index){
    uint h=index*747796405u+2891336453u;
    h=((h>>((h>>28u)+4u))^h)*277803737u;h=(h>>22u)^h;
    return float(h>>8u)*(1.f/16777216.f);
}
vertex Drop precip(uint i[[vertex_id]],uint k[[instance_id]],constant U& u[[buffer(2)]],constant float& clock[[buffer(4)]]){
    Drop o;
    float3 loc=u.cam.eye.xyz;
    bool snow=u.cam.eye.w< -7.5;
    float w=rand1(k+311u);
    float3 seed=float3(rand1(k*3),rand1(k*3+1),rand1(k*3+2));
    float3 flow=snow?float3(.387,-.16,-1.18-w*.49):float3(1.51,.24,-7.5-1.2*w);
    float3 span=float3(44,44,21);
    float3 pos=loc+(fract(seed+(flow*clock-loc)/span+.5)-.5)*span;
    if(snow){pos.x+=.36*sin(clock*1.4+seed.x*33.);pos.y+=.27*sin(clock*.93+seed.y*34.);}
    float3 dv=pos-loc;float dis=length(dv);
    bool canopy=(abs(pos.x)<12.55&&pos.y>-.92&&pos.y<8.51&&pos.z<14.7)||
                (pos.x>76.&&pos.x<80.7&&pos.y> -65.5&&pos.y< -27.7&&pos.z<4.65)||
                (pos.x>94.6&&pos.x<109.&&pos.y> -9.&&pos.y< -4.3&&pos.z<4.42);
    o.tint=float4(.0);o.uv=float2(0);o.range=dis;
    if(dis<.46||dis>21.6||pos.z<.041||canopy){o.screen=float4(3,3,3,1);return o;}
    float3 front=dv/dis;
    float3 right=normalize(cross(front,float3(.00001,0.,1.)));
    float3 normal=snow?normalize(cross(right,front)):normalize(flow);
    float scale=snow?(.0078+.012*w):(.0018+.0018*w+.0004*dis);
    float2 corner[6]={float2(-1,-1),float2(1,-1),float2(1,1),float2(-1,-1),float2(1,1),float2(-1,1)};
    o.uv=corner[i];pos+=o.uv.x*right*scale+o.uv.y*normal*(snow?scale:.041+w*.03);
    o.screen=u.cam.vp*float4(pos,1);
    float alpha=smoothstep(.46,1.16,dis)*(1.-smoothstep(13.,21.,dis))*(snow?.81:.34);
    o.tint=float4(.931,.964,1.,alpha);return o;
}
fragment half4 precipColour(Drop p[[stage_in]],texture2d<half> normalDepth[[texture(0)]]){
    float d=normalDepth.read(uint2(p.screen.xy)).w;
    if(d>.01&&p.range>d)discard_fragment();
    float alpha=(1.-smoothstep(.13,1.,dot(p.uv,p.uv)))*p.tint.a;
    return half4(half3(p.tint.rgb),half(alpha));
}

fragment half4 glass(Var o[[stage_in]],texture2d<half> street[[texture(6)]],constant float& activePane[[buffer(6)]],constant U& u[[buffer(2)]],texture2d_array<half> env[[texture(1)]]){
    float3 v=normalize(u.cam.eye.xyz-o.loc);
    float3 n=normalize(cross(dfdx(o.loc),dfdy(o.loc)));
    float f=pow(1.-abs(dot(v,n)),4.);
    float3 r=reflect(-v,n);
    float3 reflected=mix(float3(.215,.264,.265),sky(r,env,u)*float3(.81,.86,.88),.62);
    // Borrowed light from the two Wilkins terraces and the roof lantern.
    if(abs(n.x)>.939f&&abs(abs(o.loc.x)-11.81f)<.195f&&o.loc.y>38.873f&&o.loc.y<54.912f&&o.loc.z>1.613f&&o.loc.z<5.687f){
        bool outside=o.loc.x*v.x>0.f;
        float cloud=.781f+.219f*noise(o.loc.yz*float2(1.465f,.473f));
        float3 mirror=sky(r,env,u)*float3(.486f,.617f,.713f)*cloud;
        float3 borrowed=float3(.188f,.195f,.194f)*(.311f+.758f*u.mood.z);
        float3 pane=mix(borrowed,mirror,outside?.809f:.249f);
        return half4(half3(pane),half(outside?.152f+.23f*f:.057f+.13f*f));
    }
    if(abs(n.z)>.894f&&v.z<-.04f&&o.loc.x>32.06f&&o.loc.x<44.28f&&o.loc.y>65.03f&&o.loc.y<74.16f&&o.loc.z>24.39f&&o.loc.z<26.28f){
        float pool=noise(o.loc.xy*float2(.581f,.341f));
        float3 through=sky(-v,env,u)*float3(1.137f,1.203f,1.228f)*(.971f+.11f*pool);
        float3 diffuser=float3(1.921f,2.022f,2.191f)*u.mood.z;
        return half4(half3(max(through,diffuser)),half(.462f+.176f*f));
    }
    // Low-e street glazing. Sample the reflection of the actual opposite
    // buildings, from the same pupil and shutter sample as the transmission.
    // The secondary skin and both entrance leaves transmit more light.
    if(abs(n.y)>.939f && v.y>.0f && o.loc.z>.03f && o.loc.z<18.73f) {
        float3 q=o.loc;
        bool door=q.x>31.94f && q.x<38.46f && q.y>86.71f && q.y<87.15f && q.z<6.79f;
        bool main=q.x>24.884f && q.x<46.904f && q.y>87.811f && q.y<88.493f && q.z>.523f;
        bool wing=q.x>46.8f && q.x<55.65f && q.y>86.8f && q.y<87.41f && q.z>7.34f;
        if(main||wing||door){
            float3 sampleRay=reflect(-v,float3(0.f,1.f,0.f));
            float3 field=sky(sampleRay,env,u);
            float frost=pow(1.f-saturate(v.y),4.f);
            if(activePane>.5f&&activePane<1.5f){
                // The tangent-plane offset varies with the optical axis.
                // A full-size plate is resolved once per coated bay.
                float3 registered=q;
                float t=(88.115f-q.y)/max(.075f,v.y);
                registered+=float3(-v.x,v.y,-v.z)*t;
                float4 projected=u.cam.vp*float4(registered,1.f);
                float2 uv=projected.xy/max(.01f,projected.w)*float2(.5f,-.5f)+.5f;
                float2 bend=float2(noise(q.xz*.758f),noise(q.zx*.976f+9.273f))-.5f;
                uv+=bend*float2(.0028f,.0014f);
                float2 edge=min(uv,1.f-uv);
                float mask=smoothstep(.002f,.033f,min(edge.x,edge.y))*smoothstep(.0f,.28f,projected.w);
                float2 b=float2(.64f/street.get_width(),.79f/street.get_height());
                float4 wall=float4(street.sample(smp,uv))*2.f;
                wall+=float4(street.sample(smp,uv+b))+float4(street.sample(smp,uv-b));
                wall*=.25f;
                field=mix(field,wall.xyz+field*(1.f-wall.a),mask);
            }
            float grime=noise(q.xz*float2(6.39f,.58f)+2.62f);
            float3 coating=field*float3(.466f,.638f,.779f)*(.934f+.131f*grime);
            coating+=float3(.019f,.028f,.035f)*(.4f+.6f*u.mood.z);
            float alpha=door?.086f:(wing?.251f:.242f);
            return half4(half3(coating),half(alpha+(.431f-.44f*alpha)*frost));
        }
    }

    // The deep green laminated guard is far denser than the case doors.
    // Study the two interfaces in the original cut geometry, from either side.
    if(abs(o.loc.y+31.939f)<.016f && o.loc.x>173.318f && o.loc.x<181.655f
       && o.loc.z>2.123f && o.loc.z<3.257f){
        float3 green=float3(.0013f,.034f,.024f);
        green+=reflected*float3(.005f,.046f,.032f)*(.32f+.68f*f);
        return half4(half3(green),half(.613f+.21f*f));
    }
    if(o.loc.z>0.f && o.loc.z<3.454f && o.loc.x>173.42f && o.loc.x<179.37f
       && o.loc.y< -12.472f && o.loc.y> -21.347f){
        float attenuation=smoothstep(.91f,4.85f,-o.loc.y-11.96f);
        reflected*=mix(float3(.448f,.415f,.398f),float3(.192f,.155f,.128f),attenuation);
        return half4(half3(reflected),half(.0195f+.182f*f));
    }
    return half4(half3(reflected),half(.032+.185*f));
}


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
    Buff c=castLighting(o,u,surfaces,sh,scans);c.base.w=-1.h;return c;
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
    Buff c=trafficLighting(o,u,palette,signals,sh,env);c.base.w=-1.h;return c;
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


// Accumulate the view along a moving path. Alpha holds radial distance in
// metres. People, vehicles, flags and banners have no rigid motion model and
// are masked out of history both on write and on read. Rain/snow are drawn
// after this resolve. Sky is reprojected as an infinite direction.
struct TravelFrame3 { Shot eye,old; float4 flags; };
fragment half4 travelGather3(float4 q[[position]],constant TravelFrame3& z[[buffer(1)]],
  texture2d<half> current[[texture(0)]],texture2d<half> history[[texture(1)]],
  texture2d<half> normals[[texture(2)]],texture2d<half> base[[texture(3)]]){
 constexpr sampler linearHistory(coord::normalized,address::clamp_to_edge,filter::linear);
 uint2 pix=uint2(q.xy),hi=uint2(current.get_width()-1,current.get_height()-1);
 half4 now=current.read(pix);
 half wet=base.read(pix).w,dist=normals.read(pix).w;
 bool movable=wet<-.001h;
 half4 fresh=half4(now.rgb,movable?-1.h:dist);
 float2 uv=q.xy*z.flags.yz;
 half4 n=current.read(uint2(pix.x,max(pix.y,1u)-1));
 half4 s=current.read(uint2(pix.x,min(pix.y+1,hi.y)));
 half4 w=current.read(uint2(max(pix.x,1u)-1,pix.y));
 half4 e=current.read(uint2(min(pix.x+1,hi.x),pix.y));
 if(movable||z.flags.x<.1f)return fresh;
 float4 a=z.eye.inv*float4(uv*float2(2,-2)+float2(-1,1),.004f,1.f);
 float3 d=normalize(a.xyz/a.w-z.eye.eye.xyz);
 float3 world=z.eye.eye.xyz+d*float(dist);
 bool sky=dist<.0001h;
 float4 p=z.old.vp*(sky?float4(d,0):float4(world,1));
 if(p.w<=.0005f)return fresh;
 float2 prevUV=p.xy*float2(.5f,-.5f)/p.w+.5f;
 if(any(prevUV<.5f*z.flags.yz)||any(prevUV>1.f-.5f*z.flags.yz))return fresh;
 half4 h=history.sample(linearHistory,prevUV);
 uint2 nearID=min(uint2(prevUV/z.flags.yz),hi);
 half4 near=history.read(nearID);
 if(near.a<0.h)return fresh;
 float expected=sky?0.f:distance(world,z.old.eye.xyz);
 float tolerance=.023f+expected*.0115f;
 float error=abs(float(near.a)-expected);
 bool edge=abs(float(h.a)-expected)>1.8f*tolerance;
 // Mixed depths on an occluding silhouette. Prefer the matching layer.
 if(edge&&error<tolerance)h=near;
 if(error>tolerance&&edge)return fresh;
 half3 lo=min(now.rgb,min(min(n.rgb,s.rgb),min(w.rgb,e.rgb)));
 half3 top=max(now.rgb,max(max(n.rgb,s.rgb),max(w.rgb,e.rgb)));
 half3 average=.25h*(n.rgb+s.rgb+w.rgb+e.rgb);
 half3 radius=max(.009h,.46h*(top-lo)+.025h);
 half3 centre=.4h*now.rgb+.6h*average;
 half3 bounded=clamp(h.rgb,max(lo-.013h,centre-radius),min(top+.013h,centre+radius));
 float motion=length((uv-prevUV)/z.flags.yz);
 half keep=half(min(z.flags.x/(1.f+z.flags.x),.697f-.318f*smoothstep(1.f,46.f,motion)));
 if(edge)keep=min(keep,.57h);
 if(wet>.006h)keep=min(keep,.395h);
 // Chroma, light or newly uncovered geometry may change even within the
 // same depth slab. Clamp contribution separately from geometric reprojection.
 half delta=abs(dot(h.rgb-bounded,half3(.299h,.587h,.114h)));
 keep*=1.h-.73h*smoothstep(.041h,.231h,delta);
 // Compensate the small bilinear loss when reprojection lands between
 // four pixel centres. Use the current footprint to keep highlights local.
 half3 res=mix(now.rgb,bounded,keep);
 float2 frac=fract(prevUV/z.flags.yz-.5f);
 half sub=half(2.f*dot(frac,1.f-frac));
 half3 boost=clamp((now.rgb-average)*(.068h+.182h*sub),-.046h,.046h);
 return half4(clamp(res+boost*keep,lo,top),dist);
}

// New edges, dynamic objects and disocclusions have little history. Filter
// diagonally across those edges in display space, keeping luminance out
// of the alpha channel, which the next camera needs for range rejection.
inline float brightness3(half3 p){return float(dot(p,half3(.299h,.587h,.114h)));}
fragment half4 travelPrint3(float4 q[[position]],texture2d<half> src[[texture(0)]]){
 constexpr sampler linears(coord::normalized,address::clamp_to_edge,filter::linear);
 float2 pixel=1.f/float2(src.get_width(),src.get_height());
 float2 uv=q.xy*pixel;
 half4 mid=src.read(uint2(q.xy));
 float m=brightness3(mid.rgb);
 float a=brightness3(src.sample(linears,uv-pixel).rgb);
 float b=brightness3(src.sample(linears,uv+pixel*float2(1,-1)).rgb);
 float c=brightness3(src.sample(linears,uv+pixel*float2(-1,1)).rgb);
 float d=brightness3(src.sample(linears,uv+pixel).rgb);
 float lo=min(m,min(min(a,b),min(c,d))),hi=max(m,max(max(a,b),max(c,d)));
 // A bounded luma-only high pass restores local contrast lost to
 // bilinear reprojection, without ringing into the adjacent light or
 // dark region. Leave masked and freshly animated items unsharpened.
 float spread=hi-lo;
 float gain=.094f*(1.f-smoothstep(.18f,.64f,spread));
 float peak=min(.012f,.28f*spread);
 half contrast=half(mid.a<0.h?0.f:clamp((m-.25f*(a+b+c+d))*gain,-peak,peak));
 if(spread<max(.029f,hi*.085f))return half4(saturate(mid.rgb+contrast),1.h);
 float2 dir=float2((c+d)-(a+b),(a+c)-(b+d));
 float lim=max((a+b+c+d)*.03125f,.0078125f);
 dir=clamp(dir/(min(abs(dir.x),abs(dir.y))+lim),-6.2f,6.2f)*pixel;
 half3 inside=.5h*(src.sample(linears,uv-.16667f*dir).rgb+src.sample(linears,uv+.16667f*dir).rgb);
 half3 outside=.5h*inside+.25h*(src.sample(linears,uv-.5f*dir).rgb+src.sample(linears,uv+.5f*dir).rgb);
 float y=brightness3(outside);
 half keep=mid.a<0.h?.88h:.632h;
 half3 colour=mix(mid.rgb,y<lo||y>hi?inside:outside,keep);
 return half4(saturate(colour+contrast),1.h);
}

// London geometry library, separate from climate/compute.metal. These two
// records match the 48-byte prefix of UCL::Uniform and a survey column.
struct WindGrid3   {uint4 n,grid;float4 xy;};
struct WindColumn3 {ushort roof,crown,mat,level,soffit;};

inline bool windAir3(float3 p,constant WindGrid3& d,device const WindColumn3* terrain){
    float2 q=(p.xy-d.xy.xy)/d.xy.w;
    if(any(q<0.f)||any(q>=float2(d.grid.xy)))return false;
    uint2 ij=uint2(q);
    WindColumn3 c=terrain[ij.x+ij.y*d.grid.x];
    return p.z>float(c.roof)*.01f+.075f||
           (c.soffit>0 && p.z>float(c.level)*.01f+.1f && p.z<float(c.soffit)*.01f-.12f);
}

// Solver grid centres are (i+.5)*dx in model metres. The solver's display
// buffer already contains XYZ metres/second. W is density, zero for solids.
// Interpolate velocities with zero solid taps; there is no renormalisation
// near a surface. No extrapolation past the plan boundary or the ceiling.
inline float3 windVelocity3(float3 p,int kind,constant WindGrid3& d,
                           device const WindColumn3* terrain,device const float4* flow){
    float3 limits=float3(d.n.xyz);
    float3 at=float3(p.xy-d.xy.xy,p.z)/d.xy.z;
    if(any(at<0.f)||any(at>=limits)||p.z<.18f||p.z>=limits.z*d.xy.z-.1f)return float3(0);
    if(!windAir3(p,d,terrain)){
        // An older surface bake can contain the flag cloth as its own
        // roof. Only a point on the Wilkins mast may consult the adjacent
        // strip of roof towards the Quad. Its velocity stays at the vertex.
        if(kind!=24||p.x< -2.15f||p.x>0.f||p.y< -.24f||p.y>.88f||
           p.z<24.48f||p.z>26.65f||
           !windAir3(float3(p.x,-d.xy.w,p.z),d,terrain))return float3(0);
    }
    if(kind>=25){
        // Prefer the exact material point. A 3 m cell centred behind
        // one banner can include a stone pier and be entirely solid.
        // For that case only, try the air 24 cm towards the Quad. The
        // fine column must confirm both sides of this short segment.
        uint3 owner=uint3(at);
        if(flow[owner.x+owner.y*d.n.x+owner.z*d.n.w].w<=0.f){
            float3 face=p-float3(0,.24f,0);
            if(!windAir3(face,d,terrain))return float3(0);
            at.y=(face.y-d.xy.y)/d.xy.z;
        }
    }
    float rim=min(min(at.x,limits.x-at.x),min(min(at.y,limits.y-at.y),limits.z-at.z));
    if(rim<=0.f)return float3(0);
    float3 index=clamp(at-.5f,float3(0),limits-1.f);
    uint3 a=uint3(index),b=min(a+1u,d.n.xyz-1u);
    float3 t=fract(index);
    uint k=a.x+a.y*d.n.x+a.z*d.n.w;
    uint dx=b.x-a.x,dy=(b.y-a.y)*d.n.x,dz=(b.z-a.z)*d.n.w;
    float4 v000=flow[k],v100=flow[k+dx],v010=flow[k+dy],v110=flow[k+dy+dx];
    k+=dz;
    float4 v001=flow[k],v101=flow[k+dx],v011=flow[k+dy],v111=flow[k+dy+dx];
    // Select the containing cell from the same eight taps. This rejects
    // through-wall movement without another density read.
    float rho=t.z<.5f ?
        (t.y<.5f?(t.x<.5f?v000.w:v100.w):(t.x<.5f?v010.w:v110.w)) :
        (t.y<.5f?(t.x<.5f?v001.w:v101.w):(t.x<.5f?v011.w:v111.w));
    if(rho<=0.f)return float3(0);
    float3 low=mix(mix(v000.xyz,v100.xyz,t.x),mix(v010.xyz,v110.xyz,t.x),t.y);
    float3 high=mix(mix(v001.xyz,v101.xyz,t.x),mix(v011.xyz,v111.xyz,t.x),t.y);
    return mix(low,high,t.z)*smoothstep(0.f,1.f,rim);
}

inline float2 windUV3(uint id,int kind){
    return kind>=25 ? float2(float(id%37u)/36.f,1.f-float(id/37u)/87.f) : float2(.5f);
}

// One rest-space deformation for all three passes. Wind defines the direction
// and the envelope. Structural modes use the viewer clock, never t*instantaneous
// speed (which would jump as a local wake varies). No free-running calm term.
inline float3 windMotion3(float3 p,int kind,float2 uv,float time,constant WindGrid3& d,
                          device const WindColumn3* terrain,device const float4* flow){
    if(kind==24&&p.x>=-.042f)return p; // mast cloth starts at -.032 m, hem radius .006
    float edge=min(min(uv.x,1.f-uv.x),min(uv.y,1.f-uv.y));
    if(kind>=25&&edge<=.029f)return p; // lacing, corner and eyelet rows
    float3 v=windVelocity3(p,kind,d,terrain,flow);
    float s2=dot(v,v);
    if(!(s2>1.e-8f&&s2<40000.f))return p;
    float3 axis=v*rsqrt(s2);
    float gain=sqrt(s2/(16.f+s2)); // half-power at 4 m/s, bounded at high wind
    if(kind==4){
        float h=smoothstep(.22f,3.52f,p.z);
        float sway=.57f*sin(.82f*time-.53f*p.x-.143f*p.y)+.43f*cos(.311f*p.z+1.097f*time);
        float tick=sin(dot(p,float3(1.72f,3.15f,4.61f))+6.87f*time);
        float3 side=float3(-axis.y,axis.x,0.f);
        float3 offset=(.017f+.011f*sway)*axis+.004f*tick*side+float3(0,0,.003f*tick);
        return p+(gain*h)*offset;
    }
    if(kind==24){
        float arm=saturate((-p.x-.042f)/1.94f);
        float bend=arm*arm*(3.f-2.f*arm);
        float a=6.66f*arm+.56f*(p.z-25.f)-1.7951958f*time;
        float b=12.1f*arm+.93f*(p.z-25.f)-3.14159265f*time;
        float wave=(.098f*sin(a)+.037f*sin(b))*(.65f+.35f*abs(axis.x));
        float3 offset=float3(arm*(.061f*axis.x+.015f*axis.y*sin(a)),
                             .178f*axis.y+wave,
                             .081f*axis.z+.028f*sin(a-.74f)+.01f*sin(b-.74f));
        return p+(gain*bend)*offset;
    }
    // UCL200 hangings span the openings parallel to X. The ties cannot
    // translate. Most response at the centre is normal to the cloth (Y).
    float taut=sin(3.14159265f*uv.x)*sin(3.14159265f*uv.y)*smoothstep(.029f,.145f,edge);
    float ripple=sin(2.68f*time+uv.y*4.526f-uv.x*2.64f-float(kind)*.56f);
    float3 offset=float3(.003f*axis.x,.026f*axis.y+.01f*ripple*(.36f+.64f*abs(axis.x)),
                         .003f*axis.z+.0007f*ripple);
    return p+(gain*taut)*offset;
}

vertex Var windGeometry3(uint id[[vertex_id]],uint ins[[instance_id]],
    device const V* vert[[buffer(0)]],device const float4x4* xf[[buffer(1)]],
    constant U& u[[buffer(2)]],constant float4& col[[buffer(3)]],
    constant float4& motion[[buffer(5)]],constant WindGrid3& field[[buffer(6)]],
    device const WindColumn3* terrain[[buffer(7)]],device const float4* flow[[buffer(8)]]){
    int kind=int(col.w+.5f);
    V q=vert[id];float4x4 m=xf[ins];
    float4 p=m*float4(float3(q.p),1.f);
    Var o;
    o.cloth=windUV3(id,kind);
    p.xyz=windMotion3(p.xyz,kind,o.cloth,motion.x,field,terrain,flow);
    o.loc=p.xyz;o.finish=col;
    // The fragment stage measures the deformed face at four in-pixel positions.
    // Preserve smooth authored leaf normals and non-uniform instance scale.
    o.norm=float3(0);
    if(kind==4){
        float3x3 r=float3x3(m[0].xyz,m[1].xyz,m[2].xyz);
        o.norm=r*(float3(q.norm.xyz)/127.f/max(float3(.000001f),
                 float3(dot(r[0],r[0]),dot(r[1],r[1]),dot(r[2],r[2]))));
    }
    if(u.image.z>.5f)p.z=.015f-p.z;
    o.p=u.cam.vp*p;
    return o;
}

vertex float4 windDepth3(uint id[[vertex_id]],uint ins[[instance_id]],
    device const V* vert[[buffer(0)]],device const float4x4* xf[[buffer(1)]],
    constant U& u[[buffer(2)]],constant float4& col[[buffer(3)]],
    constant float4& motion[[buffer(5)]],constant WindGrid3& field[[buffer(6)]],
    device const WindColumn3* terrain[[buffer(7)]],device const float4* flow[[buffer(8)]]){
    int kind=int(col.w+.5f);
    float4 p=xf[ins]*float4(float3(vert[id].p),1.f);
    p.xyz=windMotion3(p.xyz,kind,windUV3(id,kind),motion.x,field,terrain,flow);
    return u.shadow*p;
}


// Stable camera. The projection samples the pixel footprint at different
// positions. Only static material receives history. Negative wetness marks
// an animated rig, vehicle or cloth and clears the record on both sides
// of a silhouette. Precipitation and numerical overlays are drawn later.
fragment half4 stillGather3(float4 pixel[[position]],
                     texture2d<half> current[[texture(0)]],
                     texture2d<half> history[[texture(1)]],
                     texture2d<half> surface[[texture(2)]],
                     constant float2 &progress[[buffer(1)]]) {
    uint2 id=uint2(pixel.xy);
    half4 c=current.read(id);
    half wet=surface.read(id).w;
    if(wet<-.1h && progress.y==0.f)return half4(c.rgb,0.h);
    if(progress.x<.001f)return half4(c.rgb,1.h);
    half4 h=history.read(id);
    half3 now=c.rgb;
    half keep=half(progress.x)*h.a;
    if(progress.y==0.f&&wet>.006h)keep=min(keep,half(.54f));
    // The sample set is spatially stable. Avoid clamping high-contrast
    // edges to the most recent subpixel or the iron balusters will flicker.
    return half4(mix(now,h.rgb,keep),1.h);
}
fragment half4 stillPrint3(float4 pixel[[position]],texture2d<half> image[[texture(0)]]){
    uint2 p=uint2(pixel.xy);uint2 hi=uint2(image.get_width()-1,image.get_height()-1);
    half3 c=image.read(p).rgb;
    half3 w=image.read(uint2(max(p.x,1u)-1,p.y)).rgb;
    half3 e=image.read(uint2(min(p.x+1,hi.x),p.y)).rgb;
    half3 n=image.read(uint2(p.x,max(p.y,1u)-1)).rgb;
    half3 s=image.read(uint2(p.x,min(p.y+1,hi.y))).rgb;
    half3 correction=.24h*(c-.25h*(n+s+e+w));
    half3 peak=half3(.021h)+min(c,1.h-c)*.066h;
    return half4(saturate(c+clamp(correction,-peak,peak)),1.h);
}
