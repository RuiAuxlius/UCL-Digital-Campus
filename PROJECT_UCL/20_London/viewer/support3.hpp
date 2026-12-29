// Match the near-field contact camera to a local slab, even over narrow
// joints. This is a shading estimate only. Walking and collision detection
// keep the original triangle height at the exact foot position.
#pragma once
#include <algorithm>
#include <cmath>
namespace ucl_shade3 {
template<class Grid>
inline float floor(const Grid &grid,float x,float y,float foot,bool covered){
    float z=grid.level(x,y,foot,.75f,.39f);
    if(z< -500.f||(!covered&&std::abs(z)<.13f))return -999.f;
    // A seam under the centre may be the stone substrate, 73 mm below
    // the flagstones. Use the upper quartile of a nine-point footprint.
    // Reject isolated upstands, and reject an incomplete patch on stairs.
    float samples[9]={z};
    unsigned n=1;
    for(float i : {-.51f,0.f,.51f})for(float j : {-.49f,0.f,.49f}){
        if(i==0.f&&j==0.f)continue;
        float t=grid.level(x+i,y+j,z);
        if(std::abs(t-z)<.092f)samples[n++]=t;
    }
    if(n<6)return -999.f;
    std::sort(samples,samples+n);
    return samples[(3*n)/4];
}
inline bool current(float active,float z,float radius){
    // The enclosing slab can be above a joint but the near plane must
    // never point up through a contiguous layer of paving.
    return radius<9.25f&&(z-active)<.024f&&(active-z)<.094f;
}
}
