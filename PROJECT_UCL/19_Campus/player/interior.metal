// A soft cone for each nearby luminous patch in the actual Blender scene.
// The final Cycles stills use full ray transport; this preview interpolates
// area sources, geometric contact shadows and world-space texture detail.
    if(m==0&&distance(base,float3(.708298,.804559,.859174))<.0002)m=21;
    float indoor = clamp(fit.counts.y,0.,1.);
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
    float3 localLight=0.;float specLocal=0.;
    if(dist<62.){
        for(int j=0;j<int(fit.counts.x);++j){
            float3 dv=fit.lights[j].location.xyz-p;
            float d2=dot(dv,dv);
            float a2=fit.lights[j].direction.w;
            if(d2>136.+3.9*a2)continue;
            float3 ld=dv*rsqrt(max(.001,d2));
            float facing=saturate(dot(ld,N));
            float side=dot(-ld,fit.lights[j].direction.xyz);
            float cutoff=(1.-smoothstep(69.+a2,136.+3.9*a2,d2));
            float cone=saturate(.29+.71*side);
            float near=fit.lights[j].location.w*cutoff/(d2+.39*a2+2.69);
            float vertical=(1.-smoothstep(5.9,10.75,dv.z))*smoothstep(-3.02,-.91,dv.z);
            near*=vertical;
            localLight+=fit.lights[j].colour.rgb*(near*(.117+.965*cone*(.258+.742*facing)));
            specLocal+=pow(saturate(dot(reflect(-ld,N),v)),27.)*near*cone;
        }
    }
    float3 bounce=.73*localLight/(.737+localLight*.479);
    float inRoom=indoor*(1.-smoothstep(16.,47.,dist));
    float3 cool=float3(.784,.858,.978);
    float directional=saturate(dot(float3(-.462,.806,.366),N));
    float3 contrast=.68+cool*.483*directional;
    illumination=mix(illumination,illumination*contrast,inRoom);
    illumination+=bounce*(.82+.28*directional);
    float strength=indoor*(1.-smoothstep(16.,42.,dist));
    float faceLight=.032+.051*face;
    illumination+=strength*float3(1.15,1.,.825)*(faceLight+.084*(1.-u.mood.z));
    if(m==7||m==18||m==15||m==20||m==2)spec+=specLocal*(m==15?.076:m==20?.022:.126);
    if(m==17){spec=base*2.79;base*=.11;}
    if(m==21){spec=base*(.15+1.61*u.mood.z);base*=.16;}
    if(m==19){spec=base*.57;base*=.23;}
    if(strength>.4&&dist<33.)wet*=1.-strength;
