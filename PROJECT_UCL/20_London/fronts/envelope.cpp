// Read the outer shell of the installed scene in its original coordinate system.
// Select a rectangular street study with no writes to the viewer binary.
// Local +x follows the facade, +y goes inwards, z is the shared vertical datum.
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <cstdlib>
#include <algorithm>
#include <stdexcept>
using namespace std;
struct H{char key[8];uint32_t count,pad;};
struct M{uint32_t nv,ni,no,flags;float rgba[4];};
struct V{float x,y,z;};
struct Pt{float x,y,z,n;};
struct Mat{float m[16];};
struct Mark{V p[3];float rgba[4];uint32_t packet;};
static_assert(sizeof(H)==16&&sizeof(M)==32&&sizeof(Mark)==56);
template<class T> void readBin(T* p,unsigned n,FILE* f){
 if(fread(p,sizeof(T),n,f)!=n)throw runtime_error("Short read");
}
int main(int argc,char**argv){
 if(argc!=13){fprintf(stderr,"envelope scene.ucl path x0 y0 x1 y1 l r ymin ymax zmin zmax\n");return 3;}
 FILE* in=fopen(argv[1],"rb"); FILE* out=fopen(argv[2],"wb");if(!in||!out)return 2;
 double x0=atof(argv[3]),y0=atof(argv[4]),dx=atof(argv[5])-x0,dy=atof(argv[6])-y0,d=hypot(dx,dy);
 double c=dx/d,s=dy/d;
 float lo[3],hi[3];
 for(int i=0;i<3;i++){lo[i]=float(atof(argv[7+2*i]));hi[i]=float(atof(argv[8+2*i]));}
 H h;readBin(&h,1,in);if(memcmp(h.key,"UCL444V1",8))return 5;
 vector<Pt> v;vector<V> w;vector<Mat> b;vector<uint32_t> f;uint64_t seen=0,n=0;
 for(uint32_t g=0;g<h.count;g++){
  M a;readBin(&a,1,in);if(a.ni%3||!a.nv||!a.no)return 7;
  size_t size=16ul*a.nv+64ul*a.no+4ul*a.ni,pad=(-size)&15;
  v.resize(a.nv);b.resize(a.no);f.resize(a.ni);w.resize(a.nv);
  readBin(v.data(),a.nv,in);readBin(b.data(),a.no,in);readBin(f.data(),a.ni,in);fseek(in,pad,SEEK_CUR);
  for(auto &mat:b){
   seen+=a.ni/3;
   float *m=mat.m;uint32_t outside=63;
   for(uint32_t i=0;i<a.nv;i++){
    auto t=v[i];
    double x=m[0]*t.x+m[4]*t.y+m[8]*t.z+m[12]-x0;
    double y=m[1]*t.x+m[5]*t.y+m[9]*t.z+m[13]-y0;
    float z=m[2]*t.x+m[6]*t.y+m[10]*t.z+m[14];
    w[i]={float(c*x+s*y),float(-s*x+c*y),z};auto p=w[i];
    outside&=((p.x<lo[0])|((p.x>hi[0])<<1)|((p.y<lo[1])<<2)|((p.y>hi[1])<<3)|((p.z<lo[2])<<4)|((p.z>hi[2])<<5));
   }
   if(outside)continue;
   for(unsigned j=0;j<a.ni;j+=3){
    auto pa=w.at(f[j]),pb=w.at(f[j+1]),pc=w.at(f[j+2]);
    if(max({pa.x,pb.x,pc.x})<lo[0]||min({pa.x,pb.x,pc.x})>hi[0]||
       max({pa.y,pb.y,pc.y})<lo[1]||min({pa.y,pb.y,pc.y})>hi[1]||
       max({pa.z,pb.z,pc.z})<lo[2]||min({pa.z,pb.z,pc.z})>hi[2])continue;
    Mark t;t.p[0]=pa;t.p[1]=pb;t.p[2]=pc;memcpy(t.rgba,a.rgba,16);t.packet=g;
    if(fwrite(&t,sizeof(t),1,out)!=1)return 8;n++;
   }
  }
 }
 fclose(in);fclose(out);
 printf("%llu of %llu triangles in %u packets. Facade span %.5f m.\n",(unsigned long long)n,(unsigned long long)seen,h.count,d);
}
