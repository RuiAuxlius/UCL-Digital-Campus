// Local film finish. All transforms act on already tone-mapped AgX RGB, D65.
// Motion fields serve temporal variance reduction only. There is no synthesized
// footage, stabilization, time remapping or interpolation between animation frames.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include <array>
#include <cstring>
using namespace std;
using Byte=unsigned char;
inline float square(float x){return x*x;}
inline float bound(float x){return max(0.f,min(1.f,x));}
inline float curve(float x){ x=bound(x);return x*x*(3-2*x);}
inline float lin(float a,float b,float f){return a+(b-a)*f;}
struct C {
 float r,g,b;
 C operator+(C x)const{return {r+x.r,g+x.g,b+x.b};}
 C operator-(C x)const{return {r-x.r,g-x.g,b-x.b};}
 C operator*(float k)const{return {r*k,g*k,b*k};}
 float y()const{return .2126f*r+.7152f*g+.0722f*b;}
 float energy()const{return .2126f*r*r+.7152f*g*g+.0722f*b*b;}
};
inline C rgb(const Byte *src){return {float(src[0]),float(src[1]),float(src[2])};}
inline C blend(C a,C b,float u){return a+(b-a)*u;}
inline C neutral(float l){return {l,l,l};}
inline C sample(const Byte *src,float x,float y,int w,int h){
 x=max(0.f,min(w-1.001f,x));y=max(0.f,min(h-1.001f,y));
 int i=int(x),j=int(y);float u=x-i,v=y-j;
 const Byte *c=src+(j*w+i)*3;
 return blend(blend(rgb(c),rgb(c+3),u),blend(rgb(c+w*3),rgb(c+w*3+3),u),v);
}
struct Level{
 int w,h;
 vector<float> p;
 Level(int W,int H):w(W),h(H),p(w*h){}
 float at(int x,int y)const{return p[max(0,min(w-1,x))+max(0,min(h-1,y))*w];}
 float s(float x,float y)const{
  x=max(0.f,min(w-1.001f,x));y=max(0.f,min(h-1.001f,y));
  int i=int(x),j=int(y);float u=x-i,v=y-j;
  auto a=p.data()+j*w+i;
  return lin(lin(a[0],a[1],u),lin(a[w],a[w+1],u),v);
 }
 Level smaller()const{
  Level r(w/2,h/2);
  for(int j=0;j<r.h;j++)for(int i=0;i<r.w;i++){
   int a=i*2+j*w*2;
   r.p[i+j*r.w]=(p[a]+p[a+1]+p[a+w]+p[a+w+1])*.25f;
  }
  return r;
 }
 Level blur(float radius)const{
  Level x(w,h),y(w,h);
  int r=int(2.67f*radius);vector<float> taps;float denom=0;
  for(int i=-r;i<=r;i++){
   float q=expf(-.5f*i*i/(radius*radius));denom+=q;taps.push_back(q);
  }
  for(auto &v:taps)v/=denom;
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   float d=0;for(int k=-r;k<=r;k++)d+=at(i+k,j)*taps[k+r];x.p[i+w*j]=d;
  }
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   float d=0;for(int k=-r;k<=r;k++)d+=x.at(i,j+k)*taps[k+r];y.p[i+w*j]=d;
  }
  return y;
 }
};
struct Pyr{
 vector<Level> image;
 Pyr(int w,int h,const Byte* a){
  if(!a)return;
  image.reserve(4);
  image.emplace_back(w/2,h/2);
  auto &l=image.back();
  for(int y=0;y<h-1;y+=2)for(int x=0;x<w-1;x+=2){
   auto b=a+3*(y*w+x);auto c=b+3*w;
   l.p[(y/2)*l.w+(x/2)]=.25f*(rgb(b)+rgb(b+3)+rgb(c)+rgb(c+3)).y();
  }
  for(int k=1;k<4;k++)image.push_back(image.back().smaller());
 }
};
struct Motion{
 Level x,y;
 Motion(int w=2,int h=2):x(w,h),y(w,h){}
};
constexpr int CSTEP=6;
float score(const Level& a,const Level& b,int x,int y,int u,int v){
 u+=x;v+=y;
 x=max(3,min(a.w-4,x));y=max(3,min(a.h-4,y));
 u=max(3,min(a.w-4,u));v=max(3,min(a.h-4,v));
 float sum=0;
 for(int j=-3;j<=3;j++){
  const float *p=a.p.data()+(y+j)*a.w+x,*q=b.p.data()+(v+j)*a.w+u;
  for(int i=-3;i<=3;i++)sum+=min(32.f,abs(p[i]-q[i]));
 }
 return sum;
}
Motion flow(const Pyr& an,const Pyr& bn){
 Motion old;
 if(bn.image.empty())return old;
 // Coarse-to-fine robust registration on overlapping lightness patches.
 for(int k=3;k>=0;k--){
  const Level &a=an.image[k],&b=bn.image[k];
  int w=max(2,(a.w+CSTEP-1)/CSTEP),h=max(2,(a.h+CSTEP-1)/CSTEP);
  Motion cur(w,h);
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   float u=(i-.5f)*.5f,v=(j-.5f)*.5f;
   float ex=old.x.s(u,v)*2.f,ey=old.y.s(u,v)*2.f;
   int x=min(i*CSTEP+CSTEP/2,a.w-4),y=min(j*CSTEP+CSTEP/2,a.h-4);
   int dx=int(roundf(ex)),dy=int(roundf(ey));
   int r=k<3?2:3;
   float best=1e20f,bx=0.f,by=0.f;
   for(int yy=-r;yy<=r;yy++)for(int xx=-r;xx<=r;xx++){
    int nx=dx+xx,ny=dy+yy;
    float s=score(a,b,x,y,nx,ny)+3.8f*(square(nx-ex)+square(ny-ey));
    if(s<best){best=s;bx=nx;by=ny;}
   }
   // A regularised first order subpixel update. Keep the previous estimate
   // where neither direction is constrained by structure e.g. a grey sky.
   float xx=65,xy=0.,yy=65,xt=65*(ex-bx),yt=65*(ey-by);
   for(int l=-2;l<=2;l++)for(int m=-2;m<=2;m++){
    int ax=x+m,ay=y+l,qx=ax+int(bx),qy=ay+int(by);
    float gx=(b.at(qx+1,qy)-b.at(qx-1,qy)+a.at(ax+1,ay)-a.at(ax-1,ay))*.25f;
    float gy=(b.at(qx,qy+1)-b.at(qx,qy-1)+a.at(ax,ay+1)-a.at(ax,ay-1))*.25f;
    float diff=a.at(ax,ay)-b.at(qx,qy);
    float f=1.f/(1.f+.0025f*diff*diff);
    xx+=f*gx*gx;xy+=f*gx*gy;yy+=f*gy*gy;
    xt+=f*gx*diff;yt+=f*gy*diff;
   }
   const float det=max(1.f,xx*yy-xy*xy);
   cur.x.p[j*w+i]=bx+clamp((xt*yy-yt*xy)/det,-.71f,.71f);
   cur.y.p[j*w+i]=by+clamp((yt*xx-xt*xy)/det,-.71f,.71f);
  }
  old=std::move(cur);
 }
 return old;
}
inline C gather(const Byte *src,const Motion &f,int x,int y,int w,int h){
 if(!src)return {0,0,0};
 constexpr float c=.5f/CSTEP;
 float u=c*x-.5f,v=c*y-.5f;
 return sample(src,x+2.f*f.x.s(u,v),y+2.f*f.y.s(u,v),w,h);
}
inline float confidence(C e,float variance){
 float v=.55f*e.energy()+.45f*e.y()*e.y();
 return 1.f/(1.f+square(v/variance));
}
inline C steady(C a,C b,C c,float strength,bool left,bool right){
 C l=a-b,r=c-b;
 float sig=57.f+69.f*strength;
 float u=left?confidence(l,sig):0.f,v=right?confidence(r,sig):0.f;
 // Do not mistake motion of an occluding edge for noise. If the current
 // pixel is supported by neither neighbour the central weight dominates.
 float cap=left&&right?.45f+.55f*confidence(c-a,2.81f*sig):.68f;
 u*=cap*strength;v*=cap*strength;
 return b+(l*u+r*v)*(1.f/(1.f+u+v));
}
struct Film {
 float temporal,sat,contrast,lift,exposure,amber,cyan,silver,halation,glow,corner,grain,detail,fade,letters;
};
inline uint32_t hashU(uint32_t x){
 x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;return x^(x>>16);
}
inline float noise(uint32_t x){
 auto h=hashU(x);return (float(h&255)+float((h>>8)&255)+float((h>>16)&255)+float(h>>24)-510.f)*.006767f;
}
inline C finish(C v,const Film &s,float falloff,float scatter,float glow,float sharpen,float grain){
 // The inherited AgX shoulder is already compressed. Only bend the middle
 // values and keep the highlights in range for SDR delivery.
 float y=v.y()/255.f;
 float shadow=1.f-curve((y-.09f)/.42f),lit=curve((y-.46f)/.417f),middle=y*(1.f-y)*4.f;
 float sat=s.sat*(1.f-.105f*lit);
 float push=255.f*((y-.45f)*middle*s.contrast+s.lift*shadow)+s.exposure*middle;
 C out=neutral(y*255.f+push+sharpen*s.detail)+ (v-neutral(y*255.f))*sat;
 float t=s.amber*(lit+.62f*middle);
 float b=s.cyan*(shadow*.68f+.215f*middle);
 out=out+C{t*1.147f-b,t*.165f+b*.226f,-t*.817f+b*.839f};
 out=out-neutral(lit*s.silver);
 out=out+(C{1,.632f,.401f}*scatter)*s.halation+C{1,.945f,.86f}*glow*s.glow;
 out=out*(1.f-s.corner*falloff)+neutral((.418f+.614f*middle)*s.grain*grain);
 return out;
}
inline Byte encode8(float x){ return (Byte)(clamp(x+.5f,0.f,255.f)); }

extern "C" void develop(int w,int h,const Byte *a,const Byte *b,const Byte *c,Byte *out,const Byte *type,const Byte *under,int frame,const float *param){
 Film s;static_assert(sizeof(s)==15*4);memcpy(&s,param,sizeof(s));
 Pyr centre(w,h,b);Motion back,front;
 if(s.temporal>0.f){
  if(a)back=flow(centre,Pyr(w,h,a));
  if(c)front=flow(centre,Pyr(w,h,c));
 }
 Level src=centre.image[2];
 for(auto &z:src.p){float f=max(0.f,z-149);z=f*f/106.f;}
 Level bloom=src.blur(1.38f),haze=src.blur(5.97f);
 for(int y=0;y<h;y++){
  for(int x=0;x<w;x++){
   int i=y*w+x;
   auto m=b+3*i;
   C cc=rgb(m);
   if(s.temporal>0.f)cc=steady(gather(a,back,x,y,w,h),cc,gather(c,front,x,y,w,h),s.temporal,a,c);
   float high=0.f;
   if(x>0&&x<w-1&&y>0&&y<h-1){
    float near=(rgb(m-3)+rgb(m+3)+rgb(m-w*3)+rgb(m+w*3)).y()*.25f;
    high=clamp(cc.y()-near,-12.f,12.f);
   }
   float rad=square((x+.5f-w*.5f)*2.f/w)+square((y+.5f-h*.5f)*1.64f/h);
   float g=noise(frame*270751u+uint32_t(i));
   float qx=(x+.5f)*.125f-.5f,qy=(y+.5f)*.125f-.5f;
   C color=finish(cc,s,rad*rad,bloom.s(qx,qy),haze.s(qx,qy),high,g)*s.fade;
   if(type&&under){
    color=color*(1.f-s.letters*float(under[i])/255.f);
    color=blend(color,{249.f,243.f,225.f},s.letters*float(type[i])/255.f);
   }
   out[i*3]=encode8(color.r);out[i*3+1]=encode8(color.g);out[i*3+2]=encode8(color.b);
  }
 }
}

