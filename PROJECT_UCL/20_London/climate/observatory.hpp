#pragma once
#include "labels.hpp"
namespace UCL {
struct Board {
 float2 probeA={0,-28},probeB={0,15.5};
 int wall[2]={-1,-1};
 Probe sensor(const Field& f,int j)const{
  return wall[j]>=0?f.facade(wall[j]):f.probe(j?probeB:probeA);
 }
 bool attach(const Field& f,float2 near,bool b,float radius){
  int index=f.nearestFacade(near,f.plane,radius);
  if(index<0)return false;
  wall[b]=index;
  auto v=f.facade(index);
  if(b){showB=true;probeB=v.xy;}else probeA=v.xy;
  return true;
 }
 // On a change of slice keep x/y fixed and snap only to a nearby face.
 // If the wall ends we retain the sensor at its actual, labelled z.
 void climb(const Field& f){
  for(int i=0;i<=int(showB);i++)if(wall[i]>=0)
   attach(f,i?probeB:probeA,i,.62f*f.e.head.dx);
 }
 bool label=true,paused=false,showB=false,table=false,realTime=false,fromFeed=false;
 bool isNorth=false;
 int frameRate=0,region=0,focus=0,chart=0;
 double epoch=0,rate=1;
 float gpuMs=0;
 string source="scenario";
 NSString* note=@"模拟情境    ·    非现场实测";
 NSString* hint=nil;
 NSRect map,foot,controls;
 CGFloat maxW=1260,maxH=820;
 void layout(float w,float h,Plan& plan){
  maxW=w;maxH=h;
  const float top=67,bar=29;
  float panel=(w>1260?318:w>1149?290:269),inspector=h>789?168:h>709?153:134;
  controls=NSMakeRect(w-panel,top,panel,h-top-bar);
  map=NSMakeRect(0,top,w-panel,h-top-bar-inspector);
  foot=NSMakeRect(0,NSMaxY(map),map.size.width,inspector);
  plan.size={float(map.size.width),float(map.size.height)};
 }
 void legend(const Field& f,float W,float H)const{
  float x=15,y=H-73;
  box(x,y,274,59,deep,9,.909);
  text(sheetNames()[f.mode],x+12,y+6,12,cream,1);text(units()[f.mode],x+260,y+7,11,mint,3,1.);
  rule(f.mode,f.range(),x+12,y+21,248);
  x=W-159;y=H-48;
  box(x,y,143,34,deep,8,.887);
  float m=f.plan.scaleBar(33);
  float n=m*W/f.plan.width;
  float x0=x+12;
  line(x0,y+18,x0+n,y+18,white,2);line(x0,y+12,x0,y+22,white,1.25);
  line(x0+n,y+12,x0+n,y+22,white,1.25);line(x0+n*.5f,y+15,x0+n*.5f,y+21,white);
  text([num(m,m<1?1:0) stringByAppendingString:@" m"],x+131,y+9,11,white,2,1.);
 }
 void compass(const Field& f,float x,float y)const{
  float2 k=f.plan.heading(gridVector(0)),n={-k.y,k.x};
  dot(x,y,30,deep,.85);dot(x,y,25,rail);dot(x,y,24,deep);
  for(int i=-1;i<=1;i+=2){
   auto p=[NSBezierPath bezierPath];
   [p moveToPoint:NSMakePoint(x+i*k.x*16,y+i*k.y*16)];
   [p lineToPoint:NSMakePoint(x+4*n.x,y+4*n.y)];
   [p lineToPoint:NSMakePoint(x-4*n.x,y-4*n.y)];
   [p closePath];[ink(i==1?amber:grey)setFill];[p fill];
  }
  text(@"N",x+20*k.x,y+20*k.y-6,10,cream,1,.5);
 }
 void placeTags(const Field& f,float W,float H,vector<NSRect> reserved)const{
  if(!label)return;
  for(auto& s:sites){
   float2 q=f.plan.fromWorld({s.x,s.y});
   if(q.x<18||q.x>W-18||q.y<35||q.y>H-28||!f.plan.inside({s.x,s.y},f.e.head))continue;
   NSString* str=stringFrom(s.label);
   float w=[str sizeWithAttributes:@{NSFontAttributeName:font(11,1)}].width+16,h=19;
   NSRect r=NSMakeRect(q.x-.5*w,q.y-9.5,w,h);
   if(r.origin.x<4||NSMaxX(r)>W-4)continue;
   bool ok=1;for(auto t:reserved)if(NSIntersectsRect(r,NSInsetRect(t,-8,-6))){ok=0;break;}
   if(!ok)continue;
   reserved.push_back(r);
   box(r.origin.x,r.origin.y,w,h,deep,4,.717);
   text(str,q.x,q.y-7.51,11,white,1,.5);
  }
 }
 void overlay(const Field& f)const{
  auto W=map.size.width,H=map.size.height;
  auto t=[NSAffineTransform transform];[NSGraphicsContext saveGraphicsState];
  [t translateXBy:map.origin.x yBy:map.origin.y];[t concat];
  NSRectClip(NSMakeRect(0,0,W,H));
  vector<NSRect> areas{{{9,10},{296,54}},{{W-93,6},{86,82}},{{10,H-80},{289,77}},{{W-164,H-53},{159,47}}};
  if(paused)areas.push_back(NSMakeRect(W*.5-46,17,92,25));
  for(int i=0;i<=int(showB);i++){
   auto u=f.plan.fromWorld(i?probeB:probeA);
   areas.push_back(NSMakeRect(u.x-12,u.y-12,24,24));
  }
  for(int i=0;i<=int(showB);i++){
   auto q=i?probeB:probeA;
   if(!f.plan.inside(q,f.e.head))continue;
   auto u=f.plan.fromWorld(q);auto g=sensor(f,i);
   uint32_t col=i?ice:amber;
   float x=u.x,y=u.y;
   if(x<0||x>W||y<0||y>H)continue;
   dot(x,y,9,deep,.817);dot(x,y,6,col);dot(x,y,3.1,deep);
   for(int k:{-1,1}){line(x+8*k,y,x+13*k,y,col,1.4);line(x,y+8*k,x,y+13*k,col,1.4);}
   NSString* str=[NSString stringWithFormat:@"%@  %@",g.facade>=0?(i?@"B   立面":@"A   立面"):(i?@"B":@"A"),measured(f,g)];
   float w=[str sizeWithAttributes:@{NSFontAttributeName:font(12,1)}].width+18;
   // Anchor each readout to its own sensor even on the full London map.
   float bx=0,by=0,best=1.e8f;
   int rank=0;
   for(int vertical:{-1,1,0,-2,2,-3,3})for(int side:{1,-1,0}){
    if(!vertical&&!side)continue;
    float cx=std::clamp(x+(side>0?15.f:side<0?-w-15.f:-w*.5f),7.f,float(W)-w-7.f);
    float cy=std::clamp(y+26.f*vertical-12.f,7.f,float(H)-31.f);
    auto r=NSMakeRect(cx,cy,w,24);
    float penalty=rank++;
    for(auto a:areas){
     auto intersection=NSIntersectionRect(r,NSInsetRect(a,-4,-4));
     penalty+=float(intersection.size.width*intersection.size.height)*100.f;
    }
    if(penalty<best){bx=cx;by=cy;best=penalty;}
   }
   if(best>=100.f)continue;
   float ex=std::clamp(x,bx,bx+w),ey=std::clamp(y,by,by+24);
   float l=std::hypot(ex-x,ey-y);
   if(l>18)line(x+10*(ex-x)/l,y+10*(ey-y)/l,ex,ey,col,1,.8);
   box(bx,by,w,24,deep,6,.92f);line(bx+1,by+5,bx+1,by+19,col,2);
   text(str,bx+9,by+4,12,col,1);
   areas.push_back(NSMakeRect(bx,by,w,24));
  }
  placeTags(f,W,H,areas);
  box(15,14,278,47,deep,8,.899);
  text(captions()[f.mode],27,20,12,cream,1);
  auto des=(f.mode<2)?[NSString stringWithFormat:@"切片 z = %.1f m    /    风场间距 %.1f m",f.plane,f.e.head.dx]:
    [NSString stringWithFormat:@"表面间距 %.2f m    /    日积算 %u/%u",f.e.head.ds,f.completedSky,f.skyIntervals];
  text(des,27,39,11,grey,2);
  compass(f,W-47,46);legend(f,W,H);
  if(paused){
   box(W*.5-46,17,92,25,deep,7,.908);
   text(@"模拟已暂停",W*.5,21,12,amber,1,.5);
  }
  if(f.e.alarms()){
   box(12,H*.5-17,270,34,deep,6);
   text(@"出现不稳定网格，请重置风场",24,H*.5-8,13,rose,1);
  }
  [NSGraphicsContext restoreGraphicsState];
 }
 void sectionGraph(const Field& f,const Probe& p,const Probe& q,float x,float y,float w,float h)const{
  float low=f.e.inputs.ext-6,high=f.e.inputs.ext+17;
  bool wind=f.mode<=Vertical;
  bool light=f.mode>=AllSky&&f.mode<=SunHours;
  if(wind){low=0;high=std::max(4.f,f.e.inputs.wind*2.15f);}
  else if(light){low=0;high=70;}
  else if(p.valid){
   low=std::min({p.panel.state.x,f.e.inputs.ext,f.e.inputs.room,f.e.inputs.ground,q.valid?q.panel.state.x:100.f})-1.75f;
   high=std::max({p.panel.state.x,f.e.inputs.ext,f.e.inputs.room,f.e.inputs.ground,q.valid?q.panel.state.x:-100.f})+1.75f;
  }
  for(int j=0;j<3;j++){
   float u=y+h*.5f*j;
   line(x,u,x+w,u,rail,1);
   text(num(high-(high-low)*j*.5,0),x-5,u-7,10,grey,2,1.);
  }
  if(light){
   auto a=f.e.inputs;float2 prev={};
   for(int i=0;i<=96;i++){
    a.utc=i*.25f;float2 u={x+w*(i/96.f),y+h-h*float(max(0.,solar(a).elev))/high};
    if(i)line(prev.x,prev.y,u.x,u.y,amber,1.8f);prev=u;
   }
   auto t=x+w*f.e.inputs.utc/24.f;
   line(t,y,t,y+h,white,1.25);
   text(@"00",x,y+h+4,10,grey,2);text(@"12 UTC",x+w*.5,y+h+4,10,grey,2,.5);text(@"24",x+w,y+h+4,10,grey,2,1.);
   return;
  }
  for(int i=0;i<=int(q.valid);i++){
   auto& sample=i?q:p;if(!sample.valid)continue;
   float2 prev={-1,-1};uint32_t c=i?ice:amber;
   for(int j=0;j<(wind?f.e.head.nz:8);j++){
    float u,v;
    if(wind){
     float z=(j+.5f)*f.e.head.dx;unsigned k=f.e.index(sample.cell,z);
     auto s=((float4*)f.e.flow.contents)[k];
     if(!s.w){prev.x=-1;continue;}
     v=simd_length(s.xyz);u=(j+.5f)/float(f.e.head.nz);
    }else{
     v=j<4?sample.distribution.outer[j]:sample.distribution.inner[j-4];u=(j+.5f)/8.f;
    }
    float2 loc={x+w*u,y+h*(1.f-clamp((v-low)/(high-low),0.f,1.f))};
    if(prev.x>=0)line(prev.x,prev.y,loc.x,loc.y,c,1.73);
    if(!wind)dot(loc.x,loc.y,2.23,c);
    prev=loc;
   }
  }
  if(wind){
   auto t=x+w*f.plane/(f.e.head.nz*f.e.head.dx);
   line(t,y,t,y+h,white,1.25);
   text(@"0 m",x,y+h+4,10,grey,2);
   text([num(f.e.head.nz*f.e.head.dx,0) stringByAppendingString:@" m"],x+w,y+h+4,10,grey,2,1.);
  }else{
   text(@"外侧  1",x,y+h+4,10,grey);text(@"8  背面",x+w,y+h+4,10,grey,0,1.);
  }
 }

 void dashboard(const Field& f)const{
  auto& e=f.e;
  auto t=foot.origin.y,w=foot.size.width,h=foot.size.height;
  box(0,t,w,h,deep);line(0,t,w,t,rail);
  CGFloat graph=w*.686,split=graph*.5;
  auto p=sensor(f,0);auto q=showB?sensor(f,1):Probe{};
  line(split,t+18,split,t+h-18,rail);line(graph,t+18,graph,t+h-18,rail);
  for(int a=0;a<2;a++){
   auto& v=a?q:p;
   float x=18+(a?split:0);
   uint32_t c=a?ice:amber;
   float dy=h*.162;
   if(!v.valid){
    text(a?@"B    比较测点":@"A    当前测点",x,t+14,12,c,1);
    text(a?@"⇧  点选第二个位置":@"请选择场内位置",x,t+14+dy*1.29,15,white,1);
    text(a?@"右键点击地图也可设置 B 点":@"点选地图任意位置放置探针",x,t+16+dy*2.48,12,grey);
    text(f.e.wallCount?@"⌥  点选外墙    F  对比立面":@"滚轮缩放    拖动平移",x,t+16+dy*3.38,12,grey);
    continue;
   }
   auto info=[NSString stringWithFormat:@"%c    %@    ·    z %.1f m",a?'B':'A',stringFrom(matnamesCN[v.mat]),v.height];
   if(v.facade>=0)info=[NSString stringWithFormat:@"%c   %@   ·   %.1f m",a?'B':'A',stringFrom(matnamesCN[v.mat]),v.height];
   text(info,x,t+14,12,c,1);
   text(v.facade>=0?[NSString stringWithFormat:@"立面 %03d°",int(lround(v.outward))%360]:[NSString stringWithFormat:@"%+.0f  %+.0f",v.xy.x,v.xy.y],x+split-28,t+14,11,grey,3,1.);
   text(measured(f,v),x,t+12+dy,21,white,2);
   NSString* u=v.solid?@"当前风场网格被遮挡":[NSString stringWithFormat:@"风速  %.2f m/s     垂直  %+.2f m/s",v.speed(),v.velocity.z];
   if(v.facade>=0&&!v.solid)u=[NSString stringWithFormat:@"墙前  %.2f m/s    垂直  %+.2f m/s",v.speed(),v.velocity.z];
   auto flux=[NSString stringWithFormat:@"短波  %.0f W/m²      温度  %.1f °C",v.panel.rad.z,v.panel.state.x];
   auto temp=[NSString stringWithFormat:@"传热  %+.1f W/m²     天空  %.0f%%",v.panel.state.y,v.svf*100];
   text(u,x,t+19+dy*2.07,12,grey,2);
   text(flux,x,t+19+dy*2.91,12,grey,2);
   text(temp,x,t+19+dy*3.75,12,grey,2);
  }
  text(f.mode<=Vertical?@"各高度风速  ·  m/s":(f.mode<=SunHours?@"太阳高度角  ·  °":@"材料内部温度  ·  °C"),graph+17,t+14,12,cream,1);
  sectionGraph(f,p,q,graph+43,t+43,w-graph-62,h-79);
 }
 void footer(const Field& f)const{
  auto& e=f.e;float y=maxH-29;auto u=solar(e.inputs);
  box(0,y,maxW,29,earth);line(0,y,maxW,y,rail,.8);
  uint32_t color=paused?amber:mint;
  dot(18,y+14.7,3,color);
  auto s=[NSString stringWithFormat:@"%@   ·   %d 步   /   %.1f s     热过程  %.1f min     日高  %.1f°    方位  %.1f°",paused?@"已暂停":@"运行中",e.ticks,e.fluidTime,e.thermalTime/60.,u.elev,u.bearing];
  text(s,28,y+6,11.3,grey,2);
  text(note,maxW-18,y+6,11,fromFeed?mint:grey,1,1.);
  if(hint)text(hint,maxW*.568,y+6,11.2,amber,0,.5f);
 }
};
}
