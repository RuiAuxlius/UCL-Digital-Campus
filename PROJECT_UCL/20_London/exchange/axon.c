/* Orthographic study view directly from the exchange mesh.
 * No renderer, system or user file access. Coordinates are in glTF metres.
 * One Z buffer per layer. Alpha panes use only the closest sheet.
 */
#include <stdint.h>
#include <stdlib.h>
#include <math.h>

typedef struct {float x,y,z;} V;
typedef struct {float r,g,b,a;} RGBA;
typedef struct {float u,v;} UV;
typedef struct {uint8_t r,g,b;} RGB;
static inline float clamp01(float x){return fminf(1.f,fmaxf(0.f,x));}
static inline float min3(float x,float y,float z){return fminf(fminf(x,y),z);}
static inline float max3(float x,float y,float z){return fmaxf(fmaxf(x,y),z);}
static inline float project(const float* M,V p){return M[0]*p.x+M[1]*p.y+M[2]*p.z+M[3];}
static inline int uvaddr(float s,int w){return (int)((s-floorf(s))*w)%w;}

int draw(int w,int h,float* depth,RGBA* image,int count,const float* mats,
         int nv,const V* pos,const UV* uv,int nt,const uint32_t* face,const float* rgba,
         int tw,int th,const RGB* tex,const uint8_t* colours){
    V *screen=malloc(nv*sizeof(V));
    if(!screen)return 1;
    for(int inst=0;inst<count;++inst){
        const float* M=mats+inst*12;
        float minx=1.e9f,miny=1.e9f,maxx=-1.e9f,maxy=-1.e9f;
        for(int i=0;i<nv;i++){
            V p=pos[i];
            float x=project(M,p),y=project(M+4,p);
            screen[i]=(V){x,y,project(M+8,p)};
            minx=fminf(x,minx);miny=fminf(y,miny);
            maxx=fmaxf(x,maxx);maxy=fmaxf(y,maxy);
        }
        if(minx>=w||maxx<0||miny>=h||maxy<0)continue;
        for(int i=0;i<nt;i++){
            int a=face[i*3],b=face[i*3+1],c=face[i*3+2];
            V A=screen[a],B=screen[b],C=screen[c];
            float det=(B.x-A.x)*(C.y-A.y)-(C.x-A.x)*(B.y-A.y);
            if(fabsf(det)<1.e-5f)continue;
            int x0=fmaxf(0.f,ceilf(min3(A.x,B.x,C.x))),x1=fminf(w-1.f,floorf(max3(A.x,B.x,C.x)));
            if(x0>x1)continue;
            int y0=fmaxf(0.f,ceilf(min3(A.y,B.y,C.y))),y1=fminf(h-1.f,floorf(max3(A.y,B.y,C.y)));
            if(y0>y1)continue;
            float ux=B.x-A.x,uy=B.y-A.y,uz=B.z-A.z;
            float vx=C.x-A.x,vy=C.y-A.y,vz=C.z-A.z;
            float nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=det;
            float inv=copysignf(1.f,nz)/sqrtf(nx*nx+ny*ny+nz*nz);
            float sunlight=clamp01((-.50f*nx-.72f*ny+.471f*nz)*inv);
            float bright=.642f+.394f*sunlight;
            for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
                float l=((x-A.x)*vy-(y-A.y)*vx)/det;
                float s=((y-A.y)*ux-(x-A.x)*uy)/det;
                if(l<-.00001f||s<-.00001f||l+s>1.00001f)continue;
                float z=A.z+l*uz+s*vz;
                int k=y*w+x;
                if(z<=depth[k])continue;
                float rr=bright*rgba[0],gg=bright*rgba[1],bb=bright*rgba[2];
                if(tw&&th&&tex&&uv){
                    float u=(1.-l-s)*uv[a].u+l*uv[b].u+s*uv[c].u;
                    float v=(1.-l-s)*uv[a].v+l*uv[b].v+s*uv[c].v;
                    RGB tone=tex[uvaddr(v,th)*tw+uvaddr(u,tw)];
                    rr*=tone.r/255.f;gg*=tone.g/255.f;bb*=tone.b/255.f;
                }
                depth[k]=z;
                float alpha=rgba[3];
                if(colours){
                    const uint8_t *col=colours+4*a;
                    rr*=powf(col[0]/255.f,.45454545f);
                    gg*=powf(col[1]/255.f,.45454545f);
                    bb*=powf(col[2]/255.f,.45454545f);
                    alpha*=col[3]/255.f;
                }
                image[k]=(RGBA){rr,gg,bb,alpha};
            }
        }
    }
    free(screen);
    return 0;
}

static inline uint8_t byteRGB(float x){return (uint8_t)roundf(255.f*clamp01(x));}

void resolve(int w,int h,const float* depth,const RGBA* image,const float* pane,const RGBA* glass,RGB* out){
    int offx[8]={1,-1,0,0,1,-1,1,-1};
    int offy[8]={0,0,1,-1,1,1,-1,-1};
    int rings[4]={1,3,7,14};
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int k=y*w+x;
        RGBA a=(RGBA){.966f,.959f,.938f,1.f};
        if(depth[k]>-1.e9f){
            float cavity=0.f,ink=0.f;
            for(int i=0;i<8;i++){
                float peak=0.f;
                for(int j=0;j<4;j++){
                    int m=x+offx[i]*rings[j],n=y+offy[i]*rings[j];
                    if(m<0||m>=w||n<0||n>=h)continue;
                    float dz=depth[n*w+m]-depth[k];
                    if(j==0&&fabsf(dz)>5.f)ink+=.018f;
                    float steep=dz/rings[j]-.9f;
                    if(steep>0)peak=fmaxf(peak,clamp01(steep*.33f)*clamp01(1.f-dz*.0036f));
                }
                cavity+=peak*.067f;
            }
            a=image[k];
            float shade=1.f-cavity-ink;
            a.r=(a.r*.934f+.075f)*shade;a.g=(a.g*.94f+.073f)*shade;a.b=(a.b*.955f+.069f)*shade;
        }
        if(pane[k]>depth[k]){
            RGBA b=glass[k];float t=b.a;
            a.r=a.r*(1.f-t)+b.r*t;a.g=a.g*(1.f-t)+b.g*t;a.b=a.b*(1.f-t)+b.b*t;
        }
        out[k]=(RGB){byteRGB(a.r),byteRGB(a.g),byteRGB(a.b)};
    }
}

