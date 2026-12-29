// Scripted replay through the interactive pipelines. No NSWindow and no display-link
// throttling. Drain each command buffer for reproducible GPU/CPU attribution.
// Times include encoding and GPU work but exclude PNG writes and the warm-up.
#pragma once
static void savePace(T output,NSString *path){
 if(![picture3(output) writeToFile:path atomically:YES])fail("Cannot write replay PNG");
}
static int pace3(const char *jobs){
 NSData *raw=[NSData dataWithContentsOfFile:[NSString stringWithUTF8String:jobs]];
 NSArray *queue=raw?[NSJSONSerialization JSONObjectWithData:raw options:0 error:nullptr]:nil;
 if(![queue isKindOfClass:NSArray.class]||!queue.count)fail("Invalid pace JSON");
 map3D.crowd.continuous(true);map3D.fleet.continuous(true);
 T output=nil;
 int initialWidth=W;
 bool readyForMotion=map3D.optic.motion.available;
 for(NSDictionary *e in queue)@autoreleasepool{
  auto& optic=map3D.optic;
  if([e[@"park"]boolValue]){
    size_t before=gpu.currentAllocatedSize;
    @autoreleasepool{map3D.parkSurfaces();map3D.parkSurfaces();}
    if(!map3D.resting||map3D.normals||map3D.col||map3D.reflectDepth||
       optic.cruise.width||optic.study.width||optic.motion.trail[0]||optic.serial)
       fail("Presentation buffers were retained while parked");
    printf("park %s %zu %zu\n",[e[@"label"] UTF8String],before,size_t(gpu.currentAllocatedSize));
  }
  // A single-process A/B comparison. No window uses these keys.
  map3D.cull.relief.distantBlades=![e[@"noBlades"] boolValue];
  map3D.cull.cover.receiverEnabled=![e[@"noReceiver"] boolValue];
  map3D.useMirrorClip=e[@"noClip"]&&![e[@"noClip"] boolValue];
  if(map3D.useMirrorClip&&!map3D.mirrorEarly)fail("Vertex clip variant only available in trial shader");
  map3D.cull.portions.mode=e[@"portions"]?std::clamp([e[@"portions"] intValue],0,2):2;
  map3D.cull.heldRanges=e[@"heldRanges"]?[e[@"heldRanges"]boolValue]:false;
  map3D.clothFootprint=e[@"clothFootprint"]?std::clamp([e[@"clothFootprint"] floatValue],0.f,2.f):.52f;
  map3D.cull.oldMode=-1;
  map3D.lamps.localContrast(e[@"roomGain"]?[e[@"roomGain"] floatValue]:1.f);
  optic.motion.available=readyForMotion&&![e[@"noMotion"] boolValue];
  if(e[@"shadowStudy"])map3D.localWind.receiverMode=std::clamp([e[@"shadowStudy"] intValue],0,1);
  if(e[@"climate"]||climateLayer.requested())climateLayer.edit(e,eastCampus);
  map3D.cull.reportCost=[e[@"cost"] boolValue];
  gate15::iron.command=e[@"iron"]?[e[@"iron"]floatValue]:-1.f;
  if(gate15::iron.command!=-1.f&&gate15::iron.parts.size()<2)fail("Missing Malet hinges");
  gate15::gate.command=e[@"gate"]?[e[@"gate"]floatValue]:-1.f;
  optic.preset=std::clamp([e[@"preset"] intValue],0,2);
  optic.still=[e[@"still"] boolValue];optic.snapshot=[e[@"snapshot"] boolValue];optic.invalidate();
#if defined(LONDON_BENCH_TILE)
  // A very dense frame may exceed the hardware tile parameter budget.
  // Keep the experiment out of interactive and printing configurations.
  const bool useTileDepth=[e[@"trialDepth"] boolValue]&&!optic.snapshot&&!optic.still&&!climateLayer.requested();
  if(optic.tileDepth!=useTileDepth){
   optic.tileDepth=useTileDepth;
   optic.cruise={};optic.study={};optic.print={};
  }
#endif
  map3D.size(e[@"width"]?[e[@"width"] intValue]:initialWidth);
  if(map3D.resting||!map3D.normals||!map3D.col||!map3D.reflectDepth)fail("Warm-up did not restore surfaces");
  if([e[@"measureDepth"] boolValue]){
   const auto& a=optic.active();
   printf("surfaces %s %d tile %d allocated %zu metalTotal %zu\n",[e[@"label"] UTF8String],W,
    int(a.depth.storageMode==MTLStorageModeMemoryless&&a.reflectDepth.storageMode==MTLStorageModeMemoryless),
    size_t(a.depth.allocatedSize+a.reflectDepth.allocatedSize),size_t(gpu.currentAllocatedSize));
  }
  if(!output||output.width!=W)output=surface(W,H,MTLPixelFormatBGRA8Unorm,true);
  int n=std::max(1,[e[@"frames"] intValue]),warm=std::max(1,[e[@"warm"] intValue]);
  int route=[e[@"route"] intValue],index=[e[@"at"] intValue],mode=[e[@"weather"] intValue],stride=[e[@"step"] intValue];
  int m=findView([e[@"view"] intValue]),r=findWalk(route);
  NSString *label=e[@"label"];
  // An archived bookmark can be compared across releases even where the
  // older scene has no camera for it. Do not interpolate or requantize.
  NSArray* pose=e[@"pose"];
  Shot frozen={};
  if(pose){
   if(route||stride||![pose isKindOfClass:NSArray.class]||pose.count!=36||![e[@"exact"] boolValue])
    fail("Replay requires one exact flat camera");
   static_assert(sizeof(Shot)==144);
   float raw[36];
   for(int j=0;j<36;++j){raw[j]=[pose[j] floatValue];if(!std::isfinite(raw[j]))fail("Invalid replay matrix");}
   memcpy(&frozen,raw,sizeof(raw));
  }
  if(!label||(!pose&&(route?r<0:m<0))||mode<0||mode>9)fail("Unknown replay camera");
  auto lookup=[&](int k)->Shot{
   if(pose)return frozen;
   if(!route)return marks[m].frame;
   if(index+k*stride<0||index+k*stride>=walks[r].frames.size())fail("Bad route frame");
   return walks[r].frames[index+k*stride];
  };
  nav.enter(lookup(0));inactiveKeys();nav.pace=std::clamp([e[@"pace"] intValue],0,2);
  if([e[@"resetStep"] boolValue])nav.stride=0;
  auto start=nav.eye;
  // Optional calibrated subpixel pan. Input in output pixels per frame.
  // This is offline instrumentation, never used by a window. Freeze time
  // when measuring the stability of small details against a 2x reference.
  float2 pixelPan={[e[@"panX"] floatValue],[e[@"panY"] floatValue]};
  NSString* strip=e[@"sequence"];
  if(strip&&(![e[@"exact"] boolValue]||![e[@"fixed"] boolValue]||n>120))fail("Bad stability test");
  nav.keys[13]=[e[@"forward"] boolValue];nav.keys[2]=[e[@"right"] boolValue];
  nav.keys[124]=[e[@"turn"] boolValue];bool fast=[e[@"shift"] boolValue];
  double hz=e[@"hz"]?[e[@"hz"] doubleValue]:30.;
  vector<double> times,gput;
  double total=0.,peak=0.;uint64_t nf=0,rf=0,nc=0,rc=0;
  for(int j=-warm;j<n;j++)@autoreleasepool{
   double now=CACurrentMediaTime();
   int k=std::max(0,j);auto q=lookup(k);
   if(!stride){
    if(j>=0)nav.tick(1./hz,fast,[e[@"slow"] boolValue]);
    if(![e[@"exact"] boolValue])q=nav.now();
   }
   map3D.frameTime=10.f+([e[@"fixed"] boolValue]?0:k/hz);
   if(strip){
    float2 delta=pixelPan*float(k)*float2{2.f/W,-2.f/H};
    for(auto& t:q.vp.columns){t.x+=delta.x*t.w;t.y+=delta.y*t.w;}
    q.inv=inverse(q.vp);
   }
   map3D.shadowRoute=route;
   map3D.render(q,mode,output);
   double wall=(CACurrentMediaTime()-now)*1000;
   if(j==-warm)peak=wall;
   if(j>=0){
    if(strip)savePace(output,[strip stringByAppendingFormat:@"-%03d.png",j]);
    total+=wall;times.push_back(wall);gput.push_back(map3D.gpuSeconds*1000.);
    auto& c=map3D.cull;
    nf+=c.drawFaces;rf+=c.mirrorFaces;nc+=c.visible.size()+c.glazing.size();rc+=c.mirrors.size();
   }
  }
  auto qt=[](vector<double>& a,float p){std::sort(a.begin(),a.end());return a[(int)ceil((a.size()-1)*p)];};
  printf("pace %s %d %d fps %.2f ms %.2f p90 %.2f gpu %.2f gpu90 %.2f cold %.2f tri %.3f %.3f calls %llu %llu walk %.3f z %.3f flight %d covered %d metal %.1f\n",
    label.UTF8String,W,n,n*1000./total,qt(times,.5f),qt(times,.9f),qt(gput,.5f),qt(gput,.9f),peak,nf/1.e6/n,rf/1.e6/n,nc/n,rc/n,
    distance(start.xy,nav.eye.xy),nav.eye.z,int(nav.flying),int(worldGrid.covered(nav.eye)),gpu.currentAllocatedSize/1048576.);
  fflush(stdout);
  if(e[@"climate"]&&climateLayer.requested()){
   if(!climateLayer.active())fail("No climate data for requested exposure");
   auto& solver=climateLayer.scene->e;
   climateLayer.check();
   auto& air=map3D.localWind;
   printf("projected %s %d %llu %llu tick %d air %.3f heat %.2f\n",label.UTF8String,air.receiverMode,
    air.submitted,air.offered,solver.ticks,solver.fluidTime,solver.thermalTime);
   if([e[@"expectTicks"] intValue]&&solver.ticks!=[e[@"expectTicks"] intValue])fail("Unexpected solver progress");
  }
  if([e[@"packets"] boolValue]){
   // Off-screen instrumentation only. Keep a direct mapping back to
   // scene.ucl, including separately simplified, repeated draw packets.
   int scope=0;
   for(auto list:{&map3D.cull.visible,&map3D.cull.mirrors,&map3D.cull.glazing}){
    std::map<size_t,std::pair<uint64_t,uint64_t>> packets;
    for(const auto &b:*list){
      auto& item=packets[b.points-32];
      item.first+=b.number;item.second+=b.ni/3ull*b.number;
    }
    for(const auto& [offset,values]:packets)
     printf("packet %s %d %zu %llu %llu\n",label.UTF8String,scope,offset,values.first,values.second);
    scope++;
   }
  }
  if(e[@"detail"]){
   uint64_t tris[3][64]={};
   int j=0;
   for(auto list:{&map3D.cull.visible,&map3D.cull.mirrors,&map3D.cull.glazing}){
    for(const auto &b:*list)tris[j][std::clamp((int)b.col.w,0,63)]+=b.ni/3ull*b.number;
    j++;
   }
   for(j=0;j<2;j++){
    printf("tags %s %d",label.UTF8String,j);
    for(int t=0;t<64;++t)if(tris[j][t]>=50000)printf(" %d:%.2f",t,tris[j][t]*1.e-6);
    printf("\n");
   }
  }
  if(e[@"print"])savePace(photograph3(nav.now(),mode),e[@"print"]);
  if(e[@"png"])savePace(output,e[@"png"]);
 }
 return 0;
}
