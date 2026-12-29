"""Validate the index and optionally run a headless, off-screen AppKit harness.

python3 -B viewer/guide3_tests.py logs/Rain17.json east/logs/UCL_East_002.json --native
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import dist
import argparse
import json
import subprocess
import sys
import guide3 as g

HARNESS = r'''
#import "guide3.hpp"
#include <cstdio>

static void demand(BOOL ok,NSString *reason) {
    if(!ok) { fprintf(stderr,"FAIL: %s\n",reason.UTF8String); exit(9); }
}
static NSDictionary *choice(UCLGuide *g) { return [g valueForKey:@"selection"]; }
static NSString *first(UCLGuide *g,NSString *s) {
    [g search:s]; return choice(g)[@"title"]?:@"";
}
static void seek(UCLGuide *g,NSString *q, NSString *expected) {
    NSString *name=first(g,q);
    demand([name localizedCaseInsensitiveContainsString:expected],
        [NSString stringWithFormat:@"Query '%@' returned '%@', expected '%@'",q,name,expected]);
}
static NSEvent *key(NSWindow *win,unsigned short code, NSEventModifierFlags flags=0) {
    return [NSEvent keyEventWithType:NSEventTypeKeyDown location:NSZeroPoint modifierFlags:flags
        timestamp:0 windowNumber:win.windowNumber context:nil characters:@"" charactersIgnoringModifiers:@""
        isARepeat:NO keyCode:code];
}
static void capture(NSView *v,NSString *base,NSString *suffix) {
    if(!base.length)return;
    [v layoutSubtreeIfNeeded]; [v displayIfNeeded];
    NSBitmapImageRep *bitmap=[v bitmapImageRepForCachingDisplayInRect:v.bounds];
    demand(bitmap!=nil,@"No off-screen bitmap");
    [v cacheDisplayInRect:v.bounds toBitmapImageRep:bitmap];
    NSString *path=[base stringByAppendingFormat:@"-%@.png",suffix];
    NSInteger width=NSWidth(v.bounds),height=NSHeight(v.bounds);
    NSBitmapImageRep *one=[[NSBitmapImageRep alloc]initWithBitmapDataPlanes:NULL pixelsWide:width pixelsHigh:height bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
    [NSGraphicsContext saveGraphicsState];
    NSGraphicsContext.currentContext=[NSGraphicsContext graphicsContextWithBitmapImageRep:one];
    [bitmap drawInRect:v.bounds]; [NSGraphicsContext restoreGraphicsState];
    NSData *image=[one representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
    demand([image writeToFile:path atomically:YES],@"Could not save sample");
}
static void check(NSString *json,NSString *base) {
    NSURL *url=[NSURL fileURLWithPath:json];
    NSDictionary *data=[NSJSONSerialization JSONObjectWithData:[NSData dataWithContentsOfURL:url] options:0 error:nil];
    BOOL east=[data[@"campus"]isEqual:@"east"];
    NSRect size=NSMakeRect(0,0,1440,810);
    NSWindow *w=[[NSWindow alloc]initWithContentRect:size styleMask:NSWindowStyleMaskBorderless
                                           backing:NSBackingStoreBuffered defer:NO];
    w.releasedWhenClosed=NO; w.backgroundColor=[NSColor colorWithSRGBRed:.32 green:.36 blue:.4 alpha:1];
    NSView *canvas=w.contentView;
    UCLGuide *g=[[UCLGuide alloc]initWithFrame:canvas.bounds]; [canvas addSubview:g];
    __block NSInteger act=-1,ident=-1,frame=-1,calls=0;
    UCLGuideJump jump=^(NSInteger a,NSInteger k,NSInteger f){act=a;ident=k;frame=f;calls++;};
    demand(![g loadURL:nil jump:jump],@"Nil URL loaded");
    demand([g loadURL:url jump:jump],@"Could not load JSON");
    demand(!g.visible,@"Guide opens unexpectedly");
    NSArray *places=data[@"places"],*walks=data[@"walks"],*views=data[@"views"];
    NSArray *at=places[0][@"at"];
    double x=[at[0]doubleValue],y=[at[1]doubleValue],z=[at[2]doubleValue];
    [g updateX:x y:y z:z dx:0 dy:1 route:-1 hud:YES];
    [g layoutSubtreeIfNeeded];
    UCL3Map *mini=[g valueForKey:@"mini"],*map=[g valueForKey:@"map"];
    [g updateViewProjection:matrix_identity_float4x4];
    demand(!mini.hidden,@"Missing HUD");
    demand([g hitTest:NSMakePoint(750,410)]==nil,@"Hidden modal blocked the renderer");
    NSPoint mp=[g convertPoint:NSMakePoint(32,32) fromView:mini];
    demand([g hitTest:[g convertPoint:mp toView:canvas]]==mini,@"Mini was not clickable");
    UCL3Readout *readout=[g valueForKey:@"readout"];
    demand([readout.direction containsString:east?@"000.0°":@"055.7°"],@"Wrong compass from +Y");
    demand([readout.position containsString:@"Z "],@"Missing eye height");
    demand([g hitTest:[canvas convertPoint:NSMakePoint(15,15) fromView:readout]]==nil,@"Readout blocked the renderer");
    capture(canvas,base,@"hud");
    demand([g handleKeyEvent:key(w,5)]&&g.visible,@"G did not open");
    demand(mini.hidden,@"Mini remains behind guide");
    demand([[g valueForKey:@"results"]count]==places.count,@"Wrong place count");
    capture(canvas,base,@"open");
    [g handleKeyEvent:key(w,125)];
    demand([choice(g)[@"title"]isEqual:places[1][@"title"]],@"Down arrow failed");
    [g handleKeyEvent:key(w,126)];
    demand([choice(g)[@"title"]isEqual:places[0][@"title"]],@"Up arrow failed");
    if(east) {
        seek(g,@"MG",@"Marshgate"); seek(g,@"ops",@"One Pool Street");
        seek(g,@"east libray",@"East Library");seek(g,@"Thornton",@"Thornton Bridge");
        seek(g,@"食堂",@"Refectory");seek(g,@"gaia",@"Marshgate");
        seek(g,@"UCL East Library",@"UCL East Library");seek(g,@"UCL East Cinema",@"UCL East Cinema");
        seek(g,@"refectory",@"Refectory");seek(g,@"OPS cafe",@"One Pool Street Café");
    } else {
        seek(g,@"SC",@"Student Centre");seek(g,@"JBR",@"Jeremy Bentham Room");
        seek(g,@"Huntley",@"The Huntley");seek(g,@"Phineas",@"Phineas");
        seek(g,@"Huntely",@"The Huntley");seek(g,@"Phineas Bar",@"Phineas");
        seek(g,@"2.04",@"Student Centre · 2.04");seek(g,@"CAM 002",@"The Portico");
        seek(g,@"教室 2.23",@"Chadwick · 2.23");seek(g,@"room 500",@"Mathematics · 500");
        seek(g,@"Gordon's Cafe",@"Gordon");seek(g,@"MULLY’S",@"Mully");
        seek(g,@"Refectory",@"Refectory");seek(g,@"ioe",@"Institute of Education");
        seek(g,@"science libary",@"Science Library");seek(g,@"Main Libary",@"Main Library");
        seek(g,@"考古图书馆",@"Archaeology Library");seek(g,@"图书馆",@"Library");
        seek(g,@"physics",@"Physics & Astronomy");seek(g,@"Maths",@"Mathematics");
        seek(g,@"South Cloister",@"South Cloisters");seek(g,@"南廊",@"South Cloisters");
        seek(g,@"UCL Main Library",@"Main Library");seek(g,@"University College London SC",@"Student Centre");
        seek(g,@"UCL Art Museum",@"Art Museum");seek(g,@"UCL Physics",@"Physics & Astronomy");
        if([[places valueForKey:@"title"]containsObject:@"South Gate"]){
            seek(g,@"South Gate",@"South Gate");seek(g,@"南门",@"South Gate");
            seek(g,@"Malet Place",@"Malet Place");seek(g,@"马利特巷入口",@"Malet Place Gates");
            seek(g,@"Darwin Building",@"Darwin Building");seek(g,@"达尔文大堂",@"Darwin · Lobby");
            seek(g,@"达尔文楼梯",@"Darwin · Stair");seek(g,@"Darwin Walk",@"Darwin Walk");
            seek(g,@"Institute of Making",@"Institute of Making");seek(g,@"工坊入口",@"Institute of Making · Door");
            seek(g,@"材料样品",@"Making · Samples");seek(g,@"工作台",@"Making · Workshop");
            seek(g,@"工程楼大堂",@"MPEB · Lobby");seek(g,@"解剖楼侧巷",@"Anatomy Yard");
            seek(g,@"pizza",@"Street Slice");seek(g,@"埃及馆入口",@"Petrie · Door");
        }
        if([[places valueForKey:@"title"]containsObject:@"IOE · Reception"]){
            seek(g,@"IOE大堂",@"IOE · Reception");seek(g,@"IOE楼梯",@"Main Stair");
            seek(g,@"IOE走廊",@"Level 4");seek(g,@"下沉门厅",@"Lower Level 3");
            seek(g,@"宿舍前台",@"Ramsay · Reception");seek(g,@"Ramsay stair",@"Courtyard Stair");
            seek(g,@"宿舍走廊",@"Ramsay · First Floor");seek(g,@"餐厅楼梯",@"Lower Landing");
            seek(g,@"数学楼入口",@"25 Gordon Street · Door");seek(g,@"数学楼大堂",@"Welcome");
            seek(g,@"数学楼楼梯",@"Union Stair");seek(g,@"数学楼梯间",@"Fourth Floor");
            seek(g,@"数学楼走廊",@"Lecture Corridor");seek(g,@"数学系六楼",@"Office Passage");
        }
        if([[places valueForKey:@"title"]containsObject:@"Japan Monument"]){
            seek(g,@"长州五杰",@"Japan Monument");seek(g,@"樱花",@"Japanese Garden");
            seek(g,@"Fragments",@"Fragments of Memory");seek(g,@"日式庭院",@"Japanese Garden");
        }
        seek(g,@"Advice Service",@"Advice Service");seek(g,@"咨询处",@"Advice Service");
        if([[places valueForKey:@"title"]containsObject:@"Volunteering"]){
            demand([choice(g)[@"key"]integerValue]==1741&&[choice(g)[@"kind"]isEqual:@"室内选区"],
                @"New Guide failed to switch from stair landing to reception");
            seek(g,@"志愿者",@"Volunteering");seek(g,@"Social Impact",@"Social Impact");
            demand([choice(g)[@"key"]integerValue]==1757,@"Social Impact camera lost");
        } else demand([choice(g)[@"kind"]isEqual:@"仅到门外"],@"Guide offered an absent reception");
        if([[places valueForKey:@"title"]containsObject:@"Harrie Massey Lecture Theatre"]){
            seek(g,@"E28",@"Harrie Massey");seek(g,@"教室 706",@"706");
            seek(g,@"UCL Physics E28",@"Harrie Massey");seek(g,@"UCL Maths 706",@"706");
            seek(g,@"A13",@"A13");seek(g,@"A1/3",@"A1/3");
            seek(g,@"room A13",@"A13");seek(g,@"教室 A1/3",@"A1/3");
            seek(g,@"room E28",@"Harrie Massey");seek(g,@"706教室",@"Mathematics · 706");
        }
        if([[places valueForKey:@"title"]containsObject:@"Housman Room"]){
            seek(g,@"ASCR",@"Housman Room");seek(g,@"Housman bar",@"Housman Room · Bar");
            seek(g,@"North Junction",@"North Junction");
        }
        if([[places valueForKey:@"title"]containsObject:@"Graduate Hub"])seek(g,@"研究生中心",@"Graduate Hub");
        seek(g,@"十字楼",@"Cruciform");seek(g,@"邊沁厅",@"Jeremy Bentham Room");
        seek(g,@"SWC",@"Sainsbury");demand([choice(g)[@"kind"]isEqual:@"仅外观"],@"Façade labelled indoor");
        seek(g,@"theater",@"Bloomsbury Theatre");seek(g,@"Garden Room",@"Garden Room");
        seek(g,@"JBR",@"Jeremy Bentham Room");
    }
    capture(canvas,base,@"search");
    [g search:@""];
    NSPopUpButton *picker=[g valueForKey:@"categories"];
    [picker selectItemWithTitle:@"餐饮"];[g filterChanged:nil];
    demand([choice(g)[@"cat"] isEqual:@"餐饮"],@"Food filter failed");
    for(NSDictionary *r in [g valueForKey:@"results"])demand([r[@"cat"]isEqual:@"餐饮"],@"Category leaked");
    [picker selectItemAtIndex:0];[g filterChanged:nil];
    if(!east) for (NSDictionary *r in views)if([r[@"key"]intValue]==1600) {
        first(g,@"1600");demand([choice(g)[@"key"] intValue]==1600 && [choice(g)[@"section"]intValue]==2,@"Missing CAM 1600");
        if([[places valueForKey:@"title"]containsObject:@"Lower Refectory"]){
            seek(g,@"食堂",@"Lower Refectory");seek(g,@"refectory",@"Lower Refectory");
        }
    }
    seek(g,east?@"MG":@"SC",east?@"Marshgate":@"Student Centre");
    NSInteger k=[choice(g)[@"key"]integerValue];NSArray *door=choice(g)[@"door"];
    NSNumber *track=choice(g)[@"route"];
    demand(door.count==3 && track,@"Missing approach");
    [g handleKeyEvent:key(w,36)];demand(calls==1&&act==0&&ident==k&&!g.visible,@"Static jump failed");
    [g toggle];[g handleKeyEvent:key(w,36,NSEventModifierFlagCommand)];
    demand(calls==2&&act==[door[0]integerValue]&&ident==[door[1]integerValue]&&frame==[door[2]integerValue]&&!g.visible,@"Door jump failed");
    [g toggle];[g handleKeyEvent:key(w,36,NSEventModifierFlagOption)];
    demand(calls==3&&act==1&&ident==track.integerValue&&!g.visible,@"Playback jump failed");
    [g toggle];[g revealRoute:nil];
    demand([choice(g)[@"section"]integerValue]==1 && [choice(g)[@"key"] isEqual:track],@"Route preview failed");
    [g setStation:.67];
    NSInteger target=llround(.67*([choice(g)[@"frames"]integerValue]-1));
    capture(canvas,base,@"route");
    auto *profile=(UCL3Section*)[g valueForKey:@"profile"];
    demand(!profile.hidden && [profile.accessibilityLabel containsString:@"剩余"],@"Missing route elevation");
    [g handleKeyEvent:key(w,36)];
    demand(calls==4&&act==2&&ident==track.integerValue&&frame==target&&!g.visible,@"Mid-route jump failed");
    [g toggle]; [g search:@""]; [g handleKeyEvent:key(w,19,NSEventModifierFlagCommand)];
    demand([[g valueForKey:@"results"]count]==walks.count,@"Wrong route count");
    [g handleKeyEvent:key(w,20,NSEventModifierFlagCommand)];
    demand([[g valueForKey:@"results"]count]==views.count,@"Wrong camera count");
    [g handleKeyEvent:key(w,18,NSEventModifierFlagCommand)];
    demand([[g valueForKey:@"results"]count]==places.count,@"Wrong second place count");
    first(g,east?@"120":@"116");
    demand([choice(g)[@"section"]integerValue]==1,@"Number didn't find walk");
    [g setStation:1]; target=[choice(g)[@"frames"]integerValue]-1;
    [g handleKeyEvent:key(w,36)];
    demand(calls==5&&act==2&&frame==target,@"Last sample off by one");
    first(g,@"zzzzzzzzzzzzzz"); demand(!choice(g),@"No-result search failed");
    [g handleKeyEvent:key(w,36)]; demand(calls==5 && g.visible,@"Empty search jumped");
    first(g,@"");[g nearChanged:nil];
    demand([choice(g)[@"key"]isEqual:places[0][@"key"]],@"Near sorting missed current place");
    [g nearChanged:nil];
    [map home];capture(canvas,base,@"whole");
    [map displayIfNeeded];
    NSArray *targets=[map valueForKey:@"targets"];
    demand(targets.count>0,@"Map contains no interactive labels");
    NSDictionary *last=targets.lastObject;
    NSRect box=[last[@"box"] rectValue];
    NSPoint click=[map convertPoint:NSMakePoint(NSMidX(box),NSMidY(box)) toView:nil];
    NSEvent *event=[NSEvent mouseEventWithType:NSEventTypeLeftMouseUp location:click modifierFlags:0
           timestamp:0 windowNumber:w.windowNumber context:nil eventNumber:1 clickCount:1 pressure:1];
    [map mouseDown:event]; [map mouseUp:event];
    demand([choice(g)[@"title"] isEqual:last[@"place"][@"title"]],@"Map selection failed");
    [g dismiss];
    NSDictionary *common=nil;
    for(NSDictionary *r in walks)if([r[@"key"] integerValue]==(east?94:90))common=r;
    demand(common!=nil,@"Expected initial route removed");
    NSArray *point=common[@"at"];
    [g updateX:[point[0]doubleValue] y:[point[1]doubleValue] z:[point[2]doubleValue]
       dx:1 dy:0 route:[common[@"key"]integerValue] hud:YES];
    demand([g handleKeyEvent:key(w,21,NSEventModifierFlagCommand)],@"Command 4 failed");
    demand(g.visible && [choice(g)[@"section"]intValue]==1 && picker.indexOfSelectedItem==1,@"No connection found");
    demand(![choice(g)[@"key"]isEqual:common[@"key"]],@"Active route ranked above connecting one");
    [g setStation:.37]; target=llround(.37*([choice(g)[@"frames"]integerValue]-1));
    capture(canvas,base,@"nearby");
    [g handleKeyEvent:key(w,36,NSEventModifierFlagOption)];
    demand(calls==6&&!g.visible&&act==1&&frame==target&&frame>0,@"Playback from chosen station failed");
    if(!east && [[places valueForKey:@"title"]containsObject:@"Wilkins Terrace Link"]){
        seek(g,@"穿堂",@"Wilkins Terrace Link");
        NSNumber *linkKey=choice(g)[@"route"];
        NSDictionary *source=nil;
        for(NSDictionary *q in walks)if([linkKey isEqual:q[@"key"]])source=q;
        if(source && [[places valueForKey:@"title"]containsObject:@"Lower Terrace"]){
            NSArray *line=source[@"line"];NSUInteger n=line.count;
            [g dismiss];
            [g updateX:[line[n-3]doubleValue] y:[line[n-2]doubleValue] z:[line[n-1]doubleValue]
               dx:-1 dy:0 route:linkKey.integerValue hud:YES];
            demand([g handleKeyEvent:key(w,21,NSEventModifierFlagCommand)],@"Gordon connector unavailable");
            BOOL lower=NO,north=NO;
            for(NSDictionary *link in [g valueForKey:@"results"]){
                lower|=[link[@"title"]containsString:@"Gordon passage to the lower court"];
                north|=[link[@"title"]containsString:@"Gordon passage to North Cloisters"];
            }
            demand(lower && north,@"Terrace routes missing at common endpoint");
            capture(canvas,base,@"passage");
            seek(g,@"餐台",@"Servery");
            seek(g,@"露台到食堂",@"North Stair");
            seek(g,@"主楼露台",@"Wilkins Terrace");
        }
    }
    [w setContentSize:NSMakeSize(768,432)]; [canvas layoutSubtreeIfNeeded];
    [g search:east?@"ops":@"phineas"];
    capture(canvas,base,@"small");
    demand(NSWidth(g.bounds)==768,@"Autoresizing failed");
    [g handleKeyEvent:key(w,53)];demand(!g.visible,@"Escape did not close");
    [g updateX:x y:y z:z dx:1 dy:0 route:track.integerValue hud:NO];
    demand(mini.hidden&&readout.hidden,@"HUD ignored hide flag");
    [g updateX:x y:y z:z dx:1 dy:0 route:track.integerValue hud:YES];
    demand(!mini.hidden && mini.active==track.integerValue,@"HUD ignored route");
    capture(canvas,base,@"playing");
    [g updateX:[point[0]doubleValue] y:[point[1]doubleValue] z:[point[2]doubleValue]
       dx:.4 dy:-.7 route:[common[@"key"]integerValue] hud:YES];
    capture(canvas,base,@"live");
    // The virtual camera faces an actual destination. The isolated overlay
    // must never hide pan/drag input or generate a jump on an ordinary lock.
    UCL3Compass *sight=[g valueForKey:@"compass"];
    auto view=[](simd_float3 eye,float heading){
        return simd_transpose(simd_matrix(simd_make_float4(heading,0.f,0.f,-heading*eye.x),
                         simd_make_float4(0.f,0.f,1.8f,-1.8f*eye.z),simd_make_float4(0.f,0.f,0.f,.02f),
                         simd_make_float4(0.f,heading,0.f,-heading*eye.y)));
    };
    simd_float3 object=ucl_g3::coordinate(at),once=object-simd_make_float3(0.f,4.5f,0.f);
    [g updateX:once.x y:once.y z:once.z dx:0 dy:1 route:-1 hud:YES];
    [g updateViewProjection:view(once,1.f)];
    demand(sight.hidden,@"Point labels should start disabled");
    NSInteger total=calls;
    __block int sightTests=0;
    [g setVisibilityCheck:^BOOL(simd_float3 eye,simd_float3 target){sightTests++;return NO;}];
    demand([g handleKeyEvent:key(w,34)]&&!sight.hidden,@"I did not enable discovery");
    demand(!sight.focus&&sightTests==1,@"Occluded destination reported as visible");
    [g setVisibilityCheck:^BOOL(simd_float3 eye,simd_float3 target){sightTests++;return YES;}];
    [g updateViewProjection:view(once,1.f)];
    demand([sight.focus[@"title"]isEqual:places[0][@"title"]],@"Projected POI focus mismatch");
    demand(!sight.label.hidden,@"Missing projected label");
    if(!east)demand([sight.label.detail containsString:@"主庭院"],@"Bilingual pin missing");
    NSPoint tip=[sight.label convertPoint:sight.label.tip toView:g];
    demand(ucl_g3::gap(tip,NSMakePoint(NSMidX(g.bounds),NSMidY(g.bounds)))<1.51,@"Incorrect perspective projection");
    demand([g hitTest:[g convertPoint:tip toView:canvas]]==nil,@"Label consumed a camera gesture");
    capture(canvas,base,@"pin");
    demand([g handleKeyEvent:key(w,36)]&&sight.fixed&&mini.destination&&calls==total,@"Lock jumped or failed");
    [g handleKeyEvent:key(w,5)];
    demand(g.visible&&[choice(g)[@"title"]isEqual:sight.fixed[@"title"]],@"G forgot nearest locked POI");
    demand([[[g valueForKey:@"point"]title]isEqual:@"取消指路"],@"Locked row should allow cancellation");
    [g dismiss];
    [g updateViewProjection:view(once,-1.f)];
    demand(sight.label.edge&&[sight.label.detail containsString:@"回头"],@"No bearing at back of eye");
    demand(NSContainsRect(sight.bounds,sight.label.frame),@"Off-screen direction");
    capture(canvas,base,@"bearing");
    [g setVisibilityCheck:^BOOL(simd_float3 eye,simd_float3 target){return NO;}];
    simd_float3 partition=object-simd_make_float3(0.f,.64f,0.f);
    [g updateX:partition.x y:partition.y z:partition.z dx:0 dy:1 route:-1 hud:YES];
    [g updateViewProjection:view(partition,1.f)];
    demand(!sight.label.arrived&&[sight.label.detail containsString:@"有遮挡"],@"Arrival behind wall");
    [g setVisibilityCheck:nil];
    simd_float3 upstairs=object-simd_make_float3(0.f,.1f,1.12f);
    [g updateX:upstairs.x y:upstairs.y z:upstairs.z dx:0 dy:1 route:-1 hud:YES];
    [g updateViewProjection:view(upstairs,1.f)];
    demand(!sight.label.arrived&&sight.label.edge,@"Arrival on stair landing");
    demand([g handleKeyEvent:key(w,34)]&&sight.hidden&&sight.fixed&&!mini.destination,@"I forgot pin");
    demand([g handleKeyEvent:key(w,34)]&&!sight.hidden&&sight.fixed&&mini.destination,@"I did not restore pin");
    [g setVisibilityCheck:nil];
    [g updateX:x y:y z:z dx:0 dy:1 route:-1 hud:YES];
    [g updateViewProjection:view(object,1.f)];
    demand(sight.label.arrived,@"Arrival not detected");
    capture(canvas,base,@"arrival");
    [g handleKeyEvent:key(w,53)];
    demand(sight.hidden&&!sight.fixed&&!mini.destination,@"Marker cancellation failed");
    seek(g,east?@"MG":@"JBR",east?@"Marshgate":@"Jeremy Bentham");
    [g handleKeyEvent:key(w,37,NSEventModifierFlagCommand)];
    demand(!g.visible&&sight.fixed&&calls==total,@"Map direction should not jump");
    [g updateX:x y:y z:z dx:0 dy:1 route:-1 hud:NO];
    demand(sight.hidden&&mini.hidden,@"Locked target ignored HUD");
    [g updateX:x y:y z:z dx:0 dy:1 route:-1 hud:YES];
    [g updateViewProjection:view(object,1.f)];
    NSArray *jumpTo=sight.fixed[@"action"];
    [g handleKeyEvent:key(w,36,NSEventModifierFlagCommand)];
    demand(!g.visible&&sight.hidden&&calls==total+1&&ident==[jumpTo[1]integerValue],@"POI jump mismatch");
    [g search:[NSString stringWithFormat:@"route %@",common[@"key"]]];
    [g setStation:.35];
    [g handleKeyEvent:key(w,37,NSEventModifierFlagCommand)];
    demand(sight.fixed&&[sight.fixed[@"action"][0]integerValue]==2,@"Route frame not pinned");
    [g updateViewProjection:view(object,-1.f)];
    demand(NSContainsRect(sight.bounds,sight.label.frame),@"Route label outside narrow frame");
    capture(canvas,base,@"walk-pin");
    if([data[@"audited"]boolValue])
        demand([mini traceKey]==[common[@"key"]integerValue],@"Linked walk missing in mini map");
    [g toggle];
    demand([choice(g)[@"key"]isEqual:common[@"key"]]&&[choice(g)[@"section"]integerValue]==1,@"Route lost on reopening G");
    demand(std::abs(map.fraction-.35)<.0015,@"Route lock lost selected frame");
    [g handleKeyEvent:key(w,37,NSEventModifierFlagCommand)];
    demand(!g.visible&&!sight.fixed&&!mini.destination,@"Second Cmd L failed to cancel");
    [g handleKeyEvent:key(w,53)];
    NSBitmapImageRep *targetBitmap=[mini bitmapImageRepForCachingDisplayInRect:mini.bounds];
    double before=NSProcessInfo.processInfo.systemUptime;
    for (int j=0;j<30;j++)@autoreleasepool {
        [g updateX:[point[0]doubleValue]+j*.5 y:[point[1]doubleValue]+j z:[point[2]doubleValue]
           dx:.5 dy:1 route:j%2?[common[@"key"]integerValue]:-1 hud:YES];
        [mini cacheDisplayInRect:mini.bounds toBitmapImageRep:targetBitmap];
    }
    NSLog(@"Offscreen small map incl. bitmap capture %.2f ms per update",
        (NSProcessInfo.processInfo.systemUptime-before)*1000./30.);
    auto check=std::make_shared<ucl_g3::Plan>();check->read(data);
    NSInteger multi=0,samples=0;
    for(NSDictionary *r in walks)if(r[@"legs"]) {
        NSInteger code=[r[@"key"]integerValue],last=[r[@"frames"]integerValue]-1;
        auto trace=check->trace(code);
        demand(trace&&trace->joined&&trace->clockEnd()==last,@"Missing joined route clock");
        seek(g,[r[@"key"]stringValue],r[@"title"]);
        NSArray *c=r[@"clock"],*p=r[@"line"];
        double previous=-1.;
        for(NSUInteger j=0;j<c.count;j++){
            double t=[c[j]doubleValue]/last;
            NSPoint a=trace->at(t),b=check->rot.plan([p[3*j]doubleValue],[p[3*j+1]doubleValue]);
            demand(ucl_g3::gap(a,b)<.001&&fabs(trace->height(t)-[p[3*j+2]doubleValue])<.001,@"Position and elapsed time drifted");
            double d=trace->position(t);demand(d+1.e-8>=previous,@"Profile moved backwards");previous=d;samples++;
        }
        NSInteger tick=llround(.43*last);
        [g setStation:double(tick)/last];
        if(code==3001||code==3007||code==3201)capture(canvas,base,[NSString stringWithFormat:@"through-%ld",(long)code]);
        NSInteger prev=calls;
        demand([g handleKeyEvent:key(w,36,NSEventModifierFlagOption)],@"Joined play unavailable");
        demand(calls==prev+1&&act==1&&ident==code&&frame==tick,@"Joined launch mismatched");
        multi++;
    }
    if(multi){
        seek(g,@"联程",@"联程");NSInteger found=0;
        for(NSDictionary *r in [g valueForKey:@"results"])found+=r[@"legs"]!=nil;
        demand(found==multi,@"Route not searchable under 联程");
        NSLog(@"Checked %ld journeys and %ld map stations",(long)multi,(long)samples);
    }
    demand(!w.isVisible,@"Test window must not display");
    NSLog(@"%@ OK · %lu places · %lu walks · %lu cameras",data[@"scene"],places.count,walks.count,views.count);
    [w close];
}
int main(int argc,char **argv) { @autoreleasepool {
    [NSApplication sharedApplication]; [NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
    check([NSString stringWithUTF8String:argv[1]],argc>2?[NSString stringWithUTF8String:argv[2]]:@"");
    return 0;
}}
'''


def validate(path):
    pack = g.load(path)
    places = pack['places']
    walk = {r['key']:r for r in pack['walks']}
    views = {r['key']:r for r in pack['views']}
    assert pack['schema']==3 and len(walk)==len(pack['walks']) and len(views)==len(pack['views'])
    assert set(walk).isdisjoint(views) and len({r['title'] for r in places})==len(places)
    assert all(k not in walk for k in pack['excluded'])
    assert pack['layers']['campus'] and pack['layers']['block']
    for key,track in walk.items():
        assert len(track['line'])%3==0
        assert dist(g.point_at(track,0)[0],track['at'])<=.002
        assert dist(g.point_at(track,1)[0],track['line'][-3:])<=.002
        assert g.point_at(track,1)[1]==track['frames']-1
    for row in places:
        if row.get('route'): assert row['route'] in walk
        for target,point in (('action','at'),('door','entry')):
            if target not in row: continue
            action,key,frame=row[target]
            if action==0:
                assert key in views and views[key]['at']==row[point]
            else:
                assert action==2 and key in walk and 0<=frame<walk[key]['frames']
                assert dist(g.point_at(walk[key],frame/(walk[key]['frames']-1))[0], row[point])<.002
    if pack['campus']=='east':
        assert 120 in walk and len(places)>=40 and pack['bearing']==0
    else:
        assert not ({11,21,28,120,1799}&(set(views)|set(walk)))
        assert len(places)>=180 and abs(pack['bearing']-55.7)<.01
        for k,ident in ((2101,2200),(2141,2201),(2147,2201),(2180,2202),(2182,2202),(2194,2202)):
            if ident in walk:
                facade=next(q for q in places if q.get('key')==k)
                assert facade['kind']=='仅外观' and facade['route']==ident
                assert facade['door'][1]=={2147:2146,2194:2196}.get(k,ident)
        if 1215 in walk:
            for k,keys in ((2081,['pit','pitch','乐池']),(2084,['keyboard','键盘'])):
                pit=next(q for q in places if q.get('key')==k)
                assert pit['action']==[0,k,0] and pit.get('route')==1215
                assert pit.get('door')==[2,1215,0] and all(q in pit['aliases']for q in keys)
    if pack['audited']:
        report=json.loads(path.with_name(path.stem+'_walk.json').read_text())
        for r in walk.values():
            assert report['traces'][r['title']]['flags']==[]
            assert report['traces'][r['title']]['frames']==r['frames']
    print(pack['scene'],len(places),'destinations',len(views),'views',len(walk),'walks',
          'audit exclusions',pack['excluded'],flush=True)
    return pack


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files',nargs='+',type=Path)
    ap.add_argument('--native',action='store_true')
    ap.add_argument('--journeys',type=Path,help='West export with verified Journeys folder')
    ap.add_argument('--out',type=Path,help='Optional off-screen sample directory')
    args=ap.parse_args()
    if args.out: args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix='ucl-guide-') as td:
        tmp=Path(td)
        if args.native:
            (tmp/'fixture.mm').write_text(HARNESS,encoding='utf8')
            subprocess.run(['xcrun','clang++','-std=c++17','-mmacosx-version-min=14.0','-fobjc-arc','-O1',
              '-framework','Cocoa','-framework','QuartzCore','-I',str(Path(__file__).resolve().parent),
              str(tmp/'fixture.mm'),'-o',str(tmp/'probe')],check=True)
        for path in args.files:
            pack=validate(path)
            if args.journeys:
                import journeys
                far=pack['campus']=='east'
                src=journeys.B/'east' if far else args.journeys/'bloomsbury'
                overlay=args.journeys/'Journeys'/('Stratford'if far else 'Bloomsbury')
                journeys.validate_folder(src,overlay)
                tours=journeys.load(overlay/'guide3.json')
                assert tours['sha256']==pack['sha256']
                pack['walks'].extend(tours['walks'])
            if args.native:
                g.write(pack,tmp/'catalog.json')
                cmd=[str(tmp/'probe'),str(tmp/'catalog.json')]
                if args.out: cmd.append(str(args.out/path.stem))
                subprocess.run(cmd,check=True)


if __name__=='__main__':
    main()
