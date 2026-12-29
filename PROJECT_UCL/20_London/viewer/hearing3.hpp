// Listen to the containing fluid cell at the eye point. The audio callback
// never touches a GPU object. Only a committed, completed, current-domain
// 16-byte copy can supply the next scene-control message.
#pragma once
struct ListeningPost3 {
    struct Record {
        B point=nil;
        Cmd frame=nil;
        uint64_t serial=0;
        float3 eye={0,0,0};
        unsigned cell=0;
    } r[3];
    bool enabled=false,test=false;
    uint64_t call=0,last=0;
    float3 at={0,0,0};
    float4 wind={0,0,0,0};
    B owner=nil;
    unsigned cell=0;
    double elevation=0.;
    bool outdoor=false;
    void clear(){
        for(auto& a:r){a.frame=nil;a.point=nil;a.serial=0;}
        last=0;wind={0,0,0,0};owner=nil;outdoor=false;
    }
    // Triple buffering is independent of the drawable count. A slow frame
    // cannot induce an audio wait, or overwrite a still-pending readback.
    void collect(){
        for(auto& x:r){
            if(!x.frame)continue;
            if(x.frame.status==MTLCommandBufferStatusError){x.frame=nil;continue;}
            if(x.frame.status!=MTLCommandBufferStatusCompleted)continue;
            if(x.serial>last){
                last=x.serial;at=x.eye;cell=x.cell;
                std::memcpy(&wind,x.point.contents,sizeof(wind));
                if(wind.w<=.01f||!std::isfinite(wind.w)||!std::isfinite(length(wind.xyz))||length(wind.xyz)>120.f)
                    wind={0,0,0,0};
            }
            x.frame=nil;
        }
    }
    void capture(Cmd cb,const UCL::Engine* grid,float3 eye,bool inside){
        if(!enabled||!grid||inside){
            if(owner)clear();
            return;
        }
        const auto& h=grid->uniform;
        float3 q=(eye-float3{h.xy.x,h.xy.y,0.f})/h.xy.z;
        if(!(q.x>=0&&q.y>=0&&q.z>=0&&q.x<h.n.x&&q.y<h.n.y&&q.z<h.n.z)){
            if(owner)clear();return;
        }
        if(owner!=grid->flow){
            clear();owner=grid->flow;
        }
        outdoor=true;
        elevation=UCL::solar(grid->inputs).elev;
        unsigned k=unsigned(q.x)+unsigned(q.y)*h.n.x+unsigned(q.z)*h.n.w;
        if(k>=grid->cells||size_t(k+1)*sizeof(float4)>owner.length){clear();return;}
        collect();
        if(last&&distance(eye,at)>std::max(2.f,h.xy.z*1.35f))wind={0,0,0,0};
        for(auto& x:r){
            if(x.frame)continue;
            if(!x.point)x.point=[grid->gpu newBufferWithLength:sizeof(float4) options:MTLResourceStorageModeShared];
            if(!x.point)return;
            auto encoder=[cb blitCommandEncoder];
            [encoder copyFromBuffer:owner sourceOffset:k*sizeof(float4) toBuffer:x.point destinationOffset:0 size:sizeof(float4)];
            [encoder endEncoding];x.eye=eye;x.cell=k;x.serial=++call;x.frame=cb;
            return;
        }
    }
    void verify(const UCL::Engine& grid){
        collect();
        if(!outdoor||last!=call||cell>=grid.cells||!grid.flow.contents)fail("Listener did not acquire the active cell");
        auto z=static_cast<const float4*>(grid.flow.contents)[cell];
        if(z.w>.01f&&memcmp(&z,&wind,sizeof(wind)))fail("Listener readback differs from the solver");
        if(z.w<=.01f&&wind.w!=0)fail("Listener accepted a solid cell");
        fprintf(stderr,"EAR %llu cell %u velocity %.6f %.6f %.6f rho %.6f sun %.5f\n",
             (unsigned long long)last,cell,wind.x,wind.y,wind.z,wind.w,elevation);
    }
};
