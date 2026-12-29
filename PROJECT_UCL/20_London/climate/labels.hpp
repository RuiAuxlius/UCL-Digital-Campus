#pragma once
#import <Cocoa/Cocoa.h>
#include "export.hpp"
namespace UCL {
static NSString* stringFrom(const std::string& q){return [NSString stringWithUTF8String:q.c_str()];}
static NSString* num(double value,int places=1){
 if(!std::isfinite(value))return @"—";
 return [NSString stringWithFormat:@"%.*f",places,value];
}
static NSColor* ink(uint32_t hex,float a=1.f){
 return [NSColor colorWithSRGBRed:((hex>>16)&255)/255. green:((hex>>8)&255)/255. blue:((hex&255)/255.) alpha:a];
}
enum :uint32_t {deep=0x10191f,earth=0x142229,card=0x19292f,rail=0x31434b,cream=0xf5eddb,white=0xecf4f2,
 grey=0x9aafba,quiet=0x8197a2,amber=0xf5be6c,mint=0x8bd5bf,ice=0x93bbed,rose=0xfa856e};
static NSFont* font(float size,int kind=0){
 switch(kind){
  case 1:return [NSFont systemFontOfSize:size weight:NSFontWeightSemibold];
  case 2:return [NSFont monospacedDigitSystemFontOfSize:size weight:NSFontWeightMedium];
  case 3:return [NSFont monospacedSystemFontOfSize:size weight:NSFontWeightRegular];
  case 4:return [NSFont fontWithName:@"Baskerville" size:size]?:[NSFont systemFontOfSize:size];
  default:return [NSFont systemFontOfSize:size];
 }
}
static void text(NSString* s,float x,float y,float size,uint32_t col,int weight=0,float align=0,float spacing=0){
 if(!s.length)return;
 NSDictionary* a=@{NSFontAttributeName:font(size,weight),NSForegroundColorAttributeName:ink(col),NSKernAttributeName:@(spacing)};
 CGFloat w=[s sizeWithAttributes:a].width;
 [s drawAtPoint:NSMakePoint(round(x-align*w),round(y)) withAttributes:a];
}
static void box(float x,float y,float w,float h,uint32_t c,float round=0,float alpha=1){
 [ink(c,alpha)setFill];
 if(!round)NSRectFill(NSMakeRect(x,y,w,h));
 else [[NSBezierPath bezierPathWithRoundedRect:NSMakeRect(x,y,w,h)xRadius:round yRadius:round]fill];
}
static void line(float x,float y,float u,float v,uint32_t c,float width=1,float alpha=1){
 auto b=[NSBezierPath bezierPath];b.lineWidth=width;[b moveToPoint:NSMakePoint(x,y)];[b lineToPoint:NSMakePoint(u,v)];
 [ink(c,alpha)setStroke];[b stroke];
}
static void dot(float x,float y,float r,uint32_t colour,float alpha=1){
 [ink(colour,alpha)setFill];[[NSBezierPath bezierPathWithOvalInRect:NSMakeRect(x-r,y-r,r*2,r*2)]fill];
}
static NSArray<NSString*>* sheetNames(){
 return @[@"风速  ·  水平切片",@"垂直速度",@"日照  ·  瞬时短波辐照",@"日总辐照量",@"等效直射日照时长",@"表面温度",@"背面传导热流",@"对流换热系数",@"天空可视率",@"表面材料"];
}
static NSArray<NSString*>* units(){
 return @[@"m/s",@"m/s",@"W/m²",@"kWh/m²",@"h",@"°C",@"W/m²",@"W/(m²·K)",@"",@" "];
}
static NSArray<NSString*>* captions(){
 return @[@"三维速度模，斜纹表示网格遮挡",@"正值上升，负值下沉",@"水平面直射与天空散射之和",@"全天短波总量，云量固定",@"按树冠透过率折算的全天时长",@"每个网格最上表面的温度",@"正值流入室内或深层土壤",@"取表面附近风速估计对流换热",@"水平半球的无遮挡比例",@"按可见三角面匹配材料组合"];
}
static const uint32_t seaL[]={0x102a40,0x194967,0x13777e,0x33a49b,0x95c589,0xe9d278,0xf89b57,0xe35033};
static const uint32_t dayL[]={0x263047,0x484365,0x84516d,0xba6265,0xe98253,0xf7ae54,0xf9d87d,0xfff4c3};
static const uint32_t wallL[]={0x1e3960,0x227e9a,0x6eb8be,0xc1d5cc,0xf0d495,0xe89657,0xc8573c,0x9a2442};
static const uint32_t symL[]={0x135b97,0x559ac2,0x99c7d3,0xd6e0dd,0xeae2ca,0xf0b970,0xdd7645,0xaa3030};
static const uint32_t matL[]={0xb6aa92,0x535c61,0x5b8460,0x9e5d52,0x424a5d,0xd3ccbe,0x86c1c5,0x8598a8,0x9e7456,0x317ba1};
static void rule(Sheet k,float2 values,float x,float y,float w){
 if(k==Tissue){
  for(int i=0;i<10;i++){
   float u=x+i%5*w/5,v=y+(i/5)*18;
   dot(u+4,v+7,4,matL[i]);
   NSString* shortName=@[@"石材",@"沥青",@"土壤",@"砖",@"板岩",@"混凝土",@"玻璃",@"金属",@"木材",@"水"][i];
   text(shortName,u+12,v-1,10,cream);
  }
  return;
 }
 const auto p=k==Vertical||k==Flux?symL:k==Speed||k==Convection||k==SkyView?seaL:k==Temperature?wallL:dayL;
 auto colors=[NSMutableArray<NSColor*> array];for(int i=0;i<8;i++)[colors addObject:ink(p[i])];
 [[[NSGradient alloc]initWithColors:colors]drawInRect:NSMakeRect(x,y+4,w,7) angle:0];
 for(int j=0;j<3;j++){
  float q=values.x+(values.y-values.x)*j*.5;
  text(num(q,fabs(q-round(q))>.01?1:0),x+w*j*.5,y+14,11,white,2,j*.5);
 }
}
static float onSheet(const Probe& v,Sheet k){
 if(!v.valid)return NAN;
 auto p=v.panel;
 switch(k){
  case Speed:return v.solid?NAN:v.speed();
  case Vertical:return v.solid?NAN:v.velocity.z;
  case AllSky:return p.rad.z;
  case Exposure:return v.day.z;
  case SunHours:return v.day.y;
  case Temperature:return p.state.x;
  case Flux:return p.state.y;
  case Convection:return p.state.w;
  case SkyView:return v.svf;
  case Tissue:return v.mat;
 }
 return NAN;
}
static NSString* measured(const Field& f,const Probe& v){
 if(!v.valid)return @"外部";
 if(f.daily()&&f.completedSky<f.skyIntervals)return @"积分中";
 if(v.solid&&f.mode<=Vertical)return @"固体";
 if(f.mode==Tissue)return stringFrom(matnamesCN[v.mat]);
 return [NSString stringWithFormat:@"%@ %@",num(onSheet(v,f.mode),f.mode==AllSky?0:f.mode==SkyView||f.mode==Vertical||f.mode==Exposure?2:1),units()[f.mode]];
}
struct LocalSite { const char* label;float x,y; };
static const LocalSite sites[]={
 {"Main Quad",0,-30},{"Wilkins",0,14.5},{"Gower St",.5,-69.32},{"Cruciform",0,-111.5},
 {"Physics",-60.3,36.5},{"Student Centre",35.36,73.3},{"Theatre",-.81,75.72},
 {"Donaldson",.0,41.61},{"25 Gordon St",-79.3,86.9},{"Garden",28.,43.},{"Terrace",-24.5,41.1},
 {"North Lodge",-6.,-62.8},{"South Lodge",4.88,-62.31},{"North Cloister",-25.,21.},
 {"South Cloister",29.6,21.5}};
}

