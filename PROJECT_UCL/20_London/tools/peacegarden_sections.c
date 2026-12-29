/* Exterior/interior inspection plates from the campus mesh. No graphics driver,
   file or network operations. The slab is cut at an explicit world-Z height.
   Fill a 32-level indexed diagram with marked horizontal cuts and perimeters. */
#include <stdint.h>
#include <math.h>
typedef struct {float x,y,z;} V;
typedef struct {int a,b,c;} I;
static V between(V p,V q,float z){
    float t=(z-p.z)/(q.z-p.z);
    return (V){p.x+(q.x-p.x)*t,p.y+(q.y-p.y)*t,z};
}
static int smaller(int x,int y){return x<y?x:y;}
static int larger(int x,int y){return x>y?x:y;}
static float small3(float x,float y,float z){return fminf(x,fminf(y,z));}
static float big3(float x,float y,float z){return fmaxf(x,fmaxf(y,z));}
void section(int count,const V *p,const I *ijk,int w,int h,
             float base,float lower,float cut,float scale,float x0,float y0,
             float *depth,uint8_t *val,int kind){
    for(int j=0;j<count;++j){
        V A=p[ijk[j].a],B=p[ijk[j].b],C=p[ijk[j].c];
        if(big3(A.z,B.z,C.z)<lower||small3(A.z,B.z,C.z)>cut)continue;
        A.x=(A.x-x0)*scale;B.x=(B.x-x0)*scale;C.x=(C.x-x0)*scale;
        A.y=(y0-A.y)*scale;B.y=(y0-B.y)*scale;C.y=(y0-C.y)*scale;
        int x0i=larger(0,(int)floorf(small3(A.x,B.x,C.x)));
        int x1i=smaller(w-1,(int)ceilf(big3(A.x,B.x,C.x)));
        int y0i=larger(0,(int)floorf(small3(A.y,B.y,C.y)));
        int y1i=smaller(h-1,(int)ceilf(big3(A.y,B.y,C.y)));
        if(x1i<x0i||y1i<y0i)continue;
        /* Draw the trace of the cutting plane, including vertical surfaces
           and door leaves which have zero projected area. */
        if(big3(A.z,B.z,C.z)>cut){
            V t[4]={C,A,B,C},q[2];int m=0;
            for(int i=0;i<3;i++){
                if((t[i].z>cut)!=(t[i+1].z>cut))q[m++]=between(t[i],t[i+1],cut);
            }
            if(m==2){
                float dx=q[1].x-q[0].x,dy=q[1].y-q[0].y;
                int n=1+(int)ceilf(fmaxf(fabsf(dx),fabsf(dy)));
                for(int i=0;i<=n;i++){
                    int u=(int)roundf(q[0].x+dx*i/n);
                    int v=(int)roundf(q[0].y+dy*i/n);
                    for(int a=0;a<=1;a++)for(int b=0;b<=1;b++){
                        if(u+a<0||u+a>=w||v+b<0||v+b>=h)continue;
                        int k=(v+b)*w+u+a;
                        depth[k]=cut+.1f;
                        val[k]=kind==2?21:kind==1?15:31;
                    }
                }
            }
        }
        float ux=B.x-A.x,uy=B.y-A.y,uz=B.z-A.z;
        float vx=C.x-A.x,vy=C.y-A.y,vz=C.z-A.z;
        float det=ux*vy-uy*vx;
        if(fabsf(det)<1.e-8f)continue;
        for(int y=y0i;y<=y1i;y++)for(int x=x0i;x<=x1i;x++){
            float i=((x-A.x)*vy-(y-A.y)*vx)/det;
            float s=((y-A.y)*ux-(x-A.x)*uy)/det;
            if(i<-.0001f||s<-.0001f||i+s>1.0001f)continue;
            float z=A.z+i*uz+s*vz;
            int k=y*w+x;
            if(z<lower||z>cut||z<depth[k])continue;
            depth[k]=z;
            int level=larger(0,smaller(7,(int)roundf((z-base)*5.3f)));
            val[k]=kind==2?18+level/2:kind==1?13+level/3:2+level;
        }
    }
}
void ink(int w,int h,float *depth,uint8_t *val){
    for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){
        int k=y*w+x;uint8_t v=val[k];float z=depth[k];
        if(!v||v>=31)continue;
        float low=fminf(fminf(depth[k-1],depth[k+1]),fminf(depth[k+w],depth[k-w]));
        if(z-low>.24f)val[k]=v>17?22:v>12?16:27;
        else if(z-low>.046f)val[k]=v>17?21:v>12?16:24;
        else if(v<12&&depth[k-w-1]-z>.17f)val[k]=v+2;
    }
}
