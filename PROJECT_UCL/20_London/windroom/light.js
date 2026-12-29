// Deferred renderer. Fixed model buffers, a separate depth map for sunshine
// and a 16-bit probe address in a second colour attachment. No baked camera frames.
const glHead='#version 300 es\nprecision highp float;precision highp int;\n'
const modelVertex=glHead+`
layout(location=0)in ivec4 item;
uniform mat4 P;
out vec3 xyz;
out vec3 rgb;
void main(){
 xyz=vec3(item.xyz)/256.;
 uint c=uint(item.w)&65535u;
 rgb=vec3((c>>11u)&31u,(c>>5u)&63u,c&31u)/vec3(31.,63.,31.);
 gl_Position=P*vec4(xyz,1.);
}`
const trim=`
in vec3 xyz;
bool outside(){return abs(xyz.x)>58.95||xyz.y>44.9||xyz.y< -79.45||xyz.z<-.30;}
`
const modelFragment=glHead+trim+`
in vec3 rgb;
uniform vec3 eye;
uniform int finish;
uniform highp usampler3D facade;
uniform highp sampler2D survey;
layout(location=0)out vec4 paint;
layout(location=1)out vec4 plate;
void main(){
 vec3 c=cross(dFdx(xyz),dFdy(xyz));
 vec3 n=c*inversesqrt(max(dot(c,c),1.e-19));
 if(dot(n,eye)<0.)n=-n;
 if(outside())discard;
 ivec2 ix=ivec2(floor(xyz.xy+vec2(60.,96.)));
 int h=ix.y*120+ix.x;
 float z=texelFetch(survey,ivec2(h%256,h/256),0).r;
 int id=0;
 if(abs(n.z)>.58&&abs(xyz.z-z)<1.5)id=h+1;
 else{
  ivec3 w=ivec3(floor((xyz+vec3(60.,96.,0.))/1.5));
  if(w.z>=0&&w.z<24)id=int(texelFetch(facade,w,0).r);
 }
 paint=vec4(n*.5+.5,clamp(dot(rgb,vec3(.24,.6,.16)),0.,1.));
 if(finish==1)id=65535;
 else if(finish==2)id=65534;
 else if(finish==3)id=65533;
 float t=rgb.r-rgb.b;
 plate=vec4(float(id%256)/255.,float(id/256)/255.,t*.5+.5,.5+rgb.g-.5*(rgb.r+rgb.b));
}`
const depthFragment=glHead+trim+`void main(){if(outside())discard;}`
const screenVertex=glHead+`
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}`
const ramp=`
vec3 heat(float t){
 vec3 a=mix(vec3(.29,.4,.79),vec3(.16,.71,.72),smoothstep(-.1,.315,t));
 a=mix(a,vec3(.95,.91,.619),smoothstep(.225,.565,t));
 a=mix(a,vec3(.957,.488,.225),smoothstep(.51,.8,t));
 return mix(a,vec3(.74,.126,.214),smoothstep(.72,1.,t));
}
vec3 speed(float t){
 vec3 a=mix(vec3(.175,.485,.858),vec3(.19,.911,.878),smoothstep(0.,.29,t));
 a=mix(a,vec3(.972,.955,.755),smoothstep(.22,.63,t));
 return mix(a,vec3(1.,.56,.145),smoothstep(.59,1.,t));
}
vec3 solar(float t){
 vec3 a=mix(vec3(.12,.235,.344),vec3(.746,.332,.276),smoothstep(0.,.415,t));
 a=mix(a,vec3(.985,.633,.24),smoothstep(.385,.78,t));
 return mix(a,vec3(1.,.96,.75),smoothstep(.7,1.,t));
}
vec3 crossWall(float t){
 vec3 a=mix(vec3(.094,.517,.819),vec3(.88,.9,.83),smoothstep(-.1,.50,t));
 return mix(a,vec3(.855,.262,.151),smoothstep(.46,1.,t));
}`
const composite=glHead+ramp+`
in vec2 uv;
uniform highp sampler2D paint;
uniform highp sampler2D plate;
uniform highp sampler2D depth;
uniform highp sampler2D field;
uniform highp sampler2D cascade;
uniform mat4 back;
uniform mat4 lamp;
uniform vec3 sunlight;
uniform float beam;
uniform float cloud;
uniform int mode;
out vec4 outColor;
void main(){
 vec2 sz=vec2(textureSize(depth,0));
 float d=texture(depth,uv).r;
 vec4 where=back*vec4(uv*2.-1.,d*2.-1.,1.);
 vec3 world=where.xyz;
 float vignette=smoothstep(.26,.78,length((uv-.5)*vec2(1.,.91)));
 vec3 bg=mix(vec3(.119,.216,.242),vec3(.032,.068,.09),smoothstep(.04,.84,length(uv-vec2(.51,.59))));
 vec4 meta=texture(plate,uv);
 vec4 prop=texture(paint,uv);
 vec3 n=prop.rgb*2.-1.;
 float k=prop.a;
 if(d>=.99999){outColor=vec4(bg,1.);return;}
 vec3 sun=normalize(sunlight);
 float day=smoothstep(-.14,.2,sun.z);
 float contact=0.,outline=0.;
 vec2 r=vec2(.19,.98);
 for(int i=0;i<10;i++){
  float z=texture(depth,uv+(r*(1.28+float(i)*.91))/sz).r;
  float dy=320.*(d-z);
  contact+=smoothstep(.067,.66,dy)*(1.-smoothstep(2.,6.,dy));
  if(i<4)outline+=smoothstep(.5,2.,abs(dy));
  r=mat2(-.736,-.677,.677,-.736)*r;
 }
 float ao=1.-.048*contact;
 vec3 a=vec3(.63+.23*sqrt(k),.7+.21*sqrt(k),.745+.18*sqrt(k));
 float pink=(meta.z-.5)*2.,green=(meta.w-.5)*2.;
 int id=int(round(meta.x*255.)+256.*round(meta.y*255.))-1;
 a=(a+vec3(.318*pink,.28*green,-.06*green-.31*pink))*(.39+.79*sqrt(k));
 if(id==65534){
  a=mix(vec3(.115,.226,.179),vec3(.596,.74,.374),clamp(k*2.94,0.,1.));
  n=normalize(vec3(n.xy,.27)+n*.15);
 }
 if(id==65532)a=vec3(.27,.23,.152);
 if(id==65533){
  float blue=max(k-.36*pink-.60*green,0.);
  a=sqrt(max(vec3(blue+pink,blue+green+.5*pink,blue),vec3(0.))) * 1.172;
 }
 vec3 q=(lamp*vec4(world+n*.069,1.)).xyz*.5+.5;
 float shadow=0.;
 vec2 pixel=1./vec2(textureSize(cascade,0));
 for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
  float ds=texture(cascade,q.xy+vec2(float(x),float(y))*pixel*1.04).r-q.z;
  shadow+=smoothstep(-.00081,.00004,ds+.00039)/9.;
 }
 float incidence=clamp(dot(n,sun),0.,1.);
 float key=incidence*shadow;
 vec3 sunlightColour=mix(vec3(1.,.552,.28),vec3(1.,.919,.704),smoothstep(.04,.55,sun.z));
 float sky=.493+.075*n.y+.159*n.z+.055*cloud+.031*n.x;
 vec3 ambient=mix(vec3(.13,.23,.35),vec3(.79,.9,1.),day);
 vec3 base=a*(sky*ambient+(.045+beam*.75)*sunlightColour*day*key);
 base+=.0045*outline;
 base*=ao;
 base+=vec3(.017,.039,.046);
 if(mode>0&&id>=0&&id<65000){
  vec4 v=texelFetch(field,ivec2(id%256,id/256),0);
  vec3 tint=mode==1?speed(v.x/6.):mode==2?solar(v.y/900.):mode==3?heat((v.z-10.)/40.):crossWall(.5+v.w/24.);
  float ratio=(mode==1&&v.x<-.5)?0.:.87;
  base=mix(base,tint*(.79+.09*n.z+.065*n.y+.09*sqrt(k)+.046*key)*ao,ratio);
 }else if(mode>0){base*=.72;}
 base=mix(base,bg,.041+.49*vignette);
 outColor=vec4(base,1.);
}`
const lineVertex=glHead+`
layout(location=0)in vec4 a;
layout(location=1)in vec4 b;
layout(location=2)in vec2 data;
uniform mat4 P;
uniform vec2 screen;
uniform float pixels;
out vec4 line;
void main(){
 vec4 x=P*vec4(a.xyz,1.),y=P*vec4(b.xyz,1.);
 vec2 tangent=(y.xy-x.xy)*screen;
 vec2 normal=vec2(-tangent.y,tangent.x)/max(.001,length(tangent));
 int i=gl_VertexID%6;
 float end=float(i==1||i==2||i==4);
 float side=(i==0||i==1||i==3)?-1.:1.;
 vec4 p=mix(x,y,end);
 line=vec4(mix(a.w,b.w,end),data,side);
 p.xy+=normal*side*pixels*(1.73+min(.5,data.x*.1))/screen;
 gl_Position=p;
}`
const lineFragment=glHead+ramp+`
in vec4 line;
uniform float time;
uniform int mode;
uniform highp sampler2D depth;
uniform vec2 screen;
out vec4 ink;
void main(){
 float d=texture(depth,gl_FragCoord.xy/screen).r;
 if(d+.000085<gl_FragCoord.z)discard;
 float t=fract(line.x*.47+line.z-time*.83);
 float fade=smoothstep(.0,.8,t)*(1.-smoothstep(.855,1.,t));
 float alpha=.14+.86*fade;
 float edge=1.-smoothstep(.28,.97,abs(line.w));
 vec3 c=mode==0?speed(line.y/6.):vec3(.989,.987,.921);
 ink=vec4(mix(c,vec3(1.),.095),edge*alpha*(mode==0?.95:.747));
}`

