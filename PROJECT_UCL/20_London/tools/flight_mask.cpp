// Make a conservative list of visible *objects*, not a colour or
// background plate. Reproject the native, opaque architectural envelope
// across the complete flight, including both edits. The incoming 3D
// geometry and the moving camera share coordinates with the .blend.
#include <array>
#include <simd/simd.h>
#include <vector>
#include <fstream>
#include <cmath>
#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <stdexcept>
using namespace std;
using namespace simd;
namespace {
void check(bool q,const char* s){if(!q)throw runtime_error(s);}
template<class T>void read(ifstream& s,T* dst,size_t n=1){check(bool(s.read((char*)dst,n*sizeof(T))),"short read");}
template<class T>void write(ofstream& s,const T* src,size_t n=1){check(bool(s.write((const char*)src,n*sizeof(T))),"short write");}
struct Header{char key[8];uint32_t count,pad;};
struct Mesh {uint32_t nv,ni,num,flags;float4 col;};
struct Pose {float4x4 projection,inverse;float4 eye;};
static_assert(sizeof(Pose)==144&&sizeof(Mesh)==32);
constexpr int W=704,H=314,F=19;
struct Point{
 float x,y,d;
};
struct Depth{
 float4x4 m;
 float3 eye;
 float pixels[H][W];
 Depth(){std::fill_n(*pixels,H*W,10000.f);}
 Point project(float4 p)const{
  float4 a=m*p;
  const float w=a.w;
  float sx=.5f*W/1.056f,sy=sx*(9.f/16.f);
  return {.5f*W+a.x*sx/w,.5f*H+a.y*sy/w,w};
 }
 void shade(float4 aa,float4 bb,float4 cc){
  auto a=project(aa),b=project(bb),c=project(cc);
  if(!(a.d>.5f&&b.d>.5f&&c.d>.5f))return;
  auto low=int(floorf(std::min({a.y,b.y,c.y}))),high=int(ceilf(std::max({a.y,b.y,c.y})));
  if(high<0||low>=H)return;
  auto left=int(floorf(std::min({a.x,b.x,c.x}))),right=int(ceilf(std::max({a.x,b.x,c.x})));
  if(right<0||left>=W)return;
  float x1=b.x-a.x,y1=b.y-a.y,x2=c.x-a.x,y2=c.y-a.y,den=x1*y2-x2*y1;
  if(std::abs(den)<.081f)return;
  for(int y=std::max(0,low);y<=std::min(H-1,high);y++){
   float sy=float(y)+.5f-a.y;
   for(int x=std::max(0,left);x<=std::min(W-1,right);x++){
    float sx=float(x)+.5f-a.x,u=(sx*y2-x2*sy)/den,v=(x1*sy-sx*y1)/den;
    if(u>=0.f&&v>=0.f&&u+v<=1.f){
     float inv=(1.f-u-v)/a.d+u/b.d+v/c.d;
     pixels[y][x]=std::min(pixels[y][x],1.f/inv);
    }
   }
  }
 }
 // 0 outside, 1 behind the envelope, 2 in or near direct view.
 unsigned test(float3 a,float3 b,float guard)const{
  float z0=10000,z1=-10000,x0=99999,x1=-99999,y0=x0,y1=x1;
  for(int i=0;i<8;i++){
   auto q=project(float4{i&1?b.x:a.x,i&2?b.y:a.y,i&4?b.z:a.z,1.f});
   z0=std::min(z0,q.d);z1=std::max(z1,q.d);
   x0=std::min(x0,q.x);x1=std::max(x1,q.x);
   y0=std::min(y0,q.y);y1=std::max(y1,q.y);
  }
  if(z1<0.f||z0>645.f)return 0;
  if(z0<=.08f){
   float4 c=m*float4{.5f*(a.x+b.x),.5f*(a.y+b.y),.5f*(a.z+b.z),1.f};
   auto r=transpose(m);
   float3 ext=(b-a)*.5f;
   for(int j=0;j<2;j++){
    float limit=j==0?1.056f:1.056f*H/W*(16.f/9.f);
    for(float s:{-1.f,1.f}){
     float bound=c.w*limit+s*c[j]+dot(ext,simd::abs(r.columns[3].xyz*limit+s*r.columns[j].xyz));
     if(bound<0)return 0;
    }
   }
   return 2;
  }
  int l=static_cast<int>(floorf(x0))-3,r=static_cast<int>(ceilf(x1))+3;
  int d=static_cast<int>(floorf(y0))-3,u=static_cast<int>(ceilf(y1))+3;
  if(l>=W||r<0||d>=H||u<0)return 0;
  for(int y=std::max(0,d);y<=std::min(H-1,u);y++)
   for(int x=std::max(0,l);x<=std::min(W-1,r);x++)
    if(pixels[y][x]>=z0-guard)return 2;
  return 1;
 }
};
void filter(string folder,string input,string output,int first,int last,float guard){
 vector<Depth> shots(F);
 ifstream path(folder+"/route_1799.ucl",ios::binary);
 for(int i=0;i<F;i++){
  int f=lroundf(float(last-first)*i/(F-1))+first;
  path.seekg(size_t(f-1)*144);
  Pose q;read(path,&q);shots[i].m=q.projection;shots[i].eye=q.eye.xyz;
 }
 ifstream data(folder+"/scene.ucl",ios::binary);
 Header h;read(data,&h);check(!memcmp(h.key,"UCL444V1",8),"packet magic");
 uint64_t seen=0,kept=0;
 vector<float4> vert,world;vector<float4x4> axes;vector<uint32_t> index;
 for(uint32_t g=0;g<h.count;g++){
  Mesh a;read(data,&a);
  check(a.ni%3==0&&a.num>0&&a.nv>0,"packet geometry");
  size_t bytes=size_t(a.nv)*16+size_t(a.num)*64+size_t(a.ni)*4;
  size_t fill=(-bytes)&15;
  seen+=uint64_t(a.ni/3)*a.num;
  // No cutouts, vegetation, small decoration, windows, thin sheets,
  // water or interior furnishings may be used as occluders.
  if(a.flags&~(2u|32u|64u)||a.col.w==24||a.col.w==34||a.col.w==4){
   data.seekg(bytes+fill,ios::cur);continue;
  }
  vert.resize(a.nv);world.resize(a.nv);axes.resize(a.num);index.resize(a.ni);
  read(data,vert.data(),a.nv);read(data,axes.data(),a.num);read(data,index.data(),a.ni);
  data.seekg(fill,ios::cur);
  check(*max_element(index.begin(),index.end())<a.nv,"vertex range");
  for(auto c:axes){
   for(unsigned k=0;k<a.nv;k++)world[k]=c*float4{vert[k].x,vert[k].y,vert[k].z,1.f};
   for(unsigned k=0;k<a.ni;k+=3){
    auto x=world[index[k]],y=world[index[k+1]],z=world[index[k+2]];
    if(length_squared(cross(y.xyz-x.xyz,z.xyz-x.xyz))<.0001f)continue;
    if(std::min({x.y,y.y,z.y})>680||std::max({x.y,y.y,z.y})< -102)continue;
    ++kept;
    for(auto& shot:shots)shot.shade(x,y,z);
   }
  }
 }
 cout<<"Field "<<h.count<<" packets, "<<seen<<" triangles, "<<kept<<" potential occluders"<<endl;
 ifstream src(input,ios::binary|ios::ate);long bytes=src.tellg();
 check(bytes>0&&bytes%28==0,"bounds file");
 src.seekg(0);
 vector<uint8_t> result;
 for(long i=0;i<bytes/28;i++){
  float a[7];read(src,a,7);
  float pad=std::min(a[0]+.23f,512.f);
  float3 low={a[1],a[2],a[3]},high={a[4],a[5],a[6]};
  unsigned state=0;
  for(auto& c:shots){
   state=std::max(state,c.test(low-pad,high+pad,guard));if(state==2)break;
  }
  result.push_back(state);
 }
 ofstream out(output,ios::binary);write(out,result.data(),result.size());
 for(int j=0;j<3;j++)cout<<"band "<<j<<" objects "<<count(result.begin(),result.end(),j)<<endl;
}
}
int main(int argc,char**argv){
 if(argc!=7)return 2;
 try{filter(argv[1],argv[2],argv[3],atoi(argv[4]),atoi(argv[5]),atof(argv[6]));return 0;}
 catch(const exception& e){cerr<<e.what()<<endl;return 4;}
}
