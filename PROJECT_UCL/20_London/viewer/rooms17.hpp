// Open House is optional and only linked by the desktop build.
// No bridge for native file access. This view can read exactly one subtree.
#pragma once
#import <Cocoa/Cocoa.h>
#import <WebKit/WebKit.h>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <unistd.h>
@interface RoomWindow17 : NSObject<WKNavigationDelegate,NSWindowDelegate>
@property(nonatomic,strong) NSWindow* panel;
@property(nonatomic,strong) WKWebView* surface;
@property(nonatomic,strong) NSURL* root;
@property(nonatomic,copy) NSString* latest;
@property(nonatomic,copy) NSString* error;
@property(nonatomic,copy) NSString*(^fromCampus)(void);
@property(nonatomic,copy) void(^activate)(BOOL);
@property(nonatomic,weak) NSWindow* campus;
@property(nonatomic,assign) BOOL checking;
-(void)placeIn:(NSMenu*)menu;
-(void)visit:(NSString*)route;
-(void)clear;
@end

static NSURL* bundledArea17(){
 return [NSBundle.mainBundle.resourceURL URLByAppendingPathComponent:@"OpenHouse" isDirectory:YES];
}
static NSString* jumpTag17(double x,double y,double z,double u,double v,double w){
 char record[192];
 if(!std::isfinite(x+y+z+u+v+w)||std::abs(u*u+v*v+w*w-1)>.002)return @"Mezzanine-1";
 // NSLocale does not participate in file fragments.
 snprintf(record,sizeof(record),"here,%.7f,%.7f,%.7f,%.7f,%.7f,%.7f",x,y,z,u,v,w);
 return [NSString stringWithUTF8String:record];
}
static NSArray<NSString*>* targets17(){
 return @[@"Mezzanine-1",@"Windows-1",@"Circle-2",@"3209",@"3303"];
}
@implementation RoomWindow17
-(void)placeIn:(NSMenu*)menu{
 NSMenuItem* near=[menu addItemWithTitle:@"从当前视点近看" action:@selector(open:) keyEquivalent:@"i"];
 near.target=self;near.tag=0;
 [menu addItem:[NSMenuItem separatorItem]];
 NSArray<NSString*>* names=@[@"学生中心　大阶梯",@"边沁厅　扇形窗",@"剧院　走下乐池",@"剧院　乐池俯视",@"剧院　前排座椅"];
 for(NSUInteger i=0;i<names.count;i++){
  NSMenuItem* item=[menu addItemWithTitle:names[i] action:@selector(open:) keyEquivalent:[NSString stringWithFormat:@"%lu",i+1]];
  item.target=self;item.tag=i+1;
  item.keyEquivalentModifierMask=NSEventModifierFlagCommand|NSEventModifierFlagOption;
 }
}
-(void)open:(NSMenuItem*)sender{
 NSInteger i=sender.tag;
 if(i==0&&self.fromCampus)[self visit:self.fromCampus()];
 else if(i>0&&i<=(NSInteger)targets17().count)[self visit:targets17()[i-1]];
}
-(void)failed:(NSString*)explain{
 self.error=explain?:@"WebKit";
 fprintf(stderr,"Open House: %s\n",self.error.UTF8String);
 if(self.checking||!self.panel||self.panel.attachedSheet)return;
 NSAlert* a=[NSAlert new];a.messageText=@"这次没有打开室内漫游";
 a.informativeText=[NSString stringWithFormat:@"%@\n可回到校园，或用浏览器打开 Explore / Open House / index.html。",self.error];
 [a addButtonWithTitle:@"回到校园"];
 __weak RoomWindow17* weak=self;
 [a beginSheetModalForWindow:self.panel completionHandler:^(NSModalResponse response){[weak.panel close];}];
}
-(void)visit:(NSString*)route{
 // Whitelist the six signed numbers or the built-in route IDs.
 if(![targets17() containsObject:route]&&![route hasPrefix:@"here,"])return;
 if(route.length>167||[route rangeOfCharacterFromSet:[NSCharacterSet characterSetWithCharactersInString:@"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,-+"].invertedSet].location!=NSNotFound)return;
 self.latest=route;self.error=nil;
 if(!self.root)self.root=bundledArea17();
 if(self.panel&&self.surface&&!self.surface.loading){
  [self.panel makeKeyAndOrderFront:nil];[self.panel makeFirstResponder:self.surface];
  [self.surface callAsyncJavaScript:@"const request=tag.startsWith('here,')?here17(tag):null; if(request){await openArea(request);return true;} const p=tag.split('-'); if(p.length===2){await openArea({key:p[0],index:Number(p[1])-1});}else{const photo=Number(p[0]);await openArea({key:sites.find(s=>STOPS[s].order.includes(photo)),photo});}return true;"
     arguments:@{@"tag":route} inFrame:nil inContentWorld:WKContentWorld.pageWorld
     completionHandler:^(id obj,NSError* err){if(err&&self.surface)[self failed:err.localizedDescription];}];
  return;
 }
 if(!self.panel){
  auto screen=self.campus.screen?:NSScreen.mainScreen;
  auto bounds=screen.visibleFrame;
  CGFloat w=self.checking?905:std::min<CGFloat>(1536,bounds.size.width*.9);
  CGFloat h=self.checking?663:std::min<CGFloat>(980,bounds.size.height*.88);
  auto frame=NSMakeRect(0,0,w,h);
  NSWindow* panel=[[NSWindow alloc]initWithContentRect:frame styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskMiniaturizable|NSWindowStyleMaskResizable backing:NSBackingStoreBuffered defer:NO];
  self.panel=panel;panel.delegate=self;panel.releasedWhenClosed=NO;
  panel.contentMinSize=NSMakeSize(710,513);
  panel.title=@"UCL   /   Open House     ·     ⌘W 返回校园";
  panel.titlebarAppearsTransparent=YES;
  panel.backgroundColor=[NSColor colorWithRed:.966 green:.957 blue:.927 alpha:1];
  panel.appearance=[NSAppearance appearanceNamed:NSAppearanceNameAqua];
  [panel setFrameTopLeftPoint:NSMakePoint(NSMidX(bounds)-w*.5,NSMidY(bounds)+panel.frame.size.height*.5)];
 }else{
  self.surface.navigationDelegate=nil;[self.surface stopLoading];self.surface=nil;
 }
 WKWebViewConfiguration* cfg=[WKWebViewConfiguration new];
 cfg.websiteDataStore=[WKWebsiteDataStore nonPersistentDataStore];
 cfg.preferences.javaScriptCanOpenWindowsAutomatically=NO;
 cfg.mediaTypesRequiringUserActionForPlayback=WKAudiovisualMediaTypeAll;
 NSString* start=[NSString stringWithFormat:@"if(location.hash!=='#%@'){try{history.replaceState(null,'','#%@');}catch(e){location.hash='%@';}}",route,route,route];
 [cfg.userContentController addUserScript:[[WKUserScript alloc]initWithSource:start injectionTime:WKUserScriptInjectionTimeAtDocumentStart forMainFrameOnly:YES]];
 WKWebView* web=[[WKWebView alloc]initWithFrame:self.panel.contentView.bounds configuration:cfg];
 web.navigationDelegate=self;web.autoresizingMask=NSViewWidthSizable|NSViewHeightSizable;
 web.allowsBackForwardNavigationGestures=NO;
 self.surface=web;self.panel.contentView=web;
 if(self.checking){
  self.panel.alphaValue=0;self.panel.ignoresMouseEvents=YES;self.panel.excludedFromWindowsMenu=YES;
  [self.panel orderBack:nil];
 }else{
  [self.panel makeKeyAndOrderFront:nil];[self.panel makeFirstResponder:web];
 }
 NSURL* entry=[self.root URLByAppendingPathComponent:@"index.html"];
 if(![NSFileManager.defaultManager isReadableFileAtPath:entry.path]){
  [self failed:@"找不到 Open House 数据。"];return;
 }
 [web loadFileURL:entry allowingReadAccessToURL:self.root];
}

-(void)webView:(WKWebView*)v decidePolicyForNavigationAction:(WKNavigationAction*)a decisionHandler:(void (^)(WKNavigationActionPolicy))decide{
 NSURL* u=a.request.URL;
 if(u.isFileURL&&a.targetFrame.mainFrame&&[u.URLByResolvingSymlinksInPath.path isEqualToString:[self.root.URLByResolvingSymlinksInPath.path stringByAppendingPathComponent:@"index.html"]]){
  decide(WKNavigationActionPolicyAllow);return;
 }
 // The artist credits are the only outbound links. No remote content
 // or new windows may replace, frame or script this document.
 if(a.navigationType==WKNavigationTypeLinkActivated&&!self.checking&&
    [@[@"https://huggingface.co/datasets/digitalrealitylab/HSRD-100",@"https://creativecommons.org/licenses/by/4.0/"] containsObject:u.absoluteString])
  [NSWorkspace.sharedWorkspace openURL:u];
 decide(WKNavigationActionPolicyCancel);
}
-(void)webView:(WKWebView*)v didFailNavigation:(WKNavigation*)navigation withError:(NSError*)error{
 if(v==self.surface&&error.code!=NSURLErrorCancelled)[self failed:error.localizedDescription];
}
-(void)webView:(WKWebView*)v didFailProvisionalNavigation:(WKNavigation*)navigation withError:(NSError*)error{
 if(v==self.surface&&error.code!=NSURLErrorCancelled)[self failed:error.localizedDescription];
}
-(void)webViewWebContentProcessDidTerminate:(WKWebView*)v{
 if(v==self.surface)[self failed:@"图形进程已结束。关闭其他大型场景后可从原机位再打开。"];
}
-(void)windowDidBecomeKey:(NSNotification*)note{if(self.activate)self.activate(YES);}
-(void)windowDidResignKey:(NSNotification*)note{if(self.activate)self.activate(NO);}
-(void)clear{
 if(self.activate)self.activate(NO);
 self.panel.delegate=nil;
 self.surface.navigationDelegate=nil;
 [self.surface stopLoading];
 self.panel.contentView=nil;self.surface=nil;self.panel=nil;
}
-(void)windowWillClose:(NSNotification*)note{
 [self clear];
 if(!self.checking&&self.campus.isVisible&&NSApp.isActive)[self.campus makeKeyAndOrderFront:nil];
}
@end
// This test uses the production navigation delegate, room selector,
// JS engine and WebGL. It never requests keyboard focus.
static void pulse17(double seconds){
 NSDate* end=[NSDate dateWithTimeIntervalSinceNow:seconds];
 while(end.timeIntervalSinceNow>0) {
  @autoreleasepool { [NSRunLoop.currentRunLoop runMode:NSDefaultRunLoopMode beforeDate:end]; }
 }
}
static bool expect17(bool value,NSString* message){
 if(!value)fprintf(stderr,"Open House check failed: %s\n",message.UTF8String);
 return value;
}
static id evaluate17(RoomWindow17* room,NSString* source){
 __block id item=nil;__block BOOL done=NO;
 [room.surface evaluateJavaScript:source completionHandler:^(id obj,NSError* err){
  if(err)fprintf(stderr,"WebKit: %s\n",err.description.UTF8String);
  item=obj;done=YES;
 }];
 NSDate* limit=[NSDate dateWithTimeIntervalSinceNow:24];
 while(!done&&limit.timeIntervalSinceNow>0)pulse17(.018);
 return done?item:nil;
}
static NSDictionary* ready17(RoomWindow17* room,NSString* target){
 NSDate* limit=[NSDate dateWithTimeIntervalSinceNow:49];NSDictionary* result=nil;
 while(!room.error&&limit.timeIntervalSinceNow>0){
  pulse17(.126);
  if(room.surface.loading)continue;
  result=evaluate17(room,@"(()=>{if(document.body?.dataset?.ready==='loading'&&typeof paint==='function'&&loaded&&!started){el('quality').value='low';paint(performance.now(),true);}const state=document.body?.dataset?.ready;if(!state||state!=='yes')return {hidden:document.hidden,state:state||'pending',status:document.getElementById('status')?.textContent||''};return {state,site,occluded:document.hidden,type:path.kind,route:path.route,id:path.id,entry:document.body.dataset.entry||'',x:path.pos[0],y:path.pos[1],z:path.pos[2],g:renderer.g.getError(),samples,drawn:renderer.metrics.drawn,wide:canvas.width,high:canvas.height,view:document.querySelector('#title').textContent,more:Math.max(0,document.documentElement.scrollWidth-innerWidth),timer:performance.now()};})()");
  if([result[@"state"]isEqual:@"error"])break;
  if([result[@"state"]isEqual:@"yes"]&&[result[@"site"]isEqual:target]&&[result[@"drawn"]longLongValue]>100&&![result[@"g"]intValue]&&![result[@"more"]intValue])return result;
 }
 fprintf(stderr,"Wait ended: %s\n",result.description.UTF8String);
 return nil;
}
static bool write17(RoomWindow17* owner,NSString* file){
 __block BOOL done=NO,ok=NO;
 WKSnapshotConfiguration* cfg=[WKSnapshotConfiguration new];
 cfg.snapshotWidth=@(owner.surface.bounds.size.width*.55);
 [owner.surface takeSnapshotWithConfiguration:cfg completionHandler:^(NSImage* im,NSError* error){
  if(im){
   NSBitmapImageRep* pixels=[NSBitmapImageRep imageRepWithData:im.TIFFRepresentation];
   NSData* jpg=[pixels representationUsingType:NSBitmapImageFileTypeJPEG properties:@{NSImageCompressionFactor:@.94}];
   ok=[jpg writeToFile:file atomically:YES];
  }
  if(error)fprintf(stderr,"Snapshot: %s\n",error.localizedDescription.UTF8String);
  done=YES;
 }];
 NSDate* limit=[NSDate dateWithTimeIntervalSinceNow:20];
 while(!done&&limit.timeIntervalSinceNow>0)pulse17(.03);
 return done&&ok;
}

static int interiorTest17(NSURL* root,NSString* folder){
 @autoreleasepool{
  [NSApplication sharedApplication];[NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
  RoomWindow17* room=[RoomWindow17 new];room.root=root;room.checking=YES;
  auto fm=[NSFileManager defaultManager];
  if(![fm createDirectoryAtPath:folder withIntermediateDirectories:YES attributes:nil error:nil])return 2;
  NSString* path=[folder stringByAppendingPathComponent:@"native.json"];
  NSMutableArray* rows=[NSMutableArray new];
  NSMenu* slots=[NSMenu new];
  [room placeIn:slots];
  if(!expect17(slots.itemArray.count==7,@"Menu"))return 3;
  room.fromCampus=^NSString*(){return jumpTag17(35.182,67.7421112,3.6512933,0.,-1.,0.);};
  [room open:[slots itemAtIndex:0]];
  NSDictionary* first=ready17(room,@"Mezzanine");
  if(!expect17(first&&[first[@"entry"]isEqual:@"walk"]&&[first[@"type"]isEqual:@"walk"]&&
       std::abs([first[@"x"]doubleValue]-35.182)<.025&&std::abs([first[@"y"]doubleValue]-67.7421112)<.025,@"Matched floor"))return 4;
  [rows addObject:first];
  NSString* test=@"(()=>{const origin=path.pos.slice();const moved=path.advance(0,.06,0);path.follow(.12);flag(false);return moved&&Math.hypot(...minus(path.pos,origin))>.01;})()";
  if(!expect17([evaluate17(room,test)boolValue],@"Metre scale walk"))return 5;
  NSArray* checks=@[@[@"Mezzanine",@2,@0],@[@"Windows",@3,@0],@[@"Circle",@4,@1],@[@"Circle",@5,@3209],@[@"Panel",@6,@3303]];
  for(NSArray* test in checks){
   NSString* area=test[0];
   NSMenuItem* sender=[slots itemAtIndex:[test[1]integerValue]];
   if(!expect17(sender.target==room&&sender.action==@selector(open:),@"Menu dispatch"))return 6;
   [room open:sender];pulse17(.39);
   NSDictionary* state=ready17(room,area);
   long n=[test[2]integerValue];
   BOOL expected=n>100?([state[@"type"]isEqual:@"camera"]&&[state[@"id"]integerValue]==n):
                       ([state[@"type"]isEqual:@"walk"]&&[state[@"route"]integerValue]==n);
   if(!expect17(state&&expected,state.description?:area))return 7;
   [rows addObject:state];
   if(n>100){
    NSNumber* valid=evaluate17(room,@"(()=>{comparison(true);return comparing;})()");
    if(!expect17(valid.boolValue,@"Split"))return 8;
    bool ok=false;for(int j=0;j<80&&!ok;++j){pulse17(.08);ok=[evaluate17(room,@"comparing&&film.complete&&film.naturalWidth>=300")boolValue];}
    if(!expect17(ok,@"Image width"))return 9;
   }
   pulse17(.28);
   NSString* photo=[NSString stringWithFormat:@"%@-%ld.jpg",area,n];
   if(!expect17(write17(room,[folder stringByAppendingPathComponent:photo]),photo))return 10;
   fprintf(stderr,"Checked %s %s\n",photo.UTF8String,[state[@"drawn"]description].UTF8String);
  }
  [room.panel close];pulse17(.14);
  if(!expect17(!room.panel&&!room.surface,@"Released web view"))return 11;
  NSData* record=[NSJSONSerialization dataWithJSONObject:rows options:NSJSONWritingPrettyPrinted error:nil];
  if(![record writeToFile:path atomically:YES])return 12;
  return 0;
 }
}
