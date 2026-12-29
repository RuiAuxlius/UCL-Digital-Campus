// The cached building shadow is extended with the current actors in a separate pass.
// Never replace depth until the preceding render encoder has ended.
    void render(Shot cam,int mode,T target,id<CAMetalDrawable> present=nil){
        if(live&&!eastCampus&&climateLayer.requested()&&
           climateLayer.begin(gpu,queue,target.pixelFormat)&&localWind.ready(climateLayer))mode=1;
        U u{};u.cam=cam;
        Air3::daylight(u,mode,solarHour,eastCampus);
        float t=frameTime;
        float4 flow={t,-.421f,.812f,mode==6?1.58f:.95f};
        u.image={(float)W,(float)H,0.f,1.56f/shadowSize};
        Cmd cb=[queue commandBuffer];
        auto eye=cam.eye.xyz;
        bool covered=worldGrid.covered(eye);
        const UCL::Engine *field=nullptr;
        if(live&&!eastCampus&&climateLayer.active()){
            climateLayer.advance(cb,u,flow,covered,!present&&!lap3.active);
            // An async alarm can disable the layer. Never retain a buffer
            // pointer across frames, grid changes or an overlay restart.
            if(climateLayer.active())field=&climateLayer.scene->e;
        }
        bool accumulate=(optic.snapshot||(optic.still&&quality<2))&&!field;
        if(accumulate)optic.sample(u,mode,solarHour);
        else optic.serial=0;
        bool travel=optic.motion.prepare(u,cam,quality<2&&!accumulate&&!field&&optic.preset!=1,mode,solarHour);
        postMic.capture(cb,field,eye,covered);
        u.mood.w*=exposure;
        float3 l=u.sun.xyz;
        Fixtures active{};active.counts.y=float(covered);
        active.counts.z=(!eastCampus&&quality<2&&!optic.snapshot)?clothFootprint:0.f;
        gate15::gate.pose(eye,frameTime+oakClockOffset);gate15::iron.pose(eye,frameTime);
        float4 ground=contacts(cb,eye,covered);
        // The puddle mask only receives light in a narrow band around
        // paving level. Below that plane or inside sealed rooms there is no
        // reflective surface. The cleared pass still yields the sky fallback.
        bool bounce=(quality>=2||optic.snapshot)?(!covered||fabsf(eye.z)<4||mode==6):
                    (!covered&&eye.z>.035f&&!field);
        // The Materials Library has a polished floor near the street datum.
        // Reuse the wet-weather pass only inside this narrow ground-level bay.
        if(!bounce&&!eastCampus&&!field&&eye.z>.06f&&eye.z<3.56f&&
           eye.x>171.63f&&eye.x<181.93f&&eye.y< -11.88f&&eye.y> -23.51f)bounce=true;
        bool built=cull.find(cam,mode,bounce,field!=nullptr);
        if(field&&built){
            localWind.extract(cull.visible,localWind.faces);
            localWind.extract(cull.mirrors,localWind.mirrors);
        }
        float span=eye.z>72.f?std::max(187.f,eye.z*1.95f):112.f;
        float3 anchor={roundf(eye.x/56)*56,roundf((eye.y+21)/56)*56-21,11};
        // Use a fixed light-space volume for a continuous tracking shot.
        // Anchoring to the aircraft can push the Quad across a map boundary
        // at x = 84 m, exchanging full sun and shade from one frame to the next.
        if(!eastCampus){
            if(shadowRoute==1980){anchor={27,14,14};span=271.f;}
            if(shadowRoute==1982){anchor={102,22,15};span=343.f;}
            if(shadowRoute==1981){anchor={0,8,13};span=132.f;}
            if(shadowRoute==116){anchor={0,-4,10};span=128.f;}
            if(shadowRoute==2500){anchor={156.f,-35.f,13.f};span=152.f;}
            if(shadowRoute==5204){anchor={75.f,-49.f,12.f};span=112.f;}
        }else if(shadowRoute==90||shadowRoute==135){
            anchor={6,-34,12};span=139.f;
        }
        bool moved=distance(anchor,centre)>.001f||fabsf(span-shadowSpan)>2.f;
        bool update=hingeReference||localWind.changed(field)||mode!=modeLast||moved||
                    distance(l,oldSun)>(solarHour>=0.f&&!climateLayer.active()?.007f:.0001f);
        if(update){
            oldSun=l;centre=anchor;shadowSpan=span;modeLast=mode;
            cachedProjection=sunCamera3(l,anchor,span);u.shadow=cachedProjection;
            auto zpass=begin(cb,shPipe,nil,nil,shadowBase,shadowDep,true);
            [zpass setDepthBias:.000015 slopeScale:1.1 clamp:.002];
            localWind.refresh(field);
            if(field)cull.shadows(cachedProjection,mode,[this](const Cluster& q){return localWind.addCaster(q);});
            else cull.shadows(cachedProjection,mode);
            draw3(zpass,u,buf,cull.casters,nil,nil,nil,flow,true);
            if((!live||hingeReference)&&!cull.articulated.empty())draw3(zpass,u,buf,cull.articulated,nil,nil,nil,flow,true);
            [zpass endEncoding];
        }else u.shadow=cachedProjection;
        if(live){
            crowd.at(u,frameTime*24+1);fleet.at(u,frameTime*24+1);
            auto b=[cb blitCommandEncoder];[b copyFromTexture:shadowBase toTexture:animatedShadow];[b endEncoding];
            auto z=shadowOverlay(cb,animatedShadow,shadowDep);
            // Mirror the base depth bias exactly. Hinge rotation only changes
            // these 80 small batches, not the rest of the London shadow map.
            if(!hingeReference&&!cull.articulated.empty()){
                [z setRenderPipelineState:shPipe];[z setDepthBias:.000015 slopeScale:1.1 clamp:.002];
                draw3(z,u,buf,cull.articulated,nil,nil,nil,flow,true);
                [z setDepthBias:.000009f slopeScale:1.18f clamp:.0017f];
            }
            if(field)localWind.drawShadow(z,u,buf,flow,*field,shadowSize,quality<2&&!optic.snapshot&&!bounce);
            crowd.draw(z,u,nil,true);fleet.draw(z,u,nil,true);[z endEncoding];sh=animatedShadow;
        }else sh=shadowBase;
        u.image.z=1;
        bool clippedReflection=mirrorEarly&&useMirrorClip&&quality<2&&!accumulate&&!field;
        auto p=begin(cb,clippedReflection?mirrorEarly:mirrorPipe,reflection,nil,reflectDepth,dep);
        if(bounce){
            [p setFragmentBytes:&active length:sizeof(active) atIndex:4];lamps.bind(p,true);
            draw3(p,u,buf,cull.mirrors,sh,env,atlas,flow);
            if(field)localWind.drawSurface(p,u,buf,sh,env,atlas,flow,*field,true);
            if(live){crowd.draw(p,u,sh,false);fleet.draw(p,u,sh,false);}
        }
        [p endEncoding];
        u.image.z=0;
#if UCL_VENUES_16
        coated.render(cb,u,mode,quality>=2||accumulate,mirrorPipe,dep,buf,sh,env,atlas,flow,cull,active,lamps);
#endif
        p=begin(cb,geometry,col,normals,depth,dep);
        [p setFragmentBytes:&active length:sizeof(active) atIndex:4];lamps.bind(p);
        draw3(p,u,buf,cull.visible,sh,env,atlas,flow);
        if(field)localWind.drawSurface(p,u,buf,sh,env,atlas,flow,*field,false);
        if(live){crowd.draw(p,u,sh,false);fleet.draw(p,u,sh,false);}
        [p setRenderPipelineState:glass];[p setDepthStencilState:glassDepth];
#if UCL_VENUES_16
        coated.bind(p,reflection);
#endif
        draw3(p,u,buf,cull.glazing,sh,env,atlas,flow);[p endEncoding];
        u.image.z=travel?float((optic.motion.version&7)+1):0.f;
#if UCL_VENUES_16
        // Offline integration also rotates the ambient visibility kernel.
        // Motion retains the shorter set, and every new frame starts at 0.
        if(accumulate&&!travel)u.image.z=-float((optic.serial&7)+1);
#endif
        p=begin(cb,ambient,post,nil,nil,nil);[p setFragmentBytes:&u length:sizeof(U) atIndex:2];
#if UCL_VENUES_16
        coated.bind(p,reflection);
#endif
        [p setFragmentTexture:room atIndex:5];[p setFragmentBytes:&ground length:sizeof(ground) atIndex:5];
        [p setFragmentTexture:col atIndex:0];[p setFragmentTexture:normals atIndex:1];[p setFragmentTexture:reflection atIndex:2];
        [p setFragmentTexture:env atIndex:3];[p setFragmentTexture:foot atIndex:4];
        [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[p endEncoding];
        u.image.z=0.f;
        auto finished=accumulate?optic.process(cb,post,col):travel?optic.motion.finish(cb,cam,post,normals,col):post;
        p=begin(cb,accumulate?optic.sharpen:travel?optic.motion.display:antialias,target,nil,nil,nil);[p setFragmentTexture:finished atIndex:0];[p setFragmentBytes:&u length:sizeof(U) atIndex:2];
        [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        if(!covered&&(mode==6||mode==8))precipitation(p,drops,u,normals,frameTime,mode);
        if(climateLayer.active())climateLayer.draw(p,normals);
        [p endEncoding];
        if(present||lap3.active){
           if(present){
              const auto key=refresh3->ticket();
              if(key&1){
                 auto observer=refresh3;
                 [present addPresentedHandler:^(id<MTLDrawable> d){
                    observer->display(key,d.presentedTime);
                 }];
                 [cb addCompletedHandler:^(Cmd command){
                    if(command.status==MTLCommandBufferStatusCompleted)
                       observer->complete(key,CACurrentMediaTime(),command.GPUEndTime-command.GPUStartTime);
                 }];
              }
              [cb presentDrawable:present];
           }
           [cb addCompletedHandler:^(Cmd command){
              if(command.status==MTLCommandBufferStatusError)fprintf(stderr,"GPU error %s\n",command.error.localizedDescription.UTF8String);
              if(lap3.active)lap3.retire(command);
              dispatch_semaphore_signal(throttle);
           }];
        }
        [cb commit];
        if(!present&&!lap3.active){
            [cb waitUntilCompleted];if(cb.status==MTLCommandBufferStatusError)fail(cb.error.localizedDescription.UTF8String);
            if(climateLayer.active())climateLayer.check();
            if(postMic.test&&field)postMic.verify(*field);
            gpuSeconds=cb.GPUEndTime-cb.GPUStartTime;
        }
    }

