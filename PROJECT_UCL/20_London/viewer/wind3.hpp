// London viewer only. The field session owns all simulation resources.
// Geometry state is borrowed just for encoding one frame on the same queue.
#pragma once
#include <cstddef>
#include <cstring>
#include "ray_cover3.hpp"

struct WindCoupling3 {
    // The MSL vertex code needs only this prefix of the solver constants.
    static constexpr size_t gridBytes=offsetof(UCL::Uniform,air);
    static_assert(gridBytes==48 && offsetof(UCL::Uniform,n)==0 &&
                  offsetof(UCL::Uniform,grid)==16 && offsetof(UCL::Uniform,xy)==32 &&
                  sizeof(UCL::Column)==10,"Wind sampling ABI changed");

    P colour=nil,reflection=nil,shadow=nil;
    vector<Batch> faces,mirrors,casters;
    bool splitBase=false;
    struct Anchor { float3 c,ext; Batch full; };
    vector<Anchor> leaves;
    vector<Batch> activeCasters;
    int receiverMode=1;
    uint64_t offered=0,submitted=0;
    // Full-resolution and high-accuracy passes use casters directly.
    // No feedback to flow, temperatures or the solar irradiance solve.
    unsigned char cachedGrid[gridBytes]{};
    float3 minimum{},maximum{};

    // Never create these PSOs for a normal walk or the Stratford site.
    // Avoid pipeline()'s process exit for an optional interactive layer.
    static P make(NSString *vertex,NSString *fragment,bool second) {
        auto d=[MTLRenderPipelineDescriptor new];
        d.vertexFunction=[lib newFunctionWithName:vertex];
        d.depthAttachmentPixelFormat=DEP;
        if(fragment){
            d.fragmentFunction=[lib newFunctionWithName:fragment];
            d.colorAttachments[0].pixelFormat=RGB;
            if(second)d.colorAttachments[1].pixelFormat=RGB;
        }
        if(!d.vertexFunction||(fragment&&!d.fragmentFunction))
            throw std::runtime_error("Missing London wind shaders");
        NSError *err=nil;
        P state=[gpu newRenderPipelineStateWithDescriptor:d error:&err];
        if(!state)throw std::runtime_error(err?err.localizedDescription.UTF8String:"Wind pipeline failed");
        return state;
    }
    bool ready(climate3::Overlay& layer) {
        if(colour)return true;
        try {
            // Publish together. No partially initialised profile can render.
            P a=make(@"windGeometry3",@"opaque",true);
            P b=make(@"windGeometry3",@"reflected",false);
            P c=make(@"windDepth3",nil,false);
            colour=a;reflection=b;shadow=c;
            return true;
        }catch(const std::exception& ex){
            layer.error(ex.what());return false;
        }
    }
    static bool moves(const Batch& q) {
        int k=int(q.col.w+.5f);
        return k==4||(k>=24&&k<=33);
    }
    // Both colour lists are already frustum/season/detail filtered. Keep the
    // contiguous transform runs intact and never copy triangles or matrices.
    static void extract(vector<Batch>& src,vector<Batch>& dst) {
        dst.clear();
        size_t out=0;
        for(size_t j=0;j<src.size();++j){
            const auto& q=src[j];
            if(moves(q))dst.push_back(q);
            else {
                if(out!=j)src[out]=q;
                ++out;
            }
        }
        src.resize(out);
    }
    // Out-of-domain plants keep their rest geometry in the cached base.
    // A grid change or toggling either way must invalidate that base even
    // if the sun did not move. Changes in field *values* need no rebuild.
    bool changed(const UCL::Engine* field)const {
        if(!field)return splitBase||colour!=nil;
        return !splitBase||std::memcmp(cachedGrid,&field->uniform,gridBytes)!=0;
    }
    void refresh(const UCL::Engine* field) {
        if(field){
            std::memcpy(cachedGrid,&field->uniform,gridBytes);
            const auto& u=field->uniform;
            minimum={u.xy.x,u.xy.y,0.f};
            maximum=minimum+u.xy.z*float3{float(u.n.x),float(u.n.y),float(u.n.z)};
            casters.clear();leaves.clear();activeCasters.clear();offered=submitted=0;
        }else if(splitBase||colour){
            vector<Batch>().swap(faces);vector<Batch>().swap(mirrors);vector<Batch>().swap(casters);
            vector<Anchor>().swap(leaves);vector<Batch>().swap(activeCasters);
            offered=submitted=0;colour=nil;reflection=nil;shadow=nil;
        }
        splitBase=field!=nullptr;
    }
    bool addCaster(const Cluster& q) {
        if(!moves(q.part))return false;
        // A whole placement is static only when the padded bounding sphere
        // lies fully beyond a domain plane. Keep straddling crowns intact.
        float3 c=q.center;
        float r=q.radius;
        if(c.x+r<minimum.x||c.x-r>maximum.x||c.y+r<minimum.y||c.y-r>maximum.y||
           c.z+r<minimum.z||c.z-r>maximum.z)return false;
        Visibility::push(casters,q.part);
        offered+=q.part.ni/3;
        leaves.push_back({c,q.ext,q.part});
        return true;
    }
    const vector<Batch>& receivers(const U& u,int size,bool simple){
        if(!simple||receiverMode==0){submitted=offered;return casters;}
        ShadowReach3 needed(u.cam.vp,u.shadow,size);
        submitted=0;activeCasters.clear();
        for(const auto& item:leaves){
            if(!needed.needed(item.c,item.ext))continue;
            const auto& b=item.full;
            Visibility::push(activeCasters,b);
            submitted+=b.ni/3;
        }
        return activeCasters;
    }
    static void bind(Pass p,P pipelineState,const UCL::Engine& e) {
        [p setRenderPipelineState:pipelineState];
        [p setVertexBytes:&e.uniform length:gridBytes atIndex:6];
        [p setVertexBuffer:e.terrain offset:0 atIndex:7];
        [p setVertexBuffer:e.flow offset:0 atIndex:8];
    }
    void drawSurface(Pass p,const U& u,B scene,T sh,T env,T atlas,const float4& motion,
                     const UCL::Engine& field,bool mirror)const {
        const auto& list=mirror?mirrors:faces;
        if(list.empty())return;
        bind(p,mirror?reflection:colour,field);
        // Vertex slots and fragment slots are independent. In particular,
        // the fragment-stage lamp grid remains available in fragment slot 8.
        draw3(p,u,scene,list,sh,env,atlas,motion);
    }
    void drawShadow(Pass p,const U& u,B scene,const float4& motion,const UCL::Engine& field,int size,bool simple) {
        const auto& draws=receivers(u,size,simple);
        if(draws.empty())return;
        bind(p,shadow,field);
        [p setVertexBytes:&u length:sizeof(U) atIndex:2];
        [p setVertexBytes:&motion length:sizeof(motion) atIndex:5];
        [p setVertexBuffer:scene offset:0 atIndex:0];
        [p setVertexBuffer:scene offset:0 atIndex:1];
        for(const auto& q:draws){
            [p setVertexBufferOffset:q.points atIndex:0];
            [p setVertexBufferOffset:q.xf atIndex:1];
            [p setVertexBytes:&q.col length:sizeof(q.col) atIndex:3];
            [p drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:q.ni indexType:MTLIndexTypeUInt32
                 indexBuffer:scene indexBufferOffset:q.indices instanceCount:q.number];
        }
    }
};

