// Trial executable only. This panel has no keyboard focus, input monitor,
// audio or screen reader. It measures only its own Metal drawable timestamps.
// The scene is rendered at the specified resolution into a small live layer.
#pragma once
static int screencheck3() {
    if(CGDisplayIsAsleep(CGMainDisplayID())||!CGDisplayIsActive(CGMainDisplayID())){
        fprintf(stderr,"Display is inactive. Retry after a normal wake.\n");
        return 4;
    }
    [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
    [NSApp finishLaunching];
    map3D.crowd.continuous(true);map3D.fleet.continuous(true);
    auto f=NSScreen.mainScreen.visibleFrame;
    auto rect=NSMakeRect(NSMaxX(f)-336.,NSMinY(f)+16.,320.,180.);
    auto win=[[NSPanel alloc]initWithContentRect:rect
        styleMask:NSWindowStyleMaskBorderless|NSWindowStyleMaskNonactivatingPanel
        backing:NSBackingStoreBuffered defer:NO];
    win.opaque=YES;win.hasShadow=NO;win.hidesOnDeactivate=NO;
    win.level=NSFloatingWindowLevel;win.ignoresMouseEvents=YES;win.releasedWhenClosed=NO;
    win.collectionBehavior=NSWindowCollectionBehaviorTransient|NSWindowCollectionBehaviorIgnoresCycle;
    auto v=[[CampusView alloc]initWithFrame:NSMakeRect(0.,0.,320.,180.) device:gpu];
    v.paused=YES;v.autoResizeDrawable=NO;v.drawableSize=CGSizeMake(W,H);
    v.framebufferOnly=YES;v.colorPixelFormat=MTLPixelFormatBGRA8Unorm;
    v.preferredFramesPerSecond=60;win.contentView=v;
    [v setBoundsSize:NSMakeSize(960.,540.)];
    [v arrange];v.delegate=v;v.stats=YES;v.sprint=NO;
    nav.hud=true;nav.precise=false;nav.pace=0;map3D.optic.preset=0;
    // No key or mouse events. Set the in-memory navigation inputs only.
    struct ShotTest {const char* label;int route,at,view,key,weather;};
    const ShotTest tests[]={{"walk",0,0,2,13,0},{"gate",116,403,0,-1,0},
                            {"pit",1215,57,0,-1,0},{"rain",0,0,284,124,6}};
    bool ok=true;int n=0;
    for(const auto& test:tests)@autoreleasepool{
        refresh3->show(false);inactiveKeys();
        if(test.route)goto3(1,test.route,test.at);
        else goto3(0,test.view,0);
        nav.weather=test.weather;
        if(test.key>=0){nav.input(test.key);nav.keys[test.key]=true;}
        auto p=nav.eye;
        foreground3.touch();v.refreshed=0;v.statsStart=0;
        if(n++==0){[win orderFrontRegardless];[win displayIfNeeded];}
        auto start=CACurrentMediaTime();v.previous=start;
        double next=start;
        while(CACurrentMediaTime()-start<2.74)@autoreleasepool{
            const double tick=CACurrentMediaTime();
            if(tick>=next){
                [v draw];
                next+=std::max(1.,1.+floor((tick-next)*60.))/60.;
            }
            auto wait=std::max(0.,std::min(.008,next-CACurrentMediaTime()));
            auto e=[NSApp nextEventMatchingMask:NSEventMaskAny untilDate:[NSDate dateWithTimeIntervalSinceNow:wait]
                          inMode:NSDefaultRunLoopMode dequeue:YES];
            if(e)[NSApp sendEvent:e];
        }
        auto now=CACurrentMediaTime();auto r=refresh3->read(now);
        printf("window %s %d x %d presented %.2f submit %.2f p90 %.2f ms gpu %.2f ms count %d done %d travel %.3f duration %.3f low %d\n",
          test.label,W,H,r.screen,v.measured,r.slow,r.gpu,r.shown,r.completed,
          distance(p.xy,nav.eye.xy),now-start,int(NSProcessInfo.processInfo.lowPowerModeEnabled));
        fflush(stdout);ok=ok&&r.screen>0.&&r.gpu>0.&&r.shown>=3;
        if(!r.completed)break;
    }
    v.paused=YES;v.delegate=nil;refresh3->show(false);foreground3.drop();
    [win orderOut:nil];[win close];lap3.drain();
    return ok?0:3;
}
