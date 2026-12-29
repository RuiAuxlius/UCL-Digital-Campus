// Keep the original 144-byte camera records file-backed. Navigation only
// needs a small position table (one eye every 16 frames) for the nearest
// route query when jumping to a bookmark. Preserve tie order and archive bits.
#pragma once
#include <vector>
#include <cstring>
struct Track3 {
    NSData *source = nil;
    const Shot* frames = nullptr;
    std::vector<simd::float3> nearby;
    size_t count = 0;
    bool forceWalk = false;
    bool open(NSString *name, int total, int key) {
        if(total<=0)return false;
        NSData *data=[NSData dataWithContentsOfFile:name options:NSDataReadingMappedAlways error:nullptr];
        if(!data||data.length!=size_t(total)*sizeof(Shot))return false;
        source=data;
        frames=static_cast<const Shot*>(data.bytes);
        if(reinterpret_cast<uintptr_t>(frames)%alignof(Shot))return false;
        count=size_t(total);forceWalk=key!=11;
        nearby.clear();nearby.reserve((count+15)/16);
        for(size_t i=0;i<count;i+=16)nearby.push_back(frames[i].eye.xyz);
        return true;
    }
    size_t size()const{return count;}
    Shot operator[](size_t index)const{
        Shot camera=frames[index];
        if(forceWalk)camera.eye.w=1.f;
        return camera;
    }
};
