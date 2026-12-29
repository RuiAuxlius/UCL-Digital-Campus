// The exporter groups by material. A single packet can span both lawns,
// a whole balcony, or every window of one building. Cull shorter contiguous
// runs without reindexing a single vertex or reordering any primitive.
// Authoring, static shadows, collision queries and film frames use the archive.
#pragma once
#include <unordered_map>
struct VisibilityRanges {
    struct Bounds {float3 center,extent;uint32_t first,count;};
    std::unordered_map<size_t,std::vector<Bounds>> table;
    size_t n=0;
    int mode=2; // 0 full, 1 frustum, 2 frustum with existing opaque depth test
    static constexpr uint32_t threshold=7200;
    void prepare(const uint8_t* archive,const Batch& b,const Mesh* meta,
                 const float4x4& a,float3 ext,uint32_t lod){
        if(b.ni<threshold||b.number!=1||lod||simd_reduce_max(ext)<2.42f||meta->pad&(Blossom|Bay|Pool|Tiny|Foliage))return;
        int m=int(b.col.w);
        if(m!=0&&m!=1&&m!=6&&m!=7&&m!=10&&m!=13&&m!=16&&m!=20&&m!=42)return;
        auto verts=(const float*)(archive+b.points);
        auto indices=(const uint32_t*)(archive+b.indices);
        auto& windows=table[b.points];
        uint32_t step=3u*(b.ni>120000?1280:640);
        for(uint32_t k=0;k<b.ni;k+=step){
            uint32_t stop=std::min(k+step,b.ni);
            float3 lo=1.e9f,hi=-1.e9f;
            for(uint32_t j=k;j<stop;++j){
                auto x=verts+4*indices[j];
                float3 p={x[0],x[1],x[2]};
                lo=simd::min(lo,p);hi=simd::max(hi,p);
            }
            float3 c=(hi+lo)*.5f,e=(hi-lo)*.5f;
            float3 extent=simd::abs(a.columns[0].xyz)*e.x+simd::abs(a.columns[1].xyz)*e.y+simd::abs(a.columns[2].xyz)*e.z;
            windows.push_back({(a*float4{c.x,c.y,c.z,1}).xyz,extent+.061f,k,stop-k});
        }
        n+=windows.size();
    }
    bool submit(const Batch& b,const Frustum3& mask,const Cover3::Layer& cover,bool test,
                bool mirror,float margin,std::vector<Batch>& dest,uint64_t& total)const{
        if(!mode||b.ni<threshold||b.number!=1)return false;
        auto rec=table.find(b.points);
        if(rec==table.end())return false;
        // All runs belong to exactly one archived packet and transform.
        uint32_t first=0,end=0;
        auto flush=[&](){
            if(end==first)return;
            Batch cmd=b;
            cmd.indices+=sizeof(uint32_t)*first;
            cmd.ni=end-first;
            dest.push_back(cmd);
            total+=cmd.ni/3u;
            first=end;
        };
        for(auto& s:rec->second){
            auto c=s.center,e=s.extent+margin;
            if(mirror){
                // Mirrored triangles below .052 m are discarded by reflected().
                if(c.z+e.z<.052f)continue;
                c.z=.015f-c.z;
            }
            if(!mask.box(c,e)||(test&&mode>1&&cover.hides(c,e)))continue;
            if(end!=s.first){flush();first=s.first;}
            end=s.first+s.count;
        }
        flush();
        return true;
    }
};
