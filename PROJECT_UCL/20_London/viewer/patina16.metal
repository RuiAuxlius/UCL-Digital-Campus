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
