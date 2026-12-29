// Group objects of comparable sizes in local xyz bins. The resulting
// visibility flags are consumed in archive order, preserving hardware
// instancing and transparent ordering. Static on both campuses.
struct Coarse3 {
 struct Cell{float3 c,e;uint32_t first,end;};
 struct Addr{uint32_t key,index;};
 struct Mask{uint64_t image,reflected;};
 vector<Cell> cells,districts;
 vector<Addr> sorted;
 static constexpr int lanes=3;
 vector<Mask> flags[lanes];
 void build(const vector<Cluster>& scene){
  sorted.reserve(scene.size());
  for(unsigned i=0;i<scene.size();i++){
   auto& q=scene[i];int l=q.radius<1.f?0:q.radius<3.f?1:q.radius<9.f?2:3;
   float pitch=float(4<<l);
   auto grid=[=](float x){return uint32_t(int(floorf(x/pitch))+512)&1023;};
   auto c=q.center;
   auto x=grid(c.x),y=grid(c.y),z=grid(c.z);
   uint32_t cell=(uint32_t(l)<<30)|((x>>2)<<22)|((y>>2)<<14)|((z>>2)<<6)|((x&3)<<4)|((y&3)<<2)|(z&3);
   sorted.push_back({cell,i});
  }
  std::sort(sorted.begin(),sorted.end(),[](auto& a,auto& b){return a.key<b.key;});
  for(unsigned k=0;k<sorted.size();){
   unsigned end=k;
   float3 mn=1.e8f,mx=-1.e8f;
   for(;end<sorted.size()&&sorted[end].key==sorted[k].key;end++){
    auto &q=scene[sorted[end].index];
    mn=simd::min(mn,q.center-q.ext);mx=simd::max(mx,q.center+q.ext);
   }
   cells.push_back({(mn+mx)*.5f,(mx-mn)*.5f+.002f,k,end});k=end;
  }
  for(unsigned i=0;i<cells.size();){
   float3 mn=1.e8f,mx=-1.e8f;
   unsigned n=i;
   auto group=sorted[cells[i].first].key>>6;
   for(;n<cells.size()&&(sorted[cells[n].first].key>>6)==group;++n){
    mn=simd::min(mn,cells[n].c-cells[n].e);mx=simd::max(mx,cells[n].c+cells[n].e);
   }
   districts.push_back({(mn+mx)*.5f,(mx-mn)*.5f+.002f,i,n});
   i=n;
  }
  for(auto& marks:flags)marks.resize((scene.size()+63u)/64u);
  fprintf(stderr,"Cells / %zu bins\n",cells.size());
 }
 void gather(const Frustum3& mask,const Cover3& occ,bool mirror,bool test){
  // Separate per-lane bits avoid atomics when neighbouring buildings
  // share the same set of window meshes. Join in original index order.
  dispatch_apply(lanes,DISPATCH_APPLY_AUTO,^(size_t lane){
  auto& marks=flags[lane];
  memset(marks.data(),0,marks.size()*sizeof(Mask));
  for(size_t district=lane;district<districts.size();district+=lanes){
   auto& region=districts[district];
   auto d=region.c;
   bool left=mask.box(d,region.e)&&(!test||!occ.main.hides(d,region.e));
   d.z=.015f-d.z;
   bool right=mirror&&d.z-region.e.z<-.03f&&mask.box(d,region.e)&&(!test||!occ.water.hides(d,region.e));
   if(!left&&!right)continue;
   for(unsigned k=region.first;k<region.end;++k){
   const auto& cell=cells[k];
   auto c=cell.c;
   bool a=left&&mask.box(c,cell.e)&&(!test||!occ.main.hides(c,cell.e));
   c.z=.015f-c.z;
   bool r=right&&c.z-cell.e.z<-.03f&&mask.box(c,cell.e)&&(!test||!occ.water.hides(c,cell.e));
   if(!a&&!r)continue;
   for(unsigned j=cell.first;j<cell.end;j++){
    uint32_t i=sorted[j].index;auto& bit=marks[i>>6];
    bit.image|=uint64_t(a)<<(i&63u);bit.reflected|=uint64_t(r)<<(i&63u);
   }
   }
  }
  });
 }
 template<class F> void resolve(F&& visit,unsigned i,unsigned count)const{
  unsigned size=unsigned(flags[0].size());
  for(unsigned k=i*size/count;k<(i+1)*size/count;++k){
   auto m=flags[0][k];
   for(int lane=1;lane<lanes;++lane){
    m.image|=flags[lane][k].image;m.reflected|=flags[lane][k].reflected;
   }
   for(uint64_t bits=m.image|m.reflected;bits;bits&=bits-1){
    unsigned n=__builtin_ctzll(bits);
    visit(k*64+n,(m.image>>n)&1u,(m.reflected>>n)&1u);
   }
  }
 }
};
