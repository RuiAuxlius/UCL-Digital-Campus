// AppKit hosting and input. Time, steps and sound pause with the guide.
static CampusSound3 soundscape;
static bool debugWindow=false;
#ifdef LONDON_BENCH_SCREEN
static bool displayOnly3=false;
#else
static constexpr bool displayOnly3=false;
#endif
#include "courtesy3.hpp"
static NSString* pathsHome;
static NSString* cocoaString(const std::string& s){return [NSString stringWithUTF8String:s.c_str()];}
static NSString* supply(NSString* filename){
 return [pathsHome stringByAppendingPathComponent:filename];
}
static NSString* weatherLabel(int mode){
 return @[@"骤雨初歇",@"盛夏",@"秋光",@"蓝调",@"入夜",@"薄阴",@"细雨",@"冬日",@"飘雪",@"四月"][mode];
}
static NSData* picture3(T output){
  int width=int(output.width),height=int(output.height);
  vector<uint8_t> pixels(width*height*4);
  [output getBytes:pixels.data() bytesPerRow:width*4 fromRegion:MTLRegionMake2D(0,0,width,height) mipmapLevel:0];
  auto image=[[NSBitmapImageRep alloc]initWithBitmapDataPlanes:nil pixelsWide:width pixelsHigh:height bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:width*4 bitsPerPixel:32];
  auto raw=image.bitmapData;
  for(size_t k=0;k<pixels.size();k+=4){raw[k]=pixels[k+2];raw[k+1]=pixels[k+1];raw[k+2]=pixels[k];raw[k+3]=255;}
  auto data=[image representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
  return data;
}
static T photograph3(Shot cam,int weather){
 // Pause the presentation camera, not the simulation inputs. One fully
 // registered pass is enough for an annotated numerical overlay.
 const int w=W;
 auto& glass=map3D.optic;
 glass.snapshot=true;glass.serial=0;
 map3D.size(3840);
 auto dst=surface(W,H,MTLPixelFormatBGRA8Unorm,true);
 int n=climateLayer.requested()?1:8;
 for(int i=0;i<n;++i)@autoreleasepool{map3D.render(cam,weather,dst);}
 glass.snapshot=false;glass.serial=0;
 map3D.size(w);glass.print=Optics3::Plates{};
 return dst;
}
static void inactiveKeys(){memset(nav.keys,0,sizeof nav.keys);}
static float3 axis(const Shot& s){
 float4 p=s.inv*float4{0.f,0.f,.016f,1.f};
 return normalize(p.xyz/p.w-s.eye.xyz);
}
static float3 lastPosition;
static bool soundPosition=false;
static double travelTick=0;
static void goto3(NSInteger action,NSInteger key,NSInteger frame){
 if(!action)nav.bookmark(findView(int(key)));
 else{
  int n=findWalk(int(key));
  if(n>=0){
   nav.play(n);nav.playhead=std::clamp(double(frame),0.,double(nav.route().size()-1));
   if(action==2)nav.stop();
  }
 }
 inactiveKeys();soundPosition=false;
}
static NSTextField* banner3(CGFloat size,bool centre=false){
 auto *f=[NSTextField labelWithString:@""];
 f.font=[NSFont systemFontOfSize:size weight:NSFontWeightMedium];
 f.textColor=[NSColor colorWithSRGBRed:.986 green:.968 blue:.926 alpha:1];
 f.alignment=centre?NSTextAlignmentCenter:NSTextAlignmentLeft;
 f.lineBreakMode=NSLineBreakByTruncatingTail;
 f.wantsLayer=YES;f.layer.backgroundColor=[NSColor colorWithSRGBRed:.057 green:.095 blue:.117 alpha:.84].CGColor;
 f.layer.cornerRadius=6;f.layer.masksToBounds=YES;f.selectable=NO;f.bezeled=NO;
 return f;
}
@interface CampusView:MTKView<MTKViewDelegate>
@property(nonatomic,strong) UCLGuide* guide;
@property(nonatomic,strong) NSTextField* heading;
@property(nonatomic,strong) NSTextField* cadence;
@property(nonatomic,strong) NSTextField* commands;
@property(nonatomic) double previous;
@property(nonatomic) double parked;
@property(nonatomic) double statsStart;
@property(nonatomic) double measured;
@property(nonatomic) int submitted;
@property(nonatomic) BOOL stats;
@property(nonatomic) BOOL sprint;
-(void)advanceClock:(double)now;
@property(nonatomic) double refreshed;
@property(nonatomic) BOOL holding;
@property(nonatomic) BOOL capture;
-(void)arrange;
-(void)openGuide:(id)sender;
-(void)viewHelp:(id)sender;
-(void)record:(id)sender;
-(void)flipSound:(id)sender;
-(void)updateHUD:(Shot)view;
@end
@implementation CampusView
-(BOOL)acceptsFirstResponder{return YES;}
-(BOOL)resignFirstResponder{inactiveKeys();return YES;}
-(void)arrange{
 nav.pace=std::clamp(int([NSUserDefaults.standardUserDefaults integerForKey:@"WalkSpeed3"]),0,2);
 map3D.optic.preset=std::clamp(int([NSUserDefaults.standardUserDefaults integerForKey:@"Lens3"]),0,2);
 self.heading=banner3(13.5);self.commands=banner3(11.8,true);
 self.cadence=banner3(12.5);self.cadence.hidden=YES;
 [self addSubview:self.cadence];
 [self addSubview:self.heading];[self addSubview:self.commands];
 self.guide=[[UCLGuide alloc]initWithFrame:self.bounds];
 self.guide.autoresizingMask=NSViewWidthSizable|NSViewHeightSizable;
 [self addSubview:self.guide];
 __weak CampusView* weak=self;
 BOOL ok=[self.guide loadURL:[NSURL fileURLWithPath:supply(@"guide3.json")] jump:^(NSInteger action,NSInteger key,NSInteger frame){
   goto3(action,key,frame);weak.holding=NO;weak.refreshed=0;weak.previous=CACurrentMediaTime();
   [weak.window makeFirstResponder:weak];
 }];
 if(!ok)fail("Guide could not open guide3.json");
 [self.guide setVisibilityCheck:^BOOL(simd_float3 a,simd_float3 b){return worldGrid.visible(a,b);}];
 [self resizeSubviewsWithOldSize:NSZeroSize];
 self.previous=CACurrentMediaTime();[self updateHUD:nav.now()];
}
-(void)resizeSubviewsWithOldSize:(NSSize)old{
 [super resizeSubviewsWithOldSize:old];
 auto w=self.bounds.size.width,h=self.bounds.size.height;
 self.heading.frame=NSMakeRect(18,h-49,std::min(524.,w-36),29);
 self.cadence.frame=NSMakeRect(18,h-79,std::min(524.,w-36),26);
 self.commands.frame=NSMakeRect(18,15,std::min(816.,w-36),26);
 self.refreshed=0;
}
-(void)updateHUD:(Shot)q{
 bool playing=nav.playing;
 int current=playing?walks[nav.walkIndex].key:-1;
 auto dir=axis(q);
 [self.guide updateX:q.eye.x y:q.eye.y z:q.eye.z dx:dir.x dy:dir.y route:current hud:nav.hud];
 [self.guide updateViewProjection:q.vp];
 bool shown=nav.hud&&!self.guide.visible;
 self.heading.hidden=self.commands.hidden=!shown;
 self.cadence.hidden=!(self.stats&&shown);
 if(!shown||CACurrentMediaTime()-self.refreshed<.23)return;
 self.refreshed=CACurrentMediaTime();
 NSString *label=nil;
 if(playing){
  auto& r=walks[nav.walkIndex];
  bool through=stride3::itinerary(r.key);
  NSString *state=self.holding?@"Ⅱ":through&&nav.precise?@"½×":through&&self.sprint?@"2×":@"▸";
  label=[NSString stringWithFormat:@"   %@   %d    ·    %.0f / %.0f s    %@",state,r.key,nav.playhead/24.,r.frames.size()/24.,cocoaString(r.title)];
 }else{
  auto& v=marks[nav.markIndex];
  bool close=distance(q.eye.xyz,v.frame.eye.xyz)<.85f;
  label=[NSString stringWithFormat:@"    %@    %@    ·    %@",eastCampus?@"UCL  EAST":@"UCL",close?[NSString stringWithFormat:@"%03d",v.key]:nav.flying?@"空中":@"步行",close?cocoaString(v.title):[NSString stringWithFormat:@"X %+.1f    Y %+.1f    高度 %.2f m",q.eye.x,q.eye.y,q.eye.z]];
 }
 if(self.stats&&!climateLayer.requested()){
  label=[NSString stringWithFormat:@"   提交 %.0f fps     %d × %d     设定 %.2f m/s     %.1f M △     %@",self.measured,W,H,playing||self.holding?0.f:nav.speed(self.sprint),(map3D.cull.drawFaces+map3D.cull.mirrorFaces)/1.e6,nav.flying?@"飞行":@"步行"];
 }
 self.heading.stringValue=climateLayer.status()?:label;
 if(!self.cadence.hidden){
  auto p=refresh3->read(CACurrentMediaTime());
  NSString *rate=p.screen>0.?[NSString stringWithFormat:@"屏幕 %.0f fps      P90 %.1f ms",p.screen,p.slow]:@"屏幕采样中";
  NSString *gpuTime=p.completed?[NSString stringWithFormat:@"GPU %.1f ms",p.gpu]:@"GPU —";
  NSString *power=NSProcessInfo.processInfo.lowPowerModeEnabled?@"      低电量模式":@"";
  NSString *sim=climateLayer.requested()?[NSString stringWithFormat:@"      %d × %d",W,H]:@"";
  self.cadence.stringValue=[NSString stringWithFormat:@"    %@      %@%@%@",rate,gpuTime,sim,power];
 }
 auto date=map3D.solarHour>=0?[NSString stringWithFormat:@"UTC %02d:%02d",int(map3D.solarHour),int(map3D.solarHour*60)%60]:weatherLabel(nav.weather);
 self.commands.stringValue=[NSString stringWithFormat:@"  G  导览    I  路标    WASD  %@    ⇧  跑    Z  换速    L  %@    F  %@    空格  %@    T  %@    M  声音%@    H  隐藏    ?  帮助  ",
  nav.precise?@"慢行":@[@"快步",@"疾行",@"散步"][nav.pace],@[@"自动",@"流畅",@"精细"][map3D.optic.preset],nav.flying?@"落地":@"飞行",!playing?@"漫游":self.holding?@"继续":@"暂停",date,soundscape.enabled()?@"开":@"关"];
 if(!eastCampus&&!playing&&!climateLayer.requested()&&gate15::iron.canToggle(nav.now().eye.xyz)){
  self.commands.stringValue=[NSString stringWithFormat:@"   U  %@铁门      M  环境声      WASD  步行      ⇧  跑      G  导览      L  画质      空格  漫游      ?  帮助   ",gate15::iron.shut?@"打开":@"合上"];
  return;
 }
 if(!eastCampus&&!playing&&gate15::gate.canToggle(nav.now().eye.xyz)){
  self.commands.stringValue=[NSString stringWithFormat:@"   U  %@南门      M  环境声      WASD  步行      ⇧  跑      G  导览      L  画质      空格  漫游      ?  帮助   ",gate15::gate.shut?@"打开":@"合上"];
 }
 if(climateLayer.requested())self.commands.stringValue=@"  C  微气候图层     B  范围     , .  来向     ; '  风速     − =  时刻     J  日照推演     O  云量     T  天气     H  隐藏     ?  帮助  ";
}
-(void)openGuide:(id)sender{
 inactiveKeys();[self.guide toggle];self.previous=CACurrentMediaTime();self.refreshed=0;
 if(!self.guide.visible)[self.window makeFirstResponder:self];
}
-(void)flipSound:(id)sender{
 if(!debugWindow){soundscape.toggle();soundscape.pause(self.guide.visible||self.holding||!self.window.isKeyWindow);}
 self.refreshed=0;
}
-(void)record:(id)sender{
 auto panel=[NSSavePanel savePanel];panel.allowedContentTypes=@[UTTypePNG];
 panel.nameFieldStringValue=eastCampus?@"UCL-EAST.png":@"UCL-LONDON.png";
 self.capture=YES;
 [panel beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse response){
  self.capture=NO;self.previous=CACurrentMediaTime();
  if(response!=NSModalResponseOK)return;
  inactiveKeys();soundscape.pause(true);
  auto data=picture3(photograph3(nav.now(),nav.weather));
  self.previous=CACurrentMediaTime();soundPosition=false;
  if(![data writeToURL:panel.URL atomically:YES])NSBeep();
 }];
}
-(void)viewHelp:(id)sender{
 NSAlert* a=[NSAlert new];a.messageText=@"UCL    /    Explore London";
 a.informativeText=@"G 打开校园地图，搜索中英文地名和机位编号。I 显示方向，H 隐藏界面。\n\n左键拖动转身，滚轮变焦。W A S D 移动，Shift 奔跑，按住 Option 慢行。Z 切换快步、疾行和原速散步，X 显示屏幕和提交帧率、分辨率与设定速度。P90 是近两秒内九成显示间隔的上限，GPU 是每帧平均执行时间。L 切换自动、流畅与精细画质，停下后自动提高采样。方向键转动。F 切换飞行与地面行走。Q 与 E 调整高度。R 返回初始视角。方括号切换相机。\n\n空格播放或暂停附近路线，N 与 Shift+M 切换路线，J 和 K 前后移动 10 秒。Esc 退出播放，V 预览连剪。\n\nT 轮换天气，Y 切换一天的光线，M 开关合成的校园环境声。⌘S 独立渲染 3840 × 2160 PNG，普通取景会积累八次采样。\n\n选取的公共空间和部分室内为参考复原。导航仅在模型内使用。";
 if(!eastCampus&&!gate15::gate.parts.empty())a.informativeText=[a.informativeText stringByAppendingString:@"\n\n在 Gower Street 南门或 Torrington Place 铁门前按 U 开关门扇，靠近时门会让开。按 M 能听见转轴和门挡声。"];
 if(findWalk(eastCampus?3201:3001)>=0)a.informativeText=[a.informativeText stringByAppendingString:@"\n\n搜「联程」可一次走完多段。播放联程时，按住 Shift 两倍速，Option 半速，WASD 接管。到终点自动转为自由步行。"];
 if(!eastCampus)a.informativeText=[a.informativeText stringByAppendingString:@"\n\nC 轮换风速、表面温度、短波辐照度和关闭。B 切换计算范围。逗号与句号调来向，分号与单引号调风速，减号与等号调 UTC，O 调云量。J 轮换固定日照和随传热时间推进的日照，每个画面可推进 15、60 或 120 秒。圆点标识模拟取样，风迹指向下游。各参数为假设值。T 或 Y 返回艺术天气。"];
 [a addButtonWithTitle:@"知道了"];[a beginSheetModalForWindow:self.window completionHandler:nil];
}
-(void)keyDown:(NSEvent*)event{
 if(!self.guide)return;
 foreground3.touch();
 int k=event.keyCode;bool shift=event.modifierFlags&NSEventModifierFlagShift;
 if([self.guide handleKeyEvent:event]){inactiveKeys();return;}
 if(self.guide.visible)return;
 if(event.isARepeat)return;
 [self advanceClock:CACurrentMediaTime()];
 self.refreshed=0;
 if(!eastCampus&&!(event.modifierFlags&(NSEventModifierFlagCommand|NSEventModifierFlagControl|NSEventModifierFlagOption))&&climateLayer.key(k,shift))return;
 if(k==32&&!eastCampus&&!(event.modifierFlags&(NSEventModifierFlagCommand|NSEventModifierFlagControl|NSEventModifierFlagOption))&&(gate15::gate.toggle(nav.now().eye.xyz)||gate15::iron.toggle(nav.now().eye.xyz))){
  map3D.optic.invalidate();return;
 }
 if(k==6){nav.pace=(nav.pace+1)%3;[NSUserDefaults.standardUserDefaults setInteger:nav.pace forKey:@"WalkSpeed3"];return;}
 if(k==7){self.stats=!self.stats;self.refreshed=0;return;}
 if(k==37){
  map3D.optic.preset=(map3D.optic.preset+1)%3;map3D.optic.invalidate();
  [NSUserDefaults.standardUserDefaults setInteger:map3D.optic.preset forKey:@"Lens3"];
  return;
 }
 if(k==46&&!shift){[self flipSound:nil];return;}
 if(k==44){[self viewHelp:nil];return;}
 if(k==16){map3D.solarHour=map3D.solarHour<0?6.5f:-1.f;return;}
 if(k==17)map3D.solarHour=-1.f;
 if(k==49&&nav.playing){self.holding=!self.holding;return;}
 if(k<128)nav.keys[k]=true;
 self.holding=NO;
 if(k==15){nav.bookmark(findView(2));return;}
 if(k==5){[self openGuide:nil];return;}
 nav.input(k);
}
-(void)keyUp:(NSEvent*)event{
 if(event.keyCode<128&&nav.keys[event.keyCode]){
  [self advanceClock:CACurrentMediaTime()];nav.keys[event.keyCode]=false;
 }
}
-(void)flagsChanged:(NSEvent*)event{
 [self advanceClock:CACurrentMediaTime()];
 self.sprint=(event.modifierFlags&NSEventModifierFlagShift)!=0;
 nav.precise=(event.modifierFlags&NSEventModifierFlagOption)!=0;
 self.refreshed=0;
}
-(void)advanceClock:(double)now{
 // Wall time belongs to navigation, never to the GPU semaphore. Flush it
 // before a key transition so even a short tap between frames is retained.
 double dt=std::clamp(now-self.previous,0.,.25);
 self.previous=now;
 if(self.capture||self.holding||self.guide.visible||(!displayOnly3&&!lap3.active&&!self.window.isKeyWindow))return;
 nav.tick(dt,self.sprint,nav.precise);
 travelTick+=dt;
 if(!climateLayer.requested()&&map3D.solarHour>=0.f)
   map3D.solarHour=fmodf(map3D.solarHour+.179f*dt,24.f);
}
-(void)mouseDown:(NSEvent*)event{foreground3.touch();[self.window makeFirstResponder:self];nav.stop();self.holding=NO;self.refreshed=0;}
-(void)mouseDragged:(NSEvent*)event{foreground3.touch();if(!self.guide.visible)nav.look(event.deltaX*.0035,-event.deltaY*.0035);}
-(void)scrollWheel:(NSEvent*)event{
 foreground3.touch();
 if(self.guide.visible)return;
 nav.stop();self.holding=NO;nav.fov=std::clamp(nav.fov-float(event.scrollingDeltaY)*.0127f,.342f,2.081f);
}
-(void)mtkView:(MTKView*)view drawableSizeWillChange:(CGSize)size{self.refreshed=0;}
-(void)drawInMTKView:(MTKView*)view{
 if(self.capture||!self.guide)return;
 if(!NSThread.isMainThread){dispatch_async(dispatch_get_main_queue(),^{[self drawInMTKView:self];});return;}
 @autoreleasepool{
  double now=CACurrentMediaTime();
  bool hidden=self.window.isMiniaturized||!(self.window.occlusionState&NSWindowOcclusionStateVisible);
  bool stop=self.holding||self.guide.visible||(!lap3.active&&!displayOnly3&&(hidden||!self.window.isKeyWindow));
  if(lap3.active||displayOnly3)hidden=false;
  soundscape.pause(stop);
  bool interactive=nav.playing||climateLayer.requested()||now-foreground3.touched<45.||
                   nav.keys[0]||nav.keys[1]||nav.keys[2]||nav.keys[13]||nav.keys[123]||nav.keys[124]||nav.keys[125]||nav.keys[126];
  foreground3.state(!stop&&interactive);
  refresh3->show(self.stats&&nav.hud&&!lap3.active&&!stop);
  if(!stop&&!lap3.active&&!interactive&&now-self.parked<.125){
   [self advanceClock:now];return;
  }
  if(!stop)self.parked=now;
  if(stop){
   self.previous=now;self.statsStart=0;inactiveKeys();soundPosition=false;
   if(hidden||!self.window.isKeyWindow||now-self.parked<.38)return;
   self.parked=now;
  }else{
   [self advanceClock:now];
   if(!displayOnly3&&!lap3.active)self.sprint=(NSEvent.modifierFlags&NSEventModifierFlagShift)!=0;
   if(!displayOnly3&&!lap3.active)nav.precise=(NSEvent.modifierFlags&NSEventModifierFlagOption)!=0;
  }
  if(dispatch_semaphore_wait(throttle,DISPATCH_TIME_NOW))return;
  Shot frame=nav.now();
  bool moving=(nav.playing&&!stop)||gate15::gate.moving()||gate15::iron.moving();
  int width=map3D.optic.choose(frame,now,moving,climateLayer.requested());
  if(map3D.resting||width!=W||view.drawableSize.width!=width){
   map3D.size(width);view.drawableSize=CGSizeMake(W,H);
   self.refreshed=0;
  }
  auto dst=lap3.active?nil:view.currentDrawable;
  if(lap3.active)lap3.begin();
  else if(!dst){dispatch_semaphore_signal(throttle);return;}
  if(!stop){
   if(!self.statsStart){self.statsStart=now;self.submitted=0;}
   else if(now-self.statsStart>=.75){
    self.measured=self.submitted/(now-self.statsStart);self.submitted=0;self.statsStart=now;
   }
   self.submitted++;
  }
  map3D.frameTime=travelTick;
  float3 p=frame.eye.xyz,f=axis(frame);
  float d=!soundPosition||stop?0.f:distance(p.xy,lastPosition.xy);
  lastPosition=p;soundPosition=true;
  if(d>.85f)d=0;
  bool inRoom=worldGrid.covered(p);
  if(climateLayer.requested())climateLayer.view(stop,nav.hud&&!self.guide.visible,self.bounds.size.width,map3D.optic.preset);
  auto& ear=map3D.postMic;ear.enabled=soundscape.enabled()&&!stop;
  [self updateHUD:frame];
  int k=nav.playing?walks[nav.walkIndex].key:0;
  map3D.shadowRoute=k;
  map3D.render(frame,nav.weather,lap3.active?lap3.target:dst.texture,dst);
  bool airborne=nav.playing?(!eastCampus&&(k==1980||k==1981||k==1982)):nav.flying;
  soundscape.gate(gate15::gate.phase,p,f,gate15::iron.phase);
  soundscape.update(p,f,d,climateLayer.active()?1:nav.weather,inRoom,airborne,
                     ear.outdoor?ear.wind:float4{0.f,0.f,0.f,-1.f},float(ear.elevation));
 }
}
@end


#ifdef UCL_OPEN_HOUSE
#include "rooms17.hpp"
static Courtesy3 visiting17;
#endif
@interface CampusDelegate : NSObject<NSApplicationDelegate,NSWindowDelegate>
#ifdef UCL_OPEN_HOUSE
@property(nonatomic,strong) RoomWindow17* rooms;
#endif
@property(nonatomic,strong) NSWindow* window;
@property(nonatomic,strong) CampusView* renderer;
@property(nonatomic) uint64_t parkTicket;
@end
@implementation CampusDelegate
-(BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication*)app{return YES;}
-(void)windowWillClose:(NSNotification*)notification{
#ifdef UCL_OPEN_HOUSE
 self.rooms.campus=nil;[self.rooms.panel close];self.rooms=nil;
#endif
 ++self.parkTicket;foreground3.drop();self.renderer.paused=YES;self.renderer.delegate=nil;soundscape.stop();
}
-(void)windowDidResignKey:(NSNotification*)notification{
 refresh3->show(false);foreground3.drop();inactiveKeys();soundscape.pause(true);
 // Keep quick Cmd-Tab, dialogs and guide use warm. Recheck the window
 // and the ticket on the main queue to reject stale deactivations.
 const uint64_t ticket=++self.parkTicket;
 __weak CampusDelegate* delegate=self;
 dispatch_after(dispatch_time(DISPATCH_TIME_NOW,4*NSEC_PER_SEC),dispatch_get_main_queue(),^{
   CampusDelegate* owner=delegate;
   if(!owner||ticket!=owner.parkTicket||owner.window.isKeyWindow||
      !owner.renderer||owner.renderer.capture||owner.renderer.paused)return;
   map3D.parkSurfaces();
 });
}
-(void)windowDidBecomeKey:(NSNotification*)notification{
 ++self.parkTicket;foreground3.touch();self.renderer.previous=CACurrentMediaTime();
}
-(void)otherCampus:(id)sender{
 auto opt=[NSWorkspaceOpenConfiguration configuration];opt.createsNewApplicationInstance=YES;
 opt.arguments=eastCampus?@[@"--bloomsbury"]:@[@"--east"];
 [NSWorkspace.sharedWorkspace openApplicationAtURL:NSBundle.mainBundle.bundleURL configuration:opt completionHandler:nil];
}
-(void)applicationDidFinishLaunching:(NSNotification*)notification{
 auto bounds=NSScreen.mainScreen.visibleFrame;
 float width=floorf(std::min(bounds.size.width*.9375,(bounds.size.height-53.)*16./9.)/16.f)*16;
 NSRect rect=NSMakeRect(0,0,width,width*9/16);
 NSWindow* win=[[NSWindow alloc]initWithContentRect:rect styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskMiniaturizable|NSWindowStyleMaskResizable backing:NSBackingStoreBuffered defer:NO];
 self.window=win;win.releasedWhenClosed=NO;win.delegate=self;
 win.title=eastCampus?@"PROJECT UCL   /   Stratford     ·     UCL East":@"PROJECT UCL   /   London     ·     Bloomsbury";
 win.contentAspectRatio=NSMakeSize(16,9);win.contentMinSize=NSMakeSize(816,459);
 win.appearance=[NSAppearance appearanceNamed:NSAppearanceNameDarkAqua];
 auto v=[[CampusView alloc]initWithFrame:rect device:gpu];
 self.renderer=v;v.paused=YES;v.autoResizeDrawable=NO;v.drawableSize=CGSizeMake(W,H);v.colorPixelFormat=MTLPixelFormatBGRA8Unorm;
 v.framebufferOnly=YES;v.preferredFramesPerSecond=60;win.contentView=v;
 [v arrange];v.delegate=v;v.paused=NO;
 NSMenu *bar=[NSMenu new];
 auto sub=^(NSString *name){
   NSMenuItem* i=[bar addItemWithTitle:name action:nil keyEquivalent:@""];
   auto s=[[NSMenu alloc]initWithTitle:name];[bar setSubmenu:s forItem:i];return s;
 };
 auto app=sub(@"UCL");
 [app addItemWithTitle:@"关于 UCL London" action:@selector(orderFrontStandardAboutPanel:) keyEquivalent:@""];
 [app addItem:NSMenuItem.separatorItem];
 [app addItemWithTitle:@"隐藏 UCL London" action:@selector(hide:) keyEquivalent:@"h"];
 [app addItemWithTitle:@"退出" action:@selector(terminate:) keyEquivalent:@"q"];
 auto bus=sub(@"校园");
 auto link=[bus addItemWithTitle:eastCampus?@"打开 Bloomsbury":@"打开 UCL East" action:@selector(otherCampus:) keyEquivalent:@"e"];link.target=self;
 auto item=[bus addItemWithTitle:@"校园导览" action:@selector(openGuide:) keyEquivalent:@"g"];item.target=v;
 [bus addItem:NSMenuItem.separatorItem];
 [bus addItemWithTitle:@"保存取景" action:@selector(record:) keyEquivalent:@"s"].target=v;
 [bus addItemWithTitle:@"校园环境声" action:@selector(flipSound:) keyEquivalent:@"u"].target=v;
#ifdef UCL_OPEN_HOUSE
 if(!eastCampus){
  self.rooms=[RoomWindow17 new];self.rooms.campus=win;
  [self.rooms placeIn:sub(@"近看")];
  self.rooms.fromCampus=^NSString*(){
   auto eye=nav.now();auto f=axis(eye);
   return jumpTag17(eye.eye.x,eye.eye.y,eye.eye.z,f.x,f.y,f.z);
  };
  self.rooms.activate=^(BOOL focus){
   // Separate advisory lock. Keep the concert animation, campus
   // sound and climate calculation paused while inspecting a room.
   if(focus){visiting17.state(true);inactiveKeys();soundscape.pause(true);}
   else visiting17.drop();
  };
 }
#endif
 auto edit=sub(@"编辑");
 [edit addItemWithTitle:@"剪切" action:@selector(cut:) keyEquivalent:@"x"];
 [edit addItemWithTitle:@"复制" action:@selector(copy:) keyEquivalent:@"c"];
 [edit addItemWithTitle:@"粘贴" action:@selector(paste:) keyEquivalent:@"v"];
 [edit addItemWithTitle:@"全选" action:@selector(selectAll:) keyEquivalent:@"a"];
 auto windows=sub(@"窗口");
 [windows addItemWithTitle:@"最小化" action:@selector(performMiniaturize:) keyEquivalent:@"m"];
 [windows addItemWithTitle:@"关闭" action:@selector(performClose:) keyEquivalent:@"w"];
 [windows addItemWithTitle:@"操作说明" action:@selector(viewHelp:) keyEquivalent:@"/"].target=v;
 NSApp.mainMenu=bar;
 [win center];[win makeKeyAndOrderFront:nil];[win makeFirstResponder:v];[NSApp activateIgnoringOtherApps:YES];
}
@end

