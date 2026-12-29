// Bake arrival and street light volumes in the local campus grid. All
// coordinates, fixtures and occluders come from the same source snapshot.
// Read a mesh at a time. No second copy of the city or resident wide BVH.
#define UCL_LAMPS_BAKE
#include "lamps3.hpp"
#include <array>
#include <iostream>
#include <iomanip>
using namespace lamp3_cpu;
constexpr int W=224,H=160;
constexpr int slab=W*H;
using std::max;
using std::min;
struct Zone {
 V origin;
 float pitch;
 int depth;
 int start;
 Box clip;
 using RGB=std::array<unsigned char,3>;
 std::vector<unsigned char> solid;
 std::vector<RGB> tint;
 RGB finish{};
 size_t touched=0;
 Zone(V p,float s,int n,int z):origin(p),pitch(s),depth(n),start(z),solid(slab*n),tint(slab*n){
  clip.put(p);clip.put(p+V{W*s,H*s,n*s});
 }
 int at(int x,int y,int z)const{return x+y*W+z*slab;}
 V local(V v)const{return (v-origin)*(1.f/pitch);}
 static int units(int a,int n){return std::clamp(a,0,n-1);}
 void triangle(V p,V q,V r){
  Box b;b.put(p);b.put(q);b.put(r);if(!b.overlaps(clip))return;
  p=local(p);q=local(q);r=local(r);
  V u=q-p,v=r-p;
  V n=cross(u,v);float size2=dot(n,n);
  // The texture is a room-scale light proxy. Exclude narrow rail stiles,
  // lettering, cable clips and folds in the fabric from the room envelope.
  if(size2<.44f||size2<.155f*max(dot(u,u),max(dot(v,v),dot(v-u,v-u))))return;
  int i=fabs(n.x)>fabs(n.y)?0:1;
  if(fabs(n.z)>fabs(axis(n,i)))i=2;
  int j=(i+1)%3,k=(i+2)%3;
  const int step[3]={1,W,slab},limit[3]={W,H,depth};
  float px=axis(p,j),py=axis(p,k),a=axis(u,j),b0=axis(v,j),c=axis(u,k),d=axis(v,k);
  float inv=1.f/(a*d-c*b0);
  int xl=units(int(floor(min(px,min(px+a,px+b0)))),limit[j]),xh=units(int(ceil(max(px,max(px+a,px+b0)))),limit[j]);
  int yl=units(int(floor(min(py,min(py+c,py+d)))),limit[k]),yh=units(int(ceil(max(py,max(py+c,py+d)))),limit[k]);
  for(int y=yl;y<=yh;y++)for(int x=xl;x<=xh;x++){
    float X=x+.5f-px,Y=y+.5f-py;
    float s=(X*d-Y*b0)*inv,t=(Y*a-X*c)*inv;
    if(s<-.0001f||t<-.0001f||s+t>1.0001f)continue;
    int l=int(floor(axis(p,i)+axis(u,i)*s+axis(v,i)*t));
    if(l>=0&&l<limit[i]){
      int k0=x*step[j]+y*step[k]+l*step[i];
      solid[k0]=1;tint[k0]=finish;
    }
  }
  touched++;
 }
 // Along 26 signed directions, accumulate exponentially weighted solid
 // angle. Distance from contact matters more than a distant ceiling.
 std::vector<float> shade()const{
  std::vector<float> sum(solid.size()),one(solid.size());
  for(int dz=-1;dz<=1;dz++)for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
   if(!dx&&!dy&&!dz)continue;
   int f=at(dx,dy,dz);
   float step=sqrtf(float(dx*dx+dy*dy+dz*dz));
   float r=expf(-pitch*step/1.29f);
   for(int k=0;k<depth;k++){
    int z=dz<0?depth-1-k:k;
    for(int j=0;j<H;j++){
     int y=dy<0?H-1-j:j;
     bool edge=(z-dz<0||z-dz>=depth||y-dy<0||y-dy>=H);
     for(int i=0;i<W;i++){
      int x=dx<0?W-1-i:i;int n=at(x,y,z);
      float integral=edge||x-dx<0||x-dx>=W?0.f:r*one[n-f];
      one[n]=solid[n]?1.f:integral;
      sum[n]+=integral*(1.f/26.f);
     }
    }
   }
  }
  return sum;
 }
 bool shadow(V q,int x,int y,int z)const{
  V w=V{x+.5f,y+.5f,z+.5f}-q;
  float d=max(fabsf(w.x),max(fabsf(w.y),fabsf(w.z)));
  if(d<2.34f)return false;
  V ray=w*(1.f/d);
  for(float t=1.24f;t<d-.75f;t+=.783f){
   V p=q+ray*t;
   if(p.x>=0&&p.y>=0&&p.z>=0&&p.x<W&&p.y<H&&p.z<depth&&solid[at(int(p.x),int(p.y),int(p.z))])return true;
  }
  return false;
 }
 // Cosine emission with an approximate finite-area falloff. The wider
 // sparse colour field retains the Kelvin balance and the weather response.
 int lights(const char* file,std::vector<float>& exposure)const{
  V p,t;float w,h,power;std::ifstream data(file);int total=0;
  while(data>>p.x>>p.y>>p.z>>t.x>>t.y>>t.z>>w>>h>>power){
   V axis=t-p;float span=sqrtf(dot(axis,axis));if(span<.001f||power<1.f)continue;
   axis=axis*(1.f/span);
   V q=local(p);float radius=min(9.f,max(3.5f,.49f*sqrtf(power)+1.179f));int rad=ceil(radius/pitch);
   int a=int(q.x),b=int(q.y),c=int(q.z);
   if(a+rad<0||a-rad>=W||b+rad<0||b-rad>=H||c+rad<0||c-rad>=depth)continue;
   float norm=power*.031f;total++;
   for(int z=max(0,c-rad);z<=min(depth-1,c+rad);z++)
   for(int y=max(0,b-rad);y<=min(H-1,b+rad);y++)
   for(int x=max(0,a-rad);x<=min(W-1,a+rad);x++){
    int k=at(x,y,z);if(solid[k])continue;
    V v=(V{x+.5f,y+.5f,z+.5f}-q)*pitch;
    float h0=dot(v,axis);if(h0<.02f)continue;
    float r2=dot(v,v);if(r2>=radius*radius)continue;
    float emit=h0/sqrtf(r2+.025f);
    float flux=(.125f+.875f*emit)*norm/(r2+.28f+.294f*w*h);
    if(flux<.005f)continue;
    if(shadow(q,x,y,z))flux*=.058f;
    exposure[k]+=flux*min(1.f,2.8f*(1.f-r2/(radius*radius)));
   }
  }
  return total;
 }
 void blur(std::vector<float>& f,int n)const{
  std::vector<float> t(f);
  for(int j=0;j<n;j++){
   for(int z=1;z<depth-1;z++)for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){
    int i=at(x,y,z);
    float w=solid[i]?0.f:4.f,v=w*f[i];
    for(int a:{-1,1,-W,W,-slab,slab}){
     float s=solid[i+a]?.136f:1.f;
     v+=s*f[i+a];w+=s;
    }
    t[i]=v/w;
   }
   f.swap(t);
  }
 }
 // Octahedral radiance for brushed metal. Sample the material on the
 // first solid face, with irradiance on the free side of the same face.
 // Another 80 rows store blue and first-hit distance. No per-frame ray march.
 void reflect(V eye,const std::vector<float>& light,const std::vector<float>& shade,
              unsigned char* tile)const{

  V base=local(eye);int good=0,near=0;
  for(int j=0;j<H/2;j++)for(int i=0;i<W;i++){
   float x=2.f*(i+.5f)/W-1.f,y=4.f*(j+.5f)/H-1.f,z=1.f-fabsf(x)-fabsf(y);
   if(z<0.f){
    float a=x;x=copysignf(1.f-fabsf(y),x);y=copysignf(1.f-fabsf(a),y);
   }
   V dir={x,y,z};dir=dir*(1.f/sqrtf(dot(dir,dir)));
   float dist=12.f;
   V colour={.219f,.244f,.256f};int last=-1;
   for(float t=.762f;t<12.f/pitch;t+=.62f){
    V q=base+dir*t;
    if(q.x<0||q.x>=W||q.y<0||q.y>=H||q.z<0||q.z>=depth)break;
    int now=at(int(q.x),int(q.y),int(q.z));
    if(!solid[now]){last=now;continue;}
    if(t<1.15f)continue;
    if(last<0)last=now;
    float s=light[last]/(.63f+light[last]);
    float oc=std::clamp(1.12f-.71f*shade[last],.52f,1.f);
    float e=(.22f+1.25f*s*s+.18f*s)*oc;
    auto c=tint[now];
    colour=V{c[0]*c[0]*1.f,c[1]*c[1]*1.f,c[2]*c[2]*1.f}*(e/65025.f);
    colour=colour+V{.011f,.013f,.016f}*(1.f+s);
    dist=t*pitch;good++;if(dist<.42f)near++;break;
   }
   // Include the solid angle of the ceiling panels traversed by this ray.
   // The source lamps are otherwise deliberately absent from the shell.
   if(dir.z>.085f){
    float sheen=0.f;
    for(float t=.3f;t<min(dist,4.42f);t+=.28f){
     V q=base+dir*(t/pitch);
     if(q.x<0||q.x>=W||q.y<0||q.y>=H||q.z<0||q.z>=depth)break;
     float a=light[at(int(q.x),int(q.y),int(q.z))];sheen=max(sheen,a/(a+1.41f));
    }
    float p=max(0.f,(sheen-.28f)*1.65f);colour=colour+V{1.f,.953f,.865f}*(p*p*dir.z*1.67f);
   }
   int f=(j*W+i)*2;
   auto encode=[](float e){return (unsigned char)(255.f*sqrtf(std::clamp(e/2.f,0.f,1.f))+.5f);};
   tile[f]=encode(colour.x);tile[f+1]=encode(colour.y);
   tile[f+slab]=encode(colour.z);tile[f+slab+1]=int(dist*(255.f/12.f)+.5f);
  }
  std::cout<<"  reflected "<<eye.x<<" "<<eye.y<<" "<<eye.z<<" hit "<<good<<" near "<<near<<std::endl;
 }
 #include "bounce16.hpp"
 void store(const char* lightsFile,std::ofstream &out,const char* probes,std::vector<unsigned char>& sky)const{
  auto occlusion=shade();std::vector<float> exp(solid.size());
  int count=lights(lightsFile,exp);
  blur(occlusion,2);blur(exp,6);
  std::vector<unsigned char> data(solid.size()*2);size_t occupied=0;
  for(size_t n=0;n<solid.size();n++){
   occupied+=solid[n];data[2*n]=int(std::clamp(occlusion[n],0.f,1.f)*255.f+.5f);
   data[2*n+1]=int(255.f*exp[n]/(exp[n]+.61f)+.5f);
  }
  out.write((char*)data.data(),data.size());
  if(start>=683)colour(out,exp,occlusion);
  std::ifstream tasks(probes);V eye;int z,k;
  while(tasks>>k>>z>>eye.x>>eye.y>>eye.z)
   if(z==start && k>=0 && size_t(k)<sky.size()/(2ull*slab))reflect(eye,exp,occlusion,sky.data()+k*slab*2);
  std::cout<<start<<"  faces "<<touched<<"  occupied "<<occupied<<"  lamps "<<count<<"  samples "<<solid.size()<<std::endl;
 }
};
int main(int argc,char **argv){
 if(argc!=5 && argc!=6)return 1;
 std::vector<Zone> blocks;
 int layers=0,charts=19;
 if(argc==6){
  std::ifstream zones(argv[5]);V base;int d;float scale;
  if(!(zones>>charts)||charts<1||charts>128)return 6;
  while(zones>>base.x>>base.y>>base.z>>scale>>d){
   int bands=layers>=683?3:1;
   if(!(scale>.05f&&scale<1.f)||d<6||layers+bands*d+charts>2048)return 7;
   blocks.emplace_back(base,scale,d,layers);
   layers+=bands*d;
  }
  if(blocks.empty())return 8;
 }else{
  layers=371;
  blocks.emplace_back(V{347.f,204.88f,-4.10f},.214f,64,0);
 blocks.emplace_back(V{11.5f,-415.65f,-4.18f},.164f,83,64);
 blocks.emplace_back(V{-94.f,71.25f,-1.87f},.156f,224,147);
 }
 std::ifstream file(argv[1],std::ios::binary);file.exceptions(std::ifstream::badbit|std::ifstream::failbit);
 auto read=[&](void* p,size_t bytes){file.read((char*)p,bytes);};
 char label[8];uint32_t meshes,flags;read(label,8);read(&meshes,4);read(&flags,4);
 if(std::memcmp(label,"UCL444V1",8)||meshes>2000000)return 2;
 std::vector<Vertex> v;std::vector<Transform> tf;std::vector<uint32_t> ids;std::vector<V> a;
 for(unsigned i=0;i<meshes;i++){
  Mesh h;read(&h,sizeof h);unsigned mat=h.finish[3]+.5f;
  size_t pad=(16-size_t(h.ni)*4%16)%16;
  if(mat==3||mat==4||mat==5||mat==12||mat==14||mat==17||mat==21||mat==24||(mat>=25&&mat<=33)){
   file.seekg(16ull*h.nv+64ull*h.n+4ull*h.ni+pad,std::ios::cur);continue;
  }
  v.resize(h.nv);tf.resize(h.n);ids.resize(h.ni);a.resize(h.nv);
  read(v.data(),16ull*h.nv);read(tf.data(),64ull*h.n);read(ids.data(),4ull*h.ni);if(pad)file.seekg(pad,std::ios::cur);
  Box hull;for(const auto&t:v)hull.put(t.p);
  for(const auto& t:tf){
   Box b;
   for(int k=0;k<8;k++)b.put(position(t,{k&1?hull.hi.x:hull.lo.x,k&2?hull.hi.y:hull.lo.y,k&4?hull.hi.z:hull.lo.z}));
   for(auto& zone:blocks){
    if(!zone.clip.overlaps(b))continue;
    for(int c=0;c<3;c++)zone.finish[c]=int(255.f*sqrtf(std::clamp(h.finish[c],0.f,1.f))+.5f);
    if((b.hi.x-b.lo.x)+(b.hi.y-b.lo.y)+(b.hi.z-b.lo.z)<.253f)continue;
    for(unsigned j=0;j<h.nv;j++)a[j]=position(t,v[j].p);
    for(unsigned j=0;j<h.ni;j+=3)zone.triangle(a[ids[j]],a[ids[j+1]],a[ids[j+2]]);
   }
  }
 }
 std::ofstream out(argv[3],std::ios::binary);
 out.exceptions(std::ofstream::badbit|std::ofstream::failbit);
 std::vector<unsigned char> sky(slab*2*charts);
 for(auto& zone:blocks)zone.store(argv[2],out,argv[4],sky);
 out.write((char*)sky.data(),sky.size());
 return out.tellp()==224ull*160*(layers+charts)*2?0:3;
}
