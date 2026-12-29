#pragma once
// For regression checks, a key is pressed on the actual CampusView before
// the first measured callback. Simulated key release is timestamped too.
static int playcheck3(const char *jobs){
 [NSApplication sharedApplication];[NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
 auto v=[[CampusView alloc]initWithFrame:NSMakeRect(0,0,1264,711) device:gpu];v.paused=YES;v.autoResizeDrawable=NO;v.drawableSize=CGSizeMake(W,H);
 [v arrange];[v updateHUD:nav.now()];
 NSData* raw=[NSData dataWithContentsOfFile:[NSString stringWithUTF8String:jobs]];
 NSArray* scripts=raw?[NSJSONSerialization JSONObjectWithData:raw options:0 error:nullptr]:nil;
 if(![scripts isKindOfClass:NSArray.class]||!scripts.count)fail("Invalid lap script");
 lap3.active=true;
 auto push=[&](bool down,int key){
  auto e=[NSEvent keyEventWithType:down?NSEventTypeKeyDown:NSEventTypeKeyUp location:NSZeroPoint
     modifierFlags:lap3.shift?NSEventModifierFlagShift:0 timestamp:CACurrentMediaTime() windowNumber:0
     context:nil characters:@"w" charactersIgnoringModifiers:@"w" isARepeat:NO keyCode:key];
  if(down)[v keyDown:e];else[v keyUp:e];
 };
 for(NSDictionary* row in scripts)@autoreleasepool{
  int route=[row[@"route"] intValue],key=[row[@"key"] intValue],n=[row[@"ticks"] intValue],drop=[row[@"drop"] intValue];
  NSString *label=row[@"label"];
  bool hold=row[@"key"]!=nil;
  if(n<1||n>3600||key<0||key>127||!label)fail("Invalid lap");
  if(route)goto3(1,route,[row[@"at"] integerValue]);else goto3(0,[row[@"view"] integerValue],0);
  nav.weather=[row[@"weather"] intValue];
  lap3.shift=[row[@"shift"] boolValue];v.holding=NO;
#ifndef LONDON_ORIGINAL
  nav.pace=std::clamp([row[@"pace"] intValue],0,2);
  map3D.optic.preset=std::clamp([row[@"preset"] intValue],0,2);
  v.sprint=lap3.shift;nav.precise=[row[@"slow"] boolValue];v.stats=YES;
  if(row[@"shadowStudy"])map3D.localWind.receiverMode=std::clamp([row[@"shadowStudy"] intValue],0,1);
  if(row[@"field"]){
   auto desired=[row[@"field"] intValue];
   for(int k=0;k<4&&int(climateLayer.opts.layer)!=desired;++k)climateLayer.key(8,false);
  }else if(climateLayer.requested())climateLayer.disable();
#endif
  v.previous=CACurrentMediaTime();
  for(int w=0;w<3;++w){[v drawInMTKView:v];lap3.drain();}
  if(route){
   // Rewind to the selected marker even if warming consumed the last leg.
   if(!nav.playing)nav.play(findWalk(route));
   nav.playhead=[row[@"at"] intValue];
  }
#ifndef LONDON_ORIGINAL
  if([row[@"warmStill"] boolValue]&&!route){
   map3D.optic.changed=0;[v drawInMTKView:v];lap3.drain();
  }
#endif
  int ticksAtStart=climateLayer.active()?climateLayer.scene->e.ticks:0;
  auto origin=nav.now().eye.xyz;
  lap3.clear();
  constexpr double hz=60.;
  double start=CACurrentMediaTime();v.previous=start;
  double clk=travelTick;
  if(hold)push(true,key);
  if(route&&hold){
   // During autoplay nav.eye is the last free-walk position. Rebase at
   // the sample where the keyboard receives control from this walk.
   if(nav.playing)fail("Failed to take control of the route");
   origin=nav.eye;
  }
  if(row[@"secondKey"]){
   int second=[row[@"secondKey"] intValue];
   if(!hold||!(second==0||second==2))fail("Invalid diagonal");
   push(true,second);
  }
  int callbacks=0;
  vector<double> intervals;double prev=start,longest=0;
  for(int i=0;i<n;i++)@autoreleasepool{
   double next=start+(i+1)/hz;
   double gap=next-CACurrentMediaTime();
   if(gap>0)[NSThread sleepForTimeInterval:gap];
   if(CACurrentMediaTime()>next+1./hz)continue;
   bool force=drop>1&&i%drop!=0;
   if(force){
    lap3.drain();
    for(int j=0;j<2;++j)dispatch_semaphore_wait(throttle,DISPATCH_TIME_FOREVER);
   }
   int drawn=lap3.drawn;auto tick=CACurrentMediaTime();callbacks++;
   [v drawInMTKView:v];
   if(force)for(int j=0;j<2;++j)dispatch_semaphore_signal(throttle);
   if(lap3.drawn!=drawn){intervals.push_back(1000*(tick-prev));prev=tick;}
   longest=std::max(longest,1000*(CACurrentMediaTime()-tick));
  }
  if(row[@"secondKey"])push(false,[row[@"secondKey"] intValue]);
  if(hold)push(false,key);
  double elapsed=CACurrentMediaTime()-start;
  lap3.drain();
  auto count=lap3.done.load();
  if(!count||lap3.errors.load()||lap3.drawn!=count)fail("Incomplete lap");
  std::sort(intervals.begin(),intervals.end());
  auto dist=distance(nav.now().eye.xy,origin.xy);
  printf("lap %s w %d frames %d fps %.2f enter %d skipped %d dt %.4f sim %.4f m %.3f speed %.3f 90th %.2f cpuMax %.2f gpu %.2f flying %d field %d\n",
    label.UTF8String,W,count,count/elapsed,callbacks,callbacks-count,elapsed,travelTick-clk,dist,dist/elapsed,
    intervals[size_t((intervals.size()-1)*.90)],longest,lap3.micros.load()*.001/count,int(nav.flying),int(climateLayer.active()));
  fflush(stdout);
#ifndef LONDON_ORIGINAL
  if(row[@"checkRate"]){
   double rate=(nav.playhead-[row[@"at"] doubleValue])/(24.*(travelTick-clk));
   if(hold||!nav.playing||travelTick<=clk||!std::isfinite(rate)||
      fabs(rate-[row[@"checkRate"] doubleValue])>.0001)fail("Playback speed changed");
   printf("rate %s %.5f\n",label.UTF8String,rate);
  }
  if([row[@"arrived"] boolValue]){
   const auto last=nav.route()[nav.route().size()-1];
   float gap=distance(nav.eye.xy,last.eye.xy);
   if(hold||nav.playing||nav.flying||gap>.001f)fail("Missed the final station");
   printf("arrived %s xy %.7f\n",label.UTF8String,gap);
  }
  if(row[@"ironPhase"]){
   auto &g=gate15::iron;
   fprintf(stderr,"Malet hinge %s • %zu instances at %.5f, command %.2f\n",label.UTF8String,g.parts.size(),g.phase,g.command);
   if(g.parts.size()!=30||fabsf([row[@"ironPhase"]floatValue]-g.phase)>.025f||g.command!=-2.f)
    fail("Malet Gate action failed");
  }
  if(row[@"gatePhase"]){
   auto &g=gate15::gate;
   fprintf(stderr,"hinge %s • %zu batches at %.5f, command %.2f, contact %d\n",label.UTF8String,g.parts.size(),g.phase,g.command,int(g.shut));
   if(g.parts.size()!=50||fabsf([row[@"gatePhase"]floatValue]-g.phase)>.025f||g.command!=-2.f)
    fail("South Gate action failed");
  }
  if([row[@"ground"] boolValue]&&nav.flying)fail("Free walk expected a supporting surface");
  if(row[@"rise"]||row[@"travel"]){
   float dz=nav.now().eye.z-origin.z,minimum=[row[@"rise"]floatValue];
   printf("stair %s from %.4f to %.4f dz %.4f xy %.4f\n",label.UTF8String,origin.z,nav.now().eye.z,dz,dist);fflush(stdout);
   if(!hold||nav.playing||nav.flying||!std::isfinite(dz))fail("First-person transfer to stairs failed");
   if((minimum>0.f&&dz<minimum)||(minimum<0.f&&dz>minimum))fail("Landing elevation was not reached");
   if(row[@"travel"]&&dist<[row[@"travel"]floatValue])fail("Short of corridor destination");
  }
  if(row[@"checkSpeed"]&&fabs(dist/elapsed-[row[@"checkSpeed"] doubleValue])>.04)fail("Navigation slowed or slipped");
  if(row[@"field"]&&[row[@"field"] intValue]){
   if(!climateLayer.active())fail("Field failed");
   int progress=climateLayer.scene->e.ticks-ticksAtStart;
   if(progress<=0)fail("Field did not advance");
   fprintf(stderr,"projection %s %d %llu / %llu triangles\n",label.UTF8String,map3D.localWind.receiverMode,
      map3D.localWind.submitted,map3D.localWind.offered);
   fprintf(stderr,"solver %s • %d updates, %d total\n",label.UTF8String,progress,climateLayer.scene->e.ticks);
  }
#endif
 }
 return 0;
}
