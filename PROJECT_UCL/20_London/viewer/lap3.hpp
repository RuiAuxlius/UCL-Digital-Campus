// Reproducible input replay in a private offscreen view. No system events,
// key-window activation or changes to the user's controls. Same 2-buffer
// throttle and render loop as the application; no compositor or vsync.
#pragma once
#include <atomic>
struct Lap3 {
 bool active=false,shift=false;
 int drawn=0,callbacks=0,forced=0;
 T target=nil;
 std::atomic<int> done{0},errors{0};
 std::atomic<long long> micros{0};
 void drain(){
  for(int j=0;j<2;j++)if(dispatch_semaphore_wait(throttle,dispatch_time(DISPATCH_TIME_NOW,10*NSEC_PER_SEC)))fail("GPU drain timed out");
  for(int j=0;j<2;j++)dispatch_semaphore_signal(throttle);
 }
 void clear(){drain();drawn=callbacks=forced=0;micros=0;done=0;errors=0;}
 void begin(){
  if(!target||target.width!=W)target=surface(W,H,MTLPixelFormatBGRA8Unorm);
  drawn++;
 }
 void retire(Cmd cb){
   if(cb.status!=MTLCommandBufferStatusCompleted)errors++;
   micros+=llround((cb.GPUEndTime-cb.GPUStartTime)*1.e6);done++;
 }
};
static Lap3 lap3;
