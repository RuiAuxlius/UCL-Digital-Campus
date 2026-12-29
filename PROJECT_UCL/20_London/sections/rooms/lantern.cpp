// Spotlight, area-centre and directional depth layers for Open House.
// Input vertices travel directly from the GLB with per-instance affine
// transforms. No camera, artwork, photographic reference or view mask.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
using std::vector;
using std::min;
using std::max;
using std::abs;
template<class T> static void readn(T* ptr,size_t n){
 if(std::fread(ptr,sizeof(T),n,stdin)!=n)std::exit(5);
}
struct V{
 float x,y,z;
 V operator+(V v)const{return{x+v.x,y+v.y,z+v.z};}
 V operator-(V v)const{return{x-v.x,y-v.y,z-v.z};}
 V operator*(float t)const{return{x*t,y*t,z*t};}
 float dot(V v)const{return x*v.x+y*v.y+z*v.z;}
};
struct M{
 float a[3][4];
 V at(V p)const{
  V u;
  u.x=a[0][0]*p.x+a[0][1]*p.y+a[0][2]*p.z+a[0][3];
  u.y=a[1][0]*p.x+a[1][1]*p.y+a[1][2]*p.z+a[1][3];
  u.z=a[2][0]*p.x+a[2][1]*p.y+a[2][2]*p.z+a[2][3];
  return u;
 }
};
static_assert(sizeof(V)==12&&sizeof(M)==48);
using Tri=std::array<uint32_t,3>;
static_assert(sizeof(Tri)==12);
struct Projected{V pos; int flags;};
struct Field{
 V eye,x,y,d;
 float halfTan,farZ,nearZ;
 bool ortho=false;
 vector<float> test;
 int n=0;
 void init(int width){
  n=width;
  float t[4];
  readn(&eye,1);readn(&x,1);readn(&y,1);readn(&d,1);readn(t,4);
  halfTan=t[0];farZ=t[1];nearZ=t[2];ortho=t[3]>.5f;
  if(!(nearZ>0&&farZ>nearZ&&halfTan>.01f))std::exit(8);
  test.assign(n*n,ortho?farZ:-1.f/farZ);
 }
 inline Projected classify(V p) const{
  V v=p-eye;
  float a=x.dot(v),b=y.dot(v),z=d.dot(v),h=ortho?halfTan:halfTan*z;
  return{{a,b,z},(a < -h?1:0)|(a > h?2:0)|(b < -h?4:0)|(b > h?8:0)|(z<nearZ?16:0)|(z>=farZ?32:0)};
 }
 V pixel(V v) const{
  const float iz=ortho?1.f:1.f/v.z;
  float k=iz*(.5f*n/halfTan),off=.5f*n-.5f;
  return {v.x*k+off, v.y*k+off,ortho?v.z:-iz};
 }
 void triangle(V a,V b,V c){
  a=pixel(a); b=pixel(b); c=pixel(c);
  float minx=min(a.x,min(b.x,c.x)),maxx=max(a.x,max(b.x,c.x));
  int x0=max(0,int(std::ceil(minx))),x1=min(n-1,int(std::floor(maxx)));
  if(x1<x0)return;
  float miny=min(a.y,min(b.y,c.y)),maxy=max(a.y,max(b.y,c.y));
  int y0=max(0,int(std::ceil(miny))),y1=min(n-1,int(std::floor(maxy)));
  if(y1<y0)return;
  V u=b-a, v=c-a;
  float det=u.x*v.y-u.y*v.x;
  if(abs(det)<1e-8f)return;
  const float scale=1.f/det;
  V e={v.y*scale,-v.x*scale,0},f={-u.y*scale,u.x*scale,0};
  // Negative inverse Z is affine in screen space for perspective maps.
  for(int j=y0;j<=y1;j++){
   float da=(x0-a.x)*e.x+(j-a.y)*e.y,db=(x0-a.x)*f.x+(j-a.y)*f.y;
   auto* z=test.data()+j*n;
   for(int i=x0;i<=x1;i++,da+=e.x,db+=f.x){
    if(da<-.000006f||db<-.000006f||da+db>1.000006f)continue;
    z[i]=min(z[i],a.z+da*u.z+db*v.z);
   }
  }
 }
 void clipped(V a,V b,V c){
  V points[4],last=c;int k=0;
  for(auto v:{a,b,c}){
   if((last.z<nearZ)!=(v.z<nearZ)){
    float ratio=(nearZ-last.z)/(v.z-last.z);
    V e=last+(v-last)*ratio;e.z=nearZ;points[k++]=e;
   }
   if(v.z>=nearZ)points[k++]=v;
   last=v;
  }
  for(int i=2;i<k;i++)triangle(points[0],points[i-1],points[i]);
 }
 void raster(const vector<V>& p,const vector<Tri>& tris,vector<Projected>& pmat){
  int empty=63;
  for(size_t i=0;i<p.size();i++){Projected v=classify(p[i]);pmat[i]=v;empty&=v.flags;}
  if(empty)return;
  for(auto t:tris){
   auto a=pmat[t[0]],b=pmat[t[1]],c=pmat[t[2]];
   if((a.flags&b.flags&c.flags)!=0)continue;
   if((a.flags|b.flags|c.flags)&16)clipped(a.pos,b.pos,c.pos);
   else triangle(a.pos,b.pos,c.pos);
  }
 }
 void save(FILE* out)const{
  vector<uint16_t> rgb(n*n);
  for(int i=0;i<n*n;i++){
   float z=ortho?test[i]:-1.f/test[i];
   if(!std::isfinite(z)||z<nearZ-.02f)std::exit(14);
   rgb[i]=uint16_t(std::lround(std::clamp(z/farZ,0.f,1.f)*65535.f));
  }
  if(std::fwrite(rgb.data(),2,n*n,out)!=size_t(n*n))std::exit(15);
 }
};
int main(int argc,char**argv){
 if(argc!=2)return 1;
 int n,count;readn(&n,1);readn(&count,1);
 if(n<16||n>4096||count<1||count>16)return 2;
 vector<Field> lights(count);
 for(auto& a:lights)a.init(n);
 vector<V> xyz,world;vector<M> xforms;vector<Tri> tri;vector<Projected> projected;
 for(;;){
  int nv,nt,ni;
  readn(&nv,1);if(!nv)break;readn(&nt,1);readn(&ni,1);
  if(nv<=0||nt<=0||ni<=0||nv>30000000||nt>40000000||ni>1000000)return 3;
  xyz.resize(nv);world.resize(nv);tri.resize(nt);xforms.resize(ni);projected.resize(nv);
  readn(xyz.data(),nv);readn(tri.data(),nt);readn(xforms.data(),ni);
  for(auto t:tri)if(max(t[0],max(t[1],t[2]))>=uint32_t(nv))return 4;
  for(auto mat:xforms){
   for(int i=0;i<nv;i++)world[i]=mat.at(xyz[i]);
   for(auto& field:lights)field.raster(world,tri,projected);
  }
 }
 auto out=std::fopen(argv[1],"wb");
 if(!out)return 6;
 for(auto& a:lights)a.save(out);
 return std::fclose(out)!=0?7:0;
}
