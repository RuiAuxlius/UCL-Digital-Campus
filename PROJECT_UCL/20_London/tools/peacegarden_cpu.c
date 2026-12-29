/* Single-threaded, local-only checks of triangles emitted by geo.py.
   CC0. No file I/O. Flat-shaded views are for composition, not final renders. */
#include <stddef.h>
#include <stdint.h>
#include <math.h>
typedef struct {float x,y,z;} Vec;
typedef struct {int a,b,c;} Idx;
typedef struct {Vec o,r,u,v; float focal,cx,cy;} Lens;
static float dot(Vec a,Vec b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static Vec add(Vec a,Vec b){return (Vec){a.x+b.x,a.y+b.y,a.z+b.z};}
static Vec sub(Vec a,Vec b){return (Vec){a.x-b.x,a.y-b.y,a.z-b.z};}
static Vec mul(Vec a,float b){return (Vec){a.x*b,a.y*b,a.z*b};}
static Vec cross(Vec a,Vec b){return (Vec){a.y*b.z-b.y*a.z,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static float len2(Vec a){return dot(a,a);}
#define MIN2(a,b) ((a)<(b)?(a):(b))
#define MAX2(a,b) ((a)>(b)?(a):(b))
#define MIN(a,b,c) MIN2(a,MIN2(b,c))
#define MAX(a,b,c) MAX2(a,MAX2(b,c))
static Vec project(Lens f,Vec p){
    Vec q=sub(p,f.o);
    float iz=1.0f/dot(q,f.v);
    return (Vec){f.cx+f.focal*dot(q,f.r)*iz,f.cy-f.focal*dot(q,f.u)*iz,iz};
}
static uint8_t shade(float v){return (uint8_t)fminf(255.f,fmaxf(0,v));}
void draw(int ct,const Vec *p,const Idx *ix,float *depth,uint8_t *image,int w,int h,
          const Lens *cams,int nc,Vec color) {
    Vec sun=(Vec){-.26f,-.49f,.83f};
    for (int k=0;k<ct;k++){
        Vec a=p[ix[k].a],b=p[ix[k].b],c=p[ix[k].c],n=cross(sub(b,a),sub(c,a));
        float ss=len2(n);
        if (ss<1.e-21f) continue;
        n=mul(n,1.f/sqrtf(ss));
        float intensity=.824f+.277f*dot(n,sun)+.046f*n.z;
        Vec col=mul(color,intensity);
        for (int d=0;d<nc;d++){
            Lens l=cams[d];
            // Clip the triangle against the camera's near plane.
            const float near=.026f;
            float za=dot(sub(a,l.o),l.v),zb=dot(sub(b,l.o),l.v),zc=dot(sub(c,l.o),l.v);
            if(za<near && zb<near && zc<near)continue;
            Vec face[4];int count=3;
            if(za<near || zb<near || zc<near){
                Vec src[4]={c,a,b,c};float z[4]={zc,za,zb,zc}; count=0;
                for (int e=0;e<3;e++){
                    if((z[e]>=near)!=(z[e+1]>=near)){
                        float t=(near-z[e])/(z[e+1]-z[e]);
                        face[count++]=add(src[e],mul(sub(src[e+1],src[e]),t));
                    }
                    if(z[e+1]>=near)face[count++]=src[e+1];
                }
            }else{face[0]=a;face[1]=b;face[2]=c;}
            Vec A=project(l,face[0]),B=project(l,face[1]),C;
            for(int f=2;f<count;f++){
            if(f==3)B=C;
            C=project(l,face[f]);
            int x0=MAX2(0,(int)ceilf(MIN(A.x,B.x,C.x)));
            int x1=MIN2(w-1,(int)floorf(MAX(A.x,B.x,C.x)));
            int y0=MAX2(0,(int)ceilf(MIN(A.y,B.y,C.y)));
            int y1=MIN2(h-1,(int)floorf(MAX(A.y,B.y,C.y)));
            if (x1<x0 || y1<y0) continue;
            Vec u=sub(B,A),v=sub(C,A);
            float det=u.x*v.y-u.y*v.x;
            if (fabsf(det)<1.e-8f)continue;
            for (int y=y0;y<=y1;y++){
                for (int x=x0;x<=x1;x++){
                    float m=((x-A.x)*v.y-(y-A.y)*v.x)/det;
                    float t=((y-A.y)*u.x-(x-A.x)*u.y)/det;
                    if (m<-.0001f || t<-.0001f || m+t>1.0001f)continue;
                    float z=A.z+m*u.z+t*v.z;
                    size_t i=((size_t)d*h+y)*w+x;
                    if(z<=depth[i])continue;
                    depth[i]=z;
                    image[3*i]=shade(col.x);
                    image[3*i+1]=shade(col.y);
                    image[3*i+2]=shade(col.z);
                }
            }
            }
        }
    }
}
static float sqseg(Vec q,Vec a,Vec b){
    Vec m=sub(b,a);float t=dot(sub(q,a),m)/(1.e-25f+len2(m));
    if (t<=0.f) return len2(sub(q,a));
    if (t>=1.f) return len2(sub(q,b));
    return len2(sub(q,add(a,mul(m,t))));
}
static float sqtri(Vec q,Vec a,Vec b,Vec c,Vec n,float nn){
    if(dot(n,cross(sub(b,a),sub(q,a)))>=0.f &&
       dot(n,cross(sub(c,b),sub(q,b)))>=0.f &&
       dot(n,cross(sub(a,c),sub(q,c)))>=0.f){
        float d=dot(sub(q,a),n);
        return d*d/nn;
    }
    float ab=sqseg(q,a,b),bc=sqseg(q,b,c),ca=sqseg(q,c,a);
    return MIN(ab,bc,ca);
}
/* one-metre bins, offset by (10,20) metres. */
void test(int n,const Vec *vs,const Idx *ix,int id,const Vec *pts,
          const int *first,const int *next,float *values,int *ids){
    for(int f=0;f<n;f++){
        Vec a=vs[ix[f].a],b=vs[ix[f].b],c=vs[ix[f].c];
        Vec u=sub(b,a),v=sub(c,a),nrm=cross(u,v);float nn=len2(nrm);
        if (nn<1.e-21f)continue;
        float loX=MIN(a.x,b.x,c.x)-.57f,hiX=MAX(a.x,b.x,c.x)+.57f;
        float loY=MIN(a.y,b.y,c.y)-.57f,hiY=MAX(a.y,b.y,c.y)+.57f;
        float loZ=MIN(a.z,b.z,c.z)-.57f,hiZ=MAX(a.z,b.z,c.z)+3.12f;
        int left=MAX2(0,(int)floorf(loX)-10),right=MIN2(47,(int)floorf(hiX)-10);
        int low=MAX2(0,(int)floorf(loY)-20),high=MIN2(47,(int)floorf(hiY)-20);
        for(int y=low;y<=high;y++)for(int x=left;x<=right;x++){
            for(int j=first[48*y+x];j>=0;j=next[j]){
                Vec p=pts[j];
                if(p.x<loX || p.x>hiX || p.y<loY || p.y>hiY || p.z<loZ || p.z>hiZ)continue;
                if(fabsf(nrm.z)>1.e-10f){
                    float dx=p.x-a.x,dy=p.y-a.y;
                    float t=(dx*v.y-dy*v.x)/nrm.z,s=(u.x*dy-u.y*dx)/nrm.z;
                    if(t>=0.f && s>=0.f && t+s<=1.f){
                        float d=p.z-(a.z+t*u.z+s*v.z);
                        if(d>=0.f && d<values[j*4]){
                            values[j*4]=d;ids[j*4]=id;
                        }
                    }
                }
                for(int k=1;k<=3;k++){
                    Vec q=p;
                    q.z-=k==1?0.f:k==2?.59f:1.09f;
                    if (q.z<loZ || q.z>hiZ-2.55f) continue;
                    float d=sqtri(q,a,b,c,nrm,nn);
                    if (d<values[j*4+k]){
                        values[j*4+k]=d;ids[j*4+k]=id;
                    }
                }
            }
        }
    }
}
