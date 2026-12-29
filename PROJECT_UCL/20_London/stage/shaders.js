/* Bloomsbury Theatre. The same vertex pass is used for eye and shadow.
   Everything is lit in linear light. The final pass only uses screen
   neighbours for contact and edge treatment, never for camera movement. */
"use strict";
window.StageLights={
 vertex:`#version 300 es
 precision highp float;
 precision highp int;
 layout(location=0) in vec3 point;
 layout(location=1) in vec3 normal;
 layout(location=2) in uint material;
 layout(location=3) in mat4 place;
 uniform mat4 lens;
 uniform float lift;
 out vec3 P,N;
 flat out uint paint;
 void main(){
  vec4 p=place*vec4(point,1.);p.z+=lift;
  mat3 T=mat3(place);
  mat3 Q=mat3(cross(T[1],T[2]),cross(T[2],T[0]),cross(T[0],T[1]));
  vec3 n=Q*normal;
  N=n*inversesqrt(max(1.e-15,dot(n,n)));
  P=p.xyz;paint=material;
  gl_Position=lens*p;
 }`,
 shade:`#version 300 es
 precision highp float;
 in vec3 P;
 uniform vec4 plane;
 void main(){
  if(P.z>10.83 || dot(plane,vec4(P,1.))<0.)discard;
 }`,
 stage:`#version 300 es
 precision highp float;
 precision highp int;
 precision highp sampler2DShadow;
 precision highp sampler2D;
 in vec3 P,N;
 flat in uint paint;
 layout(location=0) out vec4 color;
 uniform vec3 eye;
 uniform vec4 plane;
 uniform float gain;
 uniform mat4 shadeVP;
 uniform vec3 key;
 uniform sampler2D paints;
 uniform sampler2DShadow shadowMap;
 uniform vec4 positionAndSize[20],dirAndAngle[20],colAndPower[20];
 uniform int lamps;
 uniform vec2 realTime;
 const vec3 rim=vec3(.53,.65,.89);
 const vec3 tungsten=vec3(1.,.731,.426);
 const float PI=3.14159265;
 float sqr(float x){return x*x;}
 vec3 unitVec(vec3 v){return v*inversesqrt(max(dot(v,v),1.e-12));}
 float hash(vec3 p){
  p=fract(p*vec3(.1099,.1197,.1171));p+=dot(p,p.yzx+33.33);
  return fract((p.x+p.y)*p.z);
 }
 float shade(vec3 n){
  vec4 light=shadeVP*vec4(P+n*.008,1.);
  vec3 s=light.xyz*.5+.5;
  if(min(s.x,s.y)<.002||max(s.x,s.y)>.998||s.z>1.||s.z<0.)return .80;
  float vis=0.;
  float bias=.00021+.00046*(1.-max(0.,dot(n,key)));
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)vis+=texture(shadowMap,vec3(s.xy+vec2(i,j)*.00061,s.z-bias));
  return vis/9.;
 }
 vec3 film(vec3 x){
  // Luminance shoulder with modest colour crossover in the highlights.
  x*=gain;
  x=x*(1.83*x+.089)/max(vec3(.001),x*(1.74*x+.47)+.162);
  return sqrt(clamp(x,0.,1.));
 }
 vec3 brdf(vec3 albedo,vec3 specular,float r,vec3 n,vec3 v,vec3 l,float blur){
  float nl=max(0.,dot(n,l));
  if(nl<.0001)return vec3(0.);
  vec3 h=unitVec(v+l);
  float a=max(.006,r*r*r*r+blur);
  float nh=max(.0001,dot(n,h)),nv=max(.001,dot(n,v));
  float D=a/max(.00006,PI*sqr(nh*nh*(a-1.)+1.));
  float visc=.5/max(.001,nl*sqrt(nv*nv*(1.-a)+a)+nv*sqrt(nl*nl*(1.-a)+a));
  float d=1.-clamp(dot(h,v),0.,1.);
  vec3 F=specular+(1.-specular)*d*d*d*d*d;
  return nl*(albedo*(1.-F)/PI+D*visc*F);
 }
 void main(){
  float clip=dot(vec4(P,1.),plane);
  if(clip<0.)discard;
  vec3 V=unitVec(eye-P),n=unitVec(N);
  if(dot(n,n)<.01)n=unitVec(cross(dFdx(P),dFdy(P)));
  if(dot(n,V)<0.)n=-n;
  vec4 base=texelFetch(paints,ivec2(0,int(paint)),0);
  vec4 finish=texelFetch(paints,ivec2(1,int(paint)),0);
  vec3 emit=texelFetch(paints,ivec2(2,int(paint)),0).rgb;
  float r=clamp(finish.x,.13,.97),metal=clamp(finish.y,0.,1.),alpha=base.w;
  float textureScale=max(.01,length(fwidth(P)));
  float grain=hash(floor(P*vec3(78.,53.,89.)))-.5;
  vec3 raw=base.rgb*(1.+grain*.041*r*clamp(.024/textureScale,0.,1.));
  if(finish.z>.5){
   float line=P.y*14.73+.029*sin(P.x*6.2+P.y*25.);
   float fibre=sin(99.*line+2.*sin(P.x*3.2))*max(0.,1.-textureScale*81.);
   raw*=vec3(1.084,1.,.875)*(.99+.035*hash(vec3(floor(line),3.,7.))+.026*fibre);
   r=clamp(r+.025*grain,.1,.98);
  }
  float graze=pow(clamp(1.-dot(n,V),0.,1.),4.);
  vec3 diffuse=raw*(1.-metal),f0=mix(vec3(.037),raw,metal);
  vec3 refl=reflect(-V,n);
  float accessibility=shade(n);
  float stalls=1.-smoothstep(61.,69.8,P.y);
  float bounce=.72+.28*smoothstep(.93,2.03,P.z);
  float ceiling=clamp(n.z*.48+.5,0.,1.);
  vec3 c=diffuse*mix(vec3(.141,.086,.061),vec3(.193,.178,.17),ceiling)*bounce;
  c*=mix(1.,.58+.42*realTime.x,stalls);
  c+=brdf(diffuse,f0,r,n,V,key,.053)*mix(tungsten,rim,.116)*(.43+1.95*accessibility);
  vec3 fill=unitVec(vec3(-.72,.51,.48));
  c+=brdf(diffuse,f0,r,n,V,fill,.12)*rim*.54;
  // Reflections from the high strip lights and the warm house.
  vec3 env=mix(.072*tungsten,.21*rim,smoothstep(-.3,.8,refl.z));
  env+=tungsten*pow(max(0.,dot(refl,key)),mix(120.,7.,r))*1.32;
  env+=rim*pow(max(0.,dot(refl,fill)),mix(75.,5.,r))*.74;
  c+=env*mix(f0,vec3(1.),graze)*(1.-r*.46)*(.51+.49*accessibility);
  for(int i=0;i<20;i++){
   if(i>=lamps)break;
   vec4 pos=positionAndSize[i],beam=dirAndAngle[i],power=colAndPower[i];
   vec3 delta=pos.xyz-P;
   float sq=dot(delta,delta)+.006;
   vec3 L=delta*inversesqrt(sq);
   float ct=dot(-L,beam.xyz);
   if(ct<beam.w||dot(n,L)<=0.)continue;
   float cone=beam.w<-.01?1.:beam.w==0.?ct:smoothstep(beam.w,mix(beam.w,1.,.42),ct);
   float flux=power.w*cone/(sq+pos.w);
   if(flux<.007)continue;
   float fuzz=min(.21,pos.w*.33/sq+.003);
   c+=power.xyz*min(flux,16.)*brdf(diffuse,f0,r,n,V,L,fuzz)*(.78+.22*accessibility);
  }
  c+=finish.w * diffuse * (.18+.45*graze)*tungsten;
  c+=emit;
  float cap=clamp(1.-clip/.016,0.,1.);
  c=mix(c,vec3(1.24,.67,.22),cap*.91);
  // Ground contact with the actual deck and the auditorium floor.
  c*=1.-.13*(1.-max(n.z,0.))*exp(-abs(P.z-realTime.y)*17.);
  if(alpha<.99){
   alpha=clamp(alpha+.30*graze,.045,.92);
   c+=rim*graze*.25;
  }
  color=vec4(film(c),alpha);
 }`,
 screen:`#version 300 es
 precision highp float;
 out vec2 uv;
 void main(){vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=q;gl_Position=vec4(2.*q-1.,0.,1.);}`,
 print:`#version 300 es
 precision highp float;
 precision highp sampler2D;
 in vec2 uv;
 out vec4 result;
 uniform sampler2D printImage;
 uniform sampler2D distanceMap;
 uniform vec2 texel;
 uniform vec3 curveZ;
 float lum(vec3 c){return dot(c,vec3(.27,.65,.08));}
 float depth(vec2 q){
   float z=texture(distanceMap,q).r;
   return curveZ.x/(curveZ.y-curveZ.z*z);
 }
 float occ(vec2 v,float center,float h){
   float x=center-depth(uv+v),y=center-depth(uv-v);
   float a=clamp(x/h-.012,0.,1.)*(1.-smoothstep(.14,1.4,x));
   float b=clamp(y/h-.012,0.,1.)*(1.-smoothstep(.14,1.4,y));
   return (a+b)*clamp(.03+(x+y)/max(.001,abs(x)+abs(y)),0.,1.);
 }
 void main(){
   vec3 c=texture(printImage,uv).rgb;
   vec2 dx=vec2(texel.x,0.),dy=vec2(0.,texel.y);
   vec3 a=texture(printImage,uv+dx).rgb,b=texture(printImage,uv-dx).rgb,d=texture(printImage,uv+dy).rgb,e=texture(printImage,uv-dy).rgb;
   float L=lum(c),h=lum(a),j=lum(b),k=lum(d),q=lum(e);
   float high=max(L,max(max(h,j),max(k,q))),low=min(L,min(min(h,j),min(k,q)));
   if(high-low>max(.052,high*.115)){
    vec2 dir=vec2(q-k,h-j);
    dir/=max(.042,max(abs(dir.x),abs(dir.y)));
    vec2 stepPixel=dir*texel*.66;
    vec3 edge=(texture(printImage,uv+stepPixel).rgb+texture(printImage,uv-stepPixel).rgb)*.5;
    c=mix(c,edge,.64);
   }
   float z=depth(uv);
   if(z<65.){
    float r=clamp(39./max(z,.3),2.8,17.);
    vec2 u=vec2(texel.x,texel.y),v=vec2(-texel.x,texel.y);
    float m=.028+.009*z;
    float a1=occ(dx*r,z,m)+occ(dy*r,z,m)+occ(u*r*.61,z,m)+occ(v*r*.61,z,m);
    float b1=occ(dx*1.77,z,m*.48)+occ(dy*1.77,z,m*.48);
    c*=clamp(1.-a1*.064-b1*.079,.68,1.);
   }
   c*=1.-.22*dot(uv-.5,uv-.5);
   result=vec4(c,1.);
 }`
};

