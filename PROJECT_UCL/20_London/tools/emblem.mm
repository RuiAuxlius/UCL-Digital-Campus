// Campus suite. Vector originals for finder, help, and opening page.
#import <Cocoa/Cocoa.h>
#include <cmath>
#include <algorithm>
#include <vector>
#include <string>
using namespace std;
using P=NSPoint;
using B=NSBezierPath*;
NSColor* ink(int hex, double a=1.){
 return [NSColor colorWithSRGBRed:((hex>>16)&255)/255. green:((hex>>8)&255)/255. blue:(hex&255)/255. alpha:a];
}
B rect(double x,double y,double w,double h,double radius=0){
 return [NSBezierPath bezierPathWithRoundedRect:NSMakeRect(x,y,w,h) xRadius:radius yRadius:radius];
}
B dot(double x,double y,double r){return [NSBezierPath bezierPathWithOvalInRect:NSMakeRect(x-r,y-r,2*r,2*r)];}
void fill(B path,int col,double a=1.){[ink(col,a) setFill];[path fill];}
void gradient(B path,int top,int bot,double angle=90){
 auto g=[[NSGradient alloc]initWithStartingColor:ink(bot) endingColor:ink(top)];
 [g drawInBezierPath:path angle:angle];
}
void stroke(B path,double thick,int col,double a=1.){
 [ink(col,a)setStroke];path.lineWidth=thick;path.lineCapStyle=NSLineCapStyleRound;path.lineJoinStyle=NSLineJoinStyleRound;[path stroke];
}
B line(initializer_list<P> ps,bool polygon=false){
 auto b=[NSBezierPath bezierPath];
 for(auto z=ps.begin();z!=ps.end();z++){
  if(z==ps.begin())[b moveToPoint:*z];else[b lineToPoint:*z];
 }
 if(polygon)[b closePath];return b;
}
B arc(double x,double y,double w,double h){
 auto p=[NSBezierPath bezierPath];[p moveToPoint:P{x-w,y}];
 [p curveToPoint:P{x,y+h} controlPoint1:P{x-w,y+.58*h} controlPoint2:P{x-.51*w,y+h}];
 [p curveToPoint:P{x+w,y} controlPoint1:P{x+.51*w,y+h} controlPoint2:P{x+w,y+.58*h}];
 return p;
}
void dial(bool lab,int n){
 const bool small=n<60;
 const double r0=512;
 B mask=rect(96,96,832,832,179);
 [NSGraphicsContext saveGraphicsState];
 NSShadow* shadow=[NSShadow new];shadow.shadowColor=ink(0x0b1434,.34);
 shadow.shadowOffset=NSMakeSize(0,-17);shadow.shadowBlurRadius=31;[shadow set];
 fill(mask,0x152D34);
 [NSGraphicsContext restoreGraphicsState];
 [NSGraphicsContext saveGraphicsState];
 [mask addClip];
 if(lab){
  gradient(mask,0x174e50,0x0a172c,67);
  if(!small){
   for(double i=0;i<19;i++){
    stroke(line({{40,122+i*52},{984,122+i*52}}),1.85,0xB3DFC7,.13);
    stroke(line({{122+i*52,40},{122+i*52,984}}),1.85,0xB3DFC7,.13);
   }
  }
  double x=614,y=578;
  for(int i=0;i<7;i++)fill(dot(x,y,252-i*9),0xf1ba66,.026);
  gradient(dot(x,y,172),0xfff0ae,0xff7443,61);
  for(int j=0;j<13;j++){
   double a=M_PI*(.033+.078*j);
   double l=j%2?219:259;
   stroke(line({{x+203*cos(a),y+203*sin(a)},{x+l*cos(a),y+l*sin(a)}}),small?16:10,0xffde85,.93);
  }
  for(int i=6;i>=-4;i--){
   if(small&&abs(i)%2==0)continue;
   auto s=[NSBezierPath bezierPath];
   double v=i*44;
   [s moveToPoint:{20.,360.+v}];
   [s curveToPoint:P{444.-v*.32,439.+v*.94} controlPoint1:P{216.,314.+v*1.02} controlPoint2:P{317.-v*.29,317.+v*1.1}];
   [s curveToPoint:P{783.-v*.34,415.+v*.66} controlPoint1:P{550.-v*.19,513.+v*.92} controlPoint2:P{680.-v*.39,493.+v*.89}];
   [s curveToPoint:P{1050.,409.+v*.87} controlPoint1:P{881.-v*.31,360.+v*.68} controlPoint2:P{917.,334.+v*.89}];
   B b=[s copy];[b lineToPoint:P{1050.,0.}];[b lineToPoint:P{0.,0.}];[b closePath];
   if(i==0||i==2)fill(b,0x0c343E,i==2?.98:1.);
   if(i==-1)fill(b,0x0f2737,.99);
   stroke(s,small?29:12+2*(i==0),i>=3?0xf9f7ca:(i>0?0x8fe9cc:i>=-2?0x4bd6bd:0x34a0aa),i>=3?.52:1.);
  }
  fill(dot(393,400,24),0x08303c);fill(dot(393,400,15),0xfdf8d3);
 }else{
  gradient(mask,0x211b45,0xcf7153,76);
  gradient(dot(r0,486,295),0xfbf0c5,0xe99972,68);
  if(!small)for(P a:vector<P>{{234,684},{754,799},{788,742},{371,798},{278,748},{708,852},{222,802},{818,641},{570,848}})fill(dot(a.x,a.y,a.x==754?7.:3.8),0xffeebb,.888);
  int dark=0x171d36,glow=0xffc787,stone=0xfcebd0;
  auto b=arc(512,537,147,164);[b closePath];fill(b,dark);
  for(int k: {1,2,3})stroke(arc(512,524,k*40,163),small?7:5,0x8b7476,.759);
  fill(rect(484,676,56,42,3),dark);fill(rect(477,717,70,13,5),dark);
  stroke(line({{512,720},{512,834}}),small?16:9,dark);
  auto flag=[NSBezierPath bezierPath];[flag moveToPoint:P{515,824}];
  [flag curveToPoint:P{634,809} controlPoint1:P{568,850} controlPoint2:P{602,786}];
  [flag lineToPoint:P{637,754}];[flag curveToPoint:P{515,767} controlPoint1:P{575,735} controlPoint2:P{560,793}];
  [flag closePath];fill(flag,0xffd690);
  fill(rect(333,514,358,43,4),dark);
  fill(rect(47,0,945,452),dark);
  auto ped=line({{185,517},{512,618},{839,517},{817,468},{207,468}},true);
  fill(ped,dark);stroke(line({{184,516},{512,616},{840,516}}),small?18:11,stone);
  stroke(line({{213,497},{811,497}}),small?23:9,glow);
  for(double x:{48.,828.}){
   fill(rect(x,441,146,14),glow);fill(rect(x,409,146,6),0xe39676);
   if(!small)for(int k=0;k<3;k++)fill(rect(x+8+54*k,299,23,73,1),0x815e66,.83);
  }
  for(int i=0;i<10;i++){
   if(small&&i%3==1)continue;
   double x=241.55+i*60.1;
   fill(rect(x-22,458,44,16,4),stone);fill(rect(x-17,441,34,25,7),glow);
   gradient(rect(x-(small?18:13),267,small?36:26,181,6),stone,0xbe8572,83);
   fill(rect(x-19,256,38,16,3),stone);
  }
  for(int i=0;i<4;i++)fill(rect(211.-i*16,230.-i*18,602.+32.*i,9.,2),glow,1.-i*.18);
 }
 [NSGraphicsContext restoreGraphicsState];
 stroke(mask,3,0xffffff,.255);
}
int main(int argc,char** argv){@autoreleasepool{
 if(argc!=2)return 2;
 NSString* path=[NSString stringWithUTF8String:argv[1]];
 for(bool lab:{true,false})for(int w:{16,32,128,256,512})for(int scale:{1,2})@autoreleasepool{
  int n=w*scale;
  auto bmp=[[NSBitmapImageRep alloc]initWithBitmapDataPlanes:nullptr pixelsWide:n pixelsHigh:n bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
  auto ctx=[NSGraphicsContext graphicsContextWithBitmapImageRep:bmp];
  [NSGraphicsContext saveGraphicsState];NSGraphicsContext.currentContext=ctx;
  CGContextScaleCTM(ctx.CGContext,n/1024.,n/1024.);dial(lab,n);[NSGraphicsContext restoreGraphicsState];
  auto name=[NSString stringWithFormat:@"%@.iconset/icon_%dx%d%@.png",lab?@"Field":@"London",w,w,scale==2?@"@2x":@""];
  NSData* png=[bmp representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
  if(![png writeToFile:[path stringByAppendingPathComponent:name] atomically:YES])return 1;
 }
 return 0;
}}

