        if(room.w>.5&&normal.z>.11){
            float2 guv=.5+(world.xy-room.xy)/float2(44.,-44.);
            float side=max(abs(guv.x-.5),abs(guv.y-.5));
            if(side<.5){
                float a=float(ground.sample(smp,guv).r);
                float albedo=(1.-smoothstep(.056,.244,abs(world.z-room.z)))*(1.-smoothstep(.293,.5,side));
                c*=mix(float3(1.),float3(a,a*.979+.021,a*.935+.065),albedo);
            }
        }
