#include <metal_stdlib>
using namespace metal;
struct V {packed_float3 p;char4 norm;};
struct Shot {float4x4 vp,inv;float4 eye;};
struct U {Shot cam;float4x4 shadow;float4 sun;float4 image;float4 mood;};
struct Var {float4 p[[position]];float3 loc;float3 norm;float4 finish[[flat]];};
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
vertex Var geomVert(uint id[[vertex_id]],uint ins[[instance_id]],device const V* vert[[buffer(0)]],device const float4x4* xf[[buffer(1)]],constant U& u[[buffer(2)]],constant float4& col[[buffer(3)]]){
    auto q=vert[id];float4x4 m=xf[ins];Var o;float4 p=m*float4(float3(q.p),1);
    o.loc=p.xyz;
    float3x3 R=float3x3(m[0].xyz,m[1].xyz,m[2].xyz);
    o.norm=R*(float3(q.norm.xyz)/127./max(float3(.000001),float3(dot(R[0],R[0]),dot(R[1],R[1]),dot(R[2],R[2]))));
    if(u.image.z>.5)p.z=.015-p.z;
    o.p=u.cam.vp*p;o.finish=col;return o;
}
float occ(float3 p,float3 n,depth2d<float> sh,constant U& u){
    float4 tc=u.shadow*float4(p+n*.061,1);
    float2 suv=tc.xy*float2(.5,-.5)+.5;
    if(any(suv<.0003)||any(suv>.9997))return .8;
    float t=tc.z-.00018;
    float v=0.;
    const float2 po[8]={float2(-.23,-.21),float2(.37,-.49),float2(.18,.37),float2(-.66,.33),float2(.81,.04),float2(.55,.78),float2(-.77,-.56),float2(-.28,.95)};
    for(int i=0;i<8;i++)v+=sh.sample_compare(cmpf,suv+po[i]*u.image.w,t);
    return v*.125;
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
Buff light(Var o,constant U& u,depth2d<float> sh,texture2d_array<half> env,texture2d_array<half> atlas){
    float3 p=o.loc;float3 eye=u.cam.eye.xyz;if(u.image.z>.5)eye.z=-eye.z+.015;
    float3 delta=eye-p;float dist=length(delta),wet=0;float3 v=delta/max(dist,.001);
    float3 g=cross(dfdx(p),dfdy(p));float3 N=dot(o.norm,o.norm)>.000001 ? normalize(o.norm) : g*rsqrt(max(1e-25,dot(g,g)));
    if(dot(N,v)<0)N=-N;
    float3 base=clamp(o.finish.rgb,.002,4.);int m=int(o.finish.w+.5);
    // Classification fallback for the 005 arch and pavement cache. Newer
    // exports carry an explicit masonry or flagstone material tag.
    if(m==0&&distance(base,float3(.093876,.056374,.034230))<.00036)m=6;
    if(m==0&&distance(base,float3(.404541,.388910,.339223))<.00042)m=6;
    if(m==0&&distance(base,float3(.284452,.275833,.227137))<.00042)m=1;
    float3 absn=abs(N);
    float2 st=absn.z>.61?p.xy:(absn.x>absn.y?p.yz:p.xz);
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
        float3 rock=float3(atlas.sample(tile,sc,m==9?1:0).rgb)*2.;
        float3 weather=float3(atlas.sample(tile,st*.119,4).rgb)*2.;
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
        float t=float(atlas.sample(tile,st*.343,4).g)*2.;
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
        float3 brick=float3(atlas.sample(tile,t,2).rgb)*2.;
        float3 mineral=float3(atlas.sample(tile,st*.195,4).rgb)*2.;
        float axis=st.x, row=st.y/.078;
        float2 cell=float2(axis/.224+.5*fmod(floor(row),2.),row);
        float2 edge=(.5-abs(fract(cell)-.5))*float2(.224,.078);
        float footprint=max(fwidth(st.x),fwidth(st.y));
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
        base*=float3(atlas.sample(tile,st*.43,3).rgb)*1.8;
    }else if(m==10||m==13){
        float3 stone=float3(atlas.sample(tile,st*.261,0).rgb)*2.;
        float3 blotch=float3(atlas.sample(tile,st*float2(.104,.066),4).rgb)*2.;
        float3 streak=float3(atlas.sample(tile,st*float2(.61,.14),4).rgb)*2.;
        base*=mix(float3(1),stone,.44)*mix(float3(1),blotch,.20)*mix(float3(1),streak,.125);
        float drip=1.-smoothstep(.124,.55,noise(st*float2(3.61,.196)+3.83));
        float wetfoot=1.-smoothstep(.07,1.59,p.z);
        base*=float3(1.027,1.009,.966)*(1.-.24*wetfoot-.10*drip*(1.-absn.z));
        float mineral=stone.g+blotch.g*.42;
        float micro=clamp(.36*(dfdx(mineral)+dfdy(mineral)),-.092,.092);
        base*=1.+micro*(1.-smoothstep(8.,21.,dist));
    }else if(m==11){
        base*=mix(float3(1),float3(atlas.sample(tile,st*.38,1).rgb)*2.,.38);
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
    c=haze(base*illumination+spec,dist,u);
    Buff b;b.base=half4(half3(c),half(wet));b.norm=half4(half3(N),half(dist));return b;
}
fragment Buff opaque(Var o[[stage_in]],constant U& u[[buffer(2)]],depth2d<float> sh[[texture(0)]],texture2d_array<half> env[[texture(1)]],texture2d_array<half> atlas[[texture(2)]]){
    return light(o,u,sh,env,atlas);
}
fragment half4 reflected(Var o[[stage_in]],constant U& u[[buffer(2)]],depth2d<float> sh[[texture(0)]],texture2d_array<half> env[[texture(1)]],texture2d_array<half> atlas[[texture(2)]]){
    if(o.loc.z<.052)discard_fragment();
    auto b=light(o,u,sh,env,atlas);return half4(b.base.xyz,1.);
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
,texture2d<half> foot[[texture(4)]]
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
        float2 vec=float2(cos(angle),sin(angle));
        const float2x2 rot=float2x2(-.737369,.67549,-.67549,-.737369);
        for(int i=0;i<14;i++){
            float r=(float(i)+.6)/14.;
            float2 off=vec*(1.49+stepSize*r*r);
            float2 pixel=clamp(floor(q.xy+off)+.5,.5,size-.5);vec=rot*vec;
            float dd=float(nr.read(uint2(pixel)).w);
            float3 dif=ray(pixel/size,u)*dd-p;
            float l=length(dif);
            total+=saturate((dot(dif,normal)-(.006+.00038*dist))/max(l,.0001))*(1.-smoothstep(.04,1.35,l));
        }
        c*=max(.32,1.-(total/14.)*1.965);
        if(b.w>.005){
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
        if(world.z<.19&&normal.z>.24){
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
