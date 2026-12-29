            // The visual guide shows the house lights on. Local form factors
            // correspond to the fixed brass pearls on each third of the
            // 36-facet balcony and wall wash from the aisle downlights.
            float centreX=p.x+2.018f;
            float along=abs(centreX);
            float depth=p.y-65.228f-.026f*centreX*centreX;
            float3 pearl=float3(1.f,.694f,.431f);
            if(along<8.591f && abs(depth)<.742f && abs(p.z-7.108f)<.666f){
                float f=(centreX/(8.345f/18.f)+17.5f);
                int nearIndex=int(clamp(round(f),0.f,35.f));
                float gold=0.f;
                float halo=0.f;
                for(int j=max(0,nearIndex-1);j<=min(35,nearIndex+1);++j){
                    if(j%3==1)continue;
                    float x=(float(j)-17.5f)*(8.345f/18.f);
                    float3 foot=float3(x-2.018f,65.22940f+.026f*x*x,7.108f);
                    float3 outward=normalize(float3(-.052f*x,1.f,0.f));
                    float3 away=foot+outward*.196f-p;
                    float sq=dot(away,away);
                    float spill=.0162f/(.0051f+sq);
                    float3 lightRay=foot+outward*.164f-p;
                    float ahead=dot(lightRay,v);
                    float3 across=lightRay-v*ahead;
                    float ring=dot(across,across);
                    float aperture=clamp(.0032f*(dist-ahead),.0231f,.0663f);
                    float rr=ring/(aperture*aperture);
                    // Filter the luminous rim in angular space. Only receivers
                    // on or behind the luminous lip have an unobstructed ray.
                    float visible=smoothstep(-.022f,.008f,ahead)*(1.f-smoothstep(.176f,.33f,ahead));
                    halo+=visible*(1.14f*exp(-.82f*rr)+.105f*exp(-.091f*rr));
                    gold+=spill*(.31f+.69f*saturate(dot(N,away)*rsqrt(max(.0001f,sq))))*(1.f-smoothstep(.070f,.391f,sq));
                }
                // Black tape, wood, and brass receive different amounts.
                illumination+=pearl*(gold*1.165f+.122f)*strength;
                spec+=pearl*strength*(gold*.0437f+halo);
                // The luminous faces themselves use the emissive path.
            }
            if(along>8.037f && p.z>1.81f){
                float side=1.f-smoothstep(.153f,1.793f,abs(along-10.542f));
                float point=0.f;
                for(int j=0;j<5;j++){
                   float y=j==0?69.521f:j==1?66.965f:j==2?62.162f:j==3?68.854f:59.121f;
                   float z=j==0?2.775f:j==1?3.247f:j==2?4.146f:j==3?6.936f:8.184f;
                   float h=z+3.104f-p.z;
                   float width=.213f+.219f*max(h,0.f);
                   float t=(p.y-y)/width;
                   point+=exp(-.49f*t*t)*smoothstep(-.212f,.544f,h)*(1.f-smoothstep(2.036f,3.699f,h));
                }
                point*=side*strength*1.21f;
                illumination+=point*float3(.747f,.644f,.467f);
                spec+=point*float3(.021f,.019f,.016f);
            }
            // Spill onto the cast soffit and the first rows below the curve.
            float rimZone=1.f-smoothstep(6.52f,8.71f,along);
            float ceiling=1.f-smoothstep(.21f,.71f,abs(p.z-6.548f));
            float pool=exp(-.194f*(depth+1.21f)*(depth+1.21f));
            float off=abs(centreX*.718f-round(centreX*.718f));
            float patch=.349f+.651f*exp(-14.6f*off*off);
            illumination+=warm*strength*rimZone*(.142f+.329f*patch)*ceiling*pool;
            if(mat==16&&p.y<70.893f&&p.y>58.f){
                float fill=saturate((albedo.r-albedo.b)*6.145f);
                float diffuse=.527f+.473f*saturate(.335f*N.y+.923f*N.z);
                float headlight=.356f+.431f*pool+.125f*patch;
                // Light falls away over the lower roll. The pile on a facing
                // cushion catches more across the nap than along it.
                float beam=saturate(.538f*N.z+.618f*N.y+.027f*N.x);
                float tangent=pow(saturate(.116f+.822f*abs(dot(N,float3(.222f,.721f,.654f)))),2.295f);
                float variation=.961f+.067f*cos(p.x*2.339f+p.z*.67f)+.046f*cos(p.y*2.604f);
                illumination*=mix(1.f,variation*(.718f+.346f*beam+.082f*tangent),fill*strength);
                illumination+=float3(.576f,.308f,.285f)*diffuse*headlight*strength*fill;
                spec*=mix(1.f,.637f,fill*strength);
                spec+=float3(.055f,.024f,.022f)*strength*fill*(.24f+.76f*up)*(headlight+edge*.931f);
            }
