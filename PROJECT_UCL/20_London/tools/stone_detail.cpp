// CPU shape check for the Wilkins order. No lighting or texture cheats in Blender.
// Perspective depth map plus orthographic visibility from a hemisphere of light.
// Every triangle submitted is part of the actual order incl. unseen backs.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
struct vec {
 float x,y,z;
 vec operator+(vec b)const{return {x+b.x,y+b.y,z+b.z};}
 vec operator-(vec b)const{return {x-b.x,y-b.y,z-b.z};}
 vec operator*(float a)const{return {x*a,y*a,z*a};}
 float dot(vec u)const{return x*u.x+y*u.y+z*u.z;}
 vec cross(vec u)const{return {y*u.z-z*u.y,z*u.x-x*u.z,x*u.y-y*u.x};}
 vec unit()const{return *this*(1.f/sqrtf(max(dot(*this),1.e-22f)));}
};
struct Face {int a,b,c;};
static vector<vec> q,normal;static vector<Face> tri;
struct View{
 vec r,u,d,o;
 int w,h;
 float scale,f;
 vector<float> depth;vector<vec> n;
 vector<int> tid;
 View(vec axis,vec center,int width,int height,float span,float focus):d(axis.unit()),o(center),w(width),h(height),scale(width/span),f(focus){
  r=vec{0,0,1}.cross(d).unit();u=d.cross(r);
  depth.assign(w*h,-1e8f);
  if(f>0){n.resize(w*h);tid.assign(w*h,-1);}
 }
 vec proj(vec v)const{
  vec p=v-o;float z=p.dot(d);
  float s=f>0?scale*f/(f-z):scale;
  return {p.dot(r)*s+w*.5f,p.dot(u)*s+h*.5f,f>0?z*f/(f-z):z};
 }
 vec back(int k)const{
  float z=f*depth[k]/(f+depth[k]);
  float s=(f-z)/(scale*f);
  return o+d*z+r*((k%w+.5f-w*.5f)*s)+u*((k/w+.5f-h*.5f)*s);
 }
 void draw(){
  vector<vec> pp;
  pp.reserve(q.size());
  for(auto v:q)pp.push_back(proj(v));
  int id=0;
  for(auto tr:tri){
   id++;
   vec a=pp[tr.a],b=pp[tr.b],c=pp[tr.c];
   if(f>0&&min({a.z,b.z,c.z})<=-f)continue;
   int x1=max(0,int(min({a.x,b.x,c.x}))),x2=min(w-1,int(max({a.x,b.x,c.x})));
   int y1=max(0,int(min({a.y,b.y,c.y}))),y2=min(h-1,int(max({a.y,b.y,c.y})));
   if(x2<x1||y2<y1)continue;
   vec e=b-a,j=c-a;
   float den=e.x*j.y-e.y*j.x;
   if(fabsf(den)<1.e-7)continue;
   float rec=1/den;
   for(int y=y1;y<=y2;++y){
    float dy=y+.5f-a.y;
    for(int x=x1;x<=x2;++x){
     float dx=x+.5f-a.x;
     float i=(dx*j.y-dy*j.x)*rec,k=(dy*e.x-dx*e.y)*rec;
     if(i<0||k<0||i+k>1)continue;
     int z=y*w+x;float dep=a.z+i*e.z+k*j.z;
     if(dep<depth[z])continue;
     depth[z]=dep;
     if(f>0){
      n[z]=(normal[tr.a]*(1.f-i-k)+normal[tr.b]*i+normal[tr.c]*k).unit();
      tid[z]=den>0?id:-id-1;
     }
    }
   }
  }
 }
 float test(vec v)const{
  vec l=proj(v);int x=int(l.x),y=int(l.y);
  if(x<0||y<0||x>=w||y>=h)return 1;
  return depth[x+y*w]<l.z+.00182f;
 }
};
int main(int argc,char** argv){
 if(argc<10)return 2;
 FILE* a=fopen(argv[1],"rb");if(!a)return 3;
 int m,t;fread(&m,4,1,a);fread(&t,4,1,a);
 q.resize(m);normal.resize(m);tri.resize(t);
 fread(q.data(),m*sizeof(vec),1,a);fread(tri.data(),t*sizeof(Face),1,a);
 // Optional linear albedos, one RGB per triangle. Older shape checks have none.
 vector<vec> albedo(t);
 if(int(fread(albedo.data(),sizeof(vec),t,a))!=t)albedo.clear();
 fclose(a);
 for(auto tr:tri){
  vec n=(q[tr.b]-q[tr.a]).cross(q[tr.c]-q[tr.a]);
  n=n.unit();
  for(int v:{tr.a,tr.b,tr.c})normal[v]=normal[v]+n;
 }
 for(auto& v:normal)v=v.unit();
 float yaw=atof(argv[3]),el=atof(argv[4]),focus=atof(argv[5]);
 int w=atoi(argv[6]);float aspect=atof(argv[7]),span=atof(argv[8]),z=atof(argv[9]);int h=lround(w/aspect);
 int samples=argc>10?atoi(argv[10]):10;
 vec o={0,0,z};
 View front({sinf(yaw)*cosf(el),-cosf(yaw)*cosf(el),sinf(el)},o,w,h,span,focus);front.draw();
 vector<float> acc(w*h);
 vector<pair<vec,float>> rays;
 rays.push_back({{-.54,-.63,.49},.51});
 for(int i=0;i<samples;i++){
  float azi=i*2.399963f,k=(2*i+1.f)/samples-1.f;
  float len=sqrtf(max(0.f,1-k*k));
  rays.push_back({{len*cosf(azi),len*sinf(azi),k},(1.93f+.87f*k)/samples});
 }
 for(auto ray:rays){
  View light(ray.first,o,1000,1000,span>2.9f?span*1.53f:2.14f,-1);light.draw();
  for(int k=0;k<w*h;k++)if(front.depth[k]>-99){
   vec n=front.n[k];float v=n.dot(light.d);if(v>0)acc[k]+=v*light.test(front.back(k)+n*(span>2.9f?span*.00118f:.00147f))*ray.second;
  }
 }
 FILE* out=fopen(argv[2],"wb");
 fprintf(out,"P6\n%d %d\n255\n",w,h);unsigned int odd=0,interior=0;
 for(int y=h-1;y>=0;y--)for(int x=0;x<w;x++){
  int k=x+y*w;
  if(front.depth[k]<-99){fputc(54,out);fputc(58,out);fputc(62,out);continue;}
  interior++;
  if(front.tid[k]<-1){odd++;if(argc>11){fputc(255,out);fputc(0,out);fputc(90,out);continue;}}
  float d=.075f+.8f*acc[k];
  float v=min(1.f,powf(d,.465f));
  if(!albedo.empty()){
   int j=front.tid[k];auto c=albedo[j>0?j-1:-j-2];
   for(float channel:{c.x,c.y,c.z})fputc(int(255*min(1.f,powf(channel*d,.454545f))+.5f),out);
  }else{fputc(int(255*v),out);fputc(int(244*v),out);fputc(int(222*v),out);}
 }
 fprintf(stderr,"Reversed pixels %d / %d\n",odd,interior);
 fclose(out);
}

