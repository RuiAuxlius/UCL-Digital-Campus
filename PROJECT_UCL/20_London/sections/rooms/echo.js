'use strict';
// Positive view depth, right-handed Z-up campus coordinates, in metres.
const el=s=>document.getElementById(s), tau=2*Math.PI, rad=Math.PI/180;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t;
const plus=(a,b)=>a.map((v,i)=>v+b[i]),minus=(a,b)=>a.map((v,i)=>v-b[i]);
const scale=(a,s)=>a.map(v=>v*s),mix=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t));
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const norm=a=>scale(a,1/Math.max(1e-7,Math.hypot(...a)));
const degrees=a=>Math.round(a*180/Math.PI);
const glHead='#version 300 es\nprecision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;\n';
const surfaceV=glHead+`
layout(location=5)in vec2 chart;
out vec2 mapUV;
layout(location=0)in ivec4 corner;
layout(location=1)in vec2 facet;
layout(location=2)in vec4 mx;
layout(location=3)in vec4 my;
layout(location=4)in vec4 mz;
uniform vec3 eye,right,up,forward;
uniform vec4 lens;
uniform vec2 shift;
out vec3 wall,axis;
flat out int finish;
void main(){
 vec4 v=vec4(vec3(corner.xyz),1.);
 wall=vec3(dot(mx,v),dot(my,v),dot(mz,v));
 vec3 r=wall-eye;
 float z=dot(r,forward);
 vec2 p=vec2(dot(r,right),dot(r,up))*lens.xy;
 gl_Position=vec4(p-shift*z,lens.z*z-lens.w,z);
 vec3 n=vec3(facet,1.-abs(facet.x)-abs(facet.y));
 if(n.z<0.)n.xy=(1.-abs(n.yx))*mix(vec2(-1.),vec2(1.),step(vec2(0.),n.xy));
 vec3 a=mx.xyz,b=my.xyz,c=mz.xyz;
 axis=normalize(vec3(dot(cross(b,c),n),dot(cross(c,a),n),dot(cross(a,b),n)));
 mapUV=chart;finish=corner.w;
}`;
const surfaceF=glHead+`
precision highp sampler2DArray;
uniform sampler2DArray garments;
in vec2 mapUV;
in vec3 wall,axis;
flat in int finish;
uniform vec3 eye,right,up,forward,bottom,extent;
uniform int scene,glass,coarse;
uniform sampler2D swatches;
uniform sampler3D probes;
layout(location=0) out vec4 pigment;
layout(location=1) out vec4 direction;
uniform int captureMode;
uniform int mirrored;
uniform highp samplerCube nearBox;
uniform highp samplerCube middleBox;
uniform highp samplerCube farBox;
uniform vec3 anchor0,anchor1,anchor2,min0,min1,min2,max0,max1,max2;
vec3 parallax(vec3 p,vec3 r,vec3 centre,vec3 a,vec3 b){
 // Intersect the reflection vector with a local box proxy. Use the
 // direction of that hit from the recorded eye rather than the room axis.
 vec3 station=clamp(p,a+.04,b-.04);
 vec3 farFace=mix(a,b,step(vec3(0.),r));
 vec3 m=abs(farFace-station)/max(abs(r),vec3(.00015));
 vec3 to=station+r*min(m.x,min(m.y,m.z))-centre;
 return normalize(to+r*.28);
}
vec3 lampImage(vec3 p,vec3 r,float rough){
 float m=clamp(-.71+log2(1.+108.*rough*rough),.4,6.4);
 vec3 w;
 if(scene==0){
  float ground=1.-smoothstep(1.,9.,p.z);
  float stair=smoothstep(66.75,78.,p.y);
  w=vec3(stair*ground,1.-ground,(1.-stair)*ground);
 }else if(scene==1){
  float lit=1.-smoothstep(-12.18,-11.36,p.x);
  float room=smoothstep(-7.23,1.97,p.x);
  w=vec3(room*(1.-lit),(1.-room)*(1.-lit),lit);
 }else{
  float pit=(1.-smoothstep(2.72,4.69,p.z))*smoothstep(68.2,71.2,p.y)*(1.-smoothstep(74.48,76.41,p.y));
  float end=smoothstep(66.7,76.6,p.y);
  w=vec3((1.-pit)*(1.-end),pit,end*(1.-pit));
 }
 vec3 energy=vec3(0.);
 if(w.x>.001){
  vec3 value=textureLod(nearBox,parallax(p,r,anchor0,min0,max0),m).rgb;
  energy+=value*value*w.x;
 }
 if(w.y>.001){
  vec3 value=textureLod(middleBox,parallax(p,r,anchor1,min1,max1),m).rgb;
  energy+=value*value*w.y;
 }
 if(w.z>.001){
  vec3 value=textureLod(farBox,parallax(p,r,anchor2,min2,max2),m).rgb;
  energy+=value*value*w.z;
 }
 return energy*6.;
}
// Eight architectural light sources per room. Input positions and axes
// are identical to the archived model in metres. Each depth texture
// describes the first opaque triangle facing the lamp, never the camera.
uniform highp sampler2DArrayShadow direct;
uniform vec4 lampEye[8],lampX[8],lampY[8],lampAxis[8],energy[8],gate[8];
uniform float exposure,stepUV;
uniform int beamMode;
float visibleLight(vec2 uv,int i,float z,float size,float softness){
 vec4 t=vec4(uv,float(i),z);
 if(coarse!=0||beamMode==1)return texture(direct,t);
 // Rotate the footprint relative to the depth grid for the wider sources.
 vec2 dx=vec2(.885,.463)*size,dy=vec2(-dx.y,dx.x);
 float a=texture(direct,vec4(uv+dx,t.zw))+texture(direct,vec4(uv-dx,t.zw));
 float b=texture(direct,vec4(uv+dy,t.zw))+texture(direct,vec4(uv-dy,t.zw));
 if(softness<.4)return (a+b)*.25;
 vec2 p=(dx+dy)*1.17,q=(dx-dy)*1.17;
 float c=texture(direct,vec4(uv+p,t.zw))+texture(direct,vec4(uv-p,t.zw));
 float d=texture(direct,vec4(uv+q,t.zw))+texture(direct,vec4(uv-q,t.zw));
 return (a+b)*.145+(c+d)*.105;
}
vec3 relight(vec3 P,vec3 N,vec3 R,float rough,float metal){
 vec3 received=vec3(0.);
 for(int i=0;i<8;i++){
  vec3 d=lampAxis[i].xyz;
  bool sun=lampEye[i].w>.5;
  vec3 r=P-lampEye[i].xyz;
  float q=dot(r,d),farZ=lampAxis[i].w;
  if(q<.135||q>farZ)continue;
  vec3 ray=sun?-d:-normalize(r);
  float incident=dot(N,ray);
  if(incident<.001)continue;
  float halfWidth=lampX[i].w*(sun?1.:q);
  vec2 ab=vec2(dot(r,lampX[i].xyz),dot(r,lampY[i].xyz));
  float edge=max(abs(ab.x),abs(ab.y))/halfWidth;
  if(edge>=1.)continue;
  float dist2=dot(r,r);
  float axial=dot(-ray,d);
  float spot=energy[i].w;
  float radius=lampY[i].w;
  float fade=(1.-smoothstep(.74,1.,edge))*(1.-smoothstep(.76,1.,q/farZ));
  if(!sun){
   fade*=max(0.,axial)/(dist2+radius*radius*.77+2.45);
   if(gate[i].z>0.){
    // Integrate a smooth rectangular area against the restricted
    // emission cone used by the photographic fittings above the stair.
    vec2 a=gate[i].xy,b=vec2(gate[i].z*q);
    vec2 t=abs(ab)/(a+b);
    vec2 w=1.-smoothstep(clamp((a-b)/(a+b),0.,.65),vec2(1.02),t);
    fade*=w.x*w.y;
   }
   if(spot>0.)fade*=smoothstep(spot,spot+(1.-spot)*.34,axial);
   else fade*=1.-smoothstep(.64,1.,length(ab)/halfWidth);
  }
  if(fade<.00008)continue;
  // Normal offset and a grazing-angle receiver bias keep railings and
  // seat backs from shadowing themselves at shallow angles.
  float softness=sun?.19:clamp(radius*.87,.09,1.);
  float span=stepUV*halfWidth*2.;
  float footprint=mix(.92,2.81,softness);
  float bias=span*(1.-incident)*footprint*(coarse!=0?.96:1.43)+.0029;
  vec3 adj=r+N*(span*(1.+softness)*1.13+.003);
  vec2 samplePlane=vec2(dot(adj,lampX[i].xyz),dot(adj,lampY[i].xyz));
  float depth=dot(adj,d);
  vec2 uv=.5+.5*samplePlane/(lampX[i].w*(sun?1.:max(depth,.025)));
  float v=visibleLight(uv,i,(depth-bias)/farZ,stepUV*footprint,softness);
  float glint=pow(clamp(dot(R,ray),0.,1.),mix(81.,5.,rough))*(1.-rough)*(.16+.38*metal);
  received+=min(energy[i].rgb*fade,vec3(4.38))*(incident+glint)*v;
 }
 return received;
}
float hash(vec3 p){
 p=fract(p*.1031);p+=dot(p,p.yzx+33.33);
 return fract((p.x+p.y)*p.z);
}
float grain(vec2 a){
 vec2 p=floor(a),t=fract(a);t=t*t*(3.-2.*t);
 vec3 k=vec3(p,1.);
 return mix(mix(hash(k),hash(k+vec3(1.,0.,0.)),t.x),mix(hash(k+vec3(0.,1.,0.)),hash(k+vec3(1.,1.,0.)),t.x),t.y)-.5;
}
vec3 film(vec3 c){
 // Filmic compression and a cool black point in the dimmer balcony.
 c=max(c,vec3(.0001));c=(c*(1.8*c+.215))/(c*(1.83*c+.72)+.18);
 return pow(clamp(c,0.,1.),vec3(.46));
}
void main(){
 vec4 swatch=texelFetch(swatches,ivec2(0,finish),0);
 vec4 lamp=texelFetch(swatches,ivec2(1,finish),0);
 vec4 properties=texelFetch(swatches,ivec2(2,finish),0);vec3 pt=properties.xyz;int member=int(properties.w+.5);
 int kind=int(round(pt.y*255.));float metal=pt.x;
 vec3 N=normalize(axis),V=normalize(eye-wall);
 if(dot(V,N)<0.)N=-N;
 float cosV=clamp(dot(V,N),.001,1.);
 vec3 R=reflect(-V,N);
 float rough=clamp(lamp.w,.06,1.);
 float width=length(fwidth(wall));
 vec3 A=swatch.rgb;
 if(pt.z>0.){
  vec3 scanned=texture(garments,vec3(mapUV,round(pt.z*255.)-1.)).rgb;
  vec3 c=pow(scanned,vec3(2.2));
  A*=mix(vec3(dot(c,vec3(.22,.71,.07))),c,.89);
  rough=.76;
 }
 bool evening=scene>=2;
 vec3 U=(wall+N*.19-bottom)/extent;
 vec4 raw=texture(probes,clamp(U,.003,.997));
 float blendOut=smoothstep(.45,.61,max(max(abs(U.x-.5),abs(U.y-.5)),abs(U.z-.5)));
 vec3 field=exp2(raw.rgb*7.5)-1.;
 float dome=evening?0.:raw.w;
 vec3 mainRay=evening?normalize(vec3(.21,.14,.96)):scene==0?normalize(vec3(-.45,.37,.81)):normalize(vec3(-.83,.02,.55));
 vec3 bounce=evening?vec3(.95,.776,.66):vec3(.99,.97,.94);
 float l0=max(dot(N,mainRay),0.);
 vec3 base=evening?vec3(.146,.13,.129):scene==0?vec3(.32,.313,.306):vec3(.494,.483,.455);
 vec3 soft=min(sqrt(max(field,vec3(.0))+.12),vec3(7.1));
 vec3 L=mix(base+soft*(evening?.196:scene==0?.159:.136),evening?vec3(.2):vec3(1.12,1.14,1.2),blendOut);
 L*=.833+.157*N.z+.24*l0;
 L+=dome*vec3(.036,.062,.093);
 // Give the stage a broad warm front light and keep a cool edge on
 // seats. No image projected into the set or onto the walls.
 if(evening){
  vec2 stage=(wall.xy-vec2(-2.,75.9))*vec2(.154,.227);
  vec2 pit=(wall.xy-vec2(-1.8,72.3))*vec2(.112,.48);
  L+=vec3(.39,.338,.282)*exp(-dot(stage,stage))*(.35+.65*l0);
  L+=vec3(.26,.212,.18)*exp(-dot(pit,pit))*(.43+.57*l0);
  L+=vec3(.022,.036,.06)*max(dot(N,vec3(-.16,.86,.27)),0.);
 }
 if(scene==1){
  // The hall is lit primarily from the tall windows to the west.
  float side=exp(-abs(wall.x+11.68)*.152);
  L+=vec3(.38,.412,.46)*(.31+.69*l0)*side;
 }
 // Coarse response of the central skylight, the two opaque decks and
 // the side windows. A lowered ceiling limits the diffuse upper hemisphere.
 if(scene==0){
  float well=(1.-smoothstep(3.5,7.6,abs(wall.x-35.35)))*(1.-smoothstep(3.3,7.4,abs(wall.y-69.94)));
  float open=well*(.34+.66*smoothstep(1.,6.2,wall.z));
  float corridor=1.-smoothstep(76.,85.,wall.y);
  float daylight=mix(.436,.924,open)+.082*(1.-corridor);
  L*=mix(vec3(1.05,.968,.874),vec3(1.),open)*daylight;
  L+=vec3(.14,.127,.117)*pow(max(N.z,0.),1.6)*well;
  if(wall.z<4.)L*=mix(1.,.73,smoothstep(.13,.89,well)*max(0.,.91-N.z));
  if(kind==1)A=mix(A,vec3(dot(A,vec3(.25,.63,.12))),.16);
 }
 if(scene==0 && wall.z>4.1)L+=vec3(.076,.079,.092)*smoothstep(4.1,6.,wall.z);
 if(scene==1){
  // The positions of the warm ceiling pools follow the actual reflector
  // rows and columns in High Windows.
  float ax=abs(wall.x);
  float qx=min(abs(ax-1.723),min(abs(ax-5.023),abs(ax-9.084)));
  float qy=min(abs(wall.y-40.95),min(abs(wall.y-44.72),min(abs(wall.y-48.44),abs(wall.y-52.16))));
  float ceiling=exp(-4.3*(qx*qx+qy*qy))*smoothstep(5.1,5.64,wall.z);
  float interior=smoothstep(-12.2,-11.35,wall.x)*(1.-smoothstep(5.85,7.3,wall.z));
  float shade=smoothstep(-25.8,-18.,wall.x)*(1.-interior);
  L*=mix(vec3(.805,.792,.79)*(1.-.54*shade),vec3(.73,.589,.50),interior);
  L+=interior*ceiling*vec3(1.14,.93,.79);
  L*=.939+.1*smoothstep(1.24,4.8,wall.z);
 }
 if(evening){
  float red=kind==2?smoothstep(.042,.20,A.r-max(A.g,A.b)):0.;
  float curve=length(vec2(wall.x+2.02,wall.y-83.))*.04;
  float pool=mix(.72,1.16,smoothstep(.02,.55,curve));
  L*=vec3(.796,.735,.725);
  if(kind==1){
   A=mix(A,vec3(dot(A,vec3(.25,.64,.11))),.195);
   L+=vec3(.052,.048,.037)*smoothstep(4.6,6.2,wall.z);
  }
  L+=red*pool*(vec3(.216,.24,.246)+max(0.,N.z)*vec3(.226,.21,.174));
  if(red>0.){
   A*=vec3(1.09,1.12,.93);
   A+=vec3(.015,.008,.008)*red;
  }
  // Overhead spotlights fall off rapidly near the auditorium lip.
  float pitEdge=smoothstep(66.3,70.65,wall.y)*(1.-smoothstep(71.47,74.96,wall.y));
  if(red>0.)L*=1.-(scene==3?.14:.28)*pitEdge;
  float lip=exp(-.68*abs(wall.y-71.9));
  if(wall.z<3.2)L*=1.-.18*lip;
  if(scene==3){
   float x=exp(-.125*pow(abs(wall.x+2.018),2.)-.56*pow(abs(wall.y-76.12),2.));
   L+=vec3(.61,.49,.39)*x;
  }
  float front=exp(-.32*abs(wall.y-71.92)-.16*abs(wall.x+1.62));
  L+=vec3(.329,.294,.281)*front*max(N.z,0.)*(scene==3?.25:1.);
 }
 // Balance the lower-frequency irradiance against the key lights.
 vec3 keyLight=beamMode!=0?relight(wall,N,R,rough,metal):vec3(0.);
 if(scene==0){
  float top=smoothstep(3.65,8.3,wall.z);
  float along=smoothstep(65.,69.,wall.y)*(1.-smoothstep(76.3,80.,wall.y));
  float central=along*(1.-smoothstep(4.2,8.6,abs(wall.x-35.)));
  L*=mix(vec3(.864,.825,.775),vec3(.965,.927,.899),top);
  L*=1.-central*.072*(1.-top);
  L+=min(.785*keyLight,vec3(3.6));
  L+=vec3(.09,.11,.15)*smoothstep(35.3,38.,wall.x)*top;
  if(kind==1)A*=vec3(1.08,.994,.91);
 }else if(scene==1){
  float inside=smoothstep(-12.42,-11.35,wall.x)*(1.-smoothstep(6.2,7.8,wall.z));
  L*=mix(vec3(.844,.857,.885),vec3(.856,.878,.891),inside);
  L+=keyLight*.51;
  L+=vec3(.042,.048,.059)*inside;
  L*=1.-.27*smoothstep(-23.,-14.,wall.x)*(1.-inside)*(1.-smoothstep(2.1,3.3,wall.z));
 }else{
  float apron=1.-smoothstep(67.6,70.4,wall.y);
  float stalls=1.-smoothstep(5.7,6.62,wall.z);
  float orchestra=(1.-smoothstep(3.53,4.02,wall.z))*smoothstep(68.,71.,wall.y);
  float stage=smoothstep(71.6,74.,wall.y);
  float below=1.-smoothstep(2.,3.1,wall.z);
  float curtain=smoothstep(76.2,79.1,wall.y);
  L*=vec3(.796,.747,.739);
  L+=.045*vec3(1.,.87,.72)*max(0.,N.z);
  if(scene==2){
   L*=1.-orchestra*(.49+.34*below*stage);
   L+=keyLight*mix(.86,1.38,orchestra);
   if(kind==2)A*=vec3(.989,.856,.803);
  }else{
   L*=1.-.427*stalls*(.77*apron+.23);
   L+=keyLight*.64;
   if(kind==2)A*=mix(vec3(1.),vec3(.88,.712,.743),stalls);
   L+=curtain*vec3(.074,.087,.103);
  }
  if(kind==1)L+=vec3(.115,.094,.069)*apron;
 }
 // Distinct responses for ground limestone, the reflective landing,
 // diffuse haze on the window panes, painted slats and seat fabric.
 if(scene==0){
  float uplight=smoothstep(1.3,4.7,wall.z);
  float garden=smoothstep(42.,50.,wall.x)+1.-smoothstep(57.,70.,wall.y);
  L+=vec3(.075,.082,.089)*uplight+vec3(.045,.053,.071)*garden;
  if(member==8||member==9){
   if(N.z>.85&&wall.z<.16)L*=.741;
   else L*=mix(vec3(1.025,.965,.907),vec3(1.127,1.113,1.108),uplight);
  }
  if(member==10)A*=vec3(1.012,1.015,1.01);
  if(member==9)L*=1.-.176*uplight;
  // The opening below the bridge lights the vertical sides of the stair
  // more strongly than the gallery soffit or the polished paving.
  float diffuseGlass=smoothstep(78.,83.,wall.y)*smoothstep(.8,2.8,wall.z);
  float sideLight=smoothstep(32.,38.,wall.x)*(1.-smoothstep(38.8,42.,wall.x));
  L+=vec3(.109,.123,.142)*diffuseGlass*sideLight;
  if(member==8&&N.z>.55&&wall.z>.16)L+=vec3(.21,.236,.254)*sideLight;
  float narrow=exp(-.15*abs(wall.y-70.5)-.27*abs(wall.x-35.4));
  L+=vec3(.182,.188,.2)*narrow*(.74+.26*max(0.,N.z));
  if(kind==1)A*=vec3(.973,1.016,1.052);
  if(wall.y>90.)L*=mix(vec3(1.),vec3(.754,.837,.883),smoothstep(90.,97.,wall.y));
  L+=vec3(.181,.19,.193)*smoothstep(79.5,85.,wall.y);
  if(N.z<-.23)L*=mix(vec3(1.),vec3(1.082,1.044,1.028),uplight);
 }else if(scene==1){
  float wallSide=smoothstep(-12.47,-11.26,wall.x)*(1.-smoothstep(6.1,7.9,wall.z));
  float down=clamp(-N.z,0.,1.);
  L*=mix(vec3(.96,.98,.98),vec3(.845,.813,.795),wallSide*down);
  L*=1.-.203*wallSide*(1.-smoothstep(-8.,-1.,wall.x));
  if(member==6)L*=mix(vec3(.91,.929,.947),vec3(.913,.827,.759),down);
  if(member==5){A*=.642;lamp.rgb*=.159;}
 }else{
  float apron=1.-smoothstep(69.,72.,wall.y);
  float ground=1.-smoothstep(5.59,6.35,wall.z);
  float circles=1.-ground;
  float life=smoothstep(4.,7.2,wall.z);
  float stallFill=scene==2?.078:.006;
  float day=apron*(stallFill*ground+.115*circles);
  float wallLight=.106*smoothstep(6.,10.6,abs(wall.x+2.018))+.063*life;
  L+=vec3(.956,.935,.912)*(day+wallLight);
  float apronStage=smoothstep(69.5,72.1,wall.y)*(1.-smoothstep(74.6,81.4,wall.y));
  if(scene==2){
   L+=vec3(.148,.122,.105)*apronStage;
   L*=1.+.23*apronStage;
   // An indirect fill from the ochre plywood lifter under the stage.
   float pit=apronStage*(1.-smoothstep(2.92,3.73,wall.z));
   L+=vec3(.075,.065,.051)*pit;
   if(member==14)L*=1.+.347*pit;
   if(member==12)A+=vec3(.005,.005,.004)*ground;
   if(member==15)L*=.87;
   if(member==4)L+=vec3(.218,.186,.179);
   // The conductor and the upstage face of the front row catch light
   // reflected from the lowered platform.
   L+=vec3(.127,.119,.11)*pit*max(0.,N.z);
   if(member==13)L*=vec3(.74,.751,.757);
  }else{
   if(member==2)L+=vec3(1.2,1.24,1.42)*(.36+.83*abs(N.y));
   if(member==3)L*=vec3(.806,.797,.84);
   if(member==4)L*=vec3(.435,.458,.745);
   float litFront=smoothstep(65.3,68.67,wall.y)*(1.-smoothstep(71.,72.43,wall.y))*ground;
   L+=litFront*vec3(.113,.105,.106);
   if(member==12){
    // The seat faces and the cloth wrapped round their backs
    // catch different amounts of light from the stage. At a grazing
    // angle the nap is visible against the dark lower rows.
    float nap=clamp(.6*(1.-cosV)+.4*max(0.,N.z),0.,1.);
    float exposed=smoothstep(-.05,.66,V.z);
    L*=1.-(.34-.21*exposed)*ground;
    L+=vec3(.088,.084,.087)*litFront*(.49+exposed)+vec3(.067,.065,.064)*nap*exposed;
    A*=mix(vec3(1.),vec3(.82,.76,.835),ground*(1.-exposed));
    float frontrow=ground*smoothstep(67.,71.5,wall.y);
    float shadow=ground*(1.-.31*frontrow);
    A*=mix(vec3(.93,.93,.91),vec3(.892,.871,.851),shadow);
    L*=1.-.194*shadow;
   }
  }
  if(ground>.1&&scene==2&&wall.y<69.35)L*=1.+.112*ground;
  if(kind==1){
   // Quarter-sawn panels are dark; satin brass picks up the handrail spots.
   L*=mix(vec3(.895,.843,.79),vec3(.734,.696,.658),life);
  }
  if(metal>.44)L*=vec3(1.19,1.17,1.12);
  if(member==1)L*=mix(vec3(1.21,1.37,1.46),vec3(1.58,1.74,1.997),life);
 }
 float fres=pow(1.-cosV,4.5);
 float br=clamp(R.z*.6+.42,0.,1.);
 vec3 env=mix(vec3(.13,.108,.095),evening?vec3(.39,.32,.27):vec3(.92,.964,1.04),br);
 if(mirrored!=0){
  float coat=1.-smoothstep(.46,.715,rough);
  if(glass!=0||metal>.05||coat>.04){
   vec3 nearLight=lampImage(wall,R,rough);
   float mixin=glass!=0?.94:metal>.2?.87:.73;
   env=mix(env,nearLight+env*.104,mixin);
  }
 }
 float rim=pow(max(0.,dot(mainRay,R)),mix(93.,3.,rough));
 float cloth=0.;
 if(kind==2)cloth=fres*.052;
 if(coarse==0&&width<.145&&kind>0){
  vec3 n=abs(N);vec2 uv=n.z>max(n.x,n.y)?wall.xy:n.x>n.y?wall.yz:wall.xz;
  float fade=1.-smoothstep(.022,.145,width);
  float detail=0.;
  if(kind==1){
   float warp=grain(uv*vec2(.31,3.8));
   detail=.17*grain(uv*vec2(2.7,139.)+warp*2.3)+.127*grain(uv*vec2(.3,25.));
  }else if(kind==2){
   detail=.127*grain(uv*151.)+.063*grain(uv*13.);
  }else if(kind==3||kind==6){
   detail=.125*grain(uv*91.)+.097*grain(uv*5.1)+.061*grain(uv*.89);
  }else if(kind==4){
   detail=.092*grain(uv*vec2(5.,130.));
  }
  A*=1.+fade*detail;
 }
 vec3 diffuse=A*L*(1.-.73*metal);
 vec3 spec=env*(mix(vec3(.022),A,metal)+mix(vec3(.17),vec3(.5),metal)*fres)*pow(1.-rough,1.45);
 spec+=bounce*rim*(.15+.62*metal)*pow(1.-rough,1.6);
 vec3 c=diffuse+spec+cloth*L;
 if(any(greaterThan(lamp.xyz,vec3(.001))))c+=lamp.xyz*(evening?1.72:2.25);
 if(kind==9){
  float v=1.-clamp((wall.z-5.15237)/3.680477,0.,1.);
  vec3 sw=mix(vec3(.006,.005,.017),vec3(.011,.009,.046),smoothstep(0.,.526,v));
  sw=mix(sw,vec3(.011,.008,.158),smoothstep(.526,.797,v));
  sw=mix(sw,vec3(.006,.007,.24),smoothstep(.797,1.,v));
  float u=(wall.x+6.018)*.125;c=(sw*vec3(.76,3.12,2.06)+vec3(.002,.019,.039))*.68*(u<.196?.69:u<.61?.98:.9);
 }
 if(scene==3&&member==12){
  float front=1.-smoothstep(5.86,6.54,wall.z);
  c*=mix(.947,.928,front);
 }
 vec3 intrinsic=c;
 if(evening)c+=vec3(.00137,.00139,.00147);
 c=film(c*exposure*(evening?1.12:1.13));
 if(evening)c=clamp(c*1.139-.052,0.,1.);
 else c=clamp(c*1.074-.049,0.,1.);
 // Bright cement and timber carry a partially diffused skylight.
 // Compress the glare on the upper gallery. Preserve the highlights on
 // polished rails below the mezzanine and the dark atrium doors.
 if(scene==0){
  float lightwell=1.-smoothstep(2.6,7.1,abs(eye.y-70.91));
  float grey=dot(c,vec3(.22,.70,.08));
  float mid=4.*grey*(1.-grey);
  c=c*.915+vec3(.027,.024,.023);
  c+=mid*(vec3(.018,.02,.022)+lightwell*.043);
  c-=vec3(.052,.054,.061)*smoothstep(.42,.79,grey);
  if(member==10)c+=vec3(.029,.024,.019)*mid;
  c=clamp(c,0.,1.);
 }
 if(evening){
  float lum=dot(c,vec3(.22,.7,.08));
  if(scene==2)c+=vec3(.005,.011,.014)*smoothstep(.19,.55,lum);
  if(scene==3&&member!=3&&kind!=9){
   if(member==4)c*=vec3(.855,.887,.967);
   if(member==2)c+=vec3(.058,.071,.078)*(1.-smoothstep(.11,.21,lum));
   if(member!=12)c+=vec3(.012,.017,.019)*smoothstep(.17,.54,lum);
  }
  c=clamp(c,0.,1.);
 }
 float alpha=1.;
 if(glass!=0){
  // Draw both faces of thin, often doubled sheets, compensating for
  // their thickness. The depth buffer continues to describe the room.
  c=film(exposure*(.247*A*L+.733*env+.13*rim));
  alpha=clamp(swatch.a*.248+fres*.18,.027,.192);
  if(scene==0&&member==11){
   float slab=smoothstep(75.,83.,wall.y);
   alpha+=mix(.033,.097,slab);
   c=mix(c,vec3(.372,.462,.497),.4*slab);
  }
  if(member==7){
   float outside=1.-smoothstep(-13.,-11.6,eye.x);
   alpha+=.083*outside;c=mix(c,vec3(.62,.66,.699),.37*outside);
  }
 }
 if(captureMode!=0)c=sqrt(clamp((glass==0?intrinsic:A*.236*L+env*.58)/6.,0.,1.));
 pigment=vec4(c,alpha);
 // Matte normals use RGB. The spare channel carries fixture luminance,
 // after visibility, to a compact image pyramid. Glass uses zero alpha to
 // retain opaque surface normals and unobstructed lamps behind the sheet.
 float bulb=dot(lamp.rgb,vec3(.22,.69,.09));
 float em=smoothstep(.035,.88,bulb);
 float visible=glass==0&&kind!=9?em*(evening?1.:.28):0.;
 direction=vec4(.5+.5*vec3(dot(N,right),dot(N,up),-dot(N,forward)),visible);
}`;

const sheetV=glHead+`
out vec2 uv;
void main(){
 uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);
 gl_Position=vec4(uv*2.-1.,0.,1.);
}`;
const sheetF=glHead+`
in vec2 uv;
out vec4 pixel;
uniform sampler2D pigment,depthMap,axis,previous;
uniform vec2 pitch,shift;
uniform vec4 lens;
uniform int coarse,iteration,rawMode;
uniform float angle;
uniform vec4 projection;
uniform mat3 orientation;
uniform vec3 translate;
uniform int reuse;
float depth(vec2 q){
 return lens.w/(lens.z+1.-texture(depthMap,q).r*2.);
}
vec3 point(vec2 q){
 float d=depth(q);
 return vec3((q*2.-1.+shift)*d/lens.xy,-d);
}
float noise(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
// History lives in the second RGBA film buffer used by the static
// integrator. Store log depth in the unused channel. The model is static
// at the chosen Blender time. Only the eye and its lens can move.
float eyeCode(float d){return clamp((log2(max(.01953,d))+5.75)*.07175,.005,.995);}
vec3 carry(vec3 color,vec3 p){
 vec3 old=orientation*p+translate;
 if(old.z<.035)return color;
 vec2 at=(old.xy/old.z*projection.xy-projection.zw+1.)*.5;
 if(any(lessThan(at,pitch))||any(greaterThan(at,vec2(1.)-pitch)))return color;
 vec2 delta=(at-uv)/pitch;
 // Keep contrast in newly exposed objects and during rapid turns.
 float motion=smoothstep(8.,72.,length(delta));
 vec2 b=at/pitch-.5;
 ivec2 ij=ivec2(floor(b));vec2 k=fract(b);
 float code=eyeCode(old.z);
 vec4 total=vec4(0.);
 for(int j=0;j<2;j++)for(int i=0;i<2;i++){
  vec2 weights=mix(1.-k,k,vec2(float(i),float(j)));
  vec4 ref=texelFetch(previous,ij+ivec2(i,j),0);
  float ok=(1.-smoothstep(.0021,.0057,abs(ref.a-code)))*weights.x*weights.y;
  total+=vec4(ref.rgb,1.)*ok;
 }
 vec3 mean=total.rgb/max(total.a,.001);
 float gain=smoothstep(.16,.75,total.a);
 // Clip history to the colour range of the four current neighbours.
 // Previous data may be absent at disocclusions, along a jamb, or when
 // passing a thin sheet of glass.
 vec2 dx=vec2(pitch.x,0.),dy=vec2(0.,pitch.y);
 vec3 a=texture(pigment,uv-dx).rgb,b0=texture(pigment,uv+dx).rgb;
 vec3 c=texture(pigment,uv-dy).rgb,d=texture(pigment,uv+dy).rgb;
 vec3 lo=min(color,min(min(a,b0),min(c,d)));
 vec3 hi=max(color,max(max(a,b0),max(c,d)));
 vec3 prior=clamp(mean,lo-.029,hi+.029);
 float dist=dot(abs(prior-color),vec3(.246,.67,.084));
 float take=.45*gain*(1.-.44*motion)*(1.-.6*smoothstep(.12,.47,dist));
 return mix(color,prior,take);
}
vec3 shade(){
 if(texture(depthMap,uv).r>=1.){
  if(rawMode!=0)return rawMode==1?vec3(.054,.058,.07):vec3(.544,.561,.582);
  return mix(vec3(.986,.982,.964),vec3(.831,.875,.924),uv.y);
 }
 vec3 c=texture(pigment,uv).rgb;
 vec3 m=normalize(texelFetch(axis,ivec2(gl_FragCoord.xy),0).xyz*2.-1.);
 vec3 p=point(uv);float w=-p.z*2.*pitch.x/lens.x;
 float R=clamp(.70/w,6.,61.);
 float j=6.283185*noise(gl_FragCoord.xy)+angle;
 int count=coarse!=0?6:23;
 float block=0.;
 for(int i=0;i<23;i++){
  if(i>=count)break;
  float f=(float(i)+.45)/float(count);
  vec2 q=clamp(uv+pitch*vec2(cos(j),sin(j))*(1.+f*f*R),pitch*.5,vec2(1.)-pitch*.5);
  j+=2.399963;
  vec3 v=point(q)-p;float r=length(v)+.00001;
  block+=max(0.,dot(m,v)/r-.069-.23*w/r)*(1.-smoothstep(.05,.686,r));
 }
 float ao=clamp(block*2.06/float(count),0.,.402);
 c*=rawMode!=0?sqrt(1.-ao):1.-ao;
 // Read three scales of visible lamp coverage. Constant angular
 // support, bounded energy and no screen-position or camera masks.
 if(coarse==0 && rawMode==0){
  float wmax=1./min(pitch.x,pitch.y);
  float k=log2(max(1.75,.00327*wmax));
  float small=textureLod(axis,uv,k).a;
  float medium=textureLod(axis,uv,k+1.24).a;
  float field=textureLod(axis,uv,k+2.66).a;
  float coverage=.38*small+.74*medium+1.02*field;
  c+=vec3(1.,.84,.69)*(.324*(1.-exp(-coverage)))*(1.-.39*c);
 }
 c+=.0043*vec3(.77,.8,1.);
 return c;
}
void main(){
 vec3 c=shade();
 if(rawMode==0)c*=1.018-.139*dot(uv-.5,uv-.5);
 if(reuse!=0)c=carry(c,point(uv));
 if(iteration!=0){
  vec3 old=texture(previous,uv).rgb;
  c=mix(old,c,1./(float(iteration)+1.));
 }
 pixel=vec4(c,coarse==0?1.:eyeCode(depth(uv)));
}`;
const deliverF=glHead+`
in vec2 uv;
out vec4 pixel;
uniform int trimming;
uniform sampler2D finished;
uniform vec2 pitch;
uniform int coarse;
void main(){
 vec3 center=texture(finished,uv).rgb;
 if(coarse==0){
  vec2 h=vec2(pitch.x,0.),v=vec2(0.,pitch.y);
  vec3 residue=center-.25*(texture(finished,uv-h).rgb+texture(finished,uv+h).rgb+texture(finished,uv-v).rgb+texture(finished,uv+v).rgb);
  center+=.156*clamp(residue,-.066,.066);
 }
 if(coarse!=0 && trimming!=0){
  // Isolated one-pixel samples change coverage as an edge crosses a
  // pixel. Leave shallow gradients, large surfaces and still images alone.
  vec2 h=vec2(pitch.x,0.),v=vec2(0.,pitch.y);
  vec3 m=.25*(texture(finished,uv-h).rgb+texture(finished,uv+h).rgb+texture(finished,uv-v).rgb+texture(finished,uv+v).rgb);
  vec3 residue=abs(center-m);
  float high=max(residue.r,max(residue.g,residue.b));
  center=mix(center,m,smoothstep(.026,.217,high)*(trimming==2?.217:.151));
 }
 pixel=vec4(center,1.);
}`;
async function inflate(text,size,sha){
 if(typeof DecompressionStream==='undefined')throw Error('请在新版 Safari 或 Chrome 中打开这个文件。');
 let ascii=atob(text);
 let encoded=new Uint8Array(ascii.length);
 for(let i=0;i<ascii.length;i++)encoded[i]=ascii.charCodeAt(i);
 ascii=null;
 const stream=new Blob([encoded]).stream().pipeThrough(new DecompressionStream('deflate'));
 encoded=null;
 const block=await new Response(stream).arrayBuffer();
 if(block.byteLength!==size)throw Error('文件解压长度不符。');
 if(globalThis.crypto&&crypto.subtle){
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',block)),n=>n.toString(16).padStart(2,'0')).join('');
  if(hash!==sha)throw Error('文件校验失败。');
 }
 return new Uint8Array(block);
}
let pending=Promise.resolve();
function download(room,field){
 const operation=pending.then(()=>new Promise((finish,no)=>{
  const id=field===3?'DIRECT':field===2?'SILVER':field?'FIELD':'ROOM',src= 'banks'+'/'+room+(field===3?'Direct':field===2?'Silver':field?'Field':'')+'.js',s=document.createElement('script');
  if(!Object.hasOwn(STOPS,room))return no(Error('找不到房间。'));
  s.src=src;s.async=false;
  s.onerror=()=>{s.remove();no(Error('找不到 '+src+'。请保留原文件夹。'));};
  s.onload=()=>{
   const data=window[id];window[id]=null;s.remove();
   if(!data||(field?data.key:data.room)!==room)no(Error('版本不符 '+src));else finish(data);
  };
  document.head.appendChild(s);
 }));
 pending=operation.then(()=>undefined,()=>undefined);
 return operation;
}
function cameraRays(v){
 let rays=[];
 function push(a,b){
  let t=0.;
  rays.push([...a,b-dot(a,v.pos)+.003, a[0]<0?0:3,a[1]<0?1:4,a[2]<0?2:5]);
 }
 for(const s of [-1,1]){
  push(plus(scale(v.forward,1.-s*v.shift[0]),scale(v.right,v.lens[0]*s)),0);
  push(plus(scale(v.forward,1.-s*v.shift[1]),scale(v.up,v.lens[1]*s)),0);
 }
 push(v.forward,-v.lens[3]/(v.lens[2]+1));
 push(scale(v.forward,-1),v.lens[3]/(v.lens[2]-1));
 return rays;
}
function testCorners(mat,bounds,off,boxes,n){
 for(let j=0;j<3;j++){
  const o=off+j*4;
  let s=mat[o+3],t=s;
  for(let i=0;i<3;i++){
   const q=mat[o+i];s+=q*bounds[q<0?i+3:i];t+=q*bounds[q<0?i:i+3];
  }
  boxes[n+j]=s-.001;boxes[n+j+3]=t+.001;
 }
}
function cull(v,items,coarse,height){
 const planes=cameraRays(v);let rows=0;
 for(const p of items){
  p.close=p.far=0;
  let begin=0,end=12*p.k;
  walk:for(let i=0;i<p.k;i++){
   const j=i*6,b=p.box;
   for(const r of planes)if(r[0]*b[j+r[4]]+r[1]*b[j+r[5]]+r[2]*b[j+r[6]]+r[3]<0.)continue walk;
   const x=Math.max(0.,v.pos[0]-b[j+3],b[j]-v.pos[0]),y=Math.max(0.,v.pos[1]-b[j+4],b[j+1]-v.pos[1]),z=Math.max(0.,v.pos[2]-b[j+5],b[j+2]-v.pos[2]);
   const d2=x*x+y*y+z*z;
   // The fine heads of the garden beds are only a few pixels wide
   // from the stairs. While walking, thin repeated stems far beyond
   // the outer glazing. Facades and all walkable geometry remain.
   if(coarse&&p.garden&&d2>225.&&(b[j+1]>97.7||b[j+4]<47.2)&&p.k>9&&p.nh>=1380){
    let span=Math.max(b[j+3]-b[j],b[j+4]-b[j+1],b[j+5]-b[j+2]);
    if(span<2.15&&(i%5)!==0)continue;
   }
   const limit=Math.max(b[j+3]-b[j],b[j+4]-b[j+1],b[j+5]-b[j+2])*height*v.lens[1]*.5;
   if(limit*limit<(coarse?2.25:.04)*d2)continue;
   const near=!p.nf||d2<(coarse?14.44:144);
   const source=i*12;
   if(!near)end-=12;
   const to=p.offset+(near?begin:end);
   for(let u=0;u<12;u++)p.target[to+u]=p.base[source+u];
   if(near){begin+=12;p.close++}else p.far++;
   rows++;
  }
 }
 return rows;
}

class WindowLight {
 constructor(canvas){
  this.canvas=canvas;
  const g=this.g=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  if(!g)throw Error('需要 WebGL 2。请在 Safari 或 Chrome 中打开，或先查看同机位的离线渲染。');
  function link(v,f){
   const o=g.createProgram();
   for(const [type,shader] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){
    const s=g.createShader(type);g.shaderSource(s,shader);g.compileShader(s);
    if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));
    g.attachShader(o,s);g.deleteShader(s);
   }
   g.linkProgram(o);
   if(!g.getProgramParameter(o,g.LINK_STATUS))throw Error(g.getProgramInfoLog(o));
   const keys={};
   for(let i=0;i<g.getProgramParameter(o,g.ACTIVE_UNIFORMS);i++){
    let name=g.getActiveUniform(o,i).name;keys[name]=g.getUniformLocation(o,name);
   }
   return {o,u:keys};
  }
  this.primary=link(surfaceV,surfaceF);this.develop=link(sheetV,sheetF);this.finish=link(sheetV,deliverF);
  this.full=g.createVertexArray();this.passes=Array.from({length:3},()=>g.createFramebuffer());
  this.films=[];this.parts=[];this.stocks=[];this.buffers=[];
  this.ticket=0;this.metrics={};
 }
 setTexture(type,filter){
  const g=this.g;let t=g.createTexture();g.bindTexture(type,t);
  for(let p of [g.TEXTURE_MAG_FILTER,g.TEXTURE_MIN_FILTER])g.texParameteri(type,p,filter);
  for(let p of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T,g.TEXTURE_WRAP_R])g.texParameteri(type,p,g.CLAMP_TO_EDGE);
  return t;
 }
 dims(w,h){
  if(this.w===w&&this.h===h)return;
  const g=this.g;
  this.w=this.canvas.width=w;this.h=this.canvas.height=h;
  for(const t of this.films)g.deleteTexture(t);
  this.films=[];
  for(let i=0;i<3;i++){
   g.bindFramebuffer(g.FRAMEBUFFER,this.passes[i]);
   const targets=i?[g.COLOR_ATTACHMENT0]:[g.COLOR_ATTACHMENT0,g.DEPTH_ATTACHMENT,g.COLOR_ATTACHMENT1];
   for(const t of targets){
    const f=this.setTexture(g.TEXTURE_2D,g.NEAREST);this.films.push(f);
    const bloom=t===g.COLOR_ATTACHMENT1;
    if(bloom)g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
    g.texStorage2D(g.TEXTURE_2D,bloom?1+Math.floor(Math.log2(Math.max(w,h))):1,t===g.DEPTH_ATTACHMENT?g.DEPTH_COMPONENT24:g.RGBA8,w,h);
    g.framebufferTexture2D(g.FRAMEBUFFER,t,g.TEXTURE_2D,f,0);
   }
   g.drawBuffers(i?[g.COLOR_ATTACHMENT0]:[g.COLOR_ATTACHMENT0,g.COLOR_ATTACHMENT1]);
   if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('画面缓冲分配失败。');
  }
  g.bindFramebuffer(g.FRAMEBUFFER,null);
 }
 clear(){
  this.history=null;
  const g=this.g;g.bindVertexArray(null);
  for(const p of this.parts)g.deleteVertexArray(p.vao);
  for(const b of this.buffers)g.deleteBuffer(b);
  for(const f of this.stocks)g.deleteTexture(f);
  this.buffers=[];this.parts=[];this.stocks=[];this.rows=null;
 }
 attribute(offset){
  const g=this.g;
  for(let m=0;m<3;m++){
   g.vertexAttribPointer(2+m,4,g.FLOAT,false,48,offset*4+m*16);
  }
 }
 geometry(packet,bytes){
  const g=this.g;
  let v=0,e=0,c=0;
  for(const [n,hi,lo,k,,,,uv] of packet.parts){
   const size=n<65535?2:4;
   v+=n*(12+uv*4);e+=((hi*size+3)&~3)+((lo*size+3)&~3);c+=k;
  }
  if(v+e+c*48+packet.colours*48!==bytes.length)throw Error('顶点与文件长度不符。');
  this.metrics.bytes=bytes.length;
  const surf=this.setTexture(g.TEXTURE_2D,g.NEAREST);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA32F,3,packet.colours,0,g.RGBA,g.FLOAT,new Float32Array(bytes.buffer,0,12*packet.colours));
  this.stocks.push(surf);
  const vert=g.createBuffer(),faces=g.createBuffer(),poses=g.createBuffer();
  this.buffers=[vert,faces,poses];this.rows=new Float32Array(c*12);
  g.bindVertexArray(null);
  g.bindBuffer(g.ARRAY_BUFFER,vert);g.bufferData(g.ARRAY_BUFFER,v,g.STATIC_DRAW);
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,faces);g.bufferData(g.ELEMENT_ARRAY_BUFFER,e,g.STATIC_DRAW);
  g.bindBuffer(g.ARRAY_BUFFER,poses);g.bufferData(g.ARRAY_BUFFER,48*c,g.DYNAMIC_DRAW);
  let i=packet.colours*48,a=0,b=0,offset=0;
  for(const [n,nh,nf,k,glass,limits,,uv] of packet.parts){
   const size=n<65535?2:4,type=size===2?g.UNSIGNED_SHORT:g.UNSIGNED_INT;
   const stride=12+uv*4,v=n*stride,w=(nh*size+3)&~3,s=(nf*size+3)&~3;
   const vao=g.createVertexArray();g.bindVertexArray(vao);
   g.bindBuffer(g.ARRAY_BUFFER,vert);g.bufferSubData(g.ARRAY_BUFFER,a,bytes,i,v);
   g.enableVertexAttribArray(0);g.vertexAttribIPointer(0,4,g.SHORT,stride,a);
   g.enableVertexAttribArray(1);g.vertexAttribPointer(1,2,g.SHORT,true,stride,a+8);
   if(uv){g.enableVertexAttribArray(5);g.vertexAttribPointer(5,2,g.UNSIGNED_SHORT,true,stride,a+12);}
   i+=v;a+=v;
   g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,faces);g.bufferSubData(g.ELEMENT_ARRAY_BUFFER,b,bytes,i,w+s);i+=w+s;
   const inst=new Float32Array(bytes.buffer,i,12*k).slice(),box=new Float32Array(k*6);
   for(let j=0;j<k;j++)testCorners(inst,limits,j*12,box,j*6);
   i+=k*48;
   g.bindBuffer(g.ARRAY_BUFFER,poses);
   for(let j=2;j<5;j++){g.enableVertexAttribArray(j);g.vertexAttribDivisor(j,1);}
   this.attribute(offset);
   this.parts.push({vao,nh,nf,k,glass,box,garden:packet.room==="Mezzanine",base:inst,target:this.rows,offset,idxH:b,idxF:b+w,type,attr:offset});
   b+=w+s;offset+=12*k;
  }
  g.bindVertexArray(null);
  if(g.getError()!==g.NO_ERROR)throw Error('三维数据未能全部写入显存。请只打开一个窗口。');
  this.parts.sort((a,b)=>a.glass-b.glass||b.nh-a.nh);
 }
 async open(key,status){
  const tag=++this.ticket;this.clear();
  const g=this.g;
  const valid=()=>this.ticket===tag;
  status('正在读入 '+STOPS[key].cn+'…');
  let packet=await download(key,false);if(!valid())return;
  status('正在校验模型…');
  let raw=await inflate(packet.z,packet.bytes,packet.sha256);if(!valid())return;
  delete packet.z;
  g.activeTexture(g.TEXTURE0);
  const bank=await download(key,3);if(!valid())return;
  if(bank.source!==packet.source||bank.config.length!==8)throw Error('光源数据与当前房间不匹配。');
  if(bank.members.length!==packet.colours)throw Error('表面编号与照明版本不一致。');
  const lut=new Float32Array(raw.buffer,0,12*packet.colours);
  bank.members.forEach((c,i)=>{lut[i*12+11]=c;});
  this.geometry(packet,raw);raw=null;
  status('正在读入照明和楼层…');
  let field=await download(key,true);if(!valid())return;
  if(packet.source!==field.sha256)throw Error('建筑与行走数据版本不一致。');
  const [x,y,z]=field.dims;
  let pixels=await inflate(field.b,x*y*z*4,field.bake);if(!valid())return;
  delete field.b;
  const map=this.setTexture(g.TEXTURE_3D,g.LINEAR);
  g.texImage3D(g.TEXTURE_3D,0,g.RGBA8,x,y,z,0,g.RGBA,g.UNSIGNED_BYTE,pixels);
  this.stocks.push(map);pixels=null;
  const layer=g.TEXTURE_2D_ARRAY;
  const cloth=this.setTexture(layer,g.LINEAR);
  this.stocks.push(cloth);
  const side=packet.garments.length?(packet.room==='Circle'?1280:640):1;
  g.texStorage3D(layer,packet.garments.length?1+Math.floor(Math.log2(side)):1,g.RGBA8,side,side,Math.max(1,packet.garments.length));
  for(let i=0;i<packet.garments.length;i++){
   let pic=new Image();
   pic.src='data:image/jpeg;base64,'+packet.garments[i];packet.garments[i]=null;
   await pic.decode();if(!valid())return;
   if(pic.width!==side||pic.height!==side)throw Error('衣料尺寸不符。');
   g.bindTexture(layer,cloth);
   g.texSubImage3D(layer,0,0,0,i,side,side,1,g.RGBA,g.UNSIGNED_BYTE,pic);
  }
  if(packet.garments.length){
   g.texParameteri(layer,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
   g.generateMipmap(layer);
  }
  let shine=null;
  if(!this.reflecting){
   shine=await download(key,2);if(!valid())return;
   if(shine.source!==packet.source||shine.views.length!==3)throw Error('反射数据与当前房间不匹配。');
  }
  this.shine=[];
  for(let j=0;j<3;j++){
   const layer=shine?.views[j];
   const tex=this.setTexture(g.TEXTURE_CUBE_MAP,g.LINEAR);
   const side=shine?shine.size:1;
   g.texStorage2D(g.TEXTURE_CUBE_MAP,Math.floor(Math.log2(side))+1,g.RGBA8,side,side);
   this.stocks.push(tex);
   if(layer){
    for(let k=0;k<6;k++){
     const face=new Image();
     face.src='data:image/jpeg;base64,'+layer.faces[k];layer.faces[k]=null;
     await face.decode();if(!valid())return;
     if(face.width!==side||face.height!==side)throw Error('反射贴图尺寸不符。');
     g.bindTexture(g.TEXTURE_CUBE_MAP,tex);
     g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);
     g.texSubImage2D(g.TEXTURE_CUBE_MAP_POSITIVE_X+k,0,0,0,g.RGBA,g.UNSIGNED_BYTE,face);
     g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);
    }
    g.texParameteri(g.TEXTURE_CUBE_MAP,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
    g.generateMipmap(g.TEXTURE_CUBE_MAP);this.shine.push(layer);
   }
  }
  let mapPixels=await inflate(bank.z,bank.bytes,bank.sha256);if(!valid())return;
  delete bank.z;
  for(const [i,v] of Object.entries(packet.views)){
   const stop=bank.ev[i];if(!Number.isFinite(stop))throw Error('缺少机位曝光。');
   v.stop=stop;
  }
  const target=g.TEXTURE_2D_ARRAY;
  const sheet=this.setTexture(target,g.LINEAR);
  this.stocks.push(sheet);
  g.texStorage3D(target,1,g.DEPTH_COMPONENT16,bank.size,bank.size,bank.config.length);
  g.texSubImage3D(target,0,0,0,0,bank.size,bank.size,bank.config.length,g.DEPTH_COMPONENT,g.UNSIGNED_SHORT,new Uint16Array(mapPixels.buffer));
  mapPixels=null;
  g.texParameteri(target,g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE);
  g.texParameteri(target,g.TEXTURE_COMPARE_FUNC,g.LEQUAL);
  this.mapDelta=1/bank.size;
  const vectors=['lampEye','lampX','lampY','lampAxis','energy','gate'];
  this.directData=Object.fromEntries(vectors.map(n=>[n,new Float32Array(8*4)]));
  const trimmings={
   Mezzanine:[.115,.055,.461,.314,.038,.338,.252,.093],
   Windows:[.162,.083,.083,.083,.077,.077,.077,.077],
   Circle:[.034,.022,.061,.061,.103,.095,.095,.032],
   Panel:[.192,.026,.065,.065,.047,.081,.009,.02]
  }[key];
  bank.config.forEach((l,j)=>{
   const q=this.directData;
   q.lampEye.set([...l.eye,+l.ortho],j*4);
   q.lampX.set([...l.right,l.limit],j*4);
   q.lampY.set([...l.up,l.radius],j*4);
   q.lampAxis.set([...l.d,l.far],j*4);
   q.gate.set(l.aperture,4*j);
   q.energy.set([...scale(l.color,l.power*l.trim*trimmings[j]),l.cosine],j*4);
  });
  let walk=await inflate(field.a,field.points*8,field.grid);if(!valid())return;
  delete field.a;
  this.start=field.lightbox.slice(0,3);this.extent=field.dims.map(v=>v*field.cell);
  // The two house layouts share a navigation type, not an exposure preset.
  // The panel scene uses the low house lights and projector current.
  this.mode=key==='Panel'?3:field.mode;this.key=key;
  if(this.mode!==['Mezzanine','Windows','Circle','Panel'].indexOf(key))throw Error('场馆灯光模式无效。');
  if(g.getError()!==g.NO_ERROR)throw Error('光照数据未完整载入。');
  return {field,walk,views:packet.views,frame:packet.frame};
 }

 render(v,w,h,coarse,pass){
  const g=this.g;
  this.dims(w,h);
  if(!pass){
   this.metrics.rows=cull(v,this.parts,coarse,h);
   g.bindBuffer(g.ARRAY_BUFFER,this.buffers[2]);g.bufferData(g.ARRAY_BUFFER,this.rows,g.DYNAMIC_DRAW);
  }
  const offsets=[[0,0],[-.375,-.125],[.125,-.375],[.375,.125],[-.125,.375],[-.26,.236],[.26,-.236]];
  const trail=coarse&&this.motion!==false;
  const last=trail?this.history:null;
  const keep=last&&last.w===w&&last.h===h&&last.room===this.key&&
   dot(last.up,v.up)>.974&&dot(last.forward,v.forward)>.963&&
   Math.hypot(...minus(last.eye,v.pos))<.89&&Math.abs(Math.log(last.lens[0]/v.lens[0]))<.095;
  const tick=keep?(last.index+1)%6:0;
  const to=keep?1-last.buffer:pass%2;
  const dx=trail?offsets[0]:offsets[pass%offsets.length];
  let shift=plus(v.shift,[2*dx[0]/w,2*dx[1]/h]);
  g.viewport(0,0,w,h);g.bindFramebuffer(g.FRAMEBUFFER,this.passes[0]);
  g.enable(g.DEPTH_TEST);g.depthMask(true);g.disable(g.BLEND);
  g.clearDepth(1);g.clearColor(.83,.852,.872,0);g.clear(g.DEPTH_BUFFER_BIT|g.COLOR_BUFFER_BIT);
  g.useProgram(this.primary.o);
  const u=this.primary.u;
  g.uniform3fv(u.eye,v.pos);g.uniform3fv(u.right,v.right);g.uniform3fv(u.up,v.up);g.uniform3fv(u.forward,v.forward);
  g.uniform4fv(u.lens,v.lens);g.uniform2fv(u.shift,shift);
  g.uniform3fv(u.bottom,this.start);g.uniform3fv(u.extent,this.extent);
  const sample=(handle,i,t,target=g.TEXTURE_2D)=>{
   g.activeTexture(g.TEXTURE0+i);g.bindTexture(target,t);g.uniform1i(handle,i);
  };
  sample(u.swatches,0,this.stocks[0]);sample(u.probes,1,this.stocks[1],g.TEXTURE_3D);
  sample(u.garments,2,this.stocks[2],g.TEXTURE_2D_ARRAY);
  g.uniform1i(u.captureMode,this.reflecting?1:0);
  g.uniform1i(u.mirrored,!this.reflecting&&this.silver!==false&&(!coarse||this.motion!==false)?1:0);
  const samplers=[u.nearBox,u.middleBox,u.farBox];
  for(let j=0;j<3;j++){
   sample(samplers[j],3+j,this.stocks[3+j],g.TEXTURE_CUBE_MAP);
   const unit=this.shine[j];if(!unit)continue;
   g.uniform3fv(u['anchor'+j],unit.pos);g.uniform3fv(u['min'+j],unit.lo);g.uniform3fv(u['max'+j],unit.hi);
  }
  sample(u.direct,6,this.stocks[6],g.TEXTURE_2D_ARRAY);
  g.uniform1i(u.beamMode,this.shadows===false||coarse&&this.motion===false?0:coarse||this.reflecting?1:2);
  g.uniform1f(u.stepUV,this.mapDelta);
  for(const [name,taps] of Object.entries(this.directData))g.uniform4fv(u[name+'[0]'],taps);
  const baseEV=[-.24,.02,.34,.35][this.mode];
  let ev=clamp(((v.stop??baseEV)-baseEV)*[.24,.12,.668,.835][this.mode],-1.19,1.12);
  g.uniform1f(u.exposure,2**ev);
  g.uniform1i(u.scene,this.mode);g.uniform1i(u.coarse,coarse?1:0);
  g.uniform1i(u.glass,0);
  let glazing=false,drawn=0,calls=0;
  g.bindBuffer(g.ARRAY_BUFFER,this.buffers[2]);
  for(let p of this.parts){
   if(!(p.close+p.far))continue;
   if(p.glass&&!glazing){
    g.depthMask(false);g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);
    g.uniform1i(u.glass,1);glazing=true;
   }
   g.bindVertexArray(p.vao);
   if(p.close){
    if(p.attr!==p.offset){this.attribute(p.offset);p.attr=p.offset;}
    g.drawElementsInstanced(g.TRIANGLES,p.nh,p.type,p.idxH,p.close);
    drawn+=p.nh*p.close;calls++;
   }
   if(p.far){
    const n=p.offset+(p.k-p.far)*12;
    if(p.attr!==n){this.attribute(n);p.attr=n;}
    g.drawElementsInstanced(g.TRIANGLES,p.nf,p.type,p.idxF,p.far);
    drawn+=p.nf*p.far;calls++;
   }
  }
  g.depthMask(true);g.disable(g.DEPTH_TEST);g.disable(g.BLEND);
  const buf=this.films;
  g.bindFramebuffer(g.FRAMEBUFFER,this.passes[1+to]);g.useProgram(this.develop.o);g.bindVertexArray(this.full);
  const e=this.develop.u;
  sample(e.pigment,0,buf[0]);sample(e.depthMap,1,buf[1]);sample(e.axis,2,buf[2]);sample(e.previous,3,buf[4-to]);
  if(!coarse&&!this.reflecting){
   g.activeTexture(g.TEXTURE2);g.bindTexture(g.TEXTURE_2D,buf[2]);g.generateMipmap(g.TEXTURE_2D);
  }
  g.uniform4fv(e.lens,v.lens);g.uniform2fv(e.shift,shift);g.uniform2f(e.pitch,1/w,1/h);
  g.uniform1i(e.rawMode,this.reflecting?(this.mode>=2?1:2):0);
  g.uniform1i(e.iteration,pass);g.uniform1f(e.angle,(trail?tick:pass)*2.39996);g.uniform1i(e.coarse,coarse?1:0);
  g.uniform1i(e.reuse,keep?1:0);
  if(keep){
   const basis=[last.right,last.up,last.forward];
   const coordinates=x=>basis.map(y=>dot(x,y));
   g.uniformMatrix3fv(e.orientation,false,new Float32Array([v.right,v.up,scale(v.forward,-1)].flatMap(coordinates)));
   g.uniform3fv(e.translate,coordinates(minus(v.pos,last.eye)));
   g.uniform4f(e.projection,last.lens[0],last.lens[1],...last.shift);
  }
  this.history=trail?{room:this.key,w,h,eye:v.pos.slice(),forward:v.forward.slice(),right:v.right.slice(),up:v.up.slice(),lens:v.lens.slice(),shift,buffer:to,index:tick}:null;
  g.drawArrays(g.TRIANGLES,0,3);
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.useProgram(this.finish.o);
  const h0=this.finish.u;
  sample(h0.finished,0,buf[3+to]);g.uniform2f(h0.pitch,1/w,1/h);g.uniform1i(h0.coarse,coarse?1:0);
  g.uniform1i(h0.trimming,this.motion===false?0:keep?1:2);
  g.drawArrays(g.TRIANGLES,0,3);g.bindVertexArray(null);
  Object.assign(this.metrics,{drawn:drawn/3,calls,width:w,height:h,passes:pass+1,moving:coarse,reuse:!!keep});
 }
}
