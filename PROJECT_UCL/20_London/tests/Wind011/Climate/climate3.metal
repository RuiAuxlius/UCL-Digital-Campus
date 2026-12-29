// Appended to ../climate/compute.metal in a separate, on-demand library.
// The numeric solver stays in its own SI units. All positions are in the
// Blender frame. RGB ramps and the key use the final display colour space.
struct CampusView3 {
    float4x4 vp,inv;
    float4 eye,image,range,card,clock;
    uint4 flags;
    float4 ramp[8];
};
constant float noField3=-1.e6f;
inline float3 ink3(constant CampusView3& c,float value){
    float u=7.f*saturate((value-c.range.x)/(c.range.y-c.range.x));
    int ix=min(6,int(u));
    return mix(c.ramp[ix].xyz,c.ramp[ix+1].xyz,u-float(ix));
}
inline float3 sight3(constant CampusView3& c,float2 uv){
    float4 v=c.inv*float4(uv*float2(2,-2)+float2(-1,1),.004f,1.f);
    return normalize(v.xyz/v.w-c.eye.xyz);
}
inline bool inside3(float2 p,constant U& u){
    return all(p>=0.f)&&all(p<float2(u.grid.xy));
}
inline uint rnd3(uint n){
    n^=n>>16;n*=0x7feb352du;n^=n>>15;n*=0x846ca68bu;n^=n>>16;return n;
}
inline float noise3(uint i){
    return float(rnd3(i)&0xffffffu)*(1.f/16777216.f);
}

// Do not infer velocities through solids. Reject using both the coarse flow
// mask and the fine roof survey. Retain only the openings explicitly provided
// by the field export (e.g. the portico). Near walls interpolation damps flow.
inline bool air3(float3 p,constant U& u,device const Column *terrain){
    float2 r=(p.xy-u.xy.xy)/u.xy.w;
    if(!inside3(r,u)||p.z<.18f||p.z>=float(u.n.z)*u.xy.z-.1f)return false;
    Column a=terrain[index2(int2(r),u)];
    return p.z>float(a.roof)*.01f+.075f ||
           (a.soffit>0&&p.z>float(a.level)*.01f+.1f&&p.z<float(a.soffit)*.01f-.12f);
}
inline float4 fieldVelocity(float3 p,constant U& u,device const Column* terrain,device const float4* flow){
    if(!air3(p,u,terrain))return float4(0);
    float3 v=float3(p.xy-u.xy.xy,p.z)/u.xy.z;
    int3 end=int3(u.n.xyz)-1;
    int3 cell=clamp(int3(v),int3(0),end);
    if(flow[offset3(cell,u)].w<=0.f)return float4(0);
    float3 f=clamp(v-.5f,float3(0),float3(end));
    int3 a=int3(f),b=min(a+1,end);
    float3 t=fract(f);
    int ix=offset3(a,u),dx=b.x-a.x,dy=(b.y-a.y)*int(u.n.x),dz=(b.z-a.z)*int(u.n.w);
    float4 lower=mix(mix(flow[ix],flow[ix+dx],t.x),mix(flow[ix+dy],flow[ix+dy+dx],t.x),t.y);
    ix+=dz;
    float4 upper=mix(mix(flow[ix],flow[ix+dx],t.x),mix(flow[ix+dy],flow[ix+dy+dx],t.x),t.y);
    return mix(lower,upper,t.z);
}
inline float streamlineDt3(constant CampusView3& c){
    return .123f*sqrt(c.image.w)*4.5f/max(2.f,c.range.z);
}
// Reintegrate short instantaneous streamlines in 3-D with midpoint quadrature.
// A stable, stratified world-space seed set avoids swimming when turning. The
// display pulse indicates downstream direction, never a measured particle path.
kernel void uclStreamlines(constant U& u[[buffer(0)]],constant CampusView3& c[[buffer(1)]],
  device const Column* terrain[[buffer(2)]],device const float4* flow[[buffer(3)]],
  device float4* path[[buffer(5)]],uint id[[thread_position_in_grid]]){
    if(id>=c.flags.z)return;
    uint start=c.flags.w*id;
    path[start]=float4(0,0,0,-1);
    uint key=id*1747u+587u;
    float2 jitter=.08f+.84f*float2(noise3(key),noise3(key+3));
    float2 seed=(float2(id%128u,id/128u)+jitter)*2.f*u.xy.z;
    Column top=terrain[index2(int2(seed/u.xy.w),u)];
    float h=.01f*float(top.roof);
    float layer=noise3(key+21);
    if(h>3.f && noise3(key+101)<(c.eye.z>10.f?.32f:.78f))return;
    float height=layer<.56f?1.05f+.99f*noise3(key+39):
                 layer<.9f?2.1f+4.4f*noise3(key+7):7.3f+10.2f*noise3(key+57);
    float3 p=float3(u.xy.xy+seed,h+height);
    float4 clip=c.vp*float4(p,1);
    float padding=14.f*sqrt(u.xy.z);
    if(clip.w< -padding||any(abs(clip.xy)>max(clip.w,0.f)+padding*3.f))return;
    float dt=streamlineDt3(c);
    float4 v=fieldVelocity(p,u,terrain,flow);
    if(v.w<=.12f||length(v.xyz)<.048f)return;
    path[start]=float4(p,length(v.xyz));
    bool free=true;
    for(uint j=1;j<c.flags.w;++j){
        if(free){
            float ds=min(dt,1.85f*u.xy.w/max(.03f,length(v.xyz)));
            float4 m=fieldVelocity(p+.5f*ds*v.xyz,u,terrain,flow);
            float3 q=p+ds*m.xyz;
            float4 w=fieldVelocity(q,u,terrain,flow);
            free=(m.w>.13f&&w.w>.13f&&length(w.xyz)>.035f&&distance(p,q)<2.22f*u.xy.w);
            if(free){p=q;v=w;}
        }
        path[start+j]=float4(p,free?length(v.xyz):-1.f);
    }
}
struct StreamVertex3 {
    float4 screen[[position]];
    float3 world;
    float4 data;  // side, arclength fraction, display alpha, velocity
    float clock[[flat]];
};
inline float2 screenPoint3(float4 q,constant CampusView3& c){
    return q.xy/max(.01f,q.w)*c.image.xy*.5f;
}
vertex StreamVertex3 uclRibbon(uint v[[vertex_id]],uint id[[instance_id]],
  constant CampusView3& c[[buffer(1)]],device const float4* path[[buffer(5)]]){
    StreamVertex3 out;
    out.screen=float4(2,2,2,1);out.data=float4(0);out.world=float3(0);out.clock=0.f;
    uint base=id*c.flags.w,index=v/2u;
    if(path[base].w<0.f||path[base+1u].w<0.f)return out;
    float4 point=path[base+index];
    float3 p=point.xyz;
    float4 clip=c.vp*float4(p,1);
    float2 a=screenPoint3(c.vp*float4(path[base+max(1u,index)-1u].xyz,1),c);
    float2 b=screenPoint3(c.vp*float4(path[base+min(index+1u,c.flags.w-1u)].xyz,1),c);
    float2 delta=b-a;
    float len=length(delta);
    float along=float(index)/float(c.flags.w-1u);
    float side=(v&1u)!=0u?1.f:-1.f;
    float d=distance(c.eye.xyz,p);
    float density=c.image.w*110.f/max(d,.1f);
    float thin=1.f-smoothstep(.61f*density,1.52f*density,noise3(411u*id+29u));
    float alpha=smoothstep(2.2f,7.8f,d)*smoothstep(.22f,1.58f,len/c.image.z)*thin;
    float flake=fract(c.clock.x/(streamlineDt3(c)*float(c.flags.w)*1.51f)+noise3(id*259u+61u));
    float lead=flake*1.51f-.02f;
    float head=1.f-smoothstep(.0f,.144f,abs(along-lead));
    float width=(1.18f+1.28f*saturate(38.f/max(d,.1f))+.45f*head)*c.image.z;
    float2 normal=float2(-delta.y,delta.x)/max(.0001f,len);
    clip.xy+=2.f*normal*width*side*clip.w/c.image.xy;
    out.screen=clip;out.world=p;
    out.data=float4(side,along,point.w>0.f?alpha:0.f,max(point.w,0.f));
    out.clock=lead;
    return out;
}
fragment half4 uclInk(StreamVertex3 v[[stage_in]],constant CampusView3& c[[buffer(1)]],
                      texture2d<half,access::read> surface[[texture(0)]]){
    if(c.image.x>0.f)discard_fragment();

    // The existing HDR normal attachment stores Euclidean range to the nearest
    // opaque fragment, including actors and vehicles. Sky has zero range.
    float z=float(surface.read(uint2(v.screen.xy)).w);
    if(z>0.f&&distance(v.world,c.eye.xyz)>z-.004f-.0005f*z)discard_fragment();
    float side=abs(v.data.x),a=v.data.y;
    float w=v.clock-a;
    float line=smoothstep(-.012f,.21f,a)*(1.f-smoothstep(.83f,1.01f,a));
    float pulse=smoothstep(-.043f,.023f,w)*(1.f-smoothstep(.034f,.49f,w));
    float alpha=(.29f+.7f*pulse)*v.data.z*line*(1.f-smoothstep(.69f,1.f,side));
    float3 value=ink3(c,v.data.w);
    float3 rgb=mix(value,float3(.991f,1.f,.97f),pulse*.22f);
    rgb=mix(rgb,float3(.016f,.071f,.109f),.67f*smoothstep(.45f,.84f,side));
    return half4(float4(rgb*alpha,alpha));
}

// Sparse, screen-sized tips make flow direction legible in a still as well as
// while the pulse is travelling. Their origin follows the 3-D path, not a
// camera-facing compass. Fade when a segment is foreshortened or obstructed.
vertex StreamVertex3 uclTip(uint v[[vertex_id]],uint id[[instance_id]],
  constant CampusView3& c[[buffer(1)]],device const float4* path[[buffer(5)]]){
    StreamVertex3 out;
    out.screen=float4(2,2,2,1);out.data=float4(0);out.world=float3(0);out.clock=0.f;
    if(noise3(id*19u+115u)>(c.image.w>2.f?.82f:.43f))return out;
    float lead=fract(c.clock.x/(streamlineDt3(c)*float(c.flags.w)*1.51f)+noise3(id*259u+61u))*1.51f-.02f;
    if(lead<=.025f||lead>=.98f)return out;
    uint first=id*c.flags.w;
    if(path[first].w<0.f)return out;
    float s=lead*float(c.flags.w-1u);
    uint i=first+uint(s);
    float4 a=path[i],b=path[i+1];
    if(a.w<0.f||b.w<0.f)return out;
    float4 h=mix(a,b,fract(s));
    float4 q=c.vp*float4(h.xyz,1);
    if(q.w<.4f)return out;
    float2 dp=screenPoint3(c.vp*float4(b.xyz,1),c)-screenPoint3(c.vp*float4(a.xyz,1),c);
    float px=length(dp)/c.image.z;
    if(px<=1.8f)return out;
    float d=max(.1f,distance(h.xyz,c.eye.xyz)),density=110.f*c.image.w/d;
    float thin=1.f-smoothstep(.61f*density,1.52f*density,noise3(411u*id+29u));
    float alpha=thin*smoothstep(4.f,9.f,d)*smoothstep(1.8f,4.1f,px)*
        smoothstep(.025f,.15f,lead)*(1.f-smoothstep(.81f,.98f,lead));
    float2 uv=float2((v&2u)?1.15f:-.16f,(v&1u)?.65f:-.65f);
    float2 axis=normalize(dp),side=float2(-axis.y,axis.x);
    float size=clamp(7.6f+px*.16f,8.f,13.5f)*c.image.z;
    q.xy+=2.f*size*((.32f-uv.x)*axis+uv.y*side)*q.w/c.image.xy;
    out.screen=q;out.world=h.xyz;
    out.data=float4(uv,alpha,h.w);out.clock=size;return out;
}
fragment half4 uclTipInk(StreamVertex3 v[[stage_in]],constant CampusView3& c[[buffer(1)]],
                          texture2d<half,access::read> surface[[texture(0)]]){
    if(c.image.x>0.f)discard_fragment();

    float z=float(surface.read(uint2(v.screen.xy)).w);
    if(z>0.f&&distance(v.world,c.eye.xyz)>z-.004f-.0005f*z)discard_fragment();
    float x=v.data.x,y=abs(v.data.y);
    float border=max(y-.46f*x,x-.644f-.762f*y)*v.clock;
    float alpha=(1.f-smoothstep(.12f,1.01f,border))*v.data.z;
    float3 rgb=mix(ink3(c,v.data.w),float3(.95f,1.f,.98f),.31f);
    rgb=mix(rgb,float3(.02f,.09f,.145f),smoothstep(-.62f,.43f,border)*.89f);
    return half4(float4(rgb*alpha,alpha));
}

// Rendered positions are compared to projected exterior samples in metric
// space. No tint on surfaces behind the wall or on an opposing normal.
#define FACET_PARAMETERS device const uint2* lines, device const uint* cells, device const WallNode* walls, device const Panel* balance
#define FACET_SLOTS device const uint2* lines[[buffer(6)]], device const uint* cells[[buffer(7)]], device const WallNode* walls[[buffer(8)]], device const Panel* balance[[buffer(9)]]
#define FACET_SEND lines,cells,walls,balance
inline float onWall3(float3 p,float3 n,float dist,bool heat,constant U& u,FACET_PARAMETERS){
    if(u.control.w<1.f||p.z<.06f||abs(n.z)>.286f)return noField3;
    float step=2.f*u.xy.w;
    float3 position=float3(p.xy-u.xy.xy,p.z)/step;
    int2 grid=int2(cells[0],cells[1]);
    if(any(position.xy<1.f)||any(position.xy>=float2(grid)-1.f)||position.z>=float(cells[2]))return noField3;
    float2 normal=n.xy*rsqrt(max(1.e-5f,dot(n.xy,n.xy)));
    bool xdir=abs(normal.x)>=abs(normal.y);
    uint normalBin=xdir?(normal.x>0.f?0u:1u):(normal.y>0.f?2u:3u);
    int2 centre=int2(position.xy);
    float vertical=position.z-.5f;
    int l=int(floor(vertical));
    float mixZ=fract(vertical),value=0.f,weight=0.f;
    // Blend two adjacent vertical cells along the same side.
    // The half-float depth error grows with viewing distance. Search only
    // an immediate neighbour and reject anything farther from the plane.
    float tol=.228f*step+min(.36f*step,dist*.00062f+.012f);
    for(int span=0;span<2;++span){
        for(int b=0;b<3;++b){
            int offset=b==0?0:(b==1?-1:1);
            int tangent=span==0?0:(fract(xdir?position.y:position.x)<.5f?-1:1);
            int2 xy=centre+(xdir?int2(offset,tangent):int2(tangent,offset));
            uint2 header=lines[4u*uint(xy.y*grid.x+xy.x)+normalBin];
            if(!header.x)continue;
            int lo=int(header.y&65535u),hi=int(header.y>>16);
            for(int z=0;z<2;++z){
                int index=l+z;
                if(index<lo||index>=hi)continue;
                uint q=cells[header.x+uint(index-lo)];
                if(!q)continue;
                WallNode a=walls[q-1u];
                float2 error=p.xy-a.point.xy;
                float equation=abs(dot(error,normal));
                if(equation>tol||dot(error,error)>step*step*1.193f||dot(normal,wallNormal(a))<.879f)continue;
                float w=(1.f-smoothstep(.03f*step,tol,equation)*.70f)*saturate(1.f-abs((xdir?error.y:error.x)/step));
                w*=z==0?1.f-mixZ:mixZ;
                value+=w*(heat?balance[q-1u].state.x:balance[q-1u].rad.z);
                weight+=w;
            }
        }
    }
    return weight>.041f?value/weight:noField3;
}
// Visible position and normal must match either an exterior wall or the
// upper surface raster. There are no data for interiors or sloping eaves.
inline float sampleSurface3(float3 p,float3 normal,float dist,constant U& u,constant CampusView3& c,
        device const Column* terrain,device const Panel* readings,FACET_PARAMETERS){
    if(dist<=.001f||p.z<-.145f)return noField3;
    if(normal.z<.916f)return onWall3(p,normal,dist,c.flags.x==2u,u,FACET_SEND);
    float2 cell=(p.xy-u.xy.xy)/u.xy.w;
    if(!inside3(cell,u))return noField3;
    int2 centre=int2(cell);
    int index=index2(centre,u);
    Column top=terrain[index];
    float roof=.01f*float(top.roof);
    float slope=sqrt(max(0.f,1.f-normal.z*normal.z))/max(.9f,normal.z);
    // A fine column stores centimetres at the cell centre. Near the datum
    // the source export rounds low kerbs and paving to zero. Account for that
    // plus the quantisation of the camera's half-float range buffer.
    float tolerance=(top.roof==0?.091f:.043f)+min(.2f,dist*.00052f)+.61f*slope*u.xy.w;
    if(abs(p.z-roof)>tolerance || top.mat==6u)return noField3;
    bool heat=c.flags.x==2u;
    float2 shifted=cell-.5f;
    int2 lo=int2(floor(shifted));
    float2 f=fract(shifted);
    float num=0.f,den=0.f;
    for(int i=0;i<4;++i){
        int2 n=int2(i&1,i>>1);
        int j=index2(clamp(lo+n,int2(0),int2(u.grid.xy)-1),u);
        Column r=terrain[j];
        if(abs(float(r.roof)*.01f-roof)>.105f+slope*u.xy.w||r.mat==6u||(heat&&r.mat!=top.mat))continue;
        float w=(n.x==0?1.f-f.x:f.x)*(n.y==0?1.f-f.y:f.y);
        num+=w*(heat?readings[j].state.x:readings[j].rad.z);den+=w;
    }
    return den>0.f?num/den:noField3;
}
vertex float4 uclScreen(uint v[[vertex_id]]){
    return float4(v==1u?3.f:-1.f,v==2u?3.f:-1.f,.2f,1.f);
}
fragment half4 uclField(float4 q[[position]],constant U& u[[buffer(0)]],constant CampusView3& c[[buffer(1)]],
       device const Column* terrain[[buffer(2)]],device const Panel* readings[[buffer(4)]],FACET_SLOTS,
       texture2d<half,access::read> surface[[texture(0)]]){
    float4 sampleN=float4(surface.read(uint2(q.xy)));
    float3 p=c.eye.xyz+sampleN.w*sight3(c,q.xy/c.image.xy);
    float value=sampleSurface3(p,sampleN.xyz,sampleN.w,u,c,terrain,readings,FACET_SEND);
    float interval=c.flags.x==2u?2.f:100.f;
    float iso=value/interval,width=fwidth(iso);
    if(value==noField3)discard_fragment();
    float3 rgb=ink3(c,value);
    // Suppress contours on constant areas and across silhouettes.
    float d=abs(fract(iso+.5f)-.5f)/max(.00001f,width);
    float line=(1.f-smoothstep(.29f,.91f,d/c.image.z))*smoothstep(.0005f,.006f,width)*
        (1.f-smoothstep(.16f,.47f,width));
    rgb=mix(rgb,float3(1),line*.31f);
    float alpha=.65f+line*.13f;
    return half4(float4(rgb*alpha,alpha));
}

// Scan along a short reticle, preferring the centre of the frame. A surface
// value and the on-screen overlay are evaluated by exactly the same routine.
// For wind pick a visible air sample on the ray, never inside or behind a wall.
inline float4 pick3(constant U& u,constant CampusView3& c,device const Column* terrain,
                    device const float4* flow,device const Panel* readings,FACET_PARAMETERS,
                    texture2d<half,access::read> surface){
    float4 hit=float4(0,0,noField3,0);
    if((c.flags.y&3u)!=1u)return hit;
    for(int i=0;i<8;++i){
        float2 aim=i<5 ? float2(.5f,.574f+.071f*float(i)) :
                   i==5 ? float2(.5f,.497f) : float2(i==6?.427f:.573f,.67f);
        float2 px=floor(aim*c.image.xy)+.5f;
        float4 n=float4(surface.read(uint2(px)));
        float3 dir=sight3(c,px/c.image.xy);
        float dist=n.w;
        if(c.flags.x==1u){
            if(dist<=0.f)dist=18.f;
            if(dist<1.25f)continue;
            // Aerial views approach the exposed surface. Near eye level,
            // inspect an accessible point just ahead of the walker's view.
            float travel=min(8.f,dist*.68f);
            if(n.z>.65f&&dir.z<-.065f&&c.eye.z>4.f)
                travel=max(travel,dist-1.5f/(-dir.z));
            float3 air=c.eye.xyz+dir*min(travel,dist-.18f);
            float4 v=fieldVelocity(air,u,terrain,flow);
            if(v.w>.16f)return float4(px,length(v.xyz),air.z);
        }else{
            float3 p=c.eye.xyz+dir*dist;
            float value=sampleSurface3(p,n.xyz,dist,u,c,terrain,readings,FACET_SEND);
            if(value!=noField3)return float4(px,value,p.z);
        }
    }
    return hit;
}
struct ClimateKey3 {
    float4 q[[position]];
    float2 xy;
    float4 data[[flat]];
    uint ring[[flat]];
};
vertex ClimateKey3 uclKey(uint v[[vertex_id]],constant U& u[[buffer(0)]],constant CampusView3& c[[buffer(1)]],
        device const Column* terrain[[buffer(2)]],device const float4* flow[[buffer(3)]],
        device const Panel* readings[[buffer(4)]],FACET_SLOTS,texture2d<half,access::read> surface[[texture(0)]]){
    ClimateKey3 key;
    uint k=v%6u;
    float2 t=float2(k==1u||k==4u||k==5u?1.f:0.f,k==2u||k==3u||k==5u?1.f:0.f);
    key.data=pick3(u,c,terrain,flow,readings,FACET_SEND,surface);
    key.ring=v/6u;
    key.xy=key.ring>0u?(t-.5f)*22.f:t*float2(322,152);
    float2 target=key.ring>0u?key.data.xy+key.xy*c.image.z:c.card.xy+key.xy*c.card.z;
    key.q=float4(target/c.image.xy*float2(2,-2)+float2(-1,1),.1f,1.f);
    if(key.ring>0u&&key.data.z==noField3)key.q=float4(2,2,2,1);
    return key;
}
constexpr sampler keySampler3(filter::linear,address::clamp_to_edge);
inline float4 compose3(float4 layer,float4 behind){return layer+behind*(1.f-layer.a);}
// Right-aligned tabular digits. The glyphs are CoreText rasterisations in the
// unused bottom strip of the panel texture. This never stalls CPU on results.
inline float rectNumber3(texture2d<half> glyphs,float2 xy,float right,float baseline,
                        float spacing,float val,int precision){
    float f=(right-xy.x)/spacing;
    float y=194.f+(xy.y-baseline)*20.f/spacing;
    if(f<0.f||f>=6.f||y<166.f||y>205.f)return 0.f;
    int cell=int(f),digit=-1;
    if(val==noField3){
        if(cell<2&&cell>0)digit=11;
    }else if(precision&&cell==precision)digit=10;
    else{
        int place=cell-(precision&&cell>precision?1:0);
        int mul=precision==2?100:precision?10:1;
        int number=int(round(abs(val)*float(mul)));
        int unit=place==0?1:place==1?10:place==2?100:place==3?1000:place==4?10000:100000;
        if(place<=precision||number>=unit)digit=(number/unit)%10;
        else if(val<0.f&&number>0&&(place==precision+1||number>=unit/10))digit=11;
    }
    if(digit<0)return 0.f;
    float x=(float(digit)+1.f-fract(f))*20.f;
    return float(glyphs.sample(keySampler3,float2(x/322.f,y/216.f),level(0)).a);
}
fragment half4 uclLegend(ClimateKey3 key[[stage_in]],constant CampusView3& c[[buffer(1)]],
                          texture2d<half> glyphs[[texture(1)]]){
    float2 p=key.xy;
    float v=key.data.z;
    bool valid=v!=noField3;
    if(key.ring){
        float d=length(p);
        float aa=.74f/c.image.z;
        float edge=1.f-smoothstep(5.5f-aa,5.5f+aa,d);
        float alpha=.92f*(1.f-smoothstep(7.f-aa,7.f+aa,d));
        float3 rgb=mix(float3(.03f,.088f,.131f),float3(1.f,.991f,.96f),edge);
        rgb=mix(rgb,ink3(c,v),1.f-smoothstep(3.07f-aa,3.07f+aa,d));
        return half4(float4(rgb*alpha,alpha));
    }
    float4 base=float4(glyphs.sample(keySampler3,p/float2(322,216),level(0)));
    bool show=(c.flags.y&3u)==1u;
    bool starting=(c.flags.y&8u)!=0u;
    if(show&&p.y>=36.f&&p.y<76.f&&p.x<=99.f){
        int places=c.flags.x==1u?2:c.flags.x==2u?1:0;
        float a=valid?rectNumber3(glyphs,p,96.f,65.f,16.45f,v,places):
            (p.x>18.f?float(glyphs.sample(keySampler3,(p+float2(225.f,125.f))/float2(322,216),level(0)).a):0.f);
        base=compose3(float4(float3(.99f,.995f,.97f)*a,a),base);
    }
    if(p.y>74.f&&p.y<96.f){
        float z=saturate((p.x-17.f)/288.f);
        float2 dd=abs(p-float2(161.f,85.f))-float2(140.f,0.f);
        float radius=length(max(dd,float2(0.f)));
        float aa=.6f/c.card.z;
        float a=1.f-smoothstep(4.f-aa,4.f+aa,radius);
        float3 col=ink3(c,mix(c.range.x,c.range.y,z));
        base=compose3(float4(col*a,a),base);
        if(valid){
            float2 centre=float2(17.f+288.f*saturate((v-c.range.x)/(c.range.y-c.range.x)),85);
            float r=distance(p,centre);
            float rim=1.f-smoothstep(6.1f-aa,6.1f+aa,r);
            float3 hue=mix(ink3(c,v),float3(1),smoothstep(3.6f-aa,3.6f+aa,r));
            hue=mix(hue,float3(.04f,.126f,.15f),smoothstep(5.15f-aa,5.15f+aa,r));
            base=compose3(float4(hue*rim,rim),base);
        }
    }
    if(p.y>117.f&&p.y<146.f){
        float a=0.f;
        if(show&&p.x<177.f)a=rectNumber3(glyphs,p,174.f,137.f,8.2f,valid?key.data.w:noField3,1);
        if(starting)a+=rectNumber3(glyphs,p,251.f,137.f,8.3f,c.clock.y,0);
        else{
            float duration=c.flags.x==1u?c.clock.z:c.flags.x==2u?c.clock.w:c.range.w;
            float edge=c.flags.x==1u?294.f:c.flags.x==2u?281.f:298.f;
            a+=rectNumber3(glyphs,p,edge,137.f,8.3f,duration,abs(duration)>=1000.f?0:1);
        }
        base=compose3(float4(float3(.94f,.971f,.99f)*a,a),base);
    }
    if(starting&&p.y>148.f&&p.y<150.f&&p.x>=15.f&&p.x<=15.f+292.f*c.card.w)
        base=float4(.94f,.74f,.45f,1.f);
    return half4(base);
}
