        // The finish is a second lobe over the diffuse bounce. Integrate it
        // in linear light before the ground pass so chair shadows still read.
        if(coatingIndex>1.5f&&normal.z>.941f){
            bool oak=coatingIndex<2.5f;
            bool stone=!oak&&coatingIndex<3.5f;
            float surface=oak?1.228f:(stone?.045f:1.798f);
            bool inside=oak?(abs(world.x)<11.668f && world.y>38.31f && world.y<54.701f):
                        (stone?(world.x>21.445f&&world.x<50.818f&&world.y>65.2f&&world.y<86.787f):
                               (world.x>7.038f&&world.x<15.741f&&world.y>78.9f&&world.y<89.121f));
            if(inside&&abs(world.z-surface)<.023f){
                float2 floorPoint=world.xy;
                float weathering=noise(floorPoint*float2(3.189f,.79f)+.873f);
                float2 wear=float2(noise(floorPoint*float2(21.7f,3.14f)),noise(floorPoint.yx*float2(1.641f,7.34f)))-.5f;
                float2 mid=uv+float2(.00109f,.00346f)*wear;
                float3 plateRay=world;
                plateRay.z+=(surface-world.z)*2.f;
                float4 plateClip=u.cam.vp*float4(plateRay,1.f);
                mid+=float2(.5f,-.5f)*plateClip.xy/max(.008f,plateClip.w)+.5f-uv;
                float4 glossy=float4(varnish.sample(smp,mid))*1.141f;
                float2 sampleAxis=float2(.421f,.907f);
                float incidence=saturate(-dot(d,normal));
                float graze=pow(1.f-incidence,3.95f);
                float softness=(.81f+.307f*weathering)*(.641f+.511f*incidence);
                float2 blur=(oak?float2(.0042f,.0168f):float2(.0058f,.0226f))*softness;
                for(int i=0;i<13;i++){
                    float u1=(float(i)+.5f)/13.f;
                    glossy+=float4(varnish.sample(smp,mid+blur*sampleAxis*sqrt(u1)))*(1.f-.737f*u1);
                    sampleAxis=rot*sampleAxis;
                }
                float3 signal=glossy.rgb/max(.001f,glossy.a);
                float3 colour=mix(signal,float3(dot(signal,float3(.214f,.707f,.079f))),.18f);
                float fresnel=oak?.051f+.381f*graze:(stone?.041f+.294f*graze:.055f+.315f*graze);
                float amount=fresnel*smoothstep(.486f,6.54f,glossy.a)*(.868f+.275f*weathering);
                c=mix(c,min(colour,float3(2.694f)),min(amount,.321f));
            }
        }
