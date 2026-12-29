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
