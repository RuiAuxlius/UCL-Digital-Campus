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

