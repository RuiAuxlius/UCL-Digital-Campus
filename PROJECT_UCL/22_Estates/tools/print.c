/* A small, orthographic, single-threaded CPU proof renderer for the exterior plates.
 * It reads the same triangle streams used to encode the individual GLB primitives.
 * No application, GPU, IO frameworks or window system. Little-endian input.
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#define PI 3.14159265358979323846f
typedef struct{float x,y,z;} V;
typedef struct{V p[3];uint32_t color;} Face;
typedef struct{V u,v,w;float k,x0,y0;} Project;
typedef struct{float d;uint32_t color;V n;} Cell;
static V v(float x,float y,float z){return (V){x,y,z};}
static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static V unit(V a){return mul(a,1.f/fmaxf(sqrtf(dot(a,a)),.00000001f));}
static float clamp(float x,float a,float b){return fminf(b,fmaxf(x,a));}
static Project orientation(float a,float e){
    a*=PI/180;e*=PI/180;
    V u=v(-cosf(a),sinf(a),0),w=v(sinf(a)*cosf(e),cosf(a)*cosf(e),sinf(e));
    return (Project){u,cross(w,u),w,1,0,0};
}
static V pr(Project P,V x){return v(P.k*dot(x,P.u)+P.x0,P.y0-P.k*dot(x,P.v),P.k*dot(x,P.w));}
static V inv(Project P,float x,float y,float z){return mul(add(add(mul(P.u,x-P.x0),mul(P.v,P.y0-y)),mul(P.w,z)),1/P.k);}
static Face *s;static size_t n;static int W,H,L;static Cell *cells;static float *sun;
static float area(V a,V b){return a.x*b.y-a.y*b.x;}
static Project fit(Project p,int w,int h,float margin){
    float l=1e8,r=-1e8,t=l,b=r;
    for(size_t i=0;i<n;i++)for(int j=0;j<3;j++){
        V q=pr(p,s[i].p[j]);l=fminf(l,q.x);r=fmaxf(r,q.x);t=fminf(t,q.y);b=fmaxf(b,q.y);
    }
    p.k=margin*fminf(w/(r-l),h/(b-t));p.x0=w*.5f-p.k*.5f*(l+r);p.y0=h*.5f-p.k*.5f*(t+b);
    return p;
}
static void draw(Project p,Face q,int shadow){
    V a=pr(p,q.p[0]),b=pr(p,q.p[1]),c=pr(p,q.p[2]);
    int left=fmaxf(0,ceilf(fminf(a.x,fminf(b.x,c.x)))),right=fminf((shadow?L:W)-1,floorf(fmaxf(a.x,fmaxf(b.x,c.x))));
    int top=fmaxf(0,ceilf(fminf(a.y,fminf(b.y,c.y)))),bottom=fminf((shadow?L:H)-1,floorf(fmaxf(a.y,fmaxf(b.y,c.y))));
    if(left>right||top>bottom)return;
    V u=sub(b,a),v0=sub(c,a);
    float det=area(u,v0);if(fabsf(det)<1.e-7)return;
    float k=1.f/det;
    V normal=unit(cross(sub(q.p[1],q.p[0]),sub(q.p[2],q.p[0])));
    if(dot(p.w,normal)<0)normal=mul(normal,-1);
    for(int y=top;y<=bottom;y++)for(int x=left;x<=right;x++){
        V r=v(x-a.x,y-a.y,0);
        float i=area(r,v0)*k,j=area(u,r)*k;
        if(i<-.000001||j<-.000001||i+j>1.000001)continue;
        float z=a.z+u.z*i+v0.z*j;
        if(shadow){if(z>sun[y*L+x])sun[y*L+x]=z;}
        else{Cell *g=&cells[y*W+x];if(z>g->d)*g=(Cell){z,q.color,normal};}
    }
}
static float visibility(Project p,V r,float nd){
    V a=pr(p,r);
    int u=(int)roundf(a.x),v=(int)roundf(a.y);
    if(u<1||u>=L-1||v<1||v>=L-1)return 1;
    int n=0;
    float bias=fmaxf(1.12f,(1.f-fabsf(nd))*3.f);
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)n+=sun[(v+j)*L+u+i]<a.z+bias;
    return n/9.f;
}
static const int8_t kernel[][2]={{1,1},{-2,1},{0,-2},{3,-1},{-3,-3},{-1,5},{6,2},{2,-6},{-7,2},{-5,-7},{5,7},{11,1},{1,-11},{-11,8},{9,-13},{-16,-3},{5,18},{20,8},{-7,-22},{-22,11},{22,-19},{-9,30}};
static float ambient(int x,int y,float d,V normal){
    float ao=0,ss=0;
    for(size_t j=0;j<sizeof kernel/sizeof *kernel;j++){
        int i=x+kernel[j][0],k=y+kernel[j][1];if(i<0||k<0||i>=W||k>=H)continue;
        float z=cells[k*W+i].d;
        V r=v(i-x,y-k,z-d);float a=dot(r,r);
        if(a>4100)continue;
        float w=1/(1+a*.003f);
        ao+=w*fmaxf(0,dot(normal,r)/sqrtf(a)-.054f);ss+=w;
    }
    return 1-clamp(ao*1.87f/fmaxf(9,ss),0,.43);
}
static uint8_t tone(float f){return (uint8_t)clamp(f+.5f,0,255);}
int main(int argc,char **argv){
    if(argc<6||argc>7){fprintf(stderr,"print input.tri width height bearing elevation > rgb\n");return 1;}
    FILE *fp=fopen(argv[1],"rb");assert(fp);W=atoi(argv[2]);H=atoi(argv[3]);
    assert(W>0&&H>0&&W*H<=3800000);
    float a=atof(argv[4]),e=atof(argv[5]);assert(e>=5&&e<89);
    uint32_t m,col;
    size_t capacity=0;
    V origin={0};float base=1e9;
    while(fread(&m,4,1,fp)){
        assert(fread(&col,4,1,fp)==1 && m<300000 && m+n<800000);
        if(n+m>capacity){
            capacity=(n+m+4095)&~(size_t)4095;
            s=realloc(s,capacity*sizeof *s);assert(s);
        }
        for(size_t i=0;i<m;i++){
            assert(fread(s[n].p,sizeof(V),3,fp)==3);
            if(!n)origin=s[n].p[0];
            for(int j=0;j<3;j++){
                V q=sub(s[n].p[j],origin);base=fminf(base,q.z);s[n].p[j]=q;
            }
            s[n++].color=col;
        }
    }
    assert(n>0);
    fclose(fp);
    L=(int)(1.33f*W);
    sun=malloc(L*L*sizeof *sun);cells=calloc(W*H,sizeof *cells);assert(sun&&cells);
    for(int i=0;i<L*L;i++)sun[i]=-1.e8f;
    for(int i=0;i<W*H;i++)cells[i].d=-1.e8f;
    Project light=fit(orientation(a+(argc==7?atof(argv[6]):58.f),48),L,L,.942f),camera=fit(orientation(a,e),W,H,.831f);
    for(int sh=1;sh>=0;sh--)for(size_t i=0;i<n;i++)draw(sh?light:camera,s[i],sh);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        Cell *g=&cells[y*W+x];
        float z=((base-(camera.y0-y)*camera.v.z/camera.k)*camera.k)/camera.w.z;
        if(z>g->d)*g=(Cell){z,0,v(0,0,1)};
    }
    uint8_t *row=malloc(3*W);
    for(int y=0;y<H;y++){
        for(int x=0;x<W;x++){
            Cell g=cells[y*W+x];
            V r=inv(camera,x,y,g.d);
            float nd=dot(g.n,light.w);
            float sunlit=visibility(light,r,nd);
            float ao=ambient(x,y,g.d,v(dot(g.n,camera.u),dot(g.n,camera.v),dot(g.n,camera.w)));
            V c;
            if(!g.color){
                float ox=(x-W*.5f)/W,oy=(y-H*.5f)/H;
                float grad=clamp(1.09f-ox*ox*1.77f-oy*oy*2.77f,0,1);
                float t=grad*(1-sunlit);
                c=v(242-t*47,239-t*43,231-t*32);
            }else{
                float flat=fmaxf(.04,g.n.z*.15f+.115f);
                float key=.65f*sunlit*fmaxf(0,nd);
                float hue=(g.color&255)/255.0f-(g.color>>16)/255.0f;
                float spec=clamp(2.4f*hue,0,.63f);
                c=v((g.color>>16)*(.55f+flat+key)+5+spec*10,((g.color>>8)&255)*(.59f+flat+key*.90f)+4+spec*13,(g.color&255)*(.69f+flat+key*.76f)+2+spec*14);
            }
            row[3*x]=tone(c.x*ao);row[3*x+1]=tone(c.y*ao);row[3*x+2]=tone(c.z*ao);
        }
        fwrite(row,3,W,stdout);
    }
    return 0;
}

