// Project UCL, export of a metric surface height field from Blender source triangles.
// No smoothing or dilation here. Keep the exposed upper surface on each vertical ray.
#include <algorithm>
#include <cstdint>
#include <cmath>
using namespace std;
struct P {float x,y,z;};
struct Cell {float roof,base;uint32_t material,id;};
extern "C" int64_t shade(int w,int h,float ox,float oy,float dx,
    Cell* p,const P *pos,int ntri,const int *idx,int mat,int obj){
  int64_t covered=0;
  for(int t=0;t<ntri;t++){
    P a=pos[idx[3*t]],b=pos[idx[3*t+1]],c=pos[idx[3*t+2]];
    float xmin=min({a.x,b.x,c.x}),xmax=max({a.x,b.x,c.x}),ymin=min({a.y,b.y,c.y}),ymax=max({a.y,b.y,c.y});
    if(xmin>ox+dx*w || xmax<ox || ymin>oy+dx*h || ymax<oy || max({a.z,b.z,c.z})<-.35f)continue;
    int i0=max(0,(int)ceilf((xmin-ox)/dx-.50001f)),i1=min(w-1,(int)floorf((xmax-ox)/dx-.49999f));
    int j0=max(0,(int)ceilf((ymin-oy)/dx-.50001f)),j1=min(h-1,(int)floorf((ymax-oy)/dx-.49999f));
    if(i1<i0 || j1<j0)continue;
    float ex=b.x-a.x,ey=b.y-a.y,fx=c.x-a.x,fy=c.y-a.y;
    float det=ex*fy-ey*fx;
    if(fabsf(det)<1e-8)continue;
    float aa=fy/det,ab=-fx/det,ba=-ey/det,bb=ex/det;
    for(int j=j0;j<=j1;j++){
      float v=oy+dx*(j+.5f)-a.y;
      for(int i=i0;i<=i1;i++){
        float u=ox+dx*(i+.5f)-a.x;
        float l=aa*u+ab*v,m=ba*u+bb*v;
        if(l<-.00003f || m<-.00003f || l+m>1.00003f)continue;
        Cell &q=p[j*w+i];float z=a.z+(b.z-a.z)*l+(c.z-a.z)*m;
        if(!isfinite(z))continue;
        if(z>q.roof){q.roof=z;q.material=(uint32_t)mat;q.id=(uint32_t)obj;}
        if(z>.2f)q.base=min(q.base,z);
        covered++;
      }
    }
  }
  return covered;
}

