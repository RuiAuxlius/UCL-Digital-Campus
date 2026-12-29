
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
constant float4 roomSpec14[19]={ /*UCL_LAMP_STATIONS*/ };
// Octahedral charts are blurred in linear light. Pull the reflection vector
// toward a fixed wall distance for parallax, then read the two packed lobes.
static inline float3 reflection14(texture3d<half> cache,float3 p,float3 r,int i) {
    float4 pivot=roomSpec14[i];
    float3 q=p-pivot.xyz;
    float3 u=r+q*min(1.f/pivot.w,.82f/max(.01f,length(q)));
    u/=max(.001f,dot(abs(u),float3(1.f)));
    float2 a=(u.z>=0.f)?u.xy:(1.f-abs(u.yx))*select(float2(-1.f),float2(1.f),u.xy>=float2(0.f));
    float slices=float(cache.get_depth());
    float3 uv=float3(.5f+a.x*.495f,.25f+a.y*.244f,((slices>390.f?683.5f:371.5f)+float(i))/slices);
    constexpr sampler tri(coord::normalized,address::clamp_to_edge,filter::linear);
    float3 enc=float3(float2(cache.sample(tri,uv).rg),float(cache.sample(tri,uv+float3(0.f,.5f,0.f)).r));
    return 2.f*enc*enc;
}
static inline void arrival14(float3 p,float3 N,float3 v,int mat,float dist,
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
    } /*SOUTH_VOLUMES*/ else return;
    float3 pos=(p-lo)/h+N*1.19f;
    float3 margin=min(pos,float3(224.f,160.f,d)-pos);
    float fade=smoothstep(.65f,5.f,min(margin.x,min(margin.y,margin.z)));
    if(fade<=.001f)return;
    constexpr sampler tri(coord::normalized,address::clamp_to_edge,filter::linear);
    pos.z+=z;
    float2 s=float2(cache.sample(tri,pos/float3(224.f,160.f,float(cache.get_depth()))).rg);
    float inside=max(lights.indoor,smoothstep(.053f,.49f,s.y)*.886f);
    float mask=gain*fade*(1.f-smoothstep(16.f,30.f,dist));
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
