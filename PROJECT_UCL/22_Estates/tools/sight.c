/* CPU-only orthographic camera blocking for the native, grouped scenes.
 * Receives a plate once on stdin, then projects candidates at 352 x 264.
 * Counts same-plate occlusion of the primary body at that resolution.
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#define W 352
#define H 264
#define MAX_COUNT 500000
typedef struct {float x,y,z;} V;
typedef struct {int id;V q[3];} T;
typedef struct {V u,v,w,ctr;float scale,depth;} Cam;
static T *tri;
static int n;
static float a[H][W],b[H][W];
static float dot(V u,V v){return u.x*v.x+u.y*v.y+u.z*v.z;}
static V position(Cam p,V q) {
    q.x-=p.ctr.x;q.y-=p.ctr.y;q.z-=p.ctr.z;
    return (V){W*.5f+dot(q,p.u)*p.scale,H*.5f+dot(q,p.v)*p.scale,dot(q,p.w)};
}
static void score(Cam c,int id){
    for(int y=0;y<H;y++)for(int x=0;x<W;x++)a[y][x]=b[y][x]=-1.e8f;
    int clipped=0;
    for(int i=0;i<n;i++){
        T t=tri[i]; V u=position(c,t.q[0]),v=position(c,t.q[1]),w=position(c,t.q[2]);
        float left=fminf(u.x,fminf(v.x,w.x)),right=fmaxf(u.x,fmaxf(v.x,w.x));
        float low=fminf(u.y,fminf(v.y,w.y)),high=fmaxf(u.y,fmaxf(v.y,w.y));
        float near=fmaxf(u.z,fmaxf(v.z,w.z)),far=fminf(u.z,fminf(v.z,w.z));
        if(t.id==id&&(left<0||low<0||right>W||high>H||near>c.depth||far<-c.depth))clipped++;
        if(left>=W||low>=H||high<0||right<0||near<-c.depth||far>c.depth)continue;
        int x0=fmaxf(0,ceilf(left)),x1=fminf(W-1,floorf(right)),y0=fmaxf(0,ceilf(low)),y1=fminf(H-1,floorf(high));
        if(x0>x1||y0>y1)continue;
        float x=v.x-u.x,y=v.y-u.y,p=w.x-u.x,q=w.y-u.y,det=x*q-y*p;
        if(fabsf(det)<.000001f)continue;
        float(*r)[W]=t.id==id?a:b;
        for(int j=y0;j<=y1;j++)for(int k=x0;k<=x1;k++){
            float m=((k-u.x)*q-(j-u.y)*p)/det,s=(x*(j-u.y)-y*(k-u.x))/det;
            if(m<-.00001f||s<-.00001f||m+s>1.00001f)continue;
            float z=u.z+m*(v.z-u.z)+s*(w.z-u.z);
            if(fabsf(z)<c.depth&&z>r[j][k])r[j][k]=z;
        }
    }
    int subject=0,obscured=0,distract=0;
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        if(a[j][i]>-1.e7f){
            subject++;if(b[j][i]>a[j][i]+.001f)obscured++;
        }else if(b[j][i]>-1.e7f)distract++;
    }
    printf("%d %d %d %d\n",subject,obscured,distract,clipped);
    fflush(stdout);
}
int main(void){
    assert(1==fread(&n,sizeof n,1,stdin)&&(n>0&&n<MAX_COUNT));
    tri=malloc(n*sizeof(T));assert(tri&&n==fread(tri,sizeof(T),n,stdin));
    int id;Cam camera;
    while(fread(&id,sizeof id,1,stdin)){
        assert(fread(&camera,sizeof camera,1,stdin));score(camera,id);
    }
    free(tri);return 0;
}
