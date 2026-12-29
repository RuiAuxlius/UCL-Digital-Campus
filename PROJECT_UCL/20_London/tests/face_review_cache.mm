// CPU only. No device, queue or Metal pipeline is created.
#include "../climate/engine.hpp"
#include <cassert>
int main(){
 UCL::HorizonCache cache;
 UCL::Header quad{0x55434c33,1024,768,52,4,5,-128,-104,1.f,.25f};
 UCL::Header campus{0x55434c33,1024,768,32,4,5,-256,-204,3.f,.75f};
 UCL::Inputs a;
 const unsigned samples=5256;
 assert(cache.changed(quad,a.canopy,0));
 cache.record(quad,a.canopy,0);
 assert(!cache.changed(quad,a.canopy,0));
 assert(cache.changed(quad,a.canopy,samples));
 cache.record(quad,a.canopy,samples);
 for(int j=0;j<24;j++){
  a.wind=.6f*j;
  a.from=15.f*j;
  a.utc=float(j);
  a.cloud=.04f*j;
  assert(!cache.changed(quad,a.canopy,samples));
 }
 auto stretched=quad;
 stretched.dx*=3;stretched.ds*=3;
 assert(cache.changed(stretched,a.canopy,samples));
 auto shifted=quad;
 shifted.x-=.25f;
 assert(cache.changed(shifted,a.canopy,samples));
 assert(cache.changed(campus,a.canopy,samples));
 assert(cache.changed(quad,a.canopy,0));
 a.canopy=.17f;
 assert(cache.changed(quad,a.canopy,samples));
 cache.record(quad,a.canopy,samples);
 assert(!cache.changed(quad,a.canopy,samples));
 cache.valid=false;
 assert(cache.changed(quad,a.canopy,samples));
 return 0;
}
