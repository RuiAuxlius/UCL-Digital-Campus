"""Making • local gallery optics in the existing ground reflection render.
Use the baked roughness class and the world-space bounds of the interior.
The transparency pass never writes attachment alpha. Reserve the interval
[1,2] for the lobe of polished terrazzo so rain cannot brighten this floor.
"""
def build(m,replace):
 m=replace(m,'    c=haze(base*illumination+spec,dist,u);','''    if(m==44 && N.z>.967f && abs(p.z-.028f)<.004f &&
       p.x>171.897f && p.x<181.694f && p.y> -22.467f && p.y< -12.346f){
        float grazing=1.f-saturate(dot(N,v));
        float gloss=.052f+.465f*grazing*grazing*grazing;
        float variation=noise(p.xy*float2(3.71f,.77f));
        float wear=smoothstep(.27f,.91f,variation)*smoothstep(.3f,1.42f,abs(p.x-176.44f));
        wet=1.f+gloss*(.91f+.215f*wear);
        base*=float3(.911f,.994f,1.123f)*(.91f+.153f*variation);
    }
    c=haze(base*illumination+spec,dist,u);''')
 m=replace(m,'        if(b.w>.005){','''        if(b.w>1.f){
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
        }else if(b.w>.005){''')
 m=replace(m,'    return half4(half3(reflected),half(.032+.185*f));','''    // The deep green laminated guard is far denser than the case doors.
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
    return half4(half3(reflected),half(.032+.185*f));''')
 return m
