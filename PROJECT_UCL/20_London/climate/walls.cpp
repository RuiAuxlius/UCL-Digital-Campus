// Local exterior sampling of actual vertical mesh faces, in metres. Compiled with raster.cpp.
// A raster address identifies the dominant direction and the 3D bin. Inside/outside
// tests use the same fine roof and portico clearance mask as the sunlight solver.
#include <vector>
#include <array>
#include <unordered_map>
#include <algorithm>
#include <iostream>
#include <fstream>
#include <cmath>
#include <cstring>
#include <cstdint>
namespace Wall {
using namespace std;
struct Point {float x,y,z;};
struct Column {uint16_t top,trees,material,floor,soffit;};
struct Record {float x,y,z,angle,clearance,assembly,material,building;};
struct Domain {int magic,w,h,nz,detail,fields;float x,y,dx,ds;};
static_assert(sizeof(Domain)==40 && sizeof(Column)==10 && sizeof(Record)==32);
struct Range {uint32_t base,levels;};
class Scan{
 public:
 Domain d{};int w=0,h=0,nz=0;float step=0;
 vector<Column> cells;
 struct Sample {Record row;float weight;};
 unordered_map<uint64_t,Sample> choices;
 static constexpr uint32_t code=0x57434c36;
 bool begin(const char* file){
  ifstream f(file,ios::binary);
  if(!f.read((char*)&d,sizeof d) || d.magic!=0x55434c33 || d.fields!=5 || d.detail!=4 || d.w%2 || d.h%2)return false;
  if(d.w<4||d.h<4||d.w>2048||d.h>2048||d.ds<=0.f||!isfinite(d.ds))return false;
  w=d.w/2;h=d.h/2;step=2*d.ds;nz=ceilf(min(160.f,max(45.f,d.nz*d.dx))/step);
  if(nz>640||nz<1)return false;
  cells.resize(d.w*d.h);
  if(!f.read((char*)cells.data(),cells.size()*sizeof(Column)))return false;
  choices.reserve(w*h*2);return true;
 }
 bool solid(float x,float y,float z)const {
  int i=floorf((x-d.x)/d.ds),j=floorf((y-d.y)/d.ds);
  if(i<0||j<0||i>=d.w||j>=d.h)return false;
  const auto &c=cells[i+d.w*j];
  float H=z*100.f;
  return c.top>H && !(H>c.floor&&H<c.soffit);
 }
 void candidate(float x,float y,int k,float nx,float ny,int mat,int obj){
  float z=step*(k+.5f);
  if(z<.2f||k>=nz)return;
  int i=floorf((x-d.x)/step),j=floorf((y-d.y)/step);
  if(i<1||i>=w-1||j<1||j>=h-1)return;
  // Ordinary wall, a projecting surround, a deep reveal. Reject the
  // interior of the building and small, free-standing decorative objects.
  auto open=[&](float sign)->float{
   for(float a:{.54f,1.24f,2.13f,3.19f,4.074f}){
    float r=a*sign*d.ds;
    if(!solid(x+nx*r,y+ny*r,z))return a;
   }
   return 20.f;
  };
  float a=open(1.f),b=open(-1.f);
  if((min(a,b)>4.1f)||max(a,b)<1.23f||fabsf(a-b)<.1f)return;
  if(b<a){nx=-nx;ny=-ny;swap(a,b);}
  float r=d.ds*min(4.08f,a+.03f);
  if(solid(x+r*nx,y+r*ny,z))r=d.ds*a;
  bool xdir=abs(nx)>=abs(ny);
  int normal=xdir?(nx>0?0:1):(ny>0?2:3);
  // At most one sample on each orientation per bin, choose the least
  // obstructed outer skin rather than resolving the interior plaster.
  uint64_t line=normal+4ull*(i+w*j),address=line*nz+k;
  float weight=(xdir?((x-d.x)/step-i)*copysignf(1.f,nx):((y-d.y)/step-j)*copysignf(1.f,ny))-.373f*a;
  auto prior=choices.find(address);
  if(prior!=choices.end()&&prior->second.weight>=weight-.00001f)return;
  // A vertical stone dressing has a masonry lining. Do not give it the
  // soil backing of the horizontal paving assembly.
  int assembly=(mat==3||mat==6||mat==7||mat==8||mat==5)?mat:11;
  Record out={x,y,z,atan2f(ny,nx),r,float(assembly),float(mat),float(obj)};
  choices[address]=Sample{out,weight};
 }
 void add(const Point* positions,int count,const int *ids,int mat,int obj){
  for(int t=0;t<count;t++){
   Point a=positions[ids[3*t]],b=positions[ids[3*t+1]],c=positions[ids[3*t+2]];
   float z0=min({a.z,b.z,c.z}),z1=max({a.z,b.z,c.z});
   if(z1<.15f||z0>nz*step||z1-z0<.012f)continue;
   if(max({a.x,b.x,c.x})<d.x||min({a.x,b.x,c.x})>d.x+w*step||
      max({a.y,b.y,c.y})<d.y||min({a.y,b.y,c.y})>d.y+h*step)continue;
   Point e={b.x-a.x,b.y-a.y,b.z-a.z},f={c.x-a.x,c.y-a.y,c.z-a.z};
   Point n={e.y*f.z-e.z*f.y,e.z*f.x-e.x*f.z,e.x*f.y-e.y*f.x};
   float sq=n.x*n.x+n.y*n.y;
   if(sq<.00000001f||n.z*n.z>.084f*sq)continue;
   float inv=1.f/sqrtf(sq);
   bool xplane=abs(n.x)>=abs(n.y);
   float u=xplane?a.y:a.x,v=xplane?b.y:b.x,w1=xplane?c.y:c.x;
   float start=xplane?d.y:d.x;
   int lo=max(0,(int)ceilf((min({u,v,w1})-start)/step-.50001f)),
       hi=min((xplane?h:w)-1,(int)floorf((max({u,v,w1})-start)/step-.49999f));
   if(lo>hi)continue;
   int ia=max(0,(int)ceilf(z0/step-.50001f)),ib=min(nz-1,(int)floorf(z1/step-.49999f));
   if(ia>ib)continue;
   float ax=v-u,bx=w1-u,det=ax*f.z-bx*e.z;
   if(fabsf(det)<1.e-7f)continue;
   float aa=f.z/det,ab=-bx/det,ba=-e.z/det,bb=ax/det;
   for(int k=ia;k<=ib;k++){
    float dz=step*(k+.5f)-a.z;
    for(int j=lo;j<=hi;j++){
     float du=start+step*(j+.5f)-u;
     float alpha=aa*du+ab*dz,beta=ba*du+bb*dz;
     if(alpha<-.0001f||beta<-.0001f||alpha+beta>1.0001f)continue;
     candidate(a.x+alpha*e.x+beta*f.x,a.y+alpha*e.y+beta*f.y,k,n.x*inv,n.y*inv,mat,obj);
    }
   }
  }
 }
 // Adjacent bins can contain e.g. both an exterior curtain wall and its
 // interior lining. The DSM gives both a path to the *same* outside air.
 // A second, strictly smaller test uses actual triangles at precisely the
 // same height and tangent ordinate. Never extrapolate over a window.
 bool behindSkin(uint64_t key,const Record& a)const {
  const unsigned side=(key/nz)%4;
  const bool alongX=side<2;
  const int sign=(side&1u)?-1:1;
  const int64_t stride=int64_t(sign)*nz*4*(alongX?1:w);
  // Angular separation of the two normals must be less than about 12°.
  // A cell centre may miss the outer triangle by up to half a diagonal.
  // Include that uncertainty only on the front edge of the solid.
  const float component=alongX?fabsf(cosf(a.angle)):fabsf(sinf(a.angle));
  const float edge=.7072f*d.ds;
  const float limit=a.clearance+edge;
  for(int j=1;j<=4 && (j-1)*step*component<=limit;j++){
   auto other=choices.find(uint64_t(int64_t(key)+j*stride));
   if(other==choices.end())continue;
   const Record& b=other->second.row;
   const float gap=sign*(alongX?(b.x-a.x):(b.y-a.y));
   if(gap<=0 || gap*component>limit||b.clearance>a.clearance+.08f*d.ds)continue;
   const float tangent=alongX?(b.y-a.y):(b.x-a.x);
   if(fabsf(tangent)>.004f*d.ds || cosf(a.angle-b.angle)<.978f)continue;
   // Keep two buildings separated by an air cell, an open arcade or
   // a glazed screen across a walkway. Sample through the DSM cut-outs.
   float span=max(gap*.25f,gap-edge/component);
   int sub=max(1,int(ceilf(span/(.5f*d.ds))));
   bool gapOpen=false;
   for(int i=0;i<sub;i++){
    float t=float(sign)*span*(i+.5f)/sub;
    if(!solid(a.x+(alongX?t:0.f),a.y+(alongX?0.f:t),a.z)){
     gapOpen=true;break;
    }
   }
   if(!gapOpen)return true;
  }
  return false;
 }
 void retainOuterFaces(){
  // Mark on immutable keys, then erase. Do not depend on hash traversal
  // order when a wall consists of three or more mutually shielding sheets.
  vector<uint64_t> hidden;
  for(const auto& item:choices)
   if(behindSkin(item.first,item.second.row))hidden.push_back(item.first);
  for(auto key:hidden)choices.erase(key);
 }
 int save(const char* filename){
  retainOuterFaces();
  vector<Range> table(w*h*4,Range{0,0xffff});
  vector<Record> pts;pts.reserve(choices.size());
  for(auto &item:choices){
   auto addr=item.first;auto &r=table[addr/nz];unsigned k=addr%nz;
   r.levels=min(k,r.levels&65535u)|((max(k+1,r.levels>>16))<<16);
  }
  // Indices 0..3 store shape information in the sparse lookup. Voids use 0.
  vector<uint32_t> indices{(unsigned)w,(unsigned)h,(unsigned)nz,(unsigned)choices.size()};
  for(size_t j=0;j<table.size();j++){
   auto &r=table[j];int a=r.levels&65535,b=r.levels>>16;
   if(b<=a){r.levels=0;continue;}
   r.base=indices.size();
   for(int k=a;k<b;k++){
    auto it=choices.find(j*nz+k);
    if(it==choices.end()){indices.push_back(0);continue;}
    pts.push_back(it->second.row);
    indices.push_back((uint32_t)pts.size());
   }
  }
  if(pts.empty()||pts.size()!=choices.size())return -3;
  ofstream f(filename,ios::binary);
  uint32_t head[8]={code,(unsigned)w,(unsigned)h,(unsigned)nz,(unsigned)pts.size(),(unsigned)indices.size(),sizeof(Record),1};
  f.write((char*)head,sizeof head);f.write((char*)&d,sizeof d);
  f.write((char*)table.data(),table.size()*sizeof(Range));
  f.write((char*)indices.data(),indices.size()*sizeof(uint32_t));
  f.write((char*)pts.data(),pts.size()*sizeof(Record));
  f.close();return f.good()?int(pts.size()):-4;
 }
};
}
extern "C" void* wall_begin(const char *grid){
 auto s=new Wall::Scan();
 if(s->begin(grid))return s;
 delete s;return nullptr;
}
extern "C" void wall_add(void *s,const Wall::Point* pos,int count,const int *ids,int mat,int obj){
 static_cast<Wall::Scan*>(s)->add(pos,count,ids,mat,obj);
}
extern "C" int wall_finish(void *s,const char* file){
 auto data=static_cast<Wall::Scan*>(s);
 int n=data->save(file);delete data;return n;
}
