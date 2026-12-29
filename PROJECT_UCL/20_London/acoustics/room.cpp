// UCL • geometric room response. Input boundaries in Blender metres.
// An independent energy estimate over three octave groups. Units relative
// to a point source radiating unit intensity at one metre in free space.
// Max 56 surface interactions. Path lengths are accumulated separately for
// arrival azimuth and frequency. No periodic extension of escaped rays.
#include <cmath>
#include <algorithm>
#include <fstream>
#include <iostream>
#include <cstring>
#include <vector>
#include <array>
#include <random>
#include <chrono>
#include <iomanip>
#include <limits>
#include <cstdlib>
using std::min;
using std::max;
using std::vector;
constexpr float pi=3.141592653589793f;
constexpr int angles=12,ms=1400;
constexpr float delta=.00044f,c=343.2f;
struct V {
 float x,y,z;
 float get(int i)const{return i==0?x:i==1?y:z;}
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
};
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float length(V x){return std::sqrt(dot(x,x));}
inline V unit(V x){return x*(1.f/max(.000001f,length(x)));}
inline V lesser(V a,V b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
inline V greater(V a,V b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
inline float inv(float x){return std::fabs(x)<1.e-15f?(x<0?-1.e15f:1.e15f):1.f/x;}
inline float peak(V a){return max(a.x,max(a.y,a.z));}
inline float floor3(V a){return min(a.x,min(a.y,a.z));}
struct Ray {
 V o,d,r;
 Ray(V pos,V dir):o(pos),d(dir),r{inv(dir.x),inv(dir.y),inv(dir.z)}{}
};
struct Tri {
 V a,u,v,bary;
 int material;
};
struct Node {
 V l{1.e8f,1.e8f,1.e8f},h{-1.e8f,-1.e8f,-1.e8f};
 int first=0,last=0,lower=0,upper=0;
 float entry(const Ray&r,float dist)const{
  V a=(l-r.o)*r.r,b=(h-r.o)*r.r;
  float low=max(delta,peak(lesser(a,b))),high=min(dist,floor3(greater(a,b)));
  return high>=low?low:1.e8f;
 }
};
struct Room {
 vector<Tri> faces;
 vector<Node> nodes;
 int build(int left,int right){
  int index=int(nodes.size());
  Node n;nodes.push_back(n);
  V l=n.l,h=n.h;
  n.first=left;n.last=right;
  for(int i=left;i<right;++i){
   const auto&t=faces[i];
   n.l=lesser(n.l,lesser(t.a,t.a+lesser(t.u,t.v)));
   n.h=greater(n.h,greater(t.a,t.a+greater(t.u,t.v)));
   l=lesser(l,t.bary);h=greater(h,t.bary);
  }
  if(right-left>8){
   V span=h-l;
   int k=span.x>span.y?0:1;if(span.z>span.get(k))k=2;
   int mid=(left+right)/2;
   std::nth_element(faces.begin()+left,faces.begin()+mid,faces.begin()+right,[k](const Tri&a,const Tri&b){return a.bary.get(k)<b.bary.get(k);});
   n.lower=build(left,mid);n.upper=build(mid,right);
  }
  nodes[index]=n;return index;
 }
 bool load(const char*path){
  std::ifstream f(path,std::ios::binary);
  std::array<float,10>b;
  while(f.read((char*)b.data(),40)){
   V a{b[0],b[1],b[2]},u{b[3],b[4],b[5]},v{b[6],b[7],b[8]};
   if(b[9]<0||b[9]>=7)return false;
   faces.push_back({a,u-a,v-a,(a+u+v)*(1.f/3.f),int(b[9])});
  }
  if(faces.empty()||f.gcount()!=0)return false;
  build(0,int(faces.size()));
  return true;
 }
 template<bool any> int cast(const Ray&r,float &dist)const {
  int stack[64];int count=1;stack[0]=0;
  int best=-1;
  while(count){
   auto& n=nodes[stack[--count]];
   if(n.lower){
    float d1=nodes[n.lower].entry(r,dist);
    float d2=nodes[n.upper].entry(r,dist);
    if(d1<=d2){
     if(d2<dist)stack[count++]=n.upper;
     if(d1<dist)stack[count++]=n.lower;
    }else{
     if(d1<dist)stack[count++]=n.lower;
     if(d2<dist)stack[count++]=n.upper;
    }
    continue;
   }
   for(int i=n.first;i<n.last;i++){
    const auto&t=faces[i];
    V p=cross(r.d,t.v);
    float det=dot(t.u,p);
    if(std::fabs(det)<1.e-10f)continue;
    V q=r.o-t.a;
    float x=dot(q,p)/det;
    if(x<0||x>1)continue;
    V k=cross(q,t.u);
    float y=dot(k,r.d)/det;
    if(y<0||x+y>1)continue;
    float d=dot(k,t.v)/det;
    if(d>delta&&d<dist){
     if(any)return i;
     best=i;dist=d;
    }
   }
  }
  return best;
 }
 bool blocked(V a,V b)const{
  float u=length(b-a);if(u<2.f*delta)return false;
  float d=u-2.f*delta;return cast<true>(Ray(a,(b-a)*(1.f/u)),d)!=-1;
 }
};
struct Material{V rho;float rough;};
// Effective energy reflection per band and rough fraction. Broad prior
// values for this model, not empirically identified surface coefficients.
Material surfaces[]={
 {{.92f,.91f,.87f},.42f},{{.78f,.93f,.96f},.21f},{{.86f,.89f,.83f},.38f},
 {{.63f,.37f,.28f},.87f},{{.68f,.34f,.21f},.84f},{{.95f,.97f,.97f},.33f},
 {{.89f,.58f,.40f},.86f}};
struct RNG{
 std::mt19937 g;
 RNG(int seed):g(seed){}
 float u(){return (g()>>8)*5.960464477539063e-8f;}
 V hemi(V n){
  V a=unit(cross(n,std::fabs(n.x)<.89?V{1,0,0}:V{0,1,0})),b=cross(n,a);
  float p=2*pi*u(),t=u(),r=std::sqrt(t);
  return a*(r*std::cos(p))+b*(r*std::sin(p))+n*std::sqrt(1.f-t);
 }
};
struct Handle{V at;V right;};
struct Stats{
 long long escaped=0,links=0,path=0,lit=0,clipped=0;
};
void propagate(const Room&R,Handle mic,const vector<V>& desk,int samples,int seed,std::ofstream& file){
 RNG gen(seed);
 vector<V> hist(ms*angles*desk.size(),V{});
 Stats stats;
 for(int i=0;i<samples;i++){
  float z=1.f-2.f*(i+.5f)/samples;
  float s=std::sqrt(max(0.f,1-z*z)),a=2.399963229728653f*i;
  V dir{s*std::cos(a),s*std::sin(a),z};
  const int bin=min(angles-1,int((1.f+dot(dir,mic.right))*.5f*angles));
  V band{1,1,1},origin=mic.at;
  float travelled=0;
  for(int bounce=0;bounce<56;bounce++){
   float d=88.f;
   int h=R.cast<false>(Ray(origin,dir),d);
   if(h<0){stats.escaped++;break;}
   travelled+=d;
   if(travelled>=c*.001f*ms)break;
   auto&t=R.faces[h];
   V n=unit(cross(t.u,t.v));
   if(dot(n,dir)>0)n=n*(-1.f);
   auto&m=surfaces[t.material];
   V spec=dir-n*(2*dot(n,dir));
   V hit=origin+dir*d+n*delta;
   band=band*m.rho;
   stats.path++;
   if(peak(band)<1.e-6f)break;
   for(size_t j=0;j<desk.size();j++){
    V emitter=desk[j]-hit;
    float cs=dot(n,emitter);
    if(cs<=0)continue;
    float l=length(emitter);
    if(l<.063f){stats.clipped++;continue;}
    cs/=l;
    float metres=travelled+l;
    int k=int(metres*1000.f/c);
    if(k>=ms)continue;
    stats.links++;
    if(R.blocked(hit,desk[j]))continue;
    stats.lit++;
    // Reverse ray next-event estimate. Lambertian plus a softened and
    // normalised Phong lobe. Separate lateral bins for the two ears.
    float r=max(0.f,dot(spec,emitter)/l);
    float r2=r*r,r4=r2*r2,r8=r4*r4;
    float power=m.rough+13.f*(1.f-m.rough)*(r8*r8*r8);
    float intensity=4.f/samples*cs*power/max(l*l,.103f);
    V air{std::exp(-.000115f*metres),std::exp(-.001091f*metres),std::exp(-.00439f*metres)};
    V& target=hist[(j*angles+bin)*ms+k];
    target=target+band*air*intensity;
   }
   origin=hit;
   dir=(gen.u()<m.rough)?gen.hemi(n):spec;
  }
 }
 file.write((const char*)hist.data(),hist.size()*sizeof(V));
 std::cout<<stats.path<<" "<<stats.escaped<<" "<<stats.links<<" "<<stats.lit<<" "<<stats.clipped<<"\n";
 std::cout.flush();
}
int main(int argc,char**argv){
 static_assert(sizeof(V)==3*sizeof(float));
 if(argc!=5)return 2;
 Room R;if(!R.load(argv[1]))return 3;
 std::ifstream cfg(argv[2]);int nr,ns;cfg>>nr>>ns;
 if(!cfg||nr<1||ns<1||nr>18||ns>32)return 4;
 vector<Handle> microphones(nr);vector<V> sources(ns);
 auto triple=[&cfg](V&v){cfg>>v.x>>v.y>>v.z;};
 for(auto&m:microphones){triple(m.at);triple(m.right);m.right=unit(m.right);}
 for(auto&s:sources)triple(s);
 if(!cfg)return 5;
 std::ofstream file(argv[3],std::ios::binary);
 int samples=std::atoi(argv[4]);if(!file||samples<90)return 6;
 for(int i=0;i<nr;i++){
  for(auto pos:sources)std::cout<<(R.blocked(microphones[i].at,pos)?1:0)<<" ";
  std::cout<<"\n";std::cout.flush();
  propagate(R,microphones[i],sources,samples,70297+31*i,file);
 }
 file.close();return !file;
}
