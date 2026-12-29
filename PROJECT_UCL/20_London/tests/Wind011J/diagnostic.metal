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
    float3 norm;float4 finish;float2 cloth;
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
    return u.shadow*(xf[ins]*float4(float3(vert[id].p),1));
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
#define LAMP3_BINDINGS device const uint* lamp3Map [[buffer(8)]], device const Lamp3Node* lamp3Pool [[buffer(9)]], constant Lamp3Grid& lamp3Grid [[buffer(10)]]
#define LAMP3_PARAMETERS device const uint* lamp3Map, device const Lamp3Node* lamp3Pool, constant Lamp3Grid& lamp3Grid
#define LAMP3_FORWARD lamp3Map,lamp3Pool,lamp3Grid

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
      float3 printColor=float3(atlas.sample(smp,clamp(o.cloth,float2(.00049),float2(.99951)),5+strip).rgb);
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
        float flake=hash12(floor(st*float2(1.1,2.11)));
        base*=mix(float3(1),rock,.43)*mix(float3(1),weather,.18)*(.84+.18*flake);
        base*=mix(.96,.69,.28+pool*.72);
        if(m==9)base*=.78;
        wet=clamp((m==12?.78:(.062+.52*pool+(.125+.248*pool)*pow(1.-saturate(dot(N,v)),3.)))*(.858-.57*u.mood.x),0.,.81)*smoothstep(.63,.93,N.z);
        if(p.z>.21||p.z<-.185)wet=0.;
        wet*=mix(.285,1.,1.-smoothstep(.18,.73,saturate(dot(N,v))));
        if(m==9)wet*=.43;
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
        float h=min(o.cloth.x,o.cloth.y);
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
        illumination+=dusk*side*amber*(.073+.56*exp(-along*along/(1.+p.z*.43)))*exp(-.007*(p.z-6.)*(p.z-6.));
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
    if(m>=25&&m<=33)illumination+=float3(.125,.122,.13)*u.mood.z;
    if(m==23){illumination+=.27+float3(.235,.291,.36)*u.mood.z;spec+=.18*base;}
    c=haze(base*illumination+spec,dist,u);
    Buff b;b.base=half4(half3(c),half(wet));b.norm=half4(half3(N),half(dist));return b;
}
fragment Buff opaque(Pull o[[stage_in]],LAMP3_BINDINGS,constant Fixtures& fit[[buffer(4)]],constant U& u[[buffer(2)]],depth2d<float> sh[[texture(0)]],texture2d_array<half> env[[texture(1)]],texture2d_array<half> atlas[[texture(2)]]){
    Buff proof=light(o,LAMP3_FORWARD,fit,u,sh,env,atlas);

    int material=int(o.finish.w+.5f);
    uint label=13u; // unclassified, ignored
    float3 p=o.loc.interpolate_at_center();
    if(material==24){
        // Class 24 has three actual finishes, in linear RGB. Restrict the
        // free part to beyond the root. No inferred UV on the embroidery.
        if(p.x<-.11f)label=o.finish.r<.16f?1u:(o.finish.r<.67f?2u:3u);
        else if(p.x>=-.042f)label=8u;
    }else if(material==4&&p.z>1.5f){
        label=7u;
    }else if(material>=25&&material<=33){
        float2 edge=min(o.cloth,1.f-o.cloth);
        // The shader pins entire vertex rows out to .029. These strips are
        // narrower than even the last wholly fixed interval (2/87).
        if(min(edge.x,edge.y)<.015f)label=6u;
        if(min(edge.x,edge.y)>.17f)label=5u;
    }else if(length(p.xy-float2(0.f,.04f))<.047f&&p.z>25.15f&&p.z<26.6f){
        label=4u;
    }else if(p.z>-.15f&&p.z<1.25f&&fabs(p.x)<41.f&&p.y> -45.f&&p.y< -1.5f){
        label=0u; // Forecourt surfaces below eye level. Exclude glazing and skyline.
    }
    // Positive camera range on the pixel ray, 1/16 mm bins up to 65.535 m.
    // Prefix 0xb, alpha 0xe1..0xe8 distinguish this encoding from people,
    // clear colour, glass and other draws that do not use this fragment.
    uint d=uint(round(clamp(distance(p,u.cam.eye.xyz)*16000.f,0.f,1048575.f)));
    uint4 components=uint4(176u+(d>>16),(d>>8)&255u,d&255u,224u+label);
    proof.base=half4(float4(components)/255.f);
    return proof;

}
fragment half4 reflected(Pull o[[stage_in]],LAMP3_BINDINGS,constant Fixtures& fit[[buffer(4)]],constant U& u[[buffer(2)]],depth2d<float> sh[[texture(0)]],texture2d_array<half> env[[texture(1)]],texture2d_array<half> atlas[[texture(2)]]){
    if(o.loc.interpolate_at_center().z<.052)discard_fragment();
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
fragment half4 contact(float4 q[[position]],constant U& u[[buffer(2)]],texture2d<half> base[[texture(0)]],texture2d<half> nr[[texture(1)]],texture2d<half> mirror[[texture(2)]],texture2d_array<half> env[[texture(3)]]
#if defined(UCL_MOTION_STUDIO)
,texture2d<half> foot[[texture(4)]],texture2d<half> ground[[texture(5)]],constant float4 &room[[buffer(5)]]
#endif
){
    uint2 px=uint2(q.xy);
    // Raw binary32 uniforms, 44 pixels on scanline zero. The Python side
    // verifies every actual view-projection matrix, not only the request IDs.
    if(px.y==0u&&px.x<44u){
        uint k=px.x;
        float n;
        if(k<4u)n=u.sun[k];
        else if(k<8u)n=u.mood[k-4u];
        else if(k<12u)n=u.cam.eye[k-8u];
        else if(k<28u)n=u.cam.vp[(k-12u)/4u][k%4u];
        else n=u.shadow[(k-28u)/4u][k%4u];
        return half4(float4(as_type<uchar4>(n))/255.f);
    }
    return base.read(px);

}
fragment half4 fx(float4 q[[position]],texture2d<half> src[[texture(0)]]){
    return src.read(uint2(q.xy));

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

fragment half4 glass(Var o[[stage_in]],constant U& u[[buffer(2)]],texture2d_array<half> env[[texture(1)]]){
    float3 v=normalize(u.cam.eye.xyz-o.loc);
    float3 n=normalize(cross(dfdx(o.loc),dfdy(o.loc)));
    float f=pow(1.-abs(dot(v,n)),4.);
    float3 r=reflect(-v,n);
    float3 reflected=mix(float3(.215,.264,.265),sky(r,env,u)*float3(.81,.86,.88),.62);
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

