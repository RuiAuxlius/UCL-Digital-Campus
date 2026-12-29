// The interactive view can display intermediate wind states. At common
// endpoints the thermal integrator sees the same velocity as a full block.
// This module has no Metal dependency, no wall clock and no persistent state.
#pragma once
#include <algorithm>
namespace UCL {
struct FrameSteps {
 int wind,heat,solarSeconds;
};
inline FrameSteps fieldFrame(int at,int warm,int after,int solar,int budget) {
 // At the end of each warm block there are two 15 s heat steps. Split the
 // block over draws when necessary. A change of preset finishes the old
 // block before the first new one. No interpolation or enlarged time steps.
 if(at<warm){
   int end=std::min(warm,4*(at/4+1));
   int wind=std::min(end-at,budget);
   return {wind,at+wind==end?(end-4*(at/4)+1)/2:0,0};
 }
 // Changing the sun mid-block first closes the fixed-sun pair. After
 // closure the new solar interval drives a full logical pair as usual.
 if(after<=0)return {0,solar/15,solar};
 int awaiting=(at-warm)%after;
 if(solar&&!awaiting)return {after,solar/15,solar};
 int n=std::min(after-awaiting,budget);
 return {n,awaiting+n==after?(after+1)/2:0,0};
}
inline int frameBudget(int preset) {return preset==1?1:preset==2?4:2;}
}
