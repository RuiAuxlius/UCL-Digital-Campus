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
            if(activePane>.5f){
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
