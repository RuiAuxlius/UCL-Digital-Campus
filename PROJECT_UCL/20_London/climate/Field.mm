// UCL Bloomsbury Field Lab. A single application, one command queue.
// No installation, telemetry, background work or connection on startup.
#import <Cocoa/Cocoa.h>
#import <MetalKit/MetalKit.h>
#import <QuartzCore/QuartzCore.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>
#include "observatory.hpp"
#include <optional>
using namespace UCL;
namespace {
enum SliderID {SpeedRef=0,DirectionRef,Slice,Tree,Date,Time,Cloud,Outdoor,Indoor,Ground,Insulation,Sliders};
struct Parameter {
 const char* title;const char* unit;double a,b,step;
};
const Parameter knobs[Sliders]={
 {"风速  10 m","m/s",0,18,.1},{"来向  北起","°",0,360,1},{"切片高度","m",0,52,.5},{"树冠阻力","%",0,100,1},
 {"日期","",1,365,1},{"时间  UTC","",0,23.9833333,.0166666667},{"云量","%",0,100,1},
 {"室外气温","°C",-10,42,.5},{"室内边界","°C",5,34,.5},{"深层土温","°C",0,28,.5},{"保温层","mm",15,240,1}};
static NSButton* button(NSString* title,id owner,SEL sel,NSString* hint){
 auto b=[NSButton buttonWithTitle:title target:owner action:sel];b.toolTip=hint;
 b.bezelStyle=NSBezelStyleRounded;b.font=font(12,1);
 b.focusRingType=NSFocusRingTypeExterior;
 return b;
}
static NSPopUpButton* menu(NSArray<NSString*>* items,id owner,SEL sel){
 auto c=[[NSPopUpButton alloc]initWithFrame:NSZeroRect pullsDown:NO];
 [c addItemsWithTitles:items];c.target=owner;c.action=sel;c.font=font(12);return c;
}
static void place(NSView* v,float x,float y,float w,float h=28){v.frame=NSMakeRect(round(x),round(y),round(w),round(h));}
static string libFolder;
}
@class Observatory;
@interface MapLayer : NSView
@property(nonatomic,weak) Observatory* owner;
@end
@interface Observatory : NSView <MTKViewDelegate> {
 @public
 std::unique_ptr<Field> session;
 Board board;
 MTKView* canvas;
 MapLayer* overlay;
 NSPopUpButton* sheet;
 NSPopUpButton* campus;
 NSPopUpButton* mode;
 NSPopUpButton* rate;
 NSSlider* drag[Sliders];
 NSButton *reset,*pause,*step,*fit,*align,*labels,*sky,*save,*writeData,*help,*advance,*meteo;
 int spinup,heatPending;
 bool moved,stepOnce,saving,initialised,shuttingDown;
 float2 mouseDown,prior;
 double lastPaint,frequencyTime,updateUI,lastNote;
 int tickCount;
 CGFloat infoY[3],rowY[Sliders],rowH;
 bool testing;
 int requestID;
}
-(instancetype)initAt:(NSRect)r folder:(NSString*)root test:(BOOL)test;
-(void)resetAll:(id)sender;
-(void)reframe;
-(void)refresh;
-(void)picked:(float2)w second:(bool)b;
-(void)help:(id)sender;
-(void)saveMap:(id)sender;
-(void)exportFields:(id)sender;
-(void)weather:(id)sender;
-(void)tick:(BOOL)visible;
-(void)drawOverlay;
-(void)region:(id)sender;
-(void)selectSheet:(id)sender;
-(void)slide:(NSSlider*)sender;
-(void)validateUI:(NSString*)dir;
@end
@implementation MapLayer
-(BOOL)isFlipped{return YES;}
-(BOOL)isOpaque{return NO;}
-(NSView*)hitTest:(NSPoint)p{return nil;}
-(void)drawRect:(NSRect)rect{[self.owner drawOverlay];}
@end
@implementation Observatory
-(BOOL)isFlipped{return YES;}
-(BOOL)acceptsFirstResponder{return YES;}
-(BOOL)isOpaque{return YES;}
-(instancetype)initAt:(NSRect)r folder:(NSString*)root test:(BOOL)test{
 if(!(self=[super initWithFrame:r]))return nil;
 testing=test;
 [self setWantsLayer:YES];self.layer.backgroundColor=ink(deep).CGColor;
 self.appearance=[NSAppearance appearanceNamed:NSAppearanceNameDarkAqua];
 id<MTLDevice> d=MTLCreateSystemDefaultDevice();
 session=std::make_unique<Field>(root.UTF8String,d);
 canvas=[[MTKView alloc]initWithFrame:r device:d];
 canvas.colorPixelFormat=MTLPixelFormatBGRA8Unorm;
 canvas.framebufferOnly=YES;canvas.paused=YES;
 canvas.enableSetNeedsDisplay=NO;
 canvas.preferredFramesPerSecond=30;canvas.autoResizeDrawable=YES;
 [self addSubview:canvas];
 overlay=[[MapLayer alloc]initWithFrame:self.bounds];
 overlay.wantsLayer=YES;overlay.owner=self;
 [self addSubview:overlay];
 campus=menu(@[@"Main Quad",@"Bloomsbury",@"伦敦周边"],self,@selector(region:));
 campus.toolTip=@"切换数值模型范围，同时重置初值";
 sheet=menu(sheetNames(),self,@selector(selectSheet:));
 mode=menu(@[@"无矢量",@"风迹",@"箭头",@"箭头与风迹"],self,@selector(vectors:));[mode selectItemAtIndex:1];
 rate=menu(@[@"定日照 · 慢速",@"定日照 · 常速",@"随日照 · 30 min/s",@"随日照 · 2 h/s"],self,@selector(clockMode:));
 [rate selectItemAtIndex:1];
 reset=button(@"重置",self,@selector(resetAll:),@"恢复初始参数、风场和温度");
 pause=button(@"暂停",self,@selector(play:),@"空格键切换模拟");
 step=button(@"单步",self,@selector(single:),@"一次流体步和一次热步");
 fit=button(@"全图",self,@selector(fit:),@"0   显示整个计算区域");
 align=button(@"北向",self,@selector(orient:),@"N   校园轴线与北向之间切换");
 labels=button(@"地名",self,@selector(labels:),@"L   切换地名");
 sky=button(@"此刻",self,@selector(now:),@"使用电脑日期和当前 UTC，不访问网络");
 save=button(@"存图",self,@selector(saveMap:),@"保存带图例的高清 PNG");
 writeData=button(@"导出数据",self,@selector(exportFields:),@"保存 CSV、边界条件和三维场数据");
 help=button(@"说明",self,@selector(help:),@"键位、单位与近似");
 advance=button(@"热过程 +1 h",self,@selector(warm:),@"固定当前辐射和边界，推进 60 个一分钟的热传导步");
 meteo=button(@"天气模型",self,@selector(weather:),@"按需读取 Bloomsbury 的天气模型边界条件");
 for(NSView* n in @[campus,sheet,mode,rate,reset,pause,step,fit,align,labels,sky,save,writeData,help,advance,meteo])
  [self addSubview:n];
 for(int j=0;j<Sliders;j++){
  auto& k=knobs[j];auto b=[NSSlider sliderWithValue:k.a minValue:k.a maxValue:k.b target:self action:@selector(slide:)];
  b.tag=j;b.continuous=YES;b.controlSize=NSControlSizeSmall;
  b.trackFillColor=ink(j<4?mint:j<7?amber:rose);
  b.toolTip=stringFrom(k.title);[b setAccessibilityLabel:b.toolTip];
  drag[j]=b;[self addSubview:b];
 }
 [self region:campus];[self reframe];[self fit:nil];
 initialised=true;
 canvas.delegate=self;
 if(!testing)canvas.paused=NO;
 return self;
}
-(NSView*)hitTest:(NSPoint)p{
 if(initialised&&NSPointInRect([self convertPoint:p fromView:self.superview],board.map))return self;
 return [super hitTest:p];
}
-(void)resizeSubviewsWithOldSize:(NSSize)old{
 [super resizeSubviewsWithOldSize:old];if(initialised)[self reframe];
}
-(void)reframe{
 if(!session)return;
 auto& f=*session;
 auto frame=self.bounds;
 [CATransaction begin];[CATransaction setDisableActions:YES];
 board.layout(frame.size.width,frame.size.height,f.plan);
 auto panel=board.controls;auto W=board.maxW,H=board.maxH;auto M=board.map.size.width;
 canvas.frame=board.map;overlay.frame=frame;
 float px=panel.origin.x+15,pw=panel.size.width-30;
 float first=M<841?196:232,cw=M<841?115:126;
 place(campus,first,20,cw);place(sheet,first+cw+3,20,171);
 float x=first+cw+184;
 for(NSButton* b in @[fit,align,labels]){place(b,x,20,54);x+=55;}
 place(mode,px-2,16,pw*.42,34);place(rate,px+pw*.42+1,16,pw*.58+2,34);
 float y=panel.origin.y+11;float sum=(panel.size.height-11-89-92);
 rowH=sum/float(Sliders);
 for(int j=0;j<Sliders;j++){
  if(j==0||j==4||j==7){
   infoY[j==0?0:j==4?1:2]=y;y+=29;
  }
  rowY[j]=y;
  place(drag[j],px-2,y+rowH-18,pw+4,16);
  y+=rowH;
 }
 place(sky,px+pw-53,infoY[1]+2,55,24);
 place(advance,px+pw-105,infoY[2]+2,107,24);
 float by=NSMaxY(panel)-84;
 for(int i=0;i<3;i++)place(@[pause,step,reset][i],px-2+(pw+4)/3*i,by,(pw+3)/3-1,30);
 place(meteo,px-2,by+36,pw*.38+1,29);
 place(help,px+pw*.38+1,by+36,pw*.237,29);
 place(writeData,px+pw*.617+2,by+36,pw*.383,29);
 place(save,M-63,20,56);
 [CATransaction commit];
 [self refresh];
}
-(void)refresh{
 [self setNeedsDisplay:YES];[overlay setNeedsDisplay:YES];
}
-(void)drawOverlay{if(!initialised||!session||!session->frames)return;board.overlay(*session);}
-(void)drawRect:(NSRect)dirty{
 box(0,0,self.bounds.size.width,self.bounds.size.height,earth);
 if(!session)return;
 auto& f=*session;auto& e=f.e;auto& p=e.inputs;
 auto r=board.controls;float x=r.origin.x+17,x1=NSMaxX(r)-18;
 box(0,0,board.maxW,67,deep);
 box(r.origin.x,67,r.size.width,r.size.height,earth);
 line(0,66.5,board.maxW,66.5,rail,.9);
 text(@"FIELD LAB",18,10,23,cream,4,0,1.23);
 text(@"UCL   /   校园微气候",19,39,11,mint,1,0,1.04);
 line(r.origin.x,0,r.origin.x,NSMaxY(r),rail,.8);
 for(int i=0;i<3;i++){
  auto y=infoY[i]+3;auto c=i==0?mint:i==1?amber:rose;
  if(i)line(x,y-3,x1,y-3,rail,.79);
  text(@[@"01     风场与树冠",@"02     太阳与云层",@"03     热传导"][i],x,y+2,12,c,1,0,.62);
  if(i==0)text([NSString stringWithFormat:@"%d × %d × %d",e.uniform.n.x,e.uniform.n.y,e.uniform.n.z],x1,y+3,10,grey,3,1.);
 }
 for(int j=0;j<Sliders;j++){
  auto& k=knobs[j];float y=rowY[j]+max(0.f,float(rowH-42)*.26f);
  text(stringFrom(k.title),x,y,12,white);
  NSString* value=nil;
  if(j==Date)value=stringFrom(dateISO(p));
  else if(j==Time)value=stringFrom(clockISO(p.utc));
  else {
   NSString *unit=stringFrom(k.unit);
   NSString *gap=([unit isEqual:@"%"]||[unit isEqual:@"°"])?@"":@" ";
   value=[NSString stringWithFormat:@"%@%@%@",num(drag[j].doubleValue,j==Slice||k.step<1?1:0),gap,unit];
  }
  text(value,x1,y,12,j<4?mint:j<7?amber:rose,2,1.);
 }
 if(f.frames){board.dashboard(f);board.footer(f);}
}


// Controls express SI values except for the sliders marked %, UTC and mm.
-(void)sync{
 auto& f=*session;
 auto a=f.e.inputs;
 drag[Date].maxValue=365+leap(a.year);
 drag[Slice].minValue=f.e.head.dx*.5;
 drag[Slice].maxValue=(f.e.head.nz-.5)*f.e.head.dx;
 double v[]={a.wind,a.from,f.plane,a.canopy*100.,double(a.day),double(a.utc),a.cloud*100.,a.ext,a.room,a.ground,a.insulation*1000.};
 for(int i=0;i<Sliders;i++)if(fabs(drag[i].doubleValue-v[i])>.000016)drag[i].doubleValue=v[i];
 pause.title=board.paused?@"继续":@"暂停";
 step.enabled=board.paused;advance.enabled=!heatPending;
 labels.state=board.label?NSControlStateValueOn:NSControlStateValueOff;
 align.title=board.isNorth?@"校轴":@"北向";
}
-(void)hint:(NSString*)message{
 board.hint=message;lastNote=seconds();[self refresh];
}
-(void)manual{
 board.fromFeed=false;
 board.note=@"模拟情境    ·    非现场实测";
 board.source="scenario";
 ++requestID;meteo.enabled=YES;
}
-(void)region:(id)sender{
 auto& f=*session;
 board.region=int(campus.indexOfSelectedItem);
 Inputs a=f.e.inputs;
 f.region((const char*[]){"quad","campus","london"}[board.region],a);
 board.wall[0]=board.wall[1]=-1;
 f.plan.north(board.isNorth);f.plan.fit(f.e.head);
 spinup=160;heatPending=0;
 if(!f.plan.inside(board.probeA,f.e.head))board.probeA={0,-28};
 if(!f.plan.inside(board.probeB,f.e.head))board.showB=false;
 [self sync];[self refresh];
}
-(void)slide:(NSSlider*)knob{
 auto& f=*session;
 Inputs a=f.e.inputs;
 auto j=knob.tag;auto& k=knobs[j];
 float v=round(knob.doubleValue/k.step)*k.step;
 switch(j){
  case SpeedRef:a.wind=v;break;case DirectionRef:a.from=v;break;
  case Slice:f.height(v);board.climb(f);break;case Tree:a.canopy=.01f*v;break;
  case Date:a.day=roundf(v);break;case Time:a.utc=min(v,23.983334f);break;
  case Cloud:a.cloud=v*.01f;break;case Outdoor:a.ext=v;break;
  case Indoor:a.room=v;break;case Ground:a.ground=v;break;case Insulation:a.insulation=v*.001f;break;
 }
 if(j==Date||j==Time||j==Cloud){
  a.meteoDHI=a.meteoDNI=-1;
  if(j!=Cloud&&rate.indexOfSelectedItem>1)[rate selectItemAtIndex:1];
 }
 if(j==SpeedRef||j==DirectionRef||j==Date||j==Time||j==Cloud||j==Outdoor){
  if(board.fromFeed&&a.meteoDNI>=0){board.note=@"Open-Meteo 辐射    ·    参数已修改";board.source="modified with Open-Meteo radiation";}
  else [self manual];
 }
 f.set(a);
 if(f.needsWind)spinup=160;
 if(j==Insulation)[self hint:@"保温改变，热场已重置"];
 [self sync];[self refresh];
}
-(void)selectSheet:(id)sender{
 session->mode=Sheet(sheet.indexOfSelectedItem);[self refresh];
}
-(void)vectors:(id)sender{session->arrowsMode=int(mode.indexOfSelectedItem);[self refresh];}
-(void)clockMode:(id)sender{
 if(rate.indexOfSelectedItem>=2){
  if(board.fromFeed){
   board.note=@"Open-Meteo 边界    ·    日照由模型推算";
   board.source="Open-Meteo atmosphere, simulated sky";
  }
  [self hint:@"太阳跟随热时间"];
 }
 [self refresh];
}
-(void)resetAll:(id)sender{
 [self manual];session->set(Inputs{});session->height(1.5);board.climb(*session);session->reset();
 [rate selectItemAtIndex:1];heatPending=0;spinup=160;
 [self hint:@"初值已复原"];[self sync];
}
-(void)play:(id)sender{board.paused=!board.paused;[self sync];[self refresh];}
-(void)single:(id)sender{
 board.paused=true;stepOnce=true;
 [self sync];[self refresh];
}
-(void)warm:(id)sender{if(!heatPending)heatPending=60;[self sync];}
-(void)fit:(id)sender{session->plan.fit(session->e.head);[self refresh];}
-(void)orient:(id)sender{
 board.isNorth=!board.isNorth;session->plan.north(board.isNorth);
 [self sync];[self refresh];
}
-(void)labels:(id)sender{board.label=!board.label;[self sync];[self refresh];}
-(void)date:(NSDate*)date input:(Inputs*)a{
 time_t t=(time_t)[date timeIntervalSince1970];
 tm utc{};gmtime_r(&t,&utc);
 a->year=utc.tm_year+1900;a->day=utc.tm_yday+1;a->utc=utc.tm_hour+utc.tm_min/60.f;
 a->meteoDHI=a->meteoDNI=-1;
}
-(void)now:(id)sender{
 auto a=session->e.inputs;
 [self date:[NSDate date] input:&a];
 session->set(a);[rate selectItemAtIndex:1];[self manual];[self sync];[self hint:@"已读取电脑时钟  ·  UTC"];
}
-(float2)point:(NSEvent*)event{
 NSPoint p=[self convertPoint:event.locationInWindow fromView:nil];
 return {float(p.x-board.map.origin.x),float(p.y-board.map.origin.y)};
}
-(void)picked:(float2)where second:(bool)second{
 auto pt=session->plan.toWorld(where);
 if(!session->plan.inside(pt,session->e.head)){[self hint:@"请选择计算域内的点"];return;}
 board.wall[second]=-1;
 if(second){board.probeB=pt;board.showB=true;}else board.probeA=pt;
 [self refresh];
}
-(void)facade:(float2)where second:(bool)second{
 auto& f=*session;
 if(!f.e.wallCount){[self hint:@"切到主庭院或校区可读取立面"];return;}
 float radius=std::clamp(14.f*f.plan.width/f.plan.size.x,1.75f*f.e.head.dx,8.f*f.e.head.dx);
 if(!board.attach(f,f.plan.toWorld(where),second,radius)){
  [self hint:@"附近没有该高度的外墙，试试降低切片"];return;
 }
 [self hint:second?@"B  已附着外墙":@"A  已附着外墙"];
 [self refresh];
}
-(void)compareWalls{
 auto& f=*session;
 if(!f.e.wallCount){[self hint:@"切到主庭院或校区可对比外墙"];return;}
 f.height(9.4f);
 float y=board.region?-20.25f:-19.25f;
 bool a=board.attach(f,{-45.1f,y},false,4.f);
 bool b=board.attach(f,{46.14f,y},true,4.f);
 [sheet selectItemAtIndex:Temperature];[self selectSheet:nil];
 f.plan.fit(f.e.head);
 [self hint:a&&b?@"北翼与南翼  ·  ↑ ↓ 调整取样高度":@"未能对齐两处立面"];
 [self sync];[self refresh];
}
-(void)mouseDown:(NSEvent*)event{
 [self.window makeFirstResponder:self];
 mouseDown=prior=[self point:event];moved=false;
}
-(void)mouseDragged:(NSEvent*)event{
 float2 to=[self point:event];if(!moved&&simd_length(mouseDown-to)<2.5)return;
 moved=true;session->plan.pan(prior,to);prior=to;
 session->plan.keep(session->e.head);
 [self refresh];
}
-(void)mouseUp:(NSEvent*)event{
 if(moved)return;
 float2 p=[self point:event];
 if(event.clickCount>1)session->plan.zoom(p,.581f,session->e.head);
 if(event.modifierFlags&NSEventModifierFlagOption)[self facade:p second:bool(event.modifierFlags&NSEventModifierFlagShift)];
 else [self picked:p second:bool(event.modifierFlags&NSEventModifierFlagShift)];
}
-(void)rightMouseDown:(NSEvent*)event{if(event.modifierFlags&NSEventModifierFlagOption)[self facade:[self point:event] second:true];else [self picked:[self point:event] second:true];}
-(void)scrollWheel:(NSEvent*)event{
 float dy=event.scrollingDeltaY*(event.hasPreciseScrollingDeltas?.004f:.077f);
 session->plan.zoom([self point:event],expf(clamp(-dy,-.4f,.4f)),session->e.head);
 [self refresh];
}
-(void)magnifyWithEvent:(NSEvent*)event{
 session->plan.zoom([self point:event],expf(-event.magnification),session->e.head);
 [self refresh];
}
-(void)keyDown:(NSEvent*)ev{
 NSString* str=ev.charactersIgnoringModifiers.lowercaseString;
 if(!str.length)return;
 unichar c=[str characterAtIndex:0];
 if(c>='1'&&c<='9'){
  [sheet selectItemAtIndex:c-'1'];[self selectSheet:nil];return;
 }
 switch(c){
  case ' ':if(!ev.isARepeat)[self play:nil];return;
  case '.':[self single:nil];return;case 'h':[self help:nil];return;
  case 'f':[self compareWalls];return;
  case 'l':[self labels:nil];return;case 'n':[self orient:nil];return;
  case '0':[self fit:nil];return;case 'r':[self resetAll:nil];return;
  case 't':[self now:nil];return;case 'm':[sheet selectItemAtIndex:9];[self selectSheet:nil];return;
  case 'w':[mode selectItemAtIndex:(mode.indexOfSelectedItem+1)%4];[self vectors:nil];return;
  case 27:board.showB=false;[self refresh];return;
  case '-':case '=':case '+':session->plan.zoom(session->plan.size*.5,c=='-'?1.2:.83333,session->e.head);[self refresh];return;
  case NSLeftArrowFunctionKey:case NSRightArrowFunctionKey:
   drag[Time].doubleValue=fmod(drag[Time].doubleValue+(c==NSLeftArrowFunctionKey?23.75:.25),24.);
   [self slide:drag[Time]];return;
  case NSUpArrowFunctionKey:case NSDownArrowFunctionKey:
   drag[Slice].doubleValue+=session->e.head.dx*(c==NSUpArrowFunctionKey?1:-1);
   [self slide:drag[Slice]];return;
  default:[super keyDown:ev];
 }
}
-(void)mtkView:(MTKView*)view drawableSizeWillChange:(CGSize)size{[self refresh];}
-(void)drawInMTKView:(MTKView*)view{
 if(!initialised||shuttingDown||saving||self.window.isMiniaturized)return;
 if(!NSThread.isMainThread){dispatch_async(dispatch_get_main_queue(),^{[self drawInMTKView:self->canvas];});return;}
 @autoreleasepool{
  try{[self tick:YES];}
  catch(const exception& err){
   board.paused=true;canvas.paused=YES;[self sync];
   [self hint:@"Metal 运行中断"];
   NSAlert* a=[NSAlert new];a.messageText=@"计算中断";a.informativeText=stringFrom(err.what());
   if(self.window)[a beginSheetModalForWindow:self.window completionHandler:nil];
  }
 }
}
-(void)tick:(BOOL)visible{
 if(!session||saving||shuttingDown)return;
 auto& f=*session;
 double now=seconds();
 const float dt=float(clamp(now-lastPaint,.005,.1));
 bool expired=board.hint&&now-lastNote>3.5;
 if(expired){board.hint=nil;[self refresh];}
 if(visible&&board.paused&&f.frames>0&&!heatPending&&!stepOnce&&!f.needsSun&&!f.needsWind&&!f.needsHeat&&!f.needsPaths&&f.completedSky==f.skyIntervals&&now-lastPaint<.06&&!self.needsDisplay)return;
 MTLRenderPassDescriptor *pass=visible?canvas.currentRenderPassDescriptor:nil;
 if(visible&&!pass)return;
 Cmd cmd=[f.e.queue commandBuffer];
 ClockRate run{};
 bool active=!board.paused;
 int clock=(int)rate.indexOfSelectedItem;
 run.windSteps=!active?0:(clock==0?1:2);
 if(spinup>0&&active){
  run.windSteps=min(spinup,7);spinup-=run.windSteps;
 }
 run.sunMoves=active&&clock>=2;
 run.heatSteps=!active?0:clock==3?4:1;
 run.heatSeconds=clock==0?3.f:clock==1?15.f:60.f;
 if(stepOnce){run.windSteps=run.heatSteps=1;run.sunMoves=clock>=2;stepOnce=false;}
 if(heatPending>0){
  int n=min(8,heatPending);heatPending-=n;run.heatSteps=n;
  run.heatSeconds=60;run.sunMoves=false;
  if(!heatPending){[self hint:@"已推进一小时"];[self sync];}
 }
 run.skySteps=f.daily()?4:2;
 f.advance(cmd,run);
 CGFloat scale=visible?canvas.drawableSize.width/max(1.,canvas.frame.size.width):1.;
 int nx=visible?int(canvas.drawableSize.width):int(board.map.size.width);
 int ny=visible?int(canvas.drawableSize.height):int(board.map.size.height);
 float travel=testing?.052f:dt*1.36f;
 f.prepare(nx,ny,scale,travel);
 if((active||f.particleTime<.00001||run.windSteps>0)&&f.mode<=Vertical&&(f.arrowsMode&1)){
  f.streaks(cmd);f.particleTime+=travel;
 }
 if(visible){f.draw(cmd,pass);[cmd presentDrawable:canvas.currentDrawable];}
 f.finish(cmd);
 lastPaint=now;board.gpuMs=f.lastGPU;
 ++tickCount;
 if(now-frequencyTime>1.){board.frameRate=int(tickCount/max(.05,now-frequencyTime));frequencyTime=now;tickCount=0;}
 if(visible&&(now-updateUI>.102||run.sunMoves||self.needsDisplay)){
  [self sync];[self refresh];updateUI=now;
 }
}


-(BOOL)consume:(NSData*)bytes{
 if(!bytes.length)return NO;
 NSDictionary* obj=[NSJSONSerialization JSONObjectWithData:bytes options:0 error:nil];
 if(![obj isKindOfClass:NSDictionary.class])return NO;
 NSDictionary* r=obj[@"current"];
 NSDictionary* u=obj[@"current_units"];
 if(![r isKindOfClass:NSDictionary.class]||![u isKindOfClass:NSDictionary.class])return NO;
 if(![u[@"time"]isEqual:@"unixtime"]||![u[@"wind_speed_10m"]isEqual:@"m/s"]||![u[@"temperature_2m"]isEqual:@"°C"]||
   ![u[@"cloud_cover"]isEqual:@"%"]||![u[@"wind_direction_10m"]isEqual:@"°"]||
   ![u[@"direct_normal_irradiance_instant"]isEqual:@"W/m²"]||![u[@"diffuse_radiation_instant"]isEqual:@"W/m²"])return NO;
 for(NSString* key in @[@"time",@"temperature_2m",@"cloud_cover",@"wind_speed_10m",@"wind_direction_10m",@"direct_normal_irradiance_instant",@"diffuse_radiation_instant"]){
  id value=r[key];
  if(![value isKindOfClass:NSNumber.class]||!isfinite([value doubleValue]))return NO;
 }
 auto& f=*session;
 Inputs a=f.e.inputs;
 auto when=[r[@"time"]doubleValue];
 if(when<1672531200||when>4102444800)return NO;
 [self date:[NSDate dateWithTimeIntervalSince1970:when] input:&a];
 a.wind=[r[@"wind_speed_10m"]floatValue];a.from=[r[@"wind_direction_10m"]floatValue];
 a.cloud=[r[@"cloud_cover"]floatValue]*.01f;
 a.ext=[r[@"temperature_2m"]floatValue];
 a.meteoDNI=[r[@"direct_normal_irradiance_instant"]floatValue];
 a.meteoDHI=[r[@"diffuse_radiation_instant"]floatValue];
 if(a.wind<0||a.wind>knobs[SpeedRef].b||a.ext<knobs[Outdoor].a||a.ext>knobs[Outdoor].b||
    a.from<0||a.from>360||a.cloud<0||a.cloud>1.0000001||a.meteoDNI<0||a.meteoDNI>1680||a.meteoDHI<0||a.meteoDHI>1680)return NO;
 f.set(a);f.reset();spinup=160;heatPending=0;board.fromFeed=true;
 [rate selectItemAtIndex:1];
 board.source="Open-Meteo, current gridded model at "+dateISO(a)+" "+clockISO(a.utc)+" UTC";
 board.note=[NSString stringWithFormat:@"Open-Meteo   ·   %@ UTC   ·   格网天气",stringFrom(clockISO(a.utc))];
 [self sync];[self hint:@"边界已更新"];return YES;
}
-(void)weather:(id)sender{
 if(!meteo.enabled)return;
 [self hint:@"正在读取天气网格"];meteo.enabled=NO;
 int tag=++requestID;
 auto u=[NSURL URLWithString:@"https://api.open-meteo.com/v1/forecast?latitude=51.52466&longitude=-0.13370&current=temperature_2m,cloud_cover,wind_speed_10m,wind_direction_10m,direct_normal_irradiance_instant,diffuse_radiation_instant&wind_speed_unit=ms&timezone=GMT&timeformat=unixtime"];
 auto req=[NSURLRequest requestWithURL:u cachePolicy:NSURLRequestReloadIgnoringLocalCacheData timeoutInterval:12.];
 __weak Observatory* weak=self;
 [[NSURLSession.sharedSession dataTaskWithRequest:req completionHandler:^(NSData* bytes,NSURLResponse* res,NSError* err){
  dispatch_async(dispatch_get_main_queue(),^{
   Observatory* v=weak;
   if(!v||v->shuttingDown||tag!=v->requestID)return;
   v->meteo.enabled=YES;
   if(err||![res isKindOfClass:NSHTTPURLResponse.class]||[(NSHTTPURLResponse*)res statusCode]!=200||
      bytes.length>102400||![v consume:bytes])[v hint:@"天气不可用，已保留原参数"];
  });
 }]resume];
}
-(void)help:(id)sender{
 NSAlert* a=[NSAlert new];
 a.messageText=@"Field Lab   /   UCL Bloomsbury";
 a.informativeText=@"点选放置测点 A，按住 Shift 再点或右键放置 B，Esc 隐藏 B。拖动、滚轮、捏合或双击浏览。0 恢复全图，N 切换北向，L 显示地名。\n\n在庭院和校区按 F 对比南北两翼。按住 Option 点选靠近当前切片高度的墙面，配合 Shift 可放置 B。↑ ↓ 沿墙换高度，墙面终止时保留最后一个有效测点。读数显示立面高度与朝向，风速取墙前空气网格。普通点击恢复水平面。\n\n1–9 与 M 切换图层。W 切换风迹和矢量。↑ ↓ 换高度，← → 每次调 15 分钟。T 读取本机时间，全年使用 UTC。空格暂停，句点单步，R 恢复初值。\n\n流体与热传导独立计时。随日照模式按热过程改动太阳位置。屏幕显示风场切片距主庭院地面高度。底图为俯视投影，立面测点单独计算。热传导沿厚度分 8 层，正向热流指向室内或地层。日积算固定当前云量。\n\n天气模型仅在点击时请求 UCL 经纬度处的 Open-Meteo 格点数据，数据不是校内测站观测。使用估计的材料与边界，适用于教学探索。\n\n几何取自 PROJECT UCL。含 © OpenStreetMap contributors、英国 Environment Agency 与 OS 开放数据。天气由 Open-Meteo 提供。";
 [a addButtonWithTitle:@"继续"];[a addButtonWithTitle:@"数据来源"];
 [a beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse v){
  if(v==NSAlertSecondButtonReturn)[NSWorkspace.sharedWorkspace openURL:[NSURL URLWithString:@"https://open-meteo.com/en/docs"]];
 }];
}
-(void)endDay{
 auto& f=*session;
 if(f.needsHeat||f.needsSun||f.needsSky||f.needsWind||f.completedSky<f.skyIntervals||f.needsDay){
  @autoreleasepool{
   auto cmd=[f.e.queue commandBuffer];
   f.advance(cmd,ClockRate{0,0,64,15.f,false});
   f.finish(cmd);
  }
 }
}
-(void)message:(NSString*)reason{
 auto a=[NSAlert new];a.messageText=@"未能保存";a.informativeText=reason;
 if(self.window)[a beginSheetModalForWindow:self.window completionHandler:nil];
}
// The scientific map is re-rendered at the requested resolution. Text,
// the two measurements, graph and units are drawn outside the GPU pass.
-(void)printTo:(NSURL*)url scale:(double)scale controls:(BOOL)gui{
 [self endDay];[self sync];
 auto& f=*session;auto& e=f.e;
 int mw=lround(board.map.size.width*scale),mh=lround(board.map.size.height*scale);
 Canvas plate(e.gpu,mw,mh);
 auto c=[e.queue commandBuffer];auto keep=f.uniforms;
 f.prepare(mw,mh,scale,0.f);
 f.draw(c,plate.pass());f.finish(c);f.uniforms=keep;
 vector<unsigned char> pixels(mw*mh*4);
 [plate.surface getBytes:pixels.data() bytesPerRow:4*mw fromRegion:MTLRegionMake2D(0,0,mw,mh) mipmapLevel:0];
 auto color=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
 auto ctx=CGBitmapContextCreate(pixels.data(),mw,mh,8,mw*4,color,uint32_t(kCGBitmapByteOrder32Little)|uint32_t(kCGImageAlphaNoneSkipFirst));
 CGColorSpaceRelease(color);require(ctx!=nil,"Map raster is too large");
 auto im=CGBitmapContextCreateImage(ctx);CGContextRelease(ctx);require(im!=nil,"Could not read map");
 auto image=[[NSImage alloc]initWithCGImage:im size:board.map.size];CGImageRelease(im);
 int W=lround((gui?board.maxW:board.map.size.width)*scale),H=lround(board.maxH*scale);
 auto out=[[NSBitmapImageRep alloc]initWithBitmapDataPlanes:nil pixelsWide:W pixelsHigh:H bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:W*4 bitsPerPixel:32];
 require(out!=nil,"Export needs additional memory");
 auto b=[NSGraphicsContext graphicsContextWithBitmapImageRep:out];
 auto painter=[NSGraphicsContext graphicsContextWithCGContext:b.CGContext flipped:YES];
 [NSGraphicsContext saveGraphicsState];
 [NSGraphicsContext setCurrentContext:painter];
 CGContextTranslateCTM(b.CGContext,0,H);CGContextScaleCTM(b.CGContext,scale,-scale);
 auto oldHint=board.hint;board.hint=nil;
 if(gui)[self drawRect:self.bounds];
 else{
  box(0,0,W/scale,H/scale,earth);box(0,0,W/scale,67,deep);
  text(@"FIELD LAB",17,9,22,cream,4,0,1.23);
  text(@"UCL  /  BLOOMSBURY",18,40,10.7,mint,1,0,.7);
  text([NSString stringWithFormat:@"%@    /    %@",campus.titleOfSelectedItem,sheet.titleOfSelectedItem],205,12,16,white,1);
  auto& a=e.inputs;
  text([NSString stringWithFormat:@"%@   %@ UTC   ·   %.1f m/s   %.0f°   ·   %.1f °C   ·   %.0f %%",stringFrom(dateISO(a)),stringFrom(clockISO(a.utc)),a.wind,a.from,a.ext,100*a.cloud],205,38,12,grey,2);
  text(@"SIMULATION",board.map.size.width-19,14,10.7,amber,3,1.,.8);
  text(@"情境推演",board.map.size.width-19,35,11.3,quiet,1,1.);
  board.dashboard(f);
  auto w=board.maxW;board.maxW=board.map.size.width;board.footer(f);board.maxW=w;
 }
 [image drawInRect:board.map fromRect:NSZeroRect operation:NSCompositingOperationCopy fraction:1. respectFlipped:YES hints:nil];
 board.overlay(f);
 if(gui){
  [self.appearance performAsCurrentDrawingAppearance:^{
   for(NSControl* n in self.subviews){
    if(![n isKindOfClass:NSControl.class]||n.hidden)continue;
    [NSGraphicsContext saveGraphicsState];
    CGContextTranslateCTM(b.CGContext,n.frame.origin.x,n.frame.origin.y);
    [n.cell drawWithFrame:n.bounds inView:n];
    [NSGraphicsContext restoreGraphicsState];
   }
  }];
 }
 board.hint=oldHint;
 [NSGraphicsContext restoreGraphicsState];
 NSData *data=[out representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
 require(data&&[data writeToURL:url atomically:YES],"PNG export failed");
}
-(void)saveMap:(id)sender{
 auto p=[NSSavePanel savePanel];p.allowedContentTypes=@[UTTypePNG];
 auto& f=*session;
 p.nameFieldStringValue=[NSString stringWithFormat:@"UCL-%@-%02d-%@.png",stringFrom(f.e.region),(int)f.mode+1,stringFrom(dateISO(f.e.inputs))];
 [p beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse response){
  if(response!=NSModalResponseOK)return;
  self->saving=true;
  try{
   [self printTo:p.URL scale:min(3.,max(1.,3840./self->board.map.size.width)) controls:NO];
   [self hint:@"图幅已保存"];
  }catch(const exception& e){[self message:stringFrom(e.what())];}
  self->saving=false;
 }];
}
-(void)exportFields:(id)sender{
 auto p=[NSOpenPanel openPanel];p.canChooseDirectories=YES;p.canCreateDirectories=YES;p.canChooseFiles=NO;p.allowsMultipleSelection=NO;
 p.prompt=@"在此新建数据目录";p.message=@"选择保存位置。将新建子目录，包含测点表、三维风场、表面热平衡及可用的外墙数据。";
 [p beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse response){
  if(response!=NSModalResponseOK)return;
  self->saving=true;
  try{
   [self endDay];auto& f=*self->session;
   fs base=p.URL.path.UTF8String;
   auto stem="UCL-"+f.e.region+"-"+dateISO(f.e.inputs)+"-"+to_string(f.e.ticks);
   fs dest=base/stem;
   for(int i=2;std::filesystem::exists(dest);++i)dest=base/(stem+"-"+to_string(i));
   snapshot(f,dest,self->board.source);
   writeSensors(f,dest/"sensors.csv",self->board.sensor(f,0),self->board.showB?self->board.sensor(f,1):Probe{});
   [self printTo:[NSURL fileURLWithPath:stringFrom((dest/"Map.png").string())] scale:2. controls:NO];
   [self hint:@"数据目录已保存"];
  }catch(const exception& e){[self message:stringFrom(e.what())];}
  self->saving=false;
 }];
}

-(void)validateUI:(NSString*)destination{
 fs dir=destination.UTF8String;std::filesystem::create_directories(dir);
 auto& f=*session;
 auto recordPlot=[&](string name,bool controls=true){[self printTo:[NSURL fileURLWithPath:stringFrom((dir/(name+".png")).string())] scale:1. controls:controls];};
 for(int i=0;i<152;i++)@autoreleasepool{[self tick:NO];}
 board.showB=true;board.probeB={15.25,-15.46};
 [self sync];[self reframe];[self endDay];
 int count=f.e.ticks;
 [self play:nil];[self tick:NO];
 require(board.paused&&count==f.e.ticks,"Pause");
 [self single:nil];[self tick:NO];require(f.e.ticks==count+1,"Step");
 [self play:nil];
 [mode selectItemAtIndex:3];[self vectors:nil];
 auto p=f.plan.toWorld({281,154});[self picked:{281,154} second:false];
 require(simd_length(board.probeA-p)<.0002f,"Pick transform");
 board.probeA={0,-28};
 recordPlot("01_Breeze");
 recordPlot("01_Plate",false);
 auto time=f.e.thermalTime;
 [self warm:nil];
 for(int n=0;n<8;n++)@autoreleasepool{[self tick:NO];}
 require(fabs(f.e.thermalTime-time-3600)<1e-3,"Warm hour");
 for(int i:{2,3,5,6,9}){
  [sheet selectItemAtIndex:i];[self selectSheet:sheet];
  [self tick:NO];recordPlot("02_Layer_"+to_string(i));
 }
 require(!f.e.alarms()&&f.completedSky==48,"Main Quad unstable or day incomplete");
 auto testWalls=[&](){
  [self compareWalls];[self tick:NO];[self endDay];
  Probe a=board.sensor(f,0),b=board.sensor(f,1);
  require(f.e.wallCount>50000&&a.valid&&b.valid&&a.facade>=0&&b.facade>=0,"Façade picking");
  require(a.svf<=.50001f&&b.svf<=.50001f&&a.day.z>=0&&b.day.z>=0,"Façade physical bounds");
  require(simd_dot(gridVector(a.outward),gridVector(b.outward))<-.75f,"Opposite views");
  auto zone=f.e.region;
  writeSensors(f,dir/("comparison_"+zone+".csv"),a,b);
  recordPlot("07_Walls_"+zone);
  cout<<"Facade "<<zone<<" "<<a.facade<<" and "<<b.facade<<"   azimuth "<<a.outward<<" / "<<b.outward
      <<"   exposure "<<a.day.z<<" / "<<b.day.z<<"  kWh/m²"<<endl;
  require(a.day.z>0&&b.day.z>0&&fabs(a.day.z-b.day.z)>.025f,"Uniform exposure");
  drag[Slice].doubleValue=f.plane+f.e.head.dx;[self slide:drag[Slice]];
  require(board.sensor(f,0).height>a.height||board.sensor(f,1).height>b.height,"Climb failed");
  [self picked:f.plan.fromWorld({0,-28}) second:false];require(board.wall[0]<0,"Ground probe not restored");
  [self facade:f.plan.fromWorld(b.xy) second:false];require(board.wall[0]>=0,"Option pick failed");
  f.height(1.5);board.wall[0]=board.wall[1]=-1;board.probeA={0,-28};board.probeB={15.25,-15.46};
 };
 testWalls();
 [self setFrameSize:NSMakeSize(1068,694)];[self reframe];[self orient:nil];[self fit:nil];
 [sheet selectItemAtIndex:2];[self selectSheet:nil];
 drag[Time].doubleValue=7.4333;[self slide:drag[Time]];
 [self tick:NO];recordPlot("03_Compact");
 [self setFrameSize:NSMakeSize(1354,870)];[self reframe];
 for(int i=1;i<=2;i++)@autoreleasepool{
  [campus selectItemAtIndex:i];[self region:nil];
  [sheet selectItemAtIndex:i==1?4:1];[self selectSheet:nil];
  if(i==2)[self orient:nil];[self fit:nil];
  for(int n=0;n<97;n++)@autoreleasepool{[self tick:NO];}
  recordPlot(i==1?"04_Bloomsbury":"05_London");
  require(!f.e.alarms(),"Wider study unstable");
  if(i==1)testWalls();
  else require(!f.e.wallCount&&board.wall[0]<0&&board.wall[1]<0,"Stale wall sensor");
 }
 [rate selectItemAtIndex:3];[self clockMode:rate];auto a=f.e.inputs;
 a.utc=23.98888;a.day=365;a.year=2026;f.set(a);
 [self tick:NO];require(f.e.inputs.year==2027&&f.e.inputs.day==1,"Year transition");
 [self resetAll:nil];[self tick:NO];require(f.e.inputs.year==2026,"Reset");
 require(![self consume:[@"{}" dataUsingEncoding:NSUTF8StringEncoding]],"Bad model read");
 NSURL *test=[NSURL fileURLWithPath:stringFrom((fs(libFolder).parent_path()/"tests"/"weather_check.json").string())];
 if([NSFileManager.defaultManager fileExistsAtPath:test.path]){
  require([self consume:[NSData dataWithContentsOfURL:test]],"Weather model fixture");
  [self tick:NO];recordPlot("06_Conditions");
 }
 printf("Verified. %d frames • pause, step, select, reset, warm hour, new year, export, all regions.\n",f.frames);
}
@end
@interface Flight : NSObject<NSApplicationDelegate,NSWindowDelegate>{
 NSWindow *win;Observatory *lab;
}
@end
static void menus(){
 auto m=[NSMenu new];auto item=[NSMenuItem new];[m addItem:item];
 auto sub=[NSMenu new];
 [sub addItemWithTitle:@"关于 Field Lab" action:@selector(orderFrontStandardAboutPanel:) keyEquivalent:@""];
 [sub addItem:NSMenuItem.separatorItem];
 [sub addItemWithTitle:@"隐藏 Field Lab" action:@selector(hide:) keyEquivalent:@"h"];
 [sub addItemWithTitle:@"退出 Field Lab" action:@selector(terminate:) keyEquivalent:@"q"];
 [m setSubmenu:sub forItem:item];
 auto view=[NSMenuItem new];[m addItem:view];
 auto v=[[NSMenu alloc]initWithTitle:@"窗口"];
 [v addItemWithTitle:@"最小化" action:@selector(performMiniaturize:) keyEquivalent:@"m"];
 [v addItemWithTitle:@"关闭窗口" action:@selector(performClose:) keyEquivalent:@"w"];
 [m setSubmenu:v forItem:view];NSApp.mainMenu=m;
}
@implementation Flight
-(void)applicationDidFinishLaunching:(NSNotification*)what{
 static_cast<void>(what);menus();
 auto screen=NSScreen.mainScreen.visibleFrame;
 CGFloat w=clamp(screen.size.width*.92,1068.,1560.),h=clamp(screen.size.height-66,694.,948.);
 win=[[NSWindow alloc]initWithContentRect:NSMakeRect(0,0,w,h) styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskMiniaturizable|NSWindowStyleMaskResizable backing:NSBackingStoreBuffered defer:NO];
 win.title=@"UCL    /    Field Lab     —     Bloomsbury";
 win.appearance=[NSAppearance appearanceNamed:NSAppearanceNameDarkAqua];
 win.contentMinSize=NSMakeSize(1068,694);
 win.releasedWhenClosed=NO;win.delegate=self;
 try{
  lab=[[Observatory alloc]initAt:NSMakeRect(0,0,w,h) folder:stringFrom(libFolder) test:NO];
  win.contentView=lab;
  [win center];[win makeKeyAndOrderFront:nil];[win makeFirstResponder:lab];
  [NSApp activateIgnoringOtherApps:YES];
 }catch(const exception& err){
  auto box=[NSAlert new];box.messageText=@"Field Lab";box.informativeText=stringFrom(err.what());[box runModal];[NSApp terminate:nil];
 }
}
-(BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication*)app{return YES;}
-(void)windowWillClose:(NSNotification*)evt{if(lab){lab->shuttingDown=true;lab->canvas.paused=YES;lab->canvas.delegate=nil;}}
@end
int main(int argc,char** argv){@autoreleasepool{
 try{
  libFolder=NSBundle.mainBundle.resourcePath.UTF8String;
  bool test=argc>=4&&string(argv[1])=="--qa";
  if(test)libFolder=std::filesystem::absolute(argv[2]).string();
  else if(argc>=3&&string(argv[1])=="--root")libFolder=std::filesystem::absolute(argv[2]).string();
  [NSApplication sharedApplication];
  if(test){
   [NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
   auto view=[[Observatory alloc]initAt:NSMakeRect(0,0,1280,850) folder:stringFrom(libFolder) test:YES];
   [view validateUI:[NSString stringWithUTF8String:argv[3]]];return 0;
  }
  [NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
  Flight* pilot=[Flight new];NSApp.delegate=pilot;[NSApp run];(void)pilot;
 }catch(const exception& err){cerr<<err.what()<<endl;return 1;}
 return 0;
}}
