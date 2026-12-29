// Static sky/occlusion pass for the offline stage viewer. Work in the
// metric rehearsal section. Reuse the double-sided acoustic BVH queries.
#define main uclAcousticBatchMain
#include "../acoustics/room.cpp"
#undef main
#include <cstdint>
struct Sample { V p,n; };
struct Illum { uint8_t fill,key,edge,desk; };
struct Panel { V o; float w; };
float rng(uint32_t& a){
 a^=a<<13;a^=a>>17;a^=a<<5;
 return float(a)*2.3283064365387e-10f;
}
const V up={0,0,1};
float energy(const Room& room,V x,V N,Panel q) {
 // Six sample linear source visibility
 int count=0;
 for (int i=0;i<6;i++){
  V target=q.o+V{q.w*((i+.5f)/6.f-.5f),float((i%2)*2-1)*.023f,0};
  if(!room.blocked(x,target))count++;
 }
 return count/6.f;
}
uint8_t byte(float a){return uint8_t(255*max(.0f,min(1.f,a))+.5f);}
Illum integrate(const Room& room,V pos,V N,uint32_t seed,int n,const vector<Panel>& desks) {
 V ax=unit(cross(std::abs(N.z)>.92?V{0,1,0}:up,N)),ay=cross(N,ax);
 V x=pos+N*.00087f;
 float a=rng(seed)*2.f*pi,occ=0;
 for(int i=0;i<n;i++){
  float u=(.5f+i)/n,v=a+i*2.39996322973f;
  V w=(ax*std::cos(v)+ay*std::sin(v))*sqrtf(u)+N*sqrtf(1-u);
  float d=.69f;
  int h=room.cast<false>(Ray(x,w),d);
  if(h>=0)occ+=std::exp(-6.65f*d);
 }
 // A broad front source and a neutral backlight cover the longer edges.
 Panel key={{pos.x*.8f-.58f,-1.73f,3.39f},2.21f};
 Panel edge={{pos.x*.87f+.47f,1.66f,2.76f},2.81f};
 float best=1e9f;Panel near=key;
 for(auto q:desks){
  V d=x-q.o;float w=dot(d,d);
  if(w<best){best=w;near=q;}
 }
 return {byte(1-occ/n),byte(energy(room,x,N,key)),byte(energy(room,x,N,edge)),byte(energy(room,x,N,near))};
}
int main(int argc,char**argv) {
 if(argc!=3)return 1;
 std::ifstream f(argv[1],std::ios::binary);
 auto take=[&](void *p,size_t b){f.read((char*)p,b);if(!f)std::exit(2);};
 uint32_t h[6];take(h,24);
 auto [nv,nt,nd,samples,w,height]=h;
 std::cerr<<nv<<" positions, "<<nt<<" triangles, "<<nd<<" music lights, "<<samples<<" rays + 3 soft sources\n";
 vector<Sample> p(nv);take(p.data(),nv*sizeof(Sample));
 vector<Panel> desk(nd);take(desk.data(),nd*sizeof(Panel));
 vector<uint32_t> tri(nt*3);take(tri.data(),tri.size()*4);
 Room room;room.faces.reserve(nt);
 for(size_t i=0;i<nt;i++){
  V a=p[tri[i*3]].p,b=p[tri[i*3+1]].p,c=p[tri[i*3+2]].p;
  room.faces.push_back({a,b-a,c-a,(a+b+c)*(1.f/3.f),0});
 }
 room.build(0,room.faces.size());
 vector<Illum> res;res.reserve(nv+w*height);
 int j=0;
 for(auto v:p){
  res.push_back(integrate(room,v.p,v.n,(++j)*241975373u,samples,desk));
  if(j%50000==0)std::cerr<<j<<" vertices\n";
 }
 for(uint32_t y=0;y<height;y++){
  for(uint32_t x=0;x<w;x++){
   V pos={(x+.5f)/w*13.f-6.5f,(y+.5f)/height*3.f-1.6f,.0004f};
   res.push_back(integrate(room,pos,up,(++j)*241975373u,samples,desk));
  }
  if(y%64==0)std::cerr<<y<<"/"<<height<<" rows\n";
 }
 std::ofstream out(argv[2],std::ios::binary);out.write((char*)res.data(),res.size()*sizeof(Illum));
 return out?0:3;
}
