// Derive compact, multi-level walking data directly from scene triangles.
// The same input also drives the room light field. Portable, single-threaded.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <fstream>
#include <stdexcept>
#include <vector>
#include <string>
using namespace std;
using Pos=array<float,3>;
Pos sub(Pos a,const Pos& b){for(int i=0;i<3;i++)a[i]-=b[i];return a;}
Pos add(Pos a,const Pos& b){for(int i=0;i<3;i++)a[i]+=b[i];return a;}
Pos mul(Pos a,float k){for(float& x:a)x*=k;return a;}
float dot(const Pos& a,const Pos& b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
float length(const Pos& a){return sqrtf(dot(a,a));}
Pos cross(Pos a,Pos b){return {a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
float mixv(float a,float b,float f){return a+(b-a)*f;}
float sat(float a){return clamp(a,0.f,1.f);}
using mm=int16_t;
struct Slab{mm bottom,top;};
struct Seen{vector<Slab> slabs;vector<mm> flat;};
constexpr int gap_mm=194, clearance=1770;
constexpr float width=.145f;
struct Floor{
 Pos base,top;
 int w,h;
 float d;
 vector<Seen> cells;
 size_t spans=0,consulted=0;
 Floor(Pos a,Pos b,float p):base(a),top(b),d(p){
  w=lround((b[0]-a[0])/d);h=lround((b[1]-a[1])/d);cells.resize(w*h);
 }
 // Clip a triangle against a column. Even an edge-on panel, a rail or
 // a 5 mm sheet of glass blocks a crossing. Do not project onto the
 // floor and guess the height from the object's whole bounding box.
 struct Poly{
  Pos v[10];int n;
  void cut(const Poly& src,int axis,float at,int side){
   n=0;if(src.n==0)return;
   Pos last=src.v[src.n-1];float v0=(last[axis]-at)*side;
   for(int j=0;j<src.n;j++){
    Pos a=src.v[j];float v1=(a[axis]-at)*side;
    if((v0<0)!=(v1<0)){
     float k=v0/(v0-v1);
     v[n++]={mixv(last[0],a[0],k),mixv(last[1],a[1],k),mixv(last[2],a[2],k)};
    }
    if(v1>=0)v[n++]=a;
    last=a;v0=v1;
   }
  }
 };
 void insert(int x,int y,float a,float b,float z,bool flat){
  Seen &cell=cells[y*w+x];spans++;
  mm lo=(mm)floorf(clamp(a*1000,-30000.f,30000.f)),hi=(mm)ceilf(clamp(b*1000,-30000.f,30000.f));
  if(flat&&z>=base[2]&&z<top[2]-clearance*.001f){
   mm v=(mm)lround(z*1000);
   if(cell.flat.empty()||cell.flat.back()!=v)cell.flat.push_back(v);
  }
  auto &rows=cell.slabs;
  for(auto &e:rows)if(lo<=e.top+3&&hi>=e.bottom-3){
    e.bottom=min(e.bottom,lo);e.top=max(e.top,hi);return;
  }
  rows.push_back({lo,hi});
 }
 void triangle(Pos p,Pos q,Pos r){
  float low=min({p[2],q[2],r[2]}),high=max({p[2],q[2],r[2]});
  if(high<base[2]||low>top[2])return;
  for(int i=0;i<2;i++){
   if(min({p[i],q[i],r[i]})>top[i]||max({p[i],q[i],r[i]})<base[i])return;
   for(auto v:{&p,&q,&r})(*v)[i]=((*v)[i]-base[i])/d;
  }
  Pos a=sub(q,p),b=sub(r,p),n=cross(a,b);
  bool floor=fabs(n[2])>.0001f&&n[2]*n[2]*d*d>=1.74f*(n[0]*n[0]+n[1]*n[1]);
  float inv=floor?1.f/n[2]:0.f;consulted++;
  const int y0=max(0,int(floorf(min({p[1],q[1],r[1]})))),y1=min(h-1,int(floorf(max({p[1],q[1],r[1]}))));
  Poly tri{{p,q,r},3},s,t,v,z;
  for(int y=y0;y<=y1;y++){
   s.cut(tri,1,y,1);t.cut(s,1,y+1,-1);
   if(!t.n)continue;
   float l=t.v[0][0],u=l;
   for(int i=1;i<t.n;i++){l=min(l,t.v[i][0]);u=max(u,t.v[i][0]);}
   int j0=max(0,int(floorf(l))),j1=min(w-1,int(floorf(u)));
   float py=y+.5f-p[1];
   for(int x=j0;x<=j1;x++){
    float z0=low,z1=high;
    if(high-low>.004f){
     v.cut(t,0,x,1);z.cut(v,0,x+1,-1);if(!z.n)continue;
     z0=z1=z.v[0][2];
     for(int i=1;i<z.n;i++){z0=min(z0,z.v[i][2]);z1=max(z1,z.v[i][2]);}
    }
    if(z1<base[2]||z0>top[2])continue;
    float px=x+.5f-p[0];
    float s0=(px*b[1]-py*b[0])*inv,s1=(py*a[0]-px*a[1])*inv;
    bool hit=floor&&s0>=-1.e-5f&&s1>=-1.e-5f&&s0+s1<=1.00001f;
    insert(x,y,z0,z1,p[2]+s0*a[2]+s1*b[2],hit);
   }
  }
 }

 size_t save(const string& path){
  vector<int> circle;int radius=ceil(width/d);
  // Discretize the circular section. The triangle-to-cell clipping
  // is conservative by up to one diagonal at the step edge.
  for(int x=-radius;x<=radius;x++)for(int y=-radius;y<=radius;y++)
   if(x*x+y*y<=width*width/(d*d))circle.push_back(x+y*w);
  sort(circle.begin(),circle.end(),[&](int a,int b){return abs(a)<abs(b);});
  vector<array<mm,3>> hits;
  size_t viable=0;
  for(int y=radius;y<h-radius;y++)for(int x=radius;x<w-radius;x++){
   int i=y*w+x;auto& list=cells[i].flat;
   sort(list.begin(),list.end(),greater<mm>());int last=32000;
   for(mm z:list){
    if(last-z<gap_mm)continue;
    bool ok=true;viable++;
    for(int d0:circle){
     for(auto s:cells[i+d0].slabs){
      if(s.top>z+gap_mm&&s.bottom<z+clearance){ok=false;break;}
     }
     if(!ok)break;
    }
    if(!ok)continue;
    hits.push_back({mm(x),mm(y),z});last=z;
   }
  }
  ofstream f(path,ios::binary);f.write((char*)hits.data(),hits.size()*sizeof(hits[0]));
  cerr<<w<<"×"<<h<<" tested triangles "<<consulted<<", slabs "<<spans<<", candidates "<<viable<<", clear elevations "<<hits.size()<<"\n";
  if(!f||hits.size()<1500)throw runtime_error("Empty walk");
  cells.clear();cells.shrink_to_fit();return hits.size();
 }
};
// Local irradiance on a separate 3D lattice. The z value is the height
// in the original campus model. Use direct visibility, one diffuse bounce
// and ceiling exposure. This is an approximation for the browser only.
struct Lamp{Pos p,d,col;float power,size,spot;int kind;};
struct Bounce{
 Pos base;float d;int w,h,n,slab,len;
 vector<unsigned char> solid;
 vector<Pos> finish,lit;
 vector<float> dome;
 vector<Lamp> lamps;
 Bounce(Pos a,Pos b,float p):base(a),d(p){
  w=ceil((b[0]-a[0])/p);h=ceil((b[1]-a[1])/p);n=ceil((b[2]-a[2])/p);slab=w*h;len=n*slab;
  solid.resize(len,0);finish.resize(len);lit.resize(len);dome.resize(len);
 }
 int idx(int x,int y,int z)const{return (z*h+y)*w+x;}
 bool range(int x,int y,int z)const{return min({x,y,z})>=0&&x<w&&y<h&&z<n;}
 Pos point(int x,int y,int z)const{return add(base,mul(Pos{x+.5f,y+.5f,z+.5f},d));}
 Pos local(Pos p)const{return mul(sub(p,base),1.f/d);}
 void triangle(Pos p,Pos q,Pos r,Pos tint){
  p=local(p);q=local(q);r=local(r);
  Pos a=sub(q,p),b=sub(r,p),m=cross(a,b);
  int k=fabs(m[0])>fabs(m[1])?0:1;
  if(fabs(m[k])<fabs(m[2]))k=2;
  if(fabs(m[k])<.035f)return;
  int x=(k+1)%3,y=(k+2)%3;
  float inv=1.f/m[k];
  const int lim[]={w,h,n},stride[]={1,w,slab};
  const int x0=max(0,int(floorf(min({p[x],q[x],r[x]})))),x1=min(lim[x]-1,int(floorf(max({p[x],q[x],r[x]}))));
  const int y0=max(0,int(floorf(min({p[y],q[y],r[y]})))),y1=min(lim[y]-1,int(floorf(max({p[y],q[y],r[y]}))));
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
   float px=i+.5f-p[x],py=j+.5f-p[y];
   float f=(px*b[y]-py*b[x])*inv,g=(py*a[x]-px*a[y])*inv;
   if(f<-.0001f||g<-.0001f||f+g>1.0001f)continue;
   int z=int(floorf(p[k]+f*a[k]+g*b[k]));
   if(z>=0&&z<lim[k]){
    int id=i*stride[x]+j*stride[y]+z*stride[k];
    solid[id]=1;finish[id]=tint;
   }
  }
 }
 // Distances in voxel coordinates. Trim the source end so that a
 // luminaire's own reflector does not self-occlude an entire footprint.
 bool visible(Pos a,Pos b,float endpoint)const{
  Pos v=sub(b,a);float mag=max({abs(v[0]),abs(v[1]),abs(v[2])});
  if(mag<2.5f)return true;
  Pos step=mul(v,.85f/mag);float k=(mag-endpoint)/.85f;
  for(int i=1;i<k;i++){
   a=add(a,step);
   if(a[0]<0||a[1]<0||a[2]<0||a[0]>=w||a[1]>=h||a[2]>=n)break;
   if(solid[idx(int(a[0]),int(a[1]),int(a[2]))])return false;
  }
  return true;
 }
 void light(const Lamp& f){
  Pos lp=local(f.p);
  const float rad=clamp(.78f*sqrtf(f.power),2.35f,17.f),r=rad/d;
  if(f.power<.01f)return;
  const float near=clamp(.17f+f.size*.48f,.23f,3.f);
  int x0=max(0,int(lp[0]-r)),x1=min(w-1,int(lp[0]+r));
  int y0=max(0,int(lp[1]-r)),y1=min(h-1,int(lp[1]+r));
  int z0=max(0,int(lp[2]-r)),z1=min(n-1,int(lp[2]+r));
  for(int z=z0;z<=z1;z++)for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   int at=idx(x,y,z);if(solid[at])continue;
   Pos a{x+.5f,y+.5f,z+.5f};Pos v=sub(a,lp);float l=length(v);
   if(l>=r)continue;
   float cosang=dot(v,f.d)/max(.1f,l);
   float angular=f.kind==0?.32f:f.kind==1?max(0.f,cosang):sat((cosang-f.spot)/max(.017f,.23f*(1.f-f.spot)));
   if(angular<.001f)continue;
   float fall=sat((r-l)*3.f/r);
   float e=angular*fall*f.power/(l*l*d*d+near*near);
   if(e<.03f)continue;
   float k=visible(a,lp,min(2.5f,1.5f+.25f*near/d))?1.f:.012f;
   lit[at]=add(lit[at],mul(f.col,min(85.f,e*k)));
  }
 }

 void skylight(){
  // Integrate visibility from thirteen different roof and court angles.
  // A direction shares one recurrence on the grid, so lamps and the
  // upper hemisphere need no per-frame ray tests in WebGL.
  vector<float> ray(len);
  for(int dir=0;dir<13;dir++){
   float a=dir*2.39996323f,dist=(dir%5)*.394f;
   for(int k=n-1;k>=0;k--){
    int dx=int(roundf(k*cosf(a)*dist)-roundf((k+1)*cosf(a)*dist));
    int dy=int(roundf(k*sinf(a)*dist)-roundf((k+1)*sinf(a)*dist));
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     int g=idx(i,j,k);bool out=!range(i+dx,j+dy,k+1);
     float e=out?1.f:ray[idx(i+dx,j+dy,k+1)];
     dome[g]+=e/13.f;
     ray[g]=solid[g]?0:e;
    }
   }
  }
 }
 void solve(int mode){
  skylight();
  for(auto &f:lamps)light(f);
  // Last layer is projected onto the solid voxel's first exposed face.
  // Carry the diffuse colour of that reflector into a short local bounce.
  const float sky=mode==2?0.f:mode==1?36.f:31.f;
  vector<Pos> shine(len),secondary(len);
  int axis[]={-1,1,-w,w,-slab,slab};
  for(int i=0;i<len;i++)lit[i]=add(lit[i],mul({.84f,.925f,1.0f},sky*dome[i]));
  for(int i=slab+w+1;i<len-slab-w-1;i++){
   if(!solid[i])continue;
   Pos c{};int nc=0;
   for(int a:axis)if(!solid[i+a]){c=add(c,lit[i+a]);nc++;}
   if(nc){
    for(int j=0;j<3;j++){
     c[j]/=nc;
     shine[i][j]=c[j]*clamp(.17f+.64f*sqrtf(finish[i][j]),.15f,.88f);
    }
    lit[i]=mul(c,.81f);
   }
  }
  vector<Pos> radial(len);
  for(int a:axis){
   for(int j=0;j<len;j++){
    int i=a>0?j:len-j-1;
    int from=i-a;
    Pos c{};
    if(from>=0&&from<len&&!(abs(a)==1&&i/w!=from/w)&&!(abs(a)==w&&i/slab!=from/slab))c=mul(radial[from],.938f);
    radial[i]=solid[i]?shine[i]:c;
    secondary[i]=add(secondary[i],mul(c,.116f));
   }
  }
  for(int i=0;i<len;i++)lit[i]=add(lit[i],secondary[i]);
  // A tent filter softens grid aliasing and the contacts with light boxes.
  for(int step=0;step<2;step++)for(int a:{1,w,slab}){
   for(int i=0;i<len;i++){
    int j=i-a,l=i+a;
    if(j<0||l>=len||(a==1&&(j/w!=l/w))||(a==w&&(j/slab!=l/slab))){
     radial[i]=lit[i];continue;
    }
    float f=(solid[i]==solid[j])?.245f:.076f,g=(solid[i]==solid[l])?.245f:.076f;
    radial[i]=add(add(mul(lit[i],1.f-f-g),mul(lit[j],f)),mul(lit[l],g));
   }
   radial.swap(lit);
  }
 }
 void save(const string& path){
  ofstream f(path,ios::binary);
  array<int32_t,3> s{w,h,n};f.write((char*)s.data(),12);
  vector<uint8_t> result(len*4);size_t occupied=0;
  for(int i=0;i<len;i++){
   for(int j=0;j<3;j++){
    float k=log2f(1.f+max(0.f,lit[i][j]));
    result[i*4+j]=uint8_t(roundf(sat(k/7.5f)*255));
   }
   result[i*4+3]=uint8_t(roundf(255*sat(dome[i])));occupied+=solid[i]!=0;
  }
  f.write((char*)result.data(),result.size());
  cerr<<w<<"×"<<h<<"×"<<n<<" light field, "<<occupied<<" occluders, "<<lamps.size()<<" emitters.\n";
  if(!f||occupied<100||lamps.empty())throw runtime_error("Irradiance field");
 }
};
void mustread(void* y,size_t m){if(fread(y,1,m,stdin)!=m)throw runtime_error("Truncated input");}
float scalar(){float x;mustread(&x,4);return x;}
int integer(){int32_t x;mustread(&x,4);return x;}
Pos triplet(){Pos x;mustread(x.data(),12);return x;}
int main(int argc,char** argv){
 if(argc!=3)return 7;
 Pos lower=triplet(),upper=triplet();int mode=integer();
 Floor floor(lower,upper,scalar());
 Pos low=triplet(),high=triplet();
 Bounce bounce(low,high,scalar());
 int count=integer();
 for(int j=0;j<count;j++){
  Lamp f={triplet(),triplet(),triplet(),scalar(),scalar(),scalar(),integer()};
  bounce.lamps.push_back(f);
 }
 using Transform=array<float,12>;
 size_t t=0;
 while(true){
  int n=integer();if(!n)break;int m=integer(),rep=integer(),glass=integer();Pos tint=triplet();
  if(n<3||m<1||rep<1||n>2000000||m>4000000||rep>200000)throw runtime_error("Mesh dimensions");
  vector<Pos> p(n);vector<array<uint32_t,3>> indices(m);vector<Transform> tr(rep);
  mustread(p.data(),n*12);mustread(indices.data(),m*12);mustread(tr.data(),rep*48);
  vector<Pos> v(n);t+=size_t(m)*rep;
  for(auto &a:tr){
   for(int i=0;i<n;i++){
    auto &x=p[i];for(int k=0;k<3;k++){
     const float* b=a.data()+k*4;v[i][k]=b[0]*x[0]+b[1]*x[1]+b[2]*x[2]+b[3];
    }
   }
   for(auto ids:indices){
    auto &s=v.at(ids[0]),&q=v.at(ids[1]),&r=v.at(ids[2]);
    floor.triangle(s,q,r);
    if(!glass)bounce.triangle(s,q,r,tint);
   }
  }
 }
 cerr<<"Triangles streamed "<<t<<"\n";
 floor.save(argv[1]);bounce.solve(mode);bounce.save(argv[2]);
}
